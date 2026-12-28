#if UNITY_6000_0_OR_NEWER
namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>The door for tests (the editor assembly cannot see internals).</summary>
    public static partial class PitTest { /// <summary>Driving: a test plays the headset. Dt: it plays at its own pace (0: real time).</summary>
        public static bool Driving; public static float Dt; /// <summary>As if the Quest menu were open: the others get no pose of this player.</summary>
        public static bool Masked; }
}
#endif
