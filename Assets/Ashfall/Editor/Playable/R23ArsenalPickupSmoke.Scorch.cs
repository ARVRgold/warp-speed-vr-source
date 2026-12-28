#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Modules.WeaponHandling;
using UnityEngine;
namespace Ashfall.Editor.Playable
{
    // 0.2.1 SCORCHLINE (campaign/speed/v021/beam/LOG.md), real scene and physics: world pickup; a held trigger ticks the
    // same number of times for the same held time at 120, 72, 30, 10 and 5 fps; the beam and hum are on while held and
    // off on the frame of release; the beam burns the practice target; the beam ends on swap, pause (round end), round
    // reset, death and an empty cell. Captures: first person and a side view of the live beam.
    // Run alone: V020NewGunSmoke.Run ... -ashfallArsenalOnly true -ashfallArsenalGroups V021ScorchBeam
    public sealed partial class R23ArsenalPickupSmoke
    {
        IEnumerator ScorchBeam(Group g)
        {
            const string id="scorch";var h=loop.Gameplay;Camera side=null;
            try
            {
                Bounds b;string action=PickScorch(out b);int cell=h.Ammo,reserve=h.Reserve;Need(cell==60,"one-star cell is not 60 ticks: "+cell);
                Note(g,"bounds "+b.size.ToString("F3")+" m (own art)");
                Note(g,"picked up: cell "+cell+" + reserve "+reserve);
                h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));SetGunHandNearHead();Neutral();PlacePracticeOnActualFloor();h.SetPracticeTargetsVisible(true);AimAtPractice();
                for(int settle=0;settle<30;settle++){AimAtPractice();yield return null;yield return null;if(AimSettled())break;}Need(AimSettled(),"scorch bore never settled on the practice target: "+ShotDiagnosis());

                // 2. Real frames on the target: damage over time while held, release ends it the same frame.
                h.ResetPracticeTargets();float vital=PracticeVital();int start=h.Ammo,ign=h.ScorchIgnitions;bool sawVisible=false,sawAudio=false;
                float until=Time.realtimeSinceStartup+.5f;
                while(Time.realtimeSinceStartup<until){h.TickInput(Mathf.Clamp(Time.unscaledDeltaTime,.005f,.05f),Frame(0,.8f,1));yield return null;sawVisible|=h.ScorchBeamVisible;sawAudio|=h.ScorchBeamAudible;}
                Need(sawVisible,"beam never drawn while held on real frames");
                Need(h.ScorchIgnitions==ign+1,"beam flickered: "+(h.ScorchIgnitions-ign)+" ignitions in one hold");
                var end=h.ScorchBeamEnd;var aim=loop.Gameplay.PracticeAimPoint(0,false);
                string firstPerson=R23SmokeControl.Capture(loop.Rig.Head,"v021-scorch-beam");
                side=new GameObject("scorch smoke side camera").AddComponent<Camera>();var mid=(Bore().position+end)*.5f;var right=Vector3.Cross(Vector3.up,forward).normalized;
                side.transform.position=Bore().position+right*1.6f+Vector3.up*.35f-forward*.4f;side.transform.LookAt(Vector3.Lerp(Bore().position,mid,.35f));side.fieldOfView=60;side.nearClipPlane=.02f;
                h.TickInput(.02f,Frame(0,.8f,1));yield return null;h.TickInput(.02f,Frame(0,.8f,1));
                string sideView=R23SmokeControl.Capture(side,"v021-scorch-side");
                int ticks2=start-h.Ammo;h.TickInput(.02f,Frame(0,.8f));
                Need(!h.ScorchBeamVisible&&!h.ScorchBeamAudible,"beam or hum survived release on real frames");
                float hitEnd=Time.realtimeSinceStartup+1f;while(PracticeVital()>=vital&&Time.realtimeSinceStartup<hitEnd)yield return null;yield return null;yield return null;
                float burned=vital-PracticeVital();Need(burned>0,"the beam did not hurt the practice target: "+ShotDiagnosis());
                Note(g,"real frames: "+ticks2+" ticks, target "+vital.ToString("F1")+" -> "+PracticeVital().ToString("F1")+" (beam end "+Vector3.Distance(end,aim).ToString("F2")+" m from the aim point); hum playing "+sawAudio+" (batch audio may be off); captures "+firstPerson+" , "+sideView);

