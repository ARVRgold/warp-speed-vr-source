#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Networking;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    // Source WAV routes, including explicitly attributed original procedural cue bakes.
    internal sealed partial class R23Audio : IDisposable
    {
        [Serializable] sealed class Manifest { public Cue[] cues=null; }
        [Serializable] sealed class Cue { public string weapon=null,action=null;public string[] files=null; }
        readonly Dictionary<string,AudioClip[]> clips=new Dictionary<string,AudioClip[]>();
        // 0.5.2: one copy of every sound for all guns, in the hands and in the lobby gallery (which held 38 copies of each).
        static readonly Dictionary<string,AudioClip> bank=new Dictionary<string,AudioClip>(StringComparer.Ordinal);static Manifest shared;
        readonly List<GameObject> voices=new List<GameObject>();
        readonly Dictionary<AudioSource,float> sourceGains=new Dictionary<AudioSource,float>();
        float sfxVolume=1;
        internal Action<byte> AwpCuePlayed;
        readonly AudioSource[] shots=new AudioSource[16]; // 16 so reverb tails (to ~1.9 s) fade out before a voice is reused in automatic fire
        readonly AudioSource mechanical,feedback;readonly AudioSource[] playerHurt;readonly R24PlayerHurtCueRules hurtSlots=new R24PlayerHurtCueRules();
        int cursor,variant;readonly System.Random dt11MechanicalPitch=new System.Random();
        public R23Audio(Transform weapon,Transform muzzle,Transform actualPlayerAudioRoot=null) {
            for(int i=0;i<shots.Length;i++)shots[i]=Voice(muzzle,"R23 source shot voice "+i,85,2,.3548f,true);
            mechanical=Voice(weapon,"R23 source reload voice",14,1,.1995f,true);
            feedback=Voice(weapon,"R23 source hit feedback",14,1,.1995f,false);
            playerHurt=new AudioSource[actualPlayerAudioRoot==null?0:R24PlayerHurtCueRules.VoiceCount];for(int i=0;i<playerHurt.Length;i++)playerHurt[i]=Voice(actualPlayerAudioRoot,"Actor source hurt cue "+i,14,1,R24PlayerHurtCueRules.SourceGain,false);
        }
        AudioSource Voice(Transform parent,string name,float maximum,float minimum,float volume,bool spatial) {
            var go=new GameObject(name);go.transform.SetParent(parent,false);voices.Add(go);var source=go.AddComponent<AudioSource>();source.playOnAwake=false;source.loop=false;source.spatialBlend=spatial?1:0;source.rolloffMode=AudioRolloffMode.Logarithmic;source.maxDistance=maximum;source.minDistance=minimum;sourceGains.Add(source,volume);source.volume=volume*sfxVolume;return source;
        }
        public void SetSfxVolume(float value) { sfxVolume=Mathf.Clamp01(value);foreach(var pair in sourceGains)if(pair.Key!=null)R26AwpAudio.SetVolume(pair.Key,pair.Value*sfxVolume); }
        static string Url(string name) { string path=Application.streamingAssetsPath+"/PlayableR23/HandsWeapons/"+name;return path.Contains("://")?path:new Uri(path).AbsoluteUri; }
        public IEnumerator Load(string profile=null) {
            var manifest=shared;
            if(manifest==null)using(var request=ContentRequest.Get(Url("audio.json"))) {
                yield return request.SendWebRequest();
                if(request.result!=UnityWebRequest.Result.Success){Debug.LogWarning("R23 source audio manifest unavailable: "+request.error);yield break;}
                shared=manifest=JsonUtility.FromJson<Manifest>(request.downloadHandler.text);
            }
            foreach(var cue in manifest.cues) {
                if(profile!=null&&!string.IsNullOrEmpty(cue.weapon)&&cue.weapon!=profile)continue;
                var loaded=new List<AudioClip>();
                foreach(var file in cue.files)
                {
                    AudioClip clip;if(bank.TryGetValue(file,out clip)&&clip!=null){loaded.Add(clip);continue;}
                    using(var request=UnityWebRequestMultimedia.GetAudioClip(Url(file),AudioType.WAV)) {
                        yield return request.SendWebRequest();
                        if(request.result!=UnityWebRequest.Result.Success){Debug.LogWarning("R23 source audio "+file+": "+request.error);continue;}
                        // Two guns may ask for the same sound at the same time: the first one in stays.
                        if(!bank.TryGetValue(file,out clip)||clip==null){clip=Ashfall.Integration.Playable.UI.R25LegacyPack.Decoded(request);clip.name=file;bank[file]=clip;}loaded.Add(clip);
                    }
                }
                clips.Add(cue.weapon+"/"+cue.action,loaded.ToArray());
            }
        }
        public void Play(string weapon,string action,bool shot) {
            if(string.IsNullOrEmpty(action))return;
            AudioClip[] choices;if(!clips.TryGetValue(weapon+"/"+action,out choices)&&!clips.TryGetValue("/"+action,out choices))return;
            if(choices.Length==0)return;bool hurt=!shot&&action=="hurt"&&playerHurt.Length>0;var source=shot?shots[cursor++%shots.Length]:hurt?playerHurt[hurtSlots.NextSlot()]:(action=="hit"||action=="hurt"?feedback:mechanical);
            int awpCue=!shot&&weapon=="awp"?R26AwpAudio.Cue(action):-1;
            float gain=awpCue>=0?R26AwpAudio.CueGain:hurt?R24PlayerHurtCueRules.SourceGain:shot?(weapon=="m60"||weapon=="dt11"?.8912509f:weapon=="awp"?1f:.7079458f):MechanicalGain(weapon);sourceGains[source]=gain;source.volume=gain*sfxVolume;source.pitch=weapon=="dt11"&&!shot&&!hurt&&action!="hit"?.985f+(float)dt11MechanicalPitch.NextDouble()*.03f:1;if(shot)source.maxDistance=weapon=="awp"?120:85;int picked=variant++%choices.Length;source.Stop();source.clip=Ashfall.Integration.Playable.UI.R25LegacyPack.Resolve(choices[picked]);if(awpCue>=0)source.PlayDelayed(R26AwpAudio.CueDelay);else source.Play();
            if(source==mechanical&&awpCue<0&&WorldReload!=null)WorldReload(weapon,action,picked,source.transform.position);
            // Wave 7 (stream A): your own gun +6 dB (m60/dt11 +4, awp +1) and the score ducks under it.
            if(shot)Soundscape.R24SourceSoundscape.NotifyGunfire();
            if(shot)R26AwpAudio.Shot(source,weapon=="awp");
            if(awpCue>=0){foreach(var voice in shots)R26AwpAudio.Duck(voice,null,R26AwpAudio.Hold(awpCue));if(AwpCuePlayed!=null)AwpCuePlayed((byte)awpCue);}
        }
        // 0.2.1 SCORCHLINE: the beam view loops this clip itself.
        internal AudioClip Clip(string weapon,string action){AudioClip[] choices;return clips.TryGetValue(weapon+"/"+action,out choices)&&choices.Length>0?Ashfall.Integration.Playable.UI.R25LegacyPack.Resolve(choices[0]):null;}
        public void StopWeapon(){foreach(var source in shots)StopVoice(source);StopVoice(mechanical);StopVoice(feedback);}
        static void StopVoice(AudioSource source){if(source!=null){source.Stop();source.clip=null;}}
        public void Stop() { hurtSlots.Reset();foreach(var voice in voices)if(voice!=null){var source=voice.GetComponent<AudioSource>();source.Stop();source.clip=null;} }
        public void Dispose() { Stop();foreach(var voice in voices)if(voice!=null)UnityEngine.Object.Destroy(voice);voices.Clear();clips.Clear();sourceGains.Clear(); }
    }
}
#endif
