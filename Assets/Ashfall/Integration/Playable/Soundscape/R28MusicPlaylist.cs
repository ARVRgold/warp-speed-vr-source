#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using UnityEngine;
using UnityEngine.Networking;

namespace Ashfall.Integration.Playable.Soundscape
{
    // Wave 7 (stream A, playtest-1 item 5): the in-match playlist. Every match cues a fresh CC0 punk track from a
    // shuffle bag (never the same track twice in a row, including across sessions); a track that ends mid-match is
    // followed, after a short silence, by the next one. Tracks end on their own button, never a fade.
    // Files: StreamingAssets/PlayableR23/Soundscape/Playlist/playlist.json + *.ogg (tools/speed-audio/build_wave7_music.py).
    // Memory: one streaming Vorbis clip playing plus at most one preloaded. Owned and stepped by R24SourceSoundscape;
    // while it owns the score the original stems stay silent, and any load failure hands the score back to them.
    public sealed class R28MusicPlaylist:MonoBehaviour
    {
        [Serializable] sealed class Manifest {public int version=0;public Track[] tracks=null;}
        [Serializable] sealed class Track {public string id=null,file=null,title=null,artist=null;public float seconds=0;}
        const string LastKey="WarpSpeed.Music.LastTrack";const double Gap=2.2,Lead=.06,StalePause=12;
        Manifest manifest;AudioSource voice;AudioClip current,next;int currentIndex=-1,nextIndex=-1,lastIndex=-1;
        int[] bag;int bagCursor;System.Random random;UnityWebRequest pending;bool starting;
        bool enabledByVolume,nextLoading,playing,paused,cuePending,disposed;double startDsp,endDsp=-100,cueDsp,pausedAt,activeSince=-1;
        public string Failure {get;private set;}
        public bool Owns {get{return manifest!=null&&Failure==null&&!disposed;}}
        public int TracksStarted {get;private set;}
        public int Cues {get;private set;}
        public string CurrentId {get{return currentIndex>=0&&manifest!=null?manifest.tracks[currentIndex].id:null;}}
        public string CurrentTitle {get{return currentIndex>=0&&manifest!=null?manifest.tracks[currentIndex].title:null;}}
        public bool Playing {get{return playing;}}
        public AudioSource Voice {get{return voice;}}
        public void Initialize()
        {
            if(voice!=null)return;var child=new GameObject("Wave7 music playlist");child.transform.SetParent(transform,false);
            voice=child.AddComponent<AudioSource>();voice.playOnAwake=false;voice.loop=false;voice.spatialBlend=0;voice.dopplerLevel=0;voice.priority=4;voice.volume=0;
            random=new System.Random(unchecked(Environment.TickCount*397^(int)DateTime.UtcNow.Ticks));
        }
        // Called while the music bus is above zero; a muted session never touches the disk.
        public void Enable(){if(enabledByVolume||disposed)return;enabledByVolume=true;StartCoroutine(ReadManifest());}
        // A new match: the next track starts at dspStart (after the match-start sting), replacing whatever plays.
        public void Cue(double dspStart){if(disposed)return;cuePending=true;cueDsp=dspStart;Cues++;}
        // 0.3.0: the match songs are finished mixes, so HEAT opens a low-pass on them; a WARP cuts them for half a beat.
        AudioLowPassFilter heatFilter;
        public void SetGain(float gain)
        {
            if(voice==null)return;
            float cutoff=Speed.SpeedHeat.MusicCutoff;
            if(heatFilter==null&&cutoff<21000f){heatFilter=voice.gameObject.AddComponent<AudioLowPassFilter>();heatFilter.lowpassResonanceQ=1f;}
            if(heatFilter!=null){bool on=cutoff<21000f;if(heatFilter.enabled!=on)heatFilter.enabled=on;if(on)heatFilter.cutoffFrequency=cutoff;}
            // A filtered song loses level as well as edge; lift it a little so quiet HEAT is dull, not silent.
            if(voice.pitch!=Speed.SpeedRush.MusicPitch)voice.pitch=Speed.SpeedRush.MusicPitch;
            voice.volume=Mathf.Min(1f,gain*Speed.SpeedHeat.MusicGain*(cutoff<21000f?1.12f:1f));
        }
        public void Step(bool active,bool pauseStreams)
        {
            if(disposed||voice==null||manifest==null||Failure!=null)return;
            double now=UnityEngine.AudioSettings.dspTime;
            if(!active||pauseStreams)activeSince=-1;else if(activeSince<0)activeSince=now;
            if(pauseStreams){if(playing&&!paused){voice.Pause();paused=true;pausedAt=now;}return;}
            // A short pause (menu, respawn) resumes the same track; a long one (lobby between matches) or a pending
            // match cue ends it, so the old song never leaks into the next match's sting.
            if(paused){paused=false;if(cuePending||now-pausedAt>StalePause)EndTrack(now);else voice.UnPause();}
            if(playing&&!voice.isPlaying&&now>startDsp+.25)EndTrack(now);
            // A preloaded Begin can finish inside StartCoroutine itself. Assigning its
            // return value afterwards would overwrite the completion flag.
            if(starting||!active)return;
            if(cuePending){cuePending=false;starting=true;StartCoroutine(Begin(Math.Max(cueDsp,now+Lead)));return;}
            // Chain after the silence that follows a button; a fresh session also waits Gap so the match cue wins.
            if(!playing&&activeSince>=0&&now>endDsp+Gap&&now>activeSince+Gap){starting=true;StartCoroutine(Begin(now+Lead));return;}
            if(playing&&next==null&&!nextLoading){nextIndex=Pick();StartCoroutine(Preload(nextIndex));}
        }
        void EndTrack(double now){voice.Stop();voice.clip=null;Release(ref current);currentIndex=-1;playing=false;endDsp=now;}
        IEnumerator Begin(double at)
        {
            int index=nextIndex;AudioClip clip=null;
            if(next!=null&&index>=0){clip=next;next=null;nextIndex=-1;}
            else
            {
                while(nextLoading)yield return null;
                if(next!=null&&nextIndex>=0){index=nextIndex;clip=next;next=null;nextIndex=-1;}
                else{index=Pick();AudioClip loaded=null;yield return Load(index,c=>loaded=c);clip=loaded;}
            }
            if(clip==null||disposed||Failure!=null){starting=false;yield break;}
            voice.Stop();voice.clip=null;Release(ref current);
            double now=UnityEngine.AudioSettings.dspTime;if(at<now+Lead)at=now+Lead;
            current=clip;currentIndex=index;lastIndex=index;voice.clip=clip;voice.timeSamples=0;voice.PlayScheduled(at);
            startDsp=at;playing=true;TracksStarted++;starting=false;
            try{PlayerPrefs.SetString(LastKey,manifest.tracks[index].id);}catch(Exception){}
            Debug.LogFormat("R28 MUSIC track={0} title=\"{1}\" length={2:F1}s start={3:F3} paused={4}",manifest.tracks[index].id,manifest.tracks[index].title,clip.length,at,paused);
        }
        IEnumerator Preload(int index)
        {
            nextLoading=true;AudioClip loaded=null;yield return Load(index,c=>loaded=c);nextLoading=false;
            if(disposed||nextIndex!=index){if(loaded!=null)Destroy(loaded);yield break;}
            next=loaded;if(next==null)nextIndex=-1;
        }
        IEnumerator Load(int index,Action<AudioClip> accept)
        {
            var track=manifest.tracks[index];
            if(string.IsNullOrEmpty(track.file)||track.file.IndexOf('/')>=0||track.file.IndexOf('\\')>=0||track.file.Contains("..")){Fail("bad track file name");accept(null);yield break;}
            using(var request=UnityWebRequestMultimedia.GetAudioClip(Url(track.file),AudioType.OGGVORBIS))
            {
                var handler=request.downloadHandler as DownloadHandlerAudioClip;if(handler!=null){handler.streamAudio=true;}
                request.timeout=30;pending=request;yield return request.SendWebRequest();if(pending==request)pending=null;
                if(request.result!=UnityWebRequest.Result.Success){Fail(track.file+": "+request.error);accept(null);yield break;}
                AudioClip clip=null;try{clip=DownloadHandlerAudioClip.GetContent(request);}catch(Exception e){Fail(track.file+": "+e.Message);}
                if(clip==null||clip.length<1){if(clip!=null)Destroy(clip);Fail(track.file+": no audio");accept(null);yield break;}
                clip.name=track.id;accept(clip);
            }
        }
        IEnumerator ReadManifest()
        {
            using(var request=UnityWebRequest.Get(Url("playlist.json")))
            {
                request.timeout=30;pending=request;yield return request.SendWebRequest();if(pending==request)pending=null;
                if(request.result!=UnityWebRequest.Result.Success){Fail("playlist.json: "+request.error);yield break;}
                Manifest parsed=null;try{parsed=JsonUtility.FromJson<Manifest>(request.downloadHandler.text);}catch(Exception e){Fail("playlist.json: "+e.Message);yield break;}
                if(parsed==null||parsed.version!=1||parsed.tracks==null||parsed.tracks.Length==0){Fail("playlist.json: no tracks");yield break;}
                manifest=parsed;bag=new int[manifest.tracks.Length];bagCursor=bag.Length;
                string last="";try{last=PlayerPrefs.GetString(LastKey,"");}catch(Exception){}
                for(int i=0;i<manifest.tracks.Length;i++)if(manifest.tracks[i].id==last)lastIndex=i;
            }
        }
        // Shuffle bag: every track once per round of the bag, and the first of a new round is never the last played.
        int Pick()
        {
            if(bagCursor>=bag.Length)
            {
                for(int i=0;i<bag.Length;i++)bag[i]=i;
                for(int i=bag.Length-1;i>0;i--){int j=random.Next(i+1);int t=bag[i];bag[i]=bag[j];bag[j]=t;}
                if(bag.Length>1&&bag[0]==lastIndex){int j=1+random.Next(bag.Length-1);int t=bag[0];bag[0]=bag[j];bag[j]=t;}
                bagCursor=0;
            }
            int pick=bag[bagCursor++];
            if(pick==lastIndex&&bag.Length>1&&bagCursor<bag.Length){int t=bag[bagCursor];bag[bagCursor]=pick;pick=t;}
            return pick;
        }
        void Fail(string message)
        {
            Failure=message;Debug.LogWarning("R28 music playlist unavailable, falling back to the original stems: "+message,this);
            if(voice!=null){voice.Stop();voice.clip=null;}playing=false;Release(ref current);Release(ref next);
        }
        static string Url(string file){string path=Application.streamingAssetsPath+"/PlayableR23/Soundscape/Playlist/"+file;return path.Contains("://")?path:new Uri(path).AbsoluteUri;}
        void Release(ref AudioClip clip){if(clip!=null){Destroy(clip);clip=null;}}
        public void Shutdown()
        {
            if(disposed)return;disposed=true;StopAllCoroutines();if(pending!=null){pending.Abort();pending=null;}
            if(voice!=null){voice.Stop();voice.clip=null;}playing=false;Release(ref current);Release(ref next);
        }
        void OnDestroy(){Shutdown();if(voice!=null)Destroy(voice.gameObject);}
    }
}
#endif
