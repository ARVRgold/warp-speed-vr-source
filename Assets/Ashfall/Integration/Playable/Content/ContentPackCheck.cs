#if UNITY_ANDROID && !UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.Threading;
using System.Threading.Tasks;
using UnityEngine;
namespace Ashfall.Integration.Playable
{
    /// <summary>
    /// Reads every packed file on the headset and logs the result, started over the cable (tools/quest-pack-check.sh):
    ///   adb shell am start -n &lt;activity&gt; --es ashfall_pack_check yes
    /// It runs before the first scene, on worker threads, so it needs no menu; but the headset must let the game start (awake, boundary confirmed).
    /// </summary>
    static class ContentPackCheck
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Start()
        {
            try
            {
                using(var player=new AndroidJavaClass("com.unity3d.player.UnityPlayer"))using(var activity=player.GetStatic<AndroidJavaObject>("currentActivity"))
                using(var intent=activity.Call<AndroidJavaObject>("getIntent"))if(intent.Call<string>("getStringExtra","ashfall_pack_check")!="yes")return;
            }
            catch(Exception){return;}
            Debug.Log("PACKCHECK START "+ContentPacks.Summary+" problem="+(ContentPacks.Problem??"none"));
            var all=new List<ContentPacks.Entry>(ContentPacks.All);int next=-1,good=0,bad=0;long bytes=0;var clock=System.Diagnostics.Stopwatch.StartNew();
            for(int worker=0;worker<3;worker++)Task.Run(()=>
            {
                int i;while((i=Interlocked.Increment(ref next))<all.Count)
                {
                    try{var data=ContentPacks.Read(all[i]);if(ContentPacks.Crc(data)!=all[i].Crc)throw new System.IO.InvalidDataException("checksum");Interlocked.Add(ref bytes,data.Length);Interlocked.Increment(ref good);}
                    catch(Exception error){Interlocked.Increment(ref bad);Debug.Log("PACKCHECK BAD "+all[i].Name+": "+error.Message);}
                    int done=good+bad;if(done%200==0||done==all.Count)Debug.Log("PACKCHECK "+(done==all.Count?"DONE ":"")+done+"/"+all.Count+" files, "+bad+" bad, "+(bytes>>20)+" MB, "+clock.ElapsedMilliseconds+" ms");
                }
            });
        }
    }
}
#endif
