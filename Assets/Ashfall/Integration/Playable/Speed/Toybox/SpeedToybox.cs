#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// TOYBOX (0.3.0 spec section 12): one switch per new mechanic, on the home wall, so each one can be judged by playing
    /// with and without it. Everything ships on. Saved in PlayerPrefs; read live.
    /// </summary>
    public static class SpeedToybox
    {
        public enum Toy { Heat, Grooves, Pedals, Riffs, AirDrop, Rush, LiveWires }
        public const int Count = 7;
        public static readonly string[] Names = { "HEAT AND WARP", "GROOVES", "PEDALS", "RIFFS", "DROP IN FLYING", "LAST MINUTE", "LIVE WIRES" };
        public static readonly string[] Notes =
        {
            "Fly fast, low and close. A full meter is a WARP.",
            "Your line stays on the track as a boost line. A rival's line is faster, but fades in seconds.",
            "Power-ups on the race track. Fly through one, then pull a trigger.",
            "Pick a power after every ALL-NIGHTER wave.",
            "Come back in 3 seconds, in the air, already gliding.",
            "The final minute of a timed match: HEAT holds and kills count double.",
            "A rival's white line bites you. Yours bites them.",
        };
        static readonly string[] Keys = { "heat", "grooves", "pedals", "riffs", "airdrop", "rush", "wires" };
        static readonly bool[] on = { true, true, true, true, true, true, true };
        static bool loaded;
        public static int Revision { get; private set; }

        static void Load()
        {
            if (loaded) return;
            loaded = true;
            for (int i = 0; i < Count; i++) on[i] = PlayerPrefs.GetInt("speed.toy." + Keys[i], 1) != 0;
        }

        public static bool Get(Toy toy) { Load(); return on[(int)toy]; }
        public static void Set(Toy toy, bool value)
        {
            Load();
            if (on[(int)toy] == value) return;
            on[(int)toy] = value; Revision++;
            PlayerPrefs.SetInt("speed.toy." + Keys[(int)toy], value ? 1 : 0); PlayerPrefs.Save();
        }

#if UNITY_EDITOR
        /// <summary>Smokes: every switch at once, not saved.</summary>
        public static void TestAll(bool value) { loaded = true; for (int i = 0; i < Count; i++) on[i] = value; Revision++; }
#endif

        public static bool Heat { get { return Get(Toy.Heat); } }
        public static bool Grooves { get { return Get(Toy.Grooves); } }
        public static bool Pedals { get { return Get(Toy.Pedals); } }
        public static bool Riffs { get { return Get(Toy.Riffs); } }
        public static bool AirDrop { get { return Get(Toy.AirDrop); } }
        public static bool Rush { get { return Get(Toy.Rush); } }
        public static bool LiveWires { get { return Get(Toy.LiveWires); } }
    }

    /// <summary>STEADY or FULL SEND (spec 9.3): asked once, before the cold open. STEADY narrows the view in fast flight.</summary>
    public static class SpeedComfort
    {
        const string Key = "speed.comfort";
        static int value = -1;
        static void Load() { if (value < 0) value = PlayerPrefs.GetInt(Key, 0); }
        /// <summary>False until the question has been answered once.</summary>
        public static bool Asked { get { Load(); return value != 0; } }
        public static bool Steady { get { Load(); return value == 1; } }
#if UNITY_EDITOR
        /// <summary>Captures: ask again.</summary>
        public static void Forget() { value = -1; }
#endif
        public static void Choose(bool steady) { value = steady ? 1 : 2; PlayerPrefs.SetInt(Key, value); PlayerPrefs.Save(); }
    }
}
#endif
