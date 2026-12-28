#if UNITY_6000_0_OR_NEWER
using Ashfall.Core;
using Ashfall.Modules.WeaponHandling;
using UnityEngine;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    // 0.2.1 SCORCHLINE (campaign/speed/v021/beam/LOG.md): a held trigger sustains one continuous heat beam.
    // Gameplay stays the shared generic-gun path: the cell is a 60-76 round magazine drained at 12 ticks a second and
    // every tick is an ordinary accepted ballistic shot (damage, host authority, ammo sync all unchanged). To make the
    // tick count independent of frame rate, one frame's dt is split into sub-steps no longer than half a tick, so
    // WeaponHandling's one-shot-per-step cadence never drops a tick at low frame rates. The beam and its hum are pure
    // presentation: on while the trigger is held and the gun is ticking, off on the frame of release, empty cell,
    // swap, holster, pause, round reset or death.
    public sealed partial class R23HandsWeapons
    {
        internal const string ScorchId="scorch";
        bool IsScorch{get{return ActiveWeaponId==ScorchId;}}
        V021ScorchBeam scorchBeam;
        bool scorchLive;float scorchSinceTick=99f;int scorchTicksThisFrame;bool scorchClipBound;
        /// <summary>Ticks accepted by the last TickControls call (tests and telemetry).</summary>
        public int ScorchTicksLastFrame{get{return scorchTicksThisFrame;}}
        public int ScorchTicksTotal{get;private set;}
        public bool ScorchBeamVisible{get{return scorchBeam!=null&&scorchBeam.Visible;}}
        public bool ScorchBeamAudible{get{return scorchBeam!=null&&scorchBeam.Audible;}}
        public bool ScorchBeamLive{get{return scorchLive;}}
        public int ScorchIgnitions{get{return scorchBeam==null?0:scorchBeam.Ignitions;}}
        public Vector3 ScorchBeamEnd{get{return scorchBeam==null?Vector3.zero:scorchBeam.WorldEnd;}}

        // Sub-stepped round.Step: only the first sub-step may carry the reload/eject action.
        bool StepScorch(float dt,HandlingInput controls,bool action,bool suspended)
        {
            float interval=WeaponDefinition(ScorchId)!=null?WeaponDefinition(ScorchId).Interval:1f/V021ScorchBeam.TickRate;
            int steps=Mathf.Max(1,Mathf.CeilToInt(dt/(interval*.5f)-1e-4f));float part=dt/steps;
            scorchTicksThisFrame=0;
            for(int i=0;i<steps;i++){if(round.Step(part,controls,i==0&&action,suspended))scorchTicksThisFrame++;if(i==0)controls.Desktop=false;}
            ScorchTicksTotal+=scorchTicksThisFrame;
            if(scorchTicksThisFrame>0)scorchSinceTick=0;else scorchSinceTick+=dt;
            return scorchTicksThisFrame>0;
        }

        // Called once per TickControls frame for the scorch (after the round stepped). Release, empty cell, reload,
        // pause or death end the beam here, on the same frame, before any presentation runs.
        void UpdateScorchState(bool fire,bool wallBlocked,bool suspended)
        {
            bool was=scorchLive;
            scorchLive=IsScorch&&fire&&!wallBlocked&&!suspended&&Health>0&&Ammo>0&&!Reloading&&scorchSinceTick<1.6f/V021ScorchBeam.TickRate;
            if(!scorchLive)StopScorchBeam(was);
        }

        // Every accepted tick of the frame is one ballistic ray down the current aim (one per tick keeps damage equal to
        // the tick count at any frame rate). The usual per-shot crack is replaced by the beam hum.
        bool LaunchScorchTicks(R23ShotPose pose)
        {
            bool any=false;int ticks=Mathf.Max(1,scorchTicksThisFrame);
            for(int i=0;i<ticks;i++)any|=LaunchBullets(pose.Origin,new[]{pose.Forward},0f);
            Soundscape.R24SourceSoundscape.NotifyGunfire();
            if(scorchLive)PresentScorchBeam();
            return any;
        }

        void StopScorchBeam(bool tail)
        {
            bool wasOn=scorchBeam!=null&&scorchBeam.Visible;
            scorchLive=false;
            if(scorchBeam!=null)scorchBeam.Stop();
            if(tail&&wasOn&&audioCues!=null&&FeedbackAllowed)audioCues.Play(ScorchId,"beam_end",false);
        }

        V021ScorchBeam ScorchBeamView()
        {
            if(scorchBeam==null&&content!=null)scorchBeam=new V021ScorchBeam(content,"SCORCHLINE local beam",.55f);
            if(scorchBeam!=null&&!scorchClipBound&&audioCues!=null){var clip=audioCues.Clip(ScorchId,"beam");if(clip!=null){scorchBeam.SetClip(clip);scorchClipBound=true;}}
            if(scorchBeam!=null)scorchBeam.SetVolume(sfxVolume);
            return scorchBeam;
        }

        // LateUpdate and the tick both call this; it re-reads the live muzzle so the beam follows the hand every frame.
        void PresentScorchBeam()
        {
            if(!scorchLive||!IsScorch||!FeedbackAllowed||muzzle==null||head==null){if(scorchBeam!=null&&scorchBeam.Visible)StopScorchBeam(false);return;}
            var view=ScorchBeamView();if(view==null)return;
            Vector3 from=muzzle.position,dir=muzzle.forward;
            if(displayedPoseValid){var f=From(displayedShot.Forward);if(f.sqrMagnitude>.5f)dir=f.normalized;}
            RaycastHit hit;bool contact=FlightNearest(from,dir,V021ScorchBeam.Range,out hit);
            Vector3 to=contact?hit.point:from+dir*V021ScorchBeam.Range;
            view.Present(from,to,head.transform.position,contact,contact?hit.normal:Vector3.zero);
        }

        // Frame hook from LateUpdate: present while live, otherwise make sure nothing lingers (e.g. after a swap).
        void SyncScorchPresentation()
        {
            if(scorchLive&&IsScorch&&FeedbackAllowed)PresentScorchBeam();
            else if(scorchLive||scorchBeam!=null&&scorchBeam.Visible)StopScorchBeam(scorchLive&&!IsScorch);
        }

        internal AudioClip ScorchBeamClip{get{return audioCues==null?null:audioCues.Clip(ScorchId,"beam");}}
        internal float ScorchSfxVolume{get{return sfxVolume;}}
        void DisposeScorchBeam(){scorchLive=false;if(scorchBeam!=null){scorchBeam.Dispose();scorchBeam=null;}scorchClipBound=false;}
    }
}
#endif
