#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>What rolls, swims and bounces: the cable car, the lost socks, Walter in bath size, the back of the robot, and six cymbals. Every machine runs it by itself; the host says when and how fast.</summary>
    internal sealed partial class HomeSweetHome
    {
        internal override bool LandMoves { get { return riding != 0; } }
        PitTrain train, dock, dock2; int riding; GameObject gateA, gateB;

        void NoRide()
        {
            train?.Dispose(); dock?.Dispose(); dock2?.Dispose(); train = dock = dock2 = null; riding = 0; Docks9(); foreach (var s in socks) s.Dispose(); socks.Clear(); Swim_(false); Saddle(null); cymbals = false; planeAt = -1f; rung = 0; for (int i = 0; i < rang.Length; i++) rang[i] = -9f;
        }
        bool Rides(string word, int a, int b, Vector3 v, string text)
        {
            switch (word)
            {
                case "f10train": NoRide(); riding = a != 0 ? 3 : 0; if (a == 0) return true; Seen("s03d2", false); train = new PitTrain(Run, new[] { "s03a", "s03b", "s03c" }, 60f, Vector3.left); dock = new PitTrain(Run, new[] { "s03d1" }, 0f, Vector3.left, false); dock2 = new PitTrain(Run, new[] { "s03d2" }, 0f, Vector3.left, false); return true;
                case "f10run": if (train == null) return true; if (v.z == 1f) { if (!Run.Host) train.Heard(a / 100f, b / 100f, v.x, 0f); return true; } train.Go(a / 100f, b / 100f); return true;
                case "f10gate": Unbox(ref gateA); Unbox(ref gateB); if (a != 0) { gateA = Box(Place("gatea") + Vector3.up * 5f, 0f, new Vector3(.3f, 10f, 6.4f)); gateB = Box(Place("gateb") + Vector3.up * 5f, 0f, new Vector3(.3f, 10f, 6.4f)); gateA.layer = gateB.layer = World.R23PlayableMap.PlayerOnlyLayer; } /* for feet, not for shots */ return true;
                case "f10sock": Sock(a); return true;
                case "f10walter": Swim_(a != 0); return true; case "f10plane": planeAt = 0f; if (!Run.Quiet) Run.Sound.Flat("zip_run", .8f); return true;
                case "f10ride": { var was = steed; Saddle(a == 0 ? null : Run.Find(a)); if (a == 0 && was != null && !was.Dead) Parked9(was.Pos); return true; }
                case "f10cymbals": cymbals = a != 0; rung = 0; return true;
                case "f10ring": Ring_(a, true); return true;
            }
            return false;
        }
        static void Drag(PitTrain t, float dist, float dt) { if (t == null) return; t.Speed = t.Goal = 0f; t.Dist = dist; t.Side = t.SideGoal = 0f; t.Step(dt); }
        void Riding_(float dt)
        {
            if (riding == 3 && train != null) { float left = Way9 - train.Dist; if (left < 34f) train.Speed = Mathf.Min(train.Speed, Mathf.Sqrt(2f * .72f * Mathf.Max(0f, left)) + .02f); if (left < .03f) { train.Speed = train.Goal = 0f; train.Dist = Way9; } train.Step(dt); Drag(dock, train.Dist, dt); Drag(dock2, train.Dist - Way9, dt); Seen("s03d1", train.Dist < 150f); Seen("s03d2", left < 170f); Docks9(); if (Run.Host && Run.Net != null && train.Tells(dt)) Tell("f10run", Mathf.RoundToInt(train.Goal * 100f), Mathf.RoundToInt(train.Gains * 100f), new Vector3(train.Dist, 0f, 1f)); if (train.Speed > 1f && (int)(train.Dist / 1.9f) != (int)((train.Dist - train.Speed * dt) / 1.9f) && !Run.Quiet) { Run.Sound.Play("rope_tight", Place("hand1") + Vector3.up, .25f); } }
            foreach (var r in socks) if (r.Root != null) { if (!r.Busy) r.Play("taunt", .9f, false); r.Step(dt); } Walter(dt); Riders(dt); Bounces(dt); if (planeAt >= 0f && (planeAt += dt) >= PlaneFor) { planeAt = -1f; var you = Me; if (you != null && !Run.Quiet) { var at = you.Chest + PitNav.Flat(Run.Gaze * Vector3.forward).normalized * .9f; Run.Fx.Confetti(at, 40, 4f); Run.Fx.Pop(PitBit.Ring, at, .4f, 3.4f, .4f, gold); PitSelf.Buzz(0, .8f, .2f); PitSelf.Buzz(1, .8f, .2f); } }
        }

        bool left9, ahead9;
        /// <summary>The doors go with their docks, and shots pass where a dock is not (0.5.5).</summary>
        void Docks9()
        {
            if (Run.Floor == null || Run.Floor.Scene == null) return; bool on = riding == 3 && train != null; float d = on ? train.Dist : 0f; Run.Floor.Shift(Run.Floor.FindDoor("d02"), Vector3.right * d); Run.Floor.Shift(Run.Floor.FindDoor("d03"), Vector3.right * (on ? d - Way9 : 0f));
            bool l = on && d > .4f, a = on && d < Way9 - .4f; var deck = Place("deck1"); if (l != left9) { left9 = l; Gone9(deck + new Vector3(14f, 0f, 0f), l); } if (a != ahead9) { ahead9 = a; Gone9(deck + new Vector3(-14f, 0f, 0f), a); }
        }
        void Gone9(Vector3 at, bool away) { foreach (string s in new[] { "wood dock", "plastic frame", "wood frame", "wood threshold", "wood matchbox" }) Run.Floor.Moved(s, at, 8.5f, away); }

        // ---------------------------------------------------------------- the lost socks

        readonly List<PitRig> socks = new List<PitRig>();
        void Sock(int k)
        {
            if (Run.Quiet || train == null) return; PitModel m; if (!Run.FoeModels.TryGetValue("oddsock", out m)) return; for (int i = socks.Count - 1; i >= 0; i--) if (socks[i].Root == null || Vector3.Distance(socks[i].Root.position, Place("deck1")) > 90f && train.Passing.Count > 2) { train.Passing.RemoveAll(p => p.Rig == socks[i]); socks[i].Dispose(); socks.RemoveAt(i); }
            for (int i = 0; i < 2; i++) { int side = (k + i) % 2; var at = Place("wave" + (side == 0 ? 2 : 5)); var r = new PitRig(m, Run.Stage, "Lost sock", (k + i) % 3); r.Root.localScale = Vector3.one * (i == 0 ? 5.4f : 4.2f); r.Root.rotation = Quaternion.Euler(0f, side == 0 ? 180f : 0f, 0f); r.Light = Color.Lerp(Run.Floor.LightAt(at + Vector3.up * 2f), Color.white, .4f); train.Bring(r, at + new Vector3(0f, i * .4f, 0f), 62f + i * 9f); socks.Add(r); }
        }

        // ---------------------------------------------------------------- Walter

        const float WhaleSize = .42f, WhalePace = 2.7f; bool swims; float swum, whaleTurn; Vector3 whale, whaleWas, whaleV; Quaternion whaleQ = Quaternion.identity; readonly float[] nose_ = new float[1]; readonly Vector3[] hold = new Vector3[2]; readonly bool[] holds9 = new bool[2]; float whaleLong; internal float Pulled9;
        void Swim_(bool on)
        {
            if (swims == on) return; swims = on; var you = Me; if (you != null && you.Ride == Along9) you.Ride = null; holds9[0] = holds9[1] = tied9 = false; pushOff = letGo9 = 0f; if (!on) { base.Perform("take", 0, 0, Vector3.zero, "whale"); owner.Remove("whale"); return; } swum = 0f; whaleLong = 0f; for (int i = 1; i <= 12; i++) whaleLong += Vector3.Distance(Place("swim" + i), Place("swim" + (i % 12 + 1))); whale = whaleWas = Loop9(0f, out _); whaleV = Vector3.zero; Put_(RoomNow, "whale", "whale", whale, 0f, WhaleSize, "swim", .25f); if (!Run.Quiet) Run.Sound.Play("whale_sing", whale, 1f);
        }
        /// <summary>A place on his round, so many meters along, soft in the corners.</summary>
        Vector3 Loop9(float s, out Vector3 way) { float each = whaleLong / 12f, k = Mathf.Repeat(s / each, 12f); int i = (int)k; float f = k - i; Vector3 a = Place("swim" + ((i + 11) % 12 + 1)), b = Place("swim" + (i % 12 + 1)), c = Place("swim" + ((i + 1) % 12 + 1)), d = Place("swim" + ((i + 2) % 12 + 1)); var at = .5f * (2f * b + (c - a) * f + (2f * a - 5f * b + 4f * c - d) * f * f + (3f * b - a - 3f * c + d) * f * f * f); way = (.5f * (c - a + 2f * (2f * a - 5f * b + 4f * c - d) * f + 3f * (3f * b - a - 3f * c + d) * f * f)).normalized; return at; }
        void Walter(float dt)
        {
            if (!swims) return; swum += WhalePace * dt; Vector3 way; whaleWas = whale; whale = Loop9(swum, out way); whaleV = (whale - whaleWas) / Mathf.Max(.001f, dt); var rig = Thing("whale"); var turn = Quaternion.LookRotation(way == Vector3.zero ? Vector3.forward : way); whaleQ = swum < .2f ? turn : Quaternion.Slerp(whaleQ, turn, 1f - Mathf.Exp(-2.4f * dt)); if (rig != null) rig.Root.SetPositionAndRotation(whale, whaleQ);
            if (Run.Host) { var nose = whale + way * 3.6f; foreach (var f in Run.Foes.ToArray()) if (!f.Dead && !f.Brain.Thing && Vector3.Distance(f.Middle, nose) < 1.9f) { Noise("whale_low", nose, .8f); Run.Kill(f, -1, way * 7f + Vector3.up * 2f); } }
            var you = Me; if (you == null || !you.Standing) { tied9 = holds9[0] = holds9[1] = false; if (you != null && you.Ride == Along9) you.Ride = null; return; } letGo9 -= dt; bool any = false, had = holds9[0] || holds9[1]; for (int h = 0; h < 2; h++)
            {
                var hand = you.Hands[h]; if (!hand.Tracked || hand.Grip < .4f || you.Down) { holds9[h] = false; continue; } if (holds9[h]) { any = true; continue; } if (letGo9 > 0f || hand.GripWas > .6f) continue; var off = hand.At - whale; float along = Mathf.Clamp(Vector3.Dot(off, way), -3.4f, 3.4f); if ((off - way * along).magnitude > 1.75f) continue; holds9[h] = true; hold[h] = Quaternion.Inverse(whaleQ) * off; any = true; if (!tied9) { tied9 = true; ready9 = false; if (!Run.Quiet && !toldTied) { toldTied = true; you.Tools.Tell9("HANDS FREE", Keys("{jump} OR SWIM: LET GO")); } } PitSelf.Buzz(h, .8f, .1f); if (!Run.Quiet) Run.Sound.Play("whale_low", hand.At, .7f);
            }
            // One grip is enough: he carries you until you jump or swim away, and both hands are free to shoot and to reload.
            if (tied9 && !any) { if (had) seat9 = Quaternion.Inverse(whaleQ) * (you.Chest - whale); var stick = you.Loop.Rig.LastFrame; float moved = new Vector2(stick.MoveX, stick.MoveY).magnitude; if (!stick.Jump && moved < .3f) ready9 = true; /* whoever still pushes the stick from swimming up to him does not fall off at once */ pushOff = ready9 && (stick.Jump || moved > .6f) ? pushOff + dt : 0f; if (ready9 && stick.Jump || pushOff > .35f) { tied9 = false; pushOff = 0f; letGo9 = .6f; } } else pushOff = 0f;
            if (any || tied9) { Pulled9 += dt; if (you.Ride == null) you.Ride = Along9; } else if (you.Ride == Along9) you.Ride = null;
        }
        bool tied9, toldTied, ready9; float pushOff, letGo9; Vector3 seat9;
        Vector3 Along9(PitSelf you) { int h = holds9[0] ? 0 : 1; if (!holds9[h]) return tied9 ? whaleV + Vector3.ClampMagnitude((whale + whaleQ * seat9 - you.Chest) * 4f, 3.2f) : whaleV; return whaleV + Vector3.ClampMagnitude((whale + whaleQ * hold[h] - you.Hands[h].At) * 5f, 3.2f); }

        // ---------------------------------------------------------------- on the back of the robot

        PitFoe steed; Vector3 steedV, steedWas; float satFor; readonly Dictionary<PitBody, Vector3> root9 = new Dictionary<PitBody, Vector3>();
        Vector3 Seat9(int i) { float x = (i % 2 == 0 ? -.75f : .75f) * (Run.Players > 1 ? 1f : 0f), z = i / 2 * -1.2f; return steed.Pos + Quaternion.Euler(0f, steed.Yaw, 0f) * new Vector3(x, 0f, z) + Vector3.up * 2.95f; }
        void Saddle(PitFoe f)
        {
            if (steed != null) foreach (var b in Run.Bodies) { var you = b as PitSelf; if (you != null && you.Ride == Sits) you.Ride = null; } steed = f; root9.Clear(); satFor = 0f; steedV = Vector3.zero; if (f == null) return; steedWas = f.Pos; foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; var at = Seat9(b.Index); float yaw = b is PitSelf ? Mathf.Atan2(b.Look.x, b.Look.z) * Mathf.Rad2Deg : f.Yaw; b.Place(at + Vector3.up * .1f, yaw); var you = b as PitSelf; if (you != null) you.Ride = Sits; }
        }
        /// <summary>Where it stops it is a thing like any other: a round body nobody walks into, no way leads through it, and what lay under it comes out on the side of the middle of the room.</summary>
        void Parked9(Vector3 at)
        {
            Tub9(at + Vector3.down * .2f, Vector3.up, 6.7f, 2.95f); Run.Floor.Nav.Blot(at + new Vector3(-6.2f, -1f, -6.2f), at + new Vector3(6.2f, 2f, 6.2f)); var way = PitNav.Flat(Place("stage") - at).normalized; foreach (var i in Run.Items.All) if (!i.Gone && !i.Gun && !i.Stand && PitNav.Flat(i.At - at).magnitude < 7.6f) { var to = at + Quaternion.Euler(0f, (i.Id % 5 - 2) * 14f, 0f) * way * 8f; i.At = new Vector3(to.x, i.At.y, to.z); i.V = Vector3.zero; }
        }
        void Riders(float dt)
        {
            if (steed == null) return; if (steed.Dead) { Saddle(null); return; } satFor += dt; var v = (steed.Pos - steedWas) / Mathf.Max(.001f, dt); steedWas = steed.Pos; if (v.magnitude < 14f) steedV = Vector3.Lerp(steedV, v, 1f - Mathf.Exp(-14f * dt)); foreach (var b in Run.Bodies) if (b is PitPuppet && b.Owned && b.Standing) { b.Feet = Seat9(b.Index); b.Head = b.Feet + Vector3.up * 1.65f; b.Velocity = steedV; }
        }
        /// <summary>The rig goes where the seat goes, and it never turns; whoever leans, leans.</summary>
        Vector3 Sits(PitSelf you)
        {
            if (steed == null) return Vector3.zero; var root = you.Loop.Rig.transform.position; var seat = Seat9(you.Index); Vector3 off; if (!root9.TryGetValue(you, out off) || satFor < .3f) { off = root - new Vector3(you.Feet.x, you.Feet.y, you.Feet.z); root9[you] = off; } return steedV + Vector3.ClampMagnitude((seat + off - root) * 6f, 5f);
        }

        // ---------------------------------------------------------------- six cymbals to bounce on

        const float Metal = 3.5f; bool cymbals; int rung; readonly float[] rang = new float[7], hop = new float[4]; readonly Dictionary<PitSelf, float> up9 = new Dictionary<PitSelf, float>(); internal int Rung { get { int n = 0; for (int i = 1; i <= 6; i++) if ((rung & 1 << i) != 0) n++; return n; } }
        void Bounces(float dt)
        {
            foreach (var y in new List<PitSelf>(up9.Keys)) { up9[y] -= dt; if (up9[y] > 0f && y.Standing) continue; up9.Remove(y); if (y.Ride == Hop9) y.Ride = null; } Loosen9(dt); if (Here != "08") return; foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing) continue; int k = b.Index & 3; hop[k] -= dt; if (hop[k] > 0f) continue; for (int i = 1; i <= 6; i++)
                {
                    var at = Place("cymbal" + i); float flat = PitNav.Flat(b.Feet - at).magnitude; if (flat > Metal || b.Feet.y < at.y - .7f || b.Feet.y > at.y + 1.1f) { var you9 = b as PitSelf; if (you9 == null) continue; bool slap = false; for (int h = 0; h < 2; h++) slap |= you9.Hands[h].Tracked && PitNav.Flat(you9.Hands[h].At - at).magnitude < Metal && Mathf.Abs(you9.Hands[h].At.y - at.y) < .5f && you9.Hands[h].V.magnitude > 1.2f; if (!slap) continue; hop[k] = .5f; Struck(i, b); break; }
                    var you = b as PitSelf; if (you != null && !you.Loop.Rig.Supported && b.Feet.y > at.y + .5f && b.Velocity.y > -1f) continue; hop[k] = .7f; Struck(i, b); if (you != null && you.Grip == null && you.Ride == null) { up9[you] = .16f; you.Ride = Hop9; } else if (you == null) b.Velocity += Vector3.up * 8f; break;
                }
            }
        }
        /// <summary>Whoever flies into a wall face first can stick to it: no speed, no way up, no way down, whatever they press. After a second they stand half a step away from it.</summary>
        void Loosen9(float dt)
        {
            var you = Me; if (you == null || !Winged || !you.Standing || you.Ride != null || you.Grip != null || you.Loop.Rig.Supported || you.Velocity.magnitude > .25f || (you.Feet - stuckAt).magnitude > .3f) { if (you != null) stuckAt = you.Feet; stuck9 = 0f; return; }
            if ((stuck9 += dt) < 1f) return; stuck9 = 0f; var away = Vector3.zero; RaycastHit hit; for (int i = 0; i < 12; i++) { var way = Quaternion.Euler(0f, i * 30f, 0f) * Vector3.forward; for (float h = .5f; h < 2f; h += .6f) if (Physics.Raycast(you.Feet + Vector3.up * h, way, out hit, .8f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) away -= way * (.8f - hit.distance); } away = away.magnitude > .05f ? away.normalized : Open9(you);
            off9 = 1.6f; offAt = you.Feet + away * 6f + Vector3.up * 5f; if (Alone_) Note("taken off the wall at " + (you.Feet - PitStage.Home).ToString("0.0")); var look = PitNav.Flat(you.Look); you.Place(you.Feet + away * .6f, Mathf.Atan2(look.x, look.z) * Mathf.Rad2Deg); /* no push helps there, tried in a corner: set down half a step away */
        }
        Vector3 stuckAt, offAt; float stuck9, off9;
        Vector3 Hop9(PitSelf you) { var v = PitNav.Flat(you.Velocity); return Vector3.ClampMagnitude(v, 5f) + Vector3.up * 10.5f; }
        void Struck(int i, PitBody b) { if (Run.Clock - rang[i] < .3f) return; Ring_(i, false); if (cymbals && (rung & 1 << i) == 0) Request("f10ring", i, Vector3.zero, "", b); }
        void Ring_(int i, bool counts)
        {
            if (i < 1 || i > 6) return; bool fresh = counts && (rung & 1 << i) == 0; if (counts) rung |= 1 << i; if (Run.Clock - rang[i] < .25f && !fresh) return; rang[i] = Run.Clock; var rig = Thing("cymbal" + i); if (rig != null) { rig.Play("hit"); if (counts) rig.Glow = 1.5f; } if (Run.Quiet) return; var at = Place("cymbal" + i); Run.Sound.Play("h_cymbal", at, 1f, null, false, new[] { 1f, 1.12f, .94f, 1.26f, 1.06f, .84f }[(i - 1) % 6]); Run.Fx.Flat(PitBit.Ring, at, 3f, 13f, .6f, gold); if (fresh) { Run.Fx.Pop(PitBit.Star, at + Vector3.up, 2f, 9f, .3f, Color.white); Run.Fx.Burst(PitBit.Note, at + Vector3.up, 24, 8f, .5f, 1.6f, gold, 1f); PitSelf.Buzz(0, .7f, .2f); PitSelf.Buzz(1, .7f, .2f); }
        }
        /// <summary>The next one to land on: the nearest to somebody that nobody has rung.</summary>
        Vector3? NextCymbal() { Vector3? best = null; float least = 1e9f; for (int i = 1; i <= 6; i++) { if ((rung & 1 << i) != 0) continue; var at = Mark("cymbal" + i); foreach (var b in Run.Bodies) if (b.Standing) { float d = Vector3.Distance(b.Feet, at); if (d < least) { least = d; best = at; } } } return best; }

        // ---- the model plane that brings the wings, and the wings themselves (0.5.5: nobody noticed that they could fly)
        float planeAt = -1f; const float PlaneFor = 2.7f; static readonly Color balsa = new Color(1f, .84f, .42f), dope = new Color(1f, .30f, .36f), rib = new Color(.20f, .10f, .24f);
        /// <summary>One wing: root, the way out, the way forward, up; covered with paper, ribs, a red tip.</summary>
        static void Wing(PitFx fx, Vector3 root, Vector3 way, Vector3 ahead, Vector3 up, float a = 1f)
        {
            for (int i = 0; i < 5; i++) { float k = i / 5f, n = (i + 1) / 5f, w = 1f - .35f * k, v = 1f - .35f * n; Vector3 p = root + way * k + up * (.10f * k), q = root + way * n + up * (.10f * n); fx.Fill(p - ahead * (.55f * w), p + ahead * (.45f * w), q + ahead * (.45f * v), q - ahead * (.55f * v), Fade(i == 4 ? dope : balsa, a)); }
            float len = way.magnitude * .012f + .004f; var o = way.normalized * len; for (int i = 0; i < 6; i++) { float k = i / 5f, w = 1f - .35f * k; var p = root + way * k + up * (.10f * k + .004f); fx.Fill(p - ahead * (.55f * w) - o, p + ahead * (.45f * w) - o, p + ahead * (.45f * w) + o, p - ahead * (.55f * w) + o, Fade(rib, a)); }
            var e = ahead * .035f; Vector3 b = root + ahead * .45f, c = root + way + up * .10f + ahead * (.45f * .65f); fx.Fill(b - e, b + e, c + e, c - e, Fade(rib, a));
        }
        void DrawWings(PitFx fx)
        {
            if (planeAt >= 0f)
            {
                var you = Me; float k = Mathf.Clamp01(planeAt / PlaneFor); if (you != null) { Vector3 to = you.Chest + Vector3.up * .25f, look = PitNav.Flat(Run.Gaze * Vector3.forward).normalized, side = Vector3.Cross(Vector3.up, look); System.Func<float, Vector3> way = q => Vector3.Lerp(to + look * 9f + Vector3.up * 7f - side * 9f, to, q * q) + (side * (Mathf.Sin(q * Mathf.PI) * 6f) - look * (Mathf.Sin(q * Mathf.PI) * -2.5f)) * (1f - q) + Vector3.up * (Mathf.Sin(q * 9f) * .5f * (1f - q)); var at = way(k); var ahead = (way(Mathf.Min(1f, k + .02f)) - way(k - .02f)).normalized; var right = Vector3.Cross(Vector3.up, ahead).normalized; right = Quaternion.AngleAxis(-24f * Mathf.Sin(k * 5f), ahead) * right; var up = Vector3.Cross(ahead, right); float big = Mathf.Lerp(1.5f, .75f, k); Wing(fx, at, right * (1.25f * big), ahead * (.55f * big), up); Wing(fx, at, -right * (1.25f * big), ahead * (.55f * big), up); Vector3 nose = at + ahead * (.75f * big), tail = at - ahead * (1.15f * big), h = up * (.10f * big), w = right * (.08f * big); foreach (int s in new[] { -1, 1 }) fx.Fill(nose + w * s - h, nose + w * s + h, tail + w * (.4f * s) + h * .4f, tail + w * (.4f * s) - h * .4f, s < 0 ? dope : new Color(.85f, .2f, .3f)); fx.Fill(nose - w + h, nose + w + h, tail + w * .4f + h * .4f, tail - w * .4f + h * .4f, dope); Wing(fx, tail, right * (.42f * big), ahead * (.24f * big), up); Wing(fx, tail, -right * (.42f * big), ahead * (.24f * big), up); fx.Fill(tail - ahead * (.12f * big), tail + ahead * (.14f * big), tail + ahead * (.02f * big) + up * (.42f * big), tail - ahead * (.12f * big) + up * (.42f * big), dope); var r = right * (.42f * big); var u = up * (.42f * big); fx.Quad(nose - r - u, nose - r + u, nose + r + u, nose + r - u, PitBit.Ring, new Color(1f, 1f, 1f, .5f)); }
            }
            if (!cymbals && !(Winged && Here == "08")) return; foreach (var b in Run.Bodies)
            {
                if (!b.Standing) continue; bool own = b is PitSelf; Vector3 look = PitNav.Flat(b.Look).normalized; if (own) look = PitNav.Flat(Run.Gaze * Vector3.forward).normalized; if (look.sqrMagnitude < .5f) continue; Vector3 right = Vector3.Cross(Vector3.up, look), root = b.Head + Vector3.down * .34f - look * .10f; bool air = b.Feet.y - Run.OnFloor(b.Feet + Vector3.up * .3f).y > .35f; float flap = air ? Mathf.Sin(Run.Clock * 13f + b.Index) * .30f : -.42f + .05f * Mathf.Sin(Run.Clock * 2f);
                foreach (int s in new[] { -1, 1 }) { var way = (right * s + Vector3.up * (flap + .12f) + look * .10f).normalized * 1.15f; Wing(fx, root + right * (.24f * s), way, look * .42f, Vector3.up); }
            }
        }
        void DrawRides(PitFx fx, float beat)
        {
            DrawWings(fx);
            if (riding == 3 && (grab == 5 || train != null && train.Speed > .1f)) for (int i = 1; i <= 2; i++) { var a = Place("hand" + i) + Vector3.up * .1f; var bar = new Vector3(a.x, Place("deck1").y + 2.15f, a.z); fx.Cord(bar, a + Vector3.up * .09f, .025f, new Color(.12f, .08f, .18f), Run.Eye); fx.Cord(bar, a + Vector3.up * .09f, .015f, gold, Run.Eye); Face(fx, a, .11f, PitBit.Ring, gold); if (grab == 5) Face(fx, a + (Run.Eye - a).normalized * .05f, .2f + .06f * beat, PitBit.Ring, Fade(Color.white, .8f)); }
            if (swims) { var back = whale + Vector3.up * 1.2f; float far = Vector3.Distance(back, Run.Eye); var you = Me; if (you == null || you.Ride != Along9) { Face(fx, back, .5f * Mathf.Clamp(far / 6f, 1f, 3f) + .1f * beat, PitBit.Ring, gold); Arrows(fx, back + Vector3.up * .5f, gold, Mathf.Clamp(far / 8f, 1f, 3f)); } }
            if (cymbals && Here == "08") for (int i = 1; i <= 6; i++) if ((rung & 1 << i) == 0) { var at = Place("cymbal" + i); float big = Mathf.Clamp(Vector3.Distance(at, Run.Eye) / 10f, 1.6f, 5f); Flat(fx, at + Vector3.up * .3f, 3.4f + .4f * beat, PitBit.Ring, gold); Arrows(fx, at + Vector3.up * 1.4f, gold, big); }
        }
    }
}
#endif
