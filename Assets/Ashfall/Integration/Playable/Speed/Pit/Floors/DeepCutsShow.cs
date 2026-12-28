#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>What every machine does by itself on this floor: water that rises, hoops, gates of rock, panes of glass, chains, the big ones that swim past, black and white, and the sea that comes by on the way home. The host only says when.</summary>
    internal sealed partial class DeepCuts
    {
        static readonly Color gold = new Color(1f, .82f, .25f), red = new Color(1f, .22f, .16f), aqua = new Color(.45f, .95f, 1f), foam = new Color(.85f, .98f, 1f, .75f), rock = new Color(.23f, .24f, .30f), pink = new Color(1f, .42f, .72f);
        static readonly string[] Ring = Names("ring", 12), Lock = Names("lock", 4), Pane = Names("window", 3), Fans = Names("crowd", 6); static string[] Names(string word, int n) { var l = new string[n + 1]; for (int i = 0; i <= n; i++) l[i] = word + i; return l; }
        bool drawing, asked, bitten, moored; int rings, ringsHad, through, chains; Vector3? gift, point; float levelTo = 999f, levelBy, dimTo = 1f, dimBy = 9f, veil, veilTo, veilBy = 1f, bass = -1f, fire, cheer, tick, jetFor; bool white;
        readonly List<GameObject> solids = new List<GameObject>(), panes = new List<GameObject>(); readonly List<PitRig> crowd = new List<PitRig>(); readonly Gate[] gates = new Gate[4]; sealed class Gate { public Vector3 At; public float Yaw, Age = -1f; public bool Shut; public GameObject Solid; public PitRig Rig; }
        PitRig passer; float passAt, passFor; Vector3[] passBy; float leaveAt = -1f;

        /// <summary>Back to how the room was before anybody came.</summary>
        void Clean() { veil = veilTo = 0f; NoMaw(); NoScooter(); Tidy(); WholeWall(); }
        /// <summary>The same when one simply goes on to the next room: nothing of the last one may live on (a whale that is still swimming away was gone from the ride home). Only a dark or white view stays, it leads over.</summary>
        void Tidy()
        {
            if (leaveAt >= 0f) base.Perform("take", 0, 0, Vector3.zero, "whale"); sockAt = -1f; share = 0f; asked = bitten = moored = false; rings = ringsHad = through = chains = 0; chainsLive = chainsLie = false; Array.Clear(rope, 0, rope.Length); stomp = null; gift = point = null; levelBy = 0f; dimTo = 1f; dimBy = 9f; bass = -1f; fire = jetFor = 0f; leaveAt = -1f; rideAt = -1f; seated = false; Shift(0f); JellyRoll.Dance = false; Hammerhead.Crash = null; grab = 0; share = 0f; gazeFor = 0f; for (int i = 0; i < 4; i++) pilotAt[i] = -1; broken = 0; rams.Clear();
            NoMaw(); foreach (var r in crowd) r.Dispose(); crowd.Clear(); foreach (var g in solids) Gone_(g); solids.Clear(); foreach (var g in panes) Gone_(g); panes.Clear(); for (int i = 0; i < 4; i++) { if (gates[i]?.Solid != null) Gone_(gates[i].Solid); gates[i]?.Rig?.Dispose(); gates[i] = null; } See(Near_); passer?.Dispose(); passer = null; Things2(); if (!drawing) { drawing = true; if (!Run.Quiet) Run.Fx.Extra += Draw; }
        }
        /// <summary>Mines, locks, the heart and the red button can be shot, cut, punched and thrown at like any foe, so they are foes with the body of a prop.</summary>
        void Things2()
        {
            foreach (string id in new[] { "mine", "chain_lock", "heart", "lamp_red" })
            {
                var m = Run.Prop(id); if (m == null || Run.FoeModels.ContainsKey(id)) continue; if (m.Hits == null || m.Hits.Length == 0) { bool middle = id != "lamp_red"; float wide = id == "heart" ? 1.5f : id == "mine" ? .62f : id == "chain_lock" ? .55f : Mathf.Max(.36f, m.Height * .55f); var at = middle ? Vector3.zero : new Vector3(0f, m.Height * .5f, 0f); m.Hits = new[] { new PitHit { Bone = 0, Shape = 0, At = m.Unbind[0].MultiplyPoint3x4(at), Size = Vector3.one * wide, Kind = PitHitKind.Body } }; } Run.FoeModels[id] = m;
            }
        }
        bool Spot(string mark, out Vector3 at, out float yaw) { return Run.Floor.Mark(RoomNow, mark, out at, out yaw); }
        Vector3 Place(string mark) { Vector3 at; float yaw; return Run.Floor.Mark(RoomNow, mark, out at, out yaw) ? at : Run.Floor.Rooms[Mathf.Max(0, RoomNow)].Middle; }
        float Yaw(string mark) { Vector3 at; float yaw; Run.Floor.Mark(RoomNow, mark, out at, out yaw); return yaw; }
        protected override void Dim(float to, float seconds) { dimTo = to; dimBy = 1f / Mathf.Max(.1f, seconds); }

        internal override void Perform(string word, int a, int b, Vector3 v, string text)
        {
            if (word == "room" && a != RoomNow) { if (Run.Floor.Rooms[a].Id != "07") NoScooter(); /* it drops where everybody can see it */ Tidy(); if (Run.Floor.Rooms[a].Id == "08") WholeWall(); } if (word == "goal" || word == "slam") text = Keys(text); if (Run.Quiet && (word == "goal" || word == "slam" || word == "gate" || word == "crack")) Debug.Log("DEEP " + Here + " " + BeatSeconds.ToString("0") + " s: " + word + " " + text + (word == "gate" ? a + (b != 0 ? " shut" : " broken") : "") + " | alive " + Run.Alive); base.Perform(word, a, b, v, text); switch (word)
            {
                case "flood": levelBy = 0f; break;
                case "level": levelTo = v.y; levelBy = Mathf.Abs(levelTo - Run.Water.Top) / Mathf.Max(.1f, a / 10f); if (!Run.Water.On) Sea2(v.y); break;
                case "rings": rings = a; ringsHad = 0; through = 0; break;
                case "ring": if ((ringsHad & 1 << a) == 0 || Run.Host) { ringsHad |= 1 << a; through = Bits(ringsHad); } if (!Run.Quiet) { var at = Place(Ring[a]); Run.Sound.Play("weak_ping", at, 1f); Run.Fx.Pop(PitBit.Ring, at, 1.2f, 4.5f, .4f, gold); Run.Fx.Burst(PitBit.Ring, at, 16, 5f, .12f, 1.1f, foam, -2f); Prop p; if (props.TryGetValue(Ring[a], out p)) p.Rig?.Play("hit"); } break;
                case "gift": gift = a != 0 ? v : (Vector3?)null; asked = false; break;
                case "point": point = a != 0 ? v : (Vector3?)null; break;
                case "lift": if (a >= 0 && a < Run.Bodies.Count && Run.Bodies[a].Owned && Run.Bodies[a].Standing) { Run.Bodies[a].Place(v + new Vector3((a % 2) * .7f, Run.Water.Wet(v) ? -1f : .1f, (a / 2) * .7f), b); if (!Run.Quiet) { Run.Sound.Play("swim_splash", v, .6f); Run.Fx.Burst(PitBit.Ring, v, 12, 2f, .1f, .8f, foam, -2f); } } break;
                case "grab": Grab(a, b, v, text); break;
                case "pulled": share = a / 1000f; Tug(b); break;
                case "base": { int cut = text.IndexOf('|'); Prop p; if (props.TryGetValue(text.Substring(0, cut), out p) && p.Rig != null) { p.Rig.SetBase(text.Substring(cut + 1), .5f); p.Rig.Release(.5f); } break; }
                case "dance": JellyRoll.Dance = a != 0; break;
                case "gate": Rock(a, b != 0, v); break;
                case "pass": Pass_(a / 10f, b / 10f, text); break;
                case "look": gazeAt = v; gazeFor = a / 10f; break;
                case "panes": foreach (var g in panes) Gone_(g); panes.Clear(); for (int i = 1; i <= 3; i++) { if (a == 0) { base.Perform("take", 0, 0, Vector3.zero, "pane" + i); continue; } var at = Place(Pane[i]); float yaw = Yaw(Pane[i]); base.Perform("put", Mathf.RoundToInt(yaw), 0, at, "pane" + i + "|window"); Prop p; if (props.TryGetValue("pane" + i, out p)) p.Rig?.SetBase("whole"); panes.Add(Box(at, yaw, new Vector3(6.2f, 3.7f, .3f))); } break;
                case "bite": bitten = true; Pass_(3.4f, 1f, "bite"); break;
                case "crack": Crack(a); break;
                case "chains": Loose(a); break;
                case "cork": Cork(a); break;
                case "scooter": Scoot_(a != 0); break;
                case "stomp": if (b == 0) { stomp = v; stompAt = 0f; stompFor = a / 100f; if (!Run.Quiet) Run.Sound.Play("bouncer_tell_slam", v, 1f); } else { stomp = null; Run.Hazards.Ring(v, 5.5f, 4.2f, 9f, 3f, SeaShots.Brass); if (!Run.Quiet) { Run.Sound.Play("bouncer_do_slam", v, 1f); Run.Fx.Burst(PitBit.Puff, v + Vector3.up * .2f, 16, 4f, .7f, 1f, new Color(.7f, .66f, .6f, .6f), -.4f); } } break;
                case "whale": moored = a != 0; if (a != 0) Body_(Place("whale"), Yaw("whale")); break;
                case "sockout": if (!Run.Quiet) { var at = Place("sock"); Run.Sound.Play("sock_pop", at, 1f); Run.Fx.Burst(PitBit.Ring, at, 60, 7f, .3f, 2.4f, foam, -3f, Vector3.up); Run.Fx.Pop(PitBit.Star, at, .5f, 5f, .35f, Color.white); } sockAt = 0f; break;
                case "bass": bass = 0f; break;
                case "leave": leaveAt = 0f; moored = false; foreach (var g in solids) Gone_(g); solids.Clear(); break;
                case "veil": veilTo = a / 100f; white = b != 0; veilBy = 1f / Mathf.Max(.05f, v.x); break;
                case "swallow": Eat(a); break;
                case "seat": seated = a != 0; if (seated) { Saddle(); See(300f); /* the sky of the morning is far away */ } break;
                case "ride": rideAt = 0f; break;
                case "crowd": Crowd(a); break;
                case "fireworks": fire = .01f; if (!Run.Quiet) Run.Fx.Confetti(Run.Eye + Run.Gaze * Vector3.forward * 5f + Vector3.up * 4f, 120, 7f); break;
                case "spit": { var f = Run.Find(a); (f == null ? null : f.Brain as Angler)?.Spit(v); break; }
            }
        }
        /// <summary>Nothing stands in the way any more from this very moment (Destroy alone waits for the end of the frame).</summary>
        static void Gone_(GameObject g) { if (g == null) return; g.SetActive(false); UnityEngine.Object.Destroy(g); PitDeep.Stamp++; }
        static int Bits(int v) { int n = 0; while (v != 0) { v &= v - 1; n++; } return n; }
        void Sea2(float top) { var s = Tint(Here); Run.Water.Flood(top, new Color(s[0], s[1], s[2]), s[3]); }
        GameObject Box(Vector3 middle, float yaw, Vector3 size) { var g = new GameObject("Deep cuts solid"); g.layer = 0; g.transform.SetParent(Run.Stage, false); g.transform.SetPositionAndRotation(middle, Quaternion.Euler(0, yaw, 0)); g.AddComponent<BoxCollider>().size = size; PitDeep.Stamp++; return g; }
        /// <summary>One can touch him: he is as solid as a whale.</summary>
        void Body_(Vector3 at, float yaw) { var g = new GameObject("Walter"); g.layer = 0; g.transform.SetParent(Run.Stage, false); g.transform.SetPositionAndRotation(at, Quaternion.Euler(0, yaw, 0)); var c = g.AddComponent<CapsuleCollider>(); c.direction = 2; c.radius = 2.35f; c.height = 18f; c.center = new Vector3(0f, .1f, 1f); solids.Add(g); PitDeep.Stamp++; }

        internal override void Frame(float dt)
        {
            base.Frame(dt); if (RoomNow < 0) return; if (Run.Floor.Dim != dimTo) Run.Floor.Dim = Mathf.MoveTowards(Run.Floor.Dim, dimTo, dt * dimBy); tick += dt; veil = Mathf.MoveTowards(veil, veilTo, dt * veilBy); if (levelBy > 0f && Run.Water.On) { Run.Water.Top = Mathf.MoveTowards(Run.Water.Top, levelTo, levelBy * dt); if (Run.Water.Top == levelTo) levelBy = 0f; }
            if (gift.HasValue) Offer(); if (rings > 0) Pass(); if (grab > 0) Hands_(dt); if (gazeFor > 0f) gazeFor -= dt; if (passer != null) Passing(dt); if (rideAt >= 0f) Riding(dt); if (bass >= 0f && (bass += dt) > 4f) bass = -1f; if (chainsLive) Swing(dt); if (scooter >= 0f) Scooting(dt); if (stomp.HasValue) stompAt += dt; if (leaveAt >= 0f) Leaving(dt); if (burst >= 0f) Flying(dt); if (eatAt >= 0f) Eating(dt); if (fire > 0f) Fireworks(dt); if (jetFor > 0f) Jets(dt); foreach (var g in gates) if (g != null && g.Age >= 0f) { g.Age += dt; Knocked(g); } Coach(dt);
            foreach (var r in crowd) r.Step(dt); if (crowd.Count > 0 && (cheer -= dt) < 0f) { cheer = .35f; var r = crowd[UnityEngine.Random.Range(0, crowd.Count)]; if (!r.Busy && r.Model.Has("taunt")) r.Play("taunt", 1f); }
            Prop p; if (Run.Quiet) return; if (gift.HasValue && props.TryGetValue("gift", out p) && p.Rig != null) { p.Rig.Root.SetPositionAndRotation(p.At + Vector3.up * (.05f * Mathf.Sin(Run.Clock * 2f)), Quaternion.Euler(0, p.Yaw + Run.Clock * 40f, 0)); p.Rig.Glow = 1.5f; }
            if (sockAt >= 0f && props.TryGetValue("sock", out p) && p.Rig != null) { sockAt += dt; p.Rig.Root.SetPositionAndRotation(p.At + Vector3.up * (sockAt * 1.4f) + new Vector3(Mathf.Sin(sockAt) * .8f, 0f, sockAt * .7f), Quaternion.Euler(sockAt * 24f, p.Yaw + sockAt * 40f, 0f)); if (sockAt > 14f) sockAt = -1f; }
        }
        float sockAt = -1f, gazeFor; Vector3 gazeAt; void Look(Vector3 at, float seconds) { Tell("look", Mathf.RoundToInt(seconds * 10f), 0, at); }

        // ---------------------------------------------------------------- things one takes and passes

        void Offer() { if (asked) return; var at = gift.Value; foreach (var b in Run.Bodies) if (b.Owned && b.Standing && (b.Reaches(at + Vector3.up * .15f, true) || PitNav.Flat(b.Feet - at).magnitude < 1.2f && at.y > b.Feet.y - 1f && at.y < b.Head.y + .9f)) { asked = true; if (b is PitSelf) { PitSelf.Buzz(0, .7f, .12f); PitSelf.Buzz(1, .7f, .12f); } Request("got", b.Index, at, "", b); return; } }
        void Pass() { float wide = rings > 3 ? 2.7f : 1.7f; for (int i = 1; i <= rings; i++) { if ((ringsHad & 1 << i) != 0) continue; Vector3 at; float yaw; if (!Spot(Ring[i], out at, out yaw)) continue; foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing || (b.Chest - at).magnitude > wide) continue; ringsHad |= 1 << i; if (b is PitSelf) { PitSelf.Buzz(0, .5f, .1f); PitSelf.Buzz(1, .5f, .1f); } Request("ring", i, at, "", b); break; } } }
        internal override void Asked(string word, int a, Vector3 v, string text, PitBody from)
        {
            base.Asked(word, a, v, text, from); switch (word) { case "got": got = true; break; case "ring": Tell("ring", a); break; case "scooted": scooted |= 1 << a; break; case "pull": if (grab > 0 && share < 1f) { share = Mathf.Min(1f, share + a / 1000f); Tell("pulled", Mathf.RoundToInt(share * 1000f), from == null ? -1 : from.Index); } break; }
        }

        // ---------------------------------------------------------------- rock, glass, visitors

        void Rock(int g, bool shut, Vector3 at)
        {
            if (g < 1 || g > 3) return; if (shut) { if (gates[g]?.Solid != null) Gone_(gates[g].Solid); gates[g]?.Rig?.Dispose(); float yaw = Yaw("gate" + g); gates[g] = new Gate { At = at, Yaw = yaw, Shut = true, Solid = Box(at, yaw, new Vector3(6.4f, 6.4f, 1.1f)) }; var door = Run.Quiet ? null : Run.Prop("door_hatch"); if (door != null) { var r = new PitRig(door, Run.Stage, "Gate " + g); r.Root.SetPositionAndRotation(at + Vector3.down * 2.65f, Quaternion.Euler(0f, yaw, 0f)); r.Root.localScale = Vector3.one * (5.3f / door.Data["wide"].F(2.4f)); r.Light = Run.Floor.LightAt(at + Quaternion.Euler(0f, yaw, 0f) * Vector3.back * 2f); r.Step(0f); gates[g].Rig = r; } PitDeep.Stamp++; return; }
            broken |= 1 << g; var d = gates[g]; if (d == null || !d.Shut) return; d.Shut = false; d.Age = 0f; if (d.Solid != null) Gone_(d.Solid); if (Run.Quiet) return; Run.Sound.Play("boom", at, 1f); Run.Sound.Play("bouncer_do_slam", at, 1f); Run.Fx.Pop(PitBit.Star, at, 1f, 8f, .4f, Color.white); Run.Fx.Burst(PitBit.Puff, at, 26, 6f, 1.1f, 1.6f, new Color(.5f, .5f, .55f, .6f), -.3f); Run.Fx.Burst(PitBit.Ring, at, 40, 7f, .16f, 1.6f, foam, -2.4f);
        }
        /// <summary>Somebody very big swims by out there: along marks, `speed` m/s, with whatever clip fits.</summary>
        void Pass_(float seconds, float speed, string marks)
        {
            passer?.Dispose(); passer = null; if (Run.Quiet) return; PitModel m; if (!Run.FoeModels.TryGetValue("angler", out m)) return; if (marks == "bite") { var w = Place(Pane[2]); passBy = new[] { w + new Vector3(0f, -1f, 26f), w + new Vector3(0f, .2f, 9.5f) }; }
            else { var names = marks.Split(' '); passBy = new Vector3[names.Length]; for (int i = 0; i < names.Length; i++) passBy[i] = names[i].StartsWith("pane", StringComparison.Ordinal) ? Place("window" + names[i].Substring(4)) + new Vector3((i - 1) * 8f, .5f, 11f) : Place(names[i]); var first = passBy[0] - passBy[1]; passBy[0] += first.normalized * 9f; int n = passBy.Length; passBy[n - 1] += (passBy[n - 1] - passBy[n - 2]).normalized * 12f; }
            passer = new PitRig(m, Run.Stage, "Passing"); passer.SetBase("swim"); passAt = 0f; passFor = seconds; if (marks == "bite") passer.Play("snap", .3f, true);
        }
        void Passing(float dt)
        {
            passAt += dt; float k = Mathf.Clamp01(passAt / passFor) * (passBy.Length - 1); int i = Mathf.Min((int)k, passBy.Length - 2); k -= i; Vector3 a = passBy[Mathf.Max(0, i - 1)], b = passBy[i], c = passBy[i + 1], d = passBy[Mathf.Min(passBy.Length - 1, i + 2)], at = .5f * (2f * b + (c - a) * k + (2f * a - 5f * b + 4f * c - d) * k * k + (3f * b - a - 3f * c + d) * k * k * k), way = (c - a) + (2f * a - 5f * b + 4f * c - d) * 2f * k + (3f * b - a - 3f * c + d) * 3f * k * k;
            if (way.sqrMagnitude > .001f) passer.Root.rotation = Quaternion.LookRotation(way.normalized); passer.Root.position = at; passer.Light = Color.Lerp(Run.Floor.LightAt(Run.Eye), Color.white, .3f) * .8f; passer.Glow = 1.4f; if (gazeFor > 0f && Here == "03") passer.LookAt = Run.Eye; passer.Step(dt); if (passAt > passFor + (bitten ? 1.4f : 0f)) { passer.Dispose(); passer = null; }
        }
        void Crack(int n)
        {
            for (int i = 1; i <= 3; i++) { Prop p; if (!props.TryGetValue("pane" + i, out p)) continue; int stage = n == 3 ? 3 : i == 2 ? n : n - 1; if (stage <= 0) continue; var at = Place(Pane[i]); p.Rig?.Play(stage == 1 ? "crack1" : stage == 2 ? "crack2" : "burst", 1f, true); if (Run.Quiet) continue; Run.Sound.Play(stage == 3 ? "glass_burst" : "glass_crack", at, 1f); if (stage == 3) { Run.Fx.Burst(PitBit.Star, at, 40, 9f, .16f, 1.4f, new Color(.8f, .97f, 1f), 7f, Vector3.back); Run.Fx.Pop(PitBit.Star, at, 1f, 7f, .3f, Color.white); } }
            if (n < 3) return; foreach (var g in panes) Gone_(g); panes.Clear(); jetFor = 20f; if (!Run.Quiet) Run.Sound.Play("flood_loop", Place(Pane[2]), 1f);
        }
        /// <summary>The sea comes in: three white tongues of water that fall into the hall while it fills.</summary>
        void Jets(float dt) { jetFor -= dt; if (Run.Quiet) return; for (int i = 1; i <= 3; i++) { var at = Place(Pane[i]); if (Run.Water.Top > at.y + 1.5f) continue; for (int k = 0; k < 2; k++) { var from = at + new Vector3(Run.Fx.R(-2.6f, 2.6f), Run.Fx.R(-1.5f, 1.2f), -.3f); Run.Fx.Burst(PitBit.Puff, from, 1, 1.2f, Run.Fx.R(.5f, 1f), .95f, new Color(.8f, .95f, 1f, .6f), 7f, Vector3.back * 6f); } if ((int)(jetFor * 8f) != (int)((jetFor + dt) * 8f)) Run.Fx.Flat(PitBit.Ring, new Vector3(at.x + Run.Fx.R(-2f, 2f), Mathf.Max(Run.Water.Top, Run.Floor.Bottom(RoomNow) + 4.05f) + .05f, at.z - Run.Fx.R(3f, 6f)), .6f, 3.2f, .7f, foam); } }

        // ---------------------------------------------------------------- the way home: nobody moves but the world

        float rideAt = -1f, shifted; bool seated; Vector3[] homeOf; Transform[] land_; const float Far = 116f;
        Vector3 Seat_ { get { Vector3 at; float yaw; int r = Index("ride"); return Run.Floor.Mark(r, "ride1", out at, out yaw) ? at : Run.Floor.Rooms[r].Middle; } }
        Vector3 Button { get { var s = Place("start1"); return s + Vector3.up * 1.05f + Vector3.forward * 1.9f; } }
        /// <summary>What carries the riders: his back as measured (level to 15 cm under the marks), and walls nobody sees a good step away from every seat.</summary>
        void Saddle() { var mid = (Place("start1") + Place("start4")) * .5f; solids.Add(Box(mid + Vector3.down * .33f, 0f, new Vector3(5f, .5f, 10f))); for (int s = -1; s <= 1; s += 2) { solids.Add(Box(mid + new Vector3(1.9f * s, .8f, 0f), 0f, new Vector3(.3f, 2.4f, 10f))); solids.Add(Box(mid + new Vector3(0f, .8f, 4.6f * s), 0f, new Vector3(5f, 2.4f, .3f))); } }
        /// <summary>Eases in, runs evenly, eases out.</summary>
        static float Eased(float k) { const float a = .12f, b = .16f; k = Mathf.Clamp01(k); return (k < a ? k * k / (2f * a) : k > 1f - b ? a * .5f + (1f - a - b) + b * .5f - (1f - k) * (1f - k) / (2f * b) : k - a * .5f) / (1f - a * .5f - b * .5f); }
        void Riding(float dt) { rideAt += dt; Shift(Far * Eased(rideAt / RideFor)); }
        void Shift(float z)
        {
            if (z == shifted && (z == 0f || homeOf != null)) return; if (homeOf == null) { if (z == 0f) return; var r = Run.Floor.Rooms[Index("ride")]; var all = new List<Transform>(); foreach (int c in r.Chunks) { var t = Run.Floor.Scene == null ? null : Run.Floor.Scene.TrackChunk(c); if (t != null) all.Add(t); } land_ = all.ToArray(); homeOf = new Vector3[land_.Length]; for (int i = 0; i < land_.Length; i++) homeOf[i] = land_[i].position; }
            shifted = z; for (int i = 0; i < land_.Length; i++) if (land_[i] != null) land_[i].position = homeOf[i] + Vector3.back * z;
        }
        /// <summary>The pier is full: the crew you met on the way, and people like you.</summary>
        void Crowd(int n)
        {
            if (Run.Quiet || n < 1 || n > 6) return; var kinds = new List<string>(); foreach (string k in new[] { "yesman", "staplegator", "popstar", "klepto", "oddsock", "popper", "bottombouncer" }) if (Run.FoeModels.ContainsKey(k)) kinds.Add(k); Vector3 at; float yaw; if (kinds.Count == 0 || !Spot(Fans[n], out at, out yaw)) return; at += Vector3.back * Far; Run.Sound.Play("crowd_roar", at, n % 2 == 1 ? 1f : .6f);
            for (int i = 0; i < 4; i++) { string kind = kinds[(n * 3 + i * 2) % kinds.Count]; var p = at + new Vector3((i - 1.5f) * 1.8f, 0f, (i % 2) * .9f); var r = new PitRig(Run.FoeModels[kind], Run.Stage, "Fan " + n + i, n + i); r.Root.SetPositionAndRotation(p, Quaternion.Euler(0, yaw + (i - 1.5f) * 8f, 0)); r.Light = Run.Floor.LightAt(Place(Fans[n]) + Vector3.up) * 1.15f; r.SetBase("idle"); if (r.Model.Has("taunt")) r.Play("taunt", .8f + .05f * ((n + i) % 5), false, .1f * i); crowd.Add(r); } Run.Fx.Confetti(at + Vector3.up * 2.5f, 24, 5f);
        }
        void Fireworks(float dt) { if (Run.Quiet || (fire -= dt) > 0f) return; fire = Run.Fx.R(.25f, .7f); var at = Place("start1") + new Vector3(Run.Fx.R(-20f, 20f), Run.Fx.R(12f, 22f), Run.Fx.R(20f, 34f)); var ink = Color.HSVToRGB(Run.Fx.R(0f, 1f), .55f, 1f); Run.Fx.Pop(PitBit.Star, at, 1f, 9f, .35f, Color.white); Run.Fx.Pop(PitBit.Ring, at, 1.5f, 13f, .7f, ink); Run.Fx.Burst(PitBit.Star, at, 34, 13f, 1.4f, 1.7f, ink, 4f); Run.Sound.Play("shirtgun_burst", at, .8f); }

        // ---------------------------------------------------------------- drawing

        static Color Fade(Color c, float a) { c.a = a; return c; }
        void Flat(PitFx fx, Vector3 at, float wide, PitBit cell, Color ink) { fx.Quad(at + new Vector3(-wide, 0, -wide), at + new Vector3(-wide, 0, wide), at + new Vector3(wide, 0, wide), at + new Vector3(wide, 0, -wide), cell, ink); }
        void Face(PitFx fx, Vector3 at, float wide, PitBit cell, Color ink) { var r = Run.Gaze * Vector3.right * wide; var u = Run.Gaze * Vector3.up * wide; fx.Quad(at - r - u, at - r + u, at + r + u, at + r - u, cell, ink); }
        void Draw(PitFx fx)
        {
            if (RoomNow < 0 || Run.Floor == null || !Run.Floor.Ready) return; float beat = .5f + .5f * Mathf.Sin(Run.Clock * 5f);
            if (gift.HasValue) { var at = gift.Value; Face(fx, at + Vector3.up * .1f, .75f + .12f * beat, PitBit.Star, Fade(gold, .5f)); Flat(fx, at + Vector3.down * .9f, .75f + .1f * beat, PitBit.Ring, gold); for (int i = 0; i < 2; i++) Flat(fx, at + Vector3.down * (i == 0 ? .12f : .1f), (i == 0 ? .3f : .24f) * 1.3f, PitBit.Disc, i == 0 ? new Color(.12f, .08f, .18f, 1f) : Fade(gold, 1f)); var side = Run.Gaze * Vector3.right * .16f; fx.Fill(at + Vector3.down * .93f - side, at + Vector3.down * .12f - side * .7f, at + Vector3.down * .12f + side * .7f, at + Vector3.down * .93f + side, new Color(.16f, .11f, .24f, 1f)); }
            if (point.HasValue) { var at = point.Value; for (int i = 0; i < 3; i++) { float k = Mathf.Repeat(Run.Clock * .9f - i * .33f, 1f); var c = at + Vector3.up * (2.6f - 1.7f * k); var r = Run.Gaze * Vector3.right * .55f; var u = Vector3.up * .45f; fx.Quad(c - r + u, c - r - u, c + r - u, c + r + u, PitBit.Chevron, Fade(gold, Mathf.Sin(k * Mathf.PI))); } var eye = Run.Eye + Vector3.down * .35f; var d = at + Vector3.up * .3f - eye; float far = d.magnitude; if (far > 3f) for (int i = 0; i < 6; i++) { float k = Mathf.Repeat(Run.Clock * .7f + i / 6f, 1f); Face(fx, eye + d.normalized * Mathf.Lerp(1.6f, Mathf.Min(far, 9f), k), .07f + .03f * k, PitBit.Disc, Fade(gold, .9f * (1f - k))); } }
            if (rings > 0) { int next = 0; for (int i = 1; i <= rings; i++) if ((ringsHad & 1 << i) == 0) { Vector3 at; float yaw; if (!Spot(Ring[i], out at, out yaw)) continue; if (rings > 3 && at.z < Run.Eye.z - 1f) continue; bool first = next == 0; if (first) next = i; else if (rings > 3 && Vector3.Distance(at, Run.Eye) > 45f) continue; Vector3 way = first && rings > 3 ? (at - Run.Eye).normalized : Quaternion.Euler(0, yaw, 0) * Vector3.forward; var q = Quaternion.LookRotation(way); float w = (rings > 3 ? 2.1f : 1.55f) * (first ? 1f + .06f * beat : 1f); var r = q * Vector3.right * w; var u = q * Vector3.up * w; fx.Quad(at - r - u, at - r + u, at + r + u, at + r - u, PitBit.Ring, first ? gold : Fade(aqua, .55f)); if (first) for (int k = 0; k < 3; k++) { float z = Mathf.Repeat(Run.Clock * .8f + k / 3f, 1f); var c = at + q * Vector3.forward * (z * 2.4f - 1.2f); r = q * Vector3.right * .4f; u = q * Vector3.up * .4f; fx.Quad(c - r - u, c - r + u, c + r + u, c + r - u, PitBit.Chevron, Fade(gold, Mathf.Sin(z * Mathf.PI))); } } }
            if (grab > 0) DrawGrab(fx, beat); if (chains != 0 || chainsLive || chainsLie) Chains(fx); if (stomp.HasValue) { float k = Mathf.Clamp01(stompAt / Mathf.Max(.1f, stompFor)); var s = stomp.Value + Vector3.up * .05f; Flat(fx, s, 1.5f, PitBit.Ring, red); Flat(fx, s + Vector3.up * .02f, 1.5f * k, PitBit.Disc, Fade(red, .55f)); } for (int g = 1; g <= 3; g++) if (gates[g] != null) DrawGate(fx, gates[g], beat);
            if (bass >= 0f) { var at = Place("whale"); for (int i = 0; i < 4; i++) { float k = bass * .55f - i * .22f; if (k <= 0f || k > 1.4f) continue; Face(fx, at, 3f + k * 34f, PitBit.Ring, new Color(1f, .8f, .4f, .8f * (1f - k / 1.4f))); } }
            if (veil > .003f) { var c = Run.Eye + Run.Gaze * Vector3.forward * .24f; Vector3 r = Run.Gaze * Vector3.right * .9f, u = Run.Gaze * Vector3.up * .9f; fx.Fill(c - r - u, c - r + u, c + r + u, c + r - u, white ? new Color(1f, .98f, .92f, veil) : new Color(0f, 0f, 0f, veil)); }
        }
        /// <summary>A hatch as big as a house, with a face. The shark knocks it out of its frame in one piece: it tumbles away and sinks. Splinters of rock fly along; a ring shows where the hammer should go.</summary>
        void DrawGate(PitFx fx, Gate g, float beat)
        {
            var q = Quaternion.Euler(0f, g.Yaw, 0f); var n = q * Vector3.back; if (g.Age >= 0f && g.Age < 2.2f) for (int k = 0; k < 12; k++) { float h = Mathf.Repeat(k * .618f, 1f), a = k * .5236f; var c = g.At + q * new Vector3(Mathf.Cos(a) * (2.4f + g.Age * 3f), Mathf.Sin(a) * (2.4f + g.Age * 2f) - g.Age * g.Age * 1.2f, g.Age * (3f + 4f * h)); Lump(fx, c, q * Quaternion.Euler(g.Age * 90f * h, k * 40f, g.Age * 70f), Vector3.one * (.2f + .22f * h), Color.Lerp(rock, new Color(.36f, .33f, .36f), h)); }
            if (!g.Shut) return; for (int i = 0; i < 2; i++) { float k = Mathf.Repeat(Run.Clock * .6f + i / 2f, 1f), w = Mathf.Lerp(3.6f, 2.2f, k); var r = q * Vector3.right * w; var u = Vector3.up * w; var c = g.At + n * (1.1f + .02f * i); fx.Quad(c - r - u, c - r + u, c + r + u, c + r - u, PitBit.Ring, Fade(gold, Mathf.Sin(k * Mathf.PI))); }
        }
        void Knocked(Gate g)
        {
            if (g.Rig == null) return; if (g.Age > 3.2f) { g.Rig.Dispose(); g.Rig = null; return; } var q = Quaternion.Euler(0f, g.Yaw, 0f); float t = g.Age, gone = 11f * (1f - Mathf.Exp(-1.5f * t)); var mid = g.At + q * new Vector3(0f, -t * t * .9f, gone); var turn = q * Quaternion.Euler(75f * t, 12f * t, 20f * t); g.Rig.Root.SetPositionAndRotation(mid + turn * (Vector3.down * 2.65f), turn); if (t > 2.4f) g.Rig.Root.localScale *= .93f;
        }
        const float Near_ = 170f; /* as R23PlayableLoop.Pit sets it */ void See(float far) { var you = Me; var eye = you == null || you.Loop == null || you.Loop.Rig == null ? null : you.Loop.Rig.Head; if (eye != null) eye.farClipPlane = far; }
        void Lump(PitFx fx, Vector3 c, Quaternion q, Vector3 s, Color ink)
        {
            Vector3 x = q * Vector3.right * s.x, y = q * Vector3.up * s.y, z = q * Vector3.forward * s.z; var to = Run.Eye - c; void Side(Vector3 n, Vector3 a, Vector3 b, float k) { if (Vector3.Dot(n, to - n) <= 0f) return; var i = ink * k; i.a = 1f; fx.Fill(c + n - a - b, c + n - a + b, c + n + a + b, c + n + a - b, i); } Side(y, x, z, 1.35f); Side(-y, x, z, .55f); Side(x, y, z, .85f); Side(-x, y, z, .9f); Side(z, x, y, .75f); Side(-z, x, y, 1f);
        }

        // ---------------------------------------------------------------- the chains of the whale

        const int Knots = 18; const float LinkFor = .42f; bool chainsLive, chainsLie; readonly Vector3[][] rope = new Vector3[5][], ropeWas = new Vector3[5][]; readonly float[] ropeFor = new float[5], ropeAge = new float[5];
        /// <summary>Where chain i hangs: on him, at the lock, at the ring of its weight.</summary>
        bool Hangs(int i, out Vector3 top, out Vector3 at, out Vector3 foot) { float yaw; Prop w; props.TryGetValue("whale", out w); top = foot = Vector3.zero; if (!Spot(Lock[i], out at, out yaw)) return false; top = w != null && w.Rig != null ? w.Rig.Point("lock" + i) : Place("whale"); foot = Spot("chain" + i, out foot, out yaw) ? foot + Vector3.up * .5f : at + Vector3.down * 2f; return true; }
        /// <summary>bits: the chains that still hold. One that held until now lets go of him: its upper end falls, and it stays lying on the sand by its weight. 0 at the start of a room: no chains at all.</summary>
        void Loose(int bits)
        {
            int gone = chains & ~bits; chains = bits; if (Run.Quiet) return; for (int i = 1; i <= 4; i++)
            {
                if ((bits & 1 << (i - 1)) != 0) { rope[i] = null; continue; } if ((gone & 1 << (i - 1)) == 0) continue; Vector3 top, at, foot; if (!Hangs(i, out top, out at, out foot)) continue; rope[i] = new Vector3[Knots]; ropeWas[i] = new Vector3[Knots]; float up = Vector3.Distance(at, foot), all = up + Vector3.Distance(top, at); ropeFor[i] = all / (Knots - 1); ropeAge[i] = 0f;
                for (int k = 0; k < Knots; k++) { float s = all * k / (Knots - 1f); var p = s < up ? Vector3.Lerp(foot, at, s / up) : Vector3.Lerp(at, top, (s - up) / (all - up)); rope[i][k] = p; ropeWas[i][k] = p - (top - foot).normalized * (.10f * k / Knots); } chainsLive = chainsLie = true; Run.Sound.Play("chain_drop", at, 1f); Run.Fx.Burst(PitBit.Ring, at, 20, 4f, .14f, 1.3f, foam, -2.4f);
            }
        }
        /// <summary>A chain in water: heavy, slow, and it cannot go through the sand.</summary>
        void Swing(float dt)
        {
            chainsLive = false; dt = Mathf.Min(dt, .034f); for (int i = 1; i <= 4; i++)
            {
                var r = rope[i]; if (r == null || ropeAge[i] > 9f) continue; chainsLive = true; ropeAge[i] += dt; var w = ropeWas[i]; float bed = r[0].y - .62f, drag = Mathf.Exp(-1.5f * dt);
                for (int k = 1; k < Knots; k++) { var v = (r[k] - w[k]) * drag; w[k] = r[k]; r[k] += v + Vector3.down * (3.4f * dt * dt); if (r[k].y < bed) { r[k].y = bed; r[k].x = Mathf.Lerp(r[k].x, w[k].x, .6f); r[k].z = Mathf.Lerp(r[k].z, w[k].z, .6f); } }
                for (int n = 0; n < 6; n++) for (int k = 1; k < Knots; k++) { var d = r[k] - r[k - 1]; float far = d.magnitude; if (far < .001f || far < ropeFor[i] * .55f) continue; var fix = d * ((far - ropeFor[i]) / far); if (far < ropeFor[i]) fix *= .15f; if (k == 1) r[k] -= fix; else { r[k] -= fix * .5f; r[k - 1] += fix * .5f; } }
            }
        }
        void Chains(PitFx fx) { for (int i = 1; i <= 4; i++) { if ((chains & 1 << (i - 1)) != 0) { Vector3 top, at, foot; if (Hangs(i, out top, out at, out foot)) { Links(fx, at, top, .5f); Links(fx, foot, at, 0f); } } else if (rope[i] != null) for (int k = 1; k < Knots; k++) Links(fx, rope[i][k - 1], rope[i][k], 0f, k); } }
        void Links(PitFx fx, Vector3 a, Vector3 b, float slack, int first = 0) { var d = b - a; float far = d.magnitude; if (far < .1f) return; d /= far; var s = Vector3.Cross(d, Run.Gaze * Vector3.forward); if (s.sqrMagnitude < .01f) s = Vector3.Cross(d, Run.Gaze * Vector3.up); s.Normalize(); int n = Mathf.Clamp(Mathf.CeilToInt(far / LinkFor), 1, 40); float half = far / n * .72f; for (int i = 0; i < n; i++) { var c = a + d * (far * (i + .5f) / n) + Vector3.down * (slack * Mathf.Sin(Mathf.PI * (i + .5f) / n)); var l = d * half; var w = s * ((i + first) % 2 == 0 ? .19f : .09f); fx.Quad(c - l - w, c - l + w, c + l + w, c + l - w, PitBit.Ring, new Color(.62f, .52f, .42f, 1f)); } }

        // ---------------------------------------------------------------- a cork for the hole of an eel that is gone

        void Cork(int hole)
        {
            Vector3 at, front; float yaw; if (hole < 1 || !Spot("hole" + hole, out at, out yaw)) return; var way = Spot("hole" + hole + "b", out front, out yaw) && (front - at).sqrMagnitude > .05f ? (front - at).normalized : Vector3.up; at -= way * .06f; string name = "cork" + hole; base.Perform("put", 0, 0, at, name + "|eelcork"); if (Run.Quiet) return; Prop p;
            if (props.TryGetValue(name, out p) && p.Rig != null) { p.Rig.Root.rotation = Quaternion.LookRotation(way, Mathf.Abs(way.y) > .9f ? Vector3.forward : Vector3.up); p.Rig.Light = Run.Floor.LightAt(at + way * .9f) * 1.15f; p.Rig.Play("shut"); } Run.Sound.Play("cork_in", at, 1f); Run.Fx.Pop(PitBit.Star, at + way * .3f, .3f, 2.2f, .22f, Color.white); Run.Fx.Burst(PitBit.Ring, at + way * .3f, 18, 3.5f, .1f, 1.1f, foam, -2f, way);
        }

        // ---------------------------------------------------------------- the scooter: in the free hand as long as it pulls; then it drops, and one sees that

        float scooter = -1f, dropped = -1f; int scooted; readonly float[] rushed = new float[8]; PitRig scoot; Vector3 scootAt, scootVel; Quaternion scootTurn = Quaternion.identity; Vector3? stomp; float stompAt, stompFor;
        void NoScooter() { scoot?.Dispose(); scoot = null; scooter = dropped = -1f; }
        void Scoot_(bool on)
        {
            if (on) { scooter = 0f; dropped = -1f; scooted = 0; Array.Clear(rushed, 0, rushed.Length); return; } if (scooter < 0f || dropped >= 0f) return; if (scoot == null) { NoScooter(); return; }
            dropped = 0f; scootVel = Vector3.down * .3f; Run.Sound.Play("scooter_die", scootAt, 1f); Run.Fx.Burst(PitBit.Ring, scootAt, 26, 3f, .14f, 1.6f, foam, -2.5f); PitSelf.Buzz(1 - (Me == null ? 1 : Me.Main), .8f, .25f);
        }
        void Scooting(float dt)
        {
            scooter += dt; if (dropped < 0f) foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing || (scooted & 1 << b.Index) != 0 || b.Index > 7) continue; var self = b as PitSelf; bool rush = self != null && self.Loop.Rig.PitSwims != null ? self.Loop.Rig.PitSwims.Rushing : b.Velocity.magnitude > 4.2f; if (rush && (rushed[b.Index] += dt) >= 2f) { scooted |= 1 << b.Index; Request("scooted", b.Index, b.Chest, "", b); } }
            var you = Me; if (Run.Quiet || you == null) return; if (scoot == null) { var m = Run.Prop("scooter"); if (m == null) return; scoot = new PitRig(m, Run.Stage, "Scooter in the hand"); scoot.Root.localScale = Vector3.one * .62f; }
            if (dropped >= 0f) { dropped += dt; scootVel += Vector3.down * (1.6f * dt); scootVel *= Mathf.Exp(-.9f * dt); scootAt += scootVel * dt; scootTurn = scootTurn * Quaternion.Euler(34f * dt, 9f * dt, 52f * dt); if (Run.Fx.R(0f, 1f) < dt * 14f) Run.Fx.Burst(PitBit.Ring, scootAt, 1, .5f, .08f, 1.2f, foam, -2f); scoot.Glow = .8f; if (dropped > 6f) { NoScooter(); return; } }
            else { var hand = you.Hands[1 - you.Main]; bool rush = you.Loop.Rig.PitSwims != null && you.Loop.Rig.PitSwims.Rushing; var turn = Quaternion.LookRotation(Vector3.Slerp(hand.Forward, you.Look, .6f)); scootTurn = Quaternion.Slerp(scootTurn, turn, 1f - Mathf.Exp(-9f * dt)); var side = scootTurn * new Vector3((you.Main == 1 ? .31f : -.31f) * .62f, -.48f * .62f, .088f * .62f); scootAt = hand.At + side; if (rush) { scootAt += new Vector3(Mathf.Sin(Run.Clock * 61f), Mathf.Cos(Run.Clock * 53f), 0f) * .003f; if (Run.Fx.R(0f, 1f) < dt * 30f) Run.Fx.Burst(PitBit.Ring, scootAt - scootTurn * Vector3.forward * .4f, 1, 1.2f, .06f, .8f, foam, -1.5f); } scoot.Glow = (scooted & 1 << you.Index) == 0 ? 1f + .8f * Mathf.Abs(Mathf.Sin(Run.Clock * 4f)) : 1f; }
            scoot.Root.SetPositionAndRotation(scootAt, scootTurn); scoot.Light = Run.Floor.LightAt(scootAt) * 1.1f; scoot.Step(dt * (you.Loop.Rig.PitSwims != null && you.Loop.Rig.PitSwims.Rushing ? 4f : dropped >= 0f ? .3f : .6f));
        }
    }
}
#endif
