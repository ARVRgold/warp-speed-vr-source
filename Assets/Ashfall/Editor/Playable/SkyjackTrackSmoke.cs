#if UNITY_EDITOR
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Editor.Playable
{
    // Loads race courses in the real game, takes pictures from the pilot's eye along the line, then races a weak, an average and a
    // strong simulated pilot three laps each. tools/track-smoke.sh <output dir> <course id> [<course id> ...] [--photos]
    public static partial class SkyjackSmoke
    {
        static IEnumerator tracks;

        public static void RunTracks()
        {
            SessionState.SetString(Key+".tracks",R23PlayableBuild.Argument("-trackIds"));
            SessionState.SetBool(Key+".photos",R23PlayableBuild.Argument("-trackPhotosOnly","")=="1");
            SessionState.SetString(Key+".cut",R23PlayableBuild.Argument("-trackShortcut","")); // from:to:lap[:lap], meters along the line: the pilots fly that stretch straight
            SessionState.SetString(Key+".pilots",R23PlayableBuild.Argument("-trackPilots","0,31,39,50")); // 0: the pictures; the others: m/s
            Run();
        }

        static void BeginTracks(){BindRig();{string what=SessionState.GetString(Key+".tracks","");tracks=what.StartsWith("gliders:")?Gliders():what.StartsWith("hud:")?RaceHud(what.Substring(4)):what.StartsWith("guide:")?RaceGuide(what.Substring(6)):what.StartsWith("v041:")?V041Race(what.Substring(5)):Tracks();}EditorApplication.update+=TracksStep;}

        static void TracksStep()
        {
            bool more=false;
            try{more=tracks.MoveNext();if(!more){SessionState.SetBool(Key+".pass",true);Debug.Log("TRACK SMOKE PASS");}}
            catch(Exception e){Debug.LogException(e);}
            if(more)return;
            EditorApplication.update-=TracksStep;EditorApplication.isPlaying=false;
        }

        static IEnumerator Tracks()
        {
            var ids=SessionState.GetString(Key+".tracks","").Split(',');bool photos=SessionState.GetBool(Key+".photos",false);var problems=new List<string>();var report=new List<string>();
            Rig.Head.transform.localPosition=Vector3.up*1.7f;loop.Gameplay.NotifyFocus(true);SkyjackTest.Toys(true);
            foreach(var id in ids)
            {
                string folder=Path.Combine(output,id);Directory.CreateDirectory(folder);string home=output;
                foreach(float cruise in photos?new[]{0f}:Array.ConvertAll(SessionState.GetString(Key+".pilots","0,31,39,50").Split(','),x=>float.Parse(x,System.Globalization.CultureInfo.InvariantCulture)))
                {
                    SkyjackTest.FreshForm();SkyjackTest.Start(loop,id);
                    double until=EditorApplication.timeSinceStartup+90;
                    while(loop.Heist==null&&EditorApplication.timeSinceStartup<until)yield return null;
                    var run=loop.Heist;
                    if(run==null){problems.Add(id+": did not load");break;}
                    // Let the scenery finish uploading and the loading card go away before the first picture.
                    if(cruise==0){for(int k=0;k<20;k++)yield return null;output=folder;try{Pictures(run,report);}finally{output=home;}}
                    else
                    {
                        for(int k=0;k<4;k++)yield return null; // SOUNDHOLE is ready at once: without these frames the pilot holds the jet from the first one and it never arms
                        output=folder;
                        try{string line=RacePilot(run,cruise);report.Add(id+" "+line);Debug.Log("TRACK RESULT "+id+" "+line);if(!run.Complete)problems.Add(id+": pilot at "+cruise+" m/s did not finish (ring "+run.Passed+")");}
                        finally{output=home;}
                    }
                    loop.ReturnToLobby();
                    if(loop.Heist!=null)problems.Add(id+": race did not close");
                    yield return null;yield return null;
                }
            }
            File.WriteAllLines(Path.Combine(output,"report.txt"),report);
            foreach(var p in problems)Debug.Log("TRACK PROBLEM "+p);
            if(problems.Count>0)throw new Exception(problems.Count+" track problem(s)");
        }

        static void Pictures(SkyjackRun run,List<string> report)
        {
            float length=SkyjackTest.CourseLength;string[] spots=R23PlayableBuild.Argument("-trackSpots","").Split(new[]{','},StringSplitOptions.RemoveEmptyEntries);int count=spots.Length>0?spots.Length:28;int most=0;float at=0;long tris=0;
            Debug.Log("TRACK "+SkyjackTest.CourseSummary(run));report.Add(SkyjackTest.CourseSummary(run));
            // The start: what you see on the strip before you take off, and the strip from the side.
            Transform strip=null;foreach(var t in Resources.FindObjectsOfTypeAll<Transform>())if(t.name=="Catapult"&&t.gameObject.scene.IsValid())strip=t;Debug.Log("TRACK start strip "+(strip!=null));if(strip!=null){strip.gameObject.SetActive(true);Vector3 stand=strip.position+strip.rotation*new Vector3(0,1.7f,-6.8f),off=strip.position+strip.rotation*new Vector3(-15,6,-13);Capture("start-0",stand,strip.rotation*new Vector3(0,.17f,1));Capture("start-1",off,strip.position+strip.rotation*new Vector3(0,3,4)-off);}
            for(int k=0;k<count;k++)
            {
                float s=spots.Length>0?float.Parse(spots[k],System.Globalization.CultureInfo.InvariantCulture):length*k/count;Vector3 eye=SkyjackTest.OnLine(s,0,.9f);
                SkyjackTest.Pose(run,s/46,eye);
                Capture("line-"+k.ToString("00")+"-s"+s.ToString("0000"),eye,SkyjackTest.OnLine(s+28,0,0)-eye);
                if(UnityStats.drawCalls>most){most=UnityStats.drawCalls;at=s;}tris=Math.Max(tris,UnityStats.triangles);
            }
            string line="  most draw calls in a picture "+most+" at s "+at.ToString("0")+", most triangles "+tris;report.Add(line);Debug.Log("TRACK"+line);
        }

        static string RacePilot(SkyjackRun run,float cruise)
        {
            var trace=new List<string>();var lost=new List<string>();float top=0,sum=0;int n=0,retries=0;var cut=Shortcut.Read(SessionState.GetString(Key+".cut",""),cruise);
            try
            {
                if(cut!=null)detour=cut.Aim;
                Fly(run,520,cruise,true,trace,i=>
                {
                    if(!run.Racing)return;
                    cut?.Watch(run);
                    float v=Rig.MotionVelocity.magnitude;top=Mathf.Max(top,v);sum+=v;n++;
                    if(run.Retries!=retries){retries=run.Retries;lost.Add("s"+Mathf.Repeat(run.Progress,SkyjackTest.CourseLength).ToString("0"));}
                });
            }
            finally{detour=null;File.WriteAllLines(Path.Combine(output,"pilot-"+cruise+".txt"),trace);}
            var rivals=new List<string>();for(int r=0;r<run.RivalCount;r++)rivals.Add(run.RivalName(r)+(run.RivalFinish(r)>=0?" "+run.RivalFinish(r).ToString("0"):" unfinished")+" bonks "+run.RivalBonks(r));
            return "pilot "+cruise+" m/s: complete="+run.Complete+" place="+run.Place+" seconds="+run.Seconds.ToString("0.0")+" laps="+string.Join(",",Array.ConvertAll(run.LapSeconds,x=>x.ToString("0.0")))+
                " respawns="+run.Retries+(lost.Count>0?" at "+string.Join(" ",lost):"")+" bonks="+run.HazardHitCount+" scrapes="+SkyjackTest.Scrapes(run)+" meanV="+(sum/Mathf.Max(1,n)).ToString("0.0")+" topV="+top.ToString("0")+
                " | sites "+run.HazardSiteSummary+" | rivals "+string.Join(", ",rivals)+" | "+run.TrickSummary+" | "+run.FeelSummary+(cut!=null?" | "+string.Join(" ; ",cut.Said):"");
        }

        // A stretch of the course flown straight from one point of the line to another, in the laps named; every lap is timed over it.
        sealed class Shortcut
        {
            float from,to,cruise;readonly List<int> laps=new List<int>();public readonly List<string> Said=new List<string>();int lap,hits,falls,shot;float began=-1,far,near,nearAt;bool straight;
            public static Shortcut Read(string text,float cruise)
            {
                if(text.Length==0)return null;var p=Array.ConvertAll(text.Split(':'),x=>float.Parse(x,System.Globalization.CultureInfo.InvariantCulture));var c=new Shortcut{from=p[0],to=p[1],cruise=cruise};for(int i=2;i<p.Length;i++)c.laps.Add((int)p[i]);return c;
            }
            float At(SkyjackRun run,out int number){float length=SkyjackTest.CourseLength;number=1+Mathf.FloorToInt(Mathf.Max(0,run.Progress)/length);return run.Progress<0?-1:Mathf.Repeat(run.Progress,length);}
            public Vector3? Aim(SkyjackRun run)
            {
                int number;float s=At(run,out number);if(!laps.Contains(number)||s<from-6||s>to+20)return null;
                Vector3 a=SkyjackTest.OnLine(from,0,0),b=SkyjackTest.OnLine(to,0,0),way=(b-a).normalized;float along=Vector3.Dot(Eye-a,way),all=(b-a).magnitude;
                return along>all-25?(Vector3?)null:a+way*Mathf.Min(all,Mathf.Max(0,along)+36);
            }
            public void Watch(SkyjackRun run)
            {
                int number;float s=At(run,out number);Vector3 a=SkyjackTest.OnLine(from,0,0),b=SkyjackTest.OnLine(to,0,0),mid=(a+b)*.5f,way=(b-a).normalized;bool inside=s>=from&&s<to;
                if(began<0){if(!inside)return;began=run.Seconds;lap=number;hits=run.HazardHitCount;falls=run.Retries;far=0;near=1e9f;shot=0;straight=laps.Contains(number);}
                far=Mathf.Max(far,(Eye-SkyjackTest.OnLine(s,0,0)).magnitude);float d=(Eye-mid).magnitude;if(d<near){near=d;nearAt=run.Seconds;}
                float along=Vector3.Dot(Eye-mid,way);if(straight)foreach(var at in new[]{-60f,-14f,16f})if(along>at&&shot==Array.IndexOf(new[]{-60f,-14f,16f},at)){shot++;Capture("shortcut-"+cruise+"-lap"+lap+"-"+shot,Eye,at>0?-way:way);}
                if(inside&&number==lap&&run.Seconds-began<60)return;
                Said.Add((straight?"SHORT CUT":"the line")+" lap "+lap+": in at "+began.ToString("0.0")+" s, "+(run.Seconds-began).ToString("0.0")+" s for it, "+near.ToString("0.0")+" m from the middle of the wall at "+nearAt.ToString("0.0")+" s, at most "+far.ToString("0")+" m off the line, hits "+(run.HazardHitCount-hits)+", respawns "+(run.Retries-falls)+(run.Seconds-began>=60?" STUCK":""));began=-1;
            }
        }
    }
}
#endif
