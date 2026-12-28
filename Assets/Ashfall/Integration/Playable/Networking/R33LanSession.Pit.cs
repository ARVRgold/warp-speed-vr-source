#if UNITY_6000_0_OR_NEWER
using System;using Ashfall.Core;using Ashfall.Integration.Playable.Speed.Pit;using UnityEngine;
namespace Ashfall.Integration.Playable.Networking
{
    // THE PIT with friends, the Unity side of the room (protocol: R33LanLobby.Pit.cs, words: Speed/Pit/PitLink.cs).
    // The host starts a floor for the whole room; each member enters it from the room lobby once its own map work is idle.
    // Four go down; whoever joins later gets a free place at the next door, a fifth waits for the next floor. The lift
    // takes everybody to the next floor; HOME takes a guest home alone and, from the host, everybody to the room lobby.
    public sealed partial class R24LanSession
    {
        const string PitGuestNotice="The host opens THE PIT for the room",PitFullNotice="THE PIT holds four: you are in when a place is free",PitBusyNotice="The room is down in THE PIT";
        sealed class PitCord:IPitWire
        {
            readonly R24LanLobby lobby;internal readonly R33PitGame Game;internal readonly string Scene;internal bool Closed;internal PitStage Stage;readonly int own;
            internal PitCord(R24LanLobby lobby,R33PitGame game){this.lobby=lobby;Game=game;own=lobby.PitSlot;Scene="pit:"+game.Id.ToString(System.Globalization.CultureInfo.InvariantCulture);}
            public bool Host{get{return own==0;}}public int Own{get{return own;}}
            public bool Live{get{return !Closed&&lobby.Pit==Game&&!Game.Finished&&lobby.State!=R24LanLobbyState.Offline;}}
            public bool Taken(int slot){return Game.Actor(slot)!=null;}public string Name(int slot){return Game.Name(slot);}
            public void Send(int slot,byte[] words){if(Live)lobby.SendPit(slot,words);}public void SendState(int slot,byte[] state){if(Live)lobby.SendPitState(slot,state);}
            public bool Receive(out int slot,out byte[] words){R33PitFrame f;if(Live&&lobby.TryReceivePit(out f)){slot=f.Slot;words=f.Bytes;return true;}slot=0;words=null;return false;}
            public bool ReceiveState(out int slot,out byte[] state){R33PitFrame f;if(Live&&lobby.TryReceivePitState(out f)){slot=f.Slot;state=f.Bytes;return true;}slot=0;state=null;return false;}
        }
        PitCord pitCord;int pitStartedId,pitNoticeId,pitAttemptId;double pitAttemptUntil;long pitVolley;

        /// <summary>Host only: this floor for every member. A shared map, if open, first returns the room to its lobby.</summary>
        internal bool StartPitForRoom(PitTrip trip)
        {
            if(peer==null||!Hosting){Error(PitGuestNotice);return false;}if(trip==null)return false;
            var lobby=peer.Lobby;if(lobby.EncoreInProgress){Error("An ENCORE race is running");return false;}
            var map=lobby.SelectedMap;
            if(mapWorker!=null&&(map==null||!map.Home)||preparingMap||map!=null&&!map.Home&&!map.Cancelled&&!map.Active){Error("Wait for the shared map to finish loading");return false;}
            if(map!=null&&!map.Home&&!map.Cancelled&&!RouteRoomLobby())return false;
            pitNext=trip;if(!lobby.BeginPit(trip.Slug,trip.Level,trip.Beat)){Error("THE PIT could not open for the room");return false;}
            Debug.Log("PIT online: host opened "+trip.Slug+" for "+lobby.Pit.Count+" of "+lobby.MemberCount);Publish();return true;
        }
        PitTrip pitNext;
        internal bool PitInProgress{get{return peer!=null&&peer.Lobby.PitInProgress;}}internal int PitPlayers{get{return PitInProgress?peer.Lobby.Pit.Count:0;}}
        // Presence scene while this member is down there: the friends' figures stand where they stand.
        bool PitOwnGuns{get{return PitPresenceScene!=null;}}
        string PitPresenceScene{get{return pitCord!=null&&!pitCord.Closed&&root!=null&&root.Pit!=null?pitCord.Scene:null;}}

