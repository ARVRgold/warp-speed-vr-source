#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Vehicles
{
    /// <summary>The gang paint of the hoverbike, the tank and the helicopter (0.3.0): the shader draws faces, teeth and stripes over the plain panels.</summary>
    internal static class SpeedRidePaint
    {
        /// <summary>What a part is painted with, in the alpha of its vertex color.</summary>
        internal static readonly Color Livery = new Color(1, 1, 1, 0), Bone = new Color(1, 1, 1, .25f), Second = new Color(1, 1, 1, .5f);

        // Main and second ink: three hoverbikes, the tank, the helicopter.
        static readonly Color[] main = { new Color(1f, .33f, .10f), new Color(.05f, .74f, .72f), new Color(.55f, .88f, .12f), new Color(1f, .20f, .52f), new Color(.45f, .20f, .92f) };
        static readonly Color[] second = { new Color(1f, .80f, .18f), new Color(1f, .20f, .56f), new Color(.48f, .20f, .90f), new Color(1f, .80f, .18f), new Color(.62f, .92f, .14f) };

        internal static Color SecondInk(int set) { return second[set]; }
        internal static Material Coat(Material m, int kind)
        {
            m.shader = Resources.Load<Shader>("SpeedRidePaint"); m.SetColor("_BaseColor", Color.white); m.SetFloat("_Kind", kind); return m;
        }
        internal static void Inks(Material m, int set) { m.SetColor("_InkA", main[set]); m.SetColor("_InkB", second[set]); }
    }
}
#endif
