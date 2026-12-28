#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Appearance;
using Ashfall.Modules.HealthStates;
using UnityEngine;
namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanRemoteAvatar
    {
        // DEATH-RAGDOLL (r23), remote side. Driven by the replicated life state that already reaches every
        // peer (no new datagram). The corpse is copied from the avatar as this viewer last drew it, so it
        // falls even when the dead enemy's avatar is hidden right after (R26TeamVisibility.ShowAvatar).
        R26DeathRagdoll remoteCorpse;
        public R26DeathRagdoll RemoteDeathRagdoll{get{return remoteCorpse!=null&&!remoteCorpse.Retired?remoteCorpse:null;}}
        public int DeathRagdolls{get;private set;}
        // Warp Speed playtest 1: the killing blow flings the corpse. Offline bots get the real push from the kill
        // (R26BotCombat.KnockOut: hit direction, killer speed, headshot); LAN players and host bots seen by a guest
        // carry no hit data, so they get a backward-and-up throw on top of their own velocity.
        Vector3 deathPush;bool deathPushSet;
        internal void SetDeathPush(Vector3 push){deathPush=push;deathPushSet=true;}
        void SyncRemoteDeathRagdoll(LifeState life)
        {
            if(life==remoteLife)return;
            if(remoteLife==LifeState.Alive&&(life==LifeState.Downed||life==LifeState.Dead))
            {
                if(!Visible||appearance==null)return;
                if(remoteCorpse!=null)remoteCorpse.Retire();
                int seed=R26DeathRagdoll.Seed(Actor);
                remoteCorpse=appearance.SpawnDeathRagdoll(handsReady?left:null,handsReady?right:null,null,V(target.Velocity),seed);
                Vector3 back=Vector3.ProjectOnPlane(-transform.forward,Vector3.up);if(back.sqrMagnitude<.0001f)back=Vector3.back;
                Vector3 push=deathPushSet?deathPush:back.normalized*5f+Vector3.up*5f;deathPushSet=false;
                if(remoteCorpse!=null){remoteCorpse.Fling(push,seed);DeathRagdolls++;}
                Vector3 chest=head!=null?head.position-Vector3.up*.45f:transform.position+Vector3.up*1.1f;
                Speed.SpeedDeathBurst.Spawn(chest,push);
            }
            else if(remoteLife==LifeState.Downed&&life==LifeState.Alive&&remoteCorpse!=null){remoteCorpse.Retire();remoteCorpse=null;}
            if(life==LifeState.Alive)deathPushSet=false;
        }
    }
}
#endif
