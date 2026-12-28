#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable.UI
{
    // 0.2.0 (PLAN step 2): the source ghost notice is the band's DOWNED state: the band desaturates to paper and the
    // HEALTH piece reads "DOWN" / "DOWN · 3 s" / "OUT" with what happens next. Motion and item rules are unchanged.
    public sealed partial class R23VrUI
    {
        public bool IsLocalMatchGhost {get{return R24MatchLifeText.IsGhost(localMatchLife,localMatchResults);}}
        public bool GhostHudVisible {get{return IsLocalMatchGhost&&HudBandShown&&hudBand.Downed;}}
        /// <summary>The band's HEALTH piece, which carries the DOWN notice.</summary>
        public Transform GhostHudRoot {get{return hudBand==null?null:hudBand.SegmentRoot(Zine.ZineHudBand.Health);}}
        void ClearLocalMatchGhostHudReferences(){}
        void BuildLocalMatchGhostHud(){RefreshLocalMatchGhostHud();}
        void RefreshLocalMatchGhostHud()
        {
            if(hudBand==null)return;
            bool show=IsLocalMatchGhost&&Page==R23UiPage.Playing;
            hudBand.SetLife(show?localMatchLife:null,localMatchLifeRemaining);
        }
    }
}
#endif
