#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Speed;
namespace Ashfall.Integration.Playable.Networking
{
    // THE CLUB, the session's side: hands the lobby to SpeedRoom once a frame, and takes it back when the room closes.
    public sealed partial class R24LanSession
    {
        void SyncClub(){SpeedRoom.Tick(peer==null?null:peer.Lobby);SpeedRoomTape.Tick(this,root);SpeedRoomRaces.Tick();}
    }
}
#endif
