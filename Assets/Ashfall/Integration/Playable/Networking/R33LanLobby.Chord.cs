using System;using System.Collections.Generic;using Ashfall.Core;using Ashfall.Modules.HealthStates;using Ashfall.Integration.Playable.HandsWeapons;
namespace Ashfall.Integration.Playable.Networking {
 // 0.4.0 AXE: the shock chord in a room. The host counts the rhythm (R24MeleeRuntime) and decides who is held: no shots, no swings for
 // R33Chord.Seconds. Everybody hears of it through the melee hit rows (kind "chord"): one row for the ring, one more per person it holds.
 public sealed partial class R24LanLobby {
  struct ChordHold {internal double From,Until;}
  readonly Dictionary<string,ChordHold> chordHolds=new Dictionary<string,ChordHold>(StringComparer.Ordinal);
  /// <summary>Rings and holds since the room opened (tests).</summary>
  internal int ChordsRung{get;private set;}internal int ChordsHeld{get;private set;}
  internal bool ChordHeld(string actor){ChordHold h;return chordHolds.TryGetValue(actor,out h)&&clock.Now>=h.From&&clock.Now<h.Until;}
  /// <summary>A shot that was pulled while its shooter was held, by the shooter's own stamp.</summary>
  bool ChordStops(string actor,double stamp){ChordHold h;return chordHolds.TryGetValue(actor,out h)&&R33Chord.Holds(h.From,h.Until,stamp);}
  void MarkChord(string actor,string target){if(!target.StartsWith("actor/",StringComparison.Ordinal))return;string id=target.Substring(6);for(int i=meleeLosses.Count-1;i>=0;i--)if(meleeLosses[i].Actor==actor&&meleeLosses[i].Target==id){meleeLosses[i].Chord=true;return;}}
  void RingChord(string actor,string struck,Float3 point,int hand){
   ChordsRung++;EmitMelee(actor,struck,R33Chord.Kind,0,point,hand,0);var own=sessions.Get(actor);double now=clock.Now;if(own==null)return;
   foreach(var member in sessions.CaptureMembers()){
    if(member.ActorId==actor)continue;var h=hostHealth.Read(member.CanonicalActorId);R24LanRawTrackingSample raw;
    if(h==null||!h.Connected||h.Life!=LifeState.Alive||now<h.ProtectionUntil||PlatformProtected(member.ActorId)||!Fresh(member.ActorId,now,out raw)||Allied(own,member,roundRules.Teams)&&!roundRules.FriendlyFire)continue;
    var head=raw.Pose.Head.Position;if(Distance2(point,new Float3(head.X,head.Y-.55f,head.Z))>R33Chord.Radius*R33Chord.Radius)continue;
    ChordHold hold;if(chordHolds.TryGetValue(member.ActorId,out hold)&&now<hold.Until+R33Chord.Rest)continue;
    chordHolds[member.ActorId]=new ChordHold{From=now,Until=now+R33Chord.Seconds};ChordsHeld++;EmitMelee(actor,member.ActorId,R33Chord.Kind,0,point,hand,0,0,R33Chord.Seconds);
   }
  }
 }
}
