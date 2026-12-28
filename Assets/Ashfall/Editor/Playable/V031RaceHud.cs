#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;using System.Collections;using System.Collections.Generic;using System.IO;using UnityEngine;
using Ashfall.Integration.Playable;using Ashfall.Integration.Playable.Speed;using Ashfall.Integration.Playable.UI;

namespace Ashfall.Editor.Playable
{
    // 0.3.1: what the player sees in a race, HUD and all, from the player's own camera: the status row, the WARP prompt, a cut,
    // the fading lines, the results and the pause page. tools/track-smoke.sh <output dir> hud:<course id>
    public static partial class SkyjackSmoke
    {
        static void Snap(string file,float fov=84)
        {
            var camera=new GameObject("Player view").AddComponent<Camera>();camera.CopyFrom(Rig.Head);camera.stereoTargetEye=StereoTargetEyeMask.None;
            camera.transform.SetPositionAndRotation(Rig.Head.transform.position,Rig.Head.transform.rotation);camera.fieldOfView=fov;
            var rt=RenderTexture.GetTemporary(1500,1300,24);var prev=RenderTexture.active;camera.targetTexture=rt;camera.Render();RenderTexture.active=rt;
            var pixels=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);pixels.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);pixels.Apply();
            File.WriteAllBytes(Path.Combine(output,file+".png"),pixels.EncodeToPNG());
            RenderTexture.active=prev;camera.targetTexture=null;RenderTexture.ReleaseTemporary(rt);UnityEngine.Object.Destroy(pixels);UnityEngine.Object.Destroy(camera.gameObject);
        }
        static IEnumerator Frames(int n){for(int i=0;i<n;i++)yield return null;}
        static void Need(bool ok,string what,List<string> bad){Debug.Log("TRACK HUD "+(ok?"ok   ":"FAIL ")+what);if(!ok)bad.Add(what);}

        static IEnumerator RaceHud(string id)
        {
            var bad=new List<string>();var trace=new List<string>();var ui=loop.UI;
            Rig.Head.transform.localPosition=Vector3.up*1.7f;loop.Gameplay.NotifyFocus(true);SkyjackTest.Toys(true);SkyjackTest.FreshForm();SkyjackTest.ForgetWarps();
            // 0.5.6: what an arena left in the bag stays behind.
            for(double t=EditorApplicationTime()+20;EditorApplicationTime()<t&&SkyjackTest.Bag(loop)!="soda,frag,zone,shield";){if(SkyjackTest.Bag(loop)=="")SkyjackTest.Pack(loop);yield return null;}
            Debug.Log("TRACK HUD bag before the race: "+SkyjackTest.Bag(loop));Need(SkyjackTest.Bag(loop).Contains("frag")&&SkyjackTest.Bag(loop).Contains("shield"),"the test packed grenades and a shield ("+SkyjackTest.Bag(loop)+")",bad);
            SkyjackTest.Start(loop,id);double until=EditorApplicationTime()+90;while(loop.Heist==null&&EditorApplicationTime()<until)yield return null;
            var run=loop.Heist;if(run==null)throw new Exception("race did not load");
            for(int k=0;k<20;k++)yield return null;
            Need(SkyjackTest.Bag(loop)=="","nothing of it in the race ("+SkyjackTest.Bag(loop)+")",bad);
            Fly(run,14,44,false,trace,null);for(int k=0;k<6;k++)yield return null;Snap("01-race");Snap("01-race-hud",46);
            SkyjackTest.FillHeat();Fly(run,run.Seconds+2.2f,44,false,trace,null);SkyjackTest.FillHeat();/* a note may have hit it on the way */Debug.Log("TRACK HUD after 2.2 s: meter ready "+SkyjackTest.WarpReady+", prompt wanted "+Ashfall.Integration.Playable.Speed.WarpPrompt.On+", "+Rig.MotionVelocity.magnitude.ToString("0")+" m/s, flown "+Ashfall.Integration.Playable.Speed.WarpPrompt.Flown);for(double t=EditorApplicationTime()+3;EditorApplicationTime()<t&&!ui.HudBand.WarpPromptShown;)yield return null;for(int k=0;k<20;k++)yield return null;
            Snap("02-warp-ready");Debug.Log("TRACK HUD after the wait: meter ready "+SkyjackTest.WarpReady+", prompt wanted "+Ashfall.Integration.Playable.Speed.WarpPrompt.On+", "+Rig.MotionVelocity.magnitude.ToString("0")+" m/s");Need(ui.HudBand!=null&&ui.HudBand.WarpPromptShown,"a full meter shows the WARP prompt",bad);
            SkyjackTest.Warp(Rig.MotionVelocity);Fly(run,run.Seconds+.5f,44,true,trace,null);for(int k=0;k<4;k++)yield return null;
            Snap("03-warping");Need(!ui.HudBand.WarpPromptShown,"the prompt is gone once you WARP",bad);
            // 0.5.5: a blade, no gun, and it cuts whoever flies beside you.
            Need(loop.Gameplay.ActiveWeaponActionId==SpeedStartingLoadout.RaceBlade&&loop.Gameplay.OwnedWeaponActionIds.Length==1,"a blade and nothing else ("+string.Join(",",loop.Gameplay.OwnedWeaponActionIds)+")",bad);
            int hits=run.HitsOnRivals;for(float end=run.Seconds+70;run.Seconds<end&&SkyjackTest.Cuts(run)==0;)Fly(run,run.Seconds+.25f,42,true,trace,null);
            for(int k=0;k<3;k++)yield return null;Snap("04-cut");Need(SkyjackTest.Cuts(run)>0&&run.HitsOnRivals>hits,"a swing cuts a rival ("+SkyjackTest.Cuts(run)+" cuts, "+(run.HitsOnRivals-hits)+" hits)",bad);
            Vector3 s=SkyjackTest.OnLine(run.Progress+30,0,3);Capture("05-lines-ahead",s,SkyjackTest.OnLine(run.Progress+70,0,0)-s);
            s=SkyjackTest.OnLine(run.Progress-90,0,3);Capture("05-lines-behind",s,SkyjackTest.OnLine(run.Progress-40,0,0)-s);
            // 0.5.6: no health piece, no backpack, no paddles, no holster; and a friend's sword spins you out in one hit.
            Need(!ui.HudBand.SegmentVisible(Ashfall.Integration.Playable.UI.Zine.ZineHudBand.Health),"no health and no shield in the race HUD",bad);
            Fly(run,run.Seconds+.1f,42,false,trace,null);SkyjackTest.Meddle(loop);SkyjackTest.Meddle(loop);for(int k=0;k<4;k++)yield return null;
            Need(ui.Page!=R23UiPage.Loadout&&SkyjackTest.Bag(loop)==""&&loop.Gameplay.ActiveWeaponActionId==SpeedStartingLoadout.RaceBlade,"backpack and paddles stay shut (page "+ui.Page+", bag "+SkyjackTest.Bag(loop)+", "+loop.Gameplay.ActiveWeaponActionId+")",bad);
            // The pilot of this test stops dead whenever a frame passes without it: fly on, over the next respawn and its shield, before you measure.
            for(float end=run.Seconds+60,calm=0;run.Seconds<end&&calm<5;){int again=run.Retries;Fly(run,run.Seconds+.25f,42,false,trace,null);calm=again==run.Retries&&run.Airborne&&!SkyjackTest.Warping&&Rig.MotionVelocity.magnitude>28?calm+.25f:0;}
            float fast=Rig.MotionVelocity.magnitude,from=run.Seconds;int taken=run.CutsTaken;SkyjackTest.CutYou(run,Rig.Head.transform.right);SkyjackTest.CutYou(run,Rig.Head.transform.right);
            Need(run.CutsTaken==taken+1&&run.Spinning>700,"one hit spins you out, the second bounces off the shield ("+(run.CutsTaken-taken)+")",bad);
            Fly(run,from+.15f,42,false,trace,null);float slow=Rig.MotionVelocity.magnitude;Need(slow<fast*.75f,"it costs speed ("+fast.ToString("0")+" to "+slow.ToString("0")+" m/s)",bad);
            for(float end=from+4;run.Seconds<end&&run.Spinning>0;)Fly(run,run.Seconds+1f/72,42,false,trace,null);float spun=run.Seconds-from;
            Need(spun>1.3f&&spun<1.8f,"the spin lasts about a second and a half ("+spun.ToString("0.00")+" s, then "+Rig.MotionVelocity.magnitude.ToString("0")+" m/s)",bad);
            Fly(run,run.Seconds+2.5f,42,false,trace,null);Need(run.Airborne&&Rig.MotionVelocity.magnitude>30,"and you fly on ("+Rig.MotionVelocity.magnitude.ToString("0")+" m/s after 2.5 s)",bad);
            SkyjackTest.CutYou(run,Rig.Head.transform.right);for(int k=0;k<4;k++)yield return null;Snap("07-spun-out");
            // The pause page in the middle of a race: no gun rack.
            ui.ToggleMenu();for(int k=0;k<8;k++)yield return null;Need(ui.Page==R23UiPage.Pause,"the menu pauses",bad);Need(GameObject.Find("Chip RACK")==null,"no SWAP GUN in a race",bad);Snap("06-pause",92);
            ui.SetPlaying();for(int k=0;k<8;k++)yield return null;
            Fly(run,900,44,true,trace,null);Need(run.Complete,"the pilot finishes",bad);
            for(int k=0;k<72*4&&!run.ResultPosters;k++){SkyjackTest.StepSpeed(loop,1f/72);run.Step(1f/72);}
            for(int k=0;k<90;k++)yield return null;Snap("11-results");Need(run.ResultPosters,"posters after the line",bad);Need(ui.HudStartTab==null,"no START MATCH tab over the results",bad);
            ui.ToggleMenu();for(int k=0;k<8;k++)yield return null;Snap("12-results-paused",92);Need(!SkyjackTest.PostersVisible(),"posters and their laser step aside for the pause menu",bad);
            ui.SetPlaying();for(int k=0;k<8;k++)yield return null;Need(SkyjackTest.PostersVisible(),"and come back",bad);Snap("13-results-again");
            loop.ReturnToLobby();
            if(bad.Count>0)throw new Exception(bad.Count+" HUD problem(s): "+string.Join("; ",bad));
        }
        // 0.5.5: one lap through the player's eyes, a picture on the way to every ring and one right behind it: whose turn it is and where the
        // line goes after it.   tools/track-smoke.sh <dir> guide:ceasefire
        static IEnumerator RaceGuide(string id)
        {
            var trace=new List<string>();Rig.Head.transform.localPosition=Vector3.up*1.7f;loop.Gameplay.NotifyFocus(true);SkyjackTest.Toys(true);SkyjackTest.FreshForm();
            SkyjackTest.Start(loop,id);double until=EditorApplicationTime()+90;while(loop.Heist==null&&EditorApplicationTime()<until)yield return null;
            var run=loop.Heist;if(run==null)throw new Exception("race did not load");
            for(int k=0;k<20;k++)yield return null;
            int ring=-1,shown=-1;Fly(run,2.5f,44,false,trace,null);/* off the stand first: every call begins with ten frames of standing still */for(int guard=0;guard<4000&&run.Lap<2&&!run.Complete;guard++)
            {
                Fly(run,run.Seconds+1f/18,44,false,trace,null);if(!run.Airborne){Fly(run,run.Seconds+2.5f,44,false,trace,null);continue;}
                Vector3 look=Rig.MotionVelocity;if(look.sqrMagnitude<100)continue;
                if(ring!=run.Passed){ring=run.Passed;for(int k=0;k<9;k++)Fly(run,run.Seconds+1f/72,44,false,trace,null);Capture("r"+ring.ToString("00")+"b",Eye,Rig.MotionVelocity);}
                else if(shown!=ring&&(run.Goal-Eye).magnitude<48){shown=ring;Capture("r"+ring.ToString("00")+"a",Eye,run.Goal-Eye);}
            }
            loop.ReturnToLobby();yield return null;
        }
        static double EditorApplicationTime(){return UnityEditor.EditorApplication.timeSinceStartup;}
    }
}
#endif
