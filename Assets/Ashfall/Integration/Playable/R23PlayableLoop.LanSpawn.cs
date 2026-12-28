#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Networking;using UnityEngine;
namespace Ashfall.Integration.Playable
{
    public sealed partial class R23PlayableLoop
    {
        string appliedLanSpawnSession,appliedLanSpawnMap;long appliedLanSpawnEpoch=-1;int appliedLanSpawnRevision;
        // GUESTSYNC (warm-up -> match): a LAN round start placed every body at the map's generic GameSpawn
        // (BeginLanRound's map entry, then StartActualLocalRound again), and the host's own placement for the
        // new epoch arrived about 0.5 s later and moved it again: 168 m then 307 m for the guest in
        // r20-guestsync-paintball-legacy-5. A LAN round now places once: the host's placement if it is
        // already here, otherwise the body stays still until ApplyLanSpawn adopts it on the next publish.
        // Offline rounds are unchanged.
        Vector3 LanRoundEntrySpawn()
        {
            var lobby=LanSession==null?null:LanSession.Lobby;R24LanSpawn own;
            if(lobby!=null&&lobby.OwnActor!=null&&lobby.TryReadSpawn(lobby.OwnActor,out own)&&own.Epoch==lobby.Epoch&&own.MapHash==Map.ManifestSha256&&lobby.OwnsSpawn(own))return new Vector3(own.Feet.X,own.Feet.Y,own.Feet.Z);
            if(Match.R24ArchiveRoundPolicy.FiveLevels(Map.MapId)){
                Rig.GameplayBlocked=true;
                Rig.DisarmMotion();
                return Rig.transform.position;
            }
            // The shared-map readiness step before a round clears roundStarted, and an authored warm-up platform can lie
            // outside Map.Bounds (Banana Land, y=306), so ask the placement itself: the host already placed this body on
            // this map in this session (the warm-up), or the map entry already moved it out of the menu world (a guest
            // that joined late in the warm-up has no host placement yet: r20-guestsync-banana-clean-2), and the menu is not showing.
            bool placedHere=lobby!=null&&appliedLanSpawnSession==lobby.SessionId&&appliedLanSpawnMap==Map.ManifestSha256,leftMenu=Lobby!=null&&Rig!=null&&Vector3.Distance(Rig.transform.position,Lobby.Spawn)>50;
            if(Map.IsLoaded&&(Lobby==null||!Lobby.Visible)&&Rig!=null&&(placedHere||leftMenu)){if(R26GuestMotionTrace.Enabled)R26GuestMotionTrace.Log("lan-round entry holds the body until the host placement epoch="+(lobby==null?-1:lobby.Epoch));return Rig.transform.position;}
            if(R26GuestMotionTrace.Enabled)R26GuestMotionTrace.Log("lan-round entry uses GameSpawn loaded="+Map.IsLoaded+" menu="+(Lobby!=null&&Lobby.Visible)+" body="+(Rig==null?"-":Rig.transform.position.ToString("F1")));
            return Map.GameSpawn;
        }
        bool LanRoundStartPlacedByHost()
        {
            if(!LanRoundBound||LanSession==null||LanSession.Lobby==null||LanSession.Lobby.OwnActor==null)return false;
            var lobby=LanSession.Lobby;R24LanSpawn own;
            if(lobby.TryReadSpawn(lobby.OwnActor,out own)&&own.Epoch==lobby.Epoch&&ApplyLanSpawn(own))return true;
            if(R26GuestMotionTrace.Enabled)R26GuestMotionTrace.Log("round-start waits for the host placement epoch="+lobby.Epoch);
            return true;
        }
        public bool ApplyLanSpawn(R24LanSpawn state)
        {
            if(state==null||!Ready||!Map.IsLoaded||Map.ManifestSha256!=state.MapHash||LanSession==null||LanSession.Lobby==null||LanSession.Lobby.OwnActor!=state.Actor||LanSession.Lobby.Epoch!=state.Epoch||!LanSession.Lobby.OwnsSpawn(state))return false;
            string session=LanSession.Lobby.SessionId;if(appliedLanSpawnSession==session&&appliedLanSpawnEpoch==state.Epoch&&appliedLanSpawnRevision==state.Revision)return true;
            if(R26GuestMotionTrace.Enabled)R26GuestMotionTrace.LanSpawn(state,Rig.transform.position,LanSession.Lobby.OwnActor,LanSession.Lobby);
            activeSpawn=new Vector3(state.Feet.X,state.Feet.Y,state.Feet.Z);
            // 0.3.0: a later placement in the same round is a respawn, and respawns drop in flying.
            if(roundStarted&&MatchActive&&appliedLanSpawnSession==session&&appliedLanSpawnEpoch==state.Epoch&&appliedLanSpawnMap==state.MapHash)PlaceRespawn(activeSpawn);else Rig.SetSpawn(activeSpawn,Map.Bounds.center);Calibration.NotifyRootPoseReset();appliedLanSpawnSession=session;appliedLanSpawnMap=state.MapHash;appliedLanSpawnEpoch=state.Epoch;appliedLanSpawnRevision=state.Revision;return true;
        }
    }
}
#endif
