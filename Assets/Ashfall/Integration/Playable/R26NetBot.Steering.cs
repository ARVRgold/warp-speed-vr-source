#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using Ashfall.Core;
using Ashfall.Integration.Playable.Networking;
namespace Ashfall.Integration.Playable
{
    public sealed partial class R23PlayableLoop
    {
        // Sample a public objective at a walking destination. Forge bounds exclude decorative scenery.
        internal float BotSearchDelay()
        {
            var forge = Map.ForgeGameplay;
            var size = Map.Bounds.size;
            float span = forge == null ? Mathf.Max(size.x, size.z) :
                Mathf.Max(forge.MaxX - forge.MinX, forge.MaxZ - forge.MinZ);
            return Mathf.Lerp(24f, 4f, Mathf.InverseLerp(200f, 450f, span));
        }

        internal Vector3 BotSearchCentre(Vector3 feet, out bool inZone)
        {
            inZone = MatchActive && ActualMatchRules.ZoneEnabled && zoneFrame != null && MatchZoneOwner?.State != null;
            if (inZone)
            {
                var square = MatchZoneOwner.State.Current(MatchClock);
                return zoneFrame.TransformPoint(new Vector3((float)(square.X + square.Size * .5),
                    zoneFrame.InverseTransformPoint(feet).y, (float)-(square.Z + square.Size * .5)));
            }
            var centre = Map.Bounds.center;
            centre.y = feet.y;
            return centre;
        }

        internal static Vector3 BotSearchSector(Vector3 at)
        {
            at.x = Mathf.Round(at.x / 18f) * 18f;
            at.z = Mathf.Round(at.z / 18f) * 18f;
            return at;
        }

        internal bool NetBotSafeWaypoint(Vector3 here,out Vector3 goal)
        {
            goal=here;
            if(!MatchActive||!ActualMatchRules.ZoneEnabled||zoneFrame==null||MatchZoneOwner==null||MatchZoneOwner.State==null)return false;
            var square=MatchZoneOwner.State.Current(MatchClock);
            Vector3 local=zoneFrame.InverseTransformPoint(here);double x,z;
            if(!R26NetBotSteeringRules.SafeWaypoint(local.x,-local.z,square.X,square.Z,square.Size,out x,out z))return false;
            // Continue into the interior instead of hovering on the moving boundary.
            goal=zoneFrame.TransformPoint(new Vector3((float)((x+square.X+square.Size*.5)*.5),local.y,(float)(-(z+square.Z+square.Size*.5)*.5)));return true;
        }
    }
    public sealed partial class R25NetBot
    {
        R24LanLobby heardLobby;long heardEpoch;double heardTime;Vector3 heardAt;
        void HearGunshot(R26RemoteVolley shot)
        {
            var lobby=root.LanSession.Lobby;if(lobby==null)return;
            Vector3 at=V(shot.Origin);
            if(!R26NetBotSteeringRules.Heard((at-root.Rig.transform.position).sqrMagnitude,lobby.EstimatedHostTime-shot.Time))return;
            heardAt=at;heardTime=shot.Time;heardLobby=lobby;heardEpoch=lobby.Epoch;
        }
        float scanSupplyAt;R24LanSupplyState supply;
        bool EmptyReserveGoal(R24LanLobby lobby,float now,Vector3 here,out Vector3 goal)
        {
            var gun=root.Gameplay;goal=here;
            if(!gun.HasWeapon||gun.Ammo!=0||gun.Reserve!=0||gun.ReloadStage!=Ashfall.Modules.WeaponHandling.ReloadPhase.NeedsMagazine){supply=null;return false;}
            if(now>=scanSupplyAt){
                scanSupplyAt=now+1;supply=null;
                foreach(string id in gun.OwnedWeaponActionIds){
                    if(id==gun.ActiveWeaponActionId||AiRange(gun.ResolveWeaponProfile(id))<=0)continue;
                    if((gun.ReadWeaponState(id).Loaded>0||gun.ReadReserve(id)!=0)&&root.NetBotEquipOwned(id)){Write("equip-owned",id);return false;}
                }
                string family=Ashfall.Integration.Playable.HandsWeapons.R23HandsWeapons.WeaponAmmoFamily(gun.ActiveWeaponId);
                float nearest=float.MaxValue;
                foreach(var box in lobby.SharedSupplies){
                    if(box.Family!=family||box.Collector!="")continue;
                    Vector3 at=V(box.Position),safe;float distance=(at-here).sqrMagnitude;
                    if(distance>=nearest||root.NetBotSafeWaypoint(at,out safe))continue;
                    nearest=distance;supply=box;
                }
            }
            R24LanSupplyState current;
            if(supply==null||!lobby.TryReadSharedSupply(supply.Id,out current)||current.Collector!="")return false;
            goal=V(current.Position);return true;
        }
        float lastContact, nextSeekGoal, nextSeekRoute;
        Vector3 seenFeet, seekGoal;
        bool seenThisLife;
        BotMove.R26BotNav seekNav;
        readonly BotMove.R26BotNav.Ticket seekTicket = new BotMove.R26BotNav.Ticket();
        int seekPoint;

