#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.AudioTraversal;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Modules.HealthStates;
using UnityEngine;
namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanRemoteAvatar
    {
        readonly R23TraversalState flightState=new R23TraversalState();
        AudioSource flightVoice;
        ushort lastSound;
        bool haveSound,actorTraversalVisible,remoteMixApplied;
        // Wave 7 (stream A): wind level, smoothed speed for the boost detector, boost cooldown.
        float windLevel,slowSpeed,boostQuiet;
        internal Traversal.R25TraversalPresentation TraversalView{get{return traversal;}}
        void StopActorTraversal()
        {
            if(!actorTraversalVisible)return;actorTraversalVisible=false;
            if(traversal!=null)traversal.Hide();
            if(flightVoice!=null&&flightVoice.isPlaying)flightVoice.Stop();
            flightState.Reset();windLevel=0;slowSpeed=0;boostQuiet=0;
        }
        void PresentActorTraversal(float dt)
        {
            // Wave 7: SPEED bots are avatars too but never pass through LAN presence, so they were never bound
            // and made no movement sound at all. Bind any unbound avatar to the local player's traversal bank.
            if(stepAudio==null)stepAudio=R23TraversalAudio.Local;
            if(!visible||!target.Tracked||target.Scene=="menu"||remoteLife!=LifeState.Alive||stepAudio==null||
                Time.realtimeSinceStartupAsDouble-poseReceived>1){StopActorTraversal();return;}
            actorTraversalVisible=true;var audio=target.Audio;Vector3 velocity=V(target.Velocity);
            // Wave 7: wind rush scales with real speed (SPEED flies at 30-70 m/s; the old glide gain saturated at 10 m/s
            // and ignored jet-gliding), audible to ~60 m. Jet burn audible to ~85 m. Both have a subtle Doppler.
            float speed=velocity.magnitude;
            stepAudio.RemoteWind(ref flightVoice,transform,head.position,speed,!target.Supported||target.Gliding||target.Diving,ref windLevel,dt);
            if(!remoteMixApplied){remoteMixApplied=true;traversal.UseRemoteSpatialMix();}
            float earDistance=stepAudio.EarDistance(head.position);
            traversal.SetRemoteDistance(earDistance);
            traversal.SetActorSfx(earDistance<=R28SpatialMix.Jet.Max?stepAudio.ActorSfx:0);
            float power=(audio.Jet&15)/15f;
            // Bots publish no R26ActorAudio, so their jet power read 0 and the burn was silent: assume a strong burn.
            if(target.Jetting&&power<.05f)power=.8f;
            PresentRemoteBoost(speed,dt,earDistance);
            traversal.Jet(head.position,head.rotation,target.Jetting,power,(audio.Jet&16)!=0?.1f:1,null);
            for(int hand=0;hand<2;hand++){
                bool attached=webState!=null&&(hand==0?webState.LeftAttached:webState.RightAttached);
                Vector3 wrist=hand==0?left.position:right.position;
                Vector3 anchor=webState==null?Vector3.zero:V(hand==0?webState.LeftAnchor:webState.RightAnchor);
                float pull=((audio.Reel>>(hand*4))&15)/15f;
                traversal.Web(hand,wrist,anchor,attached,0,Vector3.Distance(wrist,anchor),false,Vector3.zero,pull);
            }
            if(audio.Newer==0){haveSound=false;return;}
            PresentActorCue(audio.Older);PresentActorCue(audio.Newer);
        }
        // Wave 7: someone else hitting a boost pad, ring, launcher or kill-rush impulse is heard where they are.
        // A real boost adds 9+ m/s within a fraction of a second; gravity and jet thrust are far slower.
        // Bots simulated on this machine already raise their pad/ring sound (R26BotRuntime.BoostFx), so skip them.
        void PresentRemoteBoost(float speed,float dt,float earDistance)
        {
            if(float.IsNaN(speed)||float.IsInfinity(speed)){slowSpeed=0;return;}
            boostQuiet=Mathf.Max(0,boostQuiet-dt);
            bool jump=speed-slowSpeed>9f&&boostQuiet<=0;
            slowSpeed+=(speed-slowSpeed)*Mathf.Min(1,dt/.25f);
            if(!jump||earDistance>R28SpatialMix.Boost.Max)return;
            boostQuiet=.6f;
            var bots=Ashfall.Integration.Playable.BotMove.R26BotRuntime.Active;
            if(bots!=null&&bots.Count>0&&Actor!=null&&Actor.StartsWith("botmove",System.StringComparison.Ordinal))return;
            Ashfall.Integration.Playable.Speed.SpeedModifierBus.RaiseSfx("boost_remote",transform.position+Vector3.up*.9f,.95f);
        }
        void PresentActorCue(uint cue)
        {
            if(!R26ActorAudio.Consume(cue,ref haveSound,ref lastSound))return;
            Vector3 at=R26ActorAudio.Hand(cue)==0?left.position:right.position;
            int action=R26ActorAudio.Action(cue);
            if(action>=R26ActorAudio.FirstGrapple){
                stepAudio.ActionAt(traversal.ActorClip(R26ActorAudio.Grapple[action-R26ActorAudio.FirstGrapple]),at,.25118864f,35);return;
            }
            string profile=R24LanLoadout.Profile(R26ActorAudio.Catalog(cue));
            if(remoteSource==null||profile==null)return;
            string name=R26ActorAudio.Reload[action-1];
            if(profile=="awp"&&R26AwpAudio.Cue(name)>=0)return;
            var clip=remoteSource.WorldActionClip(profile,name,R26ActorAudio.Variant(cue));
            stepAudio.ActionAt(clip,at,R23Audio.MechanicalGain(profile),14,profile=="dt11"?Random.Range(.985f,1.015f):1);
        }
    }
}
#endif
