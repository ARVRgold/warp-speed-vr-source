#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using Ashfall.Integration.Playable.WorldScores;
namespace Ashfall.Integration.Playable.UI
{
    // 0.2.0 (PLAN step 2): the compact score and timer and the Five Levels counter live in the STATUS piece of the
    // CUT & PASTE band (UI/Zine/ZineHudBand.cs). The R6 score row geometry is retired; the state and the read-back
    // properties stay so callers and smoke tests keep one API. The old TextMesh fields stay null.
    public sealed partial class R23VrUI
    {
        R24CompactMatchHudState compactMatchState;
        Transform compactMatchHud;
        TextMesh compactClockText,compactPersonalText;
        Label compactClockLabel;
        int displayedLevel;
        public string FiveLevelsCounter{get{return HudBandShown&&displayedLevel>0?"LEVEL "+displayedLevel+" / 5":"";}}
        public void SetFiveLevelsCounter(int level)
        {
            if(level==0||Page!=R23UiPage.Playing)level=0;
            displayedLevel=level;if(hudBand!=null)hudBand.SetLevel(level);
        }
        public bool CompactMatchHudVisible {get{return HudBandShown&&compactMatchState!=null&&compactMatchState.Visible&&hudBand.StatusVisible;}}
        /// <summary>The band's STATUS piece (score, clock, K/D).</summary>
        public Transform CompactMatchHudRoot {get{return hudBand==null?null:hudBand.SegmentRoot(Zine.ZineHudBand.Status);}}
        public string CompactMatchClock {get{return compactMatchState==null?"":compactMatchState.Clock;}}
        public string CompactOwnScore {get{return compactMatchState==null?"":compactMatchState.Left;}}
        public string CompactOtherScore {get{return compactMatchState==null?"":compactMatchState.Right;}}
        public string CompactPersonalScore {get{return compactMatchState==null?"":compactMatchState.Personal;}}
        public void SetCompactMatchState(R24WorldScoreState state,string ownActor,int ownTeam)
        {survivalResultsState=state;RefreshSurvivalResults();compactMatchState=new R24CompactMatchHudState(state,ownActor,ownTeam);RefreshCompactMatchHud();}
        void ClearCompactMatchHudReferences()
        {compactMatchHud=null;compactClockText=compactPersonalText=null;compactClockLabel=null;ClearRoundFeedbackVisuals();ClearWavesHudReferences();}
        void BuildCompactMatchHud(){RefreshCompactMatchHud();}
        void PositionCompactMatchHud(){}
        void RefreshCompactMatchHud()
        {
            if(hudBand==null)return;bool show=compactMatchState!=null&&compactMatchState.Visible&&Page==R23UiPage.Playing;
            hudBand.SetMatch(show?compactMatchState:null);
        }
    }
}
#endif
