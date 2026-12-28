#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.World.Loot;
using Ashfall.Modules.WeaponHandling;
using UnityEngine;
namespace Ashfall.Editor.Playable
{
    // 0.4.0, the stage weapons from THE PIT (campaign/speed/v040/W-LOG.md), real scene and physics: registration in every list, world pickup,
    // what they do to the practice target, pictures in the hands and on another player.
    // Run alone: V020NewGunSmoke.Run ... -ashfallArsenalOnly true -ashfallArsenalGroups V040Axe
    public sealed partial class R23ArsenalPickupSmoke
    {
        void StageRegistered(Group g,string id,int catalog,bool blade)
        {
            var h=loop.Gameplay;Need(Array.IndexOf(h.AvailableWeaponIds,id)==catalog-7,"hands slot of "+id+": "+Array.IndexOf(h.AvailableWeaponIds,id));
            Need(R23WeaponPickupRules.CatalogIndex(id)==catalog&&R24PlayableMatchRules.CatalogItem(catalog)==id,id+" catalog byte");
            Need(R24PlayableMatchRules.IsHostItem(id)&&Array.IndexOf(R24PlayableMatchRules.StartWeapons,id)>=0,id+" missing in host items or start weapons");
            var rules=R24PlayableMatchRules.ForPreset("team_respawn",loop.Map.MapId);Need(rules.ItemEnabled(id)&&!rules.WithItem(id,false).ItemEnabled(id)&&rules.WithItem(id,false).ItemEnabled("scorch")&&!rules.WithAllItems(false).ItemEnabled(id),id+" host switch");
            Need(rules.With("items_off","0").ItemEnabled(id)&&rules.With("items_off","200000000000").ItemEnabled(id),"an old host's item list must not take "+id+" away");
            Need(Array.IndexOf(blade?SpeedStartingLoadout.Sidearms:SpeedStartingLoadout.Primaries,id)>=0,id+" not in the start kit");
            Need(R24LanLoadout.Melee(id)==blade,id+" melee flag");R24LanBallisticProfile profile;Need(blade||R24LanBallisticProfile.TryRead(id,out profile),id+" has no ballistics for the room");
            Need(R33StageTest.Picture(id),id+" has no picture");
            int drawn=0,sites=0;foreach(string map in new[]{"screamline","demo-arena","amp-sky","no-vacancy","starwell","hot-wax"})for(int s=0;s<60;s++){sites++;foreach(var p in R24MixedLootRecipe.Cache(map,s))if(p.Catalog==catalog)drawn++;}
            Need(drawn>0,id+" never lies on a map");Note(g,"registered: hands slot "+(catalog-7)+", catalog "+catalog+", host switch, start kit, picture; "+drawn+" on the ground in "+sites+" sites of six maps");
        }
        string StagePick(string id,Group g)
        {
            var h=loop.Gameplay;ResetAtSite();h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));Bounds b;Vector3 at=Vector3.zero;Quaternion rot=Quaternion.identity;
            Need(h.TryGetWeaponBounds(id,out b)&&R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,b,out at,out rot),id+" placement refused");string action;Need(h.SpawnWorldWeapon(id,1,at,rot,out action),id+" world copy refused");
            AimWorldWeapon(action,1,1.1f);Neutral();h.TickInput(.02f,Frame(0,.8f));Need(h.HasWeapon&&h.ActiveWeaponId==id,id+" pickup failed: active "+h.ActiveWeaponId);
            h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));if(g!=null)Note(g,"picked up from the ground; size "+b.size.ToString("F2")+" m, name "+h.ActiveWeaponName);return action;
        }
        /// <summary>The hand so that the blade (model +Y) points along up and its flat side along face.</summary>
        void BladePose(Vector3 at,Vector3 up,Vector3 face){loop.Rig.Right.SetPositionAndRotation(at,Quaternion.LookRotation(face,up)*Quaternion.Inverse(R23TrackedGripPose.LocalRotation));Physics.SyncTransforms();}
        /// <summary>One sweep from right to left through the target's chest with the hand at the given speed. Returns the health it cost; the clock moves on by gap seconds in all.</summary>
        float Sweep(float handSpeed,float gap,bool heal=true)
        {
            var h=loop.Gameplay;if(heal)h.ResetPracticeTargets();var aim=h.PracticeAimPoint(0,false);var head=loop.Rig.Head.transform.position;var way=Vector3.ProjectOnPlane(aim-head,Vector3.up).normalized;var side=Vector3.Cross(Vector3.up,way);
            const float dt=1f/72f;float half=.42f,used=0;int frames=Mathf.Max(6,Mathf.CeilToInt(half*2/handSpeed/dt));var middle=aim-way*.86f;
            // Lead in with the blade up, so the way back never touches anybody.
            for(int k=0;k<4;k++){BladePose(middle+side*half-way*.25f,Vector3.up,-side);h.TickInput(dt,Frame(0,.8f));used+=dt;}
            float before=h.ReadPracticeTarget(0).Health;
            for(int k=0;k<=frames;k++){float t=k/(float)frames;var blade=Quaternion.AngleAxis(Mathf.Lerp(52,-52,t),Vector3.up)*way;BladePose(middle+side*Mathf.Lerp(half,-half,t),blade,Vector3.Cross(blade,Vector3.up));h.TickInput(dt,Frame(0,.8f));used+=dt;}
            float lost=before-h.ReadPracticeTarget(0).Health;
            while(used<gap){BladePose(middle-side*half-way*.35f,Vector3.up,side);h.TickInput(Mathf.Min(.05f,gap-used+.0001f),Frame(0,.8f));used+=Mathf.Min(.05f,gap-used+.0001f);}
            return lost;
        }
        IEnumerator StageAxe(Group g)
        {
            const string id="axe";var h=loop.Gameplay;StageRegistered(g,id,47,true);int rings=0;Vector3 rang=Vector3.zero;Action<Vector3> heard=p=>{rings++;rang=p;};h.ChordRang+=heard;GameObject other=null;
            try
            {
                StagePick(id,g);PlacePracticeOnActualFloor();h.SetPracticeTargetsVisible(true);yield return null;float end=Time.realtimeSinceStartup+20;while(!R33StageTest.Ready(h)&&Time.realtimeSinceStartup<end)yield return null;
                Need(R33StageTest.Ready(h)&&R33StageTest.Sounds(h)>=20&&R33StageTest.Bits(h)>=0,"stage kit: "+R33StageTest.Sounds(h)+" sounds");
                float full=Sweep(3f,3f),slow=Sweep(1f,3f);Need(full>=84&&full<=90.01f,"a full swing costs "+full);Need(slow>=42&&slow<=66,"a slow swing costs "+slow);
                float first=Sweep(3f,.2f),again=Sweep(3f,3f,false);Need(first>=84&&again<=.01f,"two swings within half a second: "+first+" and "+again);
                Need(rings==0,"rang without a rhythm: "+rings);
                for(int k=0;k<3;k++)Sweep(3f,2.2f);Need(rings==0,"rang at 2.2 s a swing");
                Sweep(3f,3f);var beats=new List<string>();for(int k=0;k<6;k++){Sweep(3f,.8f);beats.Add(rings.ToString());}
                Need(rings==2&&beats[1]=="0"&&beats[2]=="1"&&beats[5]=="2","six swings at .8 s must ring on the third and the sixth: "+string.Join(",",beats));Need(Vector3.Distance(rang,h.PracticeAimPoint(0,false))<1.2f,"the chord rang "+Vector3.Distance(rang,h.PracticeAimPoint(0,false))+" m from the target");
                Note(g,"swing at 3 m/s "+full.ToString("F0")+", at 1 m/s "+slow.ToString("F0")+"; second swing .2 s later "+again.ToString("F0")+"; rhythm .8 s: rings after hits "+string.Join(",",beats)+"; 2.2 s: none; kit "+R33StageTest.Sounds(h)+" sounds");
                // Pictures: at rest, in the swing, the ring.
                var eye=loop.Rig.Head.transform;var right=Vector3.Cross(Vector3.up,forward);
                BladePose(eye.position+forward*.42f+right*.16f-Vector3.up*.36f,(Vector3.up*1f+forward*.55f-right*.28f).normalized,(forward-Vector3.up*.45f).normalized);for(int k=0;k<4;k++){h.TickInput(.02f,Frame(0,.8f));yield return null;}
                string a=R23SmokeControl.Capture(loop.Rig.Head,"v040-axe-hand");
                Sweep(3f,3f);Sweep(3f,.8f);Sweep(3f,.8f);Sweep(3f,.55f);for(int k=0;k<3;k++)yield return null;
                var aim=h.PracticeAimPoint(0,false);var way=Vector3.ProjectOnPlane(aim-eye.position,Vector3.up).normalized;BladePose(aim-way*1.25f-Vector3.Cross(Vector3.up,way)*.35f,(way+Vector3.up*.6f).normalized,Vector3.up);h.TickInput(.02f,Frame(0,.8f));
                string b=R23SmokeControl.Capture(loop.Rig.Head,"v040-axe-chord");int bits=R33StageTest.Bits(h);Need(bits>8,"the chord drew "+bits+" bits");
                Sweep(3f,3f);Sweep(3f,.8f);Sweep(3f,.8f);Sweep(3f,.3f);for(int k=0;k<2;k++)yield return null;string far=StageSide("v040-axe-chord-side",aim,way,3.8f);
                var show=StageOther(id,out other);while(show.MoveNext())yield return show.Current;
                Note(g,"pictures "+a+" , "+b+" , "+far+" , "+stagePicture+"; bits in the ring "+bits);
            }
            finally{h.ChordRang-=heard;if(other!=null)UnityEngine.Object.Destroy(other);ResetAtSite();}
        }
        // ---- the two that throw
        IEnumerator StageSettle(string id){for(int settle=0;settle<30;settle++){AimAtPractice();yield return null;yield return null;if(AimSettled())break;}Need(AimSettled(),id+" bore never settled on the practice target: "+ShotDiagnosis());}
        IEnumerator StageReady(){var h=loop.Gameplay;float end=Time.realtimeSinceStartup+25;while(!R33StageTest.Ready(h)&&Time.realtimeSinceStartup<end)yield return null;Need(R33StageTest.Ready(h)&&R33StageTest.Sounds(h)>=20,"stage kit: "+R33StageTest.Sounds(h)+" sounds");}
        void Pump(){var h=loop.Gameplay;loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(.8f,.8f));loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.11f;h.TickInput(.02f,Frame(.8f,.8f));}
        IEnumerator StageShirt(Group g)
        {
            const string id="shirtgun";var h=loop.Gameplay;StageRegistered(g,id,48,false);GameObject other=null;var ends=new List<string>();Collider met=null;Vector3 shove=Vector3.zero;var landed=0;Vector3 pushed=Vector3.zero;
            Action<R33StageRound,R33StageEvent,Collider> threw=(r,e,c)=>{ends.Add(e.ToString());};Action<string,Collider,Vector3> hit=(k,c,v)=>{landed++;met=c;shove=v;};Action<Vector3,float> impulse=(d,m)=>{pushed=d*m;};
            h.StageThrew+=threw;h.StageLanded+=hit;SpeedModifierBus.OnVelocityImpulseRequested+=impulse;
            try
            {
                StagePick(id,g);Need(R33StageTest.Warm(h),"picking it up loads its pictures and sounds");PlacePracticeOnActualFloor();h.SetPracticeTargetsVisible(true);var ready=StageReady();while(ready.MoveNext())yield return ready.Current;int initial=h.Ammo,reserve=h.Reserve;Need(initial==6,"shirtgun holds "+initial);
                float wornFor=0;string flying=null,dressed=null;
                for(int shot=1;shot<=6;shot++)
                {
                    var settle=StageSettle(id);while(settle.MoveNext())yield return settle.Current;h.ResetPracticeTargets();float vital=PracticeVital();int was=landed;
                    Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.Ammo==initial-shot&&h.StageFlying==1,"shirt "+shot+" did not leave: ammo "+h.Ammo+", flying "+h.StageFlying);h.TickInput(.02f,Frame(0,.8f));
                    if(shot==1){yield return null;yield return null;var aimed=h.PracticeAimPoint(0,false);flying=StageSide("v040-shirtgun-flight",Vector3.Lerp(loop.Rig.Head.transform.position,aimed,.6f),Vector3.ProjectOnPlane(aimed-loop.Rig.Head.transform.position,Vector3.up).normalized,2.6f);}
                    float end=Time.realtimeSinceStartup+3;while(landed==was&&Time.realtimeSinceStartup<end)yield return null;float lost=vital-PracticeVital();Need(landed==was+1&&Mathf.Abs(lost-18)<.01f,"shirt "+shot+" cost "+lost+", landed "+(landed-was)+", events "+string.Join(",",ends)+"; "+ShotDiagnosis());
                    Need(R33StageTest.Heads(h)==1&&shove.magnitude>8f&&shove.y>2f,"nobody wears it: "+R33StageTest.Heads(h)+", push "+shove);float on=Time.time;
                    if(shot<=2)
                    {
                        float seen=0;while(R33StageTest.Heads(h)>0&&Time.time-on<.22f){seen=Time.time-on;yield return null;}if(shot==1){Need(R33StageTest.Heads(h)==1,"the shirt was off before the picture");var aim=h.PracticeAimPoint(0,false);var way=Vector3.ProjectOnPlane(aim-loop.Rig.Head.transform.position,Vector3.up).normalized;dressed=StageSide("v040-shirtgun-worn-target",aim+Vector3.up*.3f,(way+Vector3.Cross(Vector3.up,way)*.9f).normalized,1.5f);}
                        while(R33StageTest.Heads(h)>0&&Time.time-on<3){seen=Time.time-on;yield return null;}wornFor=seen;Need(seen<=1.5f&&Time.time-on>1.35f,"the shirt was still on after "+seen+" s, off after "+(Time.time-on)+" s");
                    }
                    if(shot<6){h.TickInput(.02f,Frame(0,.8f,1));Need(h.Ammo==initial-shot&&h.StageFlying==0&&h.ReloadStage==ReloadPhase.NeedsRack,"shirtgun fired again without the pump");h.TickInput(.02f,Frame(0,.8f));Pump();Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==initial-shot,"the pump did not load the next shirt: "+h.ReloadStage);h.TickInput(.02f,Frame(0,.8f));}
                }
                Note(g,"six shirts: 18 each, pump between them (no shot without it), target pushed "+shove.ToString("F1")+" m/s, shirt last seen on its head after "+wornFor.ToString("F2")+" s");
                // A new bottle.
                h.TickInput(.02f,Frame(0,.8f));if(h.ReloadStage==ReloadPhase.Ready||h.ReloadStage==ReloadPhase.NeedsRack)h.TickInput(.02f,Frame(0,.8f,0,true));Need(h.ReloadStage==ReloadPhase.NeedsMagazine,"empty bottle still in: "+h.ReloadStage);h.TickInput(.02f,Frame(0,.8f));
                loop.Rig.Left.position=h.ReloadOfferPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.HeldMagazine,"offered bottle not grabbable: "+h.ReloadStage);string bottle=R23SmokeControl.Capture(loop.Rig.Head,"v040-shirtgun-bottle");
                loop.Rig.Left.position=h.ReloadInsertionPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.NeedsRack,"bottle does not go in: "+h.ReloadStage);h.TickInput(.02f,Frame(0,.8f));Pump();
                Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==initial&&h.Reserve==reserve-6,"reload: "+h.Ammo+" in, reserve "+reserve+" -> "+h.Reserve+", "+h.ReloadStage);h.TickInput(.02f,Frame(0,.8f));Note(g,"new bottle: grab, push in, pump; "+h.Ammo+" shirts, reserve "+reserve+" -> "+h.Reserve);
                // In the hands, both on the gun.
                var eye=loop.Rig.Head.transform;var right=Vector3.Cross(Vector3.up,forward);loop.Rig.Right.SetPositionAndRotation(eye.position+forward*.30f+right*.17f-Vector3.up*.27f,Quaternion.LookRotation((forward-right*.10f+Vector3.up*.03f).normalized)*Quaternion.Inverse(R23TrackedGripPose.LocalRotation));
                for(int k=0;k<8;k++){loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(0,.8f));yield return null;}string hand=R23SmokeControl.Capture(loop.Rig.Head,"v040-shirtgun-hand");
                // Into the floor: it opens up, lies there and is gone.
                int stuck=ends.Count;loop.Rig.Right.rotation=Quaternion.LookRotation((forward-Vector3.up*.9f).normalized)*Quaternion.Inverse(R23TrackedGripPose.LocalRotation);for(int k=0;k<4;k++){h.TickInput(.02f,Frame(0,.8f));yield return null;}h.SetPracticeTargetsVisible(false);h.TickInput(.02f,Frame(0,.8f,1));h.TickInput(.02f,Frame(0,.8f));
                float until=Time.realtimeSinceStartup+3;while(ends.Count==stuck&&Time.realtimeSinceStartup<until)yield return null;Need(ends.Count>stuck&&ends[ends.Count-1]=="Stick"&&R33StageTest.Stuck(h)==1,"shot at the floor: "+string.Join(",",ends)+", lying "+R33StageTest.Stuck(h));float lies=Time.time;while(Time.time-lies<.25f)yield return null;string floorShot=R23SmokeControl.Capture(loop.Rig.Head,"v040-shirtgun-floor");
                until=Time.realtimeSinceStartup+4;while(R33StageTest.Stuck(h)>0&&Time.realtimeSinceStartup<until)yield return null;Need(R33StageTest.Stuck(h)==0,"the shirt never left the floor");h.SetPracticeTargetsVisible(true);
                // Over our own eyes: never longer than 1.5 s, not twice in a row, and a hand across the face takes it off.
                loop.Rig.Left.position=eye.position+forward*.3f-Vector3.up*.6f;loop.Rig.Right.position=eye.position+forward*.3f-Vector3.up*.6f+right*.2f;for(int k=0;k<3;k++)yield return null;pushed=Vector3.zero;
                float start=Time.unscaledTime;R33StageTest.Shirt(h,forward*-8.5f+Vector3.up*3);Need(R33StageTest.Blind(h)&&pushed.magnitude>8.5f&&pushed.magnitude<=11.51f,"no shirt or no push: "+R33StageTest.Blind(h)+", "+pushed);while(Time.unscaledTime-start<.25f)yield return null;Need(R33StageTest.Blind(h),"the shirt was off before the picture");string inside=R23SmokeControl.Capture(loop.Rig.Head,"v040-shirtgun-inside");
                R33StageTest.Shirt(h,forward*-8.5f+Vector3.up*3);float dark=0;while(R33StageTest.Blind(h)&&Time.unscaledTime-start<4){yield return null;if(R33StageTest.Blind(h))dark=Time.unscaledTime-start;}Need(dark<=1.5f&&Time.unscaledTime-start>1.35f,"still blind after "+dark+" s (a second shirt came), free after "+(Time.unscaledTime-start)+" s");R33StageTest.Shirt(h,Vector3.up*4);Need(!R33StageTest.Blind(h),"a second shirt right after the first one");
                until=Time.unscaledTime+2.7f;while(Time.unscaledTime<until)yield return null;start=Time.unscaledTime;R33StageTest.Shirt(h,forward*-8.5f+Vector3.up*3);Need(R33StageTest.Blind(h),"the next shirt after the rest never came");int swipes=R33StageTest.Swipes(h);loop.Rig.Left.position=eye.position+eye.forward*.2f-eye.right*.3f;until=Time.unscaledTime+.3f;while(Time.unscaledTime<until)yield return null;Need(R33StageTest.Blind(h),"a hand that rests took the shirt off");
                for(int k=0;k<40&&R33StageTest.Blind(h);k++){loop.Rig.Left.position+=eye.right*Mathf.Clamp(Time.unscaledDeltaTime,.004f,.2f)*2.2f;yield return null;}float swiped=Time.unscaledTime-start;Need(!R33StageTest.Blind(h)&&R33StageTest.Swipes(h)==swipes+1&&swiped<1.2f,"the swipe did not take it off: "+swiped+" s, swipes "+R33StageTest.Swipes(h));
                Note(g,"over our own eyes, last frame after "+dark.ToString("F2")+" s with a second shirt in between, push "+pushed.magnitude.ToString("F1")+" m/s; swiped off after "+swiped.ToString("F2")+" s");
                R33StageTest.Dress(h,"nobody",null);var show=StageOther(id,out other);while(show.MoveNext())yield return show.Current;
                Note(g,"pictures "+hand+" , "+flying+" , "+dressed+" , "+bottle+" , "+floorShot+" , "+inside+" , "+stagePicture);
            }
            finally{h.StageThrew-=threw;h.StageLanded-=hit;SpeedModifierBus.OnVelocityImpulseRequested-=impulse;if(other!=null)UnityEngine.Object.Destroy(other);ResetAtSite();}
        }
        void StageAim(Vector3 at){for(int i=0;i<5;i++){var bore=Bore();loop.Rig.Right.rotation=Quaternion.FromToRotation(bore.forward,(at-bore.position).normalized)*loop.Rig.Right.rotation;Physics.SyncTransforms();for(int j=0;j<5;j++)loop.Gameplay.TickInput(.1f,Frame());}Physics.SyncTransforms();}
        /// <summary>A plain wall whose near side goes through a point, for ricochets.</summary>
        static GameObject StageWall(Vector3 face,Vector3 normal,float wide){var w=GameObject.CreatePrimitive(PrimitiveType.Cube);w.name="stage test wall";w.transform.SetPositionAndRotation(face-normal*.05f,Quaternion.LookRotation(normal));w.transform.localScale=new Vector3(wide,2.6f,.1f);return w;}
        IEnumerator StageRecords(Group g)
        {
            const string id="records";var h=loop.Gameplay;StageRegistered(g,id,49,false);GameObject other=null,one=null,two=null;var ends=new List<string>();int landed=0;Action<R33StageRound,R33StageEvent,Collider> threw=(r,e,c)=>{ends.Add(e+(e==R33StageEvent.None?"":"/"+r.Bounces));};Action<string,Collider,Vector3> hit=(k,c,v)=>landed++;
            h.StageThrew+=threw;h.StageLanded+=hit;
            try
            {
                StagePick(id,g);PlacePracticeOnActualFloor();h.SetPracticeTargetsVisible(true);var ready=StageReady();while(ready.MoveNext())yield return ready.Current;int initial=h.Ammo,reserve=h.Reserve;Need(initial==8&&R33StageTest.Pictures(h)==3,"record slinger holds "+initial+", pictures of things in the air "+R33StageTest.Pictures(h));
                // Straight, two in a row without touching anything.
                float turned=h.PlatterTurn;for(int shot=1;shot<=2;shot++)
                {
                    var settle=StageSettle(id);while(settle.MoveNext())yield return settle.Current;h.ResetPracticeTargets();float vital=PracticeVital();int was=landed;Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.Ammo==initial-shot&&h.StageFlying==1,"record "+shot+" did not leave: ammo "+h.Ammo+", flying "+h.StageFlying+", "+h.ReloadStage);
                    int left=h.Ammo;h.TickInput(.02f,Frame(0,.8f));h.TickInput(.02f,Frame(0,.8f,1));Need(h.Ammo==left,"faster than its rate");h.TickInput(.02f,Frame(0,.8f));float end=Time.realtimeSinceStartup+3;while(landed==was&&Time.realtimeSinceStartup<end)yield return null;float lost=vital-PracticeVital();Need(landed==was+1&&Mathf.Abs(lost-45)<.01f,"record "+shot+" cost "+lost+"; events "+string.Join(",",ends)+"; "+ShotDiagnosis());for(int rest=0;rest<4;rest++)h.TickInput(.15f,Frame(0,.8f));
                }
                Need(h.PlatterTurn>turned+20,"the platter stands still: "+turned+" -> "+h.PlatterTurn);
                // Off one wall into the target: 20 % more.
                var aim=h.PracticeAimPoint(0,false);var bore=Bore().position;var way=Vector3.ProjectOnPlane(aim-bore,Vector3.up).normalized;var side=Vector3.Cross(Vector3.up,way);var face=bore+way*Vector3.Dot(aim-bore,way)*.5f-side*1.0f;one=StageWall(face,side,4f);Physics.SyncTransforms();yield return null;
                float banked=0;for(int k=0;k<40;k++){bore=Bore().position;var mirror=aim-side*(2*Vector3.Dot(aim-side*.0f-face,side)-.08f);StageAim(mirror);yield return null;yield return null;if(Vector3.Angle(Bore().forward,mirror-Bore().position)<1.2f)break;}
                h.ResetPracticeTargets();float full=PracticeVital();int before=landed;ends.Clear();Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.StageFlying==1,"the banked record did not leave");h.TickInput(.02f,Frame(0,.8f));string bank=null;float stop=Time.realtimeSinceStartup+3;while(landed==before&&ends.Count<4&&Time.realtimeSinceStartup<stop){yield return null;if(bank==null&&ends.Count==1&&h.StageFlying==1)bank=StageSide("v040-records-bank",Vector3.Lerp(bore,aim,.5f),way,2.6f);}
                banked=full-PracticeVital();Need(ends.Count==2&&ends[0]=="Bounce/1"&&ends[1]=="Hit/1"&&Mathf.Abs(banked-54)<.01f,"off the wall: "+string.Join(",",ends)+", cost "+banked);for(int rest=0;rest<4;rest++)h.TickInput(.15f,Frame(0,.8f));
                // Between two walls: off the first, off the second, stays in the third.
                h.SetPracticeTargetsVisible(false);face=Bore().position-side*.9f+way*1.2f;UnityEngine.Object.DestroyImmediate(one);one=StageWall(face,side,5f);two=StageWall(face+side*1.8f,-side,5f);Physics.SyncTransforms();for(int k=0;k<40;k++){var to=Bore().position+(way-side*1.35f)*3;StageAim(to);yield return null;yield return null;if(Vector3.Angle(Bore().forward,way-side*1.35f)<2f)break;}
                ends.Clear();Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.StageFlying==1,"the record between the walls did not leave");h.TickInput(.02f,Frame(0,.8f));stop=Time.realtimeSinceStartup+3;while(h.StageFlying>0&&Time.realtimeSinceStartup<stop)yield return null;Need(string.Join(",",ends)=="Bounce/1,Bounce/2,Stick/2"&&R33StageTest.Stuck(h)==1,"between two walls: "+string.Join(",",ends)+", stuck "+R33StageTest.Stuck(h));
                float since=Time.time;for(int k=0;k<10;k++)yield return null;string wall=null;{var at=R33StageTest.StuckAt(h);var cam=new GameObject("stage wall camera").AddComponent<Camera>();try{cam.fieldOfView=50;cam.nearClipPlane=.02f;cam.transform.position=at+(Vector3.Dot(at-face,side)<.9f?side:-side)*1.0f-way*.5f+Vector3.up*.25f;cam.transform.LookAt(at);wall=R23SmokeControl.Capture(cam,"v040-records-wall");}finally{UnityEngine.Object.DestroyImmediate(cam.gameObject);}}
                while(R33StageTest.Stuck(h)>0&&Time.time-since<8)yield return null;float stayed=Time.time-since;Need(stayed>4f&&stayed<5.6f,"stayed in the wall for "+stayed+" s");UnityEngine.Object.DestroyImmediate(one);UnityEngine.Object.DestroyImmediate(two);h.SetPracticeTargetsVisible(true);
                Note(g,"straight 45, off one wall "+banked.ToString("F0")+", between two walls Bounce, Bounce, Stick and "+stayed.ToString("F1")+" s in the wood; platter turned "+(h.PlatterTurn-turned).ToString("F0")+" degrees");
                // The rest of the stack, then a new one and the slider.
                int spent=initial-h.Ammo;for(int rest=0;rest<4;rest++)h.TickInput(.15f,Frame(0,.8f));h.TickInput(.02f,Frame(0,.8f,0,true));Need(h.ReloadStage==ReloadPhase.NeedsMagazine,"stack still in: "+h.ReloadStage);h.TickInput(.02f,Frame(0,.8f));loop.Rig.Left.position=h.ReloadOfferPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.HeldMagazine,"offered stack not grabbable: "+h.ReloadStage);
                loop.Rig.Left.position=h.ReloadInsertionPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.NeedsRack,"stack does not go in: "+h.ReloadStage);h.TickInput(.02f,Frame(0,.8f));Pump();Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==initial&&h.Reserve==reserve-spent,"reload: "+h.Ammo+" in, reserve "+reserve+" -> "+h.Reserve+", spent "+spent+", "+h.ReloadStage);h.TickInput(.02f,Frame(0,.8f));Note(g,"new stack: grab, push up, slider back; "+h.Ammo+" records, reserve "+reserve+" -> "+h.Reserve);
                var eye=loop.Rig.Head.transform;var right=Vector3.Cross(Vector3.up,forward);loop.Rig.Right.SetPositionAndRotation(eye.position+forward*.34f+right*.13f-Vector3.up*.27f,Quaternion.LookRotation((forward-right*.12f+Vector3.up*.02f).normalized)*Quaternion.Inverse(R23TrackedGripPose.LocalRotation));for(int k=0;k<8;k++){h.TickInput(.02f,Frame(0,.8f));yield return null;}string hand=R23SmokeControl.Capture(loop.Rig.Head,"v040-records-hand");
                AimAtPractice();yield return null;yield return null;h.TickInput(.02f,Frame(0,.8f,1));h.TickInput(.02f,Frame(0,.8f));yield return null;string flight=R23SmokeControl.Capture(loop.Rig.Head,"v040-records-flight");for(int k=0;k<30;k++)yield return null;
                var show=StageOther(id,out other);while(show.MoveNext())yield return show.Current;UnityEngine.Object.Destroy(other);other=null;string shown=stagePicture;
                // A swung katana meets a record that comes at us; a katana that rests, or one swung elsewhere, does not.
                StagePick("katana",null);Time.captureDeltaTime=1f/72f;yield return null;var chest=eye.position+forward*.75f-Vector3.up*.3f;int bats=0,rests=0,misses=0;for(int k=0;k<24;k++){float t=k/23f;var blade=Quaternion.AngleAxis(Mathf.Lerp(50,-50,t),Vector3.up)*forward;BladePose(eye.position+forward*.35f-Vector3.up*.3f+right*Mathf.Lerp(.35f,-.35f,t),blade,Vector3.Cross(blade,Vector3.up));h.TickInput(1f/72f,Frame(0,.8f));yield return null;if(R33StageTest.Bats(h,chest+forward*.5f,chest-forward*.1f))bats++;if(R33StageTest.Bats(h,chest+Vector3.up*1.2f+forward*.5f,chest+Vector3.up*1.2f))misses++;}
                for(int k=0;k<4;k++){BladePose(eye.position+forward*.35f-Vector3.up*.3f,forward,Vector3.up);h.TickInput(1f/72f,Frame(0,.8f));yield return null;}for(int k=0;k<4;k++){BladePose(eye.position+forward*.35f-Vector3.up*.3f,forward,Vector3.up);h.TickInput(1f/72f,Frame(0,.8f));yield return null;if(R33StageTest.Bats(h,chest+forward*.5f,chest-forward*.1f))rests++;}
                Need(bats>0&&misses==0&&rests==0,"katana against records: "+bats+" frames of the swing meet it, elsewhere "+misses+", at rest "+rests);var sent=new R33StageRound("t","records",new Float3(0,1.5f,10),new Float3(0,0,-1));sent.Return(new Float3(0,1.2f,20));Need(sent.Batted==1&&sent.Velocity.Z>45&&sent.Bounces==0,"batted record goes "+sent.Velocity.Z);
                Note(g,"katana: "+bats+" of 24 frames of a swing send a record back (45 -> "+sent.Velocity.Z.ToString("F0")+" m/s), at rest none; pictures "+hand+" , "+flight+" , "+bank+" , "+wall+" , "+shown);
            }
            finally{Time.captureDeltaTime=0;h.StageThrew-=threw;h.StageLanded-=hit;if(one!=null)UnityEngine.Object.DestroyImmediate(one);if(two!=null)UnityEngine.Object.DestroyImmediate(two);if(other!=null)UnityEngine.Object.Destroy(other);ResetAtSite();}
        }
        string StageSide(string name,Vector3 at,Vector3 way,float far)
        {
            var side=new GameObject("stage side camera").AddComponent<Camera>();try{side.transform.position=at+Vector3.Cross(Vector3.up,way)*far+Vector3.up*1.1f-way*.8f;side.transform.LookAt(at-Vector3.up*.35f);side.fieldOfView=60;side.nearClipPlane=.02f;return R23SmokeControl.Capture(side,name);}finally{UnityEngine.Object.DestroyImmediate(side.gameObject);}
        }
        string stagePicture;
        static Float3 SF(Vector3 v){return new Float3(v.x,v.y,v.z);}static R24LanTransform ST(Vector3 p,Quaternion q){return new R24LanTransform(SF(p),new R24LanRotation(q.x,q.y,q.z,q.w));}
        /// <summary>Another player with this weapon, the way a room shows them, from the front and the side.</summary>
        IEnumerator StageOther(string id,out GameObject holder)
        {
            holder=new GameObject("stage other player");return StageOther(id,holder);
        }
        IEnumerator StageOther(string id,GameObject holder)
        {
            var h=loop.Gameplay;bool blade=R24MeleeProfiles.ForId(id)!=null;var way=Vector3.ProjectOnPlane(h.PracticeAimPoint(0,false)-loop.Rig.Head.transform.position,Vector3.up).normalized;h.SetPracticeTargetsVisible(false);var feet=loop.Rig.transform.position+way*2.6f;RaycastHit floor;if(Physics.Raycast(feet+Vector3.up*1.5f,Vector3.down,out floor,4f,(1<<0)|(1<<8),QueryTriggerInteraction.Ignore))feet=floor.point;
            var face=Quaternion.LookRotation(-way)*Quaternion.Euler(0,-28,0);var model=blade?Quaternion.LookRotation(face*new Vector3(0,-.45f,.9f),face*new Vector3(-.25f,.85f,.42f)):face*Quaternion.Euler(-4,-14,0);
            var right=feet+face*new Vector3(.2f,1.18f,.34f);var fit=blade?Vector3.zero:model*(id=="records"?new Vector3(0,-.02f,.25f):new Vector3(0,.03f,.40f));if(!blade)model*=Quaternion.Inverse(R23TrackedGripPose.LocalRotation);var leftAt=blade?feet+face*new Vector3(.12f,1.05f,.36f):right+fit;
            var pose=new R24LanPose("menu",0,15,ST(feet,face),ST(feet+Vector3.up*1.7f,face),ST(leftAt,model*R23TrackedGripPose.GloveLocalRotation(0)),ST(right,model*R23TrackedGripPose.GloveLocalRotation(1)),new Float3(),.8f,.8f);
            var avatar=holder.AddComponent<R24LanRemoteAvatar>();avatar.Initialize("stage-other","MONTY",loop.Rig.Head,pose);var row=new R26RemoteEquipment("stage-other",id,1,false,false);float end=Time.realtimeSinceStartup+25;
            while(!(avatar.Ready&&avatar.WeaponVisible)&&Time.realtimeSinceStartup<end){avatar.Receive(pose);R33StageTest.Show(avatar,h,row);yield return null;}
            Need(avatar.Ready&&avatar.WeaponVisible,"another player never showed "+id+": "+avatar.Failure);for(int k=0;k<12;k++){avatar.Receive(pose);R33StageTest.Show(avatar,h,row);yield return null;}
            h.SetWeaponPresentationSuppressed(true);var camera=new GameObject("stage front camera").AddComponent<Camera>();
            try{camera.fieldOfView=38;camera.nearClipPlane=.05f;camera.transform.position=feet+face*new Vector3(.5f,1.5f,2.6f);camera.transform.LookAt(feet+Vector3.up*1.15f);stagePicture=R23SmokeControl.Capture(camera,"v040-"+id+"-other");camera.transform.position=feet+face*new Vector3(2.4f,1.35f,.5f);camera.transform.LookAt(feet+Vector3.up*1.15f+face*Vector3.forward*.25f);R23SmokeControl.Capture(camera,"v040-"+id+"-other-side");
                if(id=="shirtgun"){R33StageTest.Dress(h,"stage-other",avatar.Head);for(int k=0;k<16;k++){avatar.Receive(pose);yield return null;}camera.transform.position=feet+face*new Vector3(.7f,1.65f,1.7f);camera.transform.LookAt(feet+Vector3.up*1.35f);R23SmokeControl.Capture(camera,"v040-shirtgun-worn-other");}}
            finally{UnityEngine.Object.DestroyImmediate(camera.gameObject);h.SetWeaponPresentationSuppressed(false);h.SetPracticeTargetsVisible(true);}
        }
    }
}
#endif
