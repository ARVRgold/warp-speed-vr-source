#if UNITY_6000_0_OR_NEWER
using System;using System.Collections.Generic;using Ashfall.Integration.Playable.HandsWeapons;using UnityEngine;
namespace Ashfall.Integration.Playable.Networking
{
    // Shirts and records in a room, host and guests alike: drawn between the host's rows, with every ricochet, bat and end where the row says.
    public sealed partial class R24LanSession
    {
        sealed class StageRow{internal R33StageView View;internal Vector3 At,V;internal double Seen;internal long Revision=-1;internal bool Batted;}
        readonly Dictionary<string,StageRow> stageRows=new Dictionary<string,StageRow>(StringComparer.Ordinal);readonly List<string> stageGone=new List<string>();
        void SyncStageThrows()
        {
            if(root==null||root.Gameplay==null)return;var kit=stageRows.Count>0?root.Gameplay.StageKit:null;if(peer==null){ClearStageThrows();return;}double now=Time.unscaledTimeAsDouble;var live=new HashSet<string>(StringComparer.Ordinal);
            foreach(var row in peer.Lobby.SharedProjectiles)
            {
                if(!R33StageRound.Is(row.Kind))continue;if(kit==null)kit=root.Gameplay.StageKit;var at=new Vector3(row.Position.X,row.Position.Y,row.Position.Z);var v=new Vector3(row.Velocity.X,row.Velocity.Y,row.Velocity.Z);StageRow r;bool known=stageRows.TryGetValue(row.Id,out r);
                if(row.Ended){if(known)stageRows.Remove(row.Id);else r=new StageRow{View=new R33StageView{Kind=row.Kind},V=v};if(v.sqrMagnitude<.01f){kit.Strike(row.Kind,at,r.V.sqrMagnitude>.01f?r.V:Vector3.forward,0);kit.Drop(r.View);}else kit.Land(r.View,at,v);continue;}
                if(!known){r=new StageRow{View=kit.Throw(row.Kind,at,v),V=v};stageRows[row.Id]=r;}
                if(row.Revision!=r.Revision){if(r.Revision>=0&&row.Kind==R33StageRound.Record){bool batted=row.Active&&(!r.Batted||Vector3.Angle(r.V,v)>25);if(batted||Vector3.Angle(r.V,v)>4)kit.Bounce(at,batted);r.Batted=row.Active;}r.Revision=row.Revision;r.At=at;r.V=v;r.Seen=now;}
                live.Add(row.Id);
            }
            if(stageRows.Count==0)return;stageGone.Clear();foreach(var pair in stageRows)if(!live.Contains(pair.Key))stageGone.Add(pair.Key);foreach(string id in stageGone){kit.Drop(stageRows[id].View);stageRows.Remove(id);}
            foreach(var r in stageRows.Values){float t=(float)Math.Min(.25,Math.Max(0,now-r.Seen));bool falls=r.View.Kind==R33StageRound.Shirt;var g=falls?Vector3.down*R33StageRound.Gravity:Vector3.zero;kit.Fly(r.View,r.At+r.V*t+g*(.5f*t*t),r.V+g*t,Mathf.Min(Time.unscaledDeltaTime,.05f));}
        }
        void ClearStageThrows(){if(stageRows.Count==0)return;foreach(var r in stageRows.Values)if(r.View.Body!=null)Destroy(r.View.Body.gameObject);stageRows.Clear();}
        // Somebody has a shirt over the eyes: we ourselves, one of the host's bots, or anybody we look at.
        void PresentShirt(R25MeleeHit hit)
        {
            var g=root.Gameplay;if(g==null)return;bool covers=hit.Hand==0;var push=new Vector3(hit.Point.X,hit.Point.Y,hit.Point.Z);if(hit.Target==peer.Lobby.OwnActor){g.WearShirt(push,covers);return;}
            if(peer.Lobby.State==R24LanLobbyState.Hosting&&R24LanLobby.IsBotActor(hit.Target)&&BotMove.R26BotRuntime.Active!=null)BotMove.R26BotRuntime.Active.WearShirt(hit.Target,push,covers);if(!covers)return;
            R24LanRemoteAvatar avatar;if(TryReadRemoteAvatar(hit.Target,out avatar)&&avatar!=null)g.StageKit.Dress(hit.Target,avatar.Head,R33StageRound.WearSeconds);
        }
    }
}
#endif
