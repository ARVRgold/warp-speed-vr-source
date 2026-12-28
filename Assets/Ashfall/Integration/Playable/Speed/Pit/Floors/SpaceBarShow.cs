#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.UI.Zine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>What every machine does by itself on this floor: the city that sinks, things that rise when gravity goes, gusts, hoops, the big shadow of the red giant, black and white, the crowd at home. The host only says when.</summary>
    internal sealed partial class SpaceBar
    {
        static readonly Color gold = new Color(1f, .84f, .25f), red = new Color(1f, .24f, .16f), cream = new Color(1f, .93f, .78f), orange = new Color(1f, .60f, .18f), mint = new Color(.55f, 1f, .80f), sun = new Color(1f, .97f, .86f);
        bool drawing, white; int rings, ringsHad, through, lesson; string[] ringMarks = new string[0]; Vector3 lessonAt, gazeAt; Vector3? point; float dimTo = 1f, dimBy = 9f, veil, veilTo, veilBy = 1f, fire, cheer, gazeFor, gustAt = -1f, sinkAt = -1f, fallFor, tick; Vector3 gustWay;
        readonly List<GameObject> solids = new List<GameObject>(); readonly List<PitRig> crowd = new List<PitRig>(); sealed class Loose { public PitRig Rig; public Vector3 Floor, At, Turn; public float Age = -1f, Late, Circle, High; } readonly List<Loose> loose = new List<Loose>();

        /// <summary>Back to how the room was before anybody came.</summary>
        void Clean() { veil = veilTo = 0f; Tidy(); }
        /// <summary>The same when one simply goes on to the next room: nothing of the last one may live on. Only a dark or white view stays, it leads over.</summary>
        void Tidy()
        {
            rings = ringsHad = through = lesson = 0; point = null; dimTo = 1f; dimBy = 9f; fire = gazeFor = fallFor = 0f; gustAt = sinkAt = -1f; grab = 0; share = 0f; for (int i = 0; i < 4; i++) pilotAt[i] = -1; Shift(0f); StarWind.Reset(); GravityLever.Pulled = null; GravityLever.Again = 0f; StarBrain.Levers = false; StarBrain.Many = 0; SpaceRock.Crash = null; Toy.Played = null; Toy.Fight = false; WhiteDwarf.Caught = null; StarBrain.By = -1; Moons(false); Turret(false); if (Run.Sound != null && At < 10) Run.Sound.Echo = 0f;
            foreach (var r in crowd) r.Dispose(); crowd.Clear(); foreach (var g in solids) Gone_(g); solids.Clear(); foreach (var l in loose) l.Rig?.Dispose(); loose.Clear(); See(480f); /* the sky of this floor is far away */ Things2(); if (!drawing) { drawing = true; if (!Run.Quiet) Run.Fx.Extra += Draw; }
        }
        /// <summary>Levers, moons, balls of water, rocks and the red button can be shot, cut, punched and thrown at like any foe, so they are foes with the body of a prop.</summary>
        void Things2()
        {
            foreach (var toy in Toys_) { var m = Run.Prop(toy.Key); if (m == null || Run.FoeModels.ContainsKey(toy.Key)) continue; var h = toy.Value; m.Hits = new PitHit[h.Length / 2]; for (int i = 0; i < m.Hits.Length; i++) m.Hits[i] = new PitHit { Bone = 0, Shape = h[2 * i + 1].z > 0f ? 2 : 0, At = m.Unbind[0].MultiplyPoint3x4(h[2 * i]), Size = h[2 * i + 1], Kind = PitHitKind.Body }; Run.FoeModels[toy.Key] = m; }
            foreach (string id in new[] { "lever_big", "moon", "waterball", "rock_a", "rock_b", "rock_c", "lamp_red" })
            {
                var m = Run.Prop(id); if (m == null || Run.FoeModels.ContainsKey(id)) continue; if (m.Hits == null || m.Hits.Length == 0) { bool middle = id != "lamp_red" && id != "lever_big"; float wide = id == "lamp_red" ? Mathf.Max(.36f, m.Height * .55f) : id == "lever_big" ? .5f : m.Size * .48f; var at = middle ? Vector3.zero : new Vector3(0f, m.Height * (id == "lever_big" ? .65f : .5f), 0f); m.Hits = new[] { new PitHit { Bone = 0, Shape = 0, At = m.Unbind[0].MultiplyPoint3x4(at), Size = Vector3.one * wide, Kind = PitHitKind.Body } }; } Run.FoeModels[id] = m;
            }
        }
        /// <summary>Where the toys of the green room can be hit: place and size in turns (three sizes: a box, one: a ball).</summary>
        static readonly Dictionary<string, Vector3[]> Toys_ = new Dictionary<string, Vector3[]> { { "songflower", new[] { new Vector3(0f, 2f, .3f), new Vector3(.62f, 0f, 0f), new Vector3(0f, 1.1f, -.05f), new Vector3(.30f, 0f, 0f), new Vector3(0f, .4f, 0f), new Vector3(.34f, 0f, 0f) } }, { "gramophone", new[] { new Vector3(0f, .5f, 0f), new Vector3(1.2f, 1f, .9f), new Vector3(0f, 1.48f, .1f), new Vector3(.62f, 0f, 0f) } }, { "bumper", new[] { Vector3.zero, new Vector3(.54f, 0f, 0f) } }, { "dartboard", new[] { new Vector3(0f, 0f, .03f), new Vector3(1.76f, 1.76f, .16f) } }, { "mirrorball", new[] { Vector3.zero, new Vector3(.52f, 0f, 0f) } }, { "drink", new[] { Vector3.up * .16f, new Vector3(.24f, 0f, 0f) } }, { "drinkball", new[] { Vector3.zero, new Vector3(.16f, 0f, 0f) } } };
        /// <summary>What a hand can close round in this room, besides the walls: the yellow rails.</summary>
        void Rails()
        {
            var l = Run.Water.Rails; l.Clear(); Vector3 from, to; float turn; for (int i = 1; Spot("ka" + i, out from, out turn) && Spot("kb" + i, out to, out turn); i++) { l.Add(from); l.Add(to); } /* 0.5.1: every yellow pole, pipe, bar and handle that has no name of its own, from end to end */ string here = Here; string name = here == "02" || here == "03" ? "rail" : here == "06" || here == "10" || here == "11" ? "hold" : null; if (name == null) return; Vector3 at; float yaw; for (int i = 1; Spot(name + i, out at, out yaw); i++) { var way = here == "03" && i == 14 ? Vector3.up : here == "02" || here == "03" && i < 13 ? Vector3.forward : Quaternion.Euler(0f, here == "03" ? 0f : yaw, 0f) * Vector3.right; l.Add(at - way * .8f); l.Add(at + way * .8f); }
        }
        /// <summary>0.5.3: in the star's arena all there was to hold hung on the walls. Eight yellow bars hang in the middle of the air now, between her and the walls, at four heights.</summary>
        void Bars()
        {
            var c = Place("stage"); for (int i = 0; i < 8; i++) { float turn = 22.5f + 45f * i; var at = c + Quaternion.Euler(0f, turn, 0f) * Vector3.forward * (i % 2 == 0 ? 14.5f : 20f) + Vector3.up * (new[] { 3f, 9f, 6f, 12f }[(i * 3) % 4]); Put("bar" + i + "|rail", at, Mathf.RoundToInt(turn + 180f)); Prop bar; if (props.TryGetValue("bar" + i, out bar) && bar.Rig != null) bar.Rig.Root.localScale = Vector3.one * 2f; /* to be seen across the arena */ var way = Quaternion.Euler(0f, turn, 0f) * Vector3.right; Run.Water.Rails.Add(at - way * 1.6f); Run.Water.Rails.Add(at + way * 1.6f); }
        }
        /// <summary>Not only walls and rails: toys, levers and whoever hangs there helpless hold a hand as well.</summary>
        bool Also(Vector3 hand) { foreach (var f in Run.Foes) { if (f.Dead) continue; if (f.Brain is Toy t ? t.Holds(hand) : f.Brain is GravityLever l ? Vector3.Distance(l.Grip, hand) < .3f : f.Brain is StarBrain s && s.Hanging && Vector3.Distance(f.Middle, hand) < f.Radius + .15f) return true; } return false; }
        bool Spot(string mark, out Vector3 at, out float yaw) { return Run.Floor.Mark(RoomNow, mark, out at, out yaw); }
        Vector3 Place(string mark) { Vector3 at; float yaw; return Run.Floor.Mark(RoomNow, mark, out at, out yaw) ? at : Run.Floor.Rooms[Mathf.Max(0, RoomNow)].Middle; }
        float Yaw(string mark) { Vector3 at; float yaw; Run.Floor.Mark(RoomNow, mark, out at, out yaw); return yaw; }
        protected override void Dim(float to, float seconds) { dimTo = to; dimBy = 1f / Mathf.Max(.1f, seconds); }

        internal override void Perform(string word, int a, int b, Vector3 v, string text)
        {
            if (word == "room" && a != RoomNow) Tidy(); if (word == "goal" || word == "slam") text = Keys(text); if (Run.Quiet && (word == "goal" || word == "slam" || word == "man" || word == "slammed" || word == "eaten" || word == "hoop")) Debug.Log("DEEP " + Here + " " + BeatSeconds.ToString("0") + " s: " + word + " " + text + (text.Length == 0 ? a.ToString() : "") + " | alive " + Run.Alive); base.Perform(word, a, b, v, text); switch (word)
            {
                case "room": case "back": if (RoomNow >= 0) { Rails(); if (Here == "10") Bars(); } break;
                case "weightless": if (a != 0) { Run.Water.Flow = StarWind.For(Run); Run.Water.Also = Also; } else Run.Water.Also = null; break;
                case "put": if (text.StartsWith("lever", StringComparison.Ordinal)) Shrink(text.Substring(0, text.IndexOf('|')), v); break;
                case "rings": rings = a; ringsHad = 0; through = 0; if (a > 0) ringMarks = text.Split(' '); break;
                case "ring": if ((ringsHad & 1 << a) == 0 || Run.Host) { ringsHad |= 1 << a; through = Bits(ringsHad); } if (!Run.Quiet && a <= ringMarks.Length) { var at = Place(ringMarks[a - 1]); Run.Sound.Play("weak_ping", at, 1f); Run.Fx.Pop(PitBit.Ring, at, .8f, 3f, .4f, gold); Run.Fx.Burst(PitBit.Star, at, 14, 4f, .1f, .9f, gold, 0f); } break;
                case "lesson": lesson = a; lessonAt = v; break;
                case "point": point = a != 0 ? v : (Vector3?)null; break;
                case "lift": if (a >= 0 && a < Run.Bodies.Count && Run.Bodies[a].Owned && Run.Bodies[a].Standing) Run.Bodies[a].Place(v, b); break;
                case "drift": Drift(a, v, text); break;
                case "rise": foreach (var l in loose) l.Age = 0f; if (!Run.Quiet) { PitSelf.Buzz(0, .5f, .4f); PitSelf.Buzz(1, .5f, .4f); } break;
                case "grab": Grab(a, b, v, text); break;
                case "pulled": share = a / 1000f; Tug(); break;
                case "look": gazeAt = v; gazeFor = a / 10f; break;
                case "rumble": PitSelf.Buzz(0, .1f + .07f * a, a == 0 ? .5f : .3f); PitSelf.Buzz(1, .1f + .07f * a, a == 0 ? .5f : .3f); if (a > 0 && !Run.Quiet) Run.Fx.Burst(PitBit.Puff, Place("window") + Vector3.left * 2.5f + Vector3.down * 1.2f, a / 2, 1.6f, .8f, 1.8f, new Color(1f, .92f, .82f, .5f), 0f); break;
                case "launch": sinkAt = 0f; if (!Run.Quiet) { Run.Sound.Play("rocket_burn", Run.Eye + Vector3.down * 2f, 1f); Run.Fx.Burst(PitBit.Puff, Place("window") + Vector3.left * 2f, 20, 5f, 1.6f, 2.4f, new Color(1f, .9f, .8f, .6f), 0f); } break;
                case "gust": gustAt = a != 0 ? 0f : -1f; gustWay = Quaternion.Euler(0f, Yaw("gust"), 0f) * Vector3.forward; StarWind.Gust = Blows; StarWind.Sheltered = Holding; break;
                case "thud": Thud(); break; case "whoosh": Whoosh(); break;
                // The green room.
                case "toy": (Brain(a) as Toy)?.Answer(b, v, text); break; case "fight": Toy.Fight = a != 0; break; case "sleeps": { var m = Brain(a) as MassHysteria; if (m != null) { if (b != 0) m.Asleep = true; else m.Wake(); } break; }
                case "score": if (Me != null && a == Me.Index) Loop_Slam(b == 50 ? "BULLSEYE" : b + " POINTS", text.Length == 0 ? "THE BOARD PAYS: AMMO" : text + " OF 100"); break;
                case "dancers": Dancers(a != 0, v); break;
                case "roof": Roof(); Turret(true); break;
                case "man": Man_(a); break;
                case "turn": Turned_(a, b, v); break;
                case "bump": Bump(v); break;
                case "burst": if (!Run.Quiet) { for (int i = 0; i < 4; i++) Run.Fx.Pop(PitBit.Ring, v, 6f + 4f * i, 46f + 12f * i, 1.2f + .2f * i, i % 2 == 0 ? sun : orange); Run.Fx.Pop(PitBit.Star, v, 10f, 60f, .9f, Color.white); Run.Fx.Burst(PitBit.Star, v, 90, 30f, 1.6f, 2.2f, orange, 0f); PitSelf.Buzz(0, 1f, .8f); PitSelf.Buzz(1, 1f, .8f); } break;
                case "echo": if (Run.Sound != null) Run.Sound.Echo = a / 100f; if (b == 0 && !Run.Quiet) { Run.Sound.Play("echo_free", v, 1f); for (int i = 0; i < 5; i++) Run.Fx.Pop(PitBit.Ring, v, .4f, 14f + 16f * i, .8f + .5f * i, i % 2 == 0 ? gold : Color.white); Run.Fx.Burst(PitBit.Star, v, 50, 9f, .2f, 2f, gold, 0f); PitSelf.Buzz(0, 1f, .5f); PitSelf.Buzz(1, 1f, .5f); } break;
                case "moons": Moons(a != 0); break;
                case "moon": Moon(a, b, v.x); break;
                case "fall": fallFor = 2.6f; if (!Run.Quiet) Run.Sound.Play("comet_dash", Run.Eye, 1f); break;
                case "veil": veilTo = a / 100f; white = b != 0; veilBy = 1f / Mathf.Max(.05f, v.x); break;
                case "crowd": Crowd(a); break;
                case "fireworks": fire = .01f; if (!Run.Quiet) Run.Fx.Confetti(Run.Eye + Run.Gaze * Vector3.forward * 5f + Vector3.up * 4f, 120, 7f); break;
                // What the brains tell.
                case "slammed": if (!Run.Quiet) { Run.Sound.Play("thump", v, 1f); Run.Sound.Play("bouncer_do_slam", v, Mathf.Clamp01(.3f + b / 900f)); Run.Fx.Flat(PitBit.Ring, v, .4f, 1.6f + b / 260f, .4f, cream); Run.Fx.Pop(PitBit.Star, v + Vector3.up * .3f, .4f, 2.2f, .18f, Color.white); Run.Fx.Burst(PitBit.Puff, v, 12, 3f, .4f, .8f, new Color(.95f, .85f, .7f, .6f), 1f); } break;
                case "dashline": { var f = Run.Find(a); if (f != null && !Run.Quiet) for (int i = 0; i < 2; i++) Run.Fx.Line(f.Middle, v, i == 0 ? .16f : .06f, .55f, i == 0 ? Fade(red, .5f) : cream); break; }
                case "rover": if (!Run.Quiet) { var f = Run.Find(a); if (f != null) Run.Sound.Play("rover_bark", f.Middle, 1f); } break;
                case "robbed": if (!Run.Quiet) Run.Sound.Play("ufo_beam", v, .7f); if (Me != null && b == Me.Index) { PitSelf.Buzz(0, .8f, .3f); PitSelf.Buzz(1, .8f, .3f); Loop_Slam("UFO TOOK YOUR " + Called(text), "HIT IT, IT GIVES IT BACK"); } break;
                case "returned": if (!Run.Quiet) { Run.Sound.Play("weak_ping", v, 1f); Run.Fx.Pop(PitBit.Ring, v, .3f, 1.6f, .5f, gold); Run.Fx.Burst(PitBit.Star, v, 12, 2.4f, .08f, .8f, gold, 0f); } if (Me != null && a == Me.Index) Loop_Slam("THERE IT IS AGAIN", "YOUR " + Called(text)); break;
                case "hoop": if (Me != null && a == Me.Index) Loop_Slam("RETURN TO SENDER", "HIS OWN RING"); break;
                case "spot": (Brain(a) as SuperNova)?.Spot(v, 6f); break;
                case "eaten": { foreach (var f in Run.Foes) if (f.Brain is RedGiant g) g.Fed = a; } if (!Run.Quiet) { Run.Sound.Play("angler_gulp", Run.Eye + (v - Run.Eye).normalized * 9f, 1f); Run.Fx.Pop(PitBit.Star, v, 3f, 16f, .4f, sun); Run.Fx.Burst(PitBit.Star, v, 30, 14f, .7f, 1.2f, orange, 0f); } break;
                case "sweeps": (Brain(a) as RedGiant)?.Aimed(v); break;
                case "sucks": if (!Run.Quiet) Run.Sound.Play("hysteria_pull", Run.Eye + Vector3.forward * 6f, 1f); break;
                case "spit": (Brain(a) as RedGiant)?.Spit(b, v); break; case "nip": (Brain(a) as WhiteDwarf)?.Nip(b); break;
            }
        }
        /// <summary>What a thing is called when one shouts it.</summary>
        static string Called(string what) { if (string.IsNullOrEmpty(what)) return "THING"; if (what == "gun:katana") return "KATANA"; if (what.StartsWith("gun:", StringComparison.Ordinal)) return "GUN"; switch (PitWear.Plain(what)) { case "raygun_echo": return "ECHO GUN"; case "hotsauce": return "HOT SAUCE"; case "shirtgun": return "SHIRT GUN"; case "tuningfork": return "BIG FORK"; case "brolly": return "UMBRELLA"; case "micdrop": return "MICROPHONE"; default: return PitWear.Plain(what).ToUpperInvariant(); } }
        PitBrain Brain(int id) { var f = Run.Find(id); return f == null ? null : f.Brain; }
        void Loop_Slam(string title, string sub) { var you = Me; if (you != null && you.Loop != null) you.Loop.UI?.HudBand?.Slam(title, sub, ZineTheme.Gold, ZineTheme.Toner, 2.2f); }
        static void Gone_(GameObject g) { if (g == null) return; g.SetActive(false); UnityEngine.Object.Destroy(g); Changed(); } static int Bits(int v) { int n = 0; while (v != 0) { v &= v - 1; n++; } return n; }
        /// <summary>The map of the test players has to be drawn again.</summary>
        static void Changed() {
#if UNITY_EDITOR || UNITY_STANDALONE
            PitDeep.Stamp++;
#endif
        }
        GameObject Box(Vector3 middle, float yaw, Vector3 size) { var g = new GameObject("Space bar solid"); g.layer = 0; g.transform.SetParent(Run.Stage, false); g.transform.SetPositionAndRotation(middle, Quaternion.Euler(0, yaw, 0)); g.AddComponent<BoxCollider>().size = size; Changed(); return g; }

        internal override void Frame(float dt)
        {
            for (int i = 0; i < Run.Foes.Count; i++) { var f = Run.Foes[i]; if (f.Dead && f.DeadFor > 6f && f.DeadFor < 1e5f && f.Brain.Tumbles) f.DeadFor = 1e6f; } /* one that tumbled never comes to the end of its time by itself (PitFoe.DieSeconds grows with the clock) */
            base.Frame(dt); if (RoomNow < 0) return; if (Run.Floor.Dim != dimTo) Run.Floor.Dim = Mathf.MoveTowards(Run.Floor.Dim, dimTo, dt * dimBy); tick += dt; veil = Mathf.MoveTowards(veil, veilTo, dt * veilBy);
            if (rings > 0) Pass(); if (lesson > 0) Learn(); if (grab > 0) Hands_(dt); if (gazeFor > 0f) gazeFor -= dt; if (gustAt >= 0f) Gust(dt); if (sinkAt >= 0f) Sinking(dt); if (fire > 0f) Fireworks(dt); if (fallFor > 0f) Falling(dt); Gunner(dt); Drumming(dt); Coach(dt); Gunless(dt); foreach (var l in loose) Floats(l, dt);
            foreach (var r in crowd) r.Step(dt); if (crowd.Count > 0 && (cheer -= dt) < 0f) { cheer = .35f; var r = crowd[UnityEngine.Random.Range(0, crowd.Count)]; if (!r.Busy && r.Model.Has("taunt")) r.Play("taunt", 1f); }
        }

        // ---------------------------------------------------------------- hoops and lessons

        float gunless; int gunlessIn = -1, gifts;
        /// <summary>Whoever has been without a gun for a while (dropped, or lost with full hands) asks the house for one, once per room; not in the van, where the turret is the gun.</summary>
        void Gunless(float dt)
        {
            var you = Me; if (you == null || !you.Standing || RoomNow < 3 || RoomNow == 7 || RoomNow > 9 || gunlessIn == RoomNow || you.Tools.Bag.Exists(c => c.IsGun)) { gunless = 0f; return; } if ((gunless += dt) < 6f) return; gunless = 0f; gunlessIn = RoomNow; Request("gunless", 0, you.Chest, "", you);
        }
        /// <summary>Host: hangs one a step in front of him.</summary>
        void Lend(PitBody to)
        {
            if (to == null || gifts >= 4 * Run.Players) return; gifts++; var way = PitNav.Flat(to.Look); var from = Run.Water.Space ? to.Chest : to.Feet + Vector3.up * .3f; var at = from + (way.sqrMagnitude < .01f ? Vector3.forward : way.normalized) * 1.2f; if (!Run.Floor.Clear(to.Chest, at)) at = from; Hang(Pull("vec", "p90", "tec9", "m1014", "lever"), Run.Water.Space ? at : Run.OnFloor(at)); Slam("ON THE HOUSE", "SOMEBODY LOST A GUN");
        }
        void Pass() { for (int i = 1; i <= rings && i <= ringMarks.Length; i++) { if ((ringsHad & 1 << i) != 0) continue; var at = Place(ringMarks[i - 1]); foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing || (b.Chest - at).magnitude > 1.05f) continue; ringsHad |= 1 << i; if (b is PitSelf) { PitSelf.Buzz(0, .5f, .1f); PitSelf.Buzz(1, .5f, .1f); } Request("ring", i, at, "", b); break; } } }
        int learned, grabsWas, flingsWas;
        /// <summary>1: a hand has closed round the rail; 2: it pulled and let go. Each machine watches its own.</summary>
        void Learn()
        {
            foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing || learned == lesson * 100 + b.Index) continue; bool done = false; var you = b as PitSelf; if (you != null) { var f = you.Floats; if (f == null) continue; if (learned / 100 != lesson) { learned = lesson * 100 + 99; grabsWas = f.Grabs; flingsWas = f.Flings; } done = lesson == 1 ? f.Grabs > grabsWas || f.Held : f.Flings > flingsWas; } else done = Vector3.Distance(b.Chest, lessonAt) < 1.7f; if (!done) continue; if (you != null) learned = lesson * 100 + b.Index; Request("did", b.Index, b.Chest, "", b); }
        }
        internal override void Asked(string word, int a, Vector3 v, string text, PitBody from)
        {
            base.Asked(word, a, v, text, from); switch (word)
            {
                case "ring": Tell("ring", a); break; case "did": did |= 1 << a; break; case "pull": if (grab > 0 && share < 1f) { share = Mathf.Min(1f, share + a / 1000f); Tell("pulled", Mathf.RoundToInt(share * 1000f), from == null ? -1 : from.Index); } break;
                case "gunless": Lend(from); break; case "spat": Tell("lift", a, 0, Mark("hold" + (a % 2 == 0 ? 6 : 7)) + new Vector3(0f, -.6f, .9f)); break; case "man": if (a != 0 ? gunner < 0 || gunner >= Run.Bodies.Count || !Run.Bodies[gunner].Standing : from != null && gunner == from.Index) Tell("man", a != 0 && from != null ? from.Index : -1); break; case "turn": Tell("turn", from == null ? 0 : from.Index, a, v); break;
                case "moon": Played(a, v.x); Tell("moon", a, from == null ? 0 : from.Index, v); break;
            }
        }

        // ---------------------------------------------------------------- things without gravity

        /// <summary>Something that lies there, and hangs in the air as soon as gravity is off.</summary>
        void Drift(int n, Vector3 at, string model) { if (Run.Quiet) return; var m = Run.Prop(model); if (m == null) return; var l = new Loose { At = at, Floor = Run.OnFloor(at) + Vector3.up * .05f, Late = .25f * (n % 5), Turn = new Vector3(17f + 5f * n % 13, 23f - 7f * n % 17, 11f) }; l.Rig = new PitRig(m, Run.Stage, "Drift " + model); l.Rig.Root.SetPositionAndRotation(l.Floor, Quaternion.Euler(0f, n * 67f, 0f)); l.Rig.Light = Run.Floor.LightAt(at); l.Rig.Step(0f); loose.Add(l); }
        void Floats(Loose l, float dt)
        {
            if (l.Rig == null) return; if (l.Circle > 0f) { l.Age += dt; float a = l.Age * .55f + l.Late; l.Rig.Root.SetPositionAndRotation(l.At + new Vector3(Mathf.Cos(a) * l.Circle, l.High + Mathf.Sin(a * 2f + l.Late) * .8f, Mathf.Sin(a) * l.Circle), Quaternion.Euler(0f, l.Age * 60f, 0f)); l.Rig.Step(dt); return; }
            if (l.Age < 0f) return; l.Age += dt; float t = Mathf.Max(0f, l.Age - l.Late), k = 1f - Mathf.Exp(-.7f * t); l.Rig.Root.SetPositionAndRotation(Vector3.Lerp(l.Floor, l.At, k) + new Vector3(Mathf.Sin(t * .4f + l.Late * 9f), Mathf.Sin(t * .53f), Mathf.Cos(t * .37f)) * (.12f * k), l.Rig.Root.rotation * Quaternion.Euler(l.Turn * (dt * k))); l.Rig.Step(dt);
        }
        /// <summary>Little moons that dance round the star.</summary>
        void Dancers(bool on, Vector3 at) { for (int i = loose.Count - 1; i >= 0; i--) if (loose[i].Circle > 0f) { loose[i].Rig?.Dispose(); loose.RemoveAt(i); } if (!on || Run.Quiet) return; for (int i = 0; i < 6; i++) { var m = Run.Prop("drumoon_" + "abc"[i % 3]); if (m == null) continue; var l = new Loose { At = at, Circle = 7.5f + 1.5f * (i % 3), High = -1.5f + 1.7f * (i % 3), Late = i * 1.047f, Age = 0f, Rig = new PitRig(m, Run.Stage, "Dancer") }; l.Rig.Light = Color.white; loose.Add(l); } }
        /// <summary>Gravity goes off: everything in the room gets a pull upward one can see.</summary>
        void Whoosh() { if (Run.Quiet) return; PitSelf.Buzz(0, .6f, .3f); PitSelf.Buzz(1, .6f, .3f); var mid = Place("lever"); for (int i = 0; i < 34; i++) { var p = mid + new Vector3(Run.Fx.R(-7f, 7f), Run.Fx.R(.1f, 5f), Run.Fx.R(-10f, 10f)); Run.Fx.Line(p, p + Vector3.up * 2f, .035f, .5f, Fade(gold, .8f)); } for (int i = 0; i < 12; i++) Run.Fx.Burst(PitBit.Puff, mid + new Vector3(Run.Fx.R(-6f, 6f), .1f, Run.Fx.R(-9f, 9f)), 1, .4f, .35f, 1.6f, new Color(1f, .9f, .7f, .5f), -1.6f); }
        void Thud() { if (Run.Quiet) return; PitSelf.Buzz(0, .9f, .15f); PitSelf.Buzz(1, .9f, .15f); var at = Run.OnFloor(Place("lever")); Run.Sound.Play("bouncer_do_slam", at, .8f); for (int i = 0; i < 3; i++) Run.Fx.Flat(PitBit.Ring, at, .6f + i, 7f + 2f * i, .5f + .1f * i, Fade(gold, .8f)); for (int i = 0; i < 26; i++) { var p = at + new Vector3(Run.Fx.R(-6f, 6f), Run.Fx.R(1f, 7f), Run.Fx.R(-8f, 8f)); Run.Fx.Line(p, p + Vector3.down * 1.6f, .03f, .35f, Fade(cream, .7f)); } }

        // ---------------------------------------------------------------- the wind of the sun

        const float Warn = 1.4f, Blow = 3.4f;
        /// <summary>The stream of the gust at a place: soft at both ends. Whoever holds on does not feel it (PitFloat).</summary>
        Vector3 Blows(Vector3 at) { float t = gustAt - Warn; return gustAt < 0f || t < 0f || t > Blow ? Vector3.zero : gustWay * (3f * Mathf.Clamp01(t / .7f) * Mathf.Clamp01((Blow - t) / .9f)); }
        /// <summary>Test players have no real hands: near a rail they hold on.</summary>
        bool Holding(Vector3 at) { foreach (var b in Run.Bodies) if (b is PitPuppet && Vector3.Distance(b.Head, at) < 1.2f) return Run.Water.OnRail(b.Chest, 1.7f); return false; }
        void Gust(float dt)
        {
            float was = gustAt; gustAt += dt; if (gustAt > Warn + Blow) { gustAt = -1f; return; } if (was < Warn && gustAt >= Warn && !Run.Quiet) { PitSelf.Buzz(0, .4f, .6f); PitSelf.Buzz(1, .4f, .6f); }
            if (Run.Quiet) return; bool warn = gustAt < Warn; int n = warn ? 2 : 4; for (int i = 0; i < n; i++) { var at = Run.Eye + Run.Fx.Sphere() * Run.Fx.R(2.5f, 11f) - gustWay * 3f; Run.Fx.Line(at, at + gustWay * (warn ? 1.6f : 3.4f), warn ? .03f : .05f, warn ? .35f : .28f, Fade(warn ? gold : sun, warn ? .75f : .6f)); }
        }

        // ---------------------------------------------------------------- lift off: nobody moves but the world

        float shifted; Vector3[] homeOf; Transform[] land;
        void Sinking(float dt)
        {
            float was = sinkAt; sinkAt += dt; float t = sinkAt, low = 400f * Mathf.Pow(Mathf.Clamp01(t / 17f), 2.4f); Shift(-low); if (Run.Quiet || t > 26f) return;
            float power = Mathf.Clamp01(t) * Mathf.Clamp01((24f - t) / 4f); if ((int)(t * 9f) != (int)(was * 9f)) { PitSelf.Buzz(0, .22f * power + .05f, .09f); PitSelf.Buzz(1, .22f * power + .05f, .09f); }
            var window = Place("window"); if (t > 5f && t < 13f) for (int i = 0; i < 2; i++) { var at = window + new Vector3(Run.Fx.R(-9f, -3f), Run.Fx.R(2f, 6f), Run.Fx.R(-7f, 7f)); Run.Fx.Burst(PitBit.Puff, at, 1, .5f, Run.Fx.R(1f, 2.4f), .8f, new Color(1f, 1f, 1f, .5f), 0f, Vector3.down * 13f); } else if (t < 22f) { var at = window + new Vector3(Run.Fx.R(-6f, -2f), Run.Fx.R(0f, 5f), Run.Fx.R(-6f, 6f)); Run.Fx.Line(at, at + Vector3.down * (1f + t * .12f), .03f, .2f, Fade(cream, .5f)); }
        }
        /// <summary>The rooms of the city, so many meters below where they stand.</summary>
        void Shift(float y)
        {
            if (y == shifted && (y == 0f || homeOf != null)) return; if (homeOf == null) { if (y == 0f) return; var r = Run.Floor.Find("city"); if (r == null) return; var all = new List<Transform>(); foreach (int c in r.Chunks) { var t = Run.Floor.Scene == null ? null : Run.Floor.Scene.TrackChunk(c); if (t != null) all.Add(t); } land = all.ToArray(); homeOf = new Vector3[land.Length]; for (int i = 0; i < land.Length; i++) homeOf[i] = land[i].position; }
            shifted = y; for (int i = 0; i < land.Length; i++) if (land[i] != null) land[i].position = homeOf[i] + Vector3.up * y;
        }

        // ---------------------------------------------------------------- home

        void Falling(float dt) { fallFor -= dt; if (Run.Quiet) return; for (int i = 0; i < 5; i++) { var at = Run.Eye + new Vector3(Run.Fx.R(-5f, 5f), Run.Fx.R(-5f, 1f), Run.Fx.R(-5f, 5f)); Run.Fx.Line(at, at + Vector3.up * 3.4f, .05f, .22f, Fade(i % 2 == 0 ? orange : sun, .7f)); } if (fallFor <= 0f) { PitSelf.Buzz(0, 1f, .3f); PitSelf.Buzz(1, 1f, .3f); Run.Sound.Play("bouncer_do_slam", Run.Eye, .8f); for (int i = 0; i < Run.Bodies.Count; i++) { Run.Fx.Flat(PitBit.Ring, Run.Bodies[i].Feet, .5f, 6f, .7f, orange); Run.Fx.Burst(PitBit.Puff, Run.Bodies[i].Feet, 24, 5f, .7f, 1.2f, new Color(1f, .9f, .75f, .6f), 1f); } } }
        /// <summary>The regulars came along.</summary>
        void Crowd(int n)
        {
            if (Run.Quiet || n < 1 || n > 4) return; var at = Place("yard") + new Vector3(new[] { -5.2f, 5.2f, -2.2f, 2.4f }[n - 1], 0f, n < 3 ? 1.6f : 4.1f); string[] kinds = { "cosmonaught", "moonwalker", "rover", "cosmonaught", "ufo", "moonwalker" }; Run.Sound.Play("crowd_roar", at, n % 2 == 1 ? 1f : .6f); var eye = Place("start2"); var side = Vector3.Cross(Vector3.up, PitNav.Flat(eye - at).normalized);
            for (int i = 0; i < 3; i++) { PitModel m; string kind = kinds[(n * 2 + i) % kinds.Length]; if (!Run.FoeModels.TryGetValue(kind, out m)) continue; var p = at + side * ((i - 1) * 1.7f) + Vector3.up * (kind == "ufo" ? 2.2f : 0f); var r = new PitRig(m, Run.Stage, "Fan " + n + i, n + i); var d = PitNav.Flat(eye - p); r.Root.SetPositionAndRotation(p, Quaternion.LookRotation(d.sqrMagnitude < .01f ? Vector3.back : d.normalized)); r.Light = Run.Floor.LightAt(p + Vector3.up) * 1.15f; r.SetBase("idle"); if (r.Model.Has("taunt")) r.Play("taunt", .8f + .05f * ((n + i) % 5), false, .1f * i); crowd.Add(r); } Run.Fx.Confetti(at + Vector3.up * 2.5f, 24, 5f);
        }
        void Fireworks(float dt) { if (Run.Quiet || (fire -= dt) > 0f) return; fire = Run.Fx.R(.25f, .7f); var at = Place("start2") + new Vector3(Run.Fx.R(-14f, 14f), Run.Fx.R(16f, 26f), Run.Fx.R(14f, 30f)); var ink = Color.HSVToRGB(Run.Fx.R(0f, 1f), .55f, 1f); Run.Fx.Pop(PitBit.Star, at, 1f, 9f, .35f, Color.white); Run.Fx.Pop(PitBit.Ring, at, 1.5f, 13f, .7f, ink); Run.Fx.Burst(PitBit.Star, at, 34, 13f, 1.4f, 1.7f, ink, 4f); Run.Sound.Play("shirtgun_burst", at, .8f); }

        // ---------------------------------------------------------------- drawing

        static Color Fade(Color c, float a) { c.a = a; return c; }
        void Flat(PitFx fx, Vector3 at, float wide, PitBit cell, Color ink) { fx.Quad(at + new Vector3(-wide, 0, -wide), at + new Vector3(-wide, 0, wide), at + new Vector3(wide, 0, wide), at + new Vector3(wide, 0, -wide), cell, ink); }
        void Face(PitFx fx, Vector3 at, float wide, PitBit cell, Color ink) { var r = Run.Gaze * Vector3.right * wide; var u = Run.Gaze * Vector3.up * wide; fx.Quad(at - r - u, at - r + u, at + r + u, at + r - u, cell, ink); }
        void Draw(PitFx fx)
        {
            if (RoomNow < 0 || Run.Floor == null || !Run.Floor.Ready) return; float beat = .5f + .5f * Mathf.Sin(Run.Clock * 5f);
            if (point.HasValue) { var at = point.Value; for (int i = 0; i < 3; i++) { float k = Mathf.Repeat(Run.Clock * .9f - i * .33f, 1f); var c = at + Vector3.up * (2.6f - 1.7f * k); var r = Run.Gaze * Vector3.right * .55f; var u = Vector3.up * .45f; fx.Quad(c - r + u, c - r - u, c + r - u, c + r + u, PitBit.Chevron, Fade(gold, Mathf.Sin(k * Mathf.PI) * Mathf.Clamp01((Vector3.Distance(c, Run.Eye) - 1.2f) / .8f))); } var eye = Run.Eye + Vector3.down * .5f; var d = at + Vector3.up * .3f - eye; float far = d.magnitude; if (far > 3f) for (int i = 0; i < 6; i++) { float k = Mathf.Repeat(Run.Clock * .7f + i / 6f, 1f); Face(fx, eye + d.normalized * Mathf.Lerp(1.6f, Mathf.Min(far, 9f), k), .07f + .03f * k, PitBit.Disc, Fade(gold, .9f * (1f - k))); } }
            if (rings > 0) { bool first = true; for (int i = 1; i <= rings && i <= ringMarks.Length; i++) if ((ringsHad & 1 << i) == 0) { var at = Place(ringMarks[i - 1]); var way = (at - Run.Eye).normalized; var q = Quaternion.LookRotation(way); float w = 1.1f * (first ? 1f + .06f * beat : 1f); var r = q * Vector3.right * w; var u = q * Vector3.up * w; fx.Quad(at - r - u, at - r + u, at + r + u, at + r - u, PitBit.Ring, first ? gold : Fade(cream, .5f)); if (first) for (int k = 0; k < 3; k++) { float z = Mathf.Repeat(Run.Clock * .8f + k / 3f, 1f); var c = at + way * (z * 2f - 1f); r = q * Vector3.right * .3f; u = q * Vector3.up * .3f; fx.Quad(c - r - u, c - r + u, c + r + u, c + r - u, PitBit.Chevron, Fade(gold, Mathf.Sin(z * Mathf.PI))); } first = false; } }
            if (lesson > 0) { float close = Mathf.Clamp01((Vector3.Distance(Run.Eye, lessonAt) - .45f) / 1.25f); /* small and faint for whoever stands right at it */ if (close > .05f) for (int i = 0; i < 2; i++) { float k = Mathf.Repeat(Run.Clock * .8f + i * .5f, 1f); Face(fx, lessonAt + (Run.Eye - lessonAt).normalized * .3f * close, Mathf.Lerp(.75f, .25f, k) * Mathf.Lerp(.3f, 1f, close), PitBit.Ring, Fade(gold, Mathf.Sin(k * Mathf.PI) * Mathf.Lerp(.35f, 1f, close))); } }
            if (grab > 0) DrawGrab(fx, beat); DrawRide(fx, beat); DrawMoons(fx); foreach (var f in Run.Foes) if (f.Brain is RedGiant sun) sun.Warn(fx); else if (f.Brain is Toy toy) toy.Shine(fx);
            if (veil > .003f) { var c = Run.Eye + Run.Gaze * Vector3.forward * .24f; Vector3 r = Run.Gaze * Vector3.right * .9f, u = Run.Gaze * Vector3.up * .9f; fx.Fill(c - r - u, c - r + u, c + r + u, c + r - u, white ? new Color(1f, .97f, .90f, veil) : new Color(0f, 0f, 0f, veil)); }
        }
        void See(float far) { var you = Me; var eye = you == null || you.Loop == null || you.Loop.Rig == null ? null : you.Loop.Rig.Head; if (eye != null) eye.farClipPlane = far; }
    }
}
#endif
