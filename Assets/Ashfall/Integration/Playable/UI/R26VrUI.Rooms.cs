#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Match;
using UnityEngine;
namespace Ashfall.Integration.Playable.UI
{
    // Room continuity menus (campaign r12): one room picture for the room panel, pause menu and
    // Match Rules, the shared match actions, HOME confirmation and the bottom BACK button.
    public sealed partial class R23VrUI
    {
        // The one set of match actions. The pause menu and Match Rules both draw these labels
        // and call these handlers; guests never get them.
        const string StartMatchLabel="START MATCH",EndMatchLabel="END MATCH",RestartMatchLabel="RESTART MATCH";
        string StartActionLabel{get{return RoomHost&&room.Stage==R26RoomStage.Lobby?"ENTER WARM-UP":StartMatchLabel;}}
        R26RoomStatus room=R26RoomStatus.Offline;string roomNotice="";bool homeConfirm,roomConfirm;R24PlayableMatchRules runningMatchRules;
        public R26RoomStatus Room{get{return room;}}
        public string RoomNotice{get{return roomNotice;}}
        public bool HomeConfirmOpen{get{return homeConfirm;}}
        bool InRoomUi{get{return lanState==R24LanLobbyState.Hosting||lanState==R24LanLobbyState.Connected;}}
        bool RoomGuest{get{return LanMapHostOnly;}}
        bool RoomHost{get{return lanState==R24LanLobbyState.Hosting;}}
        // A match action is the host's (or the offline player's) and only on a settled room.
        bool MayControlMatch{get{return lanState==R24LanLobbyState.Offline||RoomHost&&!room.Busy&&!room.InTransition;}}
        public void SetRoomStatus(R26RoomStatus value)
        {
            Require();if(value==null)throw new ArgumentNullException("value");
            bool settled=room.Stage!=value.Stage||room.Members!=value.Members;if(value.InRoom&&(!room.InRoom||value.Stage!=R26RoomStage.Lobby))wallView=WallView.Wall;room=value;if(value.InRoom&&value.MapId.Length>0)mapSelection.Select(value.MapId);if(settled&&!value.Busy)roomNotice="";
            if(!value.InRoom){roomConfirm=false;roomNotice="";}
            // 0.2.0: countdown and ready-count ticks update the room flyer's text in place (no per-tick rebuild).
            if(Page==R23UiPage.Ready&&RefreshFlyerInPlace())return;
            if(Page==R23UiPage.Ready||Page==R23UiPage.Pause||Page==R23UiPage.MatchRules)Build();
        }
        // A refusal or failure from the session owner, shown where the player is looking.
        public void SetRoomNotice(string value)
        {
            Require();string text=Clean(value,110);if(text==roomNotice)return;roomNotice=text;
            if(Page==R23UiPage.Ready||Page==R23UiPage.Pause||Page==R23UiPage.MatchRules)Build();
        }
        // Network status, roster and countdown updates rebuild a page while a trigger may be held on
        // one of its buttons. Carry that press over to the rebuilt button so the release still clicks.
        void Build()
        {
            string left=PressKey(0),right=PressKey(1);var page=Page;
            BuildPage();
            if(Page!=page||left==null&&right==null)return;
            foreach(var button in buttons)
            {
                if(!button.Enabled)continue;string key=ButtonKey(button);
                if(left!=null&&key==left){pressed[0]=button;armed[0]=true;left=null;}
                if(right!=null&&key==right){pressed[1]=button;armed[1]=true;right=null;}
            }
        }
        string PressKey(int hand){return held[hand]&&armed[hand]&&pressed[hand]!=null&&pressed[hand].Surface!=null&&pressed[hand].SliderChanged==null?ButtonKey(pressed[hand]):null;}
        static string ButtonKey(Button button)
        {var at=button.Surface.localPosition;return (button.Caption==null?"":button.Caption.text)+"@"+Mathf.RoundToInt(at.x*1000)+","+Mathf.RoundToInt(at.y*1000)+"@"+(button.OwnedId??"");}
        static string PresetLabel(string id){int index=Array.IndexOf(MatchPresetIds,id);return index<0?(id??"").ToUpperInvariant():MatchPresetLabels[index];}
        // A listed room is in a campaign level, in a race or on an arena map.
        string PlaceLabel(string id)
        {
            if(id.StartsWith("pit:",StringComparison.Ordinal)){int level=System.Array.IndexOf(Speed.Pit.PitFloors.All,id.Substring(4));return level<0?"Campaign":"Level "+level;}
            if(id.StartsWith("track:",StringComparison.Ordinal)){var course=Speed.SkyjackCourses.Find(id.Substring(6));return course==null?"Race":course.Title;}
            return MapLabel(id);
        }
        string MapLabel(string id){for(int i=0;i<mapSelection.Count;i++)if(mapSelection.Option(i).Id==id)return Clean(mapSelection.Option(i).Label,44);return Clean(id,44);}
        // "ROOM G H N 8 D W" for a code room; a direct LAN room has no code.
        string RoomName(){string code=R25FriendsFlow.Normalize(onlineUiCode);return code.Length==0?"LAN ROOM":"ROOM "+code;}
        string RoomLine(){return RoomName()+"   |   "+room.Headline()+"   |   "+room.Detail();}
        // ---- match actions ----
        void RequestEndMatch(){if(!MayControlMatch||!pauseRoundActive)return;if(MapLobbyRequested!=null)MapLobbyRequested();}
        void RequestRestartMatch(){if(!MayControlMatch||!pauseRoundActive)return;if(RestartRequested!=null)RestartRequested();}
        void StyleAction(Button button,bool primary,bool enabled)
        {button.Enabled=enabled;SetButtonStyle(button,Hex(!enabled?R25Theme.Disabled:primary?R25Theme.Primary:R25Theme.Raised),Hex(!enabled?R25Theme.TextDisabled:primary?R25Theme.TextOnEmber:R25Theme.Text));}
        // ---- HOME ----
        string HomeCaption(){return RoomHost?"HOME  (ROOM LOBBY)":RoomGuest?"HOME  (LEAVE ROOM)":"HOME";}
        // Leaving a room, ending a running match, or pulling other players out of a world is never one click.
        bool HomeNeedsConfirm{get{return RoomGuest||pauseRoundActive||RoomHost&&room.Members>1;}}
        void RequestHome()
        {
            if(HomeNeedsConfirm&&(Page==R23UiPage.Pause||Page==R23UiPage.Dead)){homeConfirm=true;Build();return;}
            SendHome();
        }
        void SendHome()
        {
            homeConfirm=false;if(MainMenuRequested!=null)MainMenuRequested();
            // A host's HOME is carried by the room transition a frame later; show the menu again until it lands.
            if(Page==R23UiPage.Pause||Page==R23UiPage.Dead)Build();
        }
        void BuildHomeConfirm()
        {
            string heading,body,confirm;
            if(RoomGuest){heading="LEAVE THE ROOM?";body="You leave alone and the room carries on.\nTo come back you need the room code again.";confirm="LEAVE ROOM";}
            else if(RoomHost){heading=pauseRoundActive?"END THE MATCH?":"RETURN TO ROOM LOBBY?";body=(pauseRoundActive?"The match ends for everyone.\n":"")+"Everyone returns to the room lobby together.\nThe room stays open with the same code.";confirm="RETURN ROOM TO LOBBY";}
            else{heading="END THE MATCH?";body="The running match ends\nand you return to the main menu.";confirm="END MATCH AND GO HOME";}
            // 0.2.1: zine confirmation sheet (V021VrUI.Confirm.cs); CANCEL still sits where HOME was, so a hurried second press cancels.
            BuildHomeConfirmSheet(heading,body,confirm);
        }
        // ---- pause menu ----
        void BuildPause()
        {
            if(homeConfirm){BuildHomeConfirm();return;}
            if(rackOpen){BuildRackSheet();return;} // 0.3.1: THE RACK (V031VrUI.Rack.cs)
            BuildPauseSheet(); // 0.2.0 (PLAN step 7): the zine pause sheet (V020VrUI.Pause.cs) replaces the R23 pause cards
        }
        // ---- room lobby panel (menu city) ----
        void RequestRoomLeave(){if(RoomHost&&room.Members<=1){LeaveRoomNow();return;}roomConfirm=true;Build();}
        void LeaveRoomNow(){roomConfirm=false;FriendsBack();}
        // 0.2.0 (PLAN step 5): the room panel and its END ROOM / LEAVE confirmation are the gig flyer (V020VrUI.RoomFlyer.cs).
        void BuildRoomPanel(){BuildRoomFlyer();}
        // ---- public room list (ROOM-PUBLIC-LIST) ----
        public event Action PublicRoomsRequested;public event Action<bool> RoomPrivacyRequested;
        Online.PublicRoom[] publicRooms=new Online.PublicRoom[0];Online.RoomListState publicRoomsState;string publicRoomsError="";
        bool friendsBrowse,roomPrivate,roomListed;int publicRoomPage;float nextPublicRoomRefresh;
        public bool BrowsingPublicRooms{get{return friendsOpen&&friendsBrowse&&Page==R23UiPage.Ready&&!InRoomUi;}}
        public void SetPublicRooms(Online.PublicRoom[] rooms,Online.RoomListState state,string error)
        {
            // The list comes every 5 seconds: the page is only hung anew when something on it is different, so nothing jumps under the laser.
            // While a new answer is on its way the last one stays up.
            Require();if(state==Online.RoomListState.Loading&&(publicRoomsState==Online.RoomListState.Ready||publicRoomsState==Online.RoomListState.Failed))return;
            rooms=rooms??new Online.PublicRoom[0];error=Clean(error,90);bool same=state==publicRoomsState&&error==publicRoomsError&&rooms.Length==publicRooms.Length;for(int i=0;same&&i<rooms.Length;i++)same=rooms[i].SameListing(publicRooms[i]);
            publicRooms=rooms;publicRoomsState=state;publicRoomsError=error;if(!same&&BrowsingPublicRooms)Build();
        }
        public void SetRoomPrivacy(bool isPrivate,bool listed)
        {Require();if(roomPrivate==isPrivate&&roomListed==listed)return;roomPrivate=isPrivate;roomListed=listed;if(Page==R23UiPage.Ready&&InRoomUi)Build();}
        void OpenPublicRooms(){friendsBrowse=true;publicRoomPage=0;RequestPublicRooms();Build();}
        void RequestPublicRooms(){nextPublicRoomRefresh=Time.unscaledTime+5;if(PublicRoomsRequested!=null)PublicRoomsRequested();}
        // The list refreshes itself every 5 s while it is on screen (the session throttles to the service limits).
        void TickRoomBrowser(){if(BrowsingPublicRooms&&Time.unscaledTime>=nextPublicRoomRefresh)RequestPublicRooms();}
        void JoinPublicRoom(Online.PublicRoom listing)
        {if(listing==null||listing.Full)return;friendsBrowse=false;friendsKeypad=false;friendCode=R25FriendsFlow.Normalize(listing.Code);JoinFriendRoom();}
        // Match Rules, HOSTING tab, while in a room: the room itself instead of a MULTIPLAYER button.
        void BuildRoomSummary()
        {
            FrontText(RoomName(),640,262,40,1160).color=Hex(R25Theme.Teal);
            FrontText(room.Headline()+"      "+room.Detail(),640,318,24,1160);
            FrontText((room.Stage==R26RoomStage.Lobby?"Next map: ":"MAP   ")+MapLabel(room.MapId),640,358,20,1160).color=Hex(R25Theme.TextDim);
            string[] rows=lanMembers.Length==0?new string[0]:lanMembers.Split('\n');
            DrawRoomTeamRows(rows,397,24,19);
            if(roomNotice.Length>0)FrontText(roomNotice,640,590,19,1180).color=Hex(R25Theme.DangerText);
        }
    }
}
#endif
