#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using Ashfall.Core;
using Ashfall.Modules.Player;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;

namespace Ashfall.Editor.Playable
{
    [InitializeOnLoad]
    public static partial class SkyjackSmoke
    {
        const string Key="Speed.SkyjackSmoke";
        static string output;
        static R23PlayableLoop loop;
        static double deadline;
        static SkyjackSmoke() { EditorApplication.playModeStateChanged+=Changed; }
        public static void Run()
        {
            EditorSceneManager.OpenScene(R23PlayableBuild.ScenePath);
            R23PlayableBuild.Xr().InitManagerOnStart=false;
            SessionState.SetString(Key,R23PlayableBuild.Argument("-skyjackOutput"));
            EditorApplication.isPlaying=true;
        }
        static void Changed(PlayModeStateChange state)
        {
            output=SessionState.GetString(Key,"");
            if(output=="")return;
            if(state==PlayModeStateChange.EnteredPlayMode)
            {
                deadline=EditorApplication.timeSinceStartup+300;tracks=null;
                EditorApplication.update+=Check;
            }
            if(state==PlayModeStateChange.EnteredEditMode)
            {
                SessionState.EraseString(Key);SessionState.EraseString(Key+".tracks");
                R23PlayableBuild.Xr().InitManagerOnStart=true;
                EditorApplication.Exit(SessionState.GetBool(Key+".pass",false)?0:2);
            }
        }
        static void Check()
        {
            loop=UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>();
            if((loop==null||!loop.Ready&&loop.Failure==null)&&EditorApplication.timeSinceStartup<deadline)return;
            EditorApplication.update-=Check;
            SessionState.SetBool(Key+".pass",false);
            try
            {
                if(loop==null||!loop.Ready)throw new Exception("Boot failed "+loop?.Failure);
                if(SessionState.GetString(Key+".tracks","")!=""){BeginTracks();return;}
                Exercise();
                SessionState.SetBool(Key+".pass",true);
                Debug.Log("SKYJACK SMOKE PASS");
            }
            catch(Exception e){Debug.LogException(e);}
            if(SessionState.GetString(Key+".tracks","")==""||tracks==null)EditorApplication.isPlaying=false;
        }

