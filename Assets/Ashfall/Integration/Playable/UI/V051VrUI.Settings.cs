#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Diagnostics;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed.Pit;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>0.5.1: how hard THE PIT is, and how the edge of the view is drawn.</summary>
    public sealed partial class R23VrUI
    {
        /// <summary>The same four as on the card and on the pause page. While you are down there it takes effect with the next wave.</summary>
        SetRow PitHard()
        {
            var loop = GetComponentInParent<R23PlayableLoop>(); var stage = loop == null || loop.Pit == null ? null : loop.Pit.Stage; bool guest = stage != null && !PitCareer.MayChoose(stage);
            return new SetRow
            {
                Label = "PIT DIFFICULTY", Values = pitLevels, Wrap = false, Locked = guest, Get = () => stage != null ? PitCareer.ChosenLevel(stage) : ProgressionRuntime.Service.Profile.PitLevel, Probe = () => ProgressionRuntime.Service.Profile.PitLevel.ToString(),
                Set = i => { pitLevel = -1; if (stage != null) PitCareer.ChooseLevel(stage, i); else { ProgressionRuntime.Service.Profile.PitLevel = i; ProgressionRuntime.Save(); } },
                Help = guest ? "The host picks how hard it is." : stage != null ? "Counts from the next wave on.\nStars count for the easiest one you play." : "How hard THE PIT is.\nThe pause page down there has it too."
            };
        }

        static SetRow FoveationRow()
        {
            return new SetRow { Label = "FOVEATION", Values = new[] { "OFF", "AUTO", "ON" }, Wrap = false, Get = () => Foveation.Mode, Set = i => Foveation.Mode = i, Probe = () => Foveation.Mode.ToString(), Help = Foveation.Help };
        }
    }
}
#endif
