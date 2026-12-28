#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;using Ashfall.Integration.Playable.HandsWeapons;using Ashfall.Integration.Playable.Networking;using UnityEngine;
namespace Ashfall.Integration.Playable.Gallery
{
 public sealed partial class R23LobbyWeaponGallery
 {
  sealed class GalleryTraceBinding {public Vector3 Origin,End,LaunchRoot;public float Distance,Speed;public double Start,ArrivedAt;public R26TracerPath Path;public R26TracerSweep Sweep;public R26TracerStyle Style;public bool Sniper,Arc,Contact;}
  const int GalleryPelletCapacity=16; // Two simultaneous eight-pellet volleys.
  Material arcGalleryMaterial;
  R26TracerPalette galleryTracers;
  readonly Dictionary<LineRenderer,GalleryTraceBinding> galleryTracerBindings=new Dictionary<LineRenderer,GalleryTraceBinding>(GalleryPelletCapacity+1);

  void InitializeGalleryTracers()
  {
   galleryTracers=new R26TracerPalette();
   arcGalleryMaterial=R26CombatFxTracer.CreateArcMaterial(traceMaterial);
   trace=R26TracerPalette.CreateLine(content,"Gallery firearm tracer");
   galleryTracerBindings.Add(trace,new GalleryTraceBinding());
   for(int i=0;i<GalleryPelletCapacity;i++)
   {
    var line=R26TracerPalette.CreateLine(content,"Gallery pellet tracer");
    pelletTraces.Add(line);
    galleryTracerBindings.Add(line,new GalleryTraceBinding());
   }
  }

  void AimGalleryTracer(LineRenderer line,Vector3 origin,Vector3 direction,float range,bool requireClear=false)
  {
   if(requireClear&&!Clear(head.transform.position,origin))
   {
    PresentGalleryTracer(line,origin,origin,false);
    return;
   }
   bool contact=Nearest(origin,direction,range,out var hit);
   PresentGalleryTracer(line,origin,contact?hit.point:origin+direction*range,contact);
  }

  void PresentGalleryTracer(LineRenderer line,Vector3 acceptedOrigin,Vector3 acceptedEnd,bool contact)
  {
   TellFired(acceptedOrigin,acceptedEnd);
   if(!R24LanBallisticProfile.TryRead(ViewedWeaponId,out var profile))return;
   float distance=Vector3.Distance(acceptedOrigin,acceptedEnd);
   line.SetPosition(0,acceptedOrigin);line.SetPosition(1,acceptedOrigin);line.enabled=distance>0;line.forceRenderingOff=true;
   if(awpSelected&&awpView!=null&&awpView.Scope!=null){awpView.Scope.BindTracer(line,acceptedOrigin);awpView.Scope.MarkTracerContact(line,acceptedEnd);}
   var shot=galleryTracerBindings[line];
   shot.Path=new R26TracerPath(acceptedOrigin);shot.LaunchRoot=actorRoot.position;shot.Origin=acceptedOrigin;shot.End=acceptedEnd;shot.Distance=distance;shot.Speed=profile.Speed;
   shot.Start=Time.unscaledTimeAsDouble;shot.ArrivedAt=-1;shot.Sweep=default;shot.Sniper=profile.Id=="awp";shot.Arc=profile.Id=="wand";
   shot.Contact=contact;shot.Style=R26TracerSettings.Style;
   galleryTracers.Begin(line,shot.Style,shot.Arc?arcGalleryMaterial:null,false,profile.Id);
  }
  void RefreshGalleryTracers()
  {
   foreach(var pair in galleryTracerBindings){
    var line=pair.Key;var shot=pair.Value;if(line==null||!line.enabled)continue;
    double now=Time.unscaledTimeAsDouble;
    float travel=Mathf.Min(shot.Distance,(float)(now-shot.Start)*shot.Speed);
    if(!Active||holder<0){line.enabled=false;continue;}
    if(shot.ArrivedAt>=0)
    {
     double styleHold=shot.Arc?0:R26TracerPalette.HoldSeconds(shot.Style,shot.Sniper);
     double hold=Mathf.Max(Mathf.Max(.001f,Time.unscaledDeltaTime),(float)styleHold);
     if(now-shot.ArrivedAt>=hold){line.enabled=false;continue;}
     if(!shot.Arc)
      galleryTracers.Draw(line,shot.Style,head.transform.position,(float)(now-shot.ArrivedAt),shot.Sniper);
     continue;
    }
    else if(travel>=shot.Distance)shot.ArrivedAt=now;
    float tail=shot.Arc?Mathf.Max(0,travel-.9f):R26TracerPalette.Tail(shot.Style,ref shot.Sweep,travel,shot.Speed,shot.Sniper);
    if(travel>0)shot.Path.Emit(shot.Origin,actorRoot.position-shot.LaunchRoot,Time.frameCount);
    shot.Path.Draw(line,shot.End,shot.Distance,tail,travel);
    line.forceRenderingOff=travel<=0;
    if(shot.Arc)R26CombatFxTracer.PresentArc(line);
    else galleryTracers.Draw(line,shot.Style,head.transform.position,-1f,shot.Sniper);
   }
  }
  public bool TryReadDisplayedTracerMuzzle(int physicalHand,out Vector3 point)
  {
   point=Vector3.zero;if(!Active||holder<0||!IsWeaponReady(ViewedWeaponId))return false;Transform muzzle=null;
   if(DualSelected){if(GalleryDual==null||dualSession.Owner==null||physicalHand<0||physicalHand>1)return false;int side=dualSession.Owner.ReadHand(0).PhysicalHand==physicalHand?0:1;if(dualSession.Owner.ReadHand(side).PhysicalHand!=physicalHand)return false;muzzle=GalleryDual.View.Muzzle(side);}
   else if(m1014Selected)muzzle=m1014Model.Muzzle;
   else if(magnumSelected)muzzle=magnumModel.Muzzle;
   else if(dt11Selected)muzzle=dt11View.Muzzle;
   else if(awpSelected)muzzle=awpView.Muzzle;
   else if(m60Selected)muzzle=m60View.Muzzle;
   else{
    R23GalleryModel selected;if(!models.TryGetValue(ViewedWeaponId,out selected)||!selected.Model.gameObject.activeInHierarchy)return false;
    muzzle=selected.Muzzle;
   }
   if(muzzle==null||!muzzle.gameObject.activeInHierarchy)return false;point=muzzle.position;return true;
  }
  public void RefreshTracerPresentation(){RefreshLateGalleryHandArt();}
  void LateUpdate(){StepFloat();RefreshLateGalleryHandArt();if(galleryScorchHeld||GalleryScorchVisible)PresentGalleryScorch();}
 }
}
#endif