                PickScorch(out b);
                // 1. Frame-rate independence: 0.8 s held at five frame rates -> the same tick count (cadence 12/s).
                var counts=new List<string>();int baseline=-1;
                foreach(float dt in new[]{1f/120f,1f/72f,1f/30f,1f/10f,.2f})
                {
                    for(int t=0;t<4;t++)h.TickInput(.05f,Frame(0,.8f)); // cool down: trigger released
                    int before=h.Ammo,frames=Mathf.RoundToInt(.8f/dt);bool allLive=true;
                    for(int f=0;f<frames;f++){h.TickInput(dt,Frame(0,.8f,1));if(f>0)allLive&=h.ScorchBeamLive;}
                    int ticks=before-h.Ammo;if(baseline<0)baseline=ticks;
                    Need(Mathf.Abs(ticks-baseline)<=1&&ticks>=9&&ticks<=11,"scorch ticks at "+(1/dt).ToString("F0")+" fps: "+ticks+" (baseline "+baseline+")");
                    Need(allLive,"beam dropped out while held at "+(1/dt).ToString("F0")+" fps");
                    h.TickInput(dt,Frame(0,.8f));
                    Need(!h.ScorchBeamLive&&!h.ScorchBeamVisible&&!h.ScorchBeamAudible,"beam survived release at "+(1/dt).ToString("F0")+" fps");
                    counts.Add((1/dt).ToString("F0")+" fps "+ticks);
                }
                Note(g,"0.8 s held: "+string.Join(", ",counts)+" ticks; beam live every held frame, off on the release frame");

                action=PickScorch(out b);
                // 3. Interruptions: swap, pause (round end), death, empty cell. Each must leave no beam and no hum.
                Hold(h,6);Need(h.ScorchBeamLive,"no beam before swap");
                Need(h.SelectNextWeapon()&&h.ActiveWeaponId!=id,"swap away from scorch refused");h.RefreshFeedbackPresentation();
                Need(!h.ScorchBeamLive&&!h.ScorchBeamVisible&&!h.ScorchBeamAudible,"beam survived a swap to "+h.ActiveWeaponId);
                string other=h.ActiveWeaponId;Need(h.SelectWeapon(action),"swap back to scorch refused");h.TickInput(.02f,Frame(0,.8f));
                Hold(h,6);Need(h.ScorchBeamLive,"no beam before pause");
                h.SetGameplayPaused(true);h.RefreshFeedbackPresentation();h.TickInput(.02f,Frame(0,.8f,1));h.RefreshFeedbackPresentation();
                Need(!h.ScorchBeamLive&&!h.ScorchBeamVisible&&!h.ScorchBeamAudible,"beam survived pause / round end");
                h.SetGameplayPaused(false);h.TickInput(.02f,Frame(0,.8f));
                Hold(h,6);Need(h.ScorchBeamLive,"no beam before death");
                h.ApplyPlayerDamage(h.Health+h.MaxHealth*4);h.TickInput(.02f,Frame(0,.8f,1));h.RefreshFeedbackPresentation();
                Need(h.Health<=0,"self damage did not kill: "+h.Health);
                Need(!h.ScorchBeamLive&&!h.ScorchBeamVisible&&!h.ScorchBeamAudible,"beam survived death");
                Note(g,"swap (to "+other+"), pause, death: beam and hum off on that frame");
                action=PickScorch(out b);
                int frames2=0;while(h.Ammo>0&&frames2<400){h.TickInput(1f/72f,Frame(0,.8f,1));frames2++;if(h.Ammo>0)Need(h.ScorchBeamLive,"beam dropped with "+h.Ammo+" left");}
                Need(h.Ammo==0,"cell never emptied");
                Need(!h.ScorchBeamLive&&!h.ScorchBeamVisible,"beam survived an empty cell");
                h.TickInput(1f/72f,Frame(0,.8f,1));h.RefreshFeedbackPresentation();Need(!h.ScorchBeamVisible&&!h.ScorchBeamAudible,"dry trigger relit the beam");
                Note(g,"empty cell after "+frames2+" frames at 72 fps ("+(frames2/72f).ToString("F2")+" s for 60 ticks): beam off on the emptying frame, stays off on a dry trigger");
                // Round reset clears everything too.
                h.ResetRound();h.RefreshFeedbackPresentation();Need(!h.ScorchBeamVisible&&!h.ScorchBeamAudible,"beam survived round reset");
            }
            finally
            {
                if(side!=null)UnityEngine.Object.Destroy(side.gameObject);
                h.SetGameplayPaused(false);
            }
        }
        string PickScorch(out Bounds b)
        {
            var h=loop.Gameplay;ResetAtSite();h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));
            Vector3 at=Vector3.zero;Quaternion rot=Quaternion.identity;
            Need(h.TryGetWeaponBounds("scorch",out b)&&R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,b,out at,out rot),"scorch placement refused");
            string action;Need(h.SpawnWorldWeapon("scorch",1,at,rot,out action),"scorch world copy refused");
            AimWorldWeapon(action,1,1.1f);Neutral();h.TickInput(.02f,Frame(0,.8f));
            Need(h.HasWeapon&&h.ActiveWeaponId=="scorch"&&h.Ammo==60,"scorch pickup failed: has "+h.HasWeapon+" active "+h.ActiveWeaponId+" ammo "+h.Ammo);
            h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));SetGunHandNearHead();Neutral();
            return action;
        }
        void Hold(R23HandsWeapons h,int frames){for(int f=0;f<frames;f++)h.TickInput(1f/72f,Frame(0,.8f,1));h.RefreshFeedbackPresentation();}
    }
}
#endif
