#if UNITY_6000_0_OR_NEWER
using Ashfall.Core;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.MatchZone;
using Ashfall.Integration.Playable.TeamLaunch;
using UnityEngine;
namespace Ashfall.Integration.Playable
{
    public sealed partial class R23PlayableLoop
    {
        long ghostRecoveryEpoch=-1;double ghostRecoveryCheck;
        public int GhostRecoveryCount{get;private set;}
        public Vector3 LastGhostRecoveryFrom{get;private set;}
        public Vector3 LastGhostRecoveryTo{get;private set;}
        public bool GhostRecoveryUsedSourceFallback{get;private set;}
        public bool GhostRecoverySupported{get{return Map!=null&&(R24GhostRecoveryMath.Supported(Map.MapId)||ArchiveGhostRecoveryReady||ForgeGhostRecoveryReady);}}
        bool ForgeGhostRecoveryReady{get{return Map.IsLoaded&&Map.IsForge&&Map.ForgeGameplay!=null&&Map.ForgeGameplay.Ffa.Length>0;}}
        public string GhostRecoveryLimit{get{return GhostRecoverySupported?null:ArchiveGhostRecoveryFailure??"Preparing actual source archive recovery sites";}}
        void TickGhostRecovery()
        {
            if(!MatchActive||LanRoundBound)return;PrepareArchiveGhostRecovery(); // LAN relocations require the actual host revision owner.
            if(ghostRecoveryEpoch!=MatchEpoch){ghostRecoveryEpoch=MatchEpoch;ghostRecoveryCheck=0;GhostRecoveryCount=0;}
            if(MatchClock-ghostRecoveryCheck<.10)return;ghostRecoveryCheck=MatchClock;
            if(MatchLocalGhost&&Map.MapId.StartsWith("archive:",System.StringComparison.Ordinal)){TryRecoverArchiveGhost();return;}
            if(MatchLocalGhost&&ForgeGhostRecoveryReady){TryRecoverForgeGhost();return;}
            if(!MatchLocalGhost||!GhostRecoverySupported)return;
            R24LaunchMapInfo info=null;float removedY=LaunchMapCatalog!=null&&LaunchMapCatalog.TryRead(Map.MapId,out info)?info.RemovedOriginGodot.Y:0;
            if(Map.MapId=="cyber_bird"&&info==null)return;
            var local=Map.transform.InverseTransformPoint(Rig.transform.position);
            if(!R24GhostRecoveryMath.Outside(Map.MapId,local.y+removedY))return;
            Vector3 origin=info==null?Map.transform.position:Map.transform.TransformPoint(MatchV(info.RepresentedOriginUnity));
            R24ZoneSquare? next=MatchZoneOwner!=null&&MatchZoneOwner.State!=null?(R24ZoneSquare?)MatchZoneOwner.State.Next:null;
            var candidates=R24GhostRecoveryMath.Candidates(Map.MapId,new Float3(Map.GameSpawn.x,Map.GameSpawn.y,Map.GameSpawn.z),new Float3(origin.x,origin.y,origin.z),next);
            int offset=Random.Range(0,candidates.Length);Vector3 selected=Map.GameSpawn;bool accepted=false;
            // Source listen-host id1; adding a uniform random offset gives the
            // same candidate order with only this actual local actor present.
            for(int i=0;i<candidates.Length;i++)
            {
                Vector3 candidate=MatchV(candidates[R24GhostRecoveryMath.SourceOrder(i,candidates.Length,offset,1)]),point;
                if(!GhostRecoveryFloor(candidate,out point)||!GhostRecoveryClear(point))continue;
                selected=point;accepted=true;break;
            }
            Vector3 from=Rig.transform.position;
            if(!Rig.RelocateSourceGhost(selected))return;
            Calibration.NotifyRootPoseReset();LastGhostRecoveryFrom=from;LastGhostRecoveryTo=selected;GhostRecoveryUsedSourceFallback=!accepted;GhostRecoveryCount++;
        }
        // 0.2.0: a ghost that falls out of a forge map (below its fall failsafe) goes back to the first clear authored spawn
        // (ffa, then team points), next-zone spawns first, else the map's game spawn. Same relocation as the original maps.
        void TryRecoverForgeGhost()
        {
            if(!Map.IsBelowFallFailsafe(Rig.transform.position.y))return;
            var data=Map.ForgeGameplay;var spawns=new System.Collections.Generic.List<Float3>();
            foreach(var p in data.Ffa)ForgeGhostSpawn(spawns,p);
            foreach(var team in data.Teams)if(team!=null&&team.points!=null)foreach(var p in team.points)ForgeGhostSpawn(spawns,p);
            if(spawns.Count==0)return;
            R24LaunchMapInfo info;Vector3 origin=LaunchMapCatalog!=null&&LaunchMapCatalog.TryRead(Map.MapId,out info)?Map.transform.TransformPoint(MatchV(info.RepresentedOriginUnity)):Map.transform.position;
            R24ZoneSquare? next=MatchZoneOwner!=null&&MatchZoneOwner.State!=null?(R24ZoneSquare?)MatchZoneOwner.State.Next:null;
            var points=spawns.ToArray();Vector3 selected=Map.GameSpawn;bool accepted=false;
            foreach(int index in R24GhostRecoveryMath.ForgeOrder(points,new Float3(origin.x,origin.y,origin.z),next,Random.Range(0,points.Length)))
            {
                Vector3 point;if(!GhostRecoveryFloor(MatchV(points[index]),out point,1.2f)||!GhostRecoveryClear(point))continue;
                selected=point;accepted=true;break;
            }
            Vector3 from=Rig.transform.position;
            if(!Rig.RelocateSourceGhost(selected))return;
            Calibration.NotifyRootPoseReset();LastGhostRecoveryFrom=from;LastGhostRecoveryTo=selected;GhostRecoveryUsedSourceFallback=!accepted;GhostRecoveryCount++;
        }
        void ForgeGhostSpawn(System.Collections.Generic.List<Float3> spawns,Ashfall.Integration.Playable.World.R27ForgePoint p)
        {
            if(p==null||p.position==null||p.position.Length!=3)return;
            var world=Map.transform.TransformPoint(new Vector3(p.position[0],p.position[1],p.position[2]));spawns.Add(new Float3(world.x,world.y,world.z));
        }
        bool GhostRecoveryTerrain(Collider c)
        {
            if(c==null||!c.enabled||c.isTrigger||!c.gameObject.activeInHierarchy||c.gameObject.layer==19||c.gameObject.layer==22||Gameplay.IsSourceActorLayer4(c))return false;
            return c.transform.IsChildOf(Map.transform)||Activities.StructureRoot!=null&&c.transform.IsChildOf(Activities.StructureRoot)||TeamLaunch!=null&&c.transform.IsChildOf(TeamLaunch.transform);
        }
        bool GhostRecoveryFloor(Vector3 candidate,out Vector3 point,float above=20)
        {
            point=Vector3.zero;RaycastHit best=new RaycastHit();float nearest=float.PositiveInfinity;
            foreach(var hit in Physics.RaycastAll(candidate+Vector3.up*above,Vector3.down,50,Ashfall.Integration.Playable.Bots.R24RagdollRules.GameplayQueryMask,QueryTriggerInteraction.Ignore))
                if(GhostRecoveryTerrain(hit.collider)&&hit.distance<nearest){best=hit;nearest=hit.distance;}
            if(float.IsPositiveInfinity(nearest)||best.normal.y<.65f)return false;point=best.point+Vector3.up*.2f;return true;
        }
        bool GhostRecoveryClear(Vector3 point)
        {
            float top=Mathf.Max(1.8288f,Calibration.Calibrated?Calibration.Receipt.TargetHeadTop:1.8288f),height=top+.10f;
            foreach(var c in Physics.OverlapCapsule(point+Vector3.up*(.02f+.27f),point+Vector3.up*(height+.02f-.27f),.27f,Ashfall.Integration.Playable.Bots.R24RagdollRules.GameplayQueryMask,QueryTriggerInteraction.Ignore))if(GhostRecoveryTerrain(c))return false;
            return true;
        }
    }
}
#endif
