#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.SkyRoads
{
    public readonly struct SpeedTrailStyle
    {
        public readonly Color Primary;
        public readonly Color Accent;
        public readonly int PatternId;

        public SpeedTrailStyle(Color primary, Color accent, int patternId)
        {
            Primary = primary;
            Accent = accent;
            PatternId = Mathf.Clamp(patternId, 0, SpeedTrailStyles.PatternCount - 1);
        }
    }

    /// <summary>
    /// Team palettes and individual flying trail markers ("patterns") for SPEED sky roadways.
    /// Every team gets a distinct high-visibility color identity, and both the local player
    /// and individual bots can carry distinct trail patterns/palettes.
    /// </summary>
    public static class SpeedTrailStyles
    {
        public const int PatternCount = 8;
        public const int PaletteCount = 8;

        public static readonly string[] PatternNames =
        {
            "CHEVRON",
            "PLASMA WAVE",
            "HAZARD",
            "CHECKER",
            "CIRCUIT",
            "FLAME PULSE",
            "GLITCH BARS",
            "OVERDRIVE",
        };

        public static readonly string[] ColorNames =
        {
            "TEAM COLOR",
            "VOLT / CRIMSON",
            "CYAN / COBALT",
            "SOLAR / FLAME",
            "VIOLET / MAGENTA",
            "ACID / TEAL",
            "ROSE / GOLD",
            "ICE / SKY",
            "LIME / INDIGO",
            "GOLD ROAD", // level 30: nobody's team color
        };
        /// <summary>The trail color of the last level.</summary>
        public const int GoldRoad = 9;
        static readonly (Color Primary, Color Accent) GoldPalette = (new Color(1.000f, 0.720f, 0.090f), new Color(1.000f, 0.960f, 0.760f));
        // In BOOTLEG a gold road means one thing: that is where the tape went.
        static (Color Primary, Color Accent) Pair(int colorChoice, int team)
        {
            if (colorChoice == GoldRoad) { if (SpeedBootleg.Active == null) return GoldPalette; colorChoice = 0; }
            return TeamPalettes[colorChoice > 0 ? (colorChoice - 1) % PaletteCount : NormalizeTeam(team, 0)];
        }

        static readonly (Color Primary, Color Accent)[] TeamPalettes =
        {
            (new Color(0.784f, 1.000f, 0.000f), new Color(1.000f, 0.118f, 0.337f)), // 0: Volt / Crimson
            (new Color(0.000f, 0.941f, 1.000f), new Color(0.161f, 0.384f, 1.000f)), // 1: Electric Cyan / Cobalt
            (new Color(1.000f, 0.839f, 0.000f), new Color(1.000f, 0.333f, 0.000f)), // 2: Solar Amber / Flame
            (new Color(0.780f, 0.490f, 1.000f), new Color(1.000f, 0.000f, 0.600f)), // 3: Neon Violet / Magenta
            (new Color(0.000f, 1.000f, 0.533f), new Color(0.000f, 0.784f, 0.627f)), // 4: Acid Emerald / Teal
            (new Color(1.000f, 0.180f, 0.576f), new Color(1.000f, 0.820f, 0.400f)), // 5: Hot Rose / Gold
            (new Color(0.910f, 0.969f, 1.000f), new Color(0.298f, 0.788f, 0.941f)), // 6: Ice White / Sky
            (new Color(0.620f, 0.941f, 0.102f), new Color(0.447f, 0.035f, 0.718f)), // 7: Toxic Lime / Indigo
        };

        const string KeyPattern = "speed.trail.pattern";
        const string KeyColor = "speed.trail.color"; // 0 = Team Color, 1..8 = Palette index + 1, 9 = GOLD ROAD

        static bool loaded;
        static int localPattern = 0;
        static int localColorChoice = 0;

        public static int LocalPattern { get { Load(); return localPattern; } }
        public static int LocalColorChoice { get { Load(); return localColorChoice; } }
        public static string LocalPatternLabel => PatternNames[LocalPattern];
        public static string LocalColorLabel => ColorNames[LocalColorChoice];

#if UNITY_EDITOR
        /// <summary>For tests: wear this color without saving it.</summary>
        public static void TestColor(int choice) { Load(); localColorChoice = Mathf.Clamp(choice, 0, ColorNames.Length - 1); }
#endif

        public static void CycleLocalPattern(int dir = 1)
        {
            Load();
            localPattern = (localPattern + (dir < 0 ? -1 : 1) + PatternCount) % PatternCount;
            Save();
        }

        public static void CycleLocalColor(int dir = 1)
        {
            Load();
            localColorChoice = (localColorChoice + (dir < 0 ? -1 : 1) + ColorNames.Length) % ColorNames.Length;
            Save();
        }

        public static void SetLocalPattern(int index) { Load(); localPattern = Mathf.Clamp(index, 0, PatternCount - 1); Save(); }
        public static void SetLocalColor(int choice) { Load(); localColorChoice = Mathf.Clamp(choice, 0, ColorNames.Length - 1); Save(); }

        public static SpeedTrailStyle ResolveLocalPlayer(int team)
        {
            Load();
            var pair = Pair(localColorChoice, team);
            return new SpeedTrailStyle(pair.Primary, pair.Accent, localPattern);
        }

        /// <summary>Somebody else's road: their own color and pattern, or their team's color (choice 0).</summary>
        public static SpeedTrailStyle Resolve(int team, int colorChoice, int pattern)
        {
            var pair = Pair(colorChoice, team);
            return new SpeedTrailStyle(pair.Primary, pair.Accent, pattern);
        }

        public static SpeedTrailStyle ResolveBot(int botIndex, int team, int personalPattern)
        {
            // Team modes: distinct team palette + subtle per-bot accent shift + individual pattern!
            // FFA (team < 0): every bot gets its own distinct palette + pattern.
            int paletteIdx = team >= 0 ? NormalizeTeam(team, 0) : Math.Abs(botIndex + 1) % PaletteCount;
            var pair = TeamPalettes[paletteIdx];
            Color primary = pair.Primary;
            Color accent = pair.Accent;
            if (team >= 0)
            {
                // Slight individual tint variation so teammates share team identity while remaining distinguishable.
                float shift = ((botIndex % 4) - 1.5f) * 0.08f;
                accent = new Color(
                    Mathf.Clamp01(accent.r + shift),
                    Mathf.Clamp01(accent.g - shift * 0.6f),
                    Mathf.Clamp01(accent.b + shift * 0.8f),
                    1f);
            }
            int pattern = personalPattern >= 0 ? personalPattern % PatternCount : Math.Abs(botIndex * 3 + Math.Max(0, team)) % PatternCount;
            return new SpeedTrailStyle(primary, accent, pattern);
        }

        static int NormalizeTeam(int team, int fallback) =>
            team >= 0 ? (team % PaletteCount) : fallback;

        static void Load()
        {
            if (loaded) return;
            loaded = true;
            try
            {
                localPattern = Mathf.Clamp(PlayerPrefs.GetInt(KeyPattern, 0), 0, PatternCount - 1);
                localColorChoice = Mathf.Clamp(PlayerPrefs.GetInt(KeyColor, 0), 0, ColorNames.Length - 1);
            }
            catch (Exception)
            {
                localPattern = 0;
                localColorChoice = 0;
            }
        }

        static void Save()
        {
            try
            {
                PlayerPrefs.SetInt(KeyPattern, localPattern);
                PlayerPrefs.SetInt(KeyColor, localColorChoice);
                PlayerPrefs.Save();
            }
            catch (Exception) { }
        }
    }
}
#endif
