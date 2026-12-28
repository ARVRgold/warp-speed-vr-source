#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>What every machine does by itself on this floor: the scanner that empties your pockets, pendulums and lamps, the disco light, the amplifiers with their share of the song, the sky with its loudspeakers and records, the crowd at the end. The host only says when.</summary>
    internal sealed partial class DeadAir
    {
        static readonly Color acid = new Color(.72f, 1f, .2f), violet = new Color(.62f, .4f, 1f), warmth = new Color(1f, .74f, .32f), gold = new Color(1f, .82f, .25f); static readonly Color[] parts = { new Color(1f, .3f, .3f), new Color(.35f, .75f, 1f), new Color(1f, .82f, .25f), new Color(1f, .4f, .85f) };
        /// <summary>Seconds into the stolen song (160 beats a minute, bars of 1.5 s); -1 while it is silent.</summary>
        internal float SongTime { get { double bar = Run.Score == null ? -1 : Run.Score.SongBar; return bar < 0 ? -1f : (float)bar * 1.5f; } }
        bool drawing, swings, disco, mute, sky, fallen; float dark; /// <summary>Seconds the tubes flicker before they go out, and how long they stay out.</summary>
        const float Warn = .6f, Unlit = 1.5f; int scan, lamp, lampBefore; float lampAt, dimTo = 1f, dimBy = 9f, buzz, roof, pulse; readonly int[] shown = new int[4]; readonly HashSet<int> scanned = new HashSet<int>(); readonly float[] discs = new float[8], gust = new float[8]; float updraft; readonly Dictionary<PitBody, float> struck = new Dictionary<PitBody, float>(); readonly List<PitRig> crowd = new List<PitRig>(); readonly List<GameObject> solids = new List<GameObject>(); int beatWas = -1;

        /// <summary>Names of marks, made once: these are asked for in every frame.</summary>
        static readonly string[] Pend = Names("pend", 3), Amp = Names("amp", 4), Disc = Names("disc", 8), Up = Names("up", 6), Lamp = Names("lamp", 12), Ways = Names("foe", 8); static string[] Names(string word, int n) { var l = new string[n + 1]; for (int i = 0; i <= n; i++) l[i] = word + i; return l; }

        /// <summary>Back to how the room was before anybody came.</summary>
        void Clean()
        {
            swings = disco = mute = sky = fallen = false; dark = 0f; scan = lamp = lampBefore = awake = step = 0; goalFor = 0; roof = 0f; dimTo = 1f; dimBy = 9f; scanned.Clear(); struck.Clear(); for (int i = 0; i < 4; i++) { Awake[i] = false; warm[i] = 0f; shown[i] = 0; } for (int i = 0; i < 8; i++) discs[i] = gust[i] = 0f; updraft = 0f; foreach (var r in crowd) r.Dispose(); crowd.Clear(); foreach (var g in solids) UnityEngine.Object.Destroy(g); solids.Clear();
            if (!drawing) { drawing = true; if (!Run.Quiet) Run.Fx.Extra += Draw; }
        }
        bool Spot(string mark, out Vector3 at, out float yaw) { return Run.Floor.Mark(RoomNow, mark, out at, out yaw); }
        Vector3 Place(string mark) { Vector3 at; float yaw; return Run.Floor.Mark(RoomNow, mark, out at, out yaw) ? at : Run.Floor.Rooms[RoomNow].Middle; }
        float Yaw(string mark) { Vector3 at; float yaw; Run.Floor.Mark(RoomNow, mark, out at, out yaw); return yaw; }
        double Count8 { get { return SongTime >= 0f ? SongTime / .375 : DeadBrain.BeatOf(Run); } }
        protected override void Dim(float to, float seconds) { dimTo = to; dimBy = 1f / Mathf.Max(.1f, seconds); }

        internal override void Perform(string word, int a, int b, Vector3 v, string text)
        {
            base.Perform(word, a, b, v, text); switch (word)
            {
                case "scan": scan = a; break;
                case "pend": swings = a != 0; break;
                case "disco": disco = a != 0; break;
                case "blink": dark = a == 0 ? 0f : .001f; if (a == 0) Run.Floor.Dim = dimTo; if (!Run.Quiet) Run.Sound.Play(a == 0 ? "lamp_on" : "lamp_out", Run.Eye + Vector3.up * 1.2f, a == 0 ? .8f : 1f); break;
                case "mute": mute = a != 0; break;
                case "lamp": if (a > lamp) { lampBefore = lamp; lamp = a; lampAt = Run.Clock; } break;
                case "amps": for (int i = 0; i < 4; i++) { Awake[i] = false; shown[i] = 0; } if (a >= 0) Solids(); break;
                case "warm": shown[a] = b; if (!Run.Quiet && b > 0 && b % 4 == 0) { var at = Place(Amp[a + 1]); Run.Sound.Play("laser_hum", at + Vector3.up, .25f + b * .03f); } break;
                case "amp": Wake(a, b); break;
                case "roof": roof = .001f; if (!Run.Quiet) { Run.Sound.Play("boom", Run.Eye + Vector3.up * 5f, 1f); Run.Shake(Run.Eye, 2f); } break;
                case "sky": sky = a != 0; break;
                case "fall": fallen = true; if (!Run.Quiet) { Run.Shake(Run.Eye, 3f); Run.Fx.Confetti(Run.Eye + Run.Gaze * Vector3.forward * 5f + Vector3.up * 3f, 90, 6f); } break;
                case "crowd": Crowd(); break;
            }
        }
        /// <summary>The big one follows the song, on every machine its own.</summary>
        void Tune(PitFoe f) { var big = f.Brain as BigHush; if (big != null && big.Song == null) { big.Song = () => Mathf.Max(0f, SongTime); big.Deck = Place("start1").y; } }
        /// <summary>What the real things do: amplifiers sleep and play, the scanner scans, the golden records turn and are gone while somebody has them. Every machine, every frame, nothing said over the wire.</summary>
        void Props()
        {
            Prop p; string here = Here; if (here == "01" && scan > 0 && props.TryGetValue("scanner", out p) && p.Rig != null) p.Rig.SetBase("scan"); if (here == "13") for (int i = 0; i < 4; i++) if (props.TryGetValue(Amp[i + 1], out p) && p.Rig != null) { p.Rig.SetBase(Awake[i] ? "play" : "sleep"); p.Rig.Glow = Awake[i] ? 1.1f + .7f * pulse : .8f + shown[i] * .04f; }
            if (here == "14") for (int i = 0; i < 8; i++) if (props.TryGetValue(Disc[i + 1], out p) && p.Rig != null) { bool there = !fallen && discs[i] <= Run.Clock; var o = p.Rig.Root.gameObject; if (o.activeSelf != there) o.SetActive(there); if (there) { p.Rig.Root.rotation = Quaternion.Euler(0, p.Yaw + Run.Clock * 40f, 0); p.Rig.Glow = 1f + .8f * pulse; } }
        }
        void Wake(int i, int count)
        {
            Awake[i] = true; shown[i] = 20; if (Run.Quiet) return; Prop box; if (props.TryGetValue(Amp[i + 1], out box)) box.Rig?.Play("wake"); var at = Place(Amp[i + 1]) + Vector3.up; Run.Sound.Play("amp_wake", at, 1f); Run.Fx.Pop(PitBit.Star, at, .6f, 4f, .35f, parts[count - 1]); Run.Fx.Flat(PitBit.Ring, at + Vector3.down, 1f, 14f, .8f, parts[count - 1]); Run.Fx.Burst(PitBit.Note, at, 14, 5f, .3f, 1.4f, parts[count - 1], -1f, Vector3.up); Run.Shake(at, 1.4f); PitSelf.Buzz(0, 1f, .35f); PitSelf.Buzz(1, 1f, .35f);
        }
        /// <summary>Amplifiers are things, so the floor does not know that they are solid.</summary>
        void Solids() { if (solids.Count > 0) return; for (int i = 1; i <= 4; i++) { Vector3 at; float yaw; if (!Spot(Amp[i], out at, out yaw)) continue; var g = new GameObject("Amp solid"); g.transform.SetParent(Run.Stage, false); g.transform.SetPositionAndRotation(at + Vector3.up * .95f, Quaternion.Euler(0, yaw, 0)); g.layer = 0; g.AddComponent<BoxCollider>().size = new Vector3(1.4f, 1.9f, .9f); solids.Add(g); } }

        internal override void Frame(float dt)
        {
            base.Frame(dt); if (RoomNow < 0) return; if (dark > 0f) { dark += dt; Run.Floor.Dim = dimTo * (dark > Warn ? .15f : dark % .6f < .26f ? .45f : .9f); } else if (Run.Floor.Dim != dimTo) Run.Floor.Dim = Mathf.MoveTowards(Run.Floor.Dim, dimTo, dt * dimBy); if (!Run.Quiet) Props(); string here = Here; int beat = (int)Math.Floor(Count8); bool tock = beat != beatWas; beatWas = beat; pulse = Mathf.Max(0f, pulse - dt * 4f); if (tock) pulse = 1f;
            if (scan > 0 && here == "01") Scan(); if (swings) Swing(tock); if (mute && !Run.Quiet) Feel(dt); if (here == "04" || here == "14") Rescue(here); if (here == "14") Hole(dt); if (disco && tock && !Run.Quiet) { var ball = Place("ball"); if (props.ContainsKey("ball") && props["ball"].Rig != null) props["ball"].Rig.Glow = 1.6f; Run.Fx.Pop(PitBit.Star, ball, .4f, 1.6f, .2f, Color.HSVToRGB(beat * .17f % 1f, .6f, 1f)); }
            if (here == "13" && !Run.Quiet) Hall(tock); if (sky) Air(dt, tock); foreach (var r in crowd) r.Step(dt);
        }

        // ---------------------------------------------------------------- 01: the scanner takes everything

        void Scan()
        {
            var gate = Place("scanner"); foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing || b.Feet.z < gate.z || !scanned.Add(b.Index)) continue; var self = b as PitSelf; if (self != null) { self.Tools.Clear(); PitSelf.Buzz(0, 1f, .4f); PitSelf.Buzz(1, 1f, .4f); } else for (int i = 0; i < 4 && b.Lose() != null; i++) { }
                if (Run.Quiet) continue; Run.Sound.Play("glint_red", gate + Vector3.up * 2f, 1f); Run.Sound.Play("conveyor", Place("tray"), 1f); Run.Fx.Pop(PitBit.Star, b.Chest, .3f, 1.6f, .3f, acid); Run.Fx.Burst(PitBit.Spark, b.Chest, 12, 4f, .12f, .6f, acid); for (int i = 0; i < 5; i++) Run.Fx.Line(b.Chest, Place("tray") + Vector3.up * .1f * i, .06f, .3f + .1f * i, Color.white);
            }
        }

        // ---------------------------------------------------------------- 09: pendulums on the beat

        const float Long = 4.4f, Wide = 2.15f; /// <summary>Where a blade is across the corridor, -1 to 1; it passes the middle on every second beat, the next one a beat later.</summary>
        float Blade(int i) { return Mathf.Sin((float)((Count8 + i) * Math.PI * .5)); }
        void Swing(bool tock)
        {
            for (int i = 0; i < 3; i++)
            {
                Vector3 top; float yaw; if (!Spot(Pend[i + 1], out top, out yaw)) continue; float k = Blade(i); var along = Quaternion.Euler(0, yaw, 0) * Vector3.forward; var across = Vector3.Cross(Vector3.up, along); var low = top + across * k * Wide; low.y = top.y - Mathf.Sqrt(Mathf.Max(.1f, Long * Long - k * k * Wide * Wide)); Prop p; if (props.TryGetValue(Pend[i + 1], out p) && p.Rig != null) p.Rig.Root.rotation = Quaternion.LookRotation(along, (top - low).normalized);
                if (tock && !Run.Quiet && Mathf.Abs(Blade(i)) < .35f) Run.Sound.Play("pendulum", low, .8f);
                foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; float last; if (struck.TryGetValue(b, out last) && Run.Clock - last < 1f) continue; var d = b.Feet - low; if (Mathf.Abs(Vector3.Dot(d, along)) > .42f || Mathf.Abs(Vector3.Dot(d, across)) > .62f) continue; struck[b] = Run.Clock; Run.Blame = "pendulum"; b.Hurt(12f, low, PitPain.Cut, -along * 6f + Vector3.up * 2f); Run.Blame = null; }
            }
        }

        // ---------------------------------------------------------------- 12: no sound; light and touch

        /// <summary>A knock in the hand on whose side the nearest ghost is; faster the closer it is. Straight ahead or behind: both hands.</summary>
        void Feel(float dt)
        {
            PitFoe near = null; float least = 12f; foreach (var f in Run.Foes) { if (f.Dead) continue; float d = Vector3.Distance(f.Middle, Run.Eye); if (d < least) { least = d; near = f; } } if (near == null || (buzz -= dt) > 0f) return; buzz = Mathf.Lerp(.16f, .8f, least / 12f); var to = PitNav.Flat(near.Middle - Run.Eye); float side = Vector3.SignedAngle(PitNav.Flat(Run.Gaze * Vector3.forward), to, Vector3.up), power = Mathf.Lerp(.9f, .25f, least / 12f); if (side < 25f || side > 155f) PitSelf.Buzz(0, power, .07f); if (side > -25f || side < -155f) PitSelf.Buzz(1, power, .07f);
            Run.Fx.Flat(PitBit.Ring, Run.OnFloor(near.Pos + Vector3.up), .3f, 2.2f, .5f, new Color(violet.r, violet.g, violet.b, .7f));
        }

        // ---------------------------------------------------------------- 04 and 14: nobody falls for good

        void Rescue(string here)
        {
            float under = here == "04" ? -1.6f : -7f, deck = Place("start1").y; foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Here || b.Feet.y > deck + under) continue; Vector3 at = Place("start1"); float least = float.PositiveInfinity; int n = here == "04" ? 6 : 6; for (int i = 1; i <= n; i++) { Vector3 m; float yaw; if (!Spot(here == "04" ? Ways[i] : Up[i], out m, out yaw)) continue; float d = PitNav.Flat(m - b.Feet).sqrMagnitude; if (d < least) { least = d; at = m; } } if (here == "14") { var boss = Place("boss"); at += PitNav.Flat(boss - at).normalized * 3.4f; /* beside the loudspeaker, not on it */ }
                b.Place(at, b.Look.sqrMagnitude > .1f ? Mathf.Atan2(b.Look.x, b.Look.z) * Mathf.Rad2Deg : 0f); if (here == "04") { Run.Blame = "the shaft"; b.Hurt(12f, at, PitPain.Fall, Vector3.zero); Run.Blame = null; } if (!Run.Quiet) { Run.Sound.Play("whistle_fall", at, .7f); Run.Fx.Burst(PitBit.Puff, at, 8, 3f, .5f, .5f, Color.white, 0f); }
            }
        }

        /// <summary>The hole in the roof is no hiding place: what lives down there breathes out, and whoever is in it finds himself on the rim again.</summary>
        void Hole(float dt)
        {
            const float Edge = 13.5f; float deck = Place("start1").y; var mid = Place("boss"); mid.y = deck; foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Here || b.Feet.y > deck - .8f || Run.Clock < gust[b.Index]) continue; var d = PitNav.Flat(b.Feet - mid); float far = d.magnitude; if (far > Edge) continue; gust[b.Index] = Run.Clock + 1f; var way = far > .3f ? d / far : Vector3.back; var at = b.Feet;
                if (b.Standing && !fallen) { var was = Run.Blame; Run.Blame = "the hole"; b.Hurt(3f, at, PitPain.Noise, Vector3.zero); Run.Blame = was; }
                // A blink, and you stand on the rim and look at him. No throw: at the end of an hour nobody's stomach wants that.
                b.Place(mid + way * (Edge + 1.5f), Mathf.Atan2(-way.x, -way.z) * Mathf.Rad2Deg); if (b is PitSelf) { PitSelf.Buzz(0, 1f, .3f); PitSelf.Buzz(1, 1f, .3f); }
                if (!Run.Quiet) { Run.Sound.Play("coldsnap_do_gust", at, 1f); Run.Sound.Play("whistle_fall", at, .5f); Run.Fx.Burst(PitBit.Puff, at, 12, 9f, .7f, .7f, new Color(.8f, .75f, 1f, .8f), -2f, Vector3.up, .4f); Run.Fx.Flat(PitBit.Ring, at, .6f, 5f, .5f, new Color(.75f, .6f, 1f)); }
            }
            // The air that comes up can be seen before you try it.
            if (!Run.Quiet && !fallen && (updraft -= dt) < 0f) { updraft = .14f; float a = Run.Fx.R(0f, 6.283f); Run.Fx.Burst(PitBit.Puff, mid + new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * Run.Fx.R(10f, 12.3f) + Vector3.down * 2.5f, 1, 7f, .45f, 1.1f, new Color(.7f, .6f, 1f, .35f), -3f, Vector3.up, .15f); }
        }

        // ---------------------------------------------------------------- 13: the amplifiers

        void Hall(bool tock)
        {
            for (int i = 0; i < 4; i++)
            {
                var at = Place(Amp[i + 1]); if (Awake[i]) { if (tock) { Run.Fx.Flat(PitBit.Ring, at, .8f, 4.5f, .45f, parts[i]); Run.Fx.Burst(PitBit.Note, at + Vector3.up * 1.4f, 1, 2f, .26f, 1.2f, parts[i], -1f, Vector3.up); } }
                else if (shown[i] > 0) { float k = shown[i] / 20f; Run.Fx.Flat(PitBit.Ring, at, Mathf.Lerp(5f, 1.6f, k), Mathf.Lerp(5f, 1.6f, k), .05f, Color.Lerp(Color.white, warmth, k)); var self = Near2(at); if (self) { PitSelf.Buzz(0, .2f + .6f * k, .05f); PitSelf.Buzz(1, .2f + .6f * k, .05f); } }
                else if (tock) Run.Fx.Flat(PitBit.Ring, at, 1.6f, 2.2f, .5f, new Color(1f, 1f, 1f, .4f));
            }
            // While he holds his finger to his lips you hear nothing but your heart.
            bool hush = false; foreach (var f in Run.Foes) { var h = f.Brain as Hush; if (h != null && !f.Dead && h.Mute > 0f) hush = true; } if (Run.Sound != null && Run.Sound.Muffled != hush) Run.Sound.Muffled = hush; if (Run.Score != null) Run.Score.Quiet = hush;
        }
        bool Near2(Vector3 at) { foreach (var b in Run.Bodies) if (b is PitSelf && PitNav.Flat(b.Feet - at).magnitude < 2.4f) return true; return false; }

        // ---------------------------------------------------------------- 14: the night over the venue

        void Air(float dt, bool tock)
        {
            float deck = Place("start1").y; foreach (var f in Run.Foes) Tune(f); if (fallen) return; foreach (var b in Run.Bodies)
            {
                if (!(b is PitSelf) || !b.Standing) continue;
                // The loudspeakers throw you up with the drum while you stand on one; in the air you fly by yourself.
                if (tock) for (int i = 1; i <= 6; i++) { var at = Place(Up[i]); float high = b.Feet.y - deck; if (PitNav.Flat(b.Feet - at).magnitude < 2.3f && high < 1f) { SpeedModifierBus.RaiseVelocityImpulse(Vector3.up, 5.5f); PitSelf.Buzz(0, .7f, .08f); PitSelf.Buzz(1, .7f, .08f); Run.Sound.Play("subwoofer_do_bark", at, .5f); } }
                for (int i = 0; i < 8; i++) { if (discs[i] > Run.Clock || Vector3.Distance(b.Chest, Place(Disc[i + 1])) > 1.9f) continue; discs[i] = Run.Clock + 9f; var way = b.Velocity.sqrMagnitude > 1f ? b.Velocity.normalized : b.Look; SpeedModifierBus.RaiseVelocityImpulse((way + Vector3.up * .25f).normalized, 6f); b.Heal(6f, 5f); Run.Sound.Play("pick_found", b.Chest, .9f); Run.Fx.Burst(PitBit.Star, b.Chest, 16, 7f, .22f, .7f, gold); PitSelf.Buzz(0, .9f, .2f); PitSelf.Buzz(1, .9f, .2f); }
            }
        }

        // ---------------------------------------------------------------- the audience

        /// <summary>Everybody you beat stands there in front of the stage, and they clap in time.</summary>
        void Crowd()
        {
            if (Run.Quiet) return; Run.Sound.Play("crowd_roar", Place("crowd4"), 1f); var kinds = new List<string>(); foreach (string k in Cast) if (k != "bighush" && k != "hush" && k != "levels" && k != "cease" && k != "desist" && k != "bouncer" && k != "loanshark" && Run.FoeModels.ContainsKey(k)) kinds.Add(k); if (kinds.Count == 0) return;
            for (int i = 1; i <= 14; i++) { Vector3 at; float yaw; if (!Spot("crowd" + i, out at, out yaw)) continue; var r = new PitRig(Run.FoeModels[kinds[(i * 5) % kinds.Count]], Run.Stage, "Fan " + i, i); r.Root.SetPositionAndRotation(at, Quaternion.Euler(0, yaw, 0)); r.Light = Run.Floor.LightAt(at + Vector3.up); r.SetBase("idle"); if (r.Model.Has("taunt")) { int k = i; r.Happened = e => { }; r.Play("taunt", .8f + .05f * (k % 5), false, .1f * (k % 4)); } crowd.Add(r); }
            Run.Fx.Confetti(Place("mic") + Vector3.up * 4f, 120, 7f);
        }

        // ---------------------------------------------------------------- light drawn by hand

        bool Bare(string prop) { return Run.Prop(prop) == null; }
        static void Slab(PitFx fx, Vector3 c, Quaternion turn, Vector3 size, Color ink)
        {
            Vector3 x = turn * Vector3.right * size.x * .5f, y = turn * Vector3.up * size.y * .5f, z = turn * Vector3.forward * size.z * .5f; var dark = ink * .7f; dark.a = ink.a; var low = ink * .5f; low.a = ink.a; fx.Quad(c - x - y - z, c - x + y - z, c + x + y - z, c + x - y - z, PitBit.Band, ink); fx.Quad(c + x - y + z, c + x + y + z, c - x + y + z, c - x - y + z, PitBit.Band, ink); fx.Quad(c - x - y + z, c - x + y + z, c - x + y - z, c - x - y - z, PitBit.Band, dark); fx.Quad(c + x - y - z, c + x + y - z, c + x + y + z, c + x - y + z, PitBit.Band, dark); fx.Quad(c - x + y - z, c - x + y + z, c + x + y + z, c + x + y - z, PitBit.Band, low);
        }
        static void Glow(PitFx fx, Vector3 at, float r, Color ink, PitBit cell = PitBit.Disc) { var x = Vector3.right * r; var z = Vector3.forward * r; at.y += .03f; fx.Quad(at - x - z, at - x + z, at + x + z, at + x - z, cell, ink); }
        void Draw(PitFx fx)
        {
            if (RoomNow < 0 || Run.Floor == null) return; string here = Here; float t = Run.Clock;
            if (here == "01" && scan > 0) { var g = Place("scanner"); float y = Mathf.PingPong(t * 1.6f, 2.5f); var side = Vector3.right * 1.6f; if (Bare("scanner")) { Slab(fx, g - side + Vector3.up * 1.4f, Quaternion.identity, new Vector3(.18f, 2.8f, .5f), new Color(.1f, .1f, .12f, 1f)); Slab(fx, g + side + Vector3.up * 1.4f, Quaternion.identity, new Vector3(.18f, 2.8f, .5f), new Color(.1f, .1f, .12f, 1f)); } var a = g - side + Vector3.up * (y + .1f); var b = g + side + Vector3.up * (y + .1f); fx.Quad(a, a + Vector3.up * .07f, b + Vector3.up * .07f, b, PitBit.Band, acid); fx.Quad(a - Vector3.up * .5f, a, b, b - Vector3.up * .5f, PitBit.Streak, new Color(acid.r, acid.g, acid.b, .22f)); }
            if (here == "09" && props.ContainsKey("pend1"))
                for (int i = 0; i < 3; i++) { var top = Place(Pend[i + 1]); var along = Quaternion.Euler(0, Yaw(Pend[i + 1]), 0) * Vector3.forward; var across = Vector3.Cross(Vector3.up, along); float k = swings ? Blade(i) : 0f; var low = top + across * k * Wide; low.y = top.y - Mathf.Sqrt(Long * Long - k * k * Wide * Wide); var floor = new Vector3(top.x, Place("item1").y, top.z); Glow(fx, floor, .5f, new Color(gold.r, gold.g, gold.b, .25f + .5f * (1f - Mathf.Abs(k)))); if (!Bare("pendulum")) continue; var dir = (top - low).normalized; var turn = Quaternion.LookRotation(along, dir); Slab(fx, (top + low) * .5f, turn, new Vector3(.07f, Long, .07f), new Color(.75f, .6f, .25f, 1f)); Slab(fx, low + dir * .3f, turn, new Vector3(.95f, .5f, .06f), new Color(.92f, .92f, 1f, 1f)); }
            if (disco) { var ball = Place("ball"); float y = Place("start1").y; int beat = beatWas; for (int i = 0; i < 9; i++) { float a = i * 40f + t * 24f, r = 2.2f + i % 3 * 2.3f; var on = new Vector3(ball.x, y, ball.z) + Quaternion.Euler(0, a, 0) * Vector3.forward * r; var ink = Color.HSVToRGB((i * .11f + beat * .13f) % 1f, .75f, 1f); ink.a = .25f + .45f * pulse; Glow(fx, on, .75f, ink); if (i % 3 == 0) { var w = Vector3.Cross(on - ball, Run.Gaze * Vector3.forward).normalized; ink.a = .07f + .1f * pulse; fx.Quad(ball - w * .06f, on - w * .7f, on + w * .7f, ball + w * .06f, PitBit.Streak, ink); } } if (Bare("mirrorball")) for (int i = 0; i < 3; i++) Slab(fx, ball, Quaternion.Euler(i * 30f, t * 50f + i * 30f, i * 45f), Vector3.one * .62f, new Color(.8f, .85f, 1f, 1f)); }
            if (here == "12" && lamp > 0) for (int i = 1; i <= lamp; i++) { var at = Place(Lamp[i]); float k = i == lamp ? Mathf.Clamp01((t - lampAt) * 2f) : i > lampBefore ? 1f : .45f; bool goes = i == lamp; if (goes) k *= .8f + .2f * Mathf.Sin(t * 5f); var floor = Place("start1").y; var on = new Vector3(at.x, floor, at.z); Glow(fx, on, 1.7f, new Color(warmth.r, warmth.g, warmth.b, .5f * k)); Slab(fx, at, Quaternion.identity, new Vector3(.5f, .1f, .5f), new Color(1f, .9f, .7f, k)); var w = Vector3.Cross(Vector3.up, Run.Gaze * Vector3.forward).normalized; fx.Quad(at - w * .25f, on - w * 1.4f, on + w * 1.4f, at + w * .25f, PitBit.Streak, new Color(warmth.r, warmth.g, warmth.b, .16f * k)); }
            if (here == "13")
            {
                for (int i = 1; i <= 4; i++) { if (!props.ContainsKey(Amp[i])) continue; var at = Place(Amp[i]); var turn = Quaternion.Euler(0, Yaw(Amp[i]), 0); var ink = Awake[i - 1] ? parts[i - 1] : new Color(.25f, .25f, .3f); if (Bare("amp")) { Slab(fx, at + Vector3.up * .95f, turn, new Vector3(1.4f, 1.9f, .8f), new Color(.09f, .09f, .11f, 1f)); for (int k = 0; k < 2; k++) { var c = at + turn * new Vector3(0, .55f + k * .8f, .42f); float r = .33f + (Awake[i - 1] ? .05f * pulse : 0f); Vector3 x = turn * Vector3.right * r, y = Vector3.up * r; fx.Quad(c - x - y, c - x + y, c + x + y, c + x - y, PitBit.Disc, ink); } } if (Awake[i - 1]) { var top = at + Vector3.up * 11f; var w = Vector3.Cross(Vector3.up, Run.Gaze * Vector3.forward).normalized * (.6f + .3f * pulse); fx.Quad(at - w, top - w * 2f, top + w * 2f, at + w, PitBit.Streak, new Color(ink.r, ink.g, ink.b, .22f + .2f * pulse)); } }
                if (roof > 0f) { roof += Time.deltaTime; var up = Run.Floor.Rooms[RoomNow].Middle; up.y = Run.Floor.Rooms[RoomNow].Boxes[0].max.y - .3f; float r = Mathf.Min(13f, roof * 3.4f); var x = Vector3.right * r; var z = Vector3.forward * r; fx.Quad(up - x - z, up - x + z, up + x + z, up + x - z, PitBit.Disc, new Color(.5f, .55f, 1f, .95f)); fx.Quad(up - x * .8f - z * .8f, up - x * .8f + z * .8f, up + x * .8f + z * .8f, up + x * .8f - z * .8f, PitBit.Star, Color.white); }
            }
            if (!sky || fallen) return; bool flat = Bare("disc"); for (int i = 0; i < 8; i++) { if (discs[i] > t) continue; var at = Place(Disc[i + 1]); var turn = Quaternion.Euler(0, Yaw(Disc[i + 1]) + t * 40f, 0); Vector3 x = turn * Vector3.right * 1.3f, y = Vector3.up * 1.3f; if (flat) { fx.Quad(at - x - y, at - x + y, at + x + y, at + x - y, PitBit.Disc, gold); fx.Quad(at - x * .3f - y * .3f, at - x * .3f + y * .3f, at + x * .3f + y * .3f, at + x * .3f - y * .3f, PitBit.Disc, new Color(.2f, .1f, .25f, 1f)); } fx.Quad(at - x * 1.25f - y * 1.25f, at - x * 1.25f + y * 1.25f, at + x * 1.25f + y * 1.25f, at + x * 1.25f - y * 1.25f, PitBit.Ring, new Color(gold.r, gold.g, gold.b, .4f + .5f * pulse)); }
            for (int i = 1; i <= 6; i++) { var at = Place(Up[i]); for (int k = 0; k < 4; k++) { float h = Mathf.Repeat((float)Count8 * .5f + k * .25f, 1f); Glow(fx, at + Vector3.up * h * 9f, 1.9f - h * .6f, new Color(violet.r, violet.g, violet.b, .55f * (1f - h)), PitBit.Ring); } }
        }
    }
}
#endif
