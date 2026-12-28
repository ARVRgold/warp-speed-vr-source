#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Integration.Playable.Vehicles;
using UnityEngine;
using Ashfall.Integration.Playable.Explosives;
using Ashfall.Integration.Playable.HandsWeapons;
namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanSession
    {
        readonly Dictionary<string,R25HelicopterPresentation> helicopterViews=new Dictionary<string,R25HelicopterPresentation>();
        readonly Dictionary<string,R25ArmourPresentation> armourViews=new Dictionary<string,R25ArmourPresentation>();
        readonly Dictionary<string,R25BikePresentation> bikeViews=new Dictionary<string,R25BikePresentation>();
        readonly List<R25VehicleState> localBikes=new List<R25VehicleState>();
        R25VehicleState[] bikeRows=new R25VehicleState[0];string bikeMap;
        sealed class LocalShell {internal Vector3 At,Velocity;internal float Age;}
        readonly List<LocalShell> localShells=new List<LocalShell>();
        readonly Dictionary<string,GameObject> shellViews=new Dictionary<string,GameObject>();
        Material shellMaterial;
        readonly Dictionary<string,float> localHelicopterImpact=new Dictionary<string,float>();
        // r20: last good displayed pose of a remotely ridden vehicle, so a brief presence gap holds it in place instead of hiding it.
        readonly Dictionary<string,Vector4> vehicleLast=new Dictionary<string,Vector4>();readonly Dictionary<string,float> vehicleLastTime=new Dictionary<string,float>();
        R24LanProjectileState[] NonVehicleProjectiles(R24LanProjectileState[] rows)
        {SyncTankShells();SyncGl40Rounds();SyncStageThrows();return System.Array.FindAll(rows,delegate(R24LanProjectileState row){return row.Kind!="shell"&&row.Kind!=Ashfall.Integration.Playable.HandsWeapons.R27Gl40Round.Kind&&!Ashfall.Integration.Playable.HandsWeapons.R33StageRound.Is(row.Kind);});}
        float LocalShellTargetGain(string id)
        {return id.StartsWith("r23-build/",System.StringComparison.Ordinal)?1:Mathf.Max(0,root.Explosives.TargetDamageMultiplier);}
        bool FireLocalTank(string id)
        {
            for(int i=0;i<localBikes.Count;i++){
                var row=localBikes[i];if(row.Id!=id||row.Kind!="tank"||row.Rider!="local"||row.Destroyed||localShells.Count>=8||row.FiredAt>0&&Time.unscaledTimeAsDouble-row.FiredAt<R25VehicleKinds.TankReloadSeconds)continue;
                var ray=root.Rig.VehicleGunRay;var at=ray.origin;var shellDirection=ray.direction;
                if(Physics.Linecast(at-shellDirection*R25VehicleKinds.TankBarrelLength,at,(1<<0)|(1<<8),QueryTriggerInteraction.Ignore))return false;
                localShells.Add(new LocalShell{At=at,Velocity=shellDirection*45});
                localBikes[i]=new R25VehicleState(row.Id,row.Home,row.HomeYaw,row.Rest,row.Yaw,row.Health,row.Rider,0,row.Revision+1,row.Kind,root.Rig.TankAimYaw,System.Math.Max(.000001,Time.unscaledTimeAsDouble),root.Rig.TankAimPitch);return true;
            }return false;
        }
        void TickLocalTank()
        {
            if(peer!=null)return;
            float dt=Mathf.Min(.1f,Time.unscaledDeltaTime);
            for(int i=0;i<localBikes.Count;i++){
                var row=localBikes[i];
                // R4: while the rider glides aboard, the hull stays at its rest pose.
                if(row.Rider=="local"&&!row.Destroyed&&(root.Rig.VehicleBoarding||root.Rig.RidingVehicleId!=row.Id))continue;
                if(row.Kind=="helicopter"){if(row.Destroyed&&Time.unscaledTimeAsDouble>=row.RespawnAt&&!R26CatalogVehicles.IsCatalogId(row.Id))localBikes[i]=new R25VehicleState(row.Id,row.Home,row.HomeYaw,row.Home,row.HomeYaw,600,"",0,row.Revision+1,"helicopter");else if(row.Rider=="local"){
                    var at=root.Rig.transform.position;var previous=new Vector3(row.Rest.X,row.Rest.Y,row.Rest.Z);var d=at-previous;float health=row.Health,last;
                    if(d.magnitude/dt>4&&(!localHelicopterImpact.TryGetValue(row.Id,out last)||Time.unscaledTime-last>.5f)){
                        var extended=d+d.normalized*.08f;var accepted=root.Rig.HeadCollision.HelicopterMotion(previous,root.Rig.VehicleHullYaw,extended);
                        if((accepted-extended).sqrMagnitude>.0001f){health=R25VehicleKinds.AfterImpact(row.Kind,health,R25VehicleKinds.ImpactDamage(d.magnitude/dt));localHelicopterImpact[row.Id]=Time.unscaledTime;}
                    }
                    localBikes[i]=new R25VehicleState(row.Id,row.Home,row.HomeYaw,V(at),root.Rig.VehicleHullYaw,health,health<=0?"":row.Rider,health<=0?Time.unscaledTimeAsDouble+R25VehicleKinds.RespawnSeconds:0,row.Revision+1,row.Kind);
                }continue;}if(row.Kind!="tank")continue;
                if(row.Destroyed){if(Time.unscaledTimeAsDouble>=row.RespawnAt&&!R26CatalogVehicles.IsCatalogId(row.Id))localBikes[i]=new R25VehicleState(row.Id,row.Home,row.HomeYaw,row.Home,row.HomeYaw,1800,"",0,row.Revision+1,"tank");continue;}
                if(row.Rider!="local")continue;
                float yaw=root.Rig.VehicleAimReady?root.Rig.TankAimYaw:row.TurretYaw;
                float pitch=root.Rig.VehicleAimReady?root.Rig.TankAimPitch:row.GunPitch;
                localBikes[i]=new R25VehicleState(row.Id,row.Home,row.HomeYaw,V(root.Rig.transform.position),root.Rig.VehicleHullYaw,row.Health,row.Rider,0,row.Revision+1,row.Kind,yaw,row.FiredAt,pitch);
            }
            for(int i=localShells.Count-1;i>=0;i--){
                var shell=localShells[i];shell.Age+=dt;shell.Velocity+=Vector3.down*9.8f*dt;var next=shell.At+shell.Velocity*dt;
                float distance;Float3 normal;bool hit=new RootProjectileWorld(this).Sweep(V(shell.At),V(next),.035f,out distance,out normal);
                if(hit||shell.Age>=8){
                    if(hit)next=shell.At+shell.Velocity.normalized*distance;
                    var blast=new R23GrenadeBlast("local/tank/shell","shell",0,V(next),15,225,true);root.Explosives.Deliver(blast,LocalShellTargetGain);root.Explosives.PlaySourceVisual("frag",next);
                    for(int j=0;j<localBikes.Count;j++){var row=localBikes[j];if(row.Destroyed)continue;float health=Mathf.Max(0,row.Health-blast.DamageAt(row.Rest));localBikes[j]=new R25VehicleState(row.Id,row.Home,row.HomeYaw,row.Rest,row.Yaw,health,health<=0?"":row.Rider,health<=0?Time.unscaledTimeAsDouble+R25VehicleKinds.RespawnSeconds:0,row.Revision+1,row.Kind,row.TurretYaw,row.FiredAt,row.GunPitch);}
                    localShells.RemoveAt(i);
                }else shell.At=next;
            }
            bikeRows=localBikes.ToArray();
        }
        void SyncTankShells()
        {
            if(peer==null&&localShells.Count==0&&shellViews.Count==0)return;
            var live=new HashSet<string>();
            if(peer!=null)foreach(var row in peer.Lobby.SharedProjectiles)if(row.Kind=="shell"){
                if(row.Ended){if(shellViews.ContainsKey(row.Id)){root.Explosives.PlaySourceVisual("frag",new Vector3(row.Position.X,row.Position.Y,row.Position.Z));}continue;}
                DrawShell(row.Id,new Vector3(row.Position.X,row.Position.Y,row.Position.Z),new Vector3(row.Velocity.X,row.Velocity.Y,row.Velocity.Z));live.Add(row.Id);
            }
            for(int i=0;i<localShells.Count;i++){string id="local/"+i;DrawShell(id,localShells[i].At,localShells[i].Velocity);live.Add(id);}
            var remove=new List<string>();foreach(var id in shellViews.Keys)if(!live.Contains(id))remove.Add(id);foreach(var id in remove){Destroy(shellViews[id].GetComponent<MeshFilter>().sharedMesh);Destroy(shellViews[id]);shellViews.Remove(id);}
        }
        void DrawShell(string id,Vector3 at,Vector3 velocity)
        {
            GameObject view;if(!shellViews.TryGetValue(id,out view)){
                if(shellMaterial==null)shellMaterial=R25ItemArtGeometry.Surface(new Color(1,.5f,.08f),0,.3f,true);
                var mesh=new R25VehicleMesh();mesh.Loft(Vector3.zero,Quaternion.identity,new[]{-.3f,0f,.2f},new[]{.04f,.04f,.001f},new[]{.04f,.04f,.001f},2,8);view=mesh.Attach(transform,"Host shell tracer",shellMaterial);shellViews[id]=view;
                var trail=view.AddComponent<TrailRenderer>();trail.sharedMaterial=shellMaterial;trail.time=.3f;trail.startWidth=.05f;trail.endWidth=0;
            }view.transform.SetPositionAndRotation(at,velocity.sqrMagnitude>0?Quaternion.LookRotation(velocity):Quaternion.identity);
        }
        Float3? TankGround(Float3 desired)
        {
            var p=new Vector3(desired.X,desired.Y,desired.Z);RaycastHit hit;
            for(int i=0;i<2;i++){
                float above=i==0?.6f:3;
                if(Physics.Raycast(p+Vector3.up*above,Vector3.down,out hit,above+3,(1<<0)|(1<<8),QueryTriggerInteraction.Ignore)&&hit.normal.y>=Mathf.Cos(30*Mathf.Deg2Rad))return V(hit.point);
            }
            return null;
        }
        float? TankParkingYaw(Float3 ground)
        {
            var collision=root.Rig.HeadCollision;
            var start=new Vector3(ground.X,ground.Y+.55f,ground.Z);
            RaycastHit floor;
            if(!collision.Support(start,start+Vector3.up*.2f,out floor))return null;
            var tilt=Quaternion.FromToRotation(Vector3.up,floor.normal);
            for(int degrees=0;degrees<360;degrees+=90){
                var heading=Quaternion.Euler(0,degrees,0);
                var q=tilt*heading;
                if(Physics.CheckBox(start+q*(Vector3.up*.3f),new Vector3(1.35f,.35f,2.2f),q,(1<<0)|(1<<8),QueryTriggerInteraction.Ignore))continue;
                // Face the tank down a traversable lane. Probe from the supported hull at each interval.
                var direction=heading*Vector3.forward;
                var at=start;
                for(int i=0;i<4;i++){
                    var travel=collision.TankParkingMotion(at,degrees,direction*2.75f);
                    if(Vector3.Dot(travel,direction)<2.72f)break;
                    at+=travel;
                    if(!collision.Support(at,at+Vector3.up*.6f,out var support)||support.normal.y<Mathf.Cos(30*Mathf.Deg2Rad)||
                        Mathf.Abs(at.y-.55f-support.point.y)>.7f)break;
                    at.y=support.point.y+.55f;
                    if(i==3)return degrees;
                }
            }
            return null;
        }
        bool HelicopterClear(Float3 ground)
        {
            var at=new Vector3(ground.X,ground.Y+.65f,ground.Z);RaycastHit hit;
            return root.Rig.HeadCollision.HelicopterClear(at,0)&&!root.Rig.HeadCollision.Ray(at,at+Vector3.up*30,out hit);
        }
        void BindVehicles()
        {
            root.Rig.VehicleMapTop=delegate{return root.Map.Bounds.max.y;};
            root.Rig.ReadVehicles=delegate{return bikeRows;};
            root.Rig.VehicleEnabled=delegate{var r=peer==null?root.ActualMatchRules:(peer.Lobby.SelectedMap==null?null:peer.Lobby.SelectedMap.SourceRules);return r==null||r.Vehicles;};
            root.Rig.ReadVehicleActor=delegate{return peer==null?"local":peer.Lobby.OwnActor;};
            root.Rig.FireTank=delegate(string id){return peer!=null?peer.Lobby.RequestTankFire(id):FireLocalTank(id);};
            root.Rig.MountVehicle=MountBike;root.Rig.DismountVehicle=DismountBike;BindVehicleAim();BindVehicleSeat();root.Rig.TankCarriageLift=CarriageLift;root.Rig.TankChassisUp=ChassisUp;
        }
        bool MountBike(string id,int hand)
        {
            if(peer!=null)return peer.Lobby.RequestVehicleMount(id,hand);
            for(int i=0;i<localBikes.Count;i++){
                var row=localBikes[i];if(row.Rider=="local")return false;
            }
            for(int i=0;i<localBikes.Count;i++){
                var row=localBikes[i];if(row.Id!=id||row.Destroyed||row.Rider!="")continue;
                localBikes[i]=new R25VehicleState(row.Id,row.Home,row.HomeYaw,row.Rest,row.Yaw,row.Health,"local",0,row.Revision+1,row.Kind,row.TurretYaw,row.FiredAt);bikeRows=localBikes.ToArray();return true;
            }return false;
        }
        R24LanTransform VehiclePresenceRoot()
        {
            var rig=root.Rig;
            return rig.RidingKind=="helicopter"
                ?new R24LanTransform(V(rig.transform.position),Q(Quaternion.Euler(0,rig.VehicleHullYaw,0)))
                :T(rig.transform);
        }
        void DismountBike(string id,Float3 rest,float yaw)
        {
            if(peer!=null){peer.Lobby.RequestVehicleDismount(id,rest,yaw);return;}
            for(int i=0;i<localBikes.Count;i++){
                var row=localBikes[i];
                if(row.Id==id&&row.Rider=="local"&&row.Kind=="helicopter"){
                    Vector3 aircraft=root.Rig.transform.position;RaycastHit floor;
                    if(Physics.Raycast(aircraft,Vector3.down,out floor,2100,(1<<0)|(1<<8),QueryTriggerInteraction.Ignore))rest=V(new Vector3(aircraft.x,floor.point.y+.65f,aircraft.z));
                    else rest=V(aircraft);
                }
                if(row.Id==id&&row.Rider=="local")localBikes[i]=new R25VehicleState(id,row.Home,row.HomeYaw,rest,yaw,row.Health,"",0,row.Revision+1,row.Kind,row.TurretYaw,row.FiredAt);
            }bikeRows=localBikes.ToArray();
        }
        void ClearVehiclesPresentation()
        {
            SyncScooterRiders(false);
            if(root!=null&&root.Rig!=null)root.Rig.CancelVehicle();
            foreach(var view in bikeViews.Values)if(view!=null)Destroy(view.gameObject);
            foreach(var view in helicopterViews.Values)if(view!=null)Destroy(view.gameObject);helicopterViews.Clear();
            foreach(var view in armourViews.Values)if(view!=null)Destroy(view.gameObject);armourViews.Clear();
            ClearVehicleAim();ClearVehicleSeats();foreach(var v in shellViews.Values)if(v!=null){Destroy(v.GetComponent<MeshFilter>().sharedMesh);Destroy(v);}shellViews.Clear();localShells.Clear();localHelicopterImpact.Clear();if(shellMaterial!=null)Destroy(shellMaterial);shellMaterial=null;
            bikeViews.Clear();localBikes.Clear();localCatalogIdle.Clear();bikeRows=new R25VehicleState[0];bikeMap=null;nextLocalTankSiteCheck=0;vehicleLast.Clear();vehicleLastTime.Clear();
        }
        void SyncScooterRiders(bool enabled)
        {
            if(root!=null&&root.Appearance!=null){root.Appearance.ScooterSeated=enabled&&root.Rig.RidingKind=="hoverbike";root.Appearance.VehicleSeated=enabled&&root.Rig.Riding;}
            foreach(var remote in remoteAvatars){
                var appearance=remote.Value==null?null:remote.Value.Appearance;if(appearance==null)continue;
                bool scooter=false;
                if(enabled)foreach(var row in bikeRows)if(row.Kind=="hoverbike"&&row.Rider==remote.Key){scooter=true;break;}
                appearance.ScooterSeated=scooter;
            }
        }
        void BindVehicleWorld(R24LanLobby lobby)
        {
            lobby.VehicleTankSite=delegate(string id){return R25VehicleKinds.LargeMap(id,root.Map.Bounds.size.x,root.Map.Bounds.size.z);};
            lobby.TankCarriageLift=CarriageLift;
            lobby.TankChassisUp=ChassisUp;
            lobby.VehicleCatalogGround=CatalogVehicleGround;
            lobby.VehicleTankGround=TankGround;
            lobby.VehicleTankMapSites=TankMapSites;
            lobby.VehicleTankParkingYaw=TankParkingYaw;
            lobby.VehicleHelicopterClear=HelicopterClear;
            lobby.VehicleMapTop=delegate{return root.Map.Bounds.max.y;};
            lobby.VehicleHelicopterSweep=delegate(Float3 p,float y,Float3 d){return V(root.Rig.HeadCollision.HelicopterMotion(new Vector3(p.X,p.Y,p.Z),y,new Vector3(d.X,d.Y,d.Z)));};
        }
        // 0.2.0: solo matches (with or without bots) on forge maps get the hosted placement (R24LanLobby.SpawnVehicles/SpawnTank/
        // SpawnHelicopter): VehicleSpawnCount bikes beside the map's authored spawns, plus one tank and one helicopter on maps of
        // 100 m or more (R25VehicleKinds.LargeMap). The vehicles/tanks/helicopters rules apply as for hosted matches.
        double nextLocalForgeVehicleCheck;
        public int LocalForgeBikeTarget{get;private set;}
        void PlaceLocalForgeVehicles(Ashfall.Integration.Playable.Match.R24PlayableMatchRules rules)
        {
            var data=root.Map.IsForge?root.Map.ForgeGameplay:null;
            if(data==null||!root.MatchActive||Time.unscaledTimeAsDouble<nextLocalForgeVehicleCheck)return;
            var bots=Ashfall.Integration.Playable.BotMove.R26BotRuntime.Active;
            int count=R25VehicleKinds.Parks("hoverbike")?R24LanLobby.VehicleSpawnCount(root.Map.MapId,1+(bots==null?0:bots.ConfiguredCount)):0,bikes=0;bool helicopter=false;int tanks=0,tanksWanted=Speed.LoudRules.On(Speed.LoudRules.Kind.TankNight)?LocalNightTanks:1;
            foreach(var v in localBikes){if(v.Id.StartsWith("local/bike/",System.StringComparison.Ordinal))bikes++;else if(v.Id.StartsWith("local/tank/",System.StringComparison.Ordinal))tanks++;else if(v.Id=="local/helicopter/0")helicopter=true;}
            bool large=R25VehicleKinds.LargeMap(root.Map.MapId,root.Map.Bounds.size.x,root.Map.Bounds.size.z);
            bool wantTank=large&&(rules==null||rules.Tanks)&&tanks<tanksWanted&&R25VehicleKinds.Parks("tank"),wantHelicopter=large&&(rules==null||rules.Helicopters)&&!helicopter&&R25VehicleKinds.Parks("helicopter");
            LocalForgeBikeTarget=count;
            if(bikes>=count&&!wantTank&&!wantHelicopter)return;
            nextLocalForgeVehicleCheck=Time.unscaledTimeAsDouble+1;
            var sites=new List<Vector3>();
            foreach(var p in data.Ffa)LocalForgeSite(sites,p);
            foreach(var team in data.Teams)if(team!=null&&team.points!=null)foreach(var p in team.points)LocalForgeSite(sites,p);
            foreach(var site in sites)
            {
                RaycastHit floor;
                for(int side=0;side<4&&bikes<count;side++)
                {
                    var at=site+new Vector3(side==0?3.2f:side==1?-3.2f:0,0,side==2?3.2f:side==3?-3.2f:0);
                    if(!root.Rig.HeadCollision.Support(at,at+Vector3.up*2,out floor)||!LocalForgeVehicleClear(floor.point,3))continue;
                    at.y=floor.point.y+.55f;var pos=V(at);localBikes.Add(new R25VehicleState("local/bike/"+bikes,pos,0,pos,0,300,"",0,1));bikes++;
                }
                if(wantTank){var at=site+new Vector3(9,0,9);
                    if(root.Rig.HeadCollision.Support(at,at+Vector3.up*2,out floor)&&LocalForgeVehicleClear(floor.point,6)&&(tanks==0||LocalForgeVehicleClear(floor.point,30,"tank"))){var yaw=TankParkingYaw(V(floor.point));
                        if(yaw.HasValue){at.y=floor.point.y+.55f;var pos=V(at);localBikes.Add(new R25VehicleState("local/tank/"+tanks,pos,yaw.Value,pos,yaw.Value,1800,"",0,1,"tank"));wantTank=++tanks<tanksWanted;}}}
                if(wantHelicopter){var at=site+new Vector3(-12,0,9);
                    if(root.Rig.HeadCollision.Support(at,at+Vector3.up*2,out floor)&&HelicopterClear(V(floor.point))&&LocalForgeVehicleClear(floor.point,6)){
                        at.y=floor.point.y+.65f;var pos=V(at);localBikes.Add(new R25VehicleState("local/helicopter/0",pos,0,pos,0,600,"",0,1,"helicopter"));wantHelicopter=false;}}
                if(bikes>=count&&!wantTank&&!wantHelicopter)break;
            }
        }
        void LocalForgeSite(List<Vector3> sites,Ashfall.Integration.Playable.World.R27ForgePoint p)
        {if(p!=null&&p.position!=null&&p.position.Length==3)sites.Add(root.Map.transform.TransformPoint(new Vector3(p.position[0],p.position[1],p.position[2])));}
        bool LocalForgeVehicleClear(Vector3 point,float radius,string kind=null)
        {foreach(var v in localBikes){if(kind!=null&&v.Kind!=kind)continue;float dx=v.Home.X-point.x,dz=v.Home.Z-point.z;if(dx*dx+dz*dz<radius*radius)return false;}return true;}
        readonly HashSet<string> liveVehicleIds=new HashSet<string>();
        readonly List<string> retiredVehicles=new List<string>();
        void SyncVehicles()
        {
            if(root==null||!root.Ready||root.Map==null||!root.Map.IsLoaded){if(bikeViews.Count>0||armourViews.Count>0||helicopterViews.Count>0)ClearVehiclesPresentation();return;}
            string map=root.Map.ManifestSha256;
            if(bikeMap!=map){ClearVehiclesPresentation();bikeMap=map;}
            
            var rules=peer==null?root.ActualMatchRules:(peer.Lobby.SelectedMap==null?null:peer.Lobby.SelectedMap.SourceRules);
            bool enabled=(rules==null||rules.Vehicles)&&PresenceScene!=null&&PresenceScene!="menu";
            if(peer==null){
                TickLocalCatalogVehicles(rules,enabled);
                if(!enabled){localBikes.Clear();}
                else if(localBikes.Count==0&&root.Map.MapId=="range"){
                    // Offline authority stand-in: same immutable rows and custody callbacks.
                    for(int i=0;i<2;i++){
                        Vector3 at=root.Map.WarmupSpawn+new Vector3(i==0?3.2f:-3.2f,0,0);RaycastHit floor;
                        if(!root.Rig.HeadCollision.Support(at,at+Vector3.up*2,out floor))continue;
                        at.y=floor.point.y+.55f;
                        var pos=V(at);localBikes.Add(new R25VehicleState("local/bike/"+i,pos,0,pos,0,300,"",0,1));
                    }
                }
                if(enabled&&root.Map.MapId=="range"&&(rules==null||rules.Tanks)&&!localBikes.Exists(delegate(R25VehicleState v){return v.Id=="local/tank/0";})){
                    Vector3 at=root.Map.WarmupSpawn+new Vector3(9,0,9);RaycastHit floor;
                    if(root.Rig.HeadCollision.Support(at,at+Vector3.up*2,out floor)){
                        var yaw=TankParkingYaw(V(floor.point));if(yaw.HasValue){at.y=floor.point.y+.55f;var pos=V(at);localBikes.Add(new R25VehicleState("local/tank/0",pos,yaw.Value,pos,yaw.Value,1800,"",0,1,"tank"));}
                    }
                }
                SyncLocalArchiveTank(enabled&&(rules==null||rules.Tanks));
                if(enabled&&root.Map.MapId=="range"&&(rules==null||rules.Helicopters)&&!localBikes.Exists(delegate(R25VehicleState v){return v.Id=="local/helicopter/0";})){
                    Vector3 at=root.Map.WarmupSpawn+new Vector3(-12,0,9);RaycastHit floor;
                    if(root.Rig.HeadCollision.Support(at,at+Vector3.up*2,out floor)&&HelicopterClear(V(floor.point))){at.y=floor.point.y+.65f;var pos=V(at);localBikes.Add(new R25VehicleState("local/helicopter/0",pos,0,pos,0,600,"",0,1,"helicopter"));}
                }
                if(enabled){PlaceLocalForgeVehicles(rules);TickLocalTankDrop();}
                bikeRows=localBikes.ToArray();
            }else{localBikes.Clear();localCatalogIdle.Clear();bikeRows=peer.Lobby.Vehicles;}
            SyncScooterRiders(enabled);
            TickLocalTank();if(peer==null)SyncTankShells();TickVehicleAim();
            double animationTime=peer==null?Time.unscaledTimeAsDouble:peer.Lobby.EstimatedHostTime;
            var live=liveVehicleIds;live.Clear();
            foreach(var row in bikeRows){
                live.Add(row.Id);R25BikePresentation view=null;
                if(row.Kind=="hoverbike"&&!bikeViews.TryGetValue(row.Id,out view)){view=new GameObject("Hover bike / "+row.Id).AddComponent<R25BikePresentation>();view.Initialize();bikeViews.Add(row.Id,view);}
                Vector3 at=new Vector3(row.Rest.X,row.Rest.Y,row.Rest.Z);float yaw=row.Yaw,speed=0,bank=0;bool show=enabled;int team=-1;
                if(row.Rider!=""){
                    if(row.Rider==(peer==null?"local":peer.Lobby.OwnActor)){
                        if(root.Rig.RidingVehicleId==row.Id&&!root.Rig.VehicleBoarding){
                            at=root.Rig.transform.position;yaw=root.Rig.VehicleHullYaw;speed=root.Rig.MotionVelocity.magnitude;bank=row.Kind=="hoverbike"?R26VehicleArmour.BikeRoll(yaw,V(root.Rig.MotionVelocity)):-root.Rig.LastFrame.MoveX*10;
                        }
                    }else{
                        R24LanPoseSnapshot pose;
                        if(peer==null||!peer.Lobby.TryReadPresence(row.Rider,out pose)||!pose.Pose.Riding||pose.Pose.Scene!=PresenceScene||Time.realtimeSinceStartupAsDouble-pose.ReceivedAt>1){
                            Vector4 held;float heldAt;if(peer!=null&&vehicleLast.TryGetValue(row.Id,out held)&&vehicleLastTime.TryGetValue(row.Id,out heldAt)&&Time.realtimeSinceStartup-heldAt<5){at=new Vector3(held.x,held.y,held.z);yaw=held.w;}else show=false;
                        }
                        else{var predicted=R25BikeRider.Remote(pose.Pose.Root.Position,pose.Pose.Velocity,Time.realtimeSinceStartupAsDouble-pose.ReceivedAt);at=new Vector3(predicted.X,predicted.Y,predicted.Z);var q=pose.Pose.Root.Rotation;yaw=R25BikeRider.Yaw(q.X,q.Y,q.Z,q.W);speed=Mathf.Sqrt(pose.Pose.Velocity.X*pose.Pose.Velocity.X+pose.Pose.Velocity.Z*pose.Pose.Velocity.Z);bank=R26VehicleArmour.BikeRoll(yaw,pose.Pose.Velocity);vehicleLast[row.Id]=new Vector4(at.x,at.y,at.z,yaw);vehicleLastTime[row.Id]=Time.realtimeSinceStartup;}
                    }
                    if(peer!=null)foreach(var member in peer.Lobby.Members)if(member.Actor==row.Rider)team=member.Team;
                }
                bool localAim=root.Rig.RidingVehicleId==row.Id&&root.Rig.VehicleAimReady;
                float gunYaw=localAim?(row.Kind=="tank"?root.Rig.TankAimYaw:root.Rig.VehicleGunYaw):row.TurretYaw;
                float gunPitch=localAim?(row.Kind=="tank"?root.Rig.TankAimPitch:root.Rig.VehicleGunPitch):row.GunPitch;
                if(row.Kind=="helicopter"){
                    R25HelicopterPresentation helicopter;if(!helicopterViews.TryGetValue(row.Id,out helicopter)){helicopter=new GameObject("Helicopter / "+row.Id).AddComponent<R25HelicopterPresentation>();helicopter.Initialize();helicopterViews.Add(row.Id,helicopter);}
                    bool own=row.Rider==(peer==null?"local":peer.Lobby.OwnActor);
                    helicopter.Show(at,yaw,own?root.Rig.LastFrame.MoveX:bank/10,own?root.Rig.LastFrame.MoveY:speed/18,row.Health,row.Rider!="",show&&(rules==null||rules.Helicopters),team,RenderSettings.ambientLight.grayscale<.25f,-1,-1,own?root.Rig.VehicleCollective:row.Collective);helicopter.SetGunAim(gunYaw,gunPitch);continue;
                }
                if(row.Kind=="tank"){
                    R25ArmourPresentation armour;if(!armourViews.TryGetValue(row.Id,out armour)){armour=new GameObject("Tank / "+row.Id).AddComponent<R25ArmourPresentation>();armour.Initialize();armourViews.Add(row.Id,armour);}
                    bool own=row.Rider==(peer==null?"local":peer.Lobby.OwnActor);float tankYaw=own?yaw:row.Yaw;at=armour.TrackPose(at,tankYaw,root.Rig.HeadCollision,row.Rider!=""&&!own);armour.Show(at,tankYaw,gunYaw,speed,row.Health,row.FiredAt,row.Rider!="",enabled&&(rules==null||rules.Tanks),team);armour.SetGunPitch(gunPitch);continue;
                }
                view.Show(at,yaw,speed,bank,row.Health,row.Rider!="",team,show,root.Rig.VehicleHint,animationTime);view.SetGunAim(gunYaw,gunPitch);
            }
            var heliGone=retiredVehicles;heliGone.Clear();foreach(var id in helicopterViews.Keys)if(!live.Contains(id))heliGone.Add(id);foreach(var id in heliGone){Destroy(helicopterViews[id].gameObject);helicopterViews.Remove(id);vehicleLast.Remove(id);vehicleLastTime.Remove(id);}
            var gone=retiredVehicles;gone.Clear();foreach(var id in armourViews.Keys)if(!live.Contains(id))gone.Add(id);foreach(var id in gone){Destroy(armourViews[id].gameObject);armourViews.Remove(id);vehicleLast.Remove(id);vehicleLastTime.Remove(id);}
            var remove=retiredVehicles;remove.Clear();foreach(var id in bikeViews.Keys)if(!live.Contains(id))remove.Add(id);
            foreach(var id in remove){Destroy(bikeViews[id].gameObject);bikeViews.Remove(id);vehicleLast.Remove(id);vehicleLastTime.Remove(id);}
            SyncVehicleSeats(enabled,rules==null||rules.Tanks,rules==null||rules.Helicopters);
        }
        // r20 evidence for NetBot and the rig: what this peer shows and plays for each vehicle (rows come from the host snapshot on a guest).
        public string VehicleEvidence()
        {
            var c=System.Globalization.CultureInfo.InvariantCulture;var sb=new System.Text.StringBuilder();
            foreach(var row in bikeRows){
                string audio="none",kind=row.Kind;bool active=false,wrecked=false;Vector3 at=Vector3.zero;
                R25HelicopterPresentation h;R25ArmourPresentation a;R25BikePresentation b;
                if(helicopterViews.TryGetValue(row.Id,out h)&&h!=null){active=h.gameObject.activeInHierarchy;wrecked=h.Wrecked;audio=h.AudioReport;at=h.transform.position;}
                else if(armourViews.TryGetValue(row.Id,out a)&&a!=null){active=a.gameObject.activeInHierarchy;wrecked=a.Wrecked;audio=a.AudioReport;at=a.transform.position;}
                else if(bikeViews.TryGetValue(row.Id,out b)&&b!=null){active=b.gameObject.activeInHierarchy;wrecked=b.Wrecked;audio=b.AudioReport;at=b.transform.position;}
                sb.Append(row.Id).Append(" kind=").Append(kind).Append(" health=").Append(row.Health.ToString("F0",c)).Append(" rider=").Append(row.Rider==""?"-":row.Rider).Append(" respawnAt=").Append(row.RespawnAt.ToString("F1",c))
                  .Append(" rest=").Append(row.Rest.X.ToString("F1",c)).Append(',').Append(row.Rest.Y.ToString("F1",c)).Append(',').Append(row.Rest.Z.ToString("F1",c))
                  .Append(" viewActive=").Append(active).Append(" wreck=").Append(wrecked).Append(" viewAt=").Append(at.x.ToString("F1",c)).Append(',').Append(at.y.ToString("F1",c)).Append(',').Append(at.z.ToString("F1",c)).Append(" audio{").Append(audio).Append("} | ");
            }
            return sb.ToString();
        }
    }
}
#endif
