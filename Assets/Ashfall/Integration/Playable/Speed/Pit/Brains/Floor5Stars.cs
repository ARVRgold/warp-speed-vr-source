#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>PEARL CLUTCHER, the oyster diva: her pearl is the mirror ball of the drowned ballroom. The question: high or low? The answer: golden curtains of light hang high, dive under them; pink ones stand low, swim over them. When she has no breath left the pearl glows red: shoot it, or take it in both hands and pull.</summary>
    internal sealed class PearlClutcher : SeaBrain
    {
        internal const int WordPull = 31; int pulls, turn; float turned; Action<PitFx> light; readonly float[] burnt = new float[8]; internal int Curtains = 2; internal bool Hot_ { get { return Doing("hot") || Doing("pulled") || Doing("lost"); } } internal override float Shy { get { return 8f; } } internal override bool Worth { get { return Hot_ || Me.Is(PitMood.Open); } }
        internal override void Setup() { Rooted = true; Me.Hp = Me.Most *= 1.3f; Me.TurnRate = 36f; Stagger = 0f; Me.Heft = 20f; Guts = PitBit.Ring; GutsInk = SeaShots.Pearly; GutsCount = 40; On("throw", "fire", Bowl); On("sing", "shock", Note); if (!Run.Quiet) { light = Draw; Fx.Extra += light; } }
        internal override void Gone() { if (light != null) Run.Fx.Extra -= light; }
        /// <summary>Whoever stays far off gets the pearl faster: two and a half seconds on the way, wherever that is in her ballroom.</summary>
        float Pace(Vector3 at) { return Mathf.Max(SeaShots.Ball.Speed, Vector3.Distance(Me.Middle, at) / 2.4f); }
        void Bowl() { var from = Me.Rig.Point("pearl"); Run.Shots.Fire(SeaShots.Ball, from, (Me.Aim - from).normalized * Pace(Me.Aim), Me, Me.Target).Power = Me.Might; if (!Run.Quiet) Fx.Pop(PitBit.Star, from, .1f, .35f, .1f, SeaShots.Pearly); }
        /// <summary>She sings at somebody she cannot get at (far away, above her, behind a chandelier): there the water starts to boil. Every machine hears the song and hurts its own.</summary>
        bool Away(PitBody t) { return t != null && (Vector3.Distance(t.Chest, Me.Middle) > 20f || !Run.Floor.Clear(Me.Rig.Point("pearl"), t.Chest)); }
        void Boil() { for (int i = 0; i < (Run.Level.Melee > 1 ? 3 : 2); i++) { var t = T; if (t == null) return; float fuse = 1.15f * Run.Level.Tell + .5f * i; var at = t.Chest + Vector3.ClampMagnitude(t.Velocity, 4f) * (i == 1 ? .1f : fuse * .8f * Run.Level.Lead) + (i < 2 ? Vector3.zero : Vector3.up * 1.5f); if (Run.Water.On) at.y = Mathf.Min(at.y, Run.Water.Top - .3f); Run.Hazards.Burst(at, 2.5f, fuse, 11f, 3f, PitPain.Noise, SeaShots.Pearly); } }
        /// <summary>The high note: two fans of bubble rings, one high, one low, with gaps to swim through.</summary>
        void Note() { if (Away(T)) Boil(); var from = Me.Rig.Point("mouth"); var d = Me.Aim - from; Me.Say("_do"); for (int k = 0; k < 2; k++) for (int i = 0; i < 6 - k; i++) { float a = (i - (5 - k) * .5f) * 19f; var way = Quaternion.AngleAxis(a, Vector3.up) * (d.normalized + Vector3.up * (k == 0 ? -.06f : .2f)).normalized; Run.Shots.Fire(SeaShots.Rings, from, way * SeaShots.Rings.Speed, Me, Me.Target); } if (!Run.Quiet) Fx.Pop(PitBit.Ring, from, 1f, 6f, .5f, SeaShots.Foam); }
        protected override IEnumerator Enter() { yield return Do("spawn"); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } turn++; float hurt = 1f - Me.Share; Me.Act("open", 1f); yield return Still(.6f); Me.Say("_tell"); Run.Glint(Me, "pearl", false); yield return Still(.7f);
            Me.Act("beams", 1f, true); yield return Still(hurt > .5f ? 9f : 7.5f); Me.Rest(); yield return Still(.5f);
            int balls = hurt > .66f ? 4 : hurt > .33f ? 3 : 2; for (int i = 0; i < balls && T != null; i++) { float want = Mathf.Max(.75f, .95f * Run.Level.Tell); for (float t = 0f; t < .3f; t += Dt) { Me.Face(T.Feet); yield return null; } Me.Act("throw", .55f / want, true, Ahead(Pace(T.Chest), .7f)); Run.Glint(Me, "hand1", true); for (float t = 0f; t < want + .3f; t += Dt) { if (T != null) Me.Face(T.Feet); yield return null; } }
            if ((hurt > .25f || Away(T)) && T != null) { Me.Rest(); yield return Still(.4f); Me.Act("sing", .8f / Mathf.Max(1f, 1.2f * Run.Level.Tell), false, T.Chest); Me.Say("_tell"); Run.Glint(Me, "mouth", false); yield return Still(2.2f); }
            Hold(PitMood.Open, true); pulls = 0; Me.Act("hot", 1f, true); for (float t = 0f; t < 6.5f + (Run.Quiet ? 0f : .8f); t += Dt) { if (T != null) Me.Face(T.Feet); if (pulls >= 3) { Me.Act("lost", 1f, true); yield return Still(4.5f); break; } yield return null; } Hold(PitMood.Open, false); Me.Act("closed", 1f, true); yield return Still(.7f); Me.Rest();
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) || Hot_ ? 1.1f : .4f; }
        internal override void Heard(int word, PitBody from) { if (word != WordPull || !Hot_ || Doing("lost")) return; pulls++; Me.Wound(Me.Most * .05f, Me.Rig.Point("pearl"), Vector3.zero, PitPain.Bash, from == null ? -1 : from.Index, 0f); Me.Act("pulled", 1f, true); }
        /// <summary>Which way curtain i points now, and whether it is one of the high ones.</summary>
        float Way(int i, out bool high) { high = i % 2 == 0; return first + (turned - 48f) * (high ? 1f : -.82f) + (high ? 0f : 41f) + (i / 2) * 360f / Mathf.Max(1, (Count + 1) / 2); } int Count { get { return Me.Share < .5f ? 4 : Curtains; } } const float Turning = 19f;
        float first; internal override void Began(string clip) { if (clip == "beams") { turned = 0f; var t = T; first = t == null ? 40f : Mathf.Atan2(t.Chest.x - Me.Pos.x, t.Chest.z - Me.Pos.z) * Mathf.Rad2Deg; for (int i = 0; i < burnt.Length; i++) burnt[i] = 1.3f; } base.Began(clip); }
        internal override void Frame(float dt)
        {
            if (Me.Dead) return; if (!Run.Quiet) { if (Hot_) Beacon(Me.Rig.Point("pearl"), .7f, dt); Me.Rig.Glow = Hot_ ? 1.8f : 1f; } if (Hot_ && !Doing("lost")) Yank(); if (!Doing("beams")) return; float t0 = Me.Rig.Action == "beams" ? dt : 0f; age += t0; turned += Turning * dt * Mathf.Clamp01(age - .9f);
            var from = Me.Rig.Point("pearl"); foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing || (burnt[b.Index] -= dt) > 0f) continue; var d = b.Chest - from; float far = PitNav.Flat(d).magnitude; if (far < 1f) continue; float at = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, wide = Mathf.Atan2(.38f, far) * Mathf.Rad2Deg; for (int i = 0; i < Count; i++) { bool high; float w = Way(i, out high); if (Mathf.Abs(Mathf.DeltaAngle(w, at)) > wide || !Covers(high, b, from, far) || !Run.Floor.Clear(from, b.Chest)) continue; burnt[b.Index] = .9f; b.Hurt(10f, from, PitPain.Fire, Vector3.zero); break; }
            }
        }
        float age; static bool Covers(bool high, PitBody b, Vector3 from, float far) { return high ? b.Head.y - from.y > -.1f * far : b.Feet.y - from.y < -.02f * far; }
        /// <summary>For test players: must it dive (-1) or climb (1) now?</summary>
        internal int Escape(PitBody b) { if (!Doing("beams") || Me.Dead) return 0; var from = Me.Rig.Point("pearl"); var d = b.Chest - from; float far = PitNav.Flat(d).magnitude, at = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; for (int i = 0; i < Count; i++) { bool high; float w = Way(i, out high), speed = high ? Turning : -Turning * .82f, gap = Mathf.DeltaAngle(w, at) / speed; if (gap > -.3f && gap < 1.6f && Covers(high, b, from, far)) return high ? -1 : 1; } return 0; }
        // Two hands (or one) on the pearl, close them, pull it away from her.
        readonly Vector3[] held = new Vector3[2]; readonly bool[] holds = new bool[2]; void Yank()
        {
            var at = Me.Rig.Point("pearl"); foreach (var b in Run.Bodies) { var you = b as PitSelf; if (you == null || !b.Standing) continue; for (int h = 0; h < 2; h++) { var hand = you.Hands[h]; var off = hand.At - b.Chest; if (hand.Grip < .5f) { holds[h] = false; continue; } if (!holds[h]) { if (hand.GripDown && Vector3.Distance(hand.At, at) < 1.25f) { holds[h] = true; held[h] = off; PitSelf.Buzz(h, .6f, .08f); } continue; } if (Vector3.Dot(off - held[h], (b.Chest - at).normalized) < .24f) continue; holds[h] = false; PitSelf.Buzz(h, 1f, .15f); if (Run.Host) Heard(WordPull, b); else Run.Net?.Word(Me, WordPull); } }
        }
        void Draw(PitFx fx)
        {
            if (Me.Dead || !Doing("beams")) return; var from = Me.Rig.Point("pearl"); float on = Mathf.Clamp01(age * 1.2f); for (int i = 0; i < Count; i++) { bool high; float w = Way(i, out high); var way = Quaternion.Euler(0, w, 0) * Vector3.forward; const float far = 40f; var end = from + way * far; float low = high ? -.1f * far : -.55f * far, top = high ? .55f * far : -.02f * far; var ink = high ? new Color(1f, .86f, .35f, .30f * on) : new Color(1f, .45f, .82f, .30f * on); var side = Vector3.Cross(Vector3.up, way); for (int k = -1; k <= 1; k += 2) { var s = side * (.16f * k); fx.Fill(from + s * .2f, end + Vector3.up * low + s, end + Vector3.up * top + s, from + s * .2f + Vector3.up * .02f, ink); } ink.a = .85f * on; var edge = Vector3.up * (high ? low : top); fx.Cord(from, end + edge, .06f, ink, Run.Eye); }
        }
    }

    /// <summary>THE ANGLER, talent agent. Act one: only his lure is to be seen, a golden microphone that asks you to come; hit it, and when the teeth flash, get aside. Act two: he sucks in everything; knock the red mines loose and let him swallow them. Then he swallows you.</summary>
    internal sealed class Angler : SeaBrain
    {
        internal int Act_ = 1, Chokes; internal bool Shown_, Asleep, Eats; internal Vector3 EatAt; internal override bool Dozes { get { return Asleep || Eats; } } internal Quaternion EatTurn = Quaternion.identity; /* while he swallows, every machine moves him before its own player's eyes (DeepCutsMaw.cs) */ Vector3 to; float speed = 3f, lit, lureHurt; bool face = true, still; Action<PitFx> glow; readonly PitBlow bite = new PitBlow { Damage = 24f, Push = 6f, Pain = PitPain.Bash, Stoppable = false, Sound = "thump" }; internal override float Shy { get { return 9f; } } internal override bool Worth { get { return true; } }
        internal override void Setup() { Me.Flying = Me.Keel = true; Drives = Rooted = Fireproof = true; Stagger = 0f; Me.Heft = 40f; Me.TurnRate = 60f; Guts = PitBit.Ring; GutsInk = SeaShots.Brass; to = Me.Pos; if (!Run.Quiet) { glow = Draw; Fx.Extra += glow; } }
        internal override void Gone() { if (glow != null) Run.Fx.Extra -= glow; Run.Water.Flow = null; }
        protected override IEnumerator Enter() { yield break; }
        Bounds Sea { get { var r = Run.Floor.Rooms[Mathf.Clamp(Me.Room, 0, Run.Floor.Rooms.Count - 1)].Boxes[0]; return r; } }
        void Go(Vector3 at, float fast, bool look = true) { var s = Sea; at.x = Mathf.Clamp(at.x, s.min.x + 6f, s.max.x - 6f); at.z = Mathf.Clamp(at.z, s.min.z + 6f, s.max.z - 6f); at.y = Mathf.Clamp(at.y, s.min.y + 4.2f, s.max.y - 5f); to = at; speed = fast; face = look; }
        internal override void Drive(float dt)
        {
            if (Asleep) return; if (!still) { var d = to - Me.Pos; float v = Mathf.Min(speed, d.magnitude * 1.8f + .2f); Me.Pos = Vector3.MoveTowards(Me.Pos, to, v * dt); if (!face && d.sqrMagnitude > 1f) Me.Face(to); } if (face && T != null) Me.Face(T.Chest);
        }
        protected override IEnumerator Life() { if (Asleep || T == null) { yield return .3f; yield break; } if (Act_ == 1) yield return First(); else if (Act_ == 2) yield return Second(); else yield return .5f; }
        // ---- act one
        IEnumerator First()
        {
            // Far out in the dark; then the light comes from a side where one is not looking.
            float a = Mathf.Atan2(T.Look.x, T.Look.z) * Mathf.Rad2Deg + (Chance(.5f) ? 1f : -1f) * Rnd(20f, 75f); Me.Act("swim", 1f, true); for (float t = 0f; t < 2.2f && T != null; t += Dt) { Go(T.Chest + Quaternion.Euler(0, a, 0) * Vector3.forward * 26f + Vector3.up * 3f, 11f); yield return null; }
            lureHurt = 0f; Me.Act("lure", 1f, true); if (T != null) Run.Script?.Tell("sound", 80, 0, Me.Rig.Point("lure"), "lure_call"); float stay = Me.Share > .8f ? 6f : Rnd(4f, 5.5f); for (float t = 0f; t < stay && T != null; t += Dt) { Go(T.Chest + Quaternion.Euler(0, a, 0) * Vector3.forward * 14f + Vector3.up * (-1.6f + .5f * Mathf.Sin(t * 1.4f)), t < 1.4f ? 12f : 4f); if (lureHurt > Me.Most * .055f) { yield return Dazed(3.6f); yield break; } yield return null; } if (T == null) yield break;
            // The teeth.
            float want = Mathf.Max(1f, 1.15f * Run.Level.Tell) + (Watched ? 0f : .35f); Me.Say("_tell"); Hold(PitMood.Hot, true); Me.Act("snap", .5f / (want + .42f), true, T.Chest); bool shown = false; var goal = T.Chest; for (float t = 0f; t < want; t += Dt) { if (T != null && t < want - .3f) goal = T.Chest; Go(goal + (Me.Pos - goal).normalized * 13.5f, 4f, t < want - .3f); if (!shown && t > want - .4f) { shown = true; Run.Glint(Me, "mouth", false); } yield return null; }
            swept = 0; var way = (goal - Me.Pos).normalized; for (float t = 0f; t < .95f; t += Dt) { Go(Me.Pos + way * 8f, 13f, false); if (t > .85f) Hold(PitMood.Hot, false); yield return null; } Hold(PitMood.Hot, false); Me.Act("turn", 1f); for (float t = 0f; t < 1.4f; t += Dt) { Go(Me.Pos + way * 8f + Vector3.up * 2f, 8f, false); yield return null; }
        }
        IEnumerator Dazed(float seconds) { Hold(PitMood.Open, true); Hold(PitMood.Hot, false); still = true; Me.Act("stun", 1f, true); Me.Say("_hurt"); yield return Still(seconds); still = false; Hold(PitMood.Open, false); Me.Rest(); }
        // ---- act two
        internal Vector3 Post; IEnumerator Second()
        {
            Me.Act("swim", 1f, true); for (float t = 0f; t < 6f && Vector3.Distance(Me.Pos, Post) > 1.5f; t += Dt) { Go(Post, 9f); yield return null; } Go(Post, 3f); double at = Next(16, 0f) - 4; if (Until(at) < .9f) at += 16; if (Until(at) > 9f) at = Next(1, 2.5f); while (Until(at) > 1.1f) { Go(Post, 3f); yield return null; }
            // One second of warning: his chest swells, the water streaks. Then everything goes his way.
            Me.Say("_tell"); Me.Act("roar", 1.8f / 1.1f, true); yield return Still(1.05f); Me.Act("inhale", 1f, true); Hold(PitMood.Hot, true); int had = Chokes; for (float t = 0f; t < 6.2f; t += Dt) { if (Chokes != had) { Hold(PitMood.Hot, false); Run.Script?.Tell("sound", 100, 0, Me.Rig.Point("mouth"), "boom"); Me.Wound(Me.Most * .16f, Me.Rig.Point("throat"), Vector3.zero, PitPain.Bash, 0, 0f); if (Chokes >= 3) { Act_ = 3; Me.Act("choke", 1f, true); yield return Still(2.4f); Me.Rest(); yield break; } Hold(PitMood.Open, true); Me.Act("choke", 1f, true); yield return Still(4f); Hold(PitMood.Open, false); Me.Rest(); yield break; } yield return null; } Hold(PitMood.Hot, false); Me.Rest();
            // In between he spits.
            yield return Still(1f); if (T != null) { Me.Act("snap", .5f / 1.1f, true, T.Chest); Run.Glint(Me, "mouth", true); yield return Still(1.1f); Run.Script?.Tell("spit", Me.Id, 0, T.Chest); yield return Still(1.4f); }
        }
        internal void Spit(Vector3 at) { var from = Me.Rig.Point("mouth"); var d = (at - from).normalized; Me.Say("_do"); for (int i = -2; i <= 2; i++) Run.Shots.Fire(SeaShots.Rings, from, Quaternion.AngleAxis(i * 13f, Vector3.up) * d * SeaShots.Rings.Speed, Me, Me.Target); }
        /// <summary>Host: a mine went down.</summary>
        internal bool Swallows(Vector3 at) { return Act_ == 2 && Doing("inhale") && Vector3.Distance(at, Me.Rig.Point("mouth")) < 3f; } internal void Choke() { Chokes++; }
        internal bool Sucks { get { return Doing("inhale") && !Me.Dead; } }
        /// <summary>Nobody has to know how: the script helps after a while.</summary>
        internal void Ease() { if (Act_ == 1) Me.Wound(Me.Most * .08f, Me.Rig.Point("lure"), Vector3.zero, PitPain.Bash, -1, 0f); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (Act_ == 1 && OnWeak(at)) lureHurt += amount; float floor = Act_ == 1 ? .64f : .1f; amount = Mathf.Min(amount, Mathf.Max(0f, Me.Hp - floor * Me.Most)); if (Act_ == 1 && Me.Hp - amount <= .645f * Me.Most) { Act_ = 2; Hold(PitMood.Hot, false); Me.Rethink(Change()); } return amount; }
        IEnumerator Change() { still = true; Me.Act("stun", 1f, true); yield return Still(2f); still = false; Me.Act("roar", 1f, false); yield return Still(1.8f); }
        internal override bool LastStand(int by) { Me.Hp = 1f; return true; }
        internal override float Factor(int shape, PitPain pain, PitBody by) { bool weak = shape >= 0 && shape < Me.Model.Hits.Length && Me.Model.Hits[shape].Kind == PitHitKind.Weak; if (Act_ == 1 || !Me.Is(PitMood.Open)) return weak ? 1f : Me.Is(PitMood.Open) ? 1f : .3f; return 1.2f; }
        internal override void Began(string clip) { if (clip == "snap") swept = 0; if (clip == "inhale" && !Run.Quiet) Run.Sound.Play("angler_inhale", Me.Rig.Point("mouth"), 1f); }
        Vector3 Stream(Vector3 at) { var mouth = Me.Rig.Point("mouth"); var d = mouth - at; float far = d.magnitude; return far < 1f || far > 60f ? Vector3.zero : d / far * Mathf.Lerp(1.75f, .9f, far / 45f); }
        /// <summary>He is as big as a bus and pushes the water aside: whoever gets in his way is carried past him, never through him.</summary>
        Vector3 Wake(Vector3 at) { Vector3 a = Me.Pos - Me.Front * 5.5f, b = Me.Pos + Me.Front * 3.2f, way = b - a; var d = at - (a + way * Mathf.Clamp01(Vector3.Dot(at - a, way) / way.sqrMagnitude)); float far = d.magnitude; return far > 4.8f ? Vector3.zero : (far < .2f ? Vector3.up : d / far) * Mathf.Lerp(9f, 0f, far / 4.8f); }
        Vector3 Waters(Vector3 at) { return Sucks ? Stream(at) : Me.Is(PitMood.Hidden) ? Vector3.zero : Wake(at); }
        System.Func<Vector3, Vector3> stream; float eaten;
        internal override void Frame(float dt)
        {
            if (Me.Dead) { if (Run.Water.Flow != null) Run.Water.Flow = null; return; } if (Eats) { Run.Water.Flow = null; lit = Mathf.MoveTowards(lit, 1f, dt); Me.Rig.Light = new Color(.9f, .92f, 1f) * lit; Me.Rig.Root.SetPositionAndRotation(EatAt, EatTurn); return; } bool guest = !Run.Host; if (guest) { if (Doing("inhale") || Doing("roar") || Doing("choke")) Act_ = Mathf.Max(Act_, 2); } bool teeth = Doing("snap"), sucks = Sucks; Tip(dt); float want = Act_ >= 2 || Me.Is(PitMood.Open) || Doing("stun") ? 1f : teeth ? .75f : .07f; lit = Mathf.MoveTowards(lit, want, dt * (want > lit ? 2.6f : 1f)); Me.Rig.Light = new Color(.9f, .92f, 1f) * lit; if (stream == null) stream = Waters; Run.Water.Flow = stream; eaten -= dt;
            if (teeth && Me.Rig.ActionTime > .36f || sucks) foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; var m = Me.Rig.Point("mouth"); if (sucks) { if (eaten < 0f && Vector3.Distance(b.Chest, m) < 3.4f) { eaten = 1.6f; b.Hurt(16f, m, PitPain.Bash, PitNav.Flat(b.Chest - m).normalized * 9f); } } else Sweep(m - Me.Front * 1.5f, m, 1.9f, bite); }
            if (Run.Quiet) return; if (sucks && (streak -= dt) < 0f) { streak = .02f; var m = Me.Rig.Point("mouth"); for (int i = 0; i < 2; i++) { var at = Run.Eye + Run.Fx.Sphere() * 9f; if (at.y > Run.Water.Top) continue; Fx.Line(at, at + (m - at).normalized * 1.3f, .035f, .35f, new Color(.7f, .95f, 1f, .5f)); } } if (Act_ == 1) Beacon(Me.Rig.Point("lure"), .5f, dt); else if ((smoke -= dt) < 0f) { smoke = .3f; Fx.Burst(PitBit.Ring, Me.Rig.Point("mouth") + Vector3.up * .8f, 1, .4f, .16f, 2.4f, SeaShots.Foam, -1.5f); }
        }
        float streak, smoke; void Tip(float dt) { var t = T; float to2 = 0f; if (t != null) { var d = t.Chest - Me.Pos; to2 = Mathf.Clamp(-Mathf.Asin(Mathf.Clamp(d.y / Mathf.Max(1f, d.magnitude), -1f, 1f)) * Mathf.Rad2Deg, -24f, 24f); } Lean = Mathf.Lerp(Lean, to2, 1f - Mathf.Exp(-2f * dt)); }
        void Draw(PitFx fx)
        {
            if (Me.Dead || Me.Is(PitMood.Hidden)) return; var at = Me.Rig.Point("lure"); float b = .5f + .5f * Mathf.Sin(Me.Age * 3f); var r = Run.Gaze * Vector3.right; var u = Run.Gaze * Vector3.up; void Face(Vector3 p, float w, PitBit cell, Color ink) { fx.Quad(p - r * w - u * w, p - r * w + u * w, p + r * w + u * w, p + r * w - u * w, cell, ink); } /* In act one it is the only light of the sea: as big from afar as from near, and hot in front of the microphone itself. */ float far = Vector3.Distance(at, Run.Eye), grow = Mathf.Clamp(far / 13f, 1f, 2.2f), power = Eats ? Mathf.InverseLerp(4f, 10f, far) /* no edge of light across his face as he comes over you */ : Act_ == 1 ? 1.9f : 1f; var front = at + (Run.Eye - at) * Mathf.Min(.4f, 1.2f / Mathf.Max(1f, far)); for (int i = 0; i < 7; i++) Face(at, (1.05f + i * i * .075f + (.1f + .05f * i) * b) * grow, PitBit.Disc, new Color(1f, .74f + .015f * i, .32f, (.10f - .009f * i) * power)); if (Act_ == 1) { float k = Mathf.InverseLerp(6f, 22f, far); /* near one sees the microphone, from afar a hot lamp */ Face(front, (1.05f + .1f * b) * grow, PitBit.Disc, new Color(1f, .84f, .38f, Mathf.Lerp(.10f, .6f, k))); Face(front, (.55f + .08f * b) * grow, PitBit.Disc, new Color(1f, .98f, .82f, Mathf.Lerp(.08f, .9f, k))); } else Face(at, .75f + .15f * b, PitBit.Star, new Color(1f, .95f, .7f, .9f));
            if (Act_ == 1 && lit < .5f) foreach (string e in Eyes) Face(Me.Rig.Point(e), .22f, PitBit.Disc, new Color(1f, .35f, .2f, .5f));
        }
        static readonly string[] Eyes = { "eye1", "eye2" };
    }

    /// <summary>A sea mine dressed as a disco ball. Hit it and its chain breaks; push it, or let the stream carry it. Down his throat it does what mines do.</summary>
    internal sealed class SeaMine : PitBrain
    {
        internal const int WordPush = 32; Vector3 home, v; internal bool Loose; float taken, armed, touched, tick; Action<PitFx> chain; internal override float Shy { get { return 3f; } } internal override bool Worth { get { return !Loose; } }
        internal override void Setup() { Me.Flying = Me.Keel = true; Drives = Rooted = Fireproof = true; Stagger = 0f; Linger = 0f; home = Me.Pos; Guts = PitBit.Star; GutsInk = SkyShots.Red; Me.Hp = Me.Most = 400f; if (!Run.Quiet) { chain = Draw; Run.Fx.Extra += chain; } } internal override void Gone() { if (chain != null) Run.Fx.Extra -= chain; }
        protected override IEnumerator Enter() { yield break; } protected override IEnumerator Life() { yield return 60f; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at)
        {
            if (amount <= 0f) return 0f; var body = by >= 0 && by < Run.Bodies.Count ? Run.Bodies[by] : null; if (body != null) v += (Me.Pos - body.Chest).normalized * (Loose ? 1.4f : 2.2f); if (!Loose) { Loose = true; Me.Act("armed", 1f, true); Run.Script?.Tell("sound", 100, 0, Me.Pos, "chain_break"); return 0f; } taken += amount; if (Mouth() is Angler a && a.Swallows(Me.Pos + v * .5f)) { Down(a); return 0f; } if (taken > 260f) Bang(by); return 0f;
        }
        Angler Mouth() { foreach (var f in Run.Foes) if (!f.Dead && f.Brain is Angler a) return a; return null; }
        void Down(Angler a) { a.Choke(); Run.Kill(Me, -1, Vector3.zero); } void Bang(int by) { var at = Me.Pos; Run.Kill(Me, by, Vector3.zero); Run.BlastFoes(at, 3.6f, 160f, 6f, by >= 0 && by < Run.Bodies.Count ? Run.Bodies[by] : null); }
        internal override void Heard(int word, PitBody from) { if (word != WordPush || from == null) return; if (!Loose) { Loose = true; Me.Act("armed", 1f, true); Run.Script?.Tell("sound", 100, 0, Me.Pos, "chain_break"); } v += from.Look.normalized * 4.5f; }
        internal void Release() { if (!Loose) { Loose = true; Me.Act("armed", 1f, true); Run.Script?.Tell("sound", 100, 0, Me.Pos, "chain_break"); } }
        internal override void Drive(float dt)
        {
            if (!Loose) { Me.Pos = home + new Vector3(Mathf.Sin(Me.Age * .7f + Me.Id) * .15f, Mathf.Sin(Me.Age * 1.1f + Me.Id) * .2f, 0f); return; } var a = Mouth(); v *= Mathf.Exp(-.7f * dt); if (a != null && a.Sucks) { var d = a.Me.Rig.Point("mouth") - Me.Pos; float far = d.magnitude; v = Vector3.Lerp(v, d / Mathf.Max(.1f, far) * Mathf.Lerp(9f, 5.5f, far / 40f), 1f - Mathf.Exp(-2.2f * dt)); if (a.Swallows(Me.Pos)) { Down(a); return; } } else { v += (Vector3.up * (.3f * Mathf.Sin(Me.Age))) * dt; if (Vector3.Distance(Me.Pos, home) > 9f) v += (home - Me.Pos).normalized * dt; }
            var step = v * dt; RaycastHit hit; if (step.sqrMagnitude > 1e-6f && Physics.SphereCast(Me.Pos, .55f, step.normalized, out hit, step.magnitude + .05f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) v = Vector3.Reflect(v, hit.normal) * .5f + hit.normal * .4f; else Me.Pos += step; var inside = Run.Floor.Inside(Me.Pos, Me.Room, .6f, 1f); if ((inside - Me.Pos).sqrMagnitude > .001f) { Me.Pos = inside; v *= -.4f; }
        }
        internal override void Frame(float dt)
        {
            if (Me.Dead) return; touched -= dt; armed += dt; if (touched < 0f) foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; var you = b as PitSelf; Vector3 on; bool near = b.Miss(Me.Pos, Me.Pos, out on) < .95f; if (you != null) for (int h = 0; h < 2; h++) near |= Vector3.Distance(you.Hands[h].At, Me.Pos) < .85f; if (!near) continue; touched = .5f; PitSelf.Buzz(0, .5f, .08f); PitSelf.Buzz(1, .5f, .08f); if (Run.Host) Heard(WordPush, b); else Run.Net?.Word(Me, WordPush); break; } if (Run.Quiet || (tick -= dt) > 0f) return; tick = Doing_ ? .22f : .5f; Fx.Pop(PitBit.Ring, Me.Pos, .5f, Doing_ ? 1.8f : 1.2f, .4f, new Color(1f, .25f, .18f, .8f));
        }
        bool Doing_ { get { return Me.Rig.Action == "armed"; } } internal override void Fell(Vector3 push) { if (!Run.Quiet) Run.Boom(Me.Pos, 3f, new Color(1f, .5f, .2f), "boom"); foreach (var b in Run.Bodies) if (b.Owned && b.Standing && Vector3.Distance(b.Chest, Me.Pos) < 2.6f) b.Hurt(12f, Me.Pos, PitPain.Fire, (b.Chest - Me.Pos).normalized * 5f); }
        void Draw(PitFx fx) { if (Me.Dead || Doing_) return; var foot = Run.OnFloor(new Vector3(home.x, home.y, home.z)); fx.Cord(Me.Pos + Vector3.down * .5f, foot, .035f, new Color(.2f, .17f, .2f, 1f), Run.Eye); }
    }

    /// <summary>One of the four red padlocks on Walter's chains.</summary>
    internal sealed class ChainLock : PitBrain
    {
        internal override float Shy { get { return 4f; } } internal override void Setup() { Drives = Rooted = Fireproof = true; Me.Keel = Me.Flying = true; Stagger = 0f; Linger = .2f; Guts = PitBit.Star; GutsInk = SkyShots.Red; GutsCount = 20; Me.Hp = Me.Most = 330f * Run.Level.Health * (1f + .55f * (Run.Players - 1)); } protected override IEnumerator Enter() { yield break; } protected override IEnumerator Life() { yield return 60f; } float tick; internal override void Drive(float dt) { }
        internal override void Frame(float dt) { if (Me.Dead || Run.Quiet || (tick -= dt) > 0f) return; tick = .32f; Fx.Pop(PitBit.Ring, Me.Middle, .6f, 1.9f, .45f, new Color(1f, .25f, .2f, .8f)); } internal override void Fell(Vector3 push) { if (Run.Quiet) return; Run.Sound.Play("chain_break", Me.Pos, 1f); Fx.Pop(PitBit.Star, Me.Pos, .5f, 3.4f, .3f, Color.white); Fx.Burst(PitBit.Star, Me.Pos, 16, 6f, .2f, .8f, SkyShots.Red, 3f); }
    }

    /// <summary>His heart: a subwoofer three meters wide. Every second beat it throws a ring over the floor: jump, or stand on something. The red cone is what you came for.</summary>
    internal sealed class BassHeart : SeaBrain
    {
        bool fired; int beats; internal override float Shy { get { return 7f; } } internal float Pulse; internal override void Setup() { Drives = Rooted = Fireproof = true; Me.Keel = Me.Flying = true; Stagger = 0f; Linger = 2.4f; Me.Heft = 40f; Guts = PitBit.Heart; GutsInk = new Color(1f, .25f, .45f); GutsCount = 50; Me.Hp = Me.Most = 2700f * Run.Level.Health * (1f + .55f * (Run.Players - 1)); } internal override void Drive(float dt) { } protected override IEnumerator Enter() { yield break; }
        /// <summary>Host: below this share no shot goes until the story opens it again; and the cramp: small, dark and hard, no beat and no ring, while somebody else has the floor.</summary>
        internal float Gate; internal override bool Dozes { get { return Me.Is(PitMood.Safe); } } internal void Cramp(bool on) { Hold(PitMood.Open, false); Hold(PitMood.Safe, on); Me.Rethink(null); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { return Gate <= 0f ? amount : Mathf.Min(amount, Mathf.Max(0f, Me.Hp - Gate * Me.Most)); }
        protected override IEnumerator Life() { while (Me.Is(PitMood.Safe)) yield return null; double at = Next(8, .7f); while (Until(at) > .62f) yield return null; Me.Act("beat", 1f, true); beats++; yield return Still(.62f); Hold(PitMood.Open, true); yield return Still(.9f); Hold(PitMood.Open, false); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.4f : 1f; }
        internal override void Began(string clip) { if (clip == "beat") fired = false; }
        internal override void Frame(float dt)
        {
            if (Me.Dead) return; Pulse = Mathf.Max(0f, Pulse - dt * 1.6f); if (Doing("beat")) { float t = Me.Rig.ActionTime; if (!fired && t < .62f) { Me.Scale = 1f + .1f * t / .62f; if (!Run.Quiet) Me.Rig.Glow = 1f + 1.4f * t; } else if (!fired) { fired = true; Pulse = 1f; Me.Scale = .94f; if (!Run.Quiet) { Run.Sound.Play("heart_beat", Me.Pos, 1f); Run.Shake(Me.Pos, 1f); Fx.Pop(PitBit.Ring, Me.Pos + Me.Front, 1.5f, 9f, .5f, new Color(1f, .3f, .5f, .8f)); } var foot = Run.OnFloor(Me.Pos + Me.Front * 2.2f); Run.Hazards.Ring(foot, 6.5f, 17f, 6f, 3f, new Color(1f, .3f, .55f), PitPain.Noise, .4f); if (Me.Share < .33f) Run.Hazards.Ring(foot, 4.2f, 15f, 6f, 3f, new Color(1f, .55f, .3f), PitPain.Noise, .4f); } } bool shut = Me.Is(PitMood.Safe); if (fired || shut || Me.Scale < .9f) Me.Scale = Mathf.Lerp(Me.Scale, shut ? .70f + .02f * Mathf.Sin(Me.Age * 23f) : 1f, dt * 5f); if (shut) { Me.Rig.Glow = Mathf.MoveTowards(Me.Rig.Glow, .25f, dt * 3f); Me.Rig.Light = Color.Lerp(Me.Rig.Light, new Color(.34f, .26f, .46f), dt * 9f); } else if (Me.Rig.Glow < 1f) Me.Rig.Glow = Mathf.MoveTowards(Me.Rig.Glow, 1f, dt * 2f); if (!Run.Quiet && !shut) Beacon(Me.Pos + Me.Front * 1.1f, .7f, dt);
        }
    }
}
#endif
