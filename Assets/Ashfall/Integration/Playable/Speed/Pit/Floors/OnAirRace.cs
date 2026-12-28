#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    /// <summary>
    /// Two laps in the big room: what THE CIRCUIT is about, before anybody goes there. The wings are the game's own, HEAT and WARP too (switched on for this race only), the words are those of a real race: 3, 2, 1, GO!, a clock, a place.
    /// Gates count in their order; whoever misses one flies on and pays two seconds. Warm air keeps everybody at the height of the next gate, so nobody has to know how to climb. ROADIE flies ahead on a delivery drone, always at the same pace: a little slower than most.
    /// Every machine judges its own racer, the host waits for all of them.
    /// </summary>
    internal sealed partial class OnAir
    {
        const int Gates = 8, Full = 2 * Gates /* two laps */; const float Rival = 36f, GateWide = 4.2f, Missed = 2f; static readonly string[] Race = Names("race", Gates); static string Gate_(int k) { return Race[(k - 1) % Gates + 1]; }
        bool lap, dived, burned, teased; float lapClock; readonly int[] gate = new int[8], missed = new int[8]; readonly float[] lapTime = new float[8]; readonly Vector3[] chest = new Vector3[8]; Vector3[] way; float[] wayAt; const int cut = 12; float rivalDone; string clockShown; int lapped; bool raced; int places;
        /// <summary>HEAT and WARP work for the player of this machine right now (R23PlayableLoop.Speed asks).</summary>
        internal bool Heats { get { return lap && Me != null && Me.Standing && lapTime[Me.Index] <= 0f; } }

        void NoLap() { if (lap && Me != null) SpeedHeat.ClearMods(); lap = dived = burned = teased = told_ = false; lapClock = 0f; rivalDone = 0f; lapped = 0; places = 0; for (int i = 0; i < 8; i++) { gate[i] = 1; missed[i] = 0; lapTime[i] = 0f; } }

        /// <summary>Every machine: the clock starts.</summary>
        void Lap(bool on)
        {
            NoLap(); if (!on) { Remove_("rival"); return; } lap = true; foreach (var b in Run.Bodies) if (b.Index < 8) chest[b.Index] = b.Chest; Shown(); Prop drone; if (props.TryGetValue("rival", out drone)) drone.Rig?.SetBase("fly", .4f);
            // His line: from beside the deck through every gate, a little over and beside its middle, so that he is never in the way.
            var line = new List<Vector3> { Place(HasMark("rival1") ? "rival1" : "deck") }; for (int i = 1; i <= Full; i++) { var side = Quaternion.Euler(0, Yaw(Gate_(i)), 0) * Vector3.right; line.Add(Place(Gate_(i)) + side * 1.6f + Vector3.up * 1.9f); } line.Add(Place("deck") + Vector3.up * 2.6f + Vector3.left * 2.5f);
            way = new Vector3[(line.Count - 1) * cut + 1]; for (int i = 0; i < line.Count - 1; i++) { Vector3 a = line[Mathf.Max(0, i - 1)], b = line[i], c = line[i + 1], d = line[Mathf.Min(line.Count - 1, i + 2)]; for (int k = 0; k <= cut; k++) way[i * cut + k] = Curve(a, b, c, d, k / (float)cut); } wayAt = new float[way.Length]; for (int i = 1; i < way.Length; i++) wayAt[i] = wayAt[i - 1] + Vector3.Distance(way[i - 1], way[i]);
        }
        static Vector3 Curve(Vector3 a, Vector3 b, Vector3 c, Vector3 d, float t) { return .5f * (2f * b + (c - a) * t + (2f * a - 5f * b + 4f * c - d) * t * t + (3f * b - a - 3f * c + d) * t * t * t); }
        Vector3 Along(float s, out Vector3 dir) { int i = 1; while (i < way.Length - 1 && wayAt[i] < s) i++; dir = (way[i] - way[i - 1]).normalized; return Vector3.Lerp(way[i - 1], way[i], Mathf.InverseLerp(wayAt[i - 1], wayAt[i], s)); }
        void Remove_(string name) { Prop p; if (props.TryGetValue(name, out p)) { p.Rig?.Dispose(); props.Remove(name); } }

        /// <summary>Only for the player of this machine: what their visor and radio say.</summary>
        void Mine(string goal, string line = null) { if (Run.Quiet) return; if (goal != null) Performed?.Invoke("goal", 0, 0, Vector3.zero, Keys(goal)); if (line != null) Performed?.Invoke("say", 0, 0, Vector3.zero, line); }

        void Laps(float dt)
        {
            if (!lap || way == null) return; lapClock += dt; Prop p; Vector3 dir; float all = wayAt[way.Length - 1], done = Mathf.Clamp01(lapClock / Rival); if (rivalDone <= 0f && done >= 1f) { rivalDone = lapClock; if (props.TryGetValue("rival", out p) && p.Rig != null) { p.Rig.SetBase("idle", .4f); p.Rig.Play(Me != null && lapTime[Me.Index] > 0f ? "lose" : "win"); } }
            if (!Run.Quiet && props.TryGetValue("rival", out p) && p.Rig != null)
            {
                var at = Along(done * all, out dir) + Vector3.up * (.18f * Mathf.Sin(Run.Clock * 2.6f)); var flat = PitNav.Flat(dir); p.At = at; Vector3 next; Along(Mathf.Min(all, done * all + 7f), out next); float bend = Vector3.SignedAngle(flat, PitNav.Flat(next), Vector3.up); if (flat.sqrMagnitude > .001f) p.Rig.Root.SetPositionAndRotation(at, Quaternion.Slerp(p.Rig.Root.rotation, Quaternion.LookRotation(flat) * Quaternion.Euler(12f, 0f, Mathf.Clamp(-bend, -28f, 28f)), 1f - Mathf.Exp(-6f * dt)));
                if ((whirr -= dt) <= 0f) { whirr = .24f; Run.Fx.Burst(PitBit.Puff, at + Vector3.down * .4f, 1, 1.2f, .25f, .7f, new Color(1f, 1f, 1f, .4f), 0f); }
            }
            foreach (var b in Run.Bodies)
            {
                int i = b.Index; if (!b.Owned || i > 7) continue; var was = chest[i]; chest[i] = b.Chest; if (b.Standing && lapTime[i] > 0f && b is PitSelf home && !Lofty_(home)) Draft(home, dt); /* over the line, not down yet: the warm air carries them onto the deck */ if (!b.Standing || lapTime[i] > 0f || (b.Chest - was).sqrMagnitude > 144f /* set somewhere else */) continue; var you = b as PitSelf;
                for (int k = gate[i]; k <= Mathf.Min(Full, gate[i] + 4) /* the one behind them is the next lap's: turning round is no shortcut */; k++)
                {
                    if (!Through(Place(Gate_(k)), was, b.Chest)) continue; missed[i] += k - gate[i]; bool skipped = k > gate[i]; gate[i] = k + 1; if (Run.Quiet) break; var at = Place(Gate_(k)); if (you == null) break; Shown(); if (props.TryGetValue(Gate_(k), out p)) p.Rig?.Play("hit"); Run.Sound.Play("weak_ping", at, 1f); Run.Fx.Pop(PitBit.Ring, at, 2.4f, 8f, .45f, gold); Run.Fx.Burst(PitBit.Star, at, 16, 8f, .26f, .7f, gold, 2f); PitSelf.Buzz(0, .5f, .1f); PitSelf.Buzz(1, .5f, .1f);
                    if (SpeedHeat.Live) SpeedHeat.Meter.Set(SpeedHeat.Meter.Value + 26f); if (k == 1 && !dived) { dived = true; Mine("NOSE DOWN: FASTER", "r_l0_05_dive"); } else if (k == Full) Mine("LAND ON THE DECK"); else if (k == Gates) Performed?.Invoke("slam", 0, 0, Vector3.zero, "FINAL LAP|ALL EIGHT AGAIN"); else if (skipped) Mine("MISSED ONE: 2 SECONDS"); break;
                }
                if (you != null)
                {
                    bool hot = SpeedHeat.Live && SpeedHeat.Meter.Ready; if (hot && !burned) { burned = true; Mine("{warp}: WARP", "r_l0_05_warp"); } else if (burned && !told_ && SpeedHeat.Warping) { told_ = true; Debug.Log("ONAIR WARP at " + lapClock.ToString("0.0") + " s, gate " + gate[i]); Mine("THROUGH THE GOLD GATES"); }
                    if (!teased && lapClock > 13f) { teased = true; if (gate[i] <= Full && done * all > wayAt[gate[i] * cut]) Mine(null, "r_l0_05_ahead"); } if (!Lofty_(you)) Draft(you, dt);
                }
                if (gate[i] > Full && PitNav.Flat(b.Chest - Place("deck")).magnitude < 13f && b.Feet.y > Place("deck").y - 2.5f) { lapTime[i] = lapClock + Missed * missed[i]; if (you != null) { SpeedHeat.ClearMods(); PitSelf.Buzz(0, 1f, .3f); PitSelf.Buzz(1, 1f, .3f); } Request("lapped", i, new Vector3(lapTime[i], missed[i], 0f), "", b); }
            }
        }
        bool told_; float whirr; /// <summary>Which gate is the next one for the player of this machine: that one is gold, the others sleep or are done.</summary>
        void Shown() { var you = Me; if (you == null || Run.Quiet) return; Prop p; int next = gate[you.Index], now = next > Full ? Gates + 1 : (next - 1) % Gates + 1; for (int i = 1; i <= Gates; i++) if (props.TryGetValue(Race[i], out p)) p.Rig?.SetBase(i < now ? "lit" : i == now ? "next" : "idle", .2f); }
        static bool Through(Vector3 at, Vector3 a, Vector3 b) { var d = b - a; float t = d.sqrMagnitude < 1e-6f ? 0f : Mathf.Clamp01(Vector3.Dot(at - a, d) / d.sqrMagnitude); return (a + d * t - at).magnitude < GateWide; }
        /// <summary>Above the next gate nobody needs lifting.</summary>
        bool Lofty_(PitSelf you) { return you.Loop.Rig.Supported || Next(you).y - 1.2f < you.Chest.y; }
        Vector3 Next(PitBody b) { int k = gate[b.Index]; return k <= Full ? Place(Gate_(k)) : Place("deck") + Vector3.up * 2.4f; }
        /// <summary>Warm air under whoever flies towards the next gate and is too low for it: up, never forward. Speed comes from the wings alone.</summary>
        void Draft(PitSelf you, float dt)
        {
            var to = Next(you) - you.Chest; var flat = PitNav.Flat(you.Velocity); float far = PitNav.Flat(to).magnitude, pace = Mathf.Max(7f, flat.magnitude); if (flat.magnitude < 3f && far > 6f) pace = 7f; float want = Mathf.Clamp(to.y / Mathf.Max(.5f, far / pace), 2f, 15f), push = Mathf.Clamp(want - you.Velocity.y, 0f, 46f * dt); if (push < 1e-4f) return; you.Loop.Rig.PitWarm = true; SpeedModifierBus.RaiseVelocityImpulse(Vector3.up, push); if (!Run.Quiet && (int)(Run.Clock * 9f) != (int)((Run.Clock - dt) * 9f)) Run.Fx.Burst(PitBit.Puff, you.Feet + Vector3.down * 1.2f, 1, 3f, .5f, .8f, new Color(1f, .8f, .6f, .35f), -1f, Vector3.up, .1f, 2f);
        }

        // ---------------------------------------------------------------- the host tells it

        IEnumerator TheLap()
        {
            if (raced || !HasMark("race1")) yield break; Cue("quiet"); Heat(0f); string start = HasMark("grid1") ? "grid1" : "deck"; Stand("rival", "roadie_drone", Mark(HasMark("rival1") ? "rival1" : "deck"), HasMark("rival1") ? MarkYaw("rival1") : 180f); for (int i = 1; i <= Gates; i++) Stand(Race[i], "racegate", Mark(Race[i]), MarkYaw(Race[i])); Say("r_l0_05_race"); yield return 1.2f;
            var line = Mark(start); Goal("GO TO THE START LINE"); yield return Reach(start, b => PitNav.Flat(b.Feet - line).magnitude < 4.5f && Mathf.Abs(b.Feet.y - line.y) < 1.5f, "r_f4_arrows", 60f); Goal("JUMP. {wings}"); for (int n = 3; n >= 1; n--) { Slam(n.ToString()); Noise("glint", line + Vector3.up * 2f, .8f); yield return .95f; }
            raced = true; Heat(-1f); Cue("chase", true); Tell("lap", 1); Slam("GO!", "THROUGH THE GOLD GATES"); string all = ""; for (int i = 1; i <= Full; i++) all += Gate_(i) + " "; Tell("course", 1, 0, Vector3.zero, all + "deck"); float t = 0f, some = 0f; bool said = false; var deck = Mark("deck");
            while (!All(Home_)) { t += Dt; if (Some(Home_)) { some += Dt; Waits(Home_); } if (!said && t > Help) { said = true; Say("r_l0_05_gate"); } if (t > Enough || some > 30f) { Lift(); foreach (var b in Run.Bodies) if (b.Standing && !Home_(b)) Tell("lift", b.Index, Mathf.RoundToInt(MarkYaw("deck")), deck); yield return .4f; break; } yield return null; }
            bool won = places > 0 && best < Rival; bool Down_(PitBody b) { return b.Feet.y > deck.y - .8f && b.Feet.y < deck.y + 1.2f && PitNav.Flat(b.Feet - deck).magnitude < 14f; } for (t = 0f; t < 12f && !All(Down_); t += Dt) yield return null; foreach (var b in Run.Bodies) if (b.Standing && !Down_(b) && b.Feet.y < deck.y + 1.2f) Tell("lift", b.Index, Mathf.RoundToInt(MarkYaw("deck")), deck); Tell("course", 0); yield return .6f; Tell("lap", 0); for (int i = 1; i <= Gates; i++) Away(Race[i]); Cue("quiet"); Goal(""); Sting(won ? "win" : "clear"); Say(won ? "r_l0_05_won" : "r_l0_05_lost"); yield return 3f; Say("r_l0_05_circuit"); yield return 3.4f;
        }
        float best; bool Home_(PitBody b) { return (lapped & 1 << b.Index) != 0; }
        /// <summary>Host: somebody is back on the deck. Their place counts ROADIE.</summary>
        void Finish(PitBody who, float time) { if (who == null || Home_(who) || time <= 0f) return; lapped |= 1 << who.Index; best = places == 0 ? time : Mathf.Min(best, time); int place = ++places + (time > Rival ? 1 : 0); Tell("placed", who.Index, Mathf.RoundToInt(time * 100f), new Vector3(place, 0f, 0f)); }
        static readonly string[] Ordinals = { "", "1ST", "2ND", "3RD", "4TH", "5TH" };
        void Placed(int who, float time, int place) { var you = Me; if (you == null || Run.Quiet || you.Index != who) return; Debug.Log("ONAIR LAP " + time.ToString("0.00") + " s, place " + place + ", missed " + missed[who]); Run.Fx.Confetti(you.Chest + PitNav.Flat(you.Look).normalized * 3f + Vector3.up * 2f, 60, 6f); Performed?.Invoke("slam", place == 1 ? 1 : 0, 0, Vector3.zero, Ordinals[Mathf.Clamp(place, 1, 5)] + " PLACE|" + Clock_(time)); Mine("LAND ON THE DECK"); }
        static string Clock_(float s) { return ((int)s / 60) + ":" + (s % 60f).ToString("00.0", System.Globalization.CultureInfo.InvariantCulture); }

        /// <summary>The gates, the line between them, the clock on the visor.</summary>
        void DrawLap(PitFx fx, float beat)
        {
            var you = Me; if (!lap || you == null || way == null) return; int next = gate[you.Index]; bool home = lapTime[you.Index] > 0f; for (int i = next; i <= Full && !home; i++)
            {
                Vector3 at; float yaw; if (i > next + 2 || !Spot(Gate_(i), out at, out yaw) || Run.Prop("racegate") != null /* the gates show it themselves */) continue; bool first = i == next; var q = Quaternion.Euler(0, yaw, 0); float w = 3.1f * (first ? 1f + .05f * beat : 1f); var r = q * Vector3.right * w; var u = Vector3.up * w; fx.Quad(at - r - u, at - r + u, at + r + u, at + r - u, PitBit.Ring, first ? gold : Fade(sky, .5f));
                if (first) for (int k = 0; k < 3; k++) { float z = Mathf.Repeat(Run.Clock * .8f + k / 3f, 1f); var c = at + q * Vector3.forward * (z * 4f - 2f); r = q * Vector3.right * .7f; u = Vector3.up * .7f; fx.Quad(c - r - u, c - r + u, c + r + u, c + r - u, PitBit.Chevron, Fade(gold, Mathf.Sin(z * Mathf.PI))); }
            }
            if (!home) { var eye = Run.Eye + Vector3.down * .4f; var to = Next(you) - eye; float far = to.magnitude; if (far > 6f) for (int k = 0; k < 7; k++) { float f = Mathf.Repeat(Run.Clock * .8f + k / 7f, 1f); Face(fx, eye + to / far * Mathf.Lerp(2.4f, Mathf.Min(far, 22f), f), .08f + .1f * f, PitBit.Disc, Fade(gold, .85f * (1f - f))); } }
            var band = you.Loop.UI.HudBand; if (band != null) band.SetRaceClock(Clock_(home ? lapTime[you.Index] : lapClock), next > Full ? "FINISH" : "GATE " + ((next - 1) % Gates + 1) + " OF " + Gates, next > Gates ? "FINAL LAP" : "LAP 1 OF 2");
        }
    }
}
#endif
