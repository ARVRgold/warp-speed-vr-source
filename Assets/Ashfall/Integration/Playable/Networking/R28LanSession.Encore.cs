#if UNITY_6000_0_OR_NEWER
using System;using System.Collections.Generic;using Ashfall.Core;using Ashfall.Integration.Playable.Speed;using UnityEngine;
namespace Ashfall.Integration.Playable.Networking
{
    // ENCORE online, the Unity side of the room (campaign/speed/encore-online/BRIEF.md, NET workstream).
    // Room flow: the host's ENCORE starts a race for the whole room (R28LanLobby.Encore.cs); each racer enters it from the
    // room lobby once its own map work is idle and its clock is synchronized; members who join mid-race wait in the room
    // lobby; at the host's ReturnAt (results board, then ~10 s) everyone goes back to the room lobby and stays in the room.
    // EncoreLink is the ISkyjackNet the race (SkyjackRun) talks to.
    public sealed partial class R24LanSession
    {
        const string EncoreGuestNotice="The host starts ENCORE races for the room",EncoreWaitNotice="A race is on. You are in the next one";
        /// <summary>The race says where a friend's eyes are right now (0.5.2); see R24LanRemoteAvatar.CarryTo.</summary>
        internal void CarryFriend(string actor,UnityEngine.Vector3 eye,float spin=0){R24LanRemoteAvatar view;if(actor!=null&&remoteAvatars.TryGetValue(actor,out view)&&view!=null)view.CarryTo(eye,spin);}
        sealed class EncoreLink:ISkyjackNet
        {
            readonly R24LanSession owner;readonly R24LanLobby lobby;internal readonly R28EncoreRace Race;readonly List<SkyjackNetSlot> roster;
            readonly R28EncoreState[] bots=new R28EncoreState[R28EncoreRace.MaxRacers];
            internal readonly string Scene;internal bool Closed;double smoothed,smoothedAt=-1;int smoothedFrame=-1;
            internal EncoreLink(R24LanSession owner,R24LanLobby lobby,R28EncoreRace race)
            {
                this.owner=owner;this.lobby=lobby;Race=race;Scene="encore:"+race.Id.ToString(System.Globalization.CultureInfo.InvariantCulture);
                roster=new List<SkyjackNetSlot>(race.Count);for(int i=0;i<race.Count;i++){var s=race[i];roster.Add(new SkyjackNetSlot{Slot=s.Slot,Human=s.Human,Actor=s.Actor,Name=s.Name,Look=s.Look});}
            }
            bool Live{get{return !Closed&&lobby.Encore==Race&&lobby.State!=R24LanLobbyState.Offline;}}
            public bool IsHost{get{return lobby.State==R24LanLobbyState.Hosting;}}
            public byte OwnSlot{get{return Race.OwnSlot;}}
            public IReadOnlyList<SkyjackNetSlot> Roster{get{return roster;}}
            public int Seed{get{return Race.Seed;}}
            // Host clock minus the green light, one value per frame. Slewed at most 10% of real time, so a new clock sample
            // never steps it back (a jump over .5 s snaps).
            public double RaceTime{get{
                if(Time.frameCount==smoothedFrame)return smoothed;smoothedFrame=Time.frameCount;
                double now=Time.realtimeSinceStartupAsDouble;if(now<=smoothedAt)return smoothed;
                double raw=lobby.EncoreHostTime(now)-Race.StartAt;
                if(smoothedAt<0){smoothed=raw;smoothedAt=now;return smoothed;}
                double dt=now-smoothedAt,predicted=smoothed+dt,error=raw-predicted;smoothedAt=now;
                smoothed=Math.Abs(error)>.5?raw:predicted+Math.Max(-.1*dt,Math.Min(.1*dt,error));return smoothed;}}
            public void PublishOwn(in SkyjackNetRacerState state){if(Live)lobby.PublishEncoreState(ToLobby(state));}
            public void PublishBots(SkyjackNetRacerState[] states,int count)
            {if(!Live||states==null||!IsHost)return;count=Math.Min(count,Math.Min(states.Length,bots.Length));for(int i=0;i<count;i++)bots[i]=ToLobby(states[i]);lobby.PublishEncoreBots(bots,count);}
            public bool TryReadRacer(byte slot,out SkyjackNetRacerState state,out double age)
            {
                state=default(SkyjackNetRacerState);age=0;R28EncoreState s;double received;
                if(!Live||slot==Race.OwnSlot||!lobby.TryReadEncoreState(slot,out s,out received))return false;
                state=FromLobby(s);age=Math.Max(0,RaceTime-s.Time);return true;
            }
            public void Send(in SkyjackNetEvent e)
            {if(!Live)return;var row=new R28EncoreEvent{Kind=(byte)e.Kind,Racer=e.Racer,Target=e.Target,Id=e.Id,Time=e.Time,At=F(e.At),Dir=F(e.Dir),Value=e.Value};if(lobby.SendEncoreEvent(row))owner.RaiseEncoreEvent(true,e);}
            public bool TryReceive(out SkyjackNetEvent e)
            {
                e=default(SkyjackNetEvent);R28EncoreEvent row;if(!Live||!lobby.TryReceiveEncoreEvent(out row))return false;
                e=new SkyjackNetEvent{Kind=(SkyjackNetEventKind)row.Kind,Racer=row.Racer,Target=row.Target,Id=row.Id,Time=row.Time,At=V(row.At),Dir=V(row.Dir),Value=row.Value};
                owner.RaiseEncoreEvent(false,e);return true;
            }
            public bool Departed(byte slot){return Race.Departed(slot);}
            public void ReportResult(byte slot,float finishSeconds){if(Live)lobby.ReportEncoreResult(slot,finishSeconds);}
            // The host closed the race (or the room/race went away): show results, then go home.
            public bool Ended{get{return Race.Ended||Race.Finished||!Live;}}
            static Float3 F(Vector3 v){return new Float3(v.x,v.y,v.z);}static Vector3 V(Float3 v){return new Vector3(v.X,v.Y,v.Z);}
            static R28EncoreState ToLobby(in SkyjackNetRacerState s){return new R28EncoreState{Slot=s.Slot,Progress=s.Progress,Lat=s.Lat,Vert=s.Vert,Position=F(s.Position),Velocity=F(s.Velocity),Flags=s.Flags,Finish=s.Finish,Time=s.Time};}
            static SkyjackNetRacerState FromLobby(in R28EncoreState s){return new SkyjackNetRacerState{Slot=s.Slot,Progress=s.Progress,Lat=s.Lat,Vert=s.Vert,Position=V(s.Position),Velocity=V(s.Velocity),Flags=s.Flags,Finish=s.Finish,Time=s.Time};}
        }
        EncoreLink encoreLink;int encoreStartedId,encoreNoticeId,encoreAttemptId;double encoreAttemptUntil;

