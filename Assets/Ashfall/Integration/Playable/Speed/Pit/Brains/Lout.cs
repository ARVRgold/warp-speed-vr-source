#if UNITY_6000_0_OR_NEWER
using System.Collections;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>What a foe does that has no brain of its own yet: walks up and shoves, with whatever attack clip it has.</summary>
    internal sealed class Lout : PitBrain
    {
        string attack;
        internal override void Setup() { foreach (var c in Me.Model.Clips) if (c.Name.StartsWith("do_")) { attack = c.Name.Substring(3); break; } if (attack != null) On("do_" + attack, new PitBlow { Damage = 8f, Reach = Me.Radius + 1f, Arc = 60f }); }
        protected override IEnumerator Life() { yield return Approach(Me.Radius + 1f); yield return Claim(true); if (Turn && attack != null) yield return Strike(attack); Free(); yield return Circle(3f, Rnd(1f, 2f)); }
    }
}
#endif
