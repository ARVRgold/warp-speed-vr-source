using System;

namespace Ashfall.Integration.Playable.Speed.AllNighter
{
    public enum NightTheme { Mixed, Swarm, Flyers, Snipers, Riders, Guest, Headliner }

    /// <summary>One step of VOLUME: the problem it adds.</summary>
    public sealed class VolumeStep
    {
        public readonly int Level; public readonly string Name, Rule;
        public VolumeStep(int level, string name, string rule) { Level = level; Name = name; Rule = rule; }
    }

    /// <summary>
    /// VOLUME 1 to 11 (spec 5.2). Every step adds one problem and keeps the ones before it. Nothing here makes enemies take more
    /// bullets; it makes the night faster, meaner and shorter of breath.
    /// </summary>
    public static class NightVolume
    {
        public const int Max = 11;
        public static readonly VolumeStep[] Steps =
        {
            new VolumeStep(1, "SOUND CHECK", "The night as it comes"),
            new VolumeStep(2, "SHARP EARS", "They aim better"),
            new VolumeStep(3, "SOLD OUT", "One more of them in every wave"),
            new VolumeStep(4, "RAFTERS", "Every wave brings flyers"),
            new VolumeStep(5, "NO REFUNDS", "One life fewer"),
            new VolumeStep(6, "COLD ROOM", "HEAT drains half again as fast"),
            new VolumeStep(7, "CUT THE LIST", "Two posters to pick from, not three"),
            new VolumeStep(8, "NO SOUNDCHECK", "The next wave lands the moment you pick"),
            new VolumeStep(9, "THEY FEEL IT TOO", "They build HEAT: the longer they live, the faster they get"),
            new VolumeStep(10, "SPECIAL GUESTS", "A guest in the middle of every set"),
            new VolumeStep(11, "THIS ONE GOES TO 11", "Nobody drops health. Only riffs pay"),
        };
        public static int Clamp(int volume) { return Math.Max(1, Math.Min(Max, volume)); }
        public static VolumeStep Step(int volume) { return Steps[Clamp(volume) - 1]; }

        /// <summary>Added to the bot difficulty (0 to 1).</summary>
        public static float Aim(int v) { return v >= 2 ? .14f : 0f; }
        public static int ExtraBots(int v) { return v >= 3 ? 1 : 0; }
        public static int Flyers(int v) { return v >= 4 ? 2 : 0; }
        public static int Respawns(int v) { return v >= 5 ? 1 : 2; }
        /// <summary>Lives a room shares after everybody's first: one more for every friend.</summary>
        public static int RoomRespawns(int v, int players) { return Respawns(v) + Math.Max(0, players - 1); }
        public static float HeatDrain(int v) { return v >= 6 ? 1.5f : 1f; }
        public static int Posters(int v) { return v >= 7 ? 2 : 3; }
        public static float Breather(int v) { return v >= 8 ? .6f : 3.2f; }
        public static bool EnemyHeat(int v) { return v >= 9; }
        public static bool GuestsMidSet(int v) { return v >= 10; }
        public static bool HealthDrops(int v) { return v < 11; }
    }

    /// <summary>One wave as announced: who comes, how many in all and how many at once.</summary>
    public struct NightWave
    {
        public int Number, Total, AtOnce; public NightTheme Theme; public string Guest, Title, Line, Voice; public bool Signed;
        /// <summary>A second guest who walks on with the first (the last wave of a night in a room, or under a roof).</summary>
        public string Also;
        public int Guests { get { return Guest == null ? 0 : Also == null ? 1 : 2; } }
        /// <summary>The guest in the body of the n-th enemy (0 first), or null.</summary>
        public string GuestAt(int index) { return index == 0 ? Guest : index == 1 ? Also : null; }
        /// <summary>Set 1 to 3 (then 4 and up while you keep playing) and the place in the set, 1 to 4.</summary>
        public int Set { get { return (Number - 1) / NightPlan.WavesPerSet + 1; } }
        public int InSet { get { return (Number - 1) % NightPlan.WavesPerSet + 1; } }
    }

    public enum NightRole { Regular, Rusher, Flyer, Sniper, Rider, Guest }

    /// <summary>
    /// A night on paper: twelve waves in three sets, about 15 minutes. Waves 4 and 8 bring a guest, wave 12 the headliner (indoors: two guests at once), and after
    /// that it goes on for as long as you do. The seed decides themes and guests. Unity-free, so it can be checked and simulated.
    /// </summary>
    public class NightPlan
    {
        public const int WavesPerSet = 4, Waves = 12, AtOnceMax = 6, SwarmAtOnce = 8, CrowdMax = 9, PlayersMax = 8;
        static readonly string[] Guests = { "riot", "splitlip", "vandal" };
        static readonly NightTheme[] Themes = { NightTheme.Swarm, NightTheme.Flyers, NightTheme.Snipers, NightTheme.Riders };

