#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>
    /// Room 07, THE GREEN ROOM (0.5.1): things that answer. Touch them, hit them, shoot them, throw something: six lilies that sing one note each, a gramophone with opinions, a dart board that pays, bumpers from a pinball table,
    /// a mirror ball with a light show, glasses whose drinks float out and can be drunk from the air. In the fight four of them help: a lily blows whatever is near away, the gramophone makes a choir listen, the ball dazzles, a bumper throws what comes near.
    /// Every machine feels its own hands; the host says what happens (the script tells "toy"), and every machine shows it.
    /// </summary>
    internal sealed class Toy : PitBrain
    {
        internal const int WordTouch = 33; /// <summary>Host: a toy made a noise (which, by whom, did it use its power, points on the board).</summary>
        internal static Action<Toy, int, bool, int> Played; /// <summary>Every machine: there is somebody to use them on.</summary>
        internal static bool Fight;
        internal enum What { Lily, Gramophone, Bumper, Board, Mirror, Glass, Sip }
        internal What It; internal override bool Thing { get { return true; } } internal override float Shy { get { return .6f; } } float again, power, touched, tick, show = -1f, bob; Vector3 home, v; bool gone; internal Vector3 Mouth { get { return It == What.Lily || It == What.Gramophone ? Me.Rig.Point("mouth") : Me.Pos; } } Vector3 Out { get { return Quaternion.Euler(0f, Me.Yaw, 0f) * Vector3.forward; } }
        static What Of(string kind) { switch (kind) { case "songflower": return What.Lily; case "gramophone": return What.Gramophone; case "bumper": return What.Bumper; case "dartboard": return What.Board; case "mirrorball": return What.Mirror; case "drink": return What.Glass; default: return What.Sip; } }
        internal override void Setup()
        {
            It = Of(Me.Kind); Drives = Rooted = Fireproof = true; Stagger = 0f; Linger = 0f; if (It != What.Lily && It != What.Gramophone) Me.Flying = Me.Keel = true; Me.Hp = Me.Most = 1e5f; home = Me.Pos; Guts = PitBit.Drop; GutsInk = StarShots.Orange; GutsCount = It == What.Sip ? 6 : 16; if (It == What.Sip) { float a = Me.Variant * 2.1f + Me.Id; v = new Vector3(Mathf.Cos(a), .35f * Mathf.Sin(a * 2f), Mathf.Sin(a)) * .9f; }
        }
        protected override IEnumerator Enter() { yield break; } protected override IEnumerator Life() { yield return 60f; } internal override bool LastStand(int by) { Me.Hp = Me.Most; return true; }
        /// <summary>The five notes no two of which can sound wrong together, over one and a bit octaves.</summary>
        static readonly float[] notes = { .75f, .8909f, 1f, 1.1892f, 1.3348f, 1.4983f };
        bool Helps { get { return It == What.Lily || It == What.Gramophone || It == What.Mirror; } } internal bool Charged { get { return Helps && Run.Clock >= power; } } float Rests { get { return It == What.Lily ? 9f : It == What.Gramophone ? 14f : 16f; } }
        /// <summary>For test players: is it worth a shot right now?</summary>
        internal override bool Worth { get { if (!Fight || !Charged) return false; int near = 0; bool choir = false; foreach (var f in Run.Foes) { if (f.Dead || f.Brain.Thing || f.Brain.Dozes) continue; if (It == What.Lily ? Vector3.Distance(f.Middle, Mouth) < Blast - 1f : Vector3.Distance(f.Middle, Me.Pos) < 14f) near++; choir |= f.Brain is MassHysteria && !f.Is(PitMood.Open); } return It == What.Lily ? near > 0 : It == What.Gramophone ? choir : near > 1; } }
        internal const float Blast = 5.5f;

        // ---- somebody plays with it
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (amount > 0f) Use(by, at, false); return 0f; }
        internal override void Heard(int word, PitBody from) { if (word == WordTouch) Use(from == null ? -1 : from.Index, Me.Pos, true); }
        /// <summary>Host.</summary>
        void Use(int by, Vector3 at, bool touch)
        {
            if (!Run.Host || Me.Dead || gone || Run.Clock < again) return; int points = 0; if (It == What.Board && !touch) { var d = at - Me.Pos; d -= Out * Vector3.Dot(d, Out); float r = d.magnitude; points = r < .20f ? 50 : r < .46f ? 25 : 10; } bool strong = Fight && Charged; Run.Script?.Tell("toy", Me.Id, by, It == What.Board ? at : Mouth, (strong ? "1" : "0") + points); if (strong) Help(by); if (It == What.Glass || It == What.Sip) { gone = true; if (It == What.Glass) for (int i = 0; i < 3; i++) Run.Spawn("drinkball", Me.Pos + Run.Fx.Sphere() * .14f, 120f * i, i, Me.Room, 1f, false); Run.Kill(Me, -1, Vector3.zero); }
            Played?.Invoke(this, by, strong, points);
        }
        /// <summary>Host: what it does to whoever fights here.</summary>
        void Help(int by)
        {
            foreach (var f in Run.Foes.ToArray())
            {
                if (f.Dead) continue; var d = f.Middle - Mouth; var drop = f.Brain as Adrift; if (It == What.Lily) { if (d.magnitude > Blast) continue; if (drop != null) { drop.Blow(d.normalized * 6f); continue; } if (f.Brain.Thing) continue; f.Wound(50f, f.Middle, d.normalized * 7f, PitPain.Noise, by, .4f); if (!f.Dead) (f.Brain as StarBrain)?.Daze(1.3f); continue; }
                if (f.Brain.Thing) continue; if (It == What.Gramophone && f.Brain is MassHysteria choir) choir.Daze(4.6f); else if (It == What.Mirror) (f.Brain as StarBrain)?.Daze(3.2f);
            }
        }

        // ---- every machine: it answers
        internal void Answer(int by, Vector3 at, string text)
        {
            bool strong = text.Length > 0 && text[0] == '1'; int points = 0; if (text.Length > 1) int.TryParse(text.Substring(1), out points); again = Run.Clock + (It == What.Lily ? .55f : It == What.Gramophone ? .9f : It == What.Mirror ? 1.2f : .3f); if (strong) power = Run.Clock + Rests; var mouth = Mouth; bool loud = !Run.Quiet; switch (It)
            {
                case What.Lily: Me.Rig.Play("sing", 1f); if (!loud) break; Run.Sound.Play("flower_sing", mouth, 1f, null, false, notes[Mathf.Abs(Me.Variant) % notes.Length]); for (int i = 0; i < 5; i++) Fx.Burst(PitBit.Note, mouth + Out * .2f, 1, 2.4f, .16f, 1.5f, Song(i), -.4f, Out + Vector3.up * .5f, .5f); for (int i = 0; i < 3; i++) Fx.Pop(PitBit.Ring, mouth + Out * (.3f + .5f * i), .4f, strong ? 5f + 2.5f * i : 1.4f + .5f * i, .45f + .12f * i, i == 1 ? StarShots.Pink : StarShots.Gold); if (strong) { Fx.Pop(PitBit.Star, mouth, .6f, 4f, .25f, Color.white); Run.Shake(mouth, .5f); } break;
                case What.Gramophone: Me.Rig.Play("scratch", 1f); if (!loud) break; Run.Sound.Play("gramo_scratch", mouth, 1f); for (int i = 0; i < 8; i++) Fx.Burst(PitBit.Note, mouth, 1, 3.4f, .2f, 1.8f, Song(i), -.5f, Out + Vector3.up * .3f, .8f); for (int i = 0; i < 3; i++) Fx.Pop(PitBit.Ring, mouth, .5f, strong ? 16f + 6f * i : 3f + i, strong ? 1.1f + .25f * i : .6f, StarShots.Mint); break;
                case What.Bumper: Me.Rig.Play("hit", 1f); if (!loud) break; Run.Sound.Play("pinball_hit", at, 1f); Fx.Pop(PitBit.Star, at, .6f, 2.4f, .16f, Color.white); Fx.Pop(PitBit.Ring, at, .6f, 2.6f, .35f, StarShots.Hot); Fx.Burst(PitBit.Star, at, 8, 5f, .1f, .6f, StarShots.Gold, 0f); break;
                case What.Board: bool bull = points == 50; Me.Rig.Play(bull ? "bull" : "hit", 1f); if (!loud) break; Run.Sound.Play(bull ? "darts_bull" : "darts_hit", at, 1f); Fx.Pop(PitBit.Ring, at + Out * .1f, .1f, bull ? 2.4f : .8f, .4f, bull ? StarShots.Gold : StarShots.Mint); if (bull) { Fx.Confetti(at + Out * .4f, 36, 4f); Fx.Burst(PitBit.Star, at + Out * .2f, 16, 4f, .12f, 1f, StarShots.Gold, 0f); } break;
                case What.Mirror: show = 0f; Me.Rig.Glow = 2f; if (loud) { Run.Sound.Play("darts_bull", mouth, .6f, null, false, 1.3348f); Fx.Pop(PitBit.Star, mouth, 1f, strong ? 9f : 4f, .3f, Color.white); } break;
                case What.Glass: if (!loud) break; Run.Sound.Play("glass_burst", mouth, .7f); Fx.Pop(PitBit.Star, mouth, .3f, 1.3f, .14f, Color.white); Fx.Burst(PitBit.Star, mouth, 9, 2.4f, .05f, 1f, StarShots.Cream, 0f); break;
                case What.Sip: if (loud) { Run.Sound.Play("float_puff", mouth, .5f); Fx.Burst(PitBit.Drop, mouth, 8, 1.6f, .07f, .7f, StarShots.Orange, 0f); } break;
            }
        }
        static Color Song(int i) { return i % 4 == 0 ? StarShots.Gold : i % 4 == 1 ? StarShots.Pink : i % 4 == 2 ? StarShots.Mint : StarShots.Cream; }
        /// <summary>Somebody's hand, head or chest is at it.</summary>
        bool At(PitBody b, out Vector3 way)
        {
            way = Vector3.zero; Vector3 one = Mouth, two = one; float wide = .5f; switch (It) { case What.Lily: two = one + Vector3.down * 1.1f; wide = .5f; break; case What.Gramophone: two = Me.Pos + Vector3.up * .5f; wide = .68f; break; case What.Bumper: wide = .66f; break; case What.Board: wide = .95f; break; case What.Mirror: wide = .62f; break; case What.Glass: wide = .3f; break; case What.Sip: wide = .22f; break; }
            Vector3 on; var you = b as PitSelf; bool near = b.Miss(one, two, out on) < (you != null && It == What.Board ? .2f : wide * .8f); way = b.Chest - Me.Pos; if (you == null) return near; for (int h = 0; h < 2; h++) near |= Hand(you.Hands[h].At, one, two, wide); return near;
        }
        bool Hand(Vector3 at, Vector3 one, Vector3 two, float wide) { var d = at - one; if (It == What.Board) return Mathf.Abs(Vector3.Dot(d, Out)) < .22f && d.magnitude < wide; return d.magnitude < wide || two != one && (at - two).magnitude < wide * .8f; }
        /// <summary>A hand can close round it and pull itself along (without gravity).</summary>
        internal bool Holds(Vector3 at) { switch (It) { case What.Lily: return Hand(at, Mouth, Mouth + Vector3.down * 1.1f, .5f); case What.Gramophone: return Hand(at, Mouth, Me.Pos + Vector3.up * .5f, .68f); case What.Board: return Hand(at, Me.Pos, Me.Pos, .95f); case What.Mirror: return Hand(at, Me.Pos, Me.Pos, .6f); default: return false; } }
        static void Shove(PitBody b, Vector3 v) { if (b is PitSelf) { if (!UI.Zine.ZineFeedback.ReduceMotion) SpeedModifierBus.RaiseVelocityImpulse(v.normalized, v.magnitude); } else if (b is PitPuppet p) p.Push += v; }
        internal override void Frame(float dt)
        {
            if (Me.Dead) return; bool strong = Fight && Charged; touched -= dt; if (touched < 0f && Run.Clock >= again && !gone) foreach (var b in Run.Bodies)
            {
                Vector3 way; if (!b.Owned || !b.Standing || !At(b, out way)) continue; touched = It == What.Bumper ? .5f : .8f; if (b is PitSelf) { PitSelf.Buzz(0, .6f, .1f); PitSelf.Buzz(1, .6f, .1f); } if (It == What.Bumper) Shove(b, (way.sqrMagnitude < .01f ? Vector3.up : way.normalized) * 4.4f); if (It == What.Sip) { gone = true; b.Heal(8f, 0f); if (!Run.Quiet) Run.Sound.Play("pickup_soda", b.Head, .5f); }
                if (Run.Host) { gone = false; Heard(WordTouch, b); } else Run.Net?.Word(Me, WordTouch); break;
            }
            if (It == What.Mirror) { if (show >= 0f && (show += dt) > 8f) { show = -1f; Me.Rig.Glow = 1f; } } if (It == What.Bumper && Run.Host) Bounce(dt); if (Run.Quiet || (tick -= dt) > 0f) return; tick = .7f;
            bool lure = !Fight && It != What.Sip && Vector3.Distance(Run.Eye, Mouth) < 7f && (Me.Id + (int)(Run.Clock / .7f)) % 4 == 0; Me.Lit = strong ? .9f : .4f; if (strong || lure) Fx.Pop(PitBit.Ring, Mouth, .5f, 1.5f, .7f, Fade(StarShots.Gold, strong ? .8f : .45f)); if (It == What.Gramophone) Fx.Burst(PitBit.Note, Mouth, 1, 1.1f, .13f, 2f, Song((int)(Run.Clock * 3f)), -.4f, Out + Vector3.up, .5f); if (It == What.Glass || It == What.Sip) Fx.Pop(PitBit.Ring, Me.Pos, .16f, .42f, .6f, Fade(StarShots.Orange, .6f));
        }
        static Color Fade(Color c, float a) { c.a = a; return c; }
        /// <summary>Drawn for this picture only: two rings of colored lights that wander over the walls against each other, flat on whatever they meet, and the beams they come by.</summary>
        internal void Shine(PitFx fx)
        {
            if (show < 0f || Me.Dead) return; float k = Mathf.Clamp01(show * 3f) * Mathf.Clamp01((8f - show) / 1.2f), beat = .85f + .15f * Mathf.Sin(show * 12.5f); for (int i = 0; i < 24; i++)
            {
                float a = (i * 137.5f + (i % 2 == 0 ? 40f : -32f) * show) * Mathf.Deg2Rad, down = i % 4 == 0 ? -1.1f : i % 4 == 1 ? -.5f : i % 4 == 2 ? -.2f : .22f; var way = new Vector3(Mathf.Cos(a), down, Mathf.Sin(a)).normalized; RaycastHit hit; if (!Physics.Raycast(Me.Pos + way * .6f, way, out hit, 26f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) continue;
                int hue = (i + (int)(show * 2f)) % 4; var ink = hue == 0 ? StarShots.Gold : hue == 1 ? StarShots.Pink : hue == 2 ? StarShots.Mint : StarShots.Hot; var c = hit.point + hit.normal * .09f; var x = Vector3.Cross(hit.normal, Mathf.Abs(hit.normal.y) > .7f ? Vector3.forward : Vector3.up).normalized; var y = Vector3.Cross(x, hit.normal); float wide = Mathf.Clamp(.30f + .055f * hit.distance, .4f, .85f) * beat; x *= wide; y *= wide; fx.Quad(c - x - y, c - x + y, c + x + y, c + x - y, PitBit.Disc, Fade(ink, .8f * k)); if (i % 3 != 0) continue; float past = Vector3.Cross(Run.Eye - Me.Pos, way).magnitude; /* a beam goes out before it runs through somebody's face */ if (past > .5f) fx.Cord(Me.Pos + way * .5f, hit.point, .05f, Fade(ink, .3f * k * Mathf.Clamp01(past - .5f)), Run.Eye);
            }
        }
        /// <summary>Host: a bumper throws whoever comes near, balls of water too: straight into a choir if there is one that way.</summary>
        float bounced; void Bounce(float dt)
        {
            if ((bounced -= dt) > 0f) return; foreach (var f in Run.Foes) { if (f.Dead || f == Me) continue; var d = f.Middle - Me.Pos; if (d.magnitude > .62f + f.Radius) continue; var way = d.sqrMagnitude < .01f ? Vector3.up : d.normalized; if (f.Brain is Adrift a) a.Blow(way * 7f); else if (f.Brain.Thing || f.Brain.Dozes) continue; else { f.Wound(30f, f.Middle, way * 9f, PitPain.Bash, -1, .3f); f.Shoved = Vector3.ClampMagnitude(f.Shoved + way * 5f, 14f); } bounced = .7f; Run.Script?.Tell("toy", Me.Id, -1, Me.Pos, "00"); return; }
        }
        internal override void Drive(float dt)
        {
            if (It == What.Glass) { bob += dt; Me.Pos = home + new Vector3(Mathf.Sin(bob * .5f + Me.Id) * .1f, Mathf.Sin(bob * .7f + Me.Id * 2f) * .12f, 0f); Me.FaceNow(Me.Yaw + 25f * dt); return; } if (It == What.Mirror) { Me.FaceNow(Me.Yaw + (show >= 0f ? 130f : 14f) * dt); return; } if (It != What.Sip) return;
            v *= Mathf.Exp(-.9f * dt); var step = v * dt; RaycastHit hit; if (step.sqrMagnitude > 1e-8f && Physics.SphereCast(Me.Pos, .1f, step.normalized, out hit, step.magnitude + .03f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) v = Vector3.Reflect(v, hit.normal) * .5f; else Me.Pos += step; Me.FaceNow(Me.Yaw + 40f * dt); if (Me.Age > 40f) Run.Kill(Me, -1, Vector3.zero);
        }
    }
}
#endif
