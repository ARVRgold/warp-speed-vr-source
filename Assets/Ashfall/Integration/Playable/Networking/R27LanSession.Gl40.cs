#if UNITY_6000_0_OR_NEWER
using System;using System.Collections.Generic;using UnityEngine;using Ashfall.Integration.Playable.HandsWeapons;
namespace Ashfall.Integration.Playable.Networking {
 // gl40 CALLIOPE rounds in a LAN session (host and guests alike): the host flies them (R24LanLobby.Gl40); every peer
 // draws the round between projectile rows (gravity extrapolation), plays the clank when the row says it bounced, and
 // the burst (smaw explosion graphics plus the gl40 burst sound) when the row ends.
 public sealed partial class R24LanSession {
  sealed class Gl40View {public Transform View;public Vector3 At,Velocity;public double Seen;public long Revision;public bool Bounced;}
  readonly Dictionary<string,Gl40View> gl40Views=new Dictionary<string,Gl40View>(StringComparer.Ordinal);
  void SyncGl40Rounds(){
   if(root==null||root.Gameplay==null)return;double now=Time.unscaledTimeAsDouble;
   if(peer==null){if(gl40Views.Count>0)ClearGl40Views();return;}
   var live=new HashSet<string>(StringComparer.Ordinal);
   foreach(var row in peer.Lobby.SharedProjectiles){
    if(row.Kind!=R27Gl40Round.Kind)continue;var at=new Vector3(row.Position.X,row.Position.Y,row.Position.Z);Gl40View view;bool known=gl40Views.TryGetValue(row.Id,out view);
    if(row.Ended){
     if(known){if(view.View!=null)Destroy(view.View.gameObject);gl40Views.Remove(row.Id);}
     if(root.Explosives!=null)root.Explosives.PlaySourceVisual("smaw",at);root.Gameplay.PlayGl40At("burst",at,1f,160);continue;
    }
    if(!known){view=new Gl40View{View=root.Gameplay.CreateGl40RoundView(transform),Revision=-1};gl40Views[row.Id]=view;}
    if(row.Revision!=view.Revision){view.Revision=row.Revision;view.At=at;view.Velocity=new Vector3(row.Velocity.X,row.Velocity.Y,row.Velocity.Z);view.Seen=now;}
    if(row.Active&&!view.Bounced){view.Bounced=true;root.Gameplay.PlayGl40At("bounce",at,.9f,40);}
    live.Add(row.Id);
   }
   List<string> gone=null;foreach(var pair in gl40Views)if(!live.Contains(pair.Key))(gone??(gone=new List<string>())).Add(pair.Key);
   if(gone!=null)foreach(string id in gone){var v=gl40Views[id];if(v.View!=null)Destroy(v.View.gameObject);gl40Views.Remove(id);}
   foreach(var v in gl40Views.Values){
    if(v.View==null)continue;float t=(float)Math.Min(.25,Math.Max(0,now-v.Seen));
    var velocity=v.Velocity+Vector3.down*R27Gl40Round.Gravity*t;v.View.position=v.At+v.Velocity*t+Vector3.down*(.5f*R27Gl40Round.Gravity*t*t);
    if(!v.Bounced&&velocity.sqrMagnitude>.01f)v.View.rotation=Quaternion.LookRotation(velocity)*Quaternion.Euler(90,0,0);else v.View.Rotate(Vector3.right,540f*Time.unscaledDeltaTime,Space.Self);
   }
  }
  void ClearGl40Views(){foreach(var v in gl40Views.Values)if(v.View!=null)Destroy(v.View.gameObject);gl40Views.Clear();}
 }
}
#endif
