#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.HandsWeapons;
namespace Ashfall.Integration.Playable.Vehicles
{
    // r20 VEHICLES20 (REMOTE-VEHICLE-SOUND): one engine/rotor/tread loop per vehicle, heard by every player near it.
    // Why r19 was silent for non-drivers: each presentation started its own clip-loading coroutine in Initialize(), then Show() could
    // deactivate the GameObject (not visible yet / health 0), which kills a running coroutine for good, so the clip never loaded; the
    // voices were also -22..-25 dB on clips whose RMS is already -20 dBFS, with logarithmic roll-off from 1 m, i.e. inaudible past a few metres.
    // Here the clips live in a static cache loaded by a persistent runner (never deactivated), with a procedural fallback if the file is missing.
    // State comes only from what every peer already sees: occupied (replicated rider), displayed speed, replicated collective, health.
    public sealed class R26VehicleAudio:MonoBehaviour
    {
        public const int MaxAudible=3;
        public const float SpoolUp=1.2f,SpoolDown=2f;
        sealed class Spec{internal string Key,SecondKey;internal float Db,Min,Max;}
        static readonly Dictionary<string,AudioClip> clips=new Dictionary<string,AudioClip>();
        static readonly Dictionary<string,string> sources=new Dictionary<string,string>();
        static readonly List<R26VehicleAudio> active=new List<R26VehicleAudio>();
        static readonly List<R26VehicleAudio> ranked=new List<R26VehicleAudio>();
        static Runner runner;static Transform listener;static float nextListener,nextArbitrate;
        public static bool Ready{get;private set;}
        public static string ClipSource(string key){string s;return sources.TryGetValue(key,out s)?s:"pending";}
        static readonly string[][] Files={
            new[]{"rotor","Expansion/Audio/helicopter/rotor-loop.wav"},new[]{"tank","Expansion/Audio/tank/engine-loop.wav"},
            new[]{"bike-idle","Expansion/Audio/vehicle/engine-idle-loop.wav"},new[]{"bike-rev","Expansion/Audio/vehicle/engine-rev-loop.wav"}};
        static Spec SpecFor(string kind)
        {
            if(kind=="helicopter")return new Spec{Key="rotor",Db=-12,Min=8,Max=150};
            if(kind=="tank")return new Spec{Key="tank",Db=-4,Min=6,Max=90};
            return new Spec{Key="bike-idle",SecondKey="bike-rev",Db=-6,Min=3,Max=50};
        }
        // Persistent and never deactivated, so a clip load can never be killed by a vehicle view hiding itself.
        sealed class Runner:MonoBehaviour
        {
            void Start(){StartCoroutine(LoadAll());}
            IEnumerator LoadAll()
            {
                var bank=new R24ItemAudio();
                foreach(var f in Files)yield return bank.LoadOptional(f[0],f[1]);
                foreach(var f in Files){var clip=bank.Clip(f[0]);if(clip!=null){clips[f[0]]=clip;sources[f[0]]="file";}else{clips[f[0]]=Synth(f[0]);sources[f[0]]="synth";}}
                Ready=true;
            }
        }
        static void EnsureRunner()
        {
            if(runner!=null)return;
            var go=new GameObject("R26 vehicle audio loader");go.hideFlags=HideFlags.HideAndDontSave;if(Application.isPlaying)DontDestroyOnLoad(go); // edit-mode tools (V020VehiclePhotos) build presentations too
            runner=go.AddComponent<Runner>();
        }
        // Lets other vehicle views load their own one-shots without the coroutine dying when the view hides itself.
        public static void RunDetached(IEnumerator routine){EnsureRunner();runner.StartCoroutine(routine);}
        // Pure procedural fallbacks (loop-safe: every tone has a whole number of cycles in the clip).
        public static AudioClip Synth(string key)
        {
            int rate=24000;float seconds=key=="rotor"?2f:1f;int n=(int)(rate*seconds);var data=new float[n];
            uint seed=2463534242u;float low=0,peak=.0001f;
            for(int i=0;i<n;i++){
                float t=i/(float)rate;seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;float noise=((seed&0xffff)/32768f)-1;low+=(noise-low)*.22f;
                float v;
                if(key=="rotor"){float p=t*10-Mathf.Floor(t*10);float slap=low*Mathf.Exp(-p*16)*3.2f;v=slap+.22f*Mathf.Sin(2*Mathf.PI*95*t)+.1f*Mathf.Sin(2*Mathf.PI*190*t)+.04f*Mathf.Sin(2*Mathf.PI*760*t)*(.6f+.4f*Mathf.Sin(2*Mathf.PI*5*t));}
                else{float f0=key=="tank"?40:key=="bike-idle"?120:240;int harmonics=key=="tank"?6:4;v=0;for(int k=1;k<=harmonics;k++)v+=Mathf.Sin(2*Mathf.PI*f0*k*t+k*1.3f)/k;v*=.32f*(1+.22f*Mathf.Sin(2*Mathf.PI*8*t));v+=low*(key=="tank"?.55f:key=="bike-idle"?.18f:.3f);}
                data[i]=v;peak=Mathf.Max(peak,Mathf.Abs(v));
            }
            float scale=.8f/peak;for(int i=0;i<n;i++)data[i]*=scale;
            var clip=AudioClip.Create("R26 synth "+key,n,1,rate,false);clip.SetData(data,0);return clip;
        }
        public static R26VehicleAudio Attach(GameObject host,string kind)
        {EnsureRunner();var a=host.AddComponent<R26VehicleAudio>();a.Setup(kind);return a;}
        Spec spec;string kind;AudioSource main,second;
        float spool,target,collective,speed,distance=999,mainGain,secondGain;Vector3 lastAt;bool haveLast,allowed=true,occupied,voiced;
        void Setup(string vehicleKind)
        {
            kind=vehicleKind;spec=SpecFor(kind);mainGain=Mathf.Pow(10,spec.Db/20);
            main=Voice("R26 vehicle engine");if(spec.SecondKey!=null){second=Voice("R26 vehicle engine rev");secondGain=mainGain;}
        }
        AudioSource Voice(string name)
        {
            var go=new GameObject(name);go.transform.SetParent(transform,false);var v=go.AddComponent<AudioSource>();
            v.playOnAwake=false;v.loop=true;v.spatialBlend=1;v.dopplerLevel=0;v.rolloffMode=AudioRolloffMode.Logarithmic;v.minDistance=spec.Min;v.maxDistance=spec.Max;v.priority=100;v.volume=0;return v;
        }
        public void Drive(bool isOccupied,float collectiveInput,bool alive)
        {occupied=isOccupied&&alive;target=occupied?1:0;collective=Mathf.Clamp(collectiveInput,-1,1);}
        void OnEnable(){if(!active.Contains(this))active.Add(this);haveLast=false;}
        void OnDisable(){active.Remove(this);Halt();}
        void OnDestroy(){active.Remove(this);}
        void Halt(){if(voiced){if(main!=null)main.Stop();if(second!=null)second.Stop();voiced=false;}}
        static void FindListener()
        {
            if(listener!=null||Time.unscaledTime<nextListener)return;nextListener=Time.unscaledTime+1;
            var l=FindAnyObjectByType<AudioListener>();if(l!=null)listener=l.transform;else if(Camera.main!=null)listener=Camera.main.transform;
        }
        // At most MaxAudible vehicles voice at once, the nearest ones. Runs a few times a second for a handful of entries.
        static void Arbitrate()
        {
            ranked.Clear();
            foreach(var a in active)if(a!=null&&a.spool>.02f){int i=ranked.Count;ranked.Add(a);while(i>0&&ranked[i-1].distance>a.distance){ranked[i]=ranked[i-1];i--;}ranked[i]=a;}
            for(int i=0;i<ranked.Count;i++)ranked[i].allowed=i<MaxAudible;
        }
        void Update()
        {
            if(!voiced&&target<=0&&spool<=.02f){haveLast=false;return;}// parked and silent: no work at all
            float dt=Mathf.Min(.1f,Time.unscaledDeltaTime);if(dt<=0)return;
            var p=transform.position;
            if(haveLast){float v=(p-lastAt).magnitude/dt;speed=v<80?Mathf.Lerp(speed,v,1-Mathf.Exp(-dt/.25f)):0;}
            lastAt=p;haveLast=true;
            spool=Mathf.MoveTowards(spool,target,dt/(target>spool?SpoolUp:SpoolDown));
            FindListener();distance=listener==null?0:(p-listener.position).magnitude;
            if(Time.unscaledTime>=nextArbitrate){nextArbitrate=Time.unscaledTime+.25f;Arbitrate();}
            bool want=Ready&&spool>.02f&&allowed&&distance<spec.Max*1.15f;
            if(!want){Halt();if(spool<=.02f)allowed=true;return;}
            voiced=true;Run(main,spec.Key);
            float s01=Mathf.Clamp01(speed/(kind=="helicopter"?18f:kind=="tank"?8f:50f));
            if(kind=="helicopter"){main.pitch=Mathf.Clamp(.45f+.85f*spool+s01*.12f+collective*.08f,.4f,1.6f);main.volume=mainGain*Mathf.Pow(spool,1.5f)*(.8f+.2f*s01);}
            else if(kind=="tank"){main.pitch=Mathf.Clamp(.6f+.1f*spool+Mathf.Min(speed,12)/14f,.5f,1.6f);main.volume=mainGain*spool*(.55f+.45f*s01);}
            else{main.pitch=(.7f+speed/50)*.9f+.1f;main.volume=mainGain*spool;Run(second,spec.SecondKey);second.pitch=.6f+speed/40;second.volume=secondGain*s01*.5f*spool;}
        }
        void Run(AudioSource v,string key)
        {
            if(v==null)return;AudioClip clip;if(!clips.TryGetValue(key,out clip)||clip==null)return;
            if(v.clip==null)v.clip=clip;if(!v.isPlaying){v.time=UnityEngine.Random.value*Mathf.Max(0,clip.length-.01f);v.Play();}
        }
        public bool Playing{get{return main!=null&&main.isPlaying;}}
        public float Spool{get{return spool;}}
        public float Distance{get{return distance;}}
        public string Report()
        {
            var c=System.Globalization.CultureInfo.InvariantCulture;
            return "kind="+kind+" ready="+Ready+" clip="+(main!=null&&main.clip!=null?main.clip.name+"("+ClipSource(spec.Key)+")":"none")+" playing="+Playing+" vol="+(main==null?0:main.volume).ToString("F3",c)+" pitch="+(main==null?0:main.pitch).ToString("F2",c)+
                " spool="+spool.ToString("F2",c)+" speed="+speed.ToString("F1",c)+" dist="+distance.ToString("F1",c)+" allowed="+allowed+" occupied="+occupied+" spatial="+(main!=null&&main.spatialBlend>.99f)+" min="+spec.Min+" max="+spec.Max;
        }
    }
}
#endif
