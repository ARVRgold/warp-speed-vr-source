#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.Security.Cryptography;
using UnityEngine;
using UnityEngine.Networking;
using Ashfall.Integration.Playable.Bots;

namespace Ashfall.Integration.Playable.Soundscape
{
    // Original music.gd + missing environmental portion of ambience.gd. Existing
    // traversal retains ownership of footsteps, climbing, impacts and glide SFX.
    // No listener, audio-driver, input or movement ownership is introduced.
    public sealed class R24SourceSoundscape:MonoBehaviour
    {
        [Serializable] sealed class Manifest {public int version=0;public ClipRow[] clips=null;}
        [Serializable] sealed class ClipRow {public string kind=null,file=null,sha256=null,pcmSha256=null;public int variant=0,channels=0,rate=0,frames=0,bytes=0;}
        readonly R24MusicState musicState=new R24MusicState();readonly R24AmbienceState ambienceState=new R24AmbienceState();
        readonly Dictionary<string,AudioClip> clips=new Dictionary<string,AudioClip>();readonly List<AudioClip> resources=new List<AudioClip>();
        AudioSource wind,creak;R23VRRig rig;Manifest manifest;
        readonly System.Random random=new System.Random(71731);
        bool disposed,ambienceLoading,wasActive;
        float musicVolume,ambienceVolume;int creakVariant;ContentRequest pending;string currentMap;
        R28MusicPlaylist playlist; // the match music; the three looped stems it replaced went in 0.5.2 (22 MB, always muted)
        public R28MusicPlaylist Playlist {get{return playlist;}}
        public void CueMatchMusic(double dspStart){if(playlist!=null)playlist.Cue(dspStart);}
        public string Failure {get;private set;}
        public bool AmbienceReady {get;private set;}
        public bool ManifestReady {get{return manifest!=null;}}
        public int LoadedClipCount {get{return resources.Count;}}
        public int CreaksPlayed {get;private set;}
        public int ShelterQueries {get;private set;}
        public bool Sheltered {get;private set;}
        public bool Active {get;private set;}
        public float MusicVolume {get{return musicVolume;}}
        public float AmbienceVolume {get{return ambienceVolume;}}
        public float WindDb {get;private set;}=-25;
        public R24MusicFrame MusicMix {get;private set;}
        public double VirtualMusicSeconds {get{return musicState.PlaybackSeconds;}}
        public void Initialize(R23VRRig player)
        {
            if(rig!=null||player==null)throw new ArgumentException("One soundscape rig");rig=player;
            wind=Voice("Original world wind",false);wind.loop=true;
            creak=Voice("Original environmental creak",true);creak.minDistance=0;creak.maxDistance=35;creak.rolloffMode=AudioRolloffMode.Custom;creak.SetCustomCurve(AudioSourceCurveType.CustomRolloff,CreakCurve());
            playlist=gameObject.AddComponent<R28MusicPlaylist>();playlist.Initialize();
            StartCoroutine(Guard(ReadManifest()));
        }
        static AnimationCurve CreakCurve(){var points=R24KestrelAudioRules.AttenuationCurvePoints(10,35,-21,-21);var keys=new Keyframe[points.Length];for(int i=0;i<keys.Length;i++)keys[i]=new Keyframe(points[i].Time,points[i].Gain,points[i].InTangent,points[i].OutTangent);return new AnimationCurve(keys);}
        AudioSource Voice(string name,bool spatial)
        {var go=new GameObject(name);go.transform.SetParent(transform,false);var voice=go.AddComponent<AudioSource>();voice.playOnAwake=false;voice.spatialBlend=spatial?1:0;voice.dopplerLevel=0;voice.volume=0;return voice;}
        public void SetVolumes(float musicGain,float ambienceGain)
        {
            if(!R24MusicState.Finite(musicGain)||!R24MusicState.Finite(ambienceGain))throw new ArgumentOutOfRangeException("source bus volume");
            musicVolume=Mathf.Clamp01(musicGain);ambienceVolume=Mathf.Clamp01(ambienceGain);ApplyGains();MaybeLoad();
        }
        public void Step(float dt,bool active,string mapId,Transform mapFrame,float detection,bool extracting=false,bool raceScore=false)
        {
            R24MusicState.Validate(dt);if(disposed||rig==null)return;Active=active;
            bool matchMusic=active&&!raceScore;
            MusicMix=musicState.Step(dt,detection,extracting,!matchMusic,false);
            MaybeLoad();if(playlist!=null)playlist.Step(matchMusic,MusicMix.PauseStreams);
            if(active&&ambienceState.ShelterQueryDue(dt)){Sheltered=Physics.Raycast(rig.transform.position+Vector3.up*1.7f,Vector3.up,7,(1<<0)|(1<<8),QueryTriggerInteraction.Ignore);ShelterQueries++;}
            var environment=ambienceState.Step(dt,active,rig.transform.position.y,Sheltered);WindDb=environment.WindDb;
            currentMap=mapId;
            if(AmbienceReady&&active){
                if(!wind.isPlaying)wind.Play();
                if(environment.Creak&&ambienceVolume>0){creak.Stop();creak.transform.position=rig.transform.position+new Vector3(Random(-12,12),Random(3,9),-Random(-16,8));creak.pitch=Random(.85f,1.12f);creak.clip=clips["creak/"+creakVariant++%3];creak.Play();CreaksPlayed++;}
            }else if(wasActive||!active){wind.Stop();creak.Stop();creak.clip=null;}
            wasActive=active;ApplyGains();
        }
        // Wave 7 (stream A, playtest-1 item 4): the score sits under the weapons. MusicTrim lowers it 2.5 dB and every
        // shot you fire ducks it a further ~4 dB for a moment (hold 0.12 s, release ~0.8 s). Static: no allocation.
        public const float MusicTrim=.75f,GunfireDuck=.38f;
        static double lastGunfire=-100;
        public static void NotifyGunfire(){lastGunfire=Time.unscaledTimeAsDouble;}
        public static float GunfireDuckGain(){double t=Time.unscaledTimeAsDouble-lastGunfire;if(t<0)t=0;float d=t<.12?1f:(float)Math.Exp(-(t-.12)/.8);return 1-GunfireDuck*d;}
        void ApplyGains()
        {
            if(wind!=null)wind.volume=Mathf.Pow(10,WindDb/20)*ambienceVolume;if(creak!=null)creak.volume=Mathf.Pow(10,-21/20f)*ambienceVolume;
            float score=musicVolume*MusicTrim*GunfireDuckGain()*Speed.SpeedVoice.MusicGain;
            if(playlist!=null)playlist.SetGain((MusicMix.Exploration+MusicMix.Combat+MusicMix.Extraction)*score);
        }
        IEnumerator ReadManifest()
        {
            byte[] bytes=null;yield return Read("audio.json",b=>bytes=b);manifest=JsonUtility.FromJson<Manifest>(System.Text.Encoding.UTF8.GetString(bytes));
            if(manifest==null||manifest.version!=1||manifest.clips==null||manifest.clips.Length!=4)throw new InvalidOperationException("Source soundscape manifest");MaybeLoad();
        }
        void MaybeLoad()
        {
            if(!disposed&&rig!=null&&musicVolume>0&&playlist!=null)playlist.Enable();
            if(disposed||rig==null||manifest==null||Failure!=null)return;
            // Start preparing when the user enables a channel, including while
            // its settings page is paused. Zero/default channels allocate no PCM.
            if(ambienceVolume>0&&!AmbienceReady&&!ambienceLoading){ambienceLoading=true;StartCoroutine(Guard(LoadAmbience()));}
        }
        IEnumerator LoadAmbience()
        {
            foreach(var row in manifest.clips){byte[] bytes=null;yield return Read(row.file,b=>bytes=b);
                if(bytes.Length!=row.bytes||Sha(bytes,0,bytes.Length)!=row.sha256)throw new InvalidOperationException("Source soundscape file identity: "+row.file);
                var decoded=R24Pcm16Wave.Decode(bytes,false);if(decoded.Channels!=row.channels||decoded.Rate!=row.rate||decoded.Frames!=row.frames||Sha(bytes,decoded.DataOffset,decoded.DataBytes)!=row.pcmSha256)throw new InvalidOperationException("Source soundscape PCM identity: "+row.file);
                var clip=AudioClip.Create(row.file,decoded.Frames,decoded.Channels,decoded.Rate,false);resources.Add(clip);
                // Bound conversion/upload per loader frame rather than decoding
                // and copying an entire stereo score stem in a gameplay tick.
                const int chunkFrames=32768;float[] samples=null;
                for(int frame=0;frame<decoded.Frames;){int count=Mathf.Min(chunkFrames,decoded.Frames-frame);if(samples==null||samples.Length!=count*decoded.Channels)samples=new float[count*decoded.Channels];decoded.ReadFrames(bytes,frame,samples);if(!clip.SetData(samples,frame))throw new InvalidOperationException("Source soundscape PCM upload");frame+=count;yield return null;}
                clips.Add(row.kind+"/"+row.variant,clip);
            }
            wind.clip=clips["wind/0"];AmbienceReady=true;ambienceLoading=false;
        }
        IEnumerator Read(string file,Action<byte[]> accept)
        {
            if(file.IndexOf('/')>=0||file.IndexOf('\\')>=0||file.Contains(".."))throw new ArgumentException("Source soundscape basename");string url=Application.streamingAssetsPath+"/PlayableR23/Soundscape/"+file;if(!url.Contains("://"))url=new Uri(url).AbsoluteUri;
            using(var request=ContentRequest.Get(url)){request.timeout=30;pending=request;try{yield return request.SendWebRequest();if(request.result!=UnityWebRequest.Result.Success)throw new InvalidOperationException(file+": "+request.error);accept(request.downloadHandler.data);}finally{if(pending==request)pending=null;}}
        }
        IEnumerator Guard(IEnumerator work)
        {
            var stack=new Stack<IEnumerator>();stack.Push(work);try{while(stack.Count>0){object value;try{var top=stack.Peek();if(!top.MoveNext()){var done=stack.Pop()as IDisposable;if(done!=null)done.Dispose();continue;}value=top.Current;}catch(Exception e){Failure=e.ToString();Debug.LogWarning("Source soundscape unavailable: "+Failure,this);yield break;}var nested=value as IEnumerator;if(nested!=null)stack.Push(nested);else yield return value;}}
            finally{while(stack.Count>0){var done=stack.Pop()as IDisposable;if(done!=null)done.Dispose();}}
        }
        static string Sha(byte[] bytes,int offset,int count){using(var sha=SHA256.Create())return BitConverter.ToString(sha.ComputeHash(bytes,offset,count)).Replace("-","").ToLowerInvariant();}
        float Random(float minimum,float maximum){return minimum+(float)random.NextDouble()*(maximum-minimum);}
        public bool TryReadClip(string key,out AudioClip clip){return clips.TryGetValue(key,out clip);}
        public AudioSource ReadWindVoice(){return wind;}
        public AudioSource ReadCreakVoice(){return creak;}
        public void SuspendEnvironment(){Active=wasActive=false;if(wind!=null)wind.Stop();if(creak!=null){creak.Stop();creak.clip=null;}}
        public void Shutdown()
        {
            if(disposed)return;disposed=true;StopAllCoroutines();if(playlist!=null)playlist.Shutdown();foreach(var voice in GetComponentsInChildren<AudioSource>(true)){voice.Stop();voice.clip=null;}
            foreach(var clip in resources)if(clip!=null)Destroy(clip);resources.Clear();clips.Clear();AmbienceReady=Active=false;
        }
        void OnDestroy(){Shutdown();}
    }
}
#endif
