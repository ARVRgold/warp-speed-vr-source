#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// BOARDS (0.5.0, floor 7): windows one nails up. Hold the free hand at a yellow frame and squeeze: a board with two nails lies in it; press it on. Three to a window. Fans outside tear them off one by one, on the beat, and climb in when none is left.
    /// Every machine draws them and reads its own hands; the host counts (Add, Rip) and says the new number, which every machine hears in Set.
    /// </summary>
    internal sealed class PitBoards
    {
        internal const int Full = 3; const float Low = -.35f, High = 1.75f, Press = .34f; /// <summary>Half of the opening, meters. A board on the wall is as long as that takes; the one in the hand is a short one.</summary>
        internal float Wide = .95f; float Long { get { return Wide * 2f / .9f + .1f; } }
        sealed class Frame { public Vector3 At; public float Yaw, Shake, Glow; public int On; public PitRig Rig; public readonly PitRig[] Board = new PitRig[Full]; public readonly float[] Fly = new float[Full]; public PitFoe Puller, Climber; public Quaternion Q; public Vector3 In; }
        readonly PitRun run; readonly List<Frame> frames = new List<Frame>(); readonly int[] held = { -1, -1 }; readonly float[] since = new float[2]; readonly Vector3[] began = new Vector3[2]; readonly bool[] spent = new bool[2]; readonly PitRig[] inHand = new PitRig[2]; readonly float[] pilot = new float[4];
        /// <summary>A hand of this machine has pressed one on: tell the host.</summary>
        internal Action<int, PitBody> Nailed; internal int Count { get { return frames.Count; } } internal bool Open = true; internal int Built, Torn;
        internal PitBoards(PitRun run) { this.run = run; if (!run.Quiet) run.Fx.Extra += Draw; }

        /// <summary>A frame: the middle of its sill, looking into the room.</summary>
        internal void Add(Vector3 at, float yaw, int on = 0)
        {
            var f = new Frame { At = at, Yaw = yaw, Q = Quaternion.Euler(0f, yaw, 0f) }; f.In = f.Q * Vector3.forward; frames.Add(f); var frame = run.Quiet ? null : run.Prop("boardframe"); var board = run.Quiet ? null : run.Prop("board"); if (frame != null) { f.Rig = new PitRig(frame, run.Stage, "Frame " + frames.Count); f.Rig.Root.SetPositionAndRotation(at, f.Q); if (Wide > 1f) f.Rig.Root.localScale = new Vector3((Wide * 2f + .16f) / 1.6f, 1.25f, 1f); }
            if (board != null) for (int i = 0; i < Full; i++) { var r = new PitRig(board, run.Stage, "Board " + frames.Count + i, i); Seat(f, i, out var p, out var q); r.Root.SetPositionAndRotation(p, q); r.Root.localScale = new Vector3(Long, 1.5f, 1.3f); r.Renderer.enabled = false; f.Board[i] = r; f.Fly[i] = -1f; } Set(frames.Count - 1, on, true);
        }
        static float Slot(int i) { return .35f + .45f * i; }
        /// <summary>None of them hangs straight: nailed up in a hurry.</summary>
        void Seat(Frame f, int i, out Vector3 at, out Quaternion turn) { int n = frames.IndexOf(f); at = f.At + Vector3.up * Slot(i) + f.In * .1f; turn = f.Q * Quaternion.Euler(0f, 0f, ((n * 5 + i * 7) % 9 - 4) * (Wide > 1f ? 1.1f : 2.2f)); }
        internal int On(int i) { return i >= 0 && i < frames.Count ? frames[i].On : 0; } internal Vector3 At(int i) { return frames[i].At; } internal Vector3 In(int i) { return frames[i].In; }
        internal int Total { get { int n = 0; foreach (var f in frames) n += f.On; return n; } }

        // ---------------------------------------------------------------- the host

        internal bool Room(int i) { return i >= 0 && i < frames.Count && frames[i].On < Full && frames[i].Climber == null; }
        /// <summary>The frame with the fewest boards that no more than so many already work at; -1: none.</summary>
        internal int Weakest(int busy = 2) { int best = -1, least = 99; for (int i = 0; i < frames.Count; i++) { int n = 0; foreach (var f in run.Foes) if (!f.Dead && f.Brain is Brains.Fan fan && fan.Window == i) n++; int v = frames[i].On * 2 + n * 3 + i % 2; if (n < busy && v < least) { least = v; best = i; } } return best; }
        /// <summary>What a fan does out there: up to the window, knock, tear, and in as soon as it is open.</summary>
        internal IEnumerator Siege(Brains.Fan fan, int i, Vector3 outside, Action<int> ripped)
        {
            var f = frames[i]; var me = fan.Me; fan.Window = i; float side = ((me.Id * 7) % 5 - 2) * .34f; var post = f.At - f.In * .75f + Vector3.Cross(Vector3.up, f.In) * side; post.y = outside.y; yield return fan.Straight(post, .12f, 30f); int knocks = 0;
            while (true)
            {
                me.Face(f.At); if (f.Puller != null && (f.Puller.Dead || !(f.Puller.Brain is Brains.Fan p) || p.Window != i)) f.Puller = null; if (f.Climber != null && (f.Climber.Dead || f.Climber == me)) f.Climber = null;
                if (f.On <= 0) { if (f.Climber != null || Blocked(f)) { fan.Loops("sway"); yield return .3f; continue; } f.Climber = me; if (f.Puller == me) f.Puller = null; var land = Beside(f); yield return fan.Climb(land - f.In * 1.8f, land, outside.y); f.Climber = null; fan.Window = -1; yield break; }
                if (f.Puller != null && f.Puller != me) { fan.Loops("knock"); yield return .4f; continue; } f.Puller = me; fan.Loops("knock"); int beats = knocks++ == 0 ? 3 : 2; for (int k = 0; k < beats; k++) { yield return fan.Beat(); if (f.On <= 0) break; } if (f.On <= 0) continue; bool off = false; me.Act("pull", 1f); for (float t = 0f; t < .95f; t += fan.Dt) { if (!off && t >= .5f && f.On > 0) { off = true; ripped(i); } yield return null; }
            }
        }
        /// <summary>Inside, where nobody stands: it climbs in beside whoever is nailing there, not into their face.</summary>
        Vector3 Beside(Frame f) { var best = f.At + f.In * 1.05f; float most = -1f; foreach (float k in new[] { 0f, .75f, -.75f }) { var p = f.At + f.In * 1.05f + Vector3.Cross(Vector3.up, f.In) * (k * Wide); float near = 1.1f; foreach (var b in run.Bodies) if (b.Here) near = Mathf.Min(near, PitNav.Flat(b.Feet - p).magnitude); if (near > most + .05f) { most = near; best = p; } } return best; }
        bool Blocked(Frame f) { var p = f.At + f.In * 1f; foreach (var o in run.Foes) if (!o.Dead && o.Brain is Brains.Fan w && w.Window < 0 && PitNav.Flat(o.Pos - p).magnitude < .6f) return true; return false; }

        // ---------------------------------------------------------------- every machine

        /// <summary>So many are up now.</summary>
        internal void Set(int i, int on, bool quiet = false)
        {
            if (i < 0 || i >= frames.Count) return; var f = frames[i]; on = Mathf.Clamp(on, 0, Full); int was = f.On; f.On = on; if (!quiet) { if (on > was) Built++; else if (on < was) Torn++; }
            for (int k = 0; k < Full; k++) { var r = f.Board[k]; if (r == null) continue; if (k < on) { f.Fly[k] = -1f; r.Renderer.enabled = true; Seat(f, k, out var p, out var q); r.Root.SetPositionAndRotation(p, q); if (k >= was && !quiet) r.Play("nails"); } else if (k < was && !quiet) { f.Fly[k] = 0f; r.Play("torn", 1f, true); } else if (f.Fly[k] < 0f) r.Renderer.enabled = false; } if (quiet || run.Quiet || on == was) return;
            f.Shake = .3f; var at = f.At + Vector3.up * Slot(Mathf.Max(on, was) - 1); if (on > was) { run.Sound.Play("board_nail", at, 1f); for (int s = -1; s <= 1; s += 2) { var nail = at + Vector3.Cross(Vector3.up, f.In) * ((Wide - .3f) * s) + f.In * .16f; run.Fx.Pop(PitBit.Star, nail, .08f, .34f, .16f, Color.white); run.Fx.Sparks(nail, f.In, 4, new Color(1f, .85f, .4f), 3f); } } else { run.Sound.Play("board_rip", at, 1f); run.Fx.Burst(PitBit.Streak, at, 7, 3f, .16f, .7f, new Color(.8f, .55f, .3f), 7f, f.In * 1.5f); }
        }
        internal void Step(float dt)
        {
            foreach (var f in frames)
            {
                f.Shake = Mathf.MoveTowards(f.Shake, 0f, dt); if (f.Rig != null) { f.Rig.Light = run.Floor.LightAt(f.At + f.In * .6f + Vector3.up * .6f); f.Rig.Glow = f.On < Full && Open ? 1.35f : .5f; f.Rig.Root.position = f.At + new Vector3(Mathf.Sin(run.Clock * 70f), 0f, 0f) * (f.Shake * .05f); f.Rig.Step(dt); }
                for (int k = 0; k < Full; k++) { var r = f.Board[k]; if (r == null || !r.Renderer.enabled) continue; if (f.Fly[k] >= 0f) { float t = f.Fly[k] += dt; Seat(f, k, out var p, out var q); r.Root.SetPositionAndRotation(p + f.In * (-1.7f * t) + Vector3.up * (1.6f * t - 5f * t * t), q * Quaternion.Euler(260f * t, 0f, 190f * t)); if (t > .75f) { f.Fly[k] = -1f; r.Renderer.enabled = false; } } r.Light = run.Floor.LightAt(f.At + f.In * .6f + Vector3.up * .6f); r.Step(dt); }
            }
            if (!Open) { for (int h = 0; h < 2; h++) Drop(h); return; } foreach (var b in run.Bodies) if (b.Owned && b.Standing) { if (b is PitSelf you) Hands(you, dt); else Puppet(b, dt); }
        }
        int NearFrame(Vector3 at, out Vector3 local) { local = Vector3.zero; int best = -1; float least = 9f; for (int i = 0; i < frames.Count; i++) { var f = frames[i]; if (f.On + Pending(i) >= Full) continue; var p = Quaternion.Inverse(f.Q) * (at - f.At); if (Mathf.Abs(p.x) > Wide || p.y < Low || p.y > High || p.z < -.4f || p.z > .95f) continue; float d = Mathf.Abs(p.z) + Mathf.Abs(p.x) * .4f; if (d < least) { least = d; best = i; local = p; } } return best; }
        int Pending(int i) { return (held[0] == i ? 1 : 0) + (held[1] == i ? 1 : 0); }
        /// <summary>The hand that holds nothing: both, with empty hands.</summary>
        static bool Free(PitSelf you, int h) { return you.Tools.Held == null || h != you.Main; }
        void Hands(PitSelf you, float dt)
        {
            for (int h = 0; h < 2; h++)
            {
                var hand = you.Hands[h]; if (hand.Grip < .45f) { if (held[h] >= 0) Drop(h); spent[h] = false; continue; } if (held[h] < 0) { if (spent[h] || !Free(you, h) || you.Grip != null) continue; Vector3 p; int i = NearFrame(hand.At, out p); if (i < 0) continue; held[h] = i; since[h] = 0f; began[h] = hand.At; PitSelf.Buzz(h, .4f, .05f); if (!run.Quiet) { run.Sound.Play("board_take", hand.At, .8f); var m = run.Prop("board"); if (m != null) inHand[h] = new PitRig(m, run.Stage, "Board in hand"); } }
                var f = frames[held[h]]; var local = Quaternion.Inverse(f.Q) * (hand.At - f.At); since[h] += dt; if (Mathf.Abs(local.x) > Wide + .6f || local.z > 1.7f) { Drop(h); spent[h] = true; continue; }
                if (inHand[h] != null) { inHand[h].Root.SetPositionAndRotation(hand.At + f.In * -.06f, Quaternion.Slerp(hand.Turn, f.Q, .85f)); inHand[h].Light = run.Floor.LightAt(hand.At); inHand[h].Step(dt); }
                bool pressed = local.z < Press && since[h] > .16f || since[h] > .3f && Vector3.Dot(began[h] - hand.At, f.In) > .16f; if (!pressed) continue; int to = held[h]; Drop(h); spent[h] = true; PitSelf.Buzz(h, .9f, .09f); Nailed?.Invoke(to, you);
            }
        }
        void Drop(int h) { held[h] = -1; if (inHand[h] != null) { inHand[h].Dispose(); inHand[h] = null; } }
        void Puppet(PitBody b, float dt) { int k = b.Index & 3; int best = -1; for (int i = 0; i < frames.Count; i++) if (frames[i].On < Full && PitNav.Flat(b.Feet - frames[i].At).magnitude < 1.7f) best = i; if (best < 0) { pilot[k] = 0f; return; } if ((pilot[k] += dt) < 1.1f) return; pilot[k] = 0f; Nailed?.Invoke(best, b); }
        /// <summary>For the test players: the window that needs somebody most, and a place in front of it.</summary>
        internal Vector3? Need(PitBody b, int below = Full) { int best = -1; float least = 1e9f; for (int i = 0; i < frames.Count; i++) { var f = frames[i]; if (f.On >= below || f.Climber != null) continue; float d = PitNav.Flat(b.Feet - f.At).magnitude + f.On * 5f; if (d < least) { least = d; best = i; } } return best < 0 ? (Vector3?)null : frames[best].At + frames[best].In * .95f; }
        /// <summary>The real rig of a test: where the free hand is to be, and whether it closes. false: nothing to nail here.</summary>
        internal bool Job(PitSelf you, float clock, Vector3[] at, float[] grip)
        {
            for (int i = 0; i < frames.Count; i++) { var f = frames[i]; if (f.On >= Full || PitNav.Flat(you.Feet - f.At).magnitude > 1.8f) continue; int h = you.Tools.Held == null ? 1 : 1 - you.Main; float c = Mathf.Repeat(clock, 1.1f); at[h] = f.At + Vector3.up * Slot(f.On) + f.In * Mathf.Lerp(.7f, .22f, Mathf.Clamp01((c - .35f) / .35f)); grip[h] = c > .25f && c < .9f ? 1f : 0f; return true; } return false;
        }

        static readonly Color gold = new Color(1f, .82f, .25f);
        void Draw(PitFx fx)
        {
            if (!Open) return; float beat = .5f + .5f * Mathf.Sin(run.Clock * 5f); foreach (var f in frames)
            {
                if (f.On >= Full || (f.At - run.Eye).sqrMagnitude > 900f) continue; var r = Vector3.Cross(Vector3.up, f.In); int i = f.On; Seat(f, i, out var c, out var q); c += f.In * .05f; Vector3 x = q * Vector3.right * .45f, y = q * Vector3.up * .08f; var ink = new Color(gold.r, gold.g, gold.b, .25f + .35f * beat); fx.Quad(c - x - y, c - x + y, c + x + y, c + x - y, PitBit.Streak, ink); /* here goes the next one */
                for (int s = -1; s <= 1; s += 2) { var n = c + r * (.36f * s); Vector3 a = r * (.05f + .02f * beat), b = Vector3.up * (.05f + .02f * beat); fx.Quad(n - a - b, n - a + b, n + a + b, n + a - b, PitBit.Disc, gold); }
            }
        }
        internal void Dispose() { if (run.Fx != null) run.Fx.Extra -= Draw; for (int h = 0; h < 2; h++) Drop(h); foreach (var f in frames) { f.Rig?.Dispose(); foreach (var b in f.Board) b?.Dispose(); } frames.Clear(); }
    }
}
#endif