        // ---- public API (HARNESS NetBot routine, room UI) ----
        // Host only: start ENCORE for every member. A shared map, if open, first returns the room to its lobby.
        // course null: the one the RECORDS page has selected. A course that comes as files gets a longer lead, so the slowest
        // headset in the room still has it on the turntable before the green light.
        const double CourseLeadSeconds=17;
        public bool StartEncoreForRoom(){return StartEncoreForRoom(SkyjackCourses.Selected,"");}
        // tonight: the host picked tonight's race for the room; its twist holds for everybody (SpeedRoomRaces).
        // Whoever does not have the track is not put on the grid and watches from the room lobby.
        internal bool StartEncoreForRoom(SkyjackCourse course,string heading,TonightEvent tonight=null)
        {
            if(peer==null||!Hosting){Error(EncoreGuestNotice);return false;}if(course==null||!course.Installed)course=SkyjackCourses.Soundhole;
            var lobby=peer.Lobby;if(lobby.EncoreInProgress&&!lobby.Encore.Ended){Error("A race is already running");return false;}if(lobby.PitInProgress){Error("The room is down in THE PIT");return false;}
            var map=lobby.SelectedMap;
            if(mapWorker!=null&&(map==null||!map.Home)||preparingMap||map!=null&&!map.Home&&!map.Cancelled&&!map.Active){Error("Wait for the shared map to finish loading");return false;}
            if(map!=null&&!map.Home&&!map.Cancelled&&!RouteRoomLobby())return false;
            if(!lobby.BeginEncore(UnityEngine.Random.Range(1,Int32.MaxValue),course.Folder==null?R24LanLobby.EncoreLeadSeconds:CourseLeadSeconds,course.Id,heading??"",SpeedRoomRaces.Write(tonight),actor=>SpeedRoomRaces.Lacks(actor,course),tonight!=null&&tonight.TwistId=="gatecrasher"?tonight.Seed%3:-1)){Error("The race could not start for the room");return false;}
            Debug.Log("ENCORE online: host began race "+lobby.Encore.Id+" for "+lobby.Encore.Humans+" humans, "+(lobby.Encore.Count-lobby.Encore.Humans)+" bots");
            Publish();return true;
        }
        public bool StartEncore(){return StartEncoreForRoom();}
        // R23PlayableLoop.StartSkyjack in a room: the host starts it for the room, a guest is told the host does.
        public void RouteEncoreStart(SkyjackCourse course=null,TonightEvent tonight=null)
        {
            if(!Hosting){Error(EncoreGuestNotice);return;}string shut=tonight==null?null:SpeedRoomRaces.WhyNotTonight(tonight);if(shut!=null){Error(shut);return;}
            StartEncoreForRoom(course??SkyjackCourses.Selected,tonight==null?"":"TONIGHT   "+tonight.Twist,tonight);
        }
        public bool InEncoreRoom{get{return peer!=null&&(peer.Lobby.State==R24LanLobbyState.Hosting||peer.Lobby.State==R24LanLobbyState.Connected||peer.Lobby.State==R24LanLobbyState.Connecting);}}
        internal ISkyjackNet EncoreNet{get{return encoreLink==null||encoreLink.Closed?null:encoreLink;}}
        internal event Action<bool,SkyjackNetEvent> EncoreEvent;
        void RaiseEncoreEvent(bool sent,SkyjackNetEvent e){var handler=EncoreEvent;if(handler!=null)handler(sent,e);}
        public bool EncoreInProgress{get{return peer!=null&&peer.Lobby.EncoreInProgress;}}
        public int EncoreRaceId{get{var race=peer==null?null:peer.Lobby.Encore;return race==null?0:race.Id;}}
        public R28EncoreSlot[] EncoreRoster{get{var race=peer==null?null:peer.Lobby.Encore;return race==null?new R28EncoreSlot[0]:race.CopyRoster();}}
        public R28EncoreResult[] EncoreResults{get{var race=peer==null?null:peer.Lobby.Encore;return race==null||!race.Ended?new R28EncoreResult[0]:race.Results;}}
        // Presence scene while this member flies the room's race (R24LanSession.Presence.cs); null otherwise.
        string EncorePresenceScene{get{return encoreLink!=null&&!encoreLink.Closed&&root!=null&&root.Heist!=null?encoreLink.Scene:null;}}