        public readonly int Seed, Volume;
        /// <summary>No hoverbikes indoors: the riders theme needs room.</summary>
        public readonly bool Indoors;
        /// <summary>Guests in the middle of a night are the short version of a boss; a gig has the whole one.</summary>
        public virtual bool GuestsAreShort { get { return true; } }
        /// <summary>RUNAWAYS: whoever comes on a bike only wants to get away.</summary>
        public virtual bool Runaways { get { return false; } }
        /// <summary>Seconds between the last one down and the next wave.</summary>
        public virtual float Breather { get { return NightVolume.Breather(Volume); } }
        /// <summary>In a room: everybody fights the same night, so only guests everybody can fight walk on, and more of the rest.</summary>
        public readonly bool Room; public readonly int Players;
        public NightPlan(int seed, int volume, bool indoors = false, bool room = false, int players = 1) { Seed = seed; Volume = NightVolume.Clamp(volume); Indoors = indoors; Room = room; Players = Math.Max(1, Math.Min(PlayersMax, players)); }
        /// <summary>The short version of a boss, or the whole one: a guest who closes a night alone gives all of it.</summary>
        public bool ShortGuest(NightWave w) { return GuestsAreShort && !(Room && w.Theme == NightTheme.Headliner && w.Also == null); }

        static int Hash(int a, int b, int c) { unchecked { uint h = 2166136261; foreach (int v in new[] { a, b, c }) { h ^= (uint)v; h *= 16777619; h ^= h >> 15; h *= 2246822519; } return (int)((h ^ h >> 13) & 0x7fffffff); } }

        /// <summary>The theme of a wave: the first one is always a mixed bill, no theme twice in a row, all four inside eight waves.</summary>
        public NightTheme ThemeOf(int wave)
        {
            if (wave <= 1) return NightTheme.Mixed;
            int inSet = (wave - 1) % WavesPerSet + 1, set = (wave - 1) / WavesPerSet;
            if (inSet == WavesPerSet) return set == 2 ? NightTheme.Headliner : NightTheme.Guest;
            // Two sets share one shuffled round of the four themes; the odd slots are mixed bills.
            int slot = set * 3 + inSet - 1;
            var theme = Order(slot / 5)[slot % 5];
            return Indoors && theme == NightTheme.Riders ? NightTheme.Swarm : theme;
        }

        NightTheme[] Order(int round)
        {
            var order = new NightTheme[5]; for (int i = 0; i < 4; i++) order[i] = Themes[i]; order[4] = NightTheme.Mixed;
            for (int i = 4; i > 0; i--) { int j = Hash(Seed, round, i) % (i + 1); var t = order[i]; order[i] = order[j]; order[j] = t; }
            // Slot 0 of round 0 is wave 1, which is mixed anyway: give its theme to where the mixed bill was.
            if (round == 0) { for (int i = 1; i < 5; i++) if (order[i] == NightTheme.Mixed) { order[i] = order[0]; order[0] = NightTheme.Mixed; } }
            // Never open a round with the theme that closed the last one.
            else if (order[0] == Order(round - 1)[4]) { var t = order[0]; order[0] = order[2]; order[2] = t; }
            return order;
        }

        /// <summary>Who the guest of a guest wave is. Two guests in a row are never the same.</summary>
        public string GuestOf(int wave)
        {
            int set = (wave - 1) / WavesPerSet, first = Hash(Seed, 77, 0) % Guests.Length;
            // The writer on the roofs and the headliner are solo acts; a hoverbike needs open floor.
            if (Room) return Indoors || (first + set + (GuestInMiddle(wave) ? 1 : 0)) % 2 == 1 ? "splitlip" : "riot";
            // RIOT's bike never finds you between walls: the two who come on foot take turns indoors.
            if (Indoors) return Guests[1 + (first + (NightVolume.GuestsMidSet(Volume) ? set * 2 + (GuestInMiddle(wave) ? 0 : 1) : set)) % 2];
            return Guests[(first + set + (GuestInMiddle(wave) ? 1 : 0)) % Guests.Length];
        }
        bool GuestInMiddle(int wave) { return NightVolume.GuestsMidSet(Volume) && wave > 1 && (wave - 1) % WavesPerSet == 1; }

