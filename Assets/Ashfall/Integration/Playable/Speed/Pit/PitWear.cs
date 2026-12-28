#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// The stickers somebody wears tonight (THE AFTERPARTY): lasting powers, each up to three times. They count on the machine that owns the body, for its own hits and its own skin;
    /// what others must see goes through the script. A body without stickers (every other floor) has none of this: PitBody.Wear is null there.
    /// </summary>
    internal sealed class PitWear
    {
        internal const int Spikes = 0, Louder = 1, Encore = 2, DoubleTime = 3, DeepPockets = 4, HotHands = 5, ThickSkin = 6, SecondSoda = 7, Sharp = 8, Tight = 9, Lucky = 10, CrowdPleaser = 11, Kinds = 12;
        internal const string Front = "sticker_", Gift = "gift_"; /// <summary>Names of their props: sticker_spikes ...</summary>
        internal static readonly string[] Ids = { "spikes", "louder", "encore", "doubletime", "deeppockets", "hothands", "thickskin", "secondsoda", "sharp", "tight", "lucky", "crowdpleaser" };
        internal static readonly string[] Titles = { "SPIKES", "LOUDER", "ENCORE", "DOUBLE TIME", "DEEP POCKETS", "HOT HANDS", "THICK SKIN", "SECOND SODA", "SHARP", "TIGHT", "LUCKY", "CROWD PLEASER" };
        internal static readonly string[] Lines = { "WHO BITES YOU GETS HURT", "EVERY EIGHTH HIT IS A SHOCKWAVE", "ONCE A WAVE YOU GET UP AGAIN", "YOU WALK FASTER", "AMMO BOXES HOLD TWICE AS MUCH", "YOUR FISTS BURN", "EVERYTHING HURTS LESS", "EVERY SODA IS TWO", "BLADES AND CLUBS HIT HARDER", "GUNS HIT HARDER", "ONE MORE GIFT AT THE BAR", "EVERY FIFTH KILL DROPS A SODA" };
        readonly PitBody me; readonly int[] worn = new int[Kinds]; int hits, kills; bool ringing, risen; internal int Encores, Rings; internal Action<int, int> Got;
        internal PitWear(PitBody me) { this.me = me; }

        internal static int Of(string what) { return what != null && what.StartsWith(Front, StringComparison.Ordinal) ? Array.IndexOf(Ids, what.Substring(Front.Length)) : -1; }
        internal static string Plain(string what) { return what.StartsWith(Gift, StringComparison.Ordinal) ? what.Substring(Gift.Length) : what; }
        internal static int Most(int kind) { return kind == Lucky ? 2 : 3; }
        internal int this[int kind] { get { return worn[kind]; } }
        internal int Count { get { int n = 0; foreach (int w in worn) n += w; return n; } }
        internal bool Full(int kind) { return worn[kind] >= Most(kind); }
        /// <summary>For PitItems: a sticker goes on the body that wears stickers, a gift from the bar is the plain thing without its bow. false: no use for it.</summary>
        internal static bool Take(PitBody b, string what, PitItem item)
        {
            int kind = Of(what); if (kind < 0) return b.Take(Plain(what), item); return b.Wear != null && b.Wear.Put(kind);
        }
        internal bool Put(int kind) { if (Full(kind)) return false; worn[kind]++; Got?.Invoke(kind, worn[kind]); return true; }
        internal void NewWave() { risen = false; }

        // ---- on your own body
        internal float Pace { get { int n = worn[DoubleTime]; return n == 0 ? 1f : n == 1 ? 1.15f : n == 2 ? 1.26f : 1.34f; } }
        internal float Skin { get { int n = worn[ThickSkin]; return n == 0 ? 1f : n == 1 ? .84f : n == 2 ? .72f : .63f; } }
        internal float Boxes { get { return 1f + worn[DeepPockets]; } }
        /// <summary>Three seconds on the floor, then up again, once in every wave.</summary>
        internal bool CanRise { get { return worn[Encore] > 0 && !risen; } }
        internal float RiseAgain() { risen = true; Encores++; return 25f + 25f * worn[Encore]; }
        /// <summary>What a soda gives now: the part that does not fit goes into the armor.</summary>
        internal float Soda { get { return 35f * (1 + worn[SecondSoda]); } }

        // ---- on them
        internal float Deal(float damage, PitPain pain)
        {
            if (ringing) return damage; if (me.Bare) return damage * (1f + .6f * worn[HotHands]); if (pain == PitPain.Bash || pain == PitPain.Cut) return damage * (1f + .25f * worn[Sharp]); return pain == PitPain.Shot ? damage * (1f + .15f * worn[Tight]) : damage;
        }
        internal void Landed(PitFoe f, Vector3 at)
        {
            if (ringing) return; if (me.Bare && worn[HotHands] > 0) f.Burn(3f * worn[HotHands], 1.6f); int n = worn[Louder]; if (n == 0 || ++hits < 10 - 2 * n) return; hits = 0; Rings++; var run = me.Run; ringing = true;
            try { foreach (var o in run.Foes.ToArray()) { if (!o.Targetable) continue; var d = o.Middle - me.Chest; float far = PitNav.Flat(d).magnitude - o.Radius; if (far > 3f + .4f * n || Mathf.Abs(d.y) > 2.4f) continue; bool small = o.Model.Size < 1.45f; run.Strike(o, -1, small ? 14f : 8f, o.Middle, (PitNav.Flat(d).normalized + Vector3.up * .35f).normalized, me, small ? 10f : 3f, PitPain.Noise, small ? 1f : .2f); } } finally { ringing = false; }
            if (run.Quiet) return; var ink = new Color(1f, .85f, .2f); run.Fx.Flat(PitBit.Ring, me.Feet, .6f, 7f + n, .35f, ink); run.Fx.Flat(PitBit.Ring, me.Feet, .3f, 5f + n, .28f, Color.white); run.Fx.Burst(PitBit.Note, me.Chest, 6, 4f, .16f, .7f, ink, 1f); run.Sound.Play("amp_wake", me.Chest, .7f);
        }
        /// <summary>Something bit, hit or bumped this body.</summary>
        internal void Bitten(PitFoe f)
        {
            int n = worn[Spikes]; if (n == 0 || f == null || f.Dead) return; ringing = true; try { var d = PitNav.Flat(f.Middle - me.Chest).normalized; me.Run.Strike(f, -1, 24f * n, f.Middle, d, me, f.Model.Size < 1.4f ? 6f : 1.5f, PitPain.Cut, f.Model.Size < 1.4f ? .7f : .1f); } finally { ringing = false; }
        }
        /// <summary>One more fell to this body: is it time for a soda?</summary>
        internal bool Pleased() { int n = worn[CrowdPleaser]; if (n == 0 || ++kills < 6 - n) return false; kills = 0; return true; }
    }
}
#endif