        // The 3-D pilot can climb a route over a barrier. A walking peer may reach the
        // correct cell and still be blocked at foot height. Search nearby walkable ground
        // only after measuring a stall, spreading collision probes over several frames.
        const int WalkRadius = 14, WalkSide = WalkRadius * 2 + 1;
        readonly int[] walkParent = new int[WalkSide * WalkSide], walkQueue = new int[WalkSide * WalkSide];
        readonly Vector3[] walkFeet = new Vector3[WalkSide * WalkSide];
        readonly System.Collections.Generic.Stack<Vector3> walkPath = new System.Collections.Generic.Stack<Vector3>();
        int walkRead, walkWrite, walkBest;
        Vector3 walkGoal, progressFrom;
        float nextProgressCheck;
        static float FlatDistance(Vector3 a, Vector3 b)
        {
            float x = a.x - b.x, z = a.z - b.z;
            return x*x + z*z;
        }

        void BeginWalkDetour(Vector3 here, Vector3 goal)
        {
            System.Array.Clear(walkParent, 0, walkParent.Length);
            walkPath.Clear();
            walkRead = 0;
            walkWrite = 1;
            walkBest = WalkRadius * WalkSide + WalkRadius;
            walkQueue[0] = walkBest;
            walkFeet[walkBest] = here;
            walkParent[walkBest] = -1;
            walkGoal = goal;
        }

        bool WalkStep(Vector3 from, int dx, int dz, out Vector3 to)
        {
            const int mask = BotMove.R26BotWorldUnity.Mask;
            to = from + new Vector3(dx * 2.5f, 0, dz * 2.5f);
            if (!Physics.Raycast(to + Vector3.up * 1.65f, Vector3.down, out var ground, 4.2f, mask,
                QueryTriggerInteraction.Ignore) || ground.normal.y < .6f) return false;
            to = ground.point;
            Vector3 delta = to - from;
            return !Physics.CapsuleCast(from + Vector3.up * .5f, from + Vector3.up * 1.45f,
                .28f, delta.normalized, delta.magnitude, mask, QueryTriggerInteraction.Ignore);
        }

        void ExpandWalkDetour()
        {
            for (int budget = 0; walkRead < walkWrite && budget < 16; budget++)
            {
                int node = walkQueue[walkRead++], x = node % WalkSide, z = node / WalkSide;
                if (FlatDistance(walkFeet[node], walkGoal) < FlatDistance(walkFeet[walkBest], walkGoal))
                    walkBest = node;
                if (Mathf.Sqrt(FlatDistance(walkFeet[walkQueue[0]], walkGoal)) -
                    Mathf.Sqrt(FlatDistance(walkFeet[walkBest], walkGoal)) >= 16f) break;
                for (int dz = -1; dz <= 1; dz++)
                for (int dx = -1; dx <= 1; dx++)
                {
                    int nx = x + dx, nz = z + dz;
                    if (nx < 0 || nx >= WalkSide || nz < 0 || nz >= WalkSide) continue;
                    int next = nz * WalkSide + nx;
                    if (walkParent[next] != 0 || !WalkStep(walkFeet[node], dx, dz, out var at)) continue;
                    walkParent[next] = node + 1;
                    walkFeet[next] = at;
                    walkQueue[walkWrite++] = next;
                }
                if (walkRead < walkWrite && budget == 15) return;
            }
            if (walkBest == walkQueue[0]) walkBest = walkQueue[walkWrite-1];
            for (int at = walkBest; walkParent[at] > 0; at = walkParent[at]-1)
                walkPath.Push(walkFeet[at]);
            walkRead = walkWrite = 0;
        }

