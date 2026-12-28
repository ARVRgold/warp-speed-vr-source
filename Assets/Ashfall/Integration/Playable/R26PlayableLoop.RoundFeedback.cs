#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    public sealed partial class R23PlayableLoop
    {
        bool observedOfflineRound;
        int observedRound;
        long observedRoundEpoch;
        double observedRoundTime;
        int observedRoundCap;
        string observedRoundMap,observedRoundMode;
        void TickRoundZoneSettings()
        {
            if(!MatchActive||MatchZoneOwner==null)return;
            float damage=Match.R26HostSettings.Resolve(this).ZoneDamage;
            if(MatchZoneOwner.Rules.DamagePerSecond!=damage)MatchZoneOwner.SetLiveDamage(damage);
        }
        void LogSoloElimination()
        {
            observedOfflineRound=false;
            Debug.Log("ASHFALL ROUND END authority=offline cause=no_alive map="+ActualMatchRules.MapId+" mode="+ActualMatchRules.Mode+" round="+MatchRound+" epoch="+MatchEpoch+" elapsed="+MatchClock.ToString("F3",System.Globalization.CultureInfo.InvariantCulture));
        }
        void TickRoundFeedback(bool hardware)
        {
            bool live=MatchActive&&roundStarted&&!switchingMap;
            int remaining=live&&ActualMatchRules.TimeLimit>0?(int)System.Math.Ceiling(System.Math.Max(0,ActualMatchRules.TimeLimit-MatchClock)):-1;
            UI.SetFiveLevelsCounter(live&&Match.R24ArchiveRoundPolicy.FiveLevels(ActualMatchRules.MapId)?MatchRound:0);
            UI.SetRoundFeedback(MatchEpoch,remaining,hardware);
            TickWavesHud(hardware);

            // LAN transitions are logged by the authoritative lobby. The local clock
            // can advance and start the next offline round within one Update.
            bool offline=live&&!LanRoundBound;
            bool changedRound=MatchEpoch!=observedRoundEpoch||MatchRound!=observedRound;
            if(observedOfflineRound&&(!offline||changedRound)){
                bool expired=observedRoundCap>0&&(changedRound&&MatchRound>observedRound||!MatchActive&&ActualMatchRules!=null&&MatchClock>=observedRoundCap);
                string reason=expired?"time_limit":offline?"restart":ActualMatchRules!=null?"host_end_button":switchingMap?"map_change":"return_to_lobby_or_start_request";
                Debug.Log("ASHFALL ROUND END authority=offline cause="+reason+" map="+observedRoundMap+" mode="+observedRoundMode+" round="+observedRound+" epoch="+observedRoundEpoch+" elapsed="+observedRoundTime.ToString("F3",System.Globalization.CultureInfo.InvariantCulture));
            }
            observedOfflineRound=offline;
            if(!offline)return;
            observedRoundEpoch=MatchEpoch;
            observedRound=MatchRound;
            observedRoundTime=MatchClock;
            observedRoundCap=ActualMatchRules.TimeLimit;
            observedRoundMap=ActualMatchRules.MapId;
            observedRoundMode=ActualMatchRules.Mode;
        }
    }
}
#endif