        public virtual NightWave Wave(int wave)
        {
            wave = Math.Max(1, wave);
            var w = new NightWave { Number = wave, Theme = ThemeOf(wave) };
            // 3, 4, 5, 6, 7 ... in all, never more than AtOnce of them alive together.
            float size = 3f + (wave - 1) * .85f + NightVolume.ExtraBots(Volume);
            w.AtOnce = AtOnceMax;
            switch (w.Theme)
            {
                case NightTheme.Swarm: size = size * 1.7f + 1f; w.AtOnce = SwarmAtOnce; w.Title = "SWARM"; w.Line = "BLADES ONLY. LOTS OF THEM."; w.Voice = "mc_wave_swarm"; break;
                case NightTheme.Flyers: w.Title = "FLYERS"; w.Line = "LOOK UP."; w.Voice = "mc_wave_flyers"; break;
                case NightTheme.Snipers: size = size * .6f + 1f; w.AtOnce = 5; w.Title = "SNIPERS"; w.Line = "KEEP MOVING. RUN THEM DOWN."; w.Voice = "mc_wave_snipers"; break;
                case NightTheme.Riders: size = size * .5f + 1f; w.AtOnce = 4; w.Title = "RIDERS"; w.Line = "HOVERBIKES. THEY COME IN STRAIGHT."; w.Voice = "mc_wave_riders"; break;
                case NightTheme.Guest: size = size * .45f; w.AtOnce = 4; w.Title = "SPECIAL GUEST"; w.Voice = "mc_wave_guest"; w.Guest = GuestOf(wave); w.Signed = true; break;
                case NightTheme.Headliner:
                    size = 3f; w.AtOnce = 3; w.Title = "THE HEADLINER"; w.Voice = "mc_wave_guest"; w.Guest = "headliner"; w.Signed = true;
                    if (Room) { w.Guest = Indoors ? "splitlip" : "riot"; w.Also = Indoors ? null : "splitlip"; w.Title = Indoors ? "THE LAST SONG" : "DOUBLE BILL"; if (w.Also != null) w.AtOnce = 4; }
                    // Three songs in the sky are no use to somebody under a roof: indoors the two who come on foot close the night together.
                    else if (Indoors) { size = 2f; w.Guest = GuestOf(wave); w.Also = w.Guest == "splitlip" ? "vandal" : "splitlip"; w.Title = "DOUBLE BILL"; } break;
                default: w.Title = "MIXED BILL"; w.Line = "A BIT OF EVERYTHING."; w.Voice = "mc_wave_mixed"; break;
            }
            if (w.Guest == null && GuestInMiddle(wave)) { w.Guest = GuestOf(wave); w.Signed = true; }
            // A friend is half a wave more, and one more of them on the floor.
            if (Players > 1) { size *= 1f + .45f * (Players - 1); w.AtOnce = Math.Min(CrowdMax, w.AtOnce + Players - 1); }
            w.Total = Math.Max(2, (int)Math.Round(size)) + w.Guests;
            w.AtOnce = Math.Min(w.AtOnce, w.Total);
            if (w.Guest != null) w.Line = w.Also != null ? GuestName(w.Guest) + " AND " + GuestName(w.Also) : GuestName(w.Guest) + (w.Theme == NightTheme.Headliner ? Room ? ", ALL FOUR SONGS" : "" : " SITS IN");
            return w;
        }

        public static string GuestName(string id) { return id == "riot" ? "RIOT" : id == "splitlip" ? "SPLITLIP" : id == "vandal" ? "VANDAL" : "THE HEADLINER"; }

        /// <summary>What the n-th enemy of a wave is (0 first). A guest always walks on first.</summary>
        public virtual NightRole Role(NightWave w, int index)
        {
            if (index < w.Guests) return NightRole.Guest; index -= w.Guests;
            if (index < NightVolume.Flyers(Volume) && w.Theme != NightTheme.Flyers && w.Theme != NightTheme.Headliner) return NightRole.Flyer;
            switch (w.Theme)
            {
                case NightTheme.Swarm: return NightRole.Rusher;
                case NightTheme.Flyers: return index % 5 == 4 ? NightRole.Regular : NightRole.Flyer;
                case NightTheme.Snipers: return index % 3 == 2 ? NightRole.Regular : NightRole.Sniper;
                case NightTheme.Riders: return NightRole.Rider;
                case NightTheme.Mixed:
                    if (w.Number == 1) return NightRole.Regular;
                    int r = Hash(Seed, w.Number, index) % 10;
                    return r < 4 ? NightRole.Regular : r < 6 ? NightRole.Flyer : r < 8 ? NightRole.Rusher : r == 8 || Indoors ? NightRole.Sniper : NightRole.Rider;
                default: return Hash(Seed, w.Number, index) % 3 == 0 ? NightRole.Flyer : NightRole.Regular;
            }
        }

        static readonly string[] Guns = { "ump", "mk18", "akm", "mp9", "p90" };
        /// <summary>The gun in the hand of the n-th enemy.</summary>
        public virtual string Gun(NightRole role, int wave, int index)
        {
            int h = Hash(Seed, wave * 31 + 5, index);
            return role == NightRole.Rusher ? (h % 4 == 0 ? "excalibur" : h % 5 == 1 && wave > 2 ? "axe" : "katana") : role == NightRole.Sniper ? "spr" : role == NightRole.Rider ? "mp9" : role == NightRole.Flyer ? (h % 2 == 0 ? "ump" : "p90") : Guns[h % Guns.Length];
        }

        /// <summary>Added to bot difficulty: the night leans on you a little more each wave.</summary>
        public virtual float Difficulty(int wave) { return Math.Min(.42f, Math.Max(0, wave - 1) * .032f) + NightVolume.Aim(Volume); }
    }
}