        Vector3 SearchWaypoint(R24LanLobby lobby, float now, Vector3 here)
        {
            if (now >= nextSeekGoal)
            {
                nextSeekGoal = now + 6f;
                seekGoal = root.BotSearchCentre(here, out bool zone);
                if (seenThisLife && now - lastContact < 25f && (seenFeet - here).sqrMagnitude > 36f)
                    seekGoal = seenFeet;
                else if (!zone && lobby.SelectedMap.SourceRules.Teams == 0)
                {
                    float best = float.PositiveInfinity;
                    foreach (var member in lobby.Members)
                    {
                        if (!AiEnemy(lobby, member.Actor) || !AiPose(lobby, member.Actor, now, out var pose)) continue;
                        var at = V(pose.Pose.Root.Position);
                        float distance = (at - here).sqrMagnitude;
                        if (distance >= best) continue;
                        best = distance;
                        seekGoal = R23PlayableLoop.BotSearchSector(at);
                    }
                }
                Write("seek", "from=" + here + " goal=" + seekGoal);
            }
            if (now >= nextProgressCheck)
            {
                if (nextProgressCheck > 0 && now - nextProgressCheck < 1f && FlatDistance(here, progressFrom) < 3f)
                    BeginWalkDetour(here, seekGoal);
                progressFrom = here;
                nextProgressCheck = now + 2.5f;
            }
            if (walkWrite > 0) ExpandWalkDetour();
            while (walkPath.Count > 0)
            {
                var point = walkPath.Peek();
                if (FlatDistance(here, point) > .8f) return point;
                walkPath.Pop();
            }
            if (seekNav == null)
            {
                var world = new BotMove.R26BotWorldUnity();
                world.Bind(root.Map, root.JumpPads);
                seekNav = BotMove.R26BotRuntime.NewNav(root.Map, world);
            }
            if (!seekTicket.Pending && now >= nextSeekRoute)
            {
                seekNav.Ask(seekTicket, BotMove.R26BotWorldUnity.V(here + Vector3.up),
                    BotMove.R26BotWorldUnity.V(seekGoal + Vector3.up), false);
                seekPoint = 0;
                nextSeekRoute = now + 4;
            }
            if (seekTicket.Pending) seekNav.Tick(100, 60);
            while (seekTicket.Ready && seekPoint < seekTicket.Count)
            {
                var waypoint = BotMove.R26BotWorldUnity.U(seekTicket.Points[seekPoint]);
                if (Vector3.ProjectOnPlane(waypoint - here, Vector3.up).sqrMagnitude > 9f) return waypoint;
                seekPoint++;
            }
            return seekGoal;
        }

        void SteerMatch(R24LanLobby lobby,float now,bool visible,ref Vector2 move,ref Vector3 left,ref float leftGrip,ref string step)
        {
            if(!root.MatchActive)return;
            Vector3 here=root.Rig.transform.position,safe;Float3 mark;
            bool retreat=root.NetBotSafeWaypoint(here,out safe);
            bool ping=lobby.TryReadTeamPing(out mark);
            bool heard=heardLobby==lobby&&heardEpoch==lobby.Epoch&&R26NetBotSteeringRules.Heard((here-heardAt).sqrMagnitude,lobby.EstimatedHostTime-heardTime);
            var intent=R26NetBotSteeringRules.Choose(retreat,step=="help-downed-ally",ping,visible,heard);
            Vector3 goal;
            if(intent==R26NetBotSteeringRules.Intent.Existing){
                if(step=="help-downed-ally")return;
                if(EmptyReserveGoal(lobby,now,here,out goal))
                {
                    step="collect-ammunition";
                    if((here-goal).sqrMagnitude<1.5f*1.5f){left=goal;leftGrip=(int)(now*2)%2==0?.85f:0;}
                }
                else if (!visible && root.Gameplay.HasWeapon && AiRange(root.Gameplay.ActiveWeaponId)>0 &&
                    now >= lastContact + searchDelay)
                {
                    goal = SearchWaypoint(lobby, now, here);
                    step = "seek-enemy";
                }
                else return;
            }
            else if(intent==R26NetBotSteeringRules.Intent.Zone){goal=safe;step="return-to-zone";}
            else if(intent==R26NetBotSteeringRules.Intent.Ping){goal=V(mark);step="follow-team-ping";}
            else{goal=heardAt;step="investigate-gunshot";}
            Vector3 toward=Vector3.ProjectOnPlane(goal-here,Vector3.up);
            if(toward.sqrMagnitude<(step=="collect-ammunition"?.55f*.55f:step=="seek-enemy"?.5f:1.5f*1.5f)||now-playBegan<1||(now-playBegan)%12<.25f){move=Vector2.zero;return;}
            Vector3 origin=here+Vector3.up*.6f,direction=toward.normalized;
            for(int i=0;i<5;i++){
                int turn=i==0?0:(i%2==0?-1:1)*((i+1)/2)*45;
                Vector3 walk=Quaternion.AngleAxis(turn,Vector3.up)*direction;
                if(!AiClear(origin,origin+walk*1.4f))continue;
                Vector3 local=root.Rig.transform.InverseTransformDirection(walk);move=new Vector2(local.x,local.z)*.85f;return;
            }
            move=Vector2.zero;
        }
    }
}
#endif
