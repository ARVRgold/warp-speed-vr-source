#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable.AudioTraversal
{
    public sealed partial class R23TraversalAudio
    {
        readonly AudioSource[] actions=new AudioSource[12];
        int actionCursor;
        internal float ActorSfx{get{return sfxVolume;}}
        internal bool Audible(Vector3 at,float range)
        {
            return isActiveAndEnabled&&rig!=null&&rig.Head!=null&&rig.SessionFocused&&!rig.Paused&&
                Finite(at)&&(at-rig.Head.transform.position).sqrMagnitude<=range*range;
        }
        internal void ActionAt(AudioClip clip,Vector3 at,float gain,float range,float pitchScale=1,float minimum=1)
        {
            if(clip==null||!Audible(at,range)||sfxVolume<=0)return;
            int slot=actionCursor;
            for(int n=0;n<actions.Length;n++){int i=(actionCursor+n)%actions.Length;if(actions[i]==null||!actions[i].isPlaying){slot=i;break;}}
            var voice=actions[slot];
            if(voice==null)actions[slot]=voice=Voice(transform,"R26 player action "+slot,true);
            actionCursor=(slot+1)%actions.Length;voice.Stop();voice.transform.position=at;
            voice.minDistance=minimum;voice.maxDistance=range;voice.pitch=pitchScale;voice.volume=gain*sfxVolume;
            voice.clip=UI.R25LegacyPack.Resolve(clip);voice.Play();
        }
        internal void FlightLoop(ref AudioSource voice,Transform parent,Vector3 at,R23TraversalFrame frame)
        {
            AudioClip[] bank;
            if(frame.GlideGain<.00001f||!Audible(at,35)||!clips.TryGetValue("glide",out bank)||bank.Length==0){
                if(voice!=null&&voice.isPlaying)voice.Stop();return;
            }
            if(voice==null){voice=Voice(parent,"R26 remote glide",true);voice.minDistance=1;voice.maxDistance=35;voice.loop=true;}
            voice.transform.position=at;voice.volume=.27f*frame.GlideGain*sfxVolume;voice.pitch=frame.GlidePitch;
            if(!voice.isPlaying){voice.clip=UI.R25LegacyPack.Resolve(bank[0]);voice.Play();}
        }
        // Wave 7 (stream A): distance from the listener, NaN-safe (infinity when the rig is not ready).
        internal float EarDistance(Vector3 at)
        {
            if(rig==null||rig.Head==null||!Finite(at))return float.PositiveInfinity;
            return (at-rig.Head.transform.position).magnitude;
        }
        // Wave 7: wind rush for a remote player or bot, scaled by its real speed. Airborne from ~8 m/s, full by ~45 m/s;
        // skating a road or a ground boost (16+ m/s grounded) gets a lighter rush. Pitch rises with speed.
        // level is per-avatar state (smoothed 0..1). Uses the remote_wind bank (falls back to glide).
        internal void RemoteWind(ref AudioSource voice,Transform parent,Vector3 at,float speed,bool airborne,ref float level,float dt)
        {
            if(float.IsNaN(speed)||float.IsInfinity(speed))speed=0;
            float target=airborne?Mathf.SmoothStep(0,1,Mathf.Clamp01((speed-8)/37)):speed>16?.65f*Mathf.SmoothStep(0,1,Mathf.Clamp01((speed-16)/30)):0;
            level+=(target-level)*Mathf.Min(1,dt*4);if(level<.002f&&target<=0)level=0;
            float distance=EarDistance(at);
            AudioClip[] bank;
            if(level<=0||sfxVolume<=0||distance>R28SpatialMix.Wind.Max||!(clips.TryGetValue("remote_wind",out bank)&&bank.Length>0||clips.TryGetValue("glide",out bank)&&bank.Length>0)){
                if(voice!=null&&voice.isPlaying)voice.Stop();return;
            }
            if(voice==null){voice=Voice(parent,"R28 remote wind",true);R28SpatialMix.Apply(voice,R28SpatialMix.Wind);voice.loop=true;voice.dopplerLevel=R28SpatialMix.FlightDoppler;}
            voice.transform.position=at;voice.priority=R28SpatialMix.Priority(distance,80);
            voice.volume=.85f*level*sfxVolume;voice.pitch=.82f+.42f*Mathf.Clamp01(speed/70);
            if(!voice.isPlaying){voice.clip=UI.R25LegacyPack.Resolve(bank[0]);voice.time=(float)(pitch.NextDouble()*Mathf.Max(0,voice.clip.length-.1f));voice.Play();}
        }
        internal void StopActorActions(){foreach(var voice in actions)if(voice!=null&&voice.isPlaying)voice.Stop();}
    }
}
#endif