        // ---- per frame (TickSession) ----
        void SyncPit()
        {
            if(peer==null||root==null)return;var lobby=peer.Lobby;var game=lobby.Pit;
            if(pitCord!=null&&(game==null||game!=pitCord.Game)){var old=pitCord;pitCord=null;old.Closed=true;if(game==null)LeavePitStage();}
            if(game==null)return;
            bool mine=lobby.PitSlot>=0;
            if(!game.Finished&&!mine&&pitNoticeId!=game.Id){pitNoticeId=game.Id;root.UI.SetRoomNotice(game.Count>=R33PitGame.Slots?PitFullNotice:PitBusyNotice);}
            if((game.Finished||mine)&&pitNoticeId==game.Id&&(root.UI.RoomNotice==PitFullNotice||root.UI.RoomNotice==PitBusyNotice)){pitNoticeId=0;root.UI.SetRoomNotice("");}
            if(!game.Finished&&mine&&pitStartedId!=game.Id)TryEnterPit(lobby,game);
            if(pitCord==null||!game.Finished)return;
            bool moved=game.Epoch!=lobby.Epoch,aborted=game.Aborted,won=root.Pit!=null&&root.Pit.Stage.Run.Script.Done;pitCord.Closed=true;pitCord=null;
            if(moved)root.CancelPitLoading();else LeavePitStage(); // a changed epoch: SyncMaps moves this member
            if(!Hosting&&!won)Error(aborted?"The host opened something else":"The host closed THE PIT");
        }
        void LeavePitStage(){bool down=root.Pit!=null||root.PitLoading;root.CancelPitLoading();if(down)root.ReturnToLobbyForLanTransition();}
        void TryEnterPit(R24LanLobby lobby,R33PitGame game)
        {
            if(pitAttemptId!=game.Id){pitAttemptId=game.Id;pitAttemptUntil=Time.realtimeSinceStartupAsDouble+60;}
            var map=lobby.SelectedMap;
            bool idle=root.Ready&&mapWorker==null&&!preparingMap&&(map==null||(map.Home||map.Cancelled)&&map.Epoch==handledMapEpoch&&map.Epoch==game.Epoch);
            if(idle)
            {
                var cord=new PitCord(lobby,game);var trip=Hosting&&pitNext!=null&&pitNext.Slug==game.Floor?pitNext:new PitTrip{Slug=game.Floor,Level=game.Level,Beat=game.Beat};pitNext=null;pitCord=cord;
                if(root.StartPitOnline(cord,trip)){pitStartedId=game.Id;Debug.Log("PIT online: "+game.Floor+" as player "+(cord.Own+1)+" of "+game.Count+(Hosting?" (host)":" (guest)"));return;}
                cord.Closed=true;pitCord=null;
            }
            if(Time.realtimeSinceStartupAsDouble>pitAttemptUntil){pitStartedId=game.Id;lobby.QuitPit();Error("Could not go down into THE PIT");}
        }
        // HOME down there (LeaveForHome): the host ends it for everybody, a guest goes alone. True when handled: the caller
        // shows the local menu and the room stays.
        bool PitHome()
        {
            if(pitCord==null||peer==null||root==null||root.Pit==null&&!root.PitLoading)return false;
            var cord=pitCord;pitCord=null;cord.Closed=true;if(!cord.Game.Finished)peer.Lobby.QuitPit();return true;
        }
        /// <summary>The loop: this floor would not load here.</summary>
        internal void PitFailed(){if(pitCord==null||peer==null)return;var cord=pitCord;pitCord=null;cord.Closed=true;if(!cord.Game.Finished)peer.Lobby.QuitPit();Error("THE PIT could not load");}

        // ---- guns ----
        /// <summary>A real gun went off down here: only the people down here hear of it.</summary>
        bool PitVolley(string profile,int side,Float3 origin,Float3[] rays)
        {
            var stage=root==null||root.Pit==null?null:root.Pit.Stage;if(pitCord==null||stage==null||stage.Link==null)return false;
            var ways=new Vector3[rays==null?0:rays.Length];for(int i=0;i<ways.Length;i++)ways[i]=new Vector3(rays[i].X,rays[i].Y,rays[i].Z);
            stage.Link.Fired(profile,side==0?0:1,new Vector3(origin.X,origin.Y,origin.Z),ways);return true;
        }
        internal void PresentPitVolley(int slot,string profile,int hand,Vector3 origin,Vector3[] ways)
        {
            string actor=pitCord==null?null:pitCord.Game.Actor(slot);if(actor==null||PitPresenceScene==null)return;R24LanRemoteAvatar avatar;remoteAvatars.TryGetValue(actor,out avatar);
            if(remoteShots==null){remoteShots=new GameObject("Pooled remote shot feedback").AddComponent<R26RemoteShotPresentation>();remoteShots.transform.SetParent(transform,false);remoteShots.Initialize(root.Gameplay);}
            var rays=new Float3[ways.Length];for(int i=0;i<rays.Length;i++)rays[i]=V(ways[i]);remoteShots.OwnActor=peer.Lobby.OwnActor;
            remoteShots.Present(avatar,new R26RemoteVolley(actor,profile,hand,Time.realtimeSinceStartupAsDouble,V(origin),rays,++pitVolley),false);
        }
        /// <summary>0.5.4: how a friend down here is doing, as a bar over their head. Every machine knows it already (PitLink.World).</summary>
        bool PitVitals(string actor,R24LanRemoteAvatar view)
        {
            var stage=root==null||root.Pit==null?null:root.Pit.Stage;if(pitCord==null||pitCord.Closed||stage==null||stage.Run==null)return false;int slot=pitCord.Game.SlotOf(actor);if(slot<0||slot>=stage.Run.Bodies.Count)return false;
            var body=stage.Run.Bodies[slot] as PitMirror;if(body==null||!body.Here||!body.Seen)return false;view.ReceivePitVitals(body.Health,body.Armor,body.Down);return true;
        }
        /// <summary>What a friend down here has in the hand, for their figure.</summary>
        R26RemoteEquipment PitEquipment(string actor)
        {
            var stage=root==null||root.Pit==null?null:root.Pit.Stage;if(pitCord==null||stage==null||stage.Link==null)return null;int slot=pitCord.Game.SlotOf(actor);if(slot<0)return null;
            string held=stage.Link.HeldBy(slot);if(!held.StartsWith("gun:",StringComparison.Ordinal))return new R26RemoteEquipment(actor,null,1,true,false);
            return new R26RemoteEquipment(actor,held.Substring(4),stage.Link.HandOf(slot),false,false);
        }
    }
}
#endif
