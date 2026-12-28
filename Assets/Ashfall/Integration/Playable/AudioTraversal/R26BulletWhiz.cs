#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable.AudioTraversal
{
    // AUDIO20 BULLET-WHIZ. Near-miss whiz/crack for bullets from other players and from bots.
    // The flight owners (remote streaks in R26HandsWeapons.BulletTravel) already
    // advance each bullet along its ray every frame. They hand each frame's swept segment [d0,d1) to Segment().
    // The closest approach to the listener's head is solved analytically, so the cue fires on the frame the bullet
    // actually passes and sits at the closest point. No per-frame allocation, no physics query unless a bullet
    // really passes within Radius, a fixed voice pool, a global rate limit and a per-volley de-duplication.
    // Never played for own shots (callers only register remote flights) or for bullets that would hit the body.
    public sealed class R26BulletWhiz:MonoBehaviour
    {
        public const int VoiceCount=6;public const float Radius=17f,CrackRadius=3.2f; // Wave 7: 13.5/2.6 -> 17/3.2 m
        const float MinInterval=.035f,SameVolleyWindow=.09f,MaxLag=.25f;
        static readonly bool trace=System.Environment.GetEnvironmentVariable("ASHFALL_AUDIO_TRACE")=="1";
        readonly AudioSource[] voices=new AudioSource[VoiceCount];readonly double[] voiceStart=new double[VoiceCount];
        readonly Vector3[] passPoint=new Vector3[VoiceCount],passDirection=new Vector3[VoiceCount];
        readonly float[] passDuration=new float[VoiceCount];
        readonly AudioLowPassFilter[] filters=new AudioLowPassFilter[VoiceCount];
        readonly System.Random variation=new System.Random();
        readonly AudioClip[] crack=new AudioClip[3],whiz=new AudioClip[3];int cursor,built;
        long lastKey=-1;double lastKeyTime,lastPlay;float sfx=1;
        public int Played{get;private set;}public int CulledBody{get;private set;}public int CulledWorld{get;private set;}public int CulledRate{get;private set;}public int CulledLate{get;private set;}
        public Transform Ear;public float LastDistance{get;private set;}public Vector3 LastPoint{get;private set;}public bool Ready{get{return built>=6;}}
        public void SetSfxVolume(float value){sfx=float.IsNaN(value)?0:Mathf.Clamp01(value);}
        void Awake()
        {
            for(int i=0;i<VoiceCount;i++){
                var node=new GameObject("Bullet whiz voice "+i);node.transform.SetParent(transform,false);var v=node.AddComponent<AudioSource>();voices[i]=v;
                v.playOnAwake=false;v.loop=false;v.spatialBlend=1;v.rolloffMode=AudioRolloffMode.Linear;v.minDistance=1;v.maxDistance=20;v.dopplerLevel=0;v.priority=40;filters[i]=node.AddComponent<AudioLowPassFilter>();filters[i].lowpassResonanceQ=1;
            }
        }
        // One 32 kHz clip per frame until all six exist, so the synthesis never spikes a frame on Quest.
        void Update()
        {
            if(built<6){
                int i=built++;bool close=i<3;int variant=i%3;
                (close?crack:whiz)[variant]=R26SynthClips.ToClip((close?"whiz crack ":"whiz zip ")+variant,R26SynthClips.Whiz(close,variant));
            }
            double now=Time.unscaledTimeAsDouble;
            for(int i=0;i<VoiceCount;i++){
                float elapsed=(float)(now-voiceStart[i]);
                if(passDuration[i]<=0||elapsed>=passDuration[i])continue;
                var v=voices[i];v.transform.position=passPoint[i]+passDirection[i]*SweepOffset(elapsed*v.pitch);
            }
        }
        // Keep the audible movement near the pass. Pitch glide is baked into the mono clip.
        public static float SweepOffset(float clipTime){return Mathf.Clamp((clipTime-R26SynthClips.PassTime)*25,-.7f,3.5f);}
        // Wave 7: louder (incoming fire must read over your own gun) and tamer highs (lowpass ceiling 13 kHz -> 7.5 kHz).
        public static float Cutoff(float proximity){return Mathf.Lerp(1800,7500,proximity*proximity);}
        public static float Gain(float proximity,float speed){return Mathf.Min(1,(.3f+.7f*proximity)*1.3f*Mathf.Clamp(speed/820f,.85f,1.05f));}
        // origin/direction: unit ray of a hostile flight. d0..d1: the distance the bullet travelled during this frame.
        // speed: m/s. key: shooter+volley identity for de-duplication. world: also test the map for cover before the pass.
        public bool Segment(Vector3 origin,Vector3 direction,float d0,float d1,float speed,long key,Vector3 listener,bool world,int mask,string who=null)
        {
            if(built<6||d1<=d0)return false;
            Vector3 to=listener-origin;float s=Vector3.Dot(to,direction);
            if(s<d0||s>=d1)return false;
            Vector3 at=origin+direction*s;float dist=(listener-at).magnitude;
            if(dist>Radius)return false;
            double now=Time.unscaledTimeAsDouble;
            float lag=(d1-s)/Mathf.Max(1,speed);if(lag>MaxLag){CulledLate++;return false;}
            if(HitsBody(origin,direction,listener)){CulledBody++;if(trace)Debug.Log("[AUDIO20] WHIZ skipped: bullet passes through the body (a hit, not a near miss) who="+who+" key="+key+" dist="+dist.ToString("F2")+" culledBody="+CulledBody);return false;}
            if(now-lastPlay<MinInterval||key==lastKey&&now-lastKeyTime<SameVolleyWindow){CulledRate++;return false;}
            if(world&&s>.6f){RaycastHit hit;if(Physics.Raycast(origin,direction,out hit,Mathf.Max(0,s-.5f),mask,QueryTriggerInteraction.Ignore)){CulledWorld++;return false;}}
            int slot=-1;for(int n=0;n<VoiceCount;n++){int c=(cursor+n)%VoiceCount;if(!voices[c].isPlaying){slot=c;break;}}
            if(slot<0){slot=cursor;if(now-voiceStart[slot]<.06){CulledRate++;return false;}}
            cursor=(slot+1)%VoiceCount;lastPlay=lastKeyTime=now;lastKey=key;
            bool close=dist<CrackRadius;var clips=close?crack:whiz;var clip=clips[variation.Next(clips.Length)];
            float prox=Mathf.Clamp01(1-dist/Radius);
            float volume=Gain(prox,speed)*sfx;
            float pitch=Mathf.Clamp(.96f+(speed-700)*.00035f+(float)variation.NextDouble()*.14f-.07f,.78f,1.22f);
            var v=voices[slot];v.Stop();passPoint[slot]=at;passDirection[slot]=direction;
            v.transform.position=at+direction*SweepOffset(0);filters[slot].cutoffFrequency=Cutoff(prox);
            v.clip=clip;v.volume=Mathf.Clamp01(volume);v.pitch=pitch;v.Play();voiceStart[slot]=now;passDuration[slot]=clip.length/pitch;Played++;LastDistance=dist;LastPoint=at;
            if(trace)Debug.Log("[AUDIO20] WHIZ cue who="+who+" key="+key+" az="+Azimuth(at).ToString("F0")+" dist="+dist.ToString("F2")+" at="+at.ToString("F2")+" head="+listener.ToString("F2")+" speed="+speed.ToString("F0")+" lag="+lag.ToString("F3")+" vol="+v.volume.ToString("F2")+" pitch="+pitch.ToString("F2")+" clip="+clip.name+" played="+Played);
            return true;
        }
        float Azimuth(Vector3 point){if(Ear==null)return 0;Vector3 rel=Ear.InverseTransformPoint(point);return Mathf.Atan2(rel.x,rel.z)*Mathf.Rad2Deg;}
        // Same three-sphere body the host uses for hit tests (head, chest, hip). A ray through it is a hit, not a near miss.
        static bool HitsBody(Vector3 o,Vector3 d,Vector3 head)
        {
            return Passes(o,d,head,.22f)||Passes(o,d,head+Vector3.down*.45f,.33f)||Passes(o,d,head+Vector3.down*.92f,.31f);
        }
        static bool Passes(Vector3 o,Vector3 d,Vector3 c,float r){Vector3 m=c-o;float t=Vector3.Dot(m,d);if(t<0)return false;return (m-d*t).sqrMagnitude<r*r;}
        void OnDestroy(){foreach(var v in voices)if(v!=null)v.Stop();foreach(var c in crack)if(c!=null)Destroy(c);foreach(var c in whiz)if(c!=null)Destroy(c);}
    }
}
#endif
