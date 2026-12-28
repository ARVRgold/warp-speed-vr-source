#if UNITY_6000_0_OR_NEWER
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>Two things one plays with both hands: the turret on the roof of the van (hold the yellow handles, push them, squeeze a trigger) and the drums made of moons that the planets answer.</summary>
    internal sealed partial class SpaceBar
    {
        // ---------------------------------------------------------------- 08: a double horn on a swivel

        const float Rail = .42f, High = 1.12f, Aside = .3f; bool ride, stowed, firing, fired; int gunner = -1, barrel; Vector3 aim = Vector3.forward; float shotRest, turnTold, letGo, bumped; readonly bool[] onGrip = new bool[2]; readonly HashSet<int> counted = new HashSet<int>();
        Vector3 Pivot { get { return Place("turret") + Vector3.up * High; } } Vector3 Seat_ { get { return Mark("turret") + new Vector3(0f, .03f, -.74f); } }
        Quaternion Aimed_ { get { return Quaternion.LookRotation(aim); } } Vector3 GripAt(int h) { return Pivot + Aimed_ * new Vector3(h == 0 ? -Aside : Aside, -.02f, -Rail); }
        Vector3 Muzzle(int n) { Prop p; return props.TryGetValue("turret", out p) && p.Rig != null && p.Rig.Model.Points.ContainsKey("muzzle" + (n + 1)) ? p.Rig.Point("muzzle" + (n + 1)) : Pivot + Aimed_ * new Vector3(n == 0 ? -.25f : .25f, .1f, .9f); }
        void Turret(bool on) { if (stowed) { stowed = false; if (Me != null && !Me.Down) Me.Tools.Wake(); } if (gunner >= 0 && gunner < Run.Bodies.Count) { var man = Run.Bodies[gunner] as PitPuppet; if (man != null) man.Pilot.Pacifist = false; } ride = on; gunner = -1; aim = Vector3.forward; firing = false; onGrip[0] = onGrip[1] = false; letGo = 0f; counted.Clear(); if (on) smashed = 0; }
        /// <summary>Nobody falls off a van in space: walls one does not see round the roof.</summary>
        void Roof() { var at = Place("van"); solids.Add(Box(at + new Vector3(-1.75f, 1.2f, 0f), 0f, new Vector3(.2f, 3f, 7f))); solids.Add(Box(at + new Vector3(1.75f, 1.2f, 0f), 0f, new Vector3(.2f, 3f, 7f))); solids.Add(Box(at + new Vector3(0f, 1.2f, 3.5f), 0f, new Vector3(3.6f, 3f, .2f))); solids.Add(Box(at + new Vector3(0f, 1.2f, -3.5f), 0f, new Vector3(3.6f, 3f, .2f))); foreach (var g in solids) g.layer = 0; }
        void Man_(int who) { if (gunner >= 0 && gunner < Run.Bodies.Count && Run.Bodies[gunner] is PitPuppet was) was.Pilot.Pacifist = false; gunner = who; firing = false; if (who >= 0 && who < Run.Bodies.Count && Run.Bodies[who] is PitPuppet man) man.Pilot.Pacifist = true; bool me = Me != null && who == Me.Index; if (me != stowed) { stowed = me; if (me) { Me.Tools.Stow(); PitSelf.Buzz(0, .8f, .1f); PitSelf.Buzz(1, .8f, .1f); } else if (!Me.Down) Me.Tools.Wake(); } }
        /// <summary>A friend turns it.</summary>
        void Turned_(int who, int fire, Vector3 way) { if (who != gunner || who >= 0 && who < Run.Bodies.Count && Run.Bodies[who].Owned) return; if (way.sqrMagnitude > .1f) aim = Vector3.Slerp(aim, way.normalized, .6f); firing = fire != 0; }
        void Bump(Vector3 at) { bumped = .5f; foreach (var b in Run.Bodies) if (b.Owned && b.Standing) b.Hurt(13f, at, PitPain.Bash, Vector3.zero); if (Run.Quiet) return; Run.Sound.Play("rock_crack", at, 1f); Run.Sound.Play("bouncer_do_slam", at, 1f); Run.Fx.Burst(PitBit.Puff, at, 26, 7f, .9f, 1f, new Color(.8f, .72f, .65f, .7f), 0f); Run.Fx.Pop(PitBit.Star, at, 1f, 5f, .2f, Color.white); PitSelf.Buzz(0, 1f, .3f); PitSelf.Buzz(1, 1f, .3f); }
        void Gunner(float dt)
        {
            if (!ride) return; bumped -= dt; Streaks(); if (Run.Host) foreach (var f in Run.Foes) if (f.Dead && f.LastBy >= 0 && f.Brain is SpaceRock && counted.Add(f.Id)) smashed++;
            var you = Me; if (you != null && you.Standing) { bool any = false; for (int h = 0; h < 2; h++) { var hand = you.Hands[h]; float far = Vector3.Distance(hand.At, GripAt(h)); onGrip[h] = hand.Tracked && hand.Grip > .5f && far < (onGrip[h] ? .75f : .32f); any |= onGrip[h]; } if (any) letGo = 0f; else letGo += dt; if (gunner < 0 && any && (told -= dt) <= 0f) { told = .5f; Request("man", 1, you.Chest, "", you); } if (gunner == you.Index && letGo > 1.5f && (told -= dt) <= 0f) { told = .5f; Request("man", 0, you.Chest, "", you); } }
            else if (you != null && gunner == you.Index && Run.Host) Tell("man", -1); foreach (var b in Run.Bodies) if (b is PitPuppet && b.Owned && b.Standing && gunner < 0 && PitNav.Flat(b.Feet - Pivot).magnitude < 1.4f) { Request("man", 1, b.Chest, "", b); break; }
            var man = gunner >= 0 && gunner < Run.Bodies.Count ? Run.Bodies[gunner] : null; bool mine = man != null && man.Owned && man.Standing; if (mine)
            {
                firing = false; if (man is PitSelf && !PitTest.Driving) { Vector3 mid = Vector3.zero; int n = 0; for (int h = 0; h < 2; h++) if (onGrip[h]) { mid += you.Hands[h].At - Aimed_ * new Vector3(h == 0 ? -Aside : Aside, -.02f, 0f); n++; firing |= you.Hands[h].Trigger > .5f; } if (n > 0) Swing((Pivot - mid / n).normalized, 17f, dt); }
                else { var f = Quarry(man); if (f != null) { var to = f.Middle + f.Vel * .1f - Pivot; float skill = Skill(man); to += Vector3.Cross(Vector3.up, to).normalized * (Mathf.Sin(Run.Clock * 2.3f) * (1f - skill) * .05f * to.magnitude); Swing(to.normalized, 2.2f + 4f * skill, dt); firing = Vector3.Angle(aim, f.Middle - Pivot) < 3f + 60f * f.Radius / Mathf.Max(3f, to.magnitude); } }
                if ((turnTold -= dt) <= 0f) { turnTold = .1f; if (!Run.Host || Run.Net != null) Request("turn", firing ? 1 : 0, aim, "", man); }
            }
            if (man == null) firing = false; shotRest -= dt; if (firing && shotRest <= 0f) { shotRest = .13f; barrel ^= 1; Fire(man, mine); } fired = firing; Prop p; if (Run.Quiet || !props.TryGetValue("turret", out p) || p.Rig == null) return;
            var q = Aimed_; var rig = p.Rig; if (rig.Model.AimBone >= 0 && rig.Model.MostPitch > 30f) { rig.Root.SetPositionAndRotation(p.At, Quaternion.LookRotation(PitNav.Flat(aim).normalized)); rig.LookAt = Pivot + aim * 30f; } else rig.Root.SetPositionAndRotation(Pivot + q * (Vector3.down * High), q); rig.Glow = man == null ? 1.3f + .3f * Mathf.Sin(Run.Clock * 5f) : 1f;
        }
        void Swing(Vector3 to, float quick, float dt) { float flat = new Vector2(to.x, to.z).magnitude, pitch = Mathf.Clamp(Mathf.Atan2(to.y, flat) * Mathf.Rad2Deg, -38f, 68f), yaw = Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg; aim = Vector3.Slerp(aim, Quaternion.Euler(-pitch, yaw, 0f) * Vector3.forward, 1f - Mathf.Exp(-quick * dt)).normalized; }
        PitFoe Quarry(PitBody man) { PitFoe best = null; float least = 1e9f; foreach (var f in Run.Foes) { if (f.Dead || f.Is(PitMood.Hidden)) continue; float d = Vector3.Distance(f.Middle, Pivot) + Vector3.Angle(aim, f.Middle - Pivot) * .25f; if (d < least) { least = d; best = f; } } return best; }
        void Fire(PitBody man, bool mine)
        {
            var from = Muzzle(barrel); var goal = Pivot + aim * 85f; var way = (goal - from).normalized; var to = goal; Prop p; if (props.TryGetValue("turret", out p)) p.Rig?.Play("fire", 1.4f); if (mine)
            {
                PitFoe f = null; var near = from; var next = from; for (float s = 0f; s < 85f && f == null; s += 2.4f) { near = from + way * s; next = near + way * 2.4f; f = Run.FoeOnWay(near, next, .5f, null); } /* a long line is looked at in short pieces: FoeOnWay only tries five places of it */ if (f != null) { Vector3 at; int shape = f.ShapeOnWay(near, next, .5f, out at); if (shape < 0) at = f.Middle; Run.Strike(f, shape, 30f, at, way, man, 1.5f, PitPain.Shot, .25f); to = at; } if (man is PitSelf) for (int h = 0; h < 2; h++) PitSelf.Buzz(h, .45f, .05f);
            }
            if (Run.Quiet) return; Run.Sound.Play("turret_fire", from, man is PitSelf ? .8f : .6f); float far = Vector3.Distance(from, to); int n = Mathf.Clamp((int)(far / 4f), 2, 9); Run.Fx.Pop(PitBit.Star, from, .5f, .2f, .08f, sun); for (int i = 1; i <= n; i++) { float k = i / (float)n; Run.Fx.Pop(PitBit.Ring, Vector3.Lerp(from, to, k), .15f + .25f * k, .4f + .5f * k, .14f + .08f * k, Fade(barrel == 0 ? orange : gold, .85f)); } Run.Fx.Line(from, to, .09f, .09f, Fade(cream, .6f)); if (far < 84f) Run.Fx.Pop(PitBit.Star, to, .5f, 1.4f, .12f, sun);
        }
        /// <summary>The van does not move, the dust does: past you, front to back.</summary>
        void Streaks() { if (Run.Quiet) return; for (int i = 0; i < 2; i++) { var at = Run.Eye + new Vector3(Run.Fx.R(-14f, 14f), Run.Fx.R(-7f, 9f), Run.Fx.R(6f, 26f)); if (Mathf.Abs(at.x - Run.Eye.x) < 2.2f && Mathf.Abs(at.y - Run.Eye.y) < 2.2f) continue; Run.Fx.Line(at, at + Vector3.back * 3.2f, .03f, .3f, Fade(cream, .4f)); } }
        void DrawRide(PitFx fx, float beat)
        {
            if (!ride) return; for (int h = 0; h < 2; h++) if (gunner < 0) Face(fx, GripAt(h) + (Run.Eye - GripAt(h)).normalized * .1f, .16f + .04f * beat, PitBit.Ring, gold); if (Me == null || gunner != Me.Index) return;
            var c = Pivot + aim * 14f; Face(fx, c, .42f, PitBit.Ring, Fade(fired ? red : gold, .9f)); Face(fx, c, .07f, PitBit.Disc, Fade(cream, .9f)); foreach (var f in Run.Foes) if (!f.Dead && f.Brain is SpaceRock) { float far = Vector3.Distance(f.Pos, Pivot); if (far > 80f) continue; var d = (f.Pos - Run.Eye).normalized; bool close = far < 26f; Face(fx, Run.Eye + d * 9f, close ? .9f + .2f * beat : .42f, PitBit.Ring, close ? Fade(red, .8f) : Fade(gold, .7f)); } /* gold: this stone is coming for you, the others are only scenery */
        }

        // ---------------------------------------------------------------- 11: drums made of moons

        const int Seven = 7; const float Stick = .34f; sealed class Kit { public PitBody Who; public Vector3 At; public readonly PitRig[] Rigs = new PitRig[Seven]; public readonly float[] Lit = new float[Seven]; } readonly List<Kit> kits = new List<Kit>(); bool drums; readonly Vector3[] tipWas = new Vector3[2], tipA = new Vector3[2], tipB = new Vector3[2]; readonly bool[] tipHad = new bool[2]; readonly float[] moonRest = new float[Seven]; float fakeHit; static readonly Color[] MoonInk = { orange, gold, mint, new Color(1f, .5f, .7f), new Color(.6f, .8f, 1f), cream, new Color(.8f, .6f, 1f) };
        static Vector3 MoonAt(Kit k, int i) { float a = (i - 3) * 27f * Mathf.Deg2Rad; return k.At + new Vector3(Mathf.Sin(a) * .82f, 1.0f + (i % 2 == 0 ? 0f : .2f), Mathf.Cos(a) * .82f); } static float MoonWide(int i) { return .21f + .018f * (3 - Mathf.Abs(i - 3)); }
        void Moons(bool on)
        {
            foreach (var k in kits) foreach (var r in k.Rigs) r?.Dispose(); kits.Clear(); if (drums && Me != null && !Me.Down) Me.Tools.Wake(); drums = on; tipHad[0] = tipHad[1] = false; if (!on) return; var seat = Place("seat"); for (int n = 0; n < Run.Bodies.Count; n++)
            {
                var b = Run.Bodies[n]; if (!b.Here) continue; var k = new Kit { Who = b, At = seat + Vector3.right * ((n + 1) / 2 * (n % 2 == 0 ? 3.4f : -3.4f)) }; kits.Add(k); solids.Add(Box(k.At + Vector3.down * .15f, 0f, new Vector3(3f, .3f, 3f))); for (int s = 0; s < 4; s++) { var d = Quaternion.Euler(0f, s * 90f, 0f) * Vector3.forward; solids.Add(Box(k.At + d * 1.25f + Vector3.up * 1.2f, s * 90f, new Vector3(2.7f, 2.4f, .1f))); } if (b.Owned) { b.Place(k.At + Vector3.up * .04f, 0f); if (b == Me && !Me.Down) Me.Tools.Stow(); } if (Run.Quiet) continue;
                for (int i = 0; i < Seven; i++) { var m = Run.Prop("drumoon_" + "abc"[i % 3]); if (m == null) continue; var r = k.Rigs[i] = new PitRig(m, Run.Stage, "Moon drum"); r.Root.localScale = Vector3.one * (2f * MoonWide(i) / Mathf.Max(.2f, m.Size)); r.Root.SetPositionAndRotation(MoonAt(k, i), Quaternion.Euler(0f, 180f + i * 30f, 0f)); r.Light = Color.white; r.Tint = Color.Lerp(Color.white, MoonInk[i], .45f); r.Step(0f); }
            }
        }
        void Drumming(float dt)
        {
            if (!drums) return; for (int i = 0; i < Seven; i++) moonRest[i] -= dt; foreach (var k in kits) for (int i = 0; i < Seven; i++) { k.Lit[i] = Mathf.Max(0f, k.Lit[i] - dt * 2.5f); var r = k.Rigs[i]; if (r == null) continue; r.Glow = 1.1f + 1.5f * k.Lit[i]; r.Root.position = MoonAt(k, i) + new Vector3(0f, .015f * Mathf.Sin(Run.Clock * 1.3f + i), 0f) + PitNav.Flat(MoonAt(k, i) - k.At).normalized * (.05f * k.Lit[i]); r.Step(dt); }
            foreach (var k in kits)
            {
                if (!k.Who.Owned || !k.Who.Standing) continue; var you = k.Who as PitSelf; if (you == null) { if ((fakeHit -= dt) < 0f) { fakeHit = UnityEngine.Random.value < .15f ? 2.4f : .3f; Strike_(UnityEngine.Random.Range(0, Seven), .7f, -1, k.Who); } continue; }
                for (int h = 0; h < 2; h++)
                {
                    var hand = you.Hands[h]; if (!hand.Tracked) { tipHad[h] = false; continue; } var from = hand.At - hand.Up * .02f; var way = (hand.Up * .55f + hand.Forward).normalized; var now = from + way * Stick; tipA[h] = from - way * .07f; tipB[h] = now; if (tipHad[h]) { float speed = (now - tipWas[h] - you.Velocity * dt).magnitude / Mathf.Max(.001f, dt); if (speed > .6f && speed < 45f) for (int i = 0; i < Seven; i++) { if (moonRest[i] > 0f) continue; var c = MoonAt(k, i); float w = MoonWide(i) + .03f; if ((tipWas[h] - c).sqrMagnitude < w * w) continue; var d = now - tipWas[h]; float t = Mathf.Clamp01(Vector3.Dot(c - tipWas[h], d) / Mathf.Max(1e-6f, d.sqrMagnitude)); if ((tipWas[h] + d * t - c).sqrMagnitude > w * w) continue; Strike_(i, Mathf.InverseLerp(.6f, 6f, speed), h, you); } } tipWas[h] = now; tipHad[h] = true;
                }
            }
        }
        void Strike_(int i, float hard, int hand, PitBody by) { moonRest[i] = .09f; if (hand >= 0) PitSelf.Buzz(hand, .35f + .5f * hard, .05f); if (by is PitSelf) Moon(i, by.Index, hard, true); Request("moon", i, new Vector3(hard, 0f, 0f), "", by); }
        /// <summary>Every machine: a moon was hit (who &gt;= 0), or a planet far out there answers (-1).</summary>
        void Moon(int i, int who, float hard, bool own = false)
        {
            if (i < 0 || i >= Seven || who >= 0 && !own && Me != null && who == Me.Index) return; if (who < 0) { if (Run.Quiet) return; var way = Quaternion.Euler(-16f - 7f * (i % 3), (i - 3) * 19f, 0f) * Vector3.forward; var at = Place("seat") + way * 95f; Run.Sound?.Play("moon_" + (i + 1), Place("seat") + way * 9f, .5f + .4f * hard); Run.Fx.Pop(PitBit.Star, at, 5f, 15f, .35f, Color.Lerp(MoonInk[i], Color.white, .5f)); Run.Fx.Pop(PitBit.Ring, at, 6f, 30f + 14f * hard, .9f, MoonInk[i]); Run.Fx.Pop(PitBit.Ring, at, 3f, 18f, .6f, cream); return; }
            foreach (var k in kits) { if (k.Who.Index != who) continue; k.Lit[i] = 1f; k.Rigs[i]?.Play("hit"); var at = MoonAt(k, i); Run.Sound?.Play("moon_" + (i + 1), at, .5f + .5f * hard); if (!Run.Quiet) { Run.Fx.Pop(PitBit.Ring, at, MoonWide(i) * 1.1f, MoonWide(i) * (2.6f + hard), .25f, MoonInk[i]); if (hard > .4f) Run.Fx.Burst(PitBit.Star, at, 3 + (int)(hard * 5f), 2.2f, .06f, .6f, MoonInk[i], 0f); } }
        }
        void DrawMoons(PitFx fx)
        {
            if (!drums) return; foreach (var k in kits) { Flat(fx, k.At + Vector3.up * .01f, 1.25f, PitBit.Ring, Fade(gold, .6f)); Flat(fx, k.At, 1.2f, PitBit.Disc, new Color(.10f, .07f, .20f, .55f)); } for (int h = 0; h < 2; h++) { if (!tipHad[h]) continue; Vector3 a = tipA[h], b = tipB[h], side = Vector3.Cross(b - a, Run.Eye - (a + b) * .5f).normalized; for (int k = 0; k < 2; k++) { float w = k == 0 ? .017f : .010f; var c = k == 0 ? new Color(.08f, .05f, .12f, 1f) : h == 0 ? gold : mint; var lift = (Run.Eye - b).normalized * (.002f * k); fx.Quad(a - side * w + lift, b - side * w * .7f + lift, b + side * w * .7f + lift, a + side * w + lift, PitBit.Disc, c); } Face(fx, b, .022f, PitBit.Disc, Color.white); }
        }

        /// <summary>Host: what was played since the last answer, and when.</summary>
        struct Note_ { public float At, Hard; public int Drum; } readonly List<Note_> phrase = new List<Note_>(); int played; float sinceHit = 99f; void Played(int drum, float hard) { played++; if (phrase.Count < 12) phrase.Add(new Note_ { At = Run.Clock, Drum = drum, Hard = hard }); sinceHit = 0f; }
        /// <summary>Call and answer: a pause of a second, and the planets play back what you played, in your rhythm. Whoever does not play hears them ask. Nothing can go wrong.</summary>
        IEnumerator Planets(float seconds)
        {
            phrase.Clear(); sinceHit = 0f; int answers = 0; float ask = 6f; for (float t = 0f; t < seconds || t < seconds + 8f && phrase.Count > 0; t += Dt)
            {
                sinceHit += Dt; if (phrase.Count > 0 && (sinceHit > .95f || phrase.Count >= 12))
                {
                    var tune = phrase.ToArray(); phrase.Clear(); answers++; ask = 9f; float start = tune[0].At, at = 0f; foreach (var n in tune) { float due = Mathf.Min(n.At - start, at + 1.2f); if (due > at) { yield return due - at; t += due - at; at = due; } Tell("moon", n.Drum, -1, new Vector3(n.Hard, 0f, 0f)); } if (answers == 1) { yield return .6f; Slam("THEY HEARD YOU", "PLAY SOME MORE"); } sinceHit = 0f; ask = 9f; yield return .4f; t += .4f; continue;
                }
                if ((ask -= Dt) < 0f) { ask = 9f; int[] call = { 0, 2, 4, 6 }; foreach (int i in call) { Tell("moon", i, -1, new Vector3(.8f, 0f, 0f)); yield return .28f; t += .28f; } } yield return null;
            }
        }
    }
}
#endif
