#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Online;
using Ashfall.Integration.Playable.Networking;
using UnityEngine;
namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        public event Action OnlineHostRequested;
        public event Action<string> OnlineJoinRequested;
        bool friendsOpen, friendsKeypad, friendsOther, friendHost;
        string friendCode="", onlineUiCode="", onlineUiReason="";
        int friendRosterCount;
        OnlineRoomState onlineUiState;
        public void OpenFriends(){friendsOpen=true;if(titleRoot!=null)titleRoot.gameObject.SetActive(false);SetPage(R23UiPage.Ready);}
        public void SetOnlineRoom(OnlineRoomState state,string code,string reason)
        {
            if(onlineUiState==state && onlineUiCode==code && onlineUiReason==reason)return;
            onlineUiState=state;onlineUiCode=code;onlineUiReason=reason;
            if(Page==R23UiPage.Ready&&RefreshFlyerInPlace())return;
            if(friendsOpen && (Page==R23UiPage.Ready||Page==R23UiPage.SpawnChoice))Build();
        }
        void FriendsBack()
        {
            roomConfirm=false;friendsBrowse=false;RequestLanLeave();friendsKeypad=false;friendsOther=false;enteringLanAddress=false;friendCode="";
            OpenFriends();
        }
        void MakeFriendRoom()
        {
            friendHost=true;friendsKeypad=false;friendsOther=false;
            if(OnlineHostRequested!=null)OnlineHostRequested();Build();
        }
        void JoinFriendRoom()
        {
            friendHost=false;
            if(OnlineJoinRequested!=null)OnlineJoinRequested(friendCode);Build();
        }
        void FriendKey(string key)
        {
            if(onlineUiState!=OnlineRoomState.Idle)return;
            friendCode=R25FriendsFlow.Edit(friendCode,key);
            if(friendCode.Length==6)JoinFriendRoom();else Build();
        }
        void BuildFriends()
        {
            title.text="";waitDots=null;
            // 0.2.0: in a room (code room or direct LAN) the page is the room flyer (V020VrUI.RoomFlyer.cs), whatever opened it.
            FriendsScreen early=R25FriendsFlow.Screen(onlineUiState,friendsKeypad);
            if(InRoomUi||!friendsOther&&early==FriendsScreen.Room){BuildRoomPanel();return;}
            // 0.5.4: all of it is paper on the wall now (V054VrUI.Friends.cs).
            FriendsScreen screen=R25FriendsFlow.Screen(onlineUiState,friendsKeypad);
            if(friendsOther)BuildFriendsWifi();
            else if(screen==FriendsScreen.Choice&&friendsBrowse)BuildFriendsRooms();
            else if(screen==FriendsScreen.Choice)BuildFriendsChoice();
            else if(screen==FriendsScreen.Keypad)BuildFriendsKeypad();
            else if(screen==FriendsScreen.Waiting)BuildFriendsWaiting(WaitingHeading,friendHost?"your friends can find it in a moment":"knocking on the door",friendHost?"":R25FriendsFlow.Normalize(friendCode),FriendsBack);
            else if(screen==FriendsScreen.Error)BuildFriendsError();
            else{BuildRoomPanel();return;} // the room code is known a frame before the lobby reports hosting/connected
            LayerHomeWall();
        }
        string WaitingHeading{get{return !friendHost?"JOINING":onlineUiState==OnlineRoomState.SigningIn?"GETTING READY":"MAKING YOUR ROOM";}}
        void AnimateFriendsWaiting()
        {
            TickRoomBrowser();
            StepFriendsWaiting();
        }
    }
}
#endif
