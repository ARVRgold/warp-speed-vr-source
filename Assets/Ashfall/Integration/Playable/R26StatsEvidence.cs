#if UNITY_6000_0_OR_NEWER
using System;using System.IO;using UnityEngine;using Ashfall.Integration.Playable.Stats;
namespace Ashfall.Integration.Playable
{
    // STATS rig evidence, opt-in only.
    //  -ashfallStatsEvidence true  [-ashfallStatsEvidenceSession true]: in a NetBot room, start a session at boot and
    //      end (and publish) it after the first finished match, so the card set and the session post are exercised.
    //  -ashfallStatsEvidence home  [-ashfallStatsEvidenceDir <dir>]: no NetBot; at the home screen capture the menu
    //      and every Stats tab from the head camera, as a player sees them.
    public sealed class R26StatsEvidence:MonoBehaviour
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot(){string mode=R25NetBot.Arg("-ashfallStatsEvidence");if(mode!="true"&&mode!="home")return;var go=new GameObject("R26 Stats evidence");DontDestroyOnLoad(go);go.AddComponent<R26StatsEvidence>().home=mode=="home";}
        R23PlayableLoop root;bool home,sessionStarted,sessionEnded;int stage=-1,startCount=-1;float at;string dir;
        static readonly string[] Shots={"home","stats-me","stats-matches","stats-match-detail","stats-guns","stats-session","stats-races"};
        void Update()
        {
            var rt=R26StatsRuntime.Instance;if(root==null)root=FindAnyObjectByType<R23PlayableLoop>();if(root==null||rt==null||!rt.Ready||root.UI==null||!root.Ready)return;
            if(dir==null){dir=R25NetBot.Arg("-ashfallStatsEvidenceDir");if(String.IsNullOrEmpty(dir))dir=Path.GetDirectoryName(R25NetBot.Arg("-ashfallNetBotLog"));if(String.IsNullOrEmpty(dir))dir=rt.Root;Directory.CreateDirectory(dir);startCount=rt.Index.Count;}
            if(!home){
                if(R25NetBot.Arg("-ashfallStatsEvidenceSession")!="true")return;
                if(!sessionStarted&&rt.ActiveSession==null){sessionStarted=true;rt.StartSession("Rig evidence session");Debug.Log("ASHFALL STATS evidence session started");}
                if(sessionStarted&&!sessionEnded&&rt.Index.Count>startCount&&!root.MatchActive){sessionEnded=true;rt.EndSession(true);Debug.Log("ASHFALL STATS evidence session ended");}
                return;
            }
            if(stage<0){if(root.UI.Page==UI.R23UiPage.Ready&&!root.MatchActive){stage=0;at=Time.unscaledTime+6;}return;}
            if(stage>=Shots.Length*2||Time.unscaledTime<at)return;
            int shot=stage/2;
            if(stage%2==0){if(shot>0)root.UI.ShowStatsEvidence(shot==1?0:shot==2||shot==3?3:shot==4?2:shot==5?4:1,shot==3);at=Time.unscaledTime+1.5f;}
            else{Capture(Shots[shot]);at=Time.unscaledTime+.3f;if(shot==Shots.Length-1){root.UI.CloseStatsEvidence();Debug.Log("ASHFALL STATS evidence captures done dir="+dir);}}
            stage++;
        }
        void Capture(string name)
        {
            var camera=root.Rig.Head;var previous=camera.targetTexture;var active=RenderTexture.active;var target=RenderTexture.GetTemporary(1600,900,24);Texture2D pixels=null;
            try{camera.targetTexture=target;camera.Render();RenderTexture.active=target;pixels=new Texture2D(1600,900,TextureFormat.RGB24,false);pixels.ReadPixels(new Rect(0,0,1600,900),0,0);pixels.Apply();File.WriteAllBytes(Path.Combine(dir,name+".png"),pixels.EncodeToPNG());}
            catch(Exception e){Debug.LogWarning("ASHFALL STATS evidence capture failed: "+e.Message);}
            finally{camera.targetTexture=previous;RenderTexture.active=active;RenderTexture.ReleaseTemporary(target);if(pixels!=null)Destroy(pixels);}
        }
    }
}
#endif
