using System;
namespace Ashfall.Integration.Playable.HandsWeapons {
 public sealed class R24AwpFeedback {
  float clock,idle=.8f,distance,pitch,yaw,flashUntil;int pattern;long shot;
  static readonly float[] Vertical={1,.90f,.70f,.85f,1.10f},Yaw={0,-.12f,.18f,.10f,-.20f,-.08f};
  float scopedPitchImpulse,scopedYawImpulse;
  // Ease the newest scoped angular kick into view; the bolt, flash and rearward kick stay immediate.
  float RemainingRise { get { float t=Math.Min(idle/.16f,1);return 1-t*t*(3-2*t); } }
  public float Distance{get{return distance*Ashfall.Modules.WeaponHandling.WeaponHandling.RecoilPresentationGain;}}public float PitchRadians{get{return (pitch-scopedPitchImpulse*RemainingRise)*Ashfall.Modules.WeaponHandling.WeaponHandling.RecoilPresentationGain;}}public float YawRadians{get{return (yaw-scopedYawImpulse*RemainingRise)*Ashfall.Modules.WeaponHandling.WeaponHandling.RecoilPresentationGain;}}public bool Flash{get{return clock<flashUntil;}}public long AcceptedShots{get{return shot;}}
  public void Advance(float dt){if(float.IsNaN(dt)||float.IsInfinity(dt)||dt<0||dt>.25f)throw new ArgumentOutOfRangeException("dt");clock+=dt;idle+=dt;float recover=(float)Math.Exp(-dt*9);distance*=recover;if(idle>.5f){pitch*=recover;yaw*=recover;}if(idle>=.8f){pattern=0;distance=pitch=yaw=0;}}
  public bool AcceptedShot(long serial,bool supported,float scopedMagnification=0)
  {
   if(serial<=shot)return false;
   shot=serial;
   float previousPitch=PitchRadians/Ashfall.Modules.WeaponHandling.WeaponHandling.RecoilPresentationGain,previousYaw=YawRadians/Ashfall.Modules.WeaponHandling.WeaponHandling.RecoilPresentationGain;
   bool scoped=scopedMagnification>0;
   float reduction=supported?.38f:1;
   // A 12x sight covers half the angle of the 6x sight.
   float zoomScale=scoped?Math.Min(1,R24AwpMath.BaseMagnification/scopedMagnification):1;
   float angle=5.5f*(float)Math.PI/180*reduction*zoomScale;
   distance=Math.Min(.13f,distance+.052f*reduction);
   pitch=Math.Min((float)Math.PI/4,pitch+angle*Vertical[pattern%Vertical.Length]);
   yaw=Math.Max(-80*(float)Math.PI/180,Math.Min(80*(float)Math.PI/180,yaw+angle*Yaw[pattern%Yaw.Length]));
   scopedPitchImpulse=scoped?pitch-previousPitch:0;
   scopedYawImpulse=scoped?yaw-previousYaw:0;
   pattern++;idle=0;flashUntil=clock+.055f;return true;
  }
  public void ClearPresentation(){distance=pitch=yaw=scopedPitchImpulse=scopedYawImpulse=0;idle=.8f;pattern=0;flashUntil=clock;}public void Reset(){clock=0;shot=0;ClearPresentation();}
 }
}
