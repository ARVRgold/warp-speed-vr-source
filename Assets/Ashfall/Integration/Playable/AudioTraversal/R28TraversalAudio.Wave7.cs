#if UNITY_6000_0_OR_NEWER
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Networking;

namespace Ashfall.Integration.Playable.AudioTraversal
{
    // Wave 7 audio: extra traversal banks (remote_wind, ricochet) from TraversalAudio/Wave7/audio.json.
    // Kept apart from the base manifest so LoadedClipCount and Ready keep their meaning;
    // missing files only leave the callers on their fallbacks (glide, impact_*).
    public sealed partial class R23TraversalAudio
    {
        readonly List<AudioClip> wave7=new List<AudioClip>();Coroutine wave7Loading;
        public int Wave7ClipCount {get{return wave7.Count;}}
        IEnumerator LoadWave7()
        {
            Manifest manifest=null;
            using(var request=ContentRequest.Get(Url("Wave7/audio.json")))
            {
                request.timeout=30;yield return request.SendWebRequest();
                if(request.result==UnityWebRequest.Result.Success)manifest=JsonUtility.FromJson<Manifest>(request.downloadHandler.text);
                else Debug.LogWarning("R23 traversal audio (wave 7): "+request.error);
            }
            if(manifest==null||manifest.cues==null){wave7Loading=null;yield break;}
            foreach(var cue in manifest.cues)
            {
                if(cue==null||string.IsNullOrEmpty(cue.kind)||cue.files==null||clips.ContainsKey(cue.kind))continue;
                var loaded=new List<AudioClip>();
                foreach(var file in cue.files)using(var request=UnityWebRequestMultimedia.GetAudioClip(Url("Wave7/"+file),AudioType.WAV))
                {
                    request.timeout=30;yield return request.SendWebRequest();
                    if(request.result!=UnityWebRequest.Result.Success){Debug.LogWarning("R23 traversal audio (wave 7): "+file+": "+request.error);continue;}
                    var clip=Ashfall.Integration.Playable.UI.R25LegacyPack.Decoded(request);if(clip==null)continue;
                    clip.name=file;loaded.Add(clip);wave7.Add(clip);
                }
                if(loaded.Count>0)clips[cue.kind]=loaded.ToArray();
            }
            wave7Loading=null;
        }
        void DestroyWave7()
        {
            if(wave7Loading!=null){StopCoroutine(wave7Loading);wave7Loading=null;}
            foreach(var clip in wave7)if(clip!=null)Destroy(clip);wave7.Clear();
        }
    }
}
#endif
