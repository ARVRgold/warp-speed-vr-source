using System;
namespace Ashfall.Integration.Playable.Networking
{
    // 0.3.0: what counts in a room besides plain kills. BOOTLEG pays for carrying the tape and not for kills; THE LAST MINUTE
    // of a timed match pays double. The host decides; everybody reads the same clock, so everybody sees the minute begin.
    public sealed partial class R24LanLobby
    {
        public const int LastMinuteSeconds=60,LastMinuteLeast=120;
        /// <summary>The last minute of a timed match with respawns, on every device of the room.</summary>
        public bool LastMinute
        {
            get
            {
                var map=SelectedMap;var r=map==null?null:map.Rules;if(r==null||!map.Active||map.Cancelled||map.Results||r.Mode!="respawn"||r.TimeLimit<LastMinuteLeast||RoundCountdown>0)return false;
                double left=r.TimeLimit-RoundElapsed;return left>0&&left<=LastMinuteSeconds;
            }
        }
        int ClubKillWorth(){return roundRules!=null&&roundRules.Bootleg?0:LastMinute?2:1;}
        /// <summary>Host only: points that are not a kill (the BOOTLEG tape).</summary>
        public bool AwardClub(string actor,int points)
        {
            Check();CombatActor c;if(State!=R24LanLobbyState.Hosting||!CombatLive||roundResults||actor==null||points<1||points>4||!HasMember(actor)||!combat.TryGetValue(actor,out c))return false;
            c.Score+=points;scoreDirty=true;return true;
        }
    }
}
