#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Progression;

namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        /// <summary>
        /// QUICK MATCH offers your own last pick (0.3.0). A gig, a tape or TONIGHT loads its own map and lends it to you for that
        /// one match; back on the wall the poster must not keep offering it. Your pick is only replaced while it is still locked.
        /// Nothing is loaded here: PLAY NOW does that. A room, a host's pick and a running match are left alone.
        /// </summary>
        void OwnMapBack()
        {
            if (InRoomUi || LanMapHostOnly || MatchRulesLocked || mapSelection.Count == 0) return;
            string own = R23UiPreferences.LoadMap(), want = null;
            for (int i = 0; i < mapSelection.Count; i++) { string id = mapSelection.Option(i).Id; if (id == own) { want = own; break; } if (want == null && ProgressionRuntime.IsMapUnlocked(id)) want = id; }
            if (want == null || want == SelectedMapId || !mapSelection.Select(want)) return;
            ApplyMapHostPreset(want);
        }
    }
}
#endif
