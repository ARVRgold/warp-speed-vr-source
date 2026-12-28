#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>What every machine does by itself on this floor: the things of each room, the four pedals, the click and its four silent beats, what one carries to a hole, trophies, how much light is left, arrows, the veil. The host only says when.</summary>
    internal sealed partial class HomeSweetHome
    {
        static readonly Color gold = new Color(1f, .82f, .25f), mint = new Color(.45f, 1f, .78f), pink = new Color(1f, .3f, .72f), red = new Color(1f, .22f, .3f), volt = new Color(.45f, .95f, 1f), violet = new Color(.68f, .42f, 1f), orange = new Color(1f, .55f, .18f), green = new Color(.35f, 1f, .45f), white_ = new Color(1f, .97f, .9f);
        static readonly Color[] partInk = { new Color(.35f, .55f, 1f), new Color(.45f, .95f, 1f), new Color(1f, .82f, .25f), new Color(1f, .3f, .72f), new Color(.45f, 1f, .5f) };
        bool drawing; Vector3? point; float dimTo = 1f, dimBy = 9f, veil, veilTo, veilBy = 1f, gazeFor, party, fire, flash; bool white; Vector3 gazeAt; readonly List<GameObject> solids = new List<GameObject>();

        void Clean() { veil = veilTo = 0f; owner.Clear(); done_.Clear(); waiting.Clear(); Tidy(); Furnish(RoomNow); }
        /// <summary>Nothing of the last room lives on.</summary>
        void Tidy()
        {
            point = null; dimTo = 1f; dimBy = 9f; flash = 0f; grab = 0; share = 0f; gazeFor = 0f; party = 0f; NoRide(); Friends0(); Guests(false); Pedals0(); Leads(0, 0); ready = 0; talk = 0f; act_ = 0; dims = 0; pad = null; padHit = false; parts_ = 0; Quiet_(false); clicks = false; toClick = 99f; HomeWorld.Clear(); foreach (var g in solids) Gone_(g); solids.Clear(); gateA = gateB = null; for (int i = 0; i < 4; i++) { pilotAt[i] = -1; wet[i] = 0f; } Parts(); Tubs9(); if (!drawing) { drawing = true; if (!Run.Quiet) Run.Fx.Extra += Draw; }
        }
        bool Spot(string mark, out Vector3 at, out float yaw) { return Run.Floor.Mark(RoomNow, mark, out at, out yaw); }
        Vector3 Place(string mark) { Vector3 at; float yaw; return Run.Floor.Mark(RoomNow, mark, out at, out yaw) ? at : Run.Floor.Rooms[Mathf.Max(0, RoomNow)].Middle; }
        float Yaw(string mark) { Vector3 at; float yaw; Run.Floor.Mark(RoomNow, mark, out at, out yaw); return yaw; }
        static Vector3 At0(float x, float y, float z) { return PitStage.Home + new Vector3(x, y, z); }
        protected override void Dim(float to, float seconds) { dimTo = to; dimBy = 1f / Mathf.Max(.1f, seconds); }
        static void Gone_(GameObject g) { if (g == null) return; g.SetActive(false); UnityEngine.Object.Destroy(g); }
        GameObject Box(Vector3 middle, float yaw, Vector3 size) { var g = new GameObject("Home solid"); g.layer = 0; g.transform.SetParent(Run.Stage, false); g.transform.SetPositionAndRotation(middle, Quaternion.Euler(0, yaw, 0)); g.AddComponent<BoxCollider>().size = size; solids.Add(g); return g; }
        /// <summary>The three big drums of 08 are piled up from many boxes that end in one plane: a head that comes close to it finds no way out any more, not even with full jets. One round body a hand in front of them, and it slides off as from any wall.</summary>
        void Tubs9() { Tub9(At0(-78f, 11.7f, 299.35f), Vector3.forward, 10.45f, 15.3f); Tub9(At0(-107.8f, 2.35f, 313.4f), Vector3.up, 8.34f, 12.33f); Tub9(At0(-69f, 5.35f, 286.5f), Vector3.up, 6.55f, 4.33f); }
        void Tub9(Vector3 foot, Vector3 along, float radius, float length)
        {
            const int n = 30; var p = new Vector3[n * 2]; var t = new List<int>(); for (int i = 0; i < n; i++) { float w = i * Mathf.PI * 2f / n; p[i] = new Vector3(Mathf.Sin(w) * radius, 0f, Mathf.Cos(w) * radius); p[n + i] = p[i] + Vector3.up * length; int k = (i + 1) % n; t.AddRange(new[] { i, n + i, k, k, n + i, n + k }); if (i > 1) t.AddRange(new[] { 0, i, i - 1, n, n + i - 1, n + i }); }
            var g = new GameObject("Home drum"); g.layer = 0; g.transform.SetParent(Run.Stage, false); g.transform.SetPositionAndRotation(foot, Quaternion.FromToRotation(Vector3.up, along)); var m = new Mesh { name = "Home drum", vertices = p, triangles = t.ToArray() }; m.RecalculateBounds(); var c = g.AddComponent<MeshCollider>(); c.convex = true; c.sharedMesh = m; solids.Add(g);
        }
        void Unbox(ref GameObject g) { if (g == null) return; solids.Remove(g); Gone_(g); g = null; }

        // ---------------------------------------------------------------- the rooms and what stands in them

        /// <summary>A part of a room that is only a picture: shown or not, on this machine.</summary>
        void Seen(string part, bool on) { var r = Run.Floor == null ? null : Run.Floor.Find(part); if (r == null || r.Renderers == null) return; foreach (var x in r.Renderers) if (x != null) x.forceRenderingOff = !on; }
        /// <summary>As everything stands when nobody is about.</summary>
        void Parts() { foreach (string p in new[] { "s01t", "s11bt", "s03a", "s03b", "s03c", "s03d1", "s03d2", "s10g1", "s11g1" }) Seen(p, true); foreach (string p in new[] { "s10g2", "s10g3", "s11g2" }) Seen(p, false); for (int i = 1; i <= 8; i++) Seen("s10l" + i, true); for (int i = 1; i <= 5; i++) Seen("s11l" + i, false); }
        const float Far = 260f; void See() { var you = Me; var eye = you == null || you.Loop == null || you.Loop.Rig == null ? null : you.Loop.Rig.Head; if (eye != null && eye.farClipPlane < Far) eye.farClipPlane = Far; }

        readonly Dictionary<string, int> owner = new Dictionary<string, int>(StringComparer.Ordinal); readonly HashSet<int> done_ = new HashSet<int>();
        Prop Put_(int room, string name, string model, Vector3 at, float yaw, float size = 1f, string loop = null, float light = .2f)
        {
            Put(name + "|" + model, at, Mathf.RoundToInt(yaw)); owner[name] = room; var p = props[name]; if (p.Rig == null) return p; if (size != 1f) p.Rig.Root.localScale = Vector3.one * size; if (loop != null && p.Rig.Model.Has(loop)) p.Rig.SetBase(loop); p.Rig.Light = Color.Lerp(p.Rig.Light, Color.white, light); return p;
        }
        Prop Put_(int room, string name, string model, string mark, float size = 1f, string loop = null, float up = 0f) { Vector3 at; float yaw; Run.Floor.Mark(room, mark, out at, out yaw); return Put_(room, name, model, at + Vector3.up * up, yaw, size, loop); }
        PitRig Thing(string name) { Prop p; return props.TryGetValue(name, out p) ? p.Rig : null; }
        /// <summary>The things of a room, on every machine: when one starts in it, and when its door opens, so that nothing pops up.</summary>
        void Furnish(int room)
        {
            if (room < 0 || Run.Floor == null || !done_.Add(room)) return; string id = Run.Floor.Rooms[room].Id; switch (id)
            {
                case "01": case "11b": { float z = id == "01" ? 0f : 76f; Put_(room, "drums" + id, "drumkit", At0(41.9f, 0f, 21.8f + z - (z > 0f ? .3f : 0f)), 180f); Put_(room, "bass" + id, "playbass", At0(43.8f, 0f, 21.6f + z - (z > 0f ? .4f : 0f)), id == "01" ? 170f : 180f); Put_(room, "guitar" + id, "playguitar", id == "01" ? At0(47f, 0f, 21.1f) : At0(46.8f, 0f, 97.1f), id == "01" ? 215f : 210f); Put_(room, "keys" + id, "playkeys", id == "01" ? At0(47.9f, 0f, 18.7f) : At0(47.8f, 0f, 94.5f), 270f); Put_(room, "mike" + id, "micstand", id == "01" ? At0(44.6f, 0f, 20.2f) : At0(44.9f, 0f, 96.8f), 180f); if (id == "11b") for (int i = 0; i < 3; i++) Put_(room, "pedal" + (i + 1), "playpedal_" + "abc"[i], At0(43.9f + .6f * i, 0f, 95.1f), 180f, 1.4f); break; }
                case "01b": Put_(room, "walkie", "walkie", "walkie1"); break;
                case "02": { string[] m = { "stomp_fuzz", "stomp_wah", "stomp_echo", "stomp_trem" }; for (int i = 1; i <= 4; i++) { Put_(room, "stomp" + i, m[i - 1], "stomp" + i); Put_(room, "lamp" + i, "pedallamp", "lamp" + i); } break; }
                case "04": break;
                case "05": for (int i = 1; i <= 6; i++) { Vector3 at; float yaw; Run.Floor.Mark(room, "trophy" + i, out at, out yaw); var foot = new Vector3(at.x + .9f, PitStage.Home.y + 6f, at.z); Put_(room, "stand" + i, "trophystand", foot, 90f, .85f); var t = trophies[i - 1]; var turn = Quaternion.Euler(0f, 90f, 0f); var p = Put_(room, "trophy" + i, t.Id, foot + turn * t.At, 90f, t.Size, null, .3f); if (p.Rig != null) p.Rig.Root.rotation = turn * Quaternion.Euler(t.Turn); } break;
                case "07": for (int i = 1; i <= 5; i++) Put_(room, "box" + i, "fusebox", "fuse" + i); Put_(room, "click", "greenlamp", "click1"); break;
                case "08": for (int i = 1; i <= 6; i++) Put_(room, "cymbal" + i, "cymbal", "cymbal" + i); break;
                case "11": { string[] m = { "cable_low", "cable_echo", "cable_hook", "cable_power", "cable_beat" }; for (int i = 1; i <= 5; i++) { Put_(room, "lead" + i, m[i - 1], "plug" + i, 1f, null, .4f); Put_(room, "hole" + i, "jackhole", "hole" + i); } break; }
            }
        }
        void Unfurnish(int keep) { foreach (var name in new List<string>(owner.Keys)) if (owner[name] != keep) { base.Perform("take", 0, 0, Vector3.zero, name); owner.Remove(name); } done_.RemoveWhere(r => r != keep); }

        struct Trophy { public string Id; public float Size; public Vector3 Turn, At, From; public Color Ink; public string Sound; }
        static readonly Trophy[] trophies =
        {
            new Trophy { Id = "shirtgun", Size = 15f, Turn = new Vector3(-14f, 0f, 0f), At = new Vector3(0f, 3.06f, -2.12f), From = new Vector3(0f, 5.8f, 5.7f), Ink = pink, Sound = "shirtgun_burst" }, new Trophy { Id = "hailgun", Size = 4f, At = new Vector3(0f, 1.89f, -.58f), From = new Vector3(.2f, 6.7f, 1.7f), Ink = volt, Sound = "boom" }, new Trophy { Id = "raygun_echo", Size = 16f, Turn = new Vector3(-14f, 0f, 0f), At = new Vector3(0f, 3.38f, -1.91f), From = new Vector3(0f, 6.8f, 4f), Ink = green, Sound = "jelly_zap" },
            new Trophy { Id = "chainguitar", Size = 7f, Turn = new Vector3(0f, 0f, -12f), At = new Vector3(.13f, 4.82f, -.89f), From = new Vector3(-.3f, 2.9f, -.4f), Ink = red, Sound = "headliner_boom" }, new Trophy { Id = "bow", Size = 8f, At = new Vector3(0f, 6.94f, -.3f), From = new Vector3(0f, 7.6f, -.1f), Ink = gold, Sound = "hook_fire" }, new Trophy { Id = "grapple", Size = 20f, Turn = new Vector3(-16f, 0f, 0f), At = new Vector3(0f, 3.54f, -2.05f), From = new Vector3(0f, 7f, 3f), Ink = orange, Sound = "hook_fire" }
        };

        // ---------------------------------------------------------------- words

        internal override void Perform(string word, int a, int b, Vector3 v, string text)
        {
            if (word == "room") { if (a != RoomNow) Tidy(); Furnish(a); Unfurnish(a); } else if (word == "bound") Furnish(a); if (word == "goal" || word == "slam") { text = Keys(text); if (Run.Quiet || PitTest.Driving) Debug.Log("HOME " + (RoomNow < 0 ? "" : Here) + " " + BeatSeconds.ToString("0") + " s: " + word + " " + text + " | alive " + Run.Alive); } base.Perform(word, a, b, v, text); if (word == "cue") Stems_(); if (Rides(word, a, b, v, text) || Bands(word, a, b, v, text)) return; switch (word)
            {
                case "point": point = a != 0 ? v : (Vector3?)null; break;
                case "lift": if (a >= 0 && a < Run.Bodies.Count && Run.Bodies[a].Owned && Run.Bodies[a].Standing) Run.Bodies[a].Place(v + new Vector3((a % 2) * .7f, .1f, (a / 2) * .7f), b); break;
                case "grab": Grab(a, b, v, text); break;
                case "pulled": share = a / 1000f; tugged = .25f; break;
                case "look": gazeAt = v; gazeFor = a / 10f; break;
                case "fireworks": party = 7f; break;
                case "veil": veilTo = a / 100f; white = b != 0; veilBy = 1f / Mathf.Max(.05f, v.x); break;
                case "f10talk": talk = a / 10f; Thing("walkie")?.SetBase("talk"); break;
                case "f10live": live = a; if (a == 0) for (int i = 1; i <= 4; i++) if (hot[i] > 0f) Stomped(i, false); break;
                case "f10stomp": Stomped(a, b != 0); break;
                case "f10leads": Leads(a, b); break;
                case "f10lead": Lead_(a, b, v); break;
                case "f10ready": ready = a; for (int i = 1; i <= 6; i++) Thing("stand" + i)?.SetBase((a & 1 << i) != 0 ? "ready" : "idle"); break;
                case "f10fire": Fired(a); break;
                case "f10small": { var f = Run.Find(a); if (f != null) f.Scale = b / 100f; break; }
                case "f10dim": Dims_(a); break;
                case "f10act": act_ = a; Acts_(); break;
                case "f10pad": pad = a != 0 ? v : (Vector3?)null; padHit = false; if (a != 0) { Put_(RoomNow, "pad", "stomp_fuzz", v, Me == null ? 180f : Me.Look.x == 0f ? 180f : Mathf.Atan2(-Me.Look.x, -Me.Look.z) * Mathf.Rad2Deg, 1.25f, null, .5f); if (!Run.Quiet) { Run.Sound.Play("pickup_item", v + Vector3.up, 1f); Run.Fx.Pop(PitBit.Ring, v + Vector3.up, .5f, 5f, .5f, red); } } break;
                case "f10padhit": if (!padHit) { padHit = true; Thing("pad")?.Play("press", 1f, true); if (!Run.Quiet && pad.HasValue) { Run.Sound.Play("thump", pad.Value, 1f); Run.Fx.Pop(PitBit.Star, pad.Value + Vector3.up, 1f, 7f, .25f, Color.white); } } break;
                case "sky": { var f = Run.Find(a); (f?.Brain as SkyBoss)?.News(b); break; }
            }
        }
        internal override void Asked(string word, int a, Vector3 v, string text, PitBody from)
        {
            base.Asked(word, a, v, text, from); switch (word)
            {
                case "pull": if (grab > 0 && share < 1f) { share = Mathf.Min(1f, share + a / 1000f); Tell("pulled", Mathf.RoundToInt(share * 1000f), from == null ? -1 : from.Index); } break;
                case "f10stomp": if (a >= 1 && a <= 4 && (live & 1 << a) != 0 && hot[a] <= 0f && rest[a] <= 0f) { stamped++; Debug.Log("HOME pedal " + a + " pressed by " + (from == null ? -1 : from.Index)); Tell("f10stomp", a, 1); } break;
                case "f10lead": { if (a < 1 || a > leads.Count) break; var p = leads[a - 1]; int to = Mathf.RoundToInt(v.z); if (to == 2 && p.State == 1) Tell("f10lead", a, 2, new Vector3(from == null ? 0 : from.Index, v.y, 0f)); else if (to == 3 && p.State == 2) Tell("f10lead", a, 3); break; }
                case "f10drop": if (a >= 1 && a <= leads.Count && leads[a - 1].State == 2) Tell("f10lead", a, 1, v); break;
                case "f10fire": if (a >= 1 && a <= 6 && (ready & 1 << a) != 0) { Tell("f10fire", a); Sweep_(a, from); } break;
                case "f10ring": if (a >= 1 && a <= 6 && cymbals && (rung & 1 << a) == 0) Tell("f10ring", a); break;
                case "f10padhit": if (pad.HasValue && !padHit) Tell("f10padhit"); break;
                case "f10note": Tell("f10note", a, from == null ? 0 : from.Index, v); break;
                case "f10pedal": Tell("f10pedal", a, from == null ? 0 : from.Index, v); break;
            }
        }

        internal override void Frame(float dt)
        {
            base.Frame(dt); if (RoomNow < 0) return; See(); Click(dt); flash = Mathf.Max(0f, flash - dt * 1.1f); if (Here == "07") Lit7(); { float want = Mathf.Min(1f, dimTo + (Here == "07" ? .42f * flash : 0f)) * (HomeWorld.Hole ? .74f : 1f); if (Run.Floor.Dim != want) Run.Floor.Dim = Mathf.MoveTowards(Run.Floor.Dim, want, dt * (HomeWorld.Hole || Here == "07" ? Mathf.Max(3f, dimBy) : dimBy)); }
            veil = Mathf.MoveTowards(veil, veilTo, dt * veilBy); if (gazeFor > 0f) gazeFor -= dt; if (talk > 0f && (talk -= dt) <= 0f) Thing("walkie")?.SetBase("idle"); if (grab > 0) Hands_(dt); Riding_(dt); Caught(dt); Pedals(dt); LeadHands(dt); Pads(dt); Band_(dt); if (party > 0f) { party -= dt; Fireworks(dt); }
            if (Run.Host && waiting.Count > 0 && !(clicks && (HomeWorld.Hole || toClick < 2.8f))) { Say(waiting[0]); waiting.RemoveAt(0); }
        }
        float talk;

        // ---------------------------------------------------------------- falling

        readonly float[] wet = new float[4]; internal int caught;
        /// <summary>Over the rim of the cable car it goes far down: the car has you again.</summary>
        void Caught(float dt)
        {
            if (Here != "03" || riding != 3) return; var deck = Place("deck1"); foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; int k = b.Index & 3; wet[k] -= dt; if (wet[k] > 0f || b.Feet.y > deck.y - 2f && (gateA == null || PitNav.Flat(b.Feet - deck).magnitude < 14f)) continue; wet[k] = 1.5f; b.Place(deck + new Vector3(k * .7f - 1f, .1f, 0f), b is PitSelf ? Mathf.Atan2(b.Look.x, b.Look.z) * Mathf.Rad2Deg : 270f); caught++; if (!Run.Quiet) Run.Sound.Play("hook_land", deck, .8f); }
        }

        // ---------------------------------------------------------------- 02: the four pedals

        const float Holds = 20f; int live, stamped; readonly float[] hot = new float[5], rest = new float[5], asked9 = new float[5]; static readonly string[] stemOf = { "fuzz", "wah", "echo", "tremolo" }, lampOf = { "fuzz", "wah", "echo", "trem" }; static readonly Color[] pedalInk = { orange, green, volt, violet };
        void Pedals0() { live = 0; stamped = 0; for (int i = 0; i < 5; i++) hot[i] = rest[i] = asked9[i] = 0f; }
        void Stomped(int k, bool on)
        {
            if (k < 1 || k > 4) return; hot[k] = on ? Holds : 0f; rest[k] = on ? 0f : 5f; if (k == 1) HomeWorld.Fuzz = on; else if (k == 2) HomeWorld.Wah = on; else if (k == 3) HomeWorld.Echo = on; else HomeWorld.Slices = on; Stems_(); var s = Thing("stomp" + k); if (s != null) { s.SetBase(on ? "hot" : "idle"); s.Play(on ? "press" : "up"); } var l = Thing("lamp" + k); if (l != null) { l.SetBase(on ? lampOf[k - 1] : "idle"); l.Glow = on ? 1.6f : 1f; } if (Run.Quiet) return; var at = Place("stomp" + k) + Vector3.up; Run.Sound.Play(on ? "amp_wake" : "lamp_out", at, 1f); if (!on) return; Run.Fx.Pop(PitBit.Star, at, 1f, 6f, .22f, Color.white); for (int i = 0; i < 3; i++) Run.Fx.Flat(PitBit.Ring, Place("stomp" + k), 1.5f, 12f + i * 9f, .6f + .25f * i, pedalInk[k - 1]); Run.Fx.Burst(PitBit.Note, at + Vector3.up, 16, 7f, .4f, 1.3f, pedalInk[k - 1], 1f); PitSelf.Buzz(0, .7f, .15f); PitSelf.Buzz(1, .7f, .15f);
        }
        void Pedals(float dt)
        {
            if (Here != "02") return; for (int k = 1; k <= 4; k++)
            {
                rest[k] -= dt; asked9[k] -= dt; if (hot[k] > 0f) { hot[k] -= dt; if (hot[k] <= 0f) { hot[k] = .01f; if (Run.Host) Tell("f10stomp", k, 0); } continue; } if ((live & 1 << k) == 0 || rest[k] > 0f || asked9[k] > 0f) continue; var at = Place("stomp" + k); foreach (var b in Run.Bodies) if (b.Owned && b.Standing && Presses(b, at, .95f, 1.35f)) { asked9[k] = .3f; /* its own clock: with `rest` the host turned down everybody who plays alone (0.5.0 to 0.5.4) */ Request("f10stomp", k, Vector3.zero, "", b); break; }
            }
        }
        /// <summary>On top of it, or a hand that comes down on it; the test players only have to come near.</summary>
        static bool Presses(PitBody b, Vector3 at, float tall, float wide)
        {
            var flat = PitNav.Flat(b.Feet - at).magnitude; if (b.Feet.y > at.y - .4f && b.Feet.y < at.y + tall + 1.4f && (flat < wide * .62f || flat < wide && b.Feet.y > at.y + .12f)) return true; /* right on it, or in the air over it */ var you = b as PitSelf; if (you == null) return flat < wide + 1.1f && Mathf.Abs(b.Feet.y - at.y) < 1.6f; if (flat > wide + 1.4f) return false; for (int h = 0; h < 2; h++) { var hand = you.Hands[h]; if (hand.Tracked && PitNav.Flat(hand.At - at).magnitude < wide * .8f && hand.At.y < at.y + tall + .28f && hand.At.y > at.y && hand.V.y < -.7f) return true; } return false;
        }
        /// <summary>The music has these four, too: only what is on is heard.</summary>
        void Stems_()
        {
            var s = Run.Score; if (s == null || Run.Quiet) return; string now = s.Now; if (now == "r02") for (int i = 0; i < 4; i++) s.Stem(stemOf[i], hot[i + 1] > 0f ? 1f : 0f); else if (now == "boss1") for (int i = 0; i < 5; i++) s.Stem(dimOrder[i], i < dims ? 0f : 1f); else if (now == "boss3") for (int i = 0; i < 5; i++) s.Stem(plugOrder[i], In_(i + 1) ? 1f : 0f);
        }
        static readonly string[] dimOrder = { "echo", "hook", "chord", "beat", "low" }, plugOrder = { "low", "echo", "hook", "chord", "beat" };

        // ---------------------------------------------------------------- the click: a green lamp and both hands say it one beat before, then four beats of nothing

        bool clicks, lampOn; float toClick = 99f, sinceClick = 99f, holeFor = 2f, beatFor = .5f; int act_, tick_;
        void Quiet_(bool on) { if (HomeWorld.Hole == on) return; HomeWorld.Hole = on; HomeWorld.HoleAt = Run.Clock; if (Run.Quiet) return; Run.Score?.Hole(on); if (Run.Sound != null) { Run.Sound.Muffled = on; if (on) Run.Sound.Hush(); } }
        void Click(float dt)
        {
            var s = Run.Quiet ? null : Run.Score; string now = s == null ? "" : s.Now; bool home = Here == "11b" && now == "home"; clicks = Here == "07" || Here == "10" && act_ == 2 || home; if (!clicks) { toClick = sinceClick = 99f; if (lampOn) Lamp(false); Quiet_(false); return; }
            if (Here == "07") { if (s != null && now == "r07" && s.At["click"].Count > 0) { holeFor = 2.5f; beatFor = .625f; Near__(s); } else if (s == null) { float k = Mathf.Repeat(Run.Clock, 20f); holeFor = 2.5f; beatFor = .625f; toClick = Mathf.Repeat(17.5f - k, 20f); sinceClick = Mathf.Repeat(k - 17.5f, 20f); } else { toClick = sinceClick = 99f; } }
            else if (home) { holeFor = 1.5f; beatFor = .375f; toClick = 178.5f - s.InLoop; sinceClick = -toClick; if (toClick < 0f) toClick = 99f; if (sinceClick < 0f) sinceClick = 99f; } else if (s != null && now != "boss2") { toClick = sinceClick = 99f; } else { holeFor = 1.79f; beatFor = .4478f; OffOpen.Clock9(Run, out toClick, out sinceClick); }
            bool lamp = toClick < beatFor * 1.05f, hole = sinceClick < holeFor; if ((lamp || hole) != lampOn) Lamp(lamp || hole); if (hole && sinceClick < dt * 1.5f + .02f && !HomeWorld.Hole) { PitSelf.Buzz(0, 1f, .12f); PitSelf.Buzz(1, 1f, .12f); tick_ = 0; } if (hole) { int n = (int)(sinceClick / beatFor); if (n != tick_) { tick_ = n; PitSelf.Buzz(0, .35f, .05f); PitSelf.Buzz(1, .35f, .05f); } } if (!home) Quiet_(hole);
        }
        void Near__(PitScore s) { var list = s.At["click"]; float t = s.InLoop, all = s.LoopSeconds; toClick = sinceClick = 99f; for (int i = 0; i < list.Count; i++) { float d = list[i].F() - t; toClick = Mathf.Min(toClick, d < 0f ? d + all : d); sinceClick = Mathf.Min(sinceClick, d <= 0f ? -d : all - d); } }
        void Lamp(bool on) { lampOn = on; Thing("click")?.SetBase(on ? "shine" : "idle"); if (!on || Run.Quiet) return; if (!HomeWorld.Hole) Run.Sound.Flat("lamp_on", .8f); PitSelf.Buzz(0, .8f, .16f); PitSelf.Buzz(1, .8f, .16f); }
        /// <summary>The green lamp and four dots before your eyes; one goes out with every silent beat. One sees that this is meant.</summary>
        void DrawClick(PitFx fx)
        {
            if (!lampOn) return; var turn = Run.Gaze * Quaternion.Euler(19f, 0f, 0f); Vector3 c = Run.Eye + turn * Vector3.forward * 1.2f, r = turn * Vector3.right, u = turn * Vector3.up; bool hole = sinceClick < holeFor; int left = hole ? 4 - Mathf.Clamp((int)(sinceClick / beatFor), 0, 3) : 4; float pulse = hole ? 0f : 1f - Mathf.Clamp01(toClick / beatFor);
            void Dot(Vector3 at, float w, PitBit cell, Color ink) { fx.Quad(at - r * w - u * w, at - r * w + u * w, at + r * w + u * w, at + r * w - u * w, cell, ink); }
            fx.Fill(c - r * .17f - u * .034f, c - r * .17f + u * .034f, c + r * .17f + u * .034f, c + r * .17f - u * .034f, new Color(.04f, .06f, .10f, .82f)); var up = c + u * .075f - turn * Vector3.forward * .004f; Dot(up, .052f + .02f * pulse, PitBit.Disc, new Color(.1f, .9f, .35f, .4f)); Dot(up - turn * Vector3.forward * .003f, .03f, PitBit.Disc, hole ? new Color(.75f, 1f, .8f) : new Color(.4f, 1f, .5f)); for (int i = 0; i < 4; i++) { var at = c + r * ((i - 1.5f) * .075f) - turn * Vector3.forward * .005f; Dot(at, .021f, PitBit.Disc, i < left ? new Color(.4f, 1f, .5f) : new Color(.16f, .24f, .22f)); }
        }

        // ---------------------------------------------------------------- what one carries to a hole: a cable, five fuses, five cables

        sealed class Lead { public int State, Carrier = -1, Hand; public Vector3 At, From, Hole; public float Age, HoleYaw; } readonly List<Lead> leads = new List<Lead>(); int leadKind; bool carrying; int leadHand;
        internal override bool Full9(int hand) { return carrying && leadHand == hand; } bool In_(int k) { return k >= 1 && k <= leads.Count && leads[k - 1].State == 3; } int InAll { get { int n = 0; foreach (var p in leads) if (p.State == 3) n++; return n; } }
        void Leads(int n, int kind)
        {
            leads.Clear(); leadKind = kind; carrying = false; for (int k = 1; k <= n; k++)
            {
                var p = new Lead(); if (kind == 1) { p.Hole = At0(44.62f, 1.02f, 22.5f); p.HoleYaw = 180f; p.From = At0(44.75f, .14f, 19.5f); p.At = Place("exit") + Vector3.up; Put_(RoomNow, "lead1", "cable_hook", p.At, 0f, .42f, "wiggle", .4f); }
                else if (kind == 2) { p.Hole = Place("fuse" + k); p.HoleYaw = Yaw("fuse" + k); p.At = p.Hole; } else { p.Hole = Place("hole" + k) + (k == 3 ? Vector3.back * 4f : Vector3.zero); /* the middle one is in the thing itself, which stands in front of the wall */ p.HoleYaw = 180f; p.At = Place("plug" + k) + Vector3.up * .4f; p.From = Place("plug" + k) + new Vector3(0f, .1f, -3.4f); } leads.Add(p);
            }
        }
        float LeadSize { get { return leadKind == 1 ? .42f : leadKind == 2 ? .8f : 1f; } } float Grabs { get { return leadKind == 1 ? .5f : .75f; } } float Fits { get { return leadKind == 1 ? .55f : 1.05f; } }
        /// <summary>0 waits, 1 lies there and glows, 2 somebody carries it, 3 in.</summary>
        void Lead_(int k, int state, Vector3 v)
        {
            if (k < 1 || k > leads.Count) return; var p = leads[k - 1]; if (p.State == 3) return; int was = p.State; p.State = state; p.Age = 0f; if (state == 1 && v != Vector3.zero) p.At = v; if (state == 2) { p.Carrier = Mathf.RoundToInt(v.x); p.Hand = Mathf.RoundToInt(v.y); if (!Run.Quiet) Run.Sound.Play("rein_grab", p.At, 1f); } else p.Carrier = -1; if (leadKind == 2 && Thing("lead" + k) == null) Put_(RoomNow, "lead" + k, "fuse", p.At, 90f, .8f, null, .85f);
            var rig = Thing("lead" + k); if (state != 3) { rig?.SetBase(leadKind == 2 ? "idle" : "wiggle", .2f); if (leadKind == 2) Thing("box" + k)?.SetBase("call"); if (leadKind == 3) { var own = Thing("hole" + k); own?.SetBase("call"); if (own != null) own.Root.position = p.Hole; } if (state == 1 && was == 0 && !Run.Quiet) { Run.Fx.Pop(PitBit.Ring, p.At, .4f, 4f, .5f, Ink_(k)); Run.Sound.Play("pickup_item", p.At, .8f); } return; }
            p.At = p.Hole; if (rig != null) { rig.Root.SetPositionAndRotation(p.Hole, Quaternion.Euler(0f, leadKind == 2 ? p.HoleYaw : p.HoleYaw + 180f, 0f)); rig.Play("in", 1f, true); if (leadKind == 2) rig.SetBase("lit"); else rig.SetBase("hot"); } var hole = Thing(leadKind == 2 ? "box" + k : "hole" + k); if (hole != null) { hole.SetBase(leadKind == 2 ? "lit" : "hot"); hole.Play("in"); hole.Glow = 1.5f; } if (leadKind == 3) { Seen("s11l" + k, true); Stems_(); }
            if (Run.Quiet) return; var way = Quaternion.Euler(0f, p.HoleYaw, 0f) * Vector3.forward; Run.Sound.Play("h_plug", p.At, 1f, null, false, leadKind == 1 ? 1.5f : leadKind == 2 ? 1.2f : .9f); if (leadKind != 2) Run.Sound.Play(leadKind == 3 ? "boom" : "amp_wake", p.At, 1f); Run.Fx.Sparks(p.At, way, 24, gold, 9f); float big = leadKind == 1 ? .4f : leadKind == 2 ? .8f : 2.4f; for (int i = 0; i < 4; i++) Run.Fx.Pop(PitBit.Ring, p.At + way * (.3f + i * .5f * big), .4f * big, (2f + i * 1.6f) * big, .45f + i * .14f, i % 2 == 0 ? Ink_(k) : gold); Run.Fx.Burst(PitBit.Note, p.At + way * big, 18, 7f * Mathf.Min(1f, big), .4f * big, 1.4f, Ink_(k), 0f, way); PitSelf.Buzz(0, .9f, .3f); PitSelf.Buzz(1, .9f, .3f);
        }
        Color Ink_(int k) { return leadKind == 1 ? pink : leadKind == 2 ? gold : partInk[(k - 1) % 5]; }
        void LeadHands(float dt)
        {
            carrying = false; for (int k = 1; k <= leads.Count; k++)
            {
                var p = leads[k - 1]; p.Age += dt; var rig = Thing("lead" + k); if (p.State == 2)
                {
                    var by = p.Carrier >= 0 && p.Carrier < Run.Bodies.Count ? Run.Bodies[p.Carrier] : null; if (by == null || !by.Here || !by.Standing) { if (Run.Host) Tell("f10lead", k, 1, Run.OnFloor(p.At + Vector3.up * .5f) + Vector3.up * .95f); continue; } var you = by as PitSelf; var turn = Quaternion.LookRotation(PitNav.Flat(by.Look).sqrMagnitude > .01f ? PitNav.Flat(by.Look) : Vector3.forward) * (leadKind == 2 ? Quaternion.Euler(0f, 0f, 0f) : Quaternion.identity);
                    if (you != null) { var hand = you.Hands[p.Hand & 1]; p.At = hand.At; carrying = true; leadHand = p.Hand & 1; if (rig != null) rig.Root.SetPositionAndRotation(hand.At, leadKind == 2 ? Quaternion.Slerp(turn, hand.Turn, .5f) : Quaternion.Slerp(turn, hand.Turn, .6f)); if (hand.Tracked && hand.Grip < .3f && p.Age > .3f) { p.Age = 0f; Request("f10drop", k, Run.OnFloor(hand.At) + Vector3.up * .95f, "", you); continue; } } else { p.At = by.Chest + PitNav.Flat(by.Look).normalized * .5f; if (rig != null) rig.Root.SetPositionAndRotation(p.At, turn); }
                    if (by.Owned && p.Age > .25f && Vector3.Distance(p.At, p.Hole) < (you == null ? 1.9f : Fits)) { p.Age = 0f; Request("f10lead", k, new Vector3(0f, 0f, 3f), "", by); }
                }
                else if (p.State == 1)
                {
                    if (rig != null) { rig.Root.position = p.At + Vector3.up * (.06f * Mathf.Sin(Run.Clock * 2.1f)); if (leadKind != 3) rig.Root.rotation = Quaternion.Euler(leadKind == 1 ? -35f : 0f, Run.Clock * 40f, 0f); } if (p.Age < .3f) continue; foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; var you = b as PitSelf; if (you == null) { if (Vector3.Distance(b.Chest, p.At) < 1.8f) { p.Age = 0f; Request("f10lead", k, new Vector3(0f, 0f, 2f), "", b); break; } continue; } for (int h = 0; h < 2; h++) if (you.Hands[h].Tracked && you.Hands[h].Grip > .6f && Vector3.Distance(you.Hands[h].At, p.At) < Grabs && (h != you.Main || you.Hands[h].GripWas <= .6f)) { p.Age = 0f; PitSelf.Buzz(h, .8f, .08f); Request("f10lead", k, new Vector3(0f, h, 2f), "", you); break; } }
                }
            }
        }
        void DrawLeads(PitFx fx, float beat)
        {
            for (int k = 1; k <= leads.Count; k++)
            {
                var p = leads[k - 1]; var ink = Ink_(k); if (leadKind != 2) { Vector3 a = p.From, b = p.At, prior = a; var tail = Thing("lead" + k); if (tail != null) tail.TryPoint("tail", out b); if (((a + b) * .5f - Run.Eye).sqrMagnitude < 6400f) { int n = leadKind == 1 ? 14 : 18; float slack = leadKind == 1 ? .5f : p.State == 2 ? 1f : 1.6f, floor = p.From.y; for (int i = 1; i <= n; i++) { float s = i / (float)n; var q = Vector3.Lerp(a, b, s); q.y = Mathf.Max(floor, Mathf.Lerp(a.y, b.y, s * s * s) - Mathf.Sin(s * Mathf.PI) * 2.6f * slack); q += Vector3.Cross(Vector3.up, (b - a).normalized) * (Mathf.Sin(s * 9f + k) * .4f * slack * Mathf.Sin(s * Mathf.PI)); float w = leadKind == 1 ? .02f : .13f; fx.Cord(prior, q, w * 1.35f, new Color(.09f, .06f, .14f), Run.Eye); fx.Cord(prior, q, w, Color.Lerp(ink, Color.black, p.State == 3 ? 0f : .35f), Run.Eye); if (p.State == 3) fx.Cord(prior, q, w * .5f, Color.Lerp(Color.white, ink, Mathf.Repeat(s * 3f - Run.Clock * 2f, 1f)), Run.Eye); prior = q; } } }
                float size = leadKind == 1 ? .2f : leadKind == 2 ? .42f : .75f; if (p.State == 1) { float big = Mathf.Clamp(Vector3.Distance(p.At, Run.Eye) / 14f, 1f, 3f); Face(fx, p.At + (Run.Eye - p.At).normalized * .3f, (size + .06f * beat) * big, PitBit.Ring, gold); Arrows(fx, p.At + Vector3.up * .45f, gold, big); } else if (p.State == 2) { var hole = p.Hole; float big = Mathf.Clamp(Vector3.Distance(hole, Run.Eye) / 12f, 1f, 4f); Face(fx, hole + (Run.Eye - hole).normalized * .4f, (size + .08f * beat) * big, PitBit.Ring, pink); Arrows(fx, hole + Vector3.up * size * 2f, pink, big); }
            }
        }

        // ---------------------------------------------------------------- 05: trophies that fire, and the big red one of 11

        int ready, fired_; Vector3? pad; bool padHit;
        void Pads(float dt)
        {
            if (pad.HasValue && !padHit) foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; float flat = PitNav.Flat(b.Feet - pad.Value).magnitude; if (Presses(b, pad.Value, 1.1f, 1.5f) || flat < 1.3f && Mathf.Abs(b.Feet.y - pad.Value.y) < 2f) { Request("f10padhit", 0, Vector3.zero, "", b); break; } }
            if (Here != "05" || ready == 0) return; for (int k = 1; k <= 6; k++) { if ((ready & 1 << k) == 0 || (asked_ & 1 << k) != 0) continue; var at = Place("trigger" + k); foreach (var b in Run.Bodies) if (b.Owned && b.Standing && PitNav.Flat(b.Feet - at).magnitude < (b is PitSelf ? 1.35f : 1.7f) && b.Feet.y > at.y - .75f && b.Feet.y < at.y + 2.4f) { if (Run.Clock < askAt) break; askAt = Run.Clock + .4f; Request("f10fire", k, Vector3.zero, "", b); break; } }
        }
        int asked_; float askAt;
        /// <summary>Host: whoever stands in front of this trophy.</summary>
        void Sweep_(int k, PitBody by) { float z = Place("trophy" + k).z, x = Place("trophy" + k).x; foreach (var f in Run.Foes.ToArray()) if (!f.Dead && !f.Brain.Thing && Mathf.Abs(f.Pos.z - z) < 7.2f && f.Pos.x > x + .5f) f.Wound(260f, f.Middle, Vector3.right * 9f + Vector3.up * 4f, PitPain.Bash, by == null ? -1 : by.Index, 1f); }
        void Fired(int k)
        {
            if (k < 1 || k > 6) return; ready &= ~(1 << k); fired_++; var s = Thing("stand" + k); if (s != null) { s.SetBase("spent"); s.Play("press"); } if (Run.Quiet) return; var t = trophies[k - 1]; var p = props["stand" + k]; var turn = Quaternion.Euler(0f, 90f, 0f); Vector3 from = p.At + turn * t.From, mid = new Vector3(Place("foe1").x, Place("item1").y + .6f, p.At.z); Run.Sound.Play(t.Sound, from, 1f); Run.Sound.Play("boom", mid, 1f); PitSelf.Buzz(0, 1f, .3f); PitSelf.Buzz(1, 1f, .3f); Thing("trophy" + k)?.Hurt(1f); Run.Fx.Pop(PitBit.Star, from, 1.5f, 8f, .22f, Color.white); for (int i = -3; i <= 3; i++) { var to = mid + new Vector3(Run.Fx.R(-2.5f, 2.5f), 0f, i * 2f); Run.Fx.Line(from, to, .5f, .35f, t.Ink); Run.Fx.Line(from, to, .18f, .4f, Color.white); Run.Boom(to, 1.9f, t.Ink, null); } Run.Fx.Burst(PitBit.Confetti, mid + Vector3.up, 60, 11f, .24f, 1.6f, t.Ink, 6f); Run.Fx.Flat(PitBit.Ring, mid, 2f, 15f, .5f, t.Ink);
        }

        // ---------------------------------------------------------------- 07: what gives light

        void Lit7()
        {
            dimTo = .14f + .13f * InAll; dimBy = 1.2f; bool light = false; foreach (var b in Run.Bodies) { var you = b as PitSelf; if (you != null && you.Standing) { if (you.Tools.Held != null && you.Tools.Held.IsGun && you.Hands[you.Main].Trigger > .55f) light = true; } } foreach (var f in Run.Foes) if (!f.Dead && f.Rig != null && f.Rig.Action != null && (f.Rig.Action == "zap" || f.Rig.Action == "ground" || f.Rig.Action.StartsWith("press", StringComparison.Ordinal))) light = true; if (light) flash = Mathf.Min(1f, flash + Time.deltaTime * 9f); HomeWorld.Light = null; for (int k = leads.Count; k >= 1; k--) if (leads[k - 1].State == 3) { HomeWorld.Light = leads[k - 1].Hole + Vector3.up * .6f; break; }
        }

        // ---------------------------------------------------------------- 10 and 11: how much is left

        int dims; void Dims_(int n)
        {
            int was = dims; dims = n; Seen("s10g1", n < 2); Seen("s10g2", n >= 2 && n < 4); Seen("s10g3", n >= 4); int pools = Mathf.RoundToInt(n * 1.6f); for (int i = 1; i <= 8; i++) Seen("s10l" + i, i > pools); dimTo = 1f - .085f * n; dimBy = 1.5f; Stems_(); if (Run.Quiet || n <= was) return; Run.Sound.Flat("h_dim", 1f); var at = Place("boss2") + Vector3.up * 12f; for (int i = 0; i < 3; i++) Run.Fx.Pop(PitBit.Ring, at, 26f - i * 6f, 3f, .8f + .2f * i, violet);
        }
        void Acts_() { if (act_ == 3 || act_ == 4) { bool full = act_ == 4; Seen("s11g1", !full); Seen("s11g2", full); dimTo = full ? 1f : .8f; dimBy = .8f; if (full && !Run.Quiet) { var at = Place("boss2") + Vector3.up * 9f; for (int i = 0; i < 5; i++) Run.Fx.Pop(PitBit.Ring, at, 4f, 30f + 16f * i, .9f + .25f * i, partInk[i]); } } if (act_ == 2) { dimTo = .6f; dimBy = 1.5f; } Stems_(); }

        // ---------------------------------------------------------------- drawing

        void Fireworks(float dt) { if (Run.Quiet || (fire -= dt) > 0f) return; fire = Run.Fx.R(.3f, .8f); bool room = Here == "11b"; var at = room ? At0(44.5f + Run.Fx.R(-9f, 9f), Run.Fx.R(5f, 11f), Run.Fx.R(62f, 76f)) : Run.Eye + new Vector3(Run.Fx.R(-26f, 26f), Run.Fx.R(12f, 26f), Run.Fx.R(26f, 48f)); var ink = Color.HSVToRGB(Run.Fx.R(0f, 1f), .55f, 1f); float k = room ? .5f : 1f; Run.Fx.Pop(PitBit.Star, at, k, 9f * k, .35f, Color.white); Run.Fx.Pop(PitBit.Ring, at, 1.5f * k, 13f * k, .7f, ink); Run.Fx.Burst(PitBit.Star, at, 34, 13f * k, 1.4f * k, 1.7f, ink, 4f); Run.Sound.Play("shirtgun_burst", at, .7f); }
        static Color Fade(Color c, float a) { c.a = a; return c; }
        void Flat(PitFx fx, Vector3 at, float wide, PitBit cell, Color ink) { fx.Quad(at + new Vector3(-wide, 0, -wide), at + new Vector3(-wide, 0, wide), at + new Vector3(wide, 0, wide), at + new Vector3(wide, 0, -wide), cell, ink); }
        void Face(PitFx fx, Vector3 at, float wide, PitBit cell, Color ink) { var r = Run.Gaze * Vector3.right * wide; var u = Run.Gaze * Vector3.up * wide; fx.Quad(at - r - u, at - r + u, at + r + u, at + r - u, cell, ink); }
        /// <summary>Three arrows that run down to a place.</summary>
        void Arrows(PitFx fx, Vector3 at, Color ink, float big = 1f) { for (int i = 0; i < 3; i++) { float k = Mathf.Repeat(Run.Clock * .9f - i * .33f, 1f); var c = at + Vector3.up * ((1.5f - 1.2f * k) * big); var r = Run.Gaze * Vector3.right * (.3f * big); var u = Vector3.up * (.25f * big); fx.Quad(c - r + u, c - r - u, c + r - u, c + r + u, PitBit.Chevron, Fade(ink, Mathf.Sin(k * Mathf.PI))); } }
        void Draw(PitFx fx)
        {
            if (RoomNow < 0 || Run.Floor == null || !Run.Floor.Ready) return; float beat = .5f + .5f * Mathf.Sin(Run.Clock * 5f);
            if (point.HasValue) { var at = point.Value; float big = Mathf.Clamp(Vector3.Distance(at, Run.Eye) / 11f, 1f, 3.2f); for (int i = 0; i < 3; i++) { float k = Mathf.Repeat(Run.Clock * .9f - i * .33f, 1f); var c = at + Vector3.up * (2.6f - 1.7f * k) * big; var r = Run.Gaze * Vector3.right * (.55f * big); var u = Vector3.up * (.45f * big); fx.Quad(c - r + u, c - r - u, c + r - u, c + r + u, PitBit.Chevron, Fade(gold, Mathf.Sin(k * Mathf.PI))); } }
            if (Here == "02") for (int k = 1; k <= 4; k++) { var at = Place("stomp" + k); if (hot[k] > 0f) { float s = hot[k] / Holds; Flat(fx, at + Vector3.up * .02f, 1.3f + 1.6f * s, PitBit.Ring, Fade(pedalInk[k - 1], .9f)); } else if ((live & 1 << k) != 0 && rest[k] <= 0f) { Flat(fx, at + Vector3.up * .03f, 1.5f + .25f * beat, PitBit.Ring, pedalInk[k - 1]); Arrows(fx, at + Vector3.up * 1.3f, pedalInk[k - 1], Mathf.Clamp(Vector3.Distance(at, Run.Eye) / 9f, 1.2f, 3.4f)); } }
            if (Here == "05") for (int k = 1; k <= 6; k++) if ((ready & 1 << k) != 0) { var at = Place("trigger" + k); if (Mathf.Abs(at.z - Run.Eye.z) < 34f) Arrows(fx, at + Vector3.up * .6f, gold, 1.3f); }
            if (pad.HasValue && !padHit) { Flat(fx, pad.Value + Vector3.up * .04f, 1.7f + .4f * beat, PitBit.Ring, red); Arrows(fx, pad.Value + Vector3.up * 1.5f, red, 1.5f); }
            DrawRides(fx, beat); DrawBand(fx, beat); if (leads.Count > 0) DrawLeads(fx, beat); if (grab > 0) DrawGrab(fx, beat); DrawClick(fx);
            if (veil > .003f) { var c = Run.Eye + Run.Gaze * Vector3.forward * .24f; Vector3 r = Run.Gaze * Vector3.right * .9f, u = Run.Gaze * Vector3.up * .9f; fx.Fill(c - r - u, c - r + u, c + r + u, c + r - u, white ? new Color(1f, .98f, .92f, veil) : new Color(0f, 0f, 0f, veil)); }
        }
        /// <summary>A bar that fills, turned to the eye.</summary>
        void Bar(PitFx fx, Vector3 m, float full) { if (full <= 0f) return; var x = PitNav.Flat(Run.Gaze * Vector3.right).normalized; var near = (Run.Eye - m).normalized * .02f; fx.Fill(m - x * .42f - Vector3.up * .06f, m - x * .42f + Vector3.up * .06f, m + x * .42f + Vector3.up * .06f, m + x * .42f - Vector3.up * .06f, new Color(.08f, .05f, .12f, .95f)); fx.Fill(m + near - x * .4f - Vector3.up * .04f, m + near - x * .4f + Vector3.up * .04f, m + near + x * (.8f * full - .4f) + Vector3.up * .04f, m + near + x * (.8f * full - .4f) - Vector3.up * .04f, gold); }
    }
}
#endif