        // ---- per frame (TickSession) ----
        void SyncEncore()
        {
            if(peer==null||root==null)return;var lobby=peer.Lobby;var race=lobby.Encore;NoteHost(lobby);
            // The room's wall shows a race that runs without this member, and the last result (UI/V040VrUI.RoomRace.cs).
            var card=SpeedRoomRaces.OnTheWall;int wall=(card==null?0:card.Id*2+(card.Ended?1:0))*397^SpeedRoomRaces.Stamp;if(wall!=wallShown){wallShown=wall;root.UI.RoomSession=this;root.UI.RoomRaceChanged();}
            if(encoreLink!=null&&(race==null||race!=encoreLink.Race))CloseEncoreLink();
            if(race==null)return;
            // Not flying this one (came in the middle, the grid was full, the track is missing here): the room lobby shows the
            // race on the map (UI/V040VrUI.RoomRace.cs), and the next one takes this member along.
            if(!race.Racing&&!race.Finished&&encoreNoticeId!=race.Id){encoreNoticeId=race.Id;encoreNotice=WatchReason(race);root.UI.SetRoomNotice(encoreNotice);}
            if(race.Finished&&encoreNoticeId==race.Id&&String.Equals(root.UI.RoomNotice,encoreNotice,StringComparison.Ordinal)){encoreNoticeId=-race.Id;root.UI.SetRoomNotice("");}
            if(race.Racing&&!race.Finished&&!race.Ended&&encoreStartedId!=race.Id)TryEnterEncore(lobby,race);
            if(encoreLink==null)return;
            if(race.Finished)
            {
                // A changed epoch means the host opened a map or the room lobby: SyncMaps moves this member there.
                bool moved=race.Epoch!=lobby.Epoch;CloseEncoreLink();
                if(!moved&&(root.Heist!=null||root.RaceLoading)){root.CancelRaceLoading();ReturnFromEncore();}else root.CancelRaceLoading();
                if(race.Aborted)Error(moved?"The ENCORE race was cancelled":"The host ended the ENCORE race");
            }
        }
        string encoreNotice;int wallShown;
        internal static string WatchReason(R28EncoreRace race)
        {
            var course=SkyjackCourses.Find(race.Track);if(race.Racing)return "You left this one. You are in the next";
            return course!=null&&course.Installed?EncoreWaitNotice:(course!=null?course.Title:"THIS TRACK")+" is not on your headset. You watch this one";
        }
        void TryEnterEncore(R24LanLobby lobby,R28EncoreRace race)
        {
            // The host cannot always know (this headset may not have said yet): never fly another track than the room does.
            var course=SkyjackCourses.Find(race.Track);
            if(course==null||!course.Installed){encoreStartedId=race.Id;lobby.QuitEncore();encoreNoticeId=race.Id;encoreNotice=(course!=null?course.Title:"THIS TRACK")+" is not on your headset. You watch this one";root.UI.SetRoomNotice(encoreNotice);return;}
            if(encoreAttemptId!=race.Id){encoreAttemptId=race.Id;encoreAttemptUntil=Time.realtimeSinceStartupAsDouble+60;}
            var map=lobby.SelectedMap;
            bool idle=root.Ready&&mapWorker==null&&!preparingMap&&lobby.ClockSynchronized&&(map==null||(map.Home||map.Cancelled)&&map.Epoch==handledMapEpoch&&map.Epoch==race.Epoch);
            if(idle){
                encoreLink=new EncoreLink(this,lobby,race);
                if(root.StartSkyjackOnline(encoreLink,course,race.Heading,TonightOf(race,course))){encoreStartedId=race.Id;Debug.Log("ENCORE online: race "+race.Id+" slot "+race.OwnSlot+" of "+race.Count+(Hosting?" (host)":" (guest)")+" starts in "+(race.StartAt-lobby.EstimatedHostTime).ToString("0.0")+" s");return;}
                encoreLink.Closed=true;encoreLink=null;
            }
            if(Time.realtimeSinceStartupAsDouble>encoreAttemptUntil){encoreStartedId=race.Id;lobby.QuitEncore();Error("Could not enter the ENCORE race");}
        }
        static TonightEvent TonightOf(R28EncoreRace race,SkyjackCourse course){var e=SpeedRoomRaces.Read(race.Tonight);if(e!=null){e.Id=course.Id;e.Title=course.Title;}return e;}

