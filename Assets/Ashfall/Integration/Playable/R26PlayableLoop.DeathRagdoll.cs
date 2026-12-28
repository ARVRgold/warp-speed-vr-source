#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Appearance;
using Ashfall.Modules.HealthStates;
using UnityEngine;
namespace Ashfall.Integration.Playable
{
    public sealed partial class R23PlayableLoop
    {
        // DEATH-RAGDOLL (r23), local side. Alive -> Downed/Dead drops a ragdoll copy of the body and greys
        // the view; the player keeps the existing ghost (motion, revive target, HUD) untouched.
        // A revive (Downed -> Alive) puts the player back in their body, so the corpse goes at once;
        // a respawn leaves it to finish falling where the player died.
        R26DeathRagdoll localCorpse;R26DeathGrayScreen deathGray;bool deathGhostSeen;LifeState deathLife=LifeState.Alive;
        public R26DeathRagdoll LocalDeathRagdoll{get{return localCorpse!=null&&!localCorpse.Retired?localCorpse:null;}}
        public float DeathGrayAlpha{get{return deathGray==null?0:deathGray.Alpha;}}
        public int LocalDeathRagdolls{get;private set;}
        string LocalDeathActor{get{return LanSession!=null&&LanSession.Lobby!=null&&LanSession.Lobby.OwnActor!=null?LanSession.Lobby.OwnActor:"local";}}
        void SyncDeathRagdoll(bool ghost)
        {
            var life=ActualLocalLife;
            if(ghost&&!deathGhostSeen)
            {
                if(localCorpse!=null)localCorpse.Retire();
                Transform eye=Rig==null||Rig.Head==null?null:Rig.Head.transform;
                localCorpse=Appearance==null?null:Appearance.SpawnDeathRagdoll(Gameplay==null?null:Gameplay.SourceLeftGloveRoot,Gameplay==null?null:Gameplay.SourceRightGloveRoot,eye,Rig==null?Vector3.zero:Rig.MotionVelocity,R26DeathRagdoll.Seed(LocalDeathActor));
                if(localCorpse!=null)LocalDeathRagdolls++;
                if(deathGray==null&&eye!=null)deathGray=R26DeathGrayScreen.Create(eye);
                if(deathGray!=null)deathGray.Begin();
            }
            else if(!ghost&&deathGhostSeen)
            {
                if(deathLife==LifeState.Downed&&life==LifeState.Alive&&localCorpse!=null){localCorpse.Retire();localCorpse=null;}
                if(deathGray!=null)deathGray.End();
            }
            deathGhostSeen=ghost;if(ghost)deathLife=life;
        }
        // Match end or teardown: the grey wash never outlives the match; a falling corpse finishes on its own.
        void EndDeathPresentation(){deathGhostSeen=false;deathLife=LifeState.Alive;if(deathGray!=null)deathGray.End();}
    }
}
#endif
