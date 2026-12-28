#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Explosives;
using Ashfall.Modules.WeaponHandling;
using UnityEngine;
namespace Ashfall.Editor.Playable
{
    // gl40 CALLIOPE end to end on the SMAW stand-in art (V020NewGunSmoke.Run -v020GunsUnhide true), real scene and physics:
    // a shot at the practice target bursts on contact with no bounce; a shot at a 10 m wall bounces once and then bursts;
    // the break-action reload through the hands (closed on the fired case, barrel pushed down, round offered and seated,
    // barrel lifted shut). The pure stepper/falloff/gate/owner checks are V020NewGunSmoke.Gl40Launcher.
    public sealed partial class R23ArsenalPickupSmoke
    {
        IEnumerator Gl40EndToEnd(Group g)
        {
            const string id=R27Gl40Round.Kind;var h=loop.Gameplay;int bursts=0,bounces=0;R23GrenadeBlast lastBurst=null;Vector3 lastBounce=Vector3.zero;
            Action<R23GrenadeBlast> onBurst=b=>{bursts++;lastBurst=b;};Action<Vector3> onBounce=p=>{bounces++;lastBounce=p;};
            h.Gl40Burst+=onBurst;h.Gl40Bounce+=onBounce;GameObject wall=null;
            try
            {
                ResetAtSite();h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));
                Bounds b;Vector3 at=Vector3.zero;Quaternion rot=Quaternion.identity;
                Need(h.TryGetWeaponBounds(id,out b)&&R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,b,out at,out rot),"gl40 stand-in placement refused");
                string action;Need(h.SpawnWorldWeapon(id,1,at,rot,out action),"gl40 world copy refused");
                AimWorldWeapon(action,1,1.1f);Neutral();h.TickInput(.02f,Frame(0,.8f));Need(h.HasWeapon&&h.ActiveWeaponId==id,"gl40 pickup failed");
                int reserve=h.Reserve;Need(h.Ammo==1&&reserve==5,"gl40 carries "+h.Ammo+" + "+reserve+", expected 1 + 5");
                // 1. Direct hit: the practice target is a body, so the round bursts on contact without a bounce.
                h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));SetGunHandNearHead();Neutral();PlacePracticeOnActualFloor();h.SetPracticeTargetsVisible(true);AimAtPractice();
                for(int settle=0;settle<30;settle++){AimAtPractice();yield return null;yield return null;if(AimSettled())break;}Need(AimSettled(),"gl40 bore never settled on the practice target: "+ShotDiagnosis());
                h.ResetPracticeTargets();float vital=PracticeVital();bursts=bounces=0;
                Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.Ammo==0,"gl40 shot/ammo debit missing");
                float end=Time.realtimeSinceStartup+2;while(bursts==0&&Time.realtimeSinceStartup<end)yield return null;
                Need(bursts==1&&bounces==0,"gl40 direct hit: "+bursts+" bursts, "+bounces+" bounces; "+ShotDiagnosis());
                end=Time.realtimeSinceStartup+.5f;while(PracticeVital()>=vital&&Time.realtimeSinceStartup<end)yield return null;
                Need(PracticeVital()<vital,"gl40 burst did not hurt the practice target: "+vital+" -> "+PracticeVital());
                Note(g,"direct hit: burst on the practice target with no bounce, power "+lastBurst.Power.ToString("F0")+", target "+vital.ToString("F1")+" -> "+PracticeVital().ToString("F1"));
                // 2. Break-action reload through the hands. The gun stays closed on the fired case: the offered round is refused.
                for(int t=0;t<20;t++)h.TickInput(.05f,Frame(0,.8f));
                Need(h.ReloadStage==ReloadPhase.NeedsMagazine,"gl40 did not run dry after its one round: "+h.ReloadStage);
                loop.Rig.Left.position=h.ReloadOfferPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.NeedsMagazine,"closed gl40 accepted a round");
                h.TickInput(.02f,Frame(0,.8f));
                Vector3 up=Bore().up;loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(.8f,.8f));
                loop.Rig.Left.position-=up*.04f;h.TickInput(.02f,Frame(.8f,.8f));loop.Rig.Left.position-=up*.05f;h.TickInput(.02f,Frame(.8f,.8f));h.TickInput(.02f,Frame(0,.8f));
                loop.Rig.Left.position=h.ReloadOfferPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.HeldMagazine,"gl40 did not break open / offer its round");
                loop.Rig.Left.position=h.ReloadInsertionPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.NeedsRack,"gl40 round not seated in the breech");
                h.TickInput(.02f,Frame(0,.8f));up=Bore().up;loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(.8f,.8f));
                loop.Rig.Left.position+=up*.04f;h.TickInput(.02f,Frame(.8f,.8f));loop.Rig.Left.position+=up*.05f;h.TickInput(.02f,Frame(.8f,.8f));h.TickInput(.02f,Frame(0,.8f));
                Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==1&&h.Reserve==reserve-1,"gl40 break-action reload failed: "+h.ReloadStage+" ammo "+h.Ammo+" reserve "+h.Reserve);
                Note(g,"break action: closed on the fired case (round refused), barrel pushed down, round offered and seated, barrel lifted shut; 1 loaded, reserve "+reserve+" -> "+h.Reserve);
                // 3. Wall 10 m down a clear lane: one bounce, then a burst (second contact or the 1 s fuse).
                h.SetPracticeTargetsVisible(false);var away=new Vector3[h.PracticeTargetCount];for(int i=0;i<away.Length;i++)away[i]=site-forward*30+Vector3.up*40+Vector3.right*(i*2);h.RepositionTrainingTargets(away,Quaternion.identity);
                Vector3 wallAt=Vector3.zero,lane=Vector3.zero;bool found=false;
                foreach(float angle in new[]{0f,.3f,-.3f,.6f,-.6f,1f,-1f,1.5f,-1.5f,2.2f,-2.2f,3f})
                {
                    lane=Quaternion.AngleAxis(angle*Mathf.Rad2Deg,Vector3.up)*forward;var muzzle=Bore().position;wallAt=muzzle+lane*10;
                    if(ClearMapSegment(loop.Rig.Head.transform.position,muzzle)&&ClearMapSegment(muzzle,wallAt+lane*.5f)){found=true;break;}
                }
                Need(found,"no clear 10 m lane for the gl40 wall shot");
                wall=GameObject.CreatePrimitive(PrimitiveType.Cube);wall.name="gl40 smoke wall";wall.transform.position=wallAt+lane*.2f;wall.transform.rotation=Quaternion.LookRotation(lane);wall.transform.localScale=new Vector3(5,5,.4f);Physics.SyncTransforms();
                for(int settle=0;settle<30;settle++){AimAt(wallAt);yield return null;yield return null;if(Vector3.Angle(Bore().forward,wallAt-Bore().position)<1.5f)break;}
                Need(Vector3.Angle(Bore().forward,wallAt-Bore().position)<1.5f,"gl40 bore never settled on the wall");
                for(int t=0;t<15;t++)h.TickInput(.05f,Frame(0,.8f));bursts=bounces=0;var muzzleAt=Bore().position;
                Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.Ammo==0,"gl40 second shot missing");
                end=Time.realtimeSinceStartup+3;while(bursts==0&&Time.realtimeSinceStartup<end)yield return null;
                float wallDistance=Vector3.Distance(muzzleAt,lastBounce);
                Need(bounces==1&&bursts==1&&wallDistance>9.3f&&wallDistance<10.4f,"gl40 wall shot: "+bounces+" bounces ("+wallDistance.ToString("F2")+" m), "+bursts+" bursts");
                var burstAt=new Vector3(lastBurst.Center.X,lastBurst.Center.Y,lastBurst.Center.Z);
                Note(g,"wall 10 m: 1 bounce at "+wallDistance.ToString("F2")+" m from the muzzle, then a burst "+Vector3.Distance(burstAt,lastBounce).ToString("F2")+" m from the bounce");
            }
            finally
            {
                h.Gl40Burst-=onBurst;h.Gl40Bounce-=onBounce;if(wall!=null)UnityEngine.Object.Destroy(wall);
            }
        }
        void AimAt(Vector3 point){for(int i=0;i<5;i++){var bore=Bore();loop.Rig.Right.rotation=Quaternion.FromToRotation(bore.forward,(point-bore.position).normalized)*loop.Rig.Right.rotation;Physics.SyncTransforms();for(int j=0;j<5;j++)loop.Gameplay.TickInput(.1f,Frame());}Physics.SyncTransforms();}
    }
}
#endif