        static void Capture(string file,Vector3 eye,Vector3 direction)
        {
            var camera=new GameObject("Skyjack sample").AddComponent<Camera>();
            camera.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(direction));
            camera.fieldOfView=76;camera.nearClipPlane=float.Parse(R23PlayableBuild.Argument("-trackNear","0.04"),System.Globalization.CultureInfo.InvariantCulture);camera.farClipPlane=1150;
            var rt=RenderTexture.GetTemporary(1080,720,24);
            var prev=RenderTexture.active;
            camera.targetTexture=rt;
            // Export the level alone. Hand and HUD poses are updated on real render frames.
            var hidden=new List<Renderer>();
            foreach(var r in UnityEngine.Object.FindObjectsByType<Renderer>())
                if(r.enabled && !r.transform.IsChildOf(loop.Heist.transform) && !SkyjackTest.IsStage(r.transform)){hidden.Add(r);r.enabled=false;}
            SkyjackTest.PresentFor(eye);
            try {camera.Render();} finally {foreach(var r in hidden)r.enabled=true;}
            RenderTexture.active=rt;
            var pixels=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
            pixels.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);pixels.Apply();
            File.WriteAllBytes(Path.Combine(output,file+".png"),pixels.EncodeToPNG());
            RenderTexture.active=prev;camera.targetTexture=null;RenderTexture.ReleaseTemporary(rt);
            UnityEngine.Object.Destroy(pixels);UnityEngine.Object.Destroy(camera.gameObject);
        }

        static void Exercise()
        {
            BindRig();
            var drag=Ashfall.Modules.Flight.FlightMachine.CoastDrag(50,0);
            if(drag<15 || Ashfall.Modules.Flight.FlightMachine.CoastDrag(50,14)!=0 ||
               Ashfall.Modules.Flight.FlightMachine.CoastDrag(29,0)!=0)throw new Exception("Coast tuning");
            Debug.Log("ENCORE 50 m/s unpowered drag "+drag+" m/s^2");
            Rig.Head.transform.localPosition=Vector3.up*1.7f;
            loop.Gameplay.NotifyFocus(true);
            var started=DateTime.Now;
            // First the race of 0.2.7, with every new toy off: the numbers below must stay what they were.
            SkyjackTest.Toys(false);
            loop.StartSkyjack();
            var run=loop.Heist;
            if(run==null||loop.Lobby.Visible||!loop.Gameplay.OwnsWeapon("katana"))throw new Exception("Failed launch");
            Debug.Log("ENCORE built in "+(DateTime.Now-started).TotalMilliseconds.ToString("0")+" ms; track "+SkyjackRun.TrackLength.ToString("0")+" m, "+SkyjackRun.RingCount+" rings, carved "+run.CarvedCount+", rivals "+run.RivalCount);
            int verts=0,renderers=0;
            foreach(var mf in UnityEngine.Object.FindObjectsByType<MeshFilter>()){if((mf.transform.IsChildOf(run.transform)||SkyjackTest.IsStage(mf.transform))&&mf.sharedMesh!=null&&mf.gameObject.activeInHierarchy){verts+=mf.sharedMesh.vertexCount;renderers++;}}
            Debug.Log("ENCORE scene "+verts+" vertices in "+renderers+" active meshes");
            Race(run,false);
            loop.StartSkyjack();
            Race(loop.Heist,true);
            loop.StartSkyjack();
            jetPilot=true;
            try{Race(loop.Heist,true);}finally{jetPilot=false;}
            // The author's pace (v0.2.5 playtest: ~95 s laps): jets hard, cuts corners, takes every gold, dodges hazards.
            loop.StartSkyjack();
            proPilot=true;
            try{Race(loop.Heist,true);}finally{proPilot=false;}
            // 0.3.0: everything on. An average pilot who warps when the meter is full and stomps every pedal, then AGAIN, then a trial.
            Loud();
            Trial();
            SkyjackTest.Toys(false);
            // ENCORE online (0.2.7): you host a loopback room with two scripted pilots (the second leaves mid-race).
            RaceOnline();
            // ENCORE online guest: rivals are puppets of a scripted host; the host closes the race at 110 s (you DNF).
            RaceGuest();
        }

        static void RaceGuest()
        {
            SkyjackOnlineTest.ArmGuest(110);
            const float dt=1f/72;
            bool home_=false;int fired=0;float nextShot=0,maxJump=0,maxSpeed=0;string jumpAt="";
            var trace=new List<string>();
            try
            {
                loop.StartSkyjack();
                var run=loop.Heist;
                if(run==null||!run.Online)throw new Exception("Guest race did not start");
                Vector3 root=run.transform.position;
                var prev=new Vector3[run.RivalCount];
                for(int r=0;r<run.RivalCount;r++)prev[r]=run.RivalPosition(r);
                Debug.Log("ENCORE online guest start humans="+(run.RemoteCount+1)+" rivals="+run.RivalCount+" grid="+(Eye-root).ToString("F1"));
                int neutral=10,retries=0;
                for(int i=0;i<72*400;i++)
                {
                    SkyjackOnlineTest.Advance(dt);
                    if(retries!=run.Retries){neutral=10;retries=run.Retries;}
                    Vector3 d;bool dodging=false;
                    if(!run.Racing||!run.Airborne||run.Complete)d=run.Goal-Eye;
                    else{d=run.PilotAim(46,out dodging)-Eye;Vector3 g=run.Goal-Eye;if(g.magnitude<30&&!dodging)d=g;}
                    float yaw=Mathf.Atan2(d.x,d.z)*Mathf.Rad2Deg;
                    float pitch=Mathf.Clamp(Mathf.Atan2(d.y,Mathf.Max(14,new Vector2(d.x,d.z).magnitude))*Mathf.Rad2Deg+2.3f,-40,36);
                    Rig.TraversalInputAllowed=true;
                    if(!run.Racing||run.Complete){Drive(yaw,0,false,false,0,dt);neutral=10;}
                    else if(neutral-->0)Drive(yaw,0,false,false,0,dt);
                    else if(!run.Airborne)Drive(yaw,0,false,false,1,dt);
                    else Drive(yaw,pitch,Rig.MotionVelocity.magnitude<54,true,0,dt);
                    Physics.SyncTransforms();
                    if(run.Racing&&run.Airborne&&!run.Complete&&run.Seconds>=nextShot)
                    {
                        for(int r=0;r<run.RivalCount;r++)
                        {
                            Vector3 to=run.RivalPosition(r)-Eye;
                            if(to.magnitude>110||to.magnitude<4||Vector3.Dot(to.normalized,Rig.MotionVelocity.normalized)<.4f)continue;
                            Vector3 aim=run.RivalPosition(r)+UnityEngine.Random.insideUnitSphere*(to.magnitude*.03f);
                            Gun()(Eye,Eye,aim+(aim-Eye).normalized*2);
                            fired++;nextShot=run.Seconds+3;break;
                        }
                    }
                    if(run.Step(dt)){home_=true;break;}
                    // Puppets must glide: no frame may move a rival further than its speed allows (no snapping).
                    for(int r=0;r<run.RivalCount;r++)
                    {
                        float jump=(run.RivalPosition(r)-prev[r]).magnitude;
                        if(run.Racing&&jump>maxJump){maxJump=jump;jumpAt=run.RivalName(r)+" t="+run.Seconds.ToString("0.0");}
                        if(run.Racing)maxSpeed=Mathf.Max(maxSpeed,jump/dt);
                        prev[r]=run.RivalPosition(r);
                    }
                    if(run.Racing&&i%(72*20)==0)
                    {
                        var gaps=new List<string>();
                        for(int r=0;r<run.RivalCount;r++)gaps.Add(run.RivalName(r)+(run.RivalProgress(r)-run.Progress).ToString("+0;-0"));
                        for(int k=0;k<run.RemoteCount;k++)gaps.Add(run.RemoteName(k)+"#"+run.RemotePlace(k));
                        Debug.Log("ENCORE online guest pack t="+run.Seconds.ToString("0")+" place="+run.Place+" lap="+run.Lap+" v="+Rig.MotionVelocity.magnitude.ToString("0")+" "+string.Join(" ",gaps));
                    }
                    if(i%36==0)trace.Add(i+" t="+SkyjackOnlineTest.RaceTime.ToString("0.00")+" ring="+run.Passed+" place="+run.Place+" s="+run.Progress.ToString("0")+" v="+Rig.MotionVelocity.magnitude.ToString("0.0")+" complete="+run.Complete+" ended="+SkyjackOnlineTest.Ended);
                }
                Debug.Log("ENCORE online guest result complete="+run.Complete+" dnf="+run.Dnf+" place="+run.Place+" seconds="+run.Seconds.ToString("0.0")+" ring="+run.Passed+" shots="+fired+" hitsLanded="+run.HitsOnRivals+
                          " hitsTaken="+run.HitsTakenFromRivals+" shotsAtYou="+run.ShotsAtYou+" home="+home_+" puppetMaxStep="+maxJump.ToString("0.00")+"m ("+jumpAt+") puppetMaxSpeed="+maxSpeed.ToString("0")+"m/s");
                Debug.Log("ENCORE online guest race "+run.OnlineSummary);
                Debug.Log("ENCORE online guest room "+SkyjackOnlineTest.Summary);
                Debug.Log("ENCORE online guest feel "+run.FeelSummary);
                Debug.Log("ENCORE online guest results "+string.Join(" ",run.ResultEntries));
                if(maxJump>3f)throw new Exception("A puppet rival snapped "+maxJump.ToString("0.0")+" m in one frame");
                if(SkyjackOnlineTest.FiresAtYou<2||run.ShotsAtYou<SkyjackOnlineTest.FiresAtYou)throw new Exception("Host notes did not reach you: sent "+SkyjackOnlineTest.FiresAtYou+", seen "+run.ShotsAtYou);
                if(SkyjackOnlineTest.GuestClaimsAccepted<1||run.OnlineClaimsAccepted!=SkyjackOnlineTest.GuestClaimsAccepted)throw new Exception("Guest hit claims not accepted: "+run.OnlineClaimsAccepted+"/"+SkyjackOnlineTest.GuestClaimsAccepted);
                if(!run.Complete||!run.Dnf||!home_)throw new Exception("Race close (DNF) did not go home");
                loop.ReturnToLobby();
                if(loop.Heist!=null||!loop.Lobby.Visible||loop.UI.HudBand?.LiveObjective!=null)throw new Exception("Leaked guest session");
                Debug.Log("ENCORE online guest PASS");
            }
            finally{SkyjackOnlineTest.Disarm();File.WriteAllLines(Path.Combine(output,"online-guest.txt"),trace);}
        }

        static void RaceOnline()
        {
            SkyjackOnlineTest.ArmHost(2,150);
            const float dt=1f/72;
            bool home_=false,pilotShot=false,boardShot=false;int fired=0,firedAtPilots=0,boardFrames=0;float nextShot=0;
            var trace=new List<string>();
            try
            {
                loop.StartSkyjack();
                var run=loop.Heist;
                if(run==null||!run.Online)throw new Exception("Online race did not start");
                Vector3 root=run.transform.position;
                Debug.Log("ENCORE online start humans="+(run.RemoteCount+1)+" rivals="+run.RivalCount+" marks="+run.OnlineDistinctMarks+" raceTime="+SkyjackOnlineTest.RaceTime.ToString("0.0")+" grid="+(Eye-root).ToString("F1"));
                int neutral=10,retries=0;
                for(int i=0;i<72*900;i++)
                {
                    SkyjackOnlineTest.Advance(dt);
                    if(retries!=run.Retries){neutral=10;retries=run.Retries;}
                    Vector3 d;bool dodging=false;
                    if(!run.Racing||!run.Airborne||run.Complete)d=run.Goal-Eye;
                    else{d=run.PilotAim(46,out dodging)-Eye;Vector3 g=run.Goal-Eye;if(g.magnitude<30&&!dodging)d=g;}
                    float yaw=Mathf.Atan2(d.x,d.z)*Mathf.Rad2Deg;
                    float pitch=Mathf.Clamp(Mathf.Atan2(d.y,Mathf.Max(14,new Vector2(d.x,d.z).magnitude))*Mathf.Rad2Deg+2.3f,-40,36);
                    Rig.TraversalInputAllowed=true;
                    if(!run.Racing||run.Complete){Drive(yaw,0,false,false,0,dt);neutral=10;}
                    else if(neutral-->0)Drive(yaw,0,false,false,0,dt);
                    else if(!run.Airborne)Drive(yaw,0,false,false,1,dt);
                    else Drive(yaw,pitch,Rig.MotionVelocity.magnitude<54,true,0,dt);
                    Physics.SyncTransforms();
                    // A gunner who shoots the nearest racer ahead (rival or pilot) every ~3 s with human-ish aim error.
                    if(run.Racing&&run.Airborne&&!run.Complete&&run.Seconds>=nextShot)
                    {
                        Vector3 best=Vector3.zero;float bestD=110;bool pilot=false;
                        for(int r=0;r<run.RivalCount;r++){Vector3 to=run.RivalPosition(r)-Eye;if(to.magnitude<bestD&&to.magnitude>4&&Vector3.Dot(to.normalized,Rig.MotionVelocity.normalized)>.4f){bestD=to.magnitude;best=run.RivalPosition(r);pilot=false;}}
                        for(int k=0;k<run.RemoteCount;k++){if(!run.RemoteInRace(k))continue;Vector3 to=run.RemotePosition(k)-Eye;if(to.magnitude<bestD&&to.magnitude>4&&Vector3.Dot(to.normalized,Rig.MotionVelocity.normalized)>.4f){bestD=to.magnitude;best=run.RemotePosition(k)-Vector3.up*.4f;pilot=true;}}
                        if(bestD<110)
                        {
                            Vector3 aim=best+UnityEngine.Random.insideUnitSphere*(bestD*.03f);
                            Gun()(Eye,Eye,aim+(aim-Eye).normalized*2);
                            fired++;if(pilot)firedAtPilots++;
                            nextShot=run.Seconds+3;
                        }
                    }
                    if(run.Step(dt)){home_=true;break;}
                    if(!pilotShot&&run.Racing&&run.Airborne)
                        for(int k=0;k<run.RemoteCount;k++)
                        {
                            Vector3 to=run.RemotePosition(k)-Eye;
                            if(run.RemoteInRace(k)&&to.magnitude>12&&to.magnitude<35&&Vector3.Dot(to.normalized,Rig.MotionVelocity.normalized)>.5f)
                            {Capture("online-pilot",Eye,to);pilotShot=true;Debug.Log("ENCORE online capture pilot "+run.RemoteName(k)+" at "+to.magnitude.ToString("0")+" m");break;}
                        }
                    // The results card: half a second after you cross the line (still at speed), and when the room closes.
                    if(run.ResultsShowing)boardFrames++;
                    if(boardFrames==36){Capture("online-results-moving",Eye,Rig.Head.transform.forward);Debug.Log("ENCORE online capture results moving v="+Rig.MotionVelocity.magnitude.ToString("0")+" board "+(run.ResultsBoardPosition-Eye).magnitude.ToString("0.0")+" m ahead");}
                    if(!boardShot&&run.ResultsShowing&&SkyjackOnlineTest.Ended)
                    {Capture("online-results",Eye,Rig.Head.transform.forward);boardShot=true;
                     Debug.Log("ENCORE online capture results board "+(run.ResultsBoardPosition-Eye).magnitude.ToString("0.0")+" m ahead\n"+run.ResultsText);}
                    if(run.Racing&&i%(72*30)==0)
                    {
                        var gaps=new List<string>();
                        for(int r=0;r<run.RivalCount;r++)gaps.Add(run.RivalName(r)+(run.RivalProgress(r)-run.Progress).ToString("+0;-0"));
                        for(int k=0;k<run.RemoteCount;k++)gaps.Add(run.RemoteName(k)+(run.RemoteGone(k)?"(left)":"#"+run.RemotePlace(k)));
                        Debug.Log("ENCORE online pack t="+run.Seconds.ToString("0")+" place="+run.Place+" lap="+run.Lap+" v="+Rig.MotionVelocity.magnitude.ToString("0")+" "+string.Join(" ",gaps));
                    }
                    if(i%36==0)trace.Add(i+" t="+SkyjackOnlineTest.RaceTime.ToString("0.00")+" ring="+run.Passed+" place="+run.Place+" s="+run.Progress.ToString("0")+" v="+Rig.MotionVelocity.magnitude.ToString("0.0")+" complete="+run.Complete+" ended="+SkyjackOnlineTest.Ended);
                }
                Debug.Log("ENCORE online result complete="+run.Complete+" place="+run.Place+" seconds="+run.Seconds.ToString("0.0")+" laps="+string.Join(",",Array.ConvertAll(run.LapSeconds,x=>x.ToString("0.0")))+" retries="+run.Retries+
                          " shots="+fired+" atPilots="+firedAtPilots+" hitsLanded="+run.HitsOnRivals+" hitsTaken="+run.HitsTakenFromRivals+" home="+home_);
                Debug.Log("ENCORE online race "+run.OnlineSummary);
                Debug.Log("ENCORE online room "+SkyjackOnlineTest.Summary);
                var entries=run.ResultEntries;
                Debug.Log("ENCORE online results "+string.Join(" ",entries));
                Debug.Log("ENCORE online reported "+SkyjackOnlineTest.Reported);
                // Checks: marks spread, fire at several humans, hits both ways, finishes, ordering, the leaver gone, home.
                if(run.OnlineDistinctMarks<2)throw new Exception("Rivals not spread across humans");
                if(SkyjackOnlineTest.HumansFiredAt<2)throw new Exception("Rival fire reached only "+SkyjackOnlineTest.HumansFiredAt+" human(s)");
                if(SkyjackOnlineTest.PilotHitsByRivals<1)throw new Exception("No rival note landed on a remote pilot");
                if(SkyjackOnlineTest.PilotClaimsAccepted<1)throw new Exception("No remote pilot hit was accepted");
                if(!run.Complete||SkyjackOnlineTest.HumanFinishes<1)throw new Exception("No human finished: "+SkyjackOnlineTest.HumanFinishes);
                if(!SkyjackOnlineTest.Ended||!home_)throw new Exception("Race never closed and went home");
                bool racing=false;float last=-1;
                foreach(var e in entries)
                {
                    if(e.StartsWith("MOTH="))throw new Exception("Departed pilot still in the results");
                    float t=float.Parse(e.Substring(e.IndexOf('=')+1),System.Globalization.CultureInfo.InvariantCulture);
                    if(t<0){racing=true;continue;}
                    if(racing||t<last)throw new Exception("Results out of order: "+string.Join(" ",entries));
                    last=t;
                }
                loop.ReturnToLobby();
                if(loop.Heist!=null||!loop.Lobby.Visible||loop.UI.HudBand?.LiveObjective!=null)throw new Exception("Leaked online session");
                Debug.Log("ENCORE online PASS");
            }
            finally{SkyjackOnlineTest.Disarm();File.WriteAllLines(Path.Combine(output,"online.txt"),trace);}
        }

        static Func<SkyjackRun,Vector3?> detour; // where the pilot flies instead of along the line, or null (SkyjackTrackSmoke.cs: short cuts)
        // One simulated pilot flying with every toy on. Returns when the run is complete (or `until` seconds passed).
        static void Fly(SkyjackRun run,float until,float cruise,bool warp,List<string> trace,Action<int> each)
        {
            const float dt=1f/72;int neutral=10,retries=run.Retries;float next=0;
            for(int i=0;i<72*600&&!run.Complete&&run.Seconds<until;i++)
            {
                if(retries!=run.Retries){retries=run.Retries;Debug.Log("ENCORE feel respawn at ring "+run.Passed+" t="+run.Seconds.ToString("0.0")+" airborne="+run.Airborne+" v="+Rig.MotionVelocity.magnitude.ToString("0"));}
                bool dodging=false;Vector3 d=run.Goal-Eye;
                if(run.Racing&&run.Airborne)
                {
                    float ahead=SkyjackTest.Warping?60:cruise>44?46:36;
                    d=(warp&&SkyjackTest.Warping?run.Ahead(ahead):run.PilotAim(ahead,out dodging))-Eye;
                    Vector3 g=run.Goal-Eye;if(g.magnitude<(SkyjackTest.Warping?55:30)&&!dodging)d=g;
                    if(warp&&SkyjackTest.WarpReady&&run.Seconds>4)SkyjackTest.Warp(Rig.MotionVelocity);
                    if(SkyjackTest.Pedal(run)!=null&&SkyjackTest.Pedal(run)!=""&&run.Seconds>next){next=run.Seconds+3;run.UsePedal(false);}
                    if(warp)run.TrySwing();
                }
                if(detour!=null&&run.Racing&&run.Airborne){var to=detour(run);if(to.HasValue)d=to.Value-Eye;}
                float yaw=Mathf.Atan2(d.x,d.z)*Mathf.Rad2Deg,pitch=Mathf.Clamp(Mathf.Atan2(d.y,Mathf.Max(14,new Vector2(d.x,d.z).magnitude))*Mathf.Rad2Deg+2.3f,-40,36);
                Rig.TraversalInputAllowed=true;
                if(!run.Racing){Drive(yaw,0,false,false,0,dt);neutral=10;}
                else if(neutral-->0&&!run.Airborne)Drive(yaw,0,false,false,0,dt);
                else if(!run.Airborne)Drive(yaw,0,false,false,1,dt);
                else Drive(yaw,pitch,Rig.MotionVelocity.magnitude<cruise,true,0,dt);
                Physics.SyncTransforms();
                SkyjackTest.StepSpeed(loop,dt);
                run.Step(dt);
                each?.Invoke(i);
                if(i%18==0)trace.Add(i+" t="+run.Seconds.ToString("0.0")+" ring="+run.Passed+" place="+run.Place+" s="+run.Progress.ToString("0")+" v="+Rig.MotionVelocity.magnitude.ToString("0.0")+" heat="+SkyjackTest.Heat.ToString("0")+(SkyjackTest.Warping?" WARP":"")+" pedal="+SkyjackTest.Pedal(run)+" fuel="+Rig.JetpackFuel.ToString("0.00"));
            }
        }

        static void Loud()
        {
            SkyjackTest.Toys(true);
            foreach(float cruise in new[]{34f,46f})
            {
                var trace=new List<string>();
                try
                {
                    loop.StartSkyjack();var run=loop.Heist;
                    if(run==null)throw new Exception("Loud race did not start");
                    float heat=0,top=0,sum=0;int n=0,warpFrames=0;bool shotWarp=false,shotRiver=false,shotPedals=false;
                    Fly(run,600,cruise,true,trace,i=>
                    {
                        if(!run.Racing)return;
                        float v=Rig.MotionVelocity.magnitude;heat+=SkyjackTest.Heat;top=Mathf.Max(top,v);sum+=v;n++;if(SkyjackTest.Warping)warpFrames++;
                        if(cruise<40&&!shotWarp&&SkyjackTest.Warping&&v>60){shotWarp=true;Capture("loud-warp",Eye,Rig.MotionVelocity);}
                        if(cruise<40&&!shotPedals&&run.Airborne&&run.Passed>3){float far=SkyjackTest.PedalAhead(run);if(far>12&&far<26){shotPedals=true;Capture("loud-pedals",Eye,run.Facing);}}
                        if(cruise<40&&!shotRiver&&run.Lap==2&&run.Passed%3==1){shotRiver=true;Capture("loud-lap2",Eye,run.Facing);}
                    });
                    Debug.Log("ENCORE result loud cruise="+cruise+" complete="+run.Complete+" place="+run.Place+" seconds="+run.Seconds.ToString("0.0")+" laps="+string.Join(",",Array.ConvertAll(run.LapSeconds,x=>x.ToString("0.0")))+" retries="+run.Retries+" gold="+run.Gold+
                        " hitsTaken="+run.HitsTakenFromRivals+" bonks="+run.HazardHitCount+" meanHeat="+(heat/Mathf.Max(1,n)).ToString("0")+" meanV="+(sum/Mathf.Max(1,n)).ToString("0.0")+" topV="+top.ToString("0")+" warpSeconds="+(warpFrames/72f).ToString("0.0"));
                    Debug.Log("ENCORE feel loud "+run.TrickSummary);
                    if(!run.Complete)throw new Exception("Loud race did not finish: ring "+run.Passed);
                    // AGAIN: the same stage, a new countdown.
                    for(int k=0;k<72*4&&!run.ResultPosters;k++){SkyjackTest.StepSpeed(loop,1f/72);run.Step(1f/72);}
                    if(!run.ResultPosters)throw new Exception("No posters");
                    run.TakeResult(0);
                    bool done=false;for(int k=0;k<72*3&&!done;k++)done=run.Step(1f/72);
                    if(!done||!SkyjackTest.HasNext(run))throw new Exception("AGAIN was not taken");
                    var before=DateTime.Now;loop.FinishSkyjack();
                    if(loop.Heist==null||loop.Heist==run)throw new Exception("AGAIN did not restart");
                    float wait=0;while(!loop.Heist.Racing&&wait<8){Drive(0,0,false,false,0,1f/72);loop.Heist.Step(1f/72);wait+=1f/72;}
                    Debug.Log("ENCORE result again in "+(DateTime.Now-before).TotalMilliseconds.ToString("0")+" ms, green after "+wait.ToString("0.0")+" s");
                    if(wait>4.2f)throw new Exception("AGAIN is slow");
                    if(cruise<40)
                    {
                        // Every pedal once, in the first seconds of a race.
                        var again=loop.Heist;int kind=1;float at=6;
                        Fly(again,40,cruise,false,trace,i=>{if(kind<=6&&again.Airborne&&again.Seconds>at){at+=5;SkyjackTest.Give(again,kind);if(kind==1||kind==6)Capture("pedal-"+kind,Eye,Rig.MotionVelocity);kind++;}});
                        Debug.Log("ENCORE feel pedals "+again.TrickSummary);
                    }
                    loop.ReturnToLobby();
                    if(loop.Heist!=null||!loop.Lobby.Visible||loop.UI.HudBand?.LiveObjective!=null)throw new Exception("Leaked loud session");
                }
                finally{File.WriteAllLines(Path.Combine(output,"loud-"+cruise+".txt"),trace);}
            }
        }

        static void Trial()
        {
            var trace=new List<string>();
            try
            {
                var run=SkyjackTest.Start(loop,"soundhole",true);
                if(run==null||!SkyjackTest.Trial(run))throw new Exception("Trial did not start");
                Fly(run,200,40,true,trace,null);
                Debug.Log("ENCORE result trial complete="+run.Complete+" seconds="+run.Seconds.ToString("0.00")+" retries="+run.Retries+" ring="+run.Passed);
                if(!run.Complete)throw new Exception("Trial did not finish");
                for(int k=0;k<72*4&&!run.ResultPosters;k++)run.Step(1f/72);
                run.TakeResult(0);
                Fly(run,30,44,true,trace,i=>{if(i==72*9)Capture("trial-ghost",Eye,run.Facing);});
                Debug.Log("ENCORE result trial again ring="+run.Passed+" seconds="+run.Seconds.ToString("0.00"));
                if(run.Passed<2)throw new Exception("Trial AGAIN did not fly");
                loop.ReturnToLobby();
                if(loop.Heist!=null||!loop.Lobby.Visible)throw new Exception("Leaked trial session");
            }
            finally{File.WriteAllLines(Path.Combine(output,"trial.txt"),trace);}
        }

        static bool jetPilot, proPilot;
        static bool AnySlowed(SkyjackRun run){for(int r=0;r<run.RivalCount;r++)if(run.RivalSlowed(r))return true;return false;}
        static Action<Vector3,Vector3,Vector3> Gun()
        {
            var evt=loop.Gameplay.GetType().GetField("LocalBulletSegment",BindingFlags.NonPublic|BindingFlags.Instance);
            return (Action<Vector3,Vector3,Vector3>)evt.GetValue(loop.Gameplay);
        }

        static void Race(SkyjackRun run,bool challenge)
        {
            Vector3 root=run.transform.position;
            var sections=new[]{"neck","soundhole","inside","chicane","kick","hihat","horn","coil","bell","keys","piano","organ","weave","corkscrew","harp"};
            int nextSection=0;
            if(!challenge)
            {
                Capture("grid",root+new Vector3(0,4,-22),new Vector3(0,-.05f,1));
            }
            var trace=new List<string>();
            const float dt=1f/72;
            int previous=-1, retries=0, neutral=10, fired=0;
            float nextShot=0, nextStomp=0, minFuel=1;
            bool rivalShot=false,home_=false;
            var goldNear=new float[8];for(int k=0;k<8;k++)goldNear[k]=1e6f;
            var tried=new HashSet<int>();int chasing=-1,chaseRetries=0,triedLap=0;
            try
            {
                for(int i=0;i<72*900&&!run.Complete;i++)
                {
                    if(run.Passed!=previous||run.Retries!=retries)
                    {
                        if(retries!=run.Retries){neutral=10;chasing=-1;chaseRetries=run.Retries;}
                        retries=run.Retries;previous=run.Passed;
                        Debug.Log("ENCORE ring="+previous+" lap="+run.Lap+" place="+run.Place+" retry="+retries+" t="+run.Seconds.ToString("0.00")+" at "+(Eye-root).ToString("F1"));
                    }
                    if(challenge&&!jetPilot&&!proPilot&&run.Passed>=8)break;
                    if(retries>6)break;
                    Vector3 d;
                    bool dodging=false;
                    if(!run.Racing||!run.Airborne)d=run.Goal-Eye;
                    else
                    {
                        // Careful pilots (average, pro) read hazards like the rivals do; the strong jet pilot ignores them.
                        Vector3 aim=jetPilot?run.Ahead(36):run.PilotAim(proPilot?46:36,out dodging);
                        d=aim-Eye;
                        Vector3 g=run.Goal-Eye;
                        if(g.magnitude<30&&!dodging)d=g;
                    }
                    if(challenge&&!jetPilot&&!proPilot&&run.Passed==4&&retries==0&&run.Airborne)d+=new Vector3(90,0,0);
                    // Lap 2 (pro: every lap): take every gold ring.
                    if(run.Lap!=triedLap){tried.Clear();triedLap=run.Lap;}
                    if((!challenge&&run.Lap==2||proPilot)&&run.Airborne&&!dodging)
                        for(int k=0;k<run.GoldCount;k++)
                        {
                            Vector3 to=run.GoldCentre(k)-Eye;
                            if(!run.GoldUsedThisLap(k)&&(chasing==k||!tried.Contains(k))&&to.magnitude<90&&(run.Goal-Eye).magnitude>to.magnitude+5&&Vector3.Dot(to.normalized,Rig.MotionVelocity.normalized)>.35f)
                            {if(chasing!=k)Debug.Log("ENCORE chase gold "+k+" from "+to.magnitude.ToString("0")+" m, eye "+(Eye-root).ToString("F0")+" gold "+(run.GoldCentre(k)-root).ToString("F0"));
                             d=to;tried.Add(k);chasing=k;break;}
                        }
                    float yaw=Mathf.Atan2(d.x,d.z)*Mathf.Rad2Deg;
                    float pitch=Mathf.Clamp(Mathf.Atan2(d.y,Mathf.Max(14,new Vector2(d.x,d.z).magnitude))*Mathf.Rad2Deg+2.3f,-40,36);
                    Rig.TraversalInputAllowed=true;
                    if(!run.Racing){Drive(yaw,0,false,false,0,dt);neutral=10;}
                    else if(neutral-->0)Drive(yaw,0,false,false,0,dt);
                    else if(!run.Airborne)Drive(yaw,0,false,false,1,dt);
                    else Drive(yaw,pitch,Rig.MotionVelocity.magnitude<(proPilot?54:jetPilot?46:34),true,0,dt);
                    Physics.SyncTransforms();
                    if(run.Airborne)minFuel=Mathf.Min(minFuel,Rig.JetpackFuel);
                    // 0.5.5: no guns. It swings at whoever flies beside it (the weak one only now and then) and stomps every pedal.
                    if(run.Racing&&run.Airborne&&run.Seconds>=nextShot&&run.TrySwing()){fired++;nextShot=run.Seconds+(proPilot||jetPilot?1:4);if(!challenge&&!rivalShot){Capture("rival",Eye,Rig.MotionVelocity);rivalShot=true;}}
                    if(!string.IsNullOrEmpty(run.HeldPedal)&&run.Seconds>nextStomp){nextStomp=run.Seconds+3;run.UsePedal(false);}
                    if(run.Lap==2)for(int k=0;k<run.GoldCount&&k<8;k++)goldNear[k]=Mathf.Min(goldNear[k],(run.GoldCentre(k)-Eye).magnitude);
                    run.Step(dt);
                    if(!challenge&&run.Lap==1&&run.Passed>=1&&nextSection<sections.Length&&run.Airborne&&
                       Mathf.Repeat(run.Progress,SkyjackRun.TrackLength)>=SkyjackRun.SectionS(sections[nextSection])&&
                       Mathf.Repeat(run.Progress,SkyjackRun.TrackLength)<SkyjackRun.SectionS(sections[nextSection])+60)
                    {
                        Debug.Log("ENCORE capture "+sections[nextSection]+" eye="+(Eye-root).ToString("F1")+" facing="+run.Facing.ToString("F2")+" progress="+run.Progress.ToString("0"));
                        Capture(sections[nextSection],Eye,run.Facing-Vector3.up*.08f);
                        nextSection++;
                    }
                    else if(!challenge&&run.Passed>=1&&nextSection<sections.Length&&Mathf.Repeat(run.Progress,SkyjackRun.TrackLength)>=SkyjackRun.SectionS(sections[nextSection])+60&&run.Lap==1)
                        nextSection++;
                    if((!challenge||proPilot)&&run.Racing&&i%(72*20)==0)
                    {
                        var gaps=new List<string>();
                        for(int r=0;r<run.RivalCount;r++)gaps.Add(run.RivalName(r)+(run.RivalProgress(r)-run.Progress).ToString("+0;-0"));
                        Debug.Log("ENCORE pack t="+run.Seconds.ToString("0")+" place="+run.Place+" v="+Rig.MotionVelocity.magnitude.ToString("0")+" pace="+run.RivalPace.ToString("0.0")+" "+string.Join(" ",gaps));
                    }
                    if(i%18==0)trace.Add(i+" ring="+run.Passed+" lap="+run.Lap+" place="+run.Place+" s="+run.Progress.ToString("0")+" v="+Rig.MotionVelocity.magnitude.ToString("0.0")+" fuel="+Rig.JetpackFuel.ToString("0.00")+" notes="+run.LiveSourNotes+" "+(Eye-root).ToString("F1"));
                }
                var laps=run.LapSeconds;
                Debug.Log("ENCORE result challenge="+challenge+" complete="+run.Complete+" place="+run.Place+" seconds="+run.Seconds.ToString("0.0")+
                          " laps="+string.Join(",",Array.ConvertAll(laps,x=>x.ToString("0.0")))+" retries="+run.Retries+" gold="+run.Gold+
                          " swings="+fired+" hitsOnRivals="+run.HitsOnRivals+" hitsTaken="+run.HitsTakenFromRivals+" minFuel="+minFuel.ToString("0.00"));
                if(!challenge)Debug.Log("ENCORE gold closest lap 2: "+string.Join(", ",Array.ConvertAll(goldNear,x=>x.ToString("0.0"))));
                Debug.Log("ENCORE feel challenge="+challenge+" jet="+jetPilot+" pro="+proPilot+" "+run.FeelSummary);
                var bonks=new List<string>();
                for(int r=0;r<run.RivalCount;r++)bonks.Add(run.RivalName(r)+"="+run.RivalBonks(r));
                Debug.Log("ENCORE hazards sites="+run.HazardCount+" you="+run.HazardHitCount+" rivals "+string.Join(" ",bonks));
                Debug.Log("ENCORE hazard sites: "+run.HazardSiteSummary);
                if(run.Complete)
                {
                    var finish=new List<string>();
                    for(int r=0;r<run.RivalCount;r++)finish.Add(run.RivalName(r)+"="+(run.RivalFinish(r)>=0?run.RivalFinish(r).ToString("0.0")+"s":(run.RivalProgress(r)-3*SkyjackRun.TrackLength).ToString("0")+"m"));
                    Debug.Log("ENCORE rivals finish you="+run.Seconds.ToString("0.0")+" "+string.Join(" ",finish));
                }
                for(int r=0;r<run.RivalCount;r++)Debug.Log("ENCORE rival "+run.RivalName(r)+" progress="+run.RivalProgress(r).ToString("0"));
                if(jetPilot||proPilot)Debug.Log("ENCORE "+(proPilot?"pro":"strong")+" pilot laps "+string.Join(",",Array.ConvertAll(run.LapSeconds,x=>x.ToString("0.0")))+" place "+run.Place+", retries "+run.Retries);
                else if(challenge)
                {
                    if(run.Retries<1||run.Passed<8)throw new Exception("Respawn path failed");
                }
                else
                {
                    if(!run.Complete||laps.Length!=3)throw new Exception("Race did not finish: ring "+run.Passed);
                    if(run.HitsOnRivals<1)throw new Exception("Never hit a rival");
                    // Two seconds after the line the posters come up; HOME is the last one.
                    for(int k=0;k<72*4&&!run.ResultPosters;k++)run.Step(dt);
                    if(!run.ResultPosters)throw new Exception("No results posters");
                    SkyjackTest.DealPosters();Capture("posters",Eye,Rig.Head.transform.forward);
                    run.TakeResult(-1);
                    for(int k=0;k<72*3&&!home_;k++)home_=run.Step(dt);
                    if(!home_)throw new Exception("Missing finish exit");
                }
                loop.ReturnToLobby();
                if(loop.Heist!=null||!loop.Lobby.Visible||loop.UI.HudBand?.LiveObjective!=null)throw new Exception("Leaked session");
            }
            finally {File.WriteAllLines(Path.Combine(output,proPilot?"pro.txt":jetPilot?"strong.txt":challenge?"challenge.txt":"flight.txt"),trace);}
        }
        static MethodInfo advance, syncHead, tickRecovery; static FieldInfo gripSprintField, groundedField;
        static readonly List<FieldInfo> xrFlags = new List<FieldInfo>();
        static R23VRRig Rig { get { return loop.Rig; } }
        static Vector3 Feet { get { return Rig.transform.position; } }
        static Vector3 Eye { get { return Rig.Head.transform.position; } }
        static bool Grounded { get { return (bool)groundedField.GetValue(Rig); } }
        static Float3 F(Vector3 v) { return new Float3(v.x, v.y, v.z); }

        static void BindRig()
        {
            const BindingFlags I = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;
            advance = typeof(R23VRRig).GetMethod("Advance", I, null, new[] { typeof(DeviceSample), typeof(float) }, null);
            syncHead = typeof(R23VRRig).GetMethod("SynchronizeSourceHead", I, null, Type.EmptyTypes, null);
            tickRecovery = typeof(R23VRRig).GetMethod("TickHeadRecovery", I, null, Type.EmptyTypes, null);
            gripSprintField = typeof(R23VRRig).GetField("gripSprint", I);
            groundedField = typeof(R23VRRig).GetField("grounded", I);
            if (advance == null || syncHead == null || tickRecovery == null || groundedField == null) throw new InvalidOperationException("R23VRRig Advance/SynchronizeSourceHead/TickHeadRecovery/grounded not found");
            xrFlags.Clear();
            foreach (var n in new[] { "Tracking", "SessionFocused", "DisplayRunning" })
            {
                var f = typeof(R23VRRig).GetField("<" + n + ">k__BackingField", I);
                if (f == null) throw new InvalidOperationException("R23VRRig." + n + " backing field not found");
                xrFlags.Add(f);
            }
        }

        /// <summary>One step of player input: neutral head (local 0, 1.7, 0) looking along yaw/pitch, hands in front,
        /// X, Y and the left stick; the rig's Update order (source-head sync, Advance, head recovery).</summary>
        static void Drive(float yaw, float pitch, bool x, bool y, float stickY, float seconds)
        {
            var rig = Rig; var head = rig.Head.transform;
            head.localPosition = new Vector3(0f, 1.7f, 0f);
            head.localRotation = Quaternion.Euler(-pitch, Mathf.DeltaAngle(rig.transform.eulerAngles.y, yaw), 0f);
            var look = head.rotation;
            rig.Right.SetPositionAndRotation(head.position + look * new Vector3(.17f, -.20f, .38f), look);
            rig.Left.SetPositionAndRotation(head.position + look * new Vector3(-.19f, -.24f, .34f), look);
            var left = new HandSample { Tracked = true, Primary = x, Secondary = y, StickY = stickY, Position = F(rig.transform.InverseTransformPoint(rig.Left.position)) };
            var right = new HandSample { Tracked = true, Position = F(rig.transform.InverseTransformPoint(rig.Right.position)) };
            rig.SmokeTrackedHands(left, right);
            bool grip = gripSprintField != null && (bool)gripSprintField.GetValue(rig);
            foreach (var f in xrFlags) f.SetValue(rig, true);
            if (rig.UseSourceHeadHull && !rig.CarrierActive) syncHead.Invoke(rig, null);
            var sample = R23InputProjection.Sample(rig.SessionFocused && rig.Tracking, rig.Tracking, F(rig.transform.InverseTransformPoint(head.position)), left, right, rig.Paused || rig.GameplayBlocked && !rig.MenuLocomotion, rig.PrimaryHand, rig.ReservePrimaryMarkTurn, grip);
            advance.Invoke(rig, new object[] { sample, seconds });
            tickRecovery.Invoke(rig, null);
        }

    }
}
#endif
