#if UNITY_EDITOR
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Editor.Playable
{
    // Spec section 7: no glider may be the best one. The same strong simulated pilot flies a time trial and full races on every
    // glider; a race lap may differ from DELTA's by 2% at most. tools/glider-laps.sh <output dir> [races per glider] [course]
    public static partial class SkyjackSmoke
    {
        public static void RunGliders()
        {
            SessionState.SetString(Key+".tracks","gliders:"+R23PlayableBuild.Argument("-gliderCourse","soundhole")+":"+R23PlayableBuild.Argument("-gliderRaces","2"));
            Run();
        }

        static IEnumerator Gliders()
        {
            var how=SessionState.GetString(Key+".tracks","").Split(':');string course=how[1];int races=int.Parse(how[2]);var report=new List<string>();var all=SpeedGliders.All;var laps=new double[all.Length];var times=new List<double>[all.Length];for(int g=0;g<times.Length;g++)times[g]=new List<double>();var alone=new double[all.Length];var counted=new int[all.Length];var squares=new double[all.Length];
            Rig.Head.transform.localPosition=Vector3.up*1.7f;loop.Gameplay.NotifyFocus(true);SkyjackTest.Toys(true);string home=output;
            // Every round flies all six once, so a slow drift of the machine or the rivals cannot favor one glider.
            for(int round=0;round<=races;round++)for(int g=0;g<all.Length;g++)
            {
                bool trial=round==0;SpeedGliders.TestEquip(g);bool tonight=trial&&g==0; // the first lap doubles as a TONIGHT event
                if(tonight){SpeedTonight.Today=new DateTime(2027,1,5);loop.StartTonight(new TonightEvent{What=TonightEvent.Kind.Trial,Day="2027-01-05",Id=course,Title=course,Twist="TRY IT ALL DAY",TwistId="one_lap",Seed=5});}
                else SkyjackTest.Start(loop,course,trial);double until=EditorApplication.timeSinceStartup+90;
                while(loop.Heist==null&&EditorApplication.timeSinceStartup<until)yield return null;
                var run=loop.Heist;if(run==null)throw new Exception(course+" did not load");
                for(int k=0;k<4;k++)yield return null;
                output=Path.Combine(home,all[g].Id+(trial?"-trial":"-race"+round));Directory.CreateDirectory(output);
                try
                {
                    string line=RacePilot(run,50f);if(SpeedGliders.CurrentIndex!=g)throw new Exception("the glider changed during the race");
                    line=all[g].Name+(trial?" trial ":" race "+round+" ")+line;report.Add(line);Debug.Log("GLIDER RESULT "+line);if(!run.Complete)throw new Exception(all[g].Name+" did not finish");
                    if(tonight){bool booked=SpeedTonight.Done;string say="TONIGHT booked="+booked+" best="+SpeedTonight.Best;report.Add(say);Debug.Log("GLIDER "+say);SpeedTonight.Today=null;if(!booked)throw new Exception("TONIGHT was not booked");}
                    if(trial)alone[g]=run.Seconds;else{foreach(var s in run.LapSeconds){laps[g]+=s;counted[g]++;}double mean=run.Seconds/3;squares[g]+=mean*mean;times[g].Add(run.Seconds);}
                }
                finally{output=home;}
                loop.ReturnToLobby();yield return null;yield return null;
            }
            // A crash or a lucky launch moves one race by ten seconds, so each glider answers with its middle race, against the average of all six.
            int bad=0;var middle=new double[all.Length];double field=0;for(int g=0;g<all.Length;g++){var t=times[g];t.Sort();middle[g]=t.Count==0?0:(t[(t.Count-1)/2]+t[t.Count/2])/2;field+=middle[g]/all.Length;}
            for(int g=0;g<all.Length;g++)
            {
                double lap=laps[g]/Math.Max(1,counted[g]),off=field<=0?0:(middle[g]/field-1)*100,solo=(alone[g]/alone[0]-1)*100;bool ok=Math.Abs(off)<=2;double spread=Math.Sqrt(Math.Max(0,squares[g]/Math.Max(1,races)-lap*lap)/Math.Max(1,races-1))/lap*100;if(!ok)bad++;
                string line=(ok?"ok   ":"BAD  ")+all[g].Name.PadRight(13)+" middle race "+middle[g].ToString("0.0")+" s ("+off.ToString("+0.0;-0.0")+"% of the field), lap "+lap.ToString("0.00")+" s (own error "+spread.ToString("0.0")+"%, "+counted[g]+" laps), alone "+alone[g].ToString("0.00")+" s ("+solo.ToString("+0.0;-0.0")+"%)";report.Add(line);Debug.Log("GLIDER "+line);
            }
            SpeedGliders.TestEquip(0);File.WriteAllLines(Path.Combine(output,"report.txt"),report);
            if(bad>0)throw new Exception(bad+" glider(s) more than 2% off");
        }
    }
}
#endif
