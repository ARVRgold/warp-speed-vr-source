#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.HandsWeapons;using UnityEngine;
namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanSession
    {
        // The ring (nobody held in the row) is seen by everybody. A row with a hold: ours stops our own hands, a bot's stops the host's bot.
        void PresentChord(R25MeleeHit hit)
        {
            var g=root.Gameplay;if(g==null)return;var at=new Vector3(hit.Point.X,hit.Point.Y,hit.Point.Z);
            if(hit.TargetStagger<=0){g.ShowChord(at);return;}
            if(hit.Target==peer.Lobby.OwnActor)g.HoldByChord(hit.TargetStagger);
            else if(peer.Lobby.State==R24LanLobbyState.Hosting&&R24LanLobby.IsBotActor(hit.Target)&&BotMove.R26BotRuntime.Active!=null)BotMove.R26BotRuntime.Active.HoldByChord(hit.Target,hit.TargetStagger);
        }
    }
}
#endif
