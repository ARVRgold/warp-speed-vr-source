#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.HandsWeapons;using UnityEngine;
namespace Ashfall.Integration.Playable.Gallery
{
 // 0.2.1 SCORCHLINE preview: the grabbed lobby copy shows the same continuous beam and hum as the match gun instead of
 // a streak and crack per tick. It ends on release of the trigger or grip, an empty cell, a hidden gallery or a switch.
 public sealed partial class R23LobbyWeaponGallery
 {
  V021ScorchBeam galleryScorch;float galleryScorchLast=-99f;bool galleryScorchHeld;R23GalleryModel galleryScorchModel;
  internal bool GalleryScorchVisible{get{return galleryScorch!=null&&galleryScorch.Visible;}}
  bool ScorchViewed{get{return ViewedWeaponId==R23HandsWeapons.ScorchId;}}
  // Called from Sample for the generic path: true when the tick was handled here (no streak, flash or crack).
  bool GalleryScorchTick(R23GalleryModel selected,bool shot,bool trigger)
  {
   if(!ScorchViewed)return false;
   galleryScorchModel=selected;galleryScorchHeld=trigger&&holder>=0&&session.Live&&session.Loaded>0;
   if(shot)galleryScorchLast=Time.unscaledTime;
   PresentGalleryScorch();
   return true;
  }
  void PresentGalleryScorch()
  {
   bool live=galleryScorchHeld&&ScorchViewed&&holder>=0&&session.Live&&galleryScorchModel!=null&&Time.unscaledTime-galleryScorchLast<1.6f/V021ScorchBeam.TickRate;
   if(!live){StopGalleryScorch();return;}
   if(galleryScorch==null&&content!=null)galleryScorch=new V021ScorchBeam(content,"Gallery SCORCHLINE beam",.5f);if(galleryScorch==null)return;
   var clip=galleryScorchModel.Clip("beam");if(clip!=null)galleryScorch.SetClip(clip);galleryScorch.SetVolume(volume);
   var muzzle=galleryScorchModel.Muzzle;Vector3 from=muzzle.position,dir=muzzle.forward;RaycastHit hit;
   bool contact=Physics.Raycast(from,dir,out hit,V021ScorchBeam.Range,(1<<0)|(1<<8),QueryTriggerInteraction.Ignore);
   if(contact)TellFired(from,hit.point);
   galleryScorch.Present(from,contact?hit.point:from+dir*V021ScorchBeam.Range,head!=null?head.transform.position:from+Vector3.up,contact,contact?hit.normal:Vector3.zero);
  }
  void StopGalleryScorch(){galleryScorchHeld=false;if(galleryScorch!=null&&galleryScorch.Visible){galleryScorch.Stop();if(galleryScorchModel!=null)galleryScorchModel.Cue("beam_end");}}
  void DisposeGalleryScorch(){galleryScorchHeld=false;if(galleryScorch!=null){galleryScorch.Dispose();galleryScorch=null;}}
 }
}
#endif
