#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// The gliders (0.3.0 spec section 7). Each trades one strength for another; DELTA is all ones and flies exactly like
    /// 0.2.7. The last four (0.4.0) belong to the characters of THE PIT and fly like one of the first six each: a new thing
    /// to look at, not a better one. Read by the flight frame, HEAT, the jet pack and the race.
    /// </summary>
    public static class SpeedGliders
    {
        public struct Stats
        {
            public string Id, Name, Feels, Better, Worse;
            /// <summary>Turn rate, top speed, gravity gained in a dive, gravity paid in a climb.</summary>
            public float Turn, Top, Dive, Climb;
            /// <summary>Groove and slipstream pull; HEAT earned; HEAT lost per race hit; extra WARP seconds; jet fuel; speed kept after a race hit.</summary>
            public float Pull, HeatGain, HeatHit, WarpExtra, Fuel, HitKeep;
        }

        const float HitKeepStandard = .60f;
        public static readonly Stats[] All =
        {
            Make("delta", "DELTA", "The one you know", "Nothing", "Nothing"),
            With(Make("switchblade", "SWITCHBLADE", "A knife", "Turns 15% harder", "4% slower at the top"), turn: 1.15f, top: .96f),
            With(Make("sledgehammer", "SLEDGEHAMMER", "A falling safe", "Builds speed in dives. Race hits hurt less", "Slow to climb"), dive: 1.16f, climb: 1.14f, keep: .75f),
            With(Make("baton", "BATON", "A rocket on a stick", "Grooves pull 30% harder", "Slower alone"), top: .95f, pull: 1.3f),
            With(Make("amp_stack", "AMP STACK", "A wall of speakers", "HEAT builds 20% faster", "Hits cost more HEAT"), heat: 1.2f, hit: 1.5f),
            With(Make("mic_stand", "MIC STAND", "Broom with nerves", "WARP lasts longer", "15% less jet fuel"), warp: 1f, fuel: .85f),
            With(Make("flight_case", "FLIGHT CASE", "Roadie's biplane", "Builds speed in dives. Race hits hurt less", "Slow to climb"), dive: 1.16f, climb: 1.14f, keep: .75f),      // SLEDGEHAMMER
            With(Make("silver_service", "SILVER SERVICE", "Dinner takes off", "Turns 15% harder", "4% slower at the top"), turn: 1.15f, top: .96f),                             // SWITCHBLADE
            With(Make("loud_web", "LOUD WEB", "Eight loud boots", "HEAT builds 20% faster", "Hits cost more HEAT"), heat: 1.2f, hit: 1.5f),                                // AMP STACK
            With(Make("umbrella_riot", "UMBRELLA RIOT", "Six left on the bus", "Grooves pull 30% harder", "Slower alone"), top: .95f, pull: 1.3f),                              // BATON
        };

        static Stats Make(string id, string name, string feels, string better, string worse)
        {
            return new Stats { Id = id, Name = name, Feels = feels, Better = better, Worse = worse, Turn = 1f, Top = 1f, Dive = 1f, Climb = 1f, Pull = 1f, HeatGain = 1f, HeatHit = 1f, Fuel = 1f, HitKeep = HitKeepStandard };
        }
        static Stats With(Stats s, float turn = 1f, float top = 1f, float dive = 1f, float climb = 1f, float pull = 1f, float heat = 1f, float hit = 1f, float warp = 0f, float fuel = 1f, float keep = HitKeepStandard)
        {
            s.Turn = turn; s.Top = top; s.Dive = dive; s.Climb = climb; s.Pull = pull; s.HeatGain = heat; s.HeatHit = hit; s.WarpExtra = warp; s.Fuel = fuel; s.HitKeep = keep;
            return s;
        }

        public static int IndexOf(string id)
        {
            for (int i = 0; i < All.Length; i++) if (string.Equals(All[i].Id, id, System.StringComparison.OrdinalIgnoreCase)) return i;
            return 0;
        }

        const string Key = "speed.glider";
        static int current = -1;
        public static int Revision { get; private set; }
        public static int CurrentIndex
        {
            get { if (current < 0) current = IndexOf(PlayerPrefs.GetString(Key, "delta")); return current; }
        }
        public static Stats Current { get { return All[CurrentIndex]; } }
        public static void Equip(string id)
        {
            int index = IndexOf(id);
            if (index == CurrentIndex) return;
            current = index; Revision++;
            PlayerPrefs.SetString(Key, All[index].Id); PlayerPrefs.Save();
        }
        /// <summary>For smokes and the simulated pilot: flies a glider without saving it.</summary>
        public static void TestEquip(int index) { current = Mathf.Clamp(index, 0, All.Length - 1); Revision++; }
    }
}
#endif
