#if UNITY_6000_0_OR_NEWER
using System;using System.Collections;using Ashfall.Core;using Ashfall.Modules.WeaponHandling;using Ashfall.Integration.Playable.HandsWeapons;using UnityEngine;
namespace Ashfall.Integration.Playable.Gallery {
 public sealed partial class R23LobbyWeaponGallery {
  readonly R24AwpGallerySession awpSession=new R24AwpGallerySession();readonly R23WeaponFeedbackState awpFeedback=new R23WeaponFeedbackState("awp");
  Transform awpRoot,awpModel;R24AwpView awpView;R23Audio awpAudio;R23GunFeedback awpGunFeedback;bool awpSelected,awpReady;string awpFailure;float awpFlashUntil;
  public bool AwpReady{get{return Ready&&awpReady;}}public bool AwpVisible{get{return awpRoot!=null&&awpRoot.gameObject.activeInHierarchy;}}
  R23GalleryViewState AwpState{get{var owner=awpSession.Owner;string issue=awpFailure??Failure;return new R23GalleryViewState("awp",GunNames.Of("awp"),issue??(!AwpReady?"LOADING":owner==null?"GRIP TO INSPECT / RELEASE TO RETURN":owner.Snapshot.Phase==ReloadPhase.Ready?"TRIGGER FIRES / RIGHT STICK CLICK: RELOAD":owner.Snapshot.Phase==ReloadPhase.NeedsBolt?"RELEASE / GRIP BOLT / PULL BACK":owner.Snapshot.Phase==ReloadPhase.NeedsMagazine?"GRIP OFFERED MAGAZINE":"PUSH MAGAZINE UP"),issue,Active,AwpReady,!awpReady&&issue==null,owner!=null,awpView!=null&&awpView.Scope!=null&&awpView.Scope.Active,holder,owner==null?0:owner.Snapshot.Loaded,3,owner==null?0:owner.Reserve,awpSession.PreviewShots,owner==null?(HandlingSnapshot?)null:owner.Snapshot);}}
  IEnumerator LoadAwpGallerySafely(){var jobs=new System.Collections.Generic.Stack<IEnumerator>();jobs.Push(LoadAwpGallery());while(jobs.Count>0){object value;try{var top=jobs.Peek();if(!top.MoveNext()){jobs.Pop();continue;}value=top.Current;}catch(Exception e){awpFailure=e.ToString();break;}var nested=value as IEnumerator;if(nested!=null)jobs.Push(nested);else yield return value;}while(jobs.Count>0){var d=jobs.Pop()as IDisposable;if(d!=null)d.Dispose();}if(awpFailure!=null){if(awpRoot!=null)awpRoot.gameObject.SetActive(false);Debug.LogWarning("Actual source AWP gallery: "+awpFailure);}else if(awpSelected)DockAwp();Publish();}
  IEnumerator LoadAwpGallery(){awpRoot=new GameObject("Private original source AWP gallery").transform;awpRoot.SetParent(content,false);awpRoot.gameObject.SetActive(false);awpModel=new GameObject("Source AWP model").transform;awpModel.SetParent(awpRoot,false);awpView=gameObject.AddComponent<R24AwpView>();awpView.InitializeModel(awpModel);while(!awpView.Ready){if(awpView.Failure!=null)throw new InvalidOperationException(awpView.Failure);yield return null;}awpView.InitializeScope(head,content,Clear,true);awpAudio=new R23Audio(awpRoot,awpView.Muzzle);awpAudio.SetSfxVolume(volume);yield return awpAudio.Load("awp");awpGunFeedback=new R23GunFeedback(content,awpView.Muzzle);awpReady=true;awpRoot.gameObject.SetActive(false);}
  void DockAwp(){if(!AwpReady)return;awpRoot.SetParent(content,true);awpRoot.SetPositionAndRotation(dockPosition,dockRotation);awpRoot.localScale=Vector3.one;awpModel.localPosition=Vector3.zero;awpModel.localRotation=Quaternion.identity;awpModel.localScale=Vector3.one*R26WeaponSkins.ActiveScaleMultiplier("awp");awpRoot.gameObject.SetActive(awpSelected&&awpSession.Active);awpView.PresentDock();if(awpAudio!=null)awpAudio.Stop();if(awpGunFeedback!=null)awpGunFeedback.Hide();}
  void ReleaseAwp(){galleryAimReady=false;awpSession.Release();awpFeedback.Reset();if(awpView!=null)awpView.ClearTransient();if(awpAudio!=null)awpAudio.Stop();if(awpGunFeedback!=null)awpGunFeedback.Hide();awpFlashUntil=0;}
  void DisposeAwp(){ReleaseAwp();if(awpAudio!=null)awpAudio.Dispose();if(awpGunFeedback!=null)awpGunFeedback.Dispose();if(awpView!=null)Destroy(awpView);}
  internal float AwpMotionDamping=1;
  Quaternion galleryAimLocal;
  bool galleryAimReady;R27AimFilter galleryAimFilter;
  bool ScopedGalleryAim {get{return awpView.Scope!=null&&awpView.Scope.Active&&AwpMotionDamping>0;}}
  Quaternion GalleryBasis {get{return actorRoot!=null?actorRoot.rotation:content.rotation;}}
  Quaternion GalleryAim {get{return galleryAimReady&&ScopedGalleryAim?GalleryBasis*galleryAimLocal:awpRoot.rotation;}}
  void SampleGalleryAim(float dt)
  {
   var local=Quaternion.Inverse(GalleryBasis)*awpRoot.rotation;
   if(!galleryAimReady||!ScopedGalleryAim){galleryAimLocal=local;galleryAimFilter.Reset();}
   else galleryAimLocal=galleryAimFilter.Step(local,Mathf.Max(0,dt),AwpMotionDamping,true);
   galleryAimReady=true;
  }
  bool SampleAwp(float dt,R23HandsInputSnapshot input,bool focused,int primaryHand)
  {
   if(!AwpReady){previousGrip[0]=input.Left.GripHeld;previousGrip[1]=input.Right.GripHeld;return false;}var dominant=input.Hand(primaryHand);
   if(holder>=0){var h=input.Hand(holder);if(!focused||!h.Tracked||h.Reserved||!h.GripHeld)Release();}
   if(holder<0&&dominant.GripHeld&&!previousGrip[primaryHand]){var hand=primaryHand==0?left:right;var delta=dockPosition-hand.position;float distance=delta.magnitude,dot=distance<.0001f?1:Vector3.Dot(R23TrackedGripPose.Forward(hand),delta/distance);if(R23GalleryRules.CanGrab(distance,dot,dominant.Tracked,dominant.Reserved,focused)&&awpSession.Grab()){holder=primaryHand;awpRoot.SetParent(hand,false);awpRoot.localPosition=Vector3.zero;awpRoot.localRotation=R23TrackedGripPose.LocalRotation;awpRoot.localScale=Vector3.one;awpRoot.gameObject.SetActive(true);awpFeedback.Reset();if(HoldingChanged!=null)HoldingChanged(holder,true);}}
   bool shot=false;if(holder>=0&&awpSession.Owner!=null)
   {
    var support=holder==0?right:left;var primary=input.Hand(holder);var other=input.Hand(1-holder);awpFeedback.Advance(dt);SampleGalleryAim(dt);float s=R26WeaponSkins.ActiveScaleMultiplier("awp");awpModel.localScale=Vector3.one*s;var q=GalleryAim;var neutral=new R23ShotPose(F(awpRoot.position),F(q*Vector3.right),F(q*Vector3.up),F(q*Vector3.forward));R23ShotPose model,unused;R23WeaponPoseMath.Resolve(neutral,R24AwpDefinition.Muzzle,s,awpFeedback.Distance,awpFeedback.PitchRadians,awpFeedback.YawRadians,false,out model,out unused);awpModel.SetPositionAndRotation(U(model.Origin),Quaternion.LookRotation(U(model.Forward),U(model.Up)));R23ShotPose pose=R24AwpMath.Calibrated(model,s),current=pose;
    var controls=R23HandRoleRules.Project(input,holder,F(awpView.SupportLocal(support.position,awpSession.Owner.Snapshot.Phase)),Vector3.Distance(support.position,awpModel.TransformPoint(U(R24AwpDefinition.Foregrip))));R24AwpShot accepted;shot=awpSession.Step(dt,controls,input.ReloadRequested||input.Right.Tracked&&input.Right.StickClick,primary.StickX,primary.StickY,focused,pose,out accepted);var owner=awpSession.Owner;
    if(!String.IsNullOrEmpty(owner.ReloadCue))awpAudio.Play("awp",owner.ReloadCue,false);if(shot){awpAudio.Play("awp","shot",true);awpFeedback.AcceptedShot(owner.Snapshot.Shots,accepted.Supported,awpView.Scope.Active?awpView.Scope.Magnification:0);awpFlashUntil=Time.unscaledTime+.055f;PreviewAwpTrace(accepted.Pose);AwpHaptic(holder,.75f,.08f,input,focused);}
    awpView.Present(owner.Snapshot,support,focused);awpView.Scope.SetInput(new R24AwpScopeInput{Valid=focused&&Clear(head.transform.position,U(current.Origin)),Supported=owner.Snapshot.Supported,SupportHeld=other.GripHeld,PrimaryReady=primary.Tracked&&!primary.Reserved,SupportReady=other.Tracked&&!other.Reserved,Stick=new Vector2(input.Right.StickX,input.Right.StickY)});
    awpGunFeedback.PresentAmmo(awpModel,s,owner.Snapshot.Loaded,owner.Reserve,holder==0,focused);awpGunFeedback.PresentFlash(focused&&Time.unscaledTime<awpFlashUntil,awpView.Muzzle,.07f,.018f,"awp");awpGunFeedback.Tick(Time.unscaledTime);
   }
   RefreshLateGalleryHandArt();previousGrip[0]=input.Left.GripHeld;previousGrip[1]=input.Right.GripHeld;Publish();return shot;
  }
  void PreviewAwpTrace(R23ShotPose pose){AimGalleryTracer(trace,U(pose.Origin),U(pose.Forward),180,true);}
  void AwpHaptic(int hand,float amount,float seconds,R23HandsInputSnapshot input,bool focused){if(!focused||!input.Hand(hand).Tracked)return;if(PreviewHapticRequested!=null)PreviewHapticRequested(hand,amount,seconds);var device=UnityEngine.XR.InputDevices.GetDeviceAtXRNode(hand==0?UnityEngine.XR.XRNode.LeftHand:UnityEngine.XR.XRNode.RightHand);UnityEngine.XR.HapticCapabilities cap;if(device.isValid&&device.TryGetHapticCapabilities(out cap)&&cap.supportsImpulse&&cap.numChannels>0)device.SendHapticImpulse(0,amount,seconds);}
 }
}
#endif
