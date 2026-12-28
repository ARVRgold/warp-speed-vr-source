#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Online;
using Ashfall.Integration.Playable.Safety;
using UnityEngine;
namespace Ashfall.Integration.Playable.Networking
{
    // REPORT AND BLOCK (0.3.2), the session's side: keeps the lobby's block list current, writes down who was met, says once
    // that a blocked player is in a room somebody else hosts, and turns the presses on a player card into deeds.
    public sealed partial class R24LanSession
    {
        public const string BlockedHereNotice="A player you blocked is here. You do not hear them.";
        readonly HashSet<string> blockedHere=new HashSet<string>(StringComparer.Ordinal);
        object metRoster;int blockRevision=-1;double nextMet,noticeUntil;
        void BindSafety(){blockedHere.Clear();metRoster=null;noticeUntil=0;blockRevision=SafetyDesk.Book.Revision;peer.Lobby.BindBlockList(SafetyDesk.IsBlocked);}
        void TickSafety()
        {
            SafetyDesk.Tick();var lobby=Lobby;
            if(blockRevision!=SafetyDesk.Book.Revision){blockRevision=SafetyDesk.Book.Revision;if(lobby!=null)lobby.RefreshBlocked();PublishPublicRooms();}
            if(lobby==null||lobby.State!=R24LanLobbyState.Hosting&&lobby.State!=R24LanLobbyState.Connected)return;
            double now=Time.realtimeSinceStartupAsDouble;object roster=lobby.RosterIdentity;
            if(!ReferenceEquals(roster,metRoster)||now>=nextMet)
            {
                metRoster=roster;nextMet=now+20;var place=SafetyRoom();
                for(int i=0;i<lobby.MemberCount;i++)
                {
                    var m=lobby.RosterAt(i);if(m.Actor==lobby.OwnActor||m.PlayerId.Length==0)continue;SafetyDesk.Met(m.PlayerId,m.RealName,place);
                    // Told when they come in or when the player comes to them, not for a block made here and now (BlockPlayer notes those).
                    if(m.Blocked&&blockedHere.Add(m.Actor))noticeUntil=now+30;
                }
            }
            if(noticeUntil<=0||root==null||root.UI==null)return;
            if(now<noticeUntil){if(string.IsNullOrEmpty(root.UI.RoomNotice))root.UI.SetRoomNotice(BlockedHereNotice);}
            else{noticeUntil=0;if(string.Equals(root.UI.RoomNotice,BlockedHereNotice,StringComparison.OrdinalIgnoreCase))root.UI.SetRoomNotice("");}
        }
        /// <summary>What a report says about where it happened.</summary>
        internal SafetyPlace SafetyRoom()
        {
            var lobby=Lobby;if(lobby==null)return new SafetyPlace();string code=OnlineCode;bool open=code.Length>0&&RoomListed;
            if(code.Length>0&&!open&&directory!=null)foreach(var row in directory.Rooms)open|=string.Equals(row.Code,code,StringComparison.OrdinalIgnoreCase);
            var race=root==null?null:root.Heist;var rules=lobby.SelectedMap==null||lobby.SelectedMap.Cancelled?null:lobby.SelectedMap.Rules;
            return new SafetyPlace{Room=code.Length>0?code:"LAN",Public=open,Map=root!=null&&root.Pit!=null?"pit:"+root.Pit.Stage.Trip.Slug:race!=null&&race.Plan!=null&&race.Plan.Course!=null?"track:"+race.Plan.Course.Id:lobby.RoomMapId,Mode=root!=null&&root.Pit!=null?"THE PIT":race!=null?"RACE":rules!=null?UI.R23VrUI.ModeWords(rules.PresetId):"LOBBY"};
        }
        /// <summary>Blocks for good. In a room of your own the player also leaves; that happens with the next frame's roster.</summary>
        public bool BlockPlayer(string playerId,string realName)
        {
            if(!SafetyDesk.Block(playerId,realName))return false;var lobby=Lobby;
            if(lobby!=null)for(int i=0;i<lobby.MemberCount;i++)if(lobby.RosterAt(i).PlayerId==playerId)blockedHere.Add(lobby.RosterAt(i).Actor);
            return true;
        }
        public bool KickPlayer(string actor){return Hosting&&peer.Lobby.Kick(actor);}
    }
}
#endif
