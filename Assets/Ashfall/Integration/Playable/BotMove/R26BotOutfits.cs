using System;
using System.Collections.Generic;

namespace Ashfall.Integration.Playable.BotMove
{
    // 1.0.5 OUTFITUI: deterministic, non-retired, disjoint-per-team bot outfit pools.
    // Pure C# without Unity types so CPU checks can cover it.
    public static class R26BotOutfits
    {
        // Bots may wear every outfit below StyleCount that sits in a family. 31 to 34 are the four bosses:
        // only the boss itself and players who beat it wear those, so no family has them.
        public const int StyleCount = 39, FirstBossStyle = 31;

        // Mascots by the temperature of their inks. Families alternate warm, cool: with two sides, side 0 (orange)
        // draws from the warm ones and side 1 (blue) from the cool ones, so a glance at the colors tells the sides apart.
        public static readonly int[][] RobotFamilies =
        {
            new[] { 25, 0, 2, 3 },    // bat, match, letter, rooster
            new[] { 24, 9, 6, 13 },   // iguana, flytrap, dragon, anglerfish
            new[] { 30, 1, 16, 22, 37 },  // bull, furnace, bulldog, volcano, lost property
            new[] { 28, 7, 11, 18, 36 },  // shark, sparrow, yeti, storm, sous shark
            new[] { 12, 5, 21, 29, 35 },  // sun, wasp, owl, hare, roadie
            new[] { 26, 4, 15, 19, 38 },  // ghost, eye, moth, raccoon, encore widow
            new[] { 27, 14, 17, 23 }, // bomb, joker, heart, paper wolf
            new[] { 10, 8, 20 }       // robot, candle skull, koi
        };

        // The ones you do not want running at you in the dark.
        public static readonly int[] ZombieOutfits = { 22, 8, 11, 25, 3, 9, 23, 13, 29, 4, 6, 38 };

        // The five you race wear in a fight what they wear on their craft: heart, storm, flytrap, bulldog, raccoon.
        public static readonly int[] BandOutfits = { 17, 18, 9, 16, 19 };
        static readonly Func<int, bool> notBand = id => Array.IndexOf(BandOutfits, id) < 0;

        /// <summary>One of the band in its own outfit, if its colors fit the side it is on; everybody else from what is left.</summary>
        public static int PickNamed(int seed, int botIndex, int team, int teamCount)
        {
            if (botIndex >= 0 && botIndex < BandOutfits.Length)
            {
                int family = 0; while (Array.IndexOf(RobotFamilies[family], BandOutfits[botIndex]) < 0) family++;
                if (teamCount < 2 || team < 0 || teamCount == 2 && family % 2 == team % 2) return BandOutfits[botIndex];
            }
            return PickStyle(seed, botIndex, team, teamCount, false, notBand);
        }

        public static int DeterministicStringHash(string text)
        {
            if (string.IsNullOrEmpty(text)) return 0;
            unchecked
            {
                uint hash = 2166136261u;
                for (int i = 0; i < text.Length; i++)
                {
                    hash ^= text[i];
                    hash *= 16777619u;
                }
                return (int)hash;
            }
        }

        public static int PickStyle(int seed, int botIndex, int team, int teamCount, bool zombie, Func<int, bool> isAvailable = null)
        {
            if (zombie) return PickFromFlat(seed, botIndex, team, teamCount, ZombieOutfits, isAvailable);
            return PickFromFamilies(seed, botIndex, team, teamCount, RobotFamilies, isAvailable);
        }

        static int PickFromFamilies(int seed, int botIndex, int team, int teamCount, int[][] families, Func<int, bool> isAvailable)
        {
            uint state = NextState((uint)seed ^ 0x9e3779b9u);
            var order = new int[families.Length];
            for (int i = 0; i < order.Length; i++) order[i] = i;
            Shuffle(order, ref state);

            bool teamMode = teamCount >= 2 && team >= 0;
            int myTeam = teamMode ? PositiveMod(team, teamCount) : -1;

            var chosenFamilies = new List<List<int>>(families.Length);
            for (int slot = 0; slot < order.Length; slot++)
            {
                if (teamMode && (teamCount == 2 ? order[slot] % 2 : slot % teamCount) != myTeam) continue;
                var src = families[order[slot]];
                var members = new List<int>(src.Length);
                for (int j = 0; j < src.Length; j++)
                {
                    int id = src[j];
                    if (id >= 0 && id < StyleCount && (isAvailable == null || isAvailable(id)))
                        members.Add(id);
                }
                if (members.Count > 0)
                {
                    uint famState = NextState((uint)seed ^ (uint)(order[slot] * 2654435761u));
                    Shuffle(members, ref famState);
                    chosenFamilies.Add(members);
                }
            }

            if (chosenFamilies.Count == 0 && teamMode)
                return PickFromFamilies(seed, botIndex, -1, 0, families, isAvailable);

            // Interleave one from each assigned family for visual variety within the team's disjoint pool.
            var pool = new List<int>(32);
            int maxLen = 0;
            for (int f = 0; f < chosenFamilies.Count; f++)
                if (chosenFamilies[f].Count > maxLen) maxLen = chosenFamilies[f].Count;
            for (int round = 0; round < maxLen; round++)
                for (int f = 0; f < chosenFamilies.Count; f++)
                    if (round < chosenFamilies[f].Count)
                        pool.Add(chosenFamilies[f][round]);

            if (pool.Count == 0) return 0;
            return pool[PositiveMod(botIndex, pool.Count)];
        }

        static int PickFromFlat(int seed, int botIndex, int team, int teamCount, int[] source, Func<int, bool> isAvailable)
        {
            var valid = new List<int>(source.Length);
            for (int i = 0; i < source.Length; i++)
            {
                int id = source[i];
                if (id >= 0 && id < StyleCount && (isAvailable == null || isAvailable(id)))
                    valid.Add(id);
            }
            if (valid.Count == 0) return 0;

            uint state = NextState((uint)seed ^ 0x85ebca6bu);
            Shuffle(valid, ref state);

            if (teamCount >= 2 && team >= 0)
            {
                int myTeam = PositiveMod(team, teamCount);
                var slice = new List<int>(valid.Count);
                for (int i = 0; i < valid.Count; i++)
                    if ((i % teamCount) == myTeam) slice.Add(valid[i]);
                if (slice.Count > 0) return slice[PositiveMod(botIndex, slice.Count)];
            }
            return valid[PositiveMod(botIndex, valid.Count)];
        }

        static uint NextState(uint x)
        {
            unchecked
            {
                x += 0x9e3779b9u;
                x = (x ^ (x >> 16)) * 0x85ebca6bu;
                x = (x ^ (x >> 13)) * 0xc2b2ae35u;
                return x ^ (x >> 16);
            }
        }

        static void Shuffle(int[] arr, ref uint state)
        {
            for (int i = arr.Length - 1; i > 0; i--)
            {
                state = NextState(state);
                int j = (int)(state % (uint)(i + 1));
                int tmp = arr[i]; arr[i] = arr[j]; arr[j] = tmp;
            }
        }

        static void Shuffle(List<int> list, ref uint state)
        {
            for (int i = list.Count - 1; i > 0; i--)
            {
                state = NextState(state);
                int j = (int)(state % (uint)(i + 1));
                int tmp = list[i]; list[i] = list[j]; list[j] = tmp;
            }
        }

        static int PositiveMod(int value, int modulo)
        {
            int r = value % modulo;
            return r < 0 ? r + modulo : r;
        }
    }
}
