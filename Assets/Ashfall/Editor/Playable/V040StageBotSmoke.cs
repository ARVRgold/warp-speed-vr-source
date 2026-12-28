#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;using System.Collections;using System.Collections.Generic;using System.IO;using System.Reflection;using System.Text;using UnityEditor;using UnityEditor.SceneManagement;using UnityEngine;
using Ashfall.Integration.Playable;using Ashfall.Integration.Playable.BotMove;using Ashfall.Integration.Playable.HandsWeapons;using Ashfall.Integration.Playable.Match;using Ashfall.Integration.Playable.Progression;using Ashfall.Integration.Playable.Speed;
namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.4.0: a match alone against the bots, first all with the SHIRT CANNON, then all with the RECORD SLINGER. The player stands still. Bots must throw,
    /// meet somebody and get kills; a shirt over the player's eyes never lasts longer than 1.5 s and never comes twice within the rest.
    ///   tools/unity.sh -force-glcore -buildTarget Android -executeMethod Ashfall.Editor.Playable.V040StageBotSmoke.Run -stageBots [dir] [-stageBotSeconds 40]
    /// </summary>
    [InitializeOnLoad]
    public static class V040StageBotSmoke
    {
        const string Key="Speed.V040StageBotSmoke";static IEnumerator running;static readonly StringBuilder report=new StringBuilder();
        static V040StageBotSmoke(){EditorApplication.playModeStateChanged+=Changed;}
        public static void Run()
        {
            string output=R23PlayableBuild.Argument("-stageBots");if(string.IsNullOrEmpty(output))throw new Exception("-stageBots [dir] required");EditorSceneManager.OpenScene(R23PlayableBuild.ScenePath);R23PlayableBuild.Xr().InitManagerOnStart=false;Directory.CreateDirectory(output);
            string seconds=R23PlayableBuild.Argument("-stageBotSeconds");SessionState.SetFloat(Key+".seconds",string.IsNullOrEmpty(seconds)?40:float.Parse(seconds,System.Globalization.CultureInfo.InvariantCulture));SessionState.SetString(Key,output);SessionState.SetBool(Key+".pass",false);EditorApplication.isPlaying=true;
        }
        static void Changed(PlayModeStateChange state)
        {
            if(SessionState.GetString(Key,"")=="")return;if(state==PlayModeStateChange.EnteredPlayMode){running=Exercise();EditorApplication.update+=Pump;}
            if(state==PlayModeStateChange.EnteredEditMode){EditorApplication.update-=Pump;running=null;SessionState.EraseString(Key);R23PlayableBuild.Xr().InitManagerOnStart=true;EditorApplication.Exit(SessionState.GetBool(Key+".pass",false)?0:2);}
        }
        static int pumped=-1;
        static void Pump(){if(running==null||Time.frameCount==pumped)return;pumped=Time.frameCount;bool more;try{more=running.MoveNext();}catch(Exception e){Debug.LogException(e);Finish(false,"exception: "+e.Message);return;}if(!more)running=null;}
        static void Note(string line){report.AppendLine(line);Debug.Log("STAGE BOTS "+line);}
        static void Finish(bool pass,string why){Note((pass?"PASS":"FAIL")+(why==""?"":" "+why));try{File.WriteAllText(Path.Combine(SessionState.GetString(Key,"."),"result.txt"),report.ToString());}catch(IOException){}SessionState.SetBool(Key+".pass",pass);running=null;EditorApplication.isPlaying=false;}
        static void Save(Vector3 eye,Quaternion turn,float field,Camera like,string name)
        {
            var go=new GameObject("stage bot camera");var camera=go.AddComponent<Camera>();camera.CopyFrom(like);camera.enabled=false;camera.stereoTargetEye=StereoTargetEyeMask.None;camera.fieldOfView=field;camera.aspect=1.5f;camera.nearClipPlane=.02f;camera.transform.SetPositionAndRotation(eye,turn);
            var rt=RenderTexture.GetTemporary(1500,1000,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);var was=RenderTexture.active;
            try{camera.targetTexture=rt;camera.Render();RenderTexture.active=rt;var pixels=new Texture2D(1500,1000,TextureFormat.RGB24,false);pixels.ReadPixels(new Rect(0,0,1500,1000),0,0);pixels.Apply();File.WriteAllBytes(Path.Combine(SessionState.GetString(Key,"."),name+".png"),pixels.EncodeToPNG());UnityEngine.Object.Destroy(pixels);}
            finally{RenderTexture.active=was;camera.targetTexture=null;RenderTexture.ReleaseTemporary(rt);UnityEngine.Object.Destroy(go);}
        }
        static void Head(R23PlayableLoop loop,string name){var head=loop.Rig.Head;Save(head.transform.position,head.transform.rotation,90,head,name);}
        /// <summary>A bot from the front, two and a half meters off; the one that is nearest and visible.</summary>
        static bool Bot(R23PlayableLoop loop,R26BotRuntime bots,string name)
        {
            float best=1e9f;Transform face=null;for(int i=0;i<bots.Count;i++){var a=bots.ReadBotAvatar(i);if(a==null||!a.Visible||a.Head==null)continue;float d=Vector3.Distance(a.Head.position,loop.Rig.Head.transform.position);if(d<best){best=d;face=a.Head;}}
            if(face==null)return false;var front=Vector3.ProjectOnPlane(face.forward,Vector3.up).normalized;var look=face.position+Vector3.down*.45f;var eye=look+Quaternion.Euler(0,30,0)*front*2.5f+Vector3.up*.5f;Save(eye,Quaternion.LookRotation(look-eye),48,loop.Rig.Head,name);return true;
        }
        static IEnumerator Exercise()
        {
            report.Length=0;float seconds=SessionState.GetFloat(Key+".seconds",40);string root=Path.Combine(SessionState.GetString(Key,"."),"progress-root");Directory.CreateDirectory(root);ProgressionRuntime.RootOverride=root;ProgressionRuntime.Reset();
            R23PlayableLoop loop=null;float until=Time.realtimeSinceStartup+180;while(Time.realtimeSinceStartup<until){loop=UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>();if(loop!=null&&(loop.Ready||loop.Failure!=null))break;yield return null;}
            if(loop==null||!loop.Ready){Finish(false,"boot: "+(loop==null?"no loop":loop.Failure));yield break;}
            const string map="forge:amp-sky";var rules=R24PlayableMatchRules.ForPreset("free_for_all",map).With("zone_enabled",false).With("score_limit",0).With("time_limit",0);var request=typeof(R23PlayableLoop).GetMethod("RequestLocalMatch",BindingFlags.Instance|BindingFlags.NonPublic);request.Invoke(loop,new object[]{rules});
            until=Time.realtimeSinceStartup+150;while(Time.realtimeSinceStartup<until&&!(loop.MatchActive&&loop.Ready&&loop.Map!=null&&loop.Map.MapId==map)){if(loop.Failure!=null)break;yield return null;}
            if(!loop.MatchActive){Finish(false,"the match did not start: "+loop.Failure);yield break;}loop.StartPlaying();until=Time.realtimeSinceStartup+30;while((R26BotRuntime.Active==null||R26BotRuntime.Active.Count==0)&&Time.realtimeSinceStartup<until)yield return null;
            var bots=R26BotRuntime.Active;if(bots==null||bots.Count==0){Finish(false,"no bots");yield break;}Note("match on "+map+", "+bots.Count+" bots");var h=loop.Gameplay;string wrong="";
            foreach(string gun in new[]{"shirtgun","records"})
            {
                bool early=R33StageTest.Warm(h);R33StageTest.ArmBots(bots,gun);if(gun=="shirtgun"){int at=R33StageTest.Thrown(bots);float armedAt=Time.realtimeSinceStartup;while(!R33StageTest.Warm(h)&&Time.realtimeSinceStartup-armedAt<5&&R33StageTest.Thrown(bots)==at)yield return null;bool before=R33StageTest.Thrown(bots)==at&&R33StageTest.Warm(h);Note("pictures and sounds load "+(Time.realtimeSinceStartup-armedAt).ToString("F2")+" s after the bots got the gun, "+(before?"before":"NOT before")+" the first shot"+(early?" (loaded earlier already)":""));if(!before)wrong+=" the kit loads too late;";}int thrown=R33StageTest.Thrown(bots),met=R33StageTest.OnPlayer(bots),deaths=bots.BotDeaths,shots=bots.ShotsFired;float took=bots.DamageToPlayer,start=Time.time,dark=0,longest=0,since=-99,rest=99;int times=0,blindBots=0,frames=0;bool was=false,armed=false,faced=false,own=false;
                while(Time.time-start<seconds&&loop.MatchActive)
                {
                    yield return null;frames++;blindBots=Mathf.Max(blindBots,R33StageTest.BlindBots(bots));bool blind=R33StageTest.Blind(h);
                    // The last frame with it on, measured from the first: a slow machine cannot make this longer than it was.
                    if(blind&&!was){times++;if(since>0)rest=Mathf.Min(rest,Time.unscaledTime-since);dark=Time.unscaledTime;}if(blind){longest=Mathf.Max(longest,Time.unscaledTime-dark);since=Time.unscaledTime;}was=blind;
                    if(blind&&!own&&Time.unscaledTime-dark>.15f){own=true;Head(loop,"bots-shirt-over-us");}
                    if(!armed&&Time.time-start>2.5f)armed=Bot(loop,bots,"bots-with-"+gun);if(gun=="shirtgun"&&!faced&&R33StageTest.Heads(h)>0){faced=true;Note("somebody walks under a shirt, "+R33StageTest.Heads(h)+" at once");}
                }
                thrown=R33StageTest.Thrown(bots)-thrown;met=R33StageTest.OnPlayer(bots)-met;Note(gun+": "+(Time.time-start).ToString("F0")+" s, "+frames+" frames, thrown "+thrown+" of "+(bots.ShotsFired-shots)+" shots, met us "+met+", damage to us "+(bots.DamageToPlayer-took).ToString("F0")+", bots that fell "+(bots.BotDeaths-deaths)+", most blind bots at once "+blindBots+", we were blind "+times+" times, longest "+longest.ToString("F2")+" s, least rest "+(rest>98?"-":rest.ToString("F2")));
                if(thrown<8)wrong+=" "+gun+" hardly thrown;";if(thrown!=bots.ShotsFired-shots&&gun=="records")wrong+=" other shots than throws;";if(met==0&&bots.BotDeaths==deaths&&blindBots==0)wrong+=" "+gun+" meets nobody;";if(longest>1.5f)wrong+=" blind for "+longest+" s;";if(times>1&&rest<R33StageRound.Rest-.4f)wrong+=" blind again after "+rest+" s;";if(gun=="shirtgun"&&blindBots==0&&times==0)wrong+=" no shirt over anybody's eyes;";
            }
            Note("plain balls instead of pictures: "+R33StageTest.Plain(h));if(R33StageTest.Plain(h)>0)wrong+=" plain balls flew;";R33StageTest.ArmBots(bots,null);Finish(wrong=="",wrong);
        }
    }
}
#endif
