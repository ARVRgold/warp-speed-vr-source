// The M60's lid without Unity: the real rules (R23RoundState), hands that move as numbers.   tools/speed-weapons/m60/test.sh
using System;using Ashfall.Core;using Ashfall.Modules.WeaponHandling;using Ashfall.Integration.Playable.HandsWeapons;
static class SlapTest
{
    static int bad;static void Need(bool ok,string what){Console.WriteLine((ok?"ok   ":"FAIL ")+what);if(!ok)bad++;}
    sealed class Sees:IInteractionQuery{public bool HasLineOfSight(string a,string b,Float3 c,Float3 d,float e){return true;}}
    static R23RoundState Fresh(R24M60Stage want)
    {
        var s=new R23RoundState(new string[0],new Sees(),true);if(!s.RegisterWeaponInstance("t/m60","m60",1))throw new Exception("no m60");s.SelectWeapon("t/m60");
        for(int i=0;i<12&&s.M60.Stage!=want;i++){var input=new HandlingInput{Enabled=true,PrimaryTracked=true,SupportTracked=true,Desktop=true};s.StepM60(.2f,input,i==0?HandlingAction.Eject:HandlingAction.ReloadStep,default(R23ShotPose),false);}
        if(s.M60.Stage!=want)throw new Exception("stage "+s.M60.Stage+" instead of "+want);Move(s,new Float3(0,.8f,0),new Float3(0,.8f,0),.1f,false,false);return s;
    }
    static void Move(R23RoundState s,Float3 a,Float3 b,float seconds,bool grip,bool left,bool lateGrip=false)
    {
        const float dt=1f/72;int n=Math.Max(1,(int)(seconds/dt));for(int i=0;i<=n;i++){float f=i/(float)n;var input=new HandlingInput{Enabled=true,PrimaryTracked=true,SupportTracked=true,LeftHanded=left,Grip=grip&&(!lateGrip||i>1),SupportLocal=new Float3(a.X+(b.X-a.X)*f,a.Y+(b.Y-a.Y)*f,a.Z+(b.Z-a.Z)*f)};s.StepM60(dt,input,HandlingAction.Sample,default(R23ShotPose),false);}
    }
    static Float3 Off(Float3 p,float x,float y,float z){return new Float3(p.X+x,p.Y+y,p.Z+z);}
    static int Main()
    {
        foreach(bool left in new[]{false,true})
        {
            string who=left?"left-handed: ":"right-handed: ";var lid=R24M60Definition.Grab(R24M60Stage.BoxSeated,left);
            var s=Fresh(R24M60Stage.BoxSeated);Move(s,Off(lid,0,.22f,0),Off(lid,0,-.02f,0),.24f,false,left);Need(s.M60.Stage==R24M60Stage.NeedsCharge,who+"open hand slaps the lid at 1 m/s: "+s.M60.Stage);
            s=Fresh(R24M60Stage.BoxSeated);Move(s,Off(lid,.08f,.25f,.10f),Off(lid,.08f,.02f,.10f),.12f,false,left);Need(s.M60.Stage==R24M60Stage.NeedsCharge,who+"a hard slap 13 cm beside it: "+s.M60.Stage);
            s=Fresh(R24M60Stage.BoxSeated);Move(s,Off(lid,0,.22f,0),Off(lid,0,-.02f,0),1.2f,false,left);Need(s.M60.Stage==R24M60Stage.BoxSeated,who+"an open hand lowered slowly (.2 m/s) does nothing: "+s.M60.Stage);
            s=Fresh(R24M60Stage.BoxSeated);Move(s,Off(lid,.45f,.22f,0),Off(lid,.45f,-.10f,0),.24f,false,left);Need(s.M60.Stage==R24M60Stage.BoxSeated,who+"a hand that falls 45 cm beside it does nothing: "+s.M60.Stage);
            s=Fresh(R24M60Stage.BoxSeated);Move(s,Off(lid,0,.24f,0),Off(lid,0,.24f,0),.1f,false,left);Move(s,Off(lid,0,.24f,0),Off(lid,0,.02f,0),1.2f,true,left,true);Need(s.M60.Stage==R24M60Stage.NeedsCharge,who+"gripped 24 cm over it and pulled down slowly: "+s.M60.Stage);
            foreach(var stage in new[]{R24M60Stage.NeedsFeed,R24M60Stage.BoxSeated,R24M60Stage.NeedsCharge})
            {
                var at=stage==R24M60Stage.NeedsCharge?R24M60Definition.Handle(left):R24M60Definition.Grab(stage,left);float r=0;while(r<1&&R24M60Definition.Reach(Off(at,0,r,0),at,.105f))r+=.002f;Need(r>.250f&&r<.262f,who+stage+": found from "+(r*100).ToString("0.0")+" cm above (was 16.0)");
            }
            var seat=R24M60Definition.Seat(left);float q=0;while(q<1&&R24M60Definition.Reach(Off(seat,0,q,0),seat,.105f))q+=.002f;Need(q<.17f,who+"the box itself keeps its reach: "+(q*100).ToString("0.0")+" cm");
        }
        Console.WriteLine(bad==0?"M60 LID PASS":"M60 LID FAIL "+bad);return bad==0?0:1;
    }
}
