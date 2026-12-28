using System;using System.Collections.Generic;using Ashfall.Core;using Ashfall.Modules.WeaponHandling;
namespace Ashfall.Integration.Playable.HandsWeapons {
 public sealed partial class R23RoundState {
  readonly Dictionary<string,R24M60Owner> m60s=new Dictionary<string,R24M60Owner>();
  public R24M60Owner M60{get{R24M60Owner result;m60s.TryGetValue(selectedRifle=="m60"?selectedAction:"m60",out result);return result;}}
  internal R24M60Owner ReadM60Instance(string action){R24M60Owner owner;return action!=null&&m60s.TryGetValue(action,out owner)?owner:null;}
  public R24M60Shot LastM60Shot{get;private set;}
  // The lid also shuts with a slap: an open hand that comes down through its zone counts as holding it for as long as it moves down.
  const float SlapSpeed=.5f,JumpSpeed=12f; /* faster than any hand: tracking that found it again */ float m60HandY;bool m60HandKnown,m60Slap;
  void SlapM60(float dt,ref HandlingInput i)
  {
   if(dt<=0||i.Desktop||!i.Enabled||i.Paused||!i.PrimaryTracked||!i.SupportTracked||i.SupportReserved||i.Grip||M60.Stage!=R24M60Stage.BoxSeated||!i.SupportLocal.IsFinite){m60HandKnown=m60Slap=false;return;}
   float down=m60HandKnown?(m60HandY-i.SupportLocal.Y)/dt:0;m60HandY=i.SupportLocal.Y;
   if(m60HandKnown)m60Slap=m60Slap?down>.05f:down>SlapSpeed&&down<JumpSpeed&&R24M60Definition.Reach(i.SupportLocal,R24M60Definition.Grab(R24M60Stage.BoxSeated,i.LeftHanded),.105f);
   m60HandKnown=true;i.Grip=m60Slap;
  }
  public bool StepM60(float dt,HandlingInput input,HandlingAction action,R23ShotPose pose,bool paused){if(!sourceLoadout||selectedRifle!="m60"||M60==null)return false;if(float.IsNaN(dt)||float.IsInfinity(dt)||dt<0||dt>.25f)throw new ArgumentOutOfRangeException("dt");bool suspended=paused||Health<=0;if(!suspended){now+=dt;AdvanceLegacyPracticeTargets(dt);}input.Paused|=suspended;input.DeltaSeconds=dt;SlapM60(suspended?0:dt,ref input);var command=Command();input.Sequence=command.Tick;R24M60Shot shot;M60.Apply(command,action,input,pose,out shot);LastM60Shot=shot;pendingShot=shot!=null;return pendingShot;}
 }
}
