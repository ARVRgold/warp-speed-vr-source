#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    public static partial class R26WeaponSkins
    {
        // These fit queries preserve the native model path for existing art consumers.
        internal static event Action<string> ImportedArtReady { add { } remove { } }

        internal static bool ExplosiveProfile(string profile) => profile == "frag" || profile == "zone" || profile == "shield";
        internal static float ActiveScaleMultiplier(string profile, bool useDefault=false) => 1f;

        internal static Vector3 HeldGripOffset(string profile, float baseScale, bool useDefault=false)
        {
            return PrimaryGripDelta(profile, baseScale, useDefault) * baseScale;
        }

        internal static Vector3 PrimaryGripDelta(string profile, float scale, bool useDefault=false)
        {
            return profile=="s85" ? new Vector3(0,-.0381f,-.0254f)/scale :
                profile=="wand" ? new Vector3(0,0,-.024f)/scale :
                profile=="ump" ? new Vector3(0,-.0254f,-.0254f)/scale :
                // gl40 on the SMAW stand-in art: shift the receiver so the SMAW grip (model units) sits on the palm, as the SMAW view does.
                profile=="gl40"&&R27WeaponArtGate.UsesStandIn(profile) ? new Vector3(R24SmawRuntime.Grip.X,R24SmawRuntime.Grip.Y,R24SmawRuntime.Grip.Z) : Vector3.zero;
        }

        internal static bool TrySupportGrip(string profile, out Ashfall.Core.Float3 grip){grip=default;return false;}
        internal static bool TryDt11Breech(out Vector4 fit){fit=default;return false;}
        internal static bool ActiveImportedWindow(string profile, out Vector3 center, out Vector2 size, bool useDefault=false)
            => ImportedWindow(null, out center, out size);
        internal static bool ImportedWindow(string skin, out Vector3 center, out Vector2 size){center=default;size=default;return false;}
        internal static bool ImportedIronLine(string profile, bool useDefault=false) => false;
    }
}
#endif