        // ---- the host is gone (0.4.0) ----
        // A guest whose room closes under it sees how the race stood, books what it flew, and then stands at its own wall with
        // a page that says what happened; never at "could not connect".
        const double HostGoneHold=16;R24LanLobby stoodIn;double hostGoneAt=-1,hostNameAt;string hostName="";
        void NoteHost(R24LanLobby lobby)
        {
            if(lobby.State!=R24LanLobbyState.Connected)return;stoodIn=lobby;double now=Time.realtimeSinceStartupAsDouble;if(now<hostNameAt&&hostName.Length>0)return;hostNameAt=now+2;
            for(int i=0;i<lobby.MemberCount;i++){var m=lobby.RosterAt(i);if(m!=null&&m.Host)hostName=SpeedRoom.Clean(m.Name,18).ToUpperInvariant();}
        }
        // TickSession, once the lobby is offline: true while this handles it.
        bool HostGone()
        {
            var lobby=peer.Lobby;if(!ReferenceEquals(stoodIn,lobby)){hostGoneAt=-1;return false;}double now=Time.realtimeSinceStartupAsDouble;string who=hostName.Length>0?hostName:"THE HOST";
            if(hostGoneAt<0)
            {
                hostGoneAt=now;hostGoneBoard=null;if(root.Heist!=null&&encoreLink!=null){root.Heist.HostLeft(who);hostGoneBoard=root.Heist.ResultsText;}
                Debug.Log("ROOM closed by its host"+(hostGoneBoard==null?"":" in a race: "+hostGoneBoard.Replace('\n','|')));
            }
            if(encoreLink!=null&&!encoreLink.Closed&&root.Heist!=null&&now-hostGoneAt<HostGoneHold)return true;
            hostGoneAt=-1;stoodIn=null;CloseEncoreLink();string board=hostGoneBoard;hostGoneBoard=null;hostName="";hostNameAt=0;Close();Publish();root.UI.ShowRoomClosed(who,board);return true;
        }
        string hostGoneBoard;

        // Back to the room lobby without leaving the room (host: through the room-lobby route when a map is open).
        void ReturnFromEncore()
        {
            var map=peer==null?null:peer.Lobby.SelectedMap;
            if(Hosting&&map!=null&&!map.Home&&!map.Cancelled&&RouteRoomLobby())return;
            root.ReturnToLobbyForLanTransition();
        }
        void CloseEncoreLink(){if(encoreLink!=null){encoreLink.Closed=true;encoreLink=null;}}
        // R23PlayableLoop.TickSkyjack: the race says it is done (results shown, or the local player fell out after its
        // finish). Guests go to the room lobby at once (unfinished = departed); the host keeps simulating the bots for
        // everyone until the race has ended. A link already closed (race over) returns to the room lobby as well.
        internal void EncoreRaceDone()
        {
            if(peer==null)return;var race=encoreLink==null?null:encoreLink.Race;
            if(race!=null&&Hosting&&!race.Ended&&!race.Finished)return;
            if(race!=null&&!race.Ended)peer.Lobby.QuitEncore();
            CloseEncoreLink();ReturnFromEncore();
        }
        // HOME during an online race (LeaveForHome): the host ends the race for everyone, a guest quits it. True when
        // handled: the caller shows the local menu and the room stays.
        bool EncoreHome()
        {
            if(encoreLink==null||peer==null||root==null||root.Heist==null)return false;
            var race=encoreLink.Race;CloseEncoreLink();if(!race.Finished){if(Hosting&&!race.Ended)peer.Lobby.EndEncore();else peer.Lobby.QuitEncore();}
            return true;
        }
    }
}
#endif
