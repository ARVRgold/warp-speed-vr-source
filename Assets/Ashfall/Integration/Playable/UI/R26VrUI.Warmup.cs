#if UNITY_6000_0_OR_NEWER
using UnityEngine;using Ashfall.Integration.Playable.Networking;
namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        bool warmupExploration;
        Transform warmupHud;
        public bool WarmupExploration{get{return warmupExploration;}}
        public string WarmupCaption{get{return warmupExploration?R26WarmupFeedback.HostLine:"";}}
        public bool WarmupHudVisible{get{return warmupExploration&&HudBandShown&&hudBand.WarmupShown;}}
        public string WarmupShotCaption{get{return "";}}
        public void SetWarmupExploration(bool value)
        {
            bool changed=warmupExploration!=value;warmupExploration=value;
            if(value&&Page==R23UiPage.Playing&&hud!=null&&warmupHud==null)BuildWarmupHud();
            RefreshWarmupHud();if(changed)SetLocalMatchStatus(localMatchStatus);
            if(value&&Page==R23UiPage.MatchRules&&matchStatusText!=null)matchStatusText.text=R26WarmupFeedback.HostLine+"\n"+RoomLine();
        }
        public void NotifyWarmupShot(){}
        // 0.2.0 (PLAN step 2): the warm-up line is the band's STATUS piece on paper ("WARM-UP" + the host line).
        void BuildWarmupHud(){warmupHud=hud;RefreshWarmupHud();}
        void RefreshWarmupHud()
        {
            if(hudBand!=null)hudBand.SetWarmup(warmupExploration&&Page==R23UiPage.Playing,R26WarmupFeedback.HostLine);
        }
    }
}
#endif
