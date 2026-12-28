#if UNITY_6000_0_OR_NEWER
namespace Ashfall.Integration.Playable.Networking
{
    // HOSTSET NAME-INSTANT: remote name tags follow the replicated roster (they used to keep the name the
    // avatar was created with, so a rename showed only after a rejoin).
    public sealed partial class R24LanSession
    {
        object syncedRoster;
        internal void SyncRemoteNames()
        {
            var lobby=Lobby;if(lobby==null){syncedRoster=null;return;}
            object roster=lobby.RosterIdentity;if(ReferenceEquals(roster,syncedRoster)||remoteAvatars.Count==0)return;
            bool complete=true;
            for(int i=0;i<lobby.MemberCount;i++){var member=lobby.RosterAt(i);R24LanRemoteAvatar view;if(member==null||!remoteAvatars.TryGetValue(member.Actor,out view))continue;if(view==null){complete=false;continue;}view.SetDisplayName(member.Name);}
            if(complete)syncedRoster=roster;
        }
    }
}
#endif
