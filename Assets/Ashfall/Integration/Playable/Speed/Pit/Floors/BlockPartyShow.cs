#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>What every machine does by itself on this floor: which part of the city is there, foam, light, KING CONGA as a picture, the guests of the party, arrows, the veil. The host only says when.</summary>
    internal sealed partial class BlockParty
    {
        static readonly Color gold = new Color(1f, .82f, .25f), mint = new Color(.45f, 1f, .78f), pink = new Color(1f, .3f, .72f), red = new Color(1f, .22f, .3f), foam = new Color(.93f, .97f, 1f);
        bool drawing; Vector3? point; float dimTo = 1f, dimBy = 9f, veil, veilTo, veilBy = 1f, gazeFor, party, fire; bool white, gift; Vector3 gazeAt; readonly List<GameObject> solids = new List<GameObject>();

        void Clean() { veil = veilTo = 0f; Tidy(); }
        /// <summary>Nothing of the last room lives on.</summary>
        void Tidy()
        {
            point = null; gift = false; dimTo = 1f; dimBy = 9f; grab = 0; share = 0f; gazeFor = 0f; party = 0f; NoRide(); King_(0, Vector3.zero, ""); Guests(false); soap = soapTo = 0f; plugs.Clear(); GreenLight.Ready = false; Giant?.Dispose(); Giant = null; foreach (var g in solids) Gone_(g); solids.Clear(); wall = palm = gateA = gateB = stopper = null; for (int i = 0; i < 4; i++) { pilotAt[i] = -1; wet[i] = 0f; } Parts(); Things2(); if (!drawing) { drawing = true; if (!Run.Quiet) Run.Fx.Extra += Draw; }
        }
        /// <summary>Traffic lights and washing machines can be shot, cut, punched and thrown at like any foe, so they are foes with the body of a prop.</summary>
        void Things2()
        {
            foreach (string id in new[] { "trafficlight", "washer" })
            {
                var m = Run.Prop(id); if (m == null || Run.FoeModels.ContainsKey(id)) continue; if (m.Hits == null || m.Hits.Length == 0) { bool lamp = id == "trafficlight"; int bone = lamp ? Mathf.Max(0, m.Bone("head")) : 0; m.Hits = new[] { new PitHit { Bone = bone, Shape = 0, At = lamp ? new Vector3(0f, .57f, .1f) : m.Unbind[0].MultiplyPoint3x4(new Vector3(0f, .56f, 0f)), Size = Vector3.one * (lamp ? .62f : .56f), Kind = lamp ? PitHitKind.Weak : PitHitKind.Body } }; } Run.FoeModels[id] = m;
            }
        }
        bool Spot(string mark, out Vector3 at, out float yaw) { return Run.Floor.Mark(RoomNow, mark, out at, out yaw); }
        Vector3 Place(string mark) { Vector3 at; float yaw; return Run.Floor.Mark(RoomNow, mark, out at, out yaw) ? at : Run.Floor.Rooms[Mathf.Max(0, RoomNow)].Middle; }
        float Yaw(string mark) { Vector3 at; float yaw; Run.Floor.Mark(RoomNow, mark, out at, out yaw); return yaw; }
        protected override void Dim(float to, float seconds) { dimTo = to; dimBy = 1f / Mathf.Max(.1f, seconds); }
        static void Gone_(GameObject g) { if (g == null) return; g.SetActive(false); UnityEngine.Object.Destroy(g); }
        GameObject Box(Vector3 middle, float yaw, Vector3 size) { var g = new GameObject("Block solid"); g.layer = 0; g.transform.SetParent(Run.Stage, false); g.transform.SetPositionAndRotation(middle, Quaternion.Euler(0, yaw, 0)); g.AddComponent<BoxCollider>().size = size; solids.Add(g); return g; }
        void Unbox(ref GameObject g) { if (g == null) return; solids.Remove(g); Gone_(g); g = null; }

        // ---------------------------------------------------------------- parts of the city

        /// <summary>A part of a room that is only a picture: shown or not, on this machine.</summary>
        void Seen(string part, bool on) { var r = Run.Floor == null ? null : Run.Floor.Find(part); if (r == null || r.Renderers == null) return; foreach (var x in r.Renderers) if (x != null) x.forceRenderingOff = !on; }
        /// <summary>As everything stands when nobody is about.</summary>
        void Parts() { foreach (string p in new[] { "s04e", "s05w", "s03k", "s07", "s07e", "s07f", "s08a", "s08b", "s08c", "s08d1" }) Seen(p, true); foreach (string p in new[] { "s04a", "s04b", "s04c", "s08d2" }) Seen(p, false); for (int i = 1; i <= 5; i++) Seen("s07p" + i, false); for (int i = 1; i <= 12; i++) Seen("s11l" + i, false); }
        const float Far = 260f; void See() { var you = Me; var eye = you == null || you.Loop == null || you.Loop.Rig == null ? null : you.Loop.Rig.Head; if (eye != null && eye.farClipPlane < Far) eye.farClipPlane = Far; }

        internal override void Perform(string word, int a, int b, Vector3 v, string text)
        {
            if (word == "room" && a != RoomNow) Tidy(); if (word == "goal" || word == "slam") { text = Keys(text); if (Run.Quiet || PitTest.Driving) Debug.Log("PARTY " + (RoomNow < 0 ? "" : Here) + " " + BeatSeconds.ToString("0") + " s: " + word + " " + text + " | alive " + Run.Alive); } base.Perform(word, a, b, v, text); if (Rides(word, a, b, v, text)) return; switch (word)
            {
                case "point": point = a != 0 ? v : (Vector3?)null; break;
                case "lift": if (a >= 0 && a < Run.Bodies.Count && Run.Bodies[a].Owned && Run.Bodies[a].Standing) { Hook_(Run.Bodies[a])?.Drop(); Run.Bodies[a].Place(v + new Vector3((a % 2) * .7f, .1f, (a / 2) * .7f), b); } break;
                case "grab": Grab(a, b, v, text); break;
                case "pulled": share = a / 1000f; tugged = .25f; if (grabbed == "lid") { var jam = Jam_; if (jam != null) jam.Scrub = Mathf.Min(.999f, share); } break;
                case "base": { int cut = text.IndexOf('|'); Prop p; if (props.TryGetValue(text.Substring(0, cut), out p) && p.Rig != null) { p.Rig.SetBase(text.Substring(cut + 1), .5f); p.Rig.Release(.4f); } break; }
                case "look": gazeAt = v; gazeFor = a / 10f; break;
                case "fireworks": party = 7f; break;
                case "veil": veilTo = a / 100f; white = b != 0; veilBy = 1f / Mathf.Max(.05f, v.x); break;
                case "f9gift": gift = a != 0; break;
                case "f9king": King_(a, v, text); break;
                case "f9soap": soapTo = a == 0 ? 0f : .95f; if (a == 1) soap = .75f; spray = a == 2; if (a != 2 && !Run.Quiet) Run.Sound.Play("swim_splash", Place("soap1"), .6f); break;
                case "f9wall": Wall_(a != 0); break;
                case "f9wash": foreach (var f in Run.Foes) if (f.Brain is Washer w) w.Reset(); break;
                case "f9ready": GreenLight.Ready = a != 0; if (a != 0 && !Run.Quiet) Run.Sound.Play("bell_ring", Place("jar") + Vector3.up * 7f, .8f); break;
                case "f9climb": Climbs_(a); break;
                case "f9city": City(a); break;
                case "f9guests": Guests(a != 0); break;
                case "f9palm": Unbox(ref palm); if (a != 0) { palm = Box(Place("palm") + Vector3.down * .2f, 0f, new Vector3(6f, .4f, 5f)); } break;
                case "f9plugs": Plugs(a); break;
                case "f9plug": Plug_(a, b, v); break;
            }
        }
        internal override void Asked(string word, int a, Vector3 v, string text, PitBody from)
        {
            base.Asked(word, a, v, text, from); switch (word)
            {
                case "pull": if (grab > 0 && share < 1f) { share = Mathf.Min(1f, share + a / 1000f); Tell("pulled", Mathf.RoundToInt(share * 1000f), from == null ? -1 : from.Index); } break;
                case "f9rope": if (train != null && riding == 8) { float to = Mathf.Clamp(train.SideGoal + a * 3.4f, -3.4f, 3.4f); Tell("f9rope", a, from == null ? -1 : from.Index); Tell("f9run", Mathf.RoundToInt(train.Goal * 100f), Mathf.RoundToInt(train.Gains * 100f), new Vector3(train.Dist, to, 1f)); } break;
                case "f9plug": { if (a < 1 || a > plugs.Count) break; var p = plugs[a - 1]; int to = Mathf.RoundToInt(v.z); if (to == 2 && p.State == 1) Tell("f9plug", a, 2, new Vector3(from == null ? 0 : from.Index, v.y, 0f)); else if (to == 3 && p.State == 2) Tell("f9plug", a, 3); break; }
                case "f9drop": if (a >= 1 && a <= plugs.Count && plugs[a - 1].State == 2) Tell("f9plug", a, 1, v); break;
                case "f9tap": Tell("f9tap", a, from == null ? 0 : from.Index, v); break;
                case "f9flown": flights++; break;
            }
        }
        TrafficJam Jam_ { get { foreach (var f in Run.Foes) if (!f.Dead && f.Brain is TrafficJam j) return j; return null; } } KingConga Him { get { foreach (var f in Run.Foes) if (!f.Dead && f.Brain is KingConga k) return k; return null; } }

        internal override void Frame(float dt)
        {
            base.Frame(dt); if (RoomNow < 0) return; if (Run.Host) Stores(dt); See(); if (Run.Floor.Dim != dimTo) Run.Floor.Dim = Mathf.MoveTowards(Run.Floor.Dim, dimTo, dt * dimBy); veil = Mathf.MoveTowards(veil, veilTo, dt * veilBy); if (gazeFor > 0f) gazeFor -= dt; soap = Mathf.MoveTowards(soap, soapTo, dt * .16f); if (grab > 0) Hands_(dt); Riding_(dt); Caught(dt); KingStep(dt); Dance(dt); PlugHands(dt); Suds(dt); if (party > 0f) { party -= dt; Fireworks(dt); }
        }

        // ---------------------------------------------------------------- falling

        readonly float[] wet = new float[4];
        /// <summary>High over the street nobody falls for long: the nearest roof has you again. In the square the street belongs to the fight, but not the back yards behind the houses; and whoever falls off the big one is put down gently.</summary>
        void Caught(float dt)
        {
            bool roofs = Here == "03", square = Here == "10" || Here == "11"; if (!roofs && !square) return; foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing) continue; int k = b.Index & 3; wet[k] -= dt; if (wet[k] > 0f) continue; bool lost; string marks; int n; if (roofs) { lost = b.Feet.y < Place("safe1").y - 6f; marks = "safe"; n = 8; } else { var mid = Place("king1"); float low = Place("rest1").y; bool climbs = Giant != null; lost = b.Feet.y < low - (climbs ? 5f : 4f) && (climbs || PitNav.Flat(b.Feet - mid).magnitude > 43f) || b.Feet.y < mid.y - 2f; marks = "rest"; n = 3; }
                if (!lost) continue; wet[k] = 1.5f; Vector3 best = Vector3.zero; float yaw = 0f, least = 1e9f; for (int i = 1; i <= n; i++) { Vector3 at; float y; if (!Spot(marks + i, out at, out y)) continue; float d = PitNav.Flat(at - b.Feet).sqrMagnitude; if (d < least) { least = d; best = at; yaw = y; } } if (least > 1e8f) continue; Hook_(b)?.Drop(); b.Place(best + Vector3.up * .1f, b is PitSelf ? Mathf.Atan2(b.Look.x, b.Look.z) * Mathf.Rad2Deg : yaw); caught++; if (!Run.Quiet) Run.Sound.Play("hook_land", best, .8f);
            }
        }
        internal int caught;

        // ---------------------------------------------------------------- KING CONGA far away, his eye, and the one who sits there at the end

        PitRig kingRig; int kingMode; string kingBase = ""; float kingClock, leans; int kingBeat; bool kingBeats; Vector3 kingAt; readonly List<Vector3> hits = new List<Vector3>(); int nextHit; float hitWas;
        /// <summary>0 gone; 1 drums over there; 2 his eye passes the window; 3 sits in the square; 4 plays a clip once; 5 goes on with this one.</summary>
        void King_(int mode, Vector3 at, string clip)
        {
            if (mode == 4) { if (kingRig != null) { if (kingRig.Model.Has(clip)) kingRig.Play(clip, 1f, clip == "offer" || clip == "band"); } return; } if (mode == 5) { kingBase = clip; if (kingRig != null) { kingRig.SetBase(clip, .4f); kingRig.Release(.4f); } return; }
            kingRig?.Dispose(); kingRig = null; kingMode = mode; kingBase = clip; kingClock = leans = 0f; hits.Clear(); if (RoomNow >= 0 && Here == "03") Seen("s03k", mode == 0); if (mode == 0 || Run.Quiet) return; PitModel m; if (!Run.FoeModels.TryGetValue("kingconga", out m)) return; kingRig = new PitRig(m, Run.Stage, "KING CONGA, a picture"); kingAt = at; float yaw = mode == 1 ? Yaw("king") : mode == 2 ? Yaw("eye") : Yaw("king1"); kingRig.Root.SetPositionAndRotation(at, Quaternion.Euler(0f, yaw, 0f)); kingRig.Light = Color.Lerp(Run.Floor.LightAt(at + Vector3.up * 24f), Color.white, mode == 3 ? .5f : .2f); kingRig.SetBase(mode == 1 ? "sit" : mode == 2 ? "peek" : clip); kingRig.Step(0f);
        }
        Vector3 Finger { get { Vector3 at; return kingRig != null && kingRig.TryPoint("finger", out at) && kingBase == "finger" ? at : Place("palm") + Vector3.up * 1f; } }
        void KingStep(float dt)
        {
            if (kingMode == 0) return; kingClock += dt; var score = Run.Score; if (kingRig != null)
            {
                if (kingMode == 1 && score != null) { int beat = (int)(score.Beat / 4.0); if (beat != kingBeat) { kingBeat = beat; string side = beat % 4 == 3 ? "drumb" : beat % 2 == 0 ? "druml" : "drumr"; kingRig.Play(side, 1f); } }
                if (kingMode == 2) { /* once along the glass, from the front to the back */ float k = Mathf.Clamp01(kingClock / 5.6f); kingRig.Root.position = kingAt + new Vector3(-1.2f * Mathf.Cos(k * Mathf.PI * 2f), Mathf.Lerp(-3.2f, 3.4f, Mathf.SmoothStep(0f, 1f, k)), 0f); }
                if (kingMode == 3) { /* the carpet ends two meters before his finger: he leans over until one can reach it */ bool out_ = kingBase == "finger"; leans = Mathf.MoveTowards(leans, out_ ? 1f : 0f, dt / (out_ ? 1.6f : 1f)); kingRig.Root.position = kingAt + kingRig.Root.forward * (1.9f * Mathf.SmoothStep(0f, 1f, leans)); }
                kingRig.Step(dt);
            }
            if (kingMode != 3 || score == null) return; string cue = score.Now; if (cue != "sitin") { hits.Clear(); return; } if (hits.Count == 0) { var list = score.At["hits"]; for (int i = 0; i < list.Count; i++) hits.Add(new Vector3(list[i][0].F(), list[i][1].F(), list[i][2].F(1f))); nextHit = 0; hitWas = -1f; if (hits.Count == 0) return; } float t = score.InLoop; if (t < hitWas - 5f) nextHit = 0; hitWas = t; while (nextHit < hits.Count && hits[nextHit].x - .14f <= t) { var h = hits[nextHit++]; if (h.x < t - .3f) continue; bool left = (int)h.y % 2 == 0; if (kingRig != null) kingRig.Play(left ? "tapl" : "tapr", 1f); Struck_(left, h.z); }
        }
        /// <summary>His finger meets the skin of a house: one sees it on the roof over there.</summary>
        void Struck_(bool left, float hard) { if (Run.Quiet) return; var at = Place(left ? "tower1" : "tower2") + Vector3.up * .3f; Run.Fx.Flat(PitBit.Ring, at, 2.5f, 9f + 4f * hard, .5f, left ? pink : gold); Run.Fx.Pop(PitBit.Star, at + Vector3.up * 1.2f, 1f, 4f * hard, .22f, Color.white); kingTap = Run.Clock; } float kingTap = -9f;

        void Climbs_(int a)
        {
            var him = Him; if (a == 2 && him != null) { Giant?.Dispose(); Giant = new PitGiant(Run, him.Me); Giant.Show(true); } else if (a >= 3) { if (Giant != null) foreach (var b in Run.Bodies) if (b.Owned && b.Standing && Giant.Has(b)) Giant.Off(b); Giant?.Dispose(); Giant = null; }
        }

        // ---------------------------------------------------------------- the city goes on, and everybody comes

        int lit; void City(int n) { for (int i = 1; i <= 12; i++) Seen("s11l" + i, i <= n); if (n > lit && !Run.Quiet) for (int i = lit + 1; i <= n; i++) { Vector3 at; float yaw; if (!Spot("light" + i, out at, out yaw)) continue; Run.Fx.Pop(PitBit.Star, at, 6f, 30f, .5f, gold); Run.Fx.Pop(PitBit.Ring, at, 8f, 44f, .9f, i % 2 == 0 ? pink : mint); } lit = n; }
        readonly List<PitRig> guests = new List<PitRig>(); readonly List<Vector3> guestAt = new List<Vector3>(); static readonly string[] list = { "jaywalker", "taxidermy", "watch", "alleygator", "jaywalker", "moptop", "firehydra", "yesman", "popper", "oddsock", "jaywalker", "klepto", "watch", "icecube" };
        void Guests(bool on)
        {
            foreach (var r in guests) r.Dispose(); guests.Clear(); guestAt.Clear(); if (!on || Run.Quiet) return; int marks = Run.Floor.Marks(RoomNow, "crowd"); for (int i = 0; i < 14; i++)
            {
                PitModel m; if (!Run.FoeModels.TryGetValue(list[i], out m)) continue; Vector3 at; float yaw; if (i < 8) { at = Place("roof1") + new Vector3((i % 2 == 0 ? -1f : 1f) * (6.2f + i * .85f), 0f, -2f - (i / 2 % 2) * 2.4f); yaw = i % 2 == 0 ? 30f : -30f; } else { Spot("crowd" + (1 + i % Mathf.Max(1, marks)), out at, out yaw); } at = Run.OnFloor(at + Vector3.up); var r = new PitRig(m, Run.Stage, "Guest " + i, i % 3); r.Root.SetPositionAndRotation(at, Quaternion.Euler(0f, yaw, 0f)); r.Light = Color.Lerp(Run.Floor.LightAt(at + Vector3.up), Color.white, .3f); guests.Add(r); guestAt.Add(at);
            }
        }
        /// <summary>One hop a beat, every second one the other way round; they have practiced all night.</summary>
        void Dance(float dt)
        {
            if (guests.Count == 0) return; float beat = Run.Score == null ? Run.Clock * 1.9f : (float)Run.Score.Beat; for (int i = 0; i < guests.Count; i++) { var r = guests[i]; float k = Mathf.Repeat(beat, 1f), hop = Mathf.Sin(k * Mathf.PI); r.Root.position = guestAt[i] + new Vector3(.22f * Mathf.Sin((beat + i) * Mathf.PI), .30f * hop * (i % 3 == 0 ? .6f : 1f), 0f); if (!r.Busy && (int)((beat + i * 1.7f) / 8f) != (int)((beat - dt * 2f + i * 1.7f) / 8f) && r.Model.Has("taunt")) r.Play("taunt", 1f, false); r.Step(dt); }
        }

        // ---------------------------------------------------------------- foam, and the wall that does not hold

        float soap, soapTo, bubble; bool spray; GameObject wall, palm, gateA, gateB, stopper;
        void Wall_(bool stands)
        {
            Unbox(ref wall); var at = Place("hole"); Seen("s05w", stands); if (stands) { wall = Box(at + new Vector3(.1f, 1.35f, 0f), 0f, new Vector3(.4f, 2.7f, 2.6f)); return; } if (Run.Quiet) return; Run.Boom(at + Vector3.up * 1.2f, 2.2f, new Color(.8f, .85f, .95f), "boom"); Run.Fx.Dust(at + Vector3.up, 2.2f, new Color(.85f, .82f, .9f, .9f)); Run.Fx.Burst(PitBit.Drop, at + Vector3.up, 60, 9f, .22f, 1.2f, new Color(.7f, .9f, 1f), 8f, Vector3.left); Run.Shake(at, 1.2f); Run.Sound.Play("swim_splash", at, 1f);
        }
        void Suds(float dt)
        {
            if (Run.Quiet || soap < .05f || (bubble -= dt) > 0f) return; bubble = .16f; var m = Place("soap1"); var at = new Vector3(m.x + Run.Fx.R(-3.6f, 3.6f), Run.Floor.Rooms[RoomNow].Boxes[0].min.y + soap * .8f, m.z + Run.Fx.R(-6f, 6f)); Run.Fx.Burst(PitBit.Ring, at, 1, .5f, Run.Fx.R(.05f, .13f), 2.4f, new Color(.95f, .9f, 1f, .85f), -.35f); if (spray) { var tap = Place("tap"); Run.Fx.Burst(PitBit.Drop, tap + Vector3.right * .2f, 5, 4f, .12f, .7f, new Color(.7f, .9f, 1f), 7f, Vector3.right + Vector3.up * .3f, .3f); }
        }
        void DrawSoap(PitFx fx)
        {
            if (soap < .04f) return; var m = Place("soap1"); float floor = Run.Floor.Rooms[RoomNow].Boxes[0].min.y; Vector3 r = Run.Gaze * Vector3.right, u = Vector3.up; for (int i = 0; i < 60; i++)
            {
                int x = i % 5, z = i / 5; float ox = Mathf.Sin(i * 12.9f) * .4f, oz = Mathf.Cos(i * 7.7f) * .3f, big = .68f + .22f * Mathf.Sin(i * 5.1f); var at = new Vector3(m.x - 3.6f + x * 1.8f + ox, floor + soap - big * .72f + .05f * Mathf.Sin(Run.Clock * 1.3f + i * 1.9f), m.z - 6.4f + z * 1.16f + oz); var d = at - Run.Eye; float far = PitNav.Flat(d).magnitude; if (far < .55f || Vector3.Dot(Run.Gaze * Vector3.forward, d) < -.4f) continue; float a = Mathf.Clamp01((far - .5f) * 1.4f) * .92f, shade = .86f + .14f * Mathf.Sin(i * 3.3f); fx.Quad(at - r * big - u * big, at - r * big + u * big, at + r * big + u * big, at + r * big - u * big, PitBit.Puff, new Color(foam.r * shade, foam.g * shade, foam.b, a));
            }
        }

        // ---------------------------------------------------------------- plugs

        sealed class Lead { public int State, Carrier = -1, Hand; public Vector3 At, From; public float Age; } readonly List<Lead> plugs = new List<Lead>();
        void Plugs(int n) { plugs.Clear(); for (int i = 1; i <= n; i++) plugs.Add(new Lead { At = Place("plug" + i), From = Place("speaker" + i) + Vector3.down * 2.6f }); }
        /// <summary>0 waits, 1 lies there and glows, 2 somebody carries it, 3 in.</summary>
        void Plug_(int k, int state, Vector3 v)
        {
            if (k < 1 || k > plugs.Count) return; var p = plugs[k - 1]; int was = p.State; p.State = state; p.Age = 0f; if (state == 1 && was == 2) p.At = v; if (state == 2) { p.Carrier = Mathf.RoundToInt(v.x); p.Hand = Mathf.RoundToInt(v.y); } else p.Carrier = -1; Prop prop; props.TryGetValue("plug" + k, out prop); if (state == 1 && was == 0) p.At = Place("plug" + k); if (state != 3) { if (prop != null && prop.Rig != null) prop.Rig.SetBase(state == 0 ? "idle" : "wiggle", .2f); return; }
            p.At = Hole(k); if (prop != null && prop.Rig != null) { prop.Rig.Root.SetPositionAndRotation(p.At, Quaternion.Euler(0f, Yaw("outlet" + k) + 180f, 0f)); prop.Rig.Play("in", 1f, true); } Prop o; if (props.TryGetValue("outlet" + k, out o) && o.Rig != null) { o.Rig.SetBase("lit"); o.Rig.Play("bite"); } if (Run.Quiet) return; var at = Place("speaker" + k); var way = Quaternion.Euler(0f, Yaw("speaker" + k), 0f) * Vector3.forward; Run.Sound.Play("jelly_zap", p.At, 1f); Run.Sound.Play("boom", at, 1f); Run.Fx.Sparks(p.At, -way, 24, gold, 9f); for (int i = 0; i < 5; i++) Run.Fx.Pop(PitBit.Ring, at + way * (1.5f + i * 1.3f), 2f + i, 9f + i * 3f, .5f + i * .16f, i % 2 == 0 ? pink : gold); Run.Fx.Burst(PitBit.Note, at + way * 2f, 22, 9f, .5f, 1.6f, gold, 0f, way); Run.Rattle = Mathf.Max(Run.Rattle, .5f); PitSelf.Buzz(0, .9f, .3f); PitSelf.Buzz(1, .9f, .3f);
        }
        Vector3 Hole(int k) { Prop o; Vector3 at; return props.TryGetValue("outlet" + k, out o) && o.Rig != null && o.Rig.TryPoint("hole", out at) ? at : Place("outlet" + k); }
        bool carrying; internal override bool Full9(int hand) { return carrying && plugHand == hand; } int plugHand;
        void PlugHands(float dt)
        {
            carrying = false; for (int k = 1; k <= plugs.Count; k++)
            {
                var p = plugs[k - 1]; p.Age += dt; Prop prop; props.TryGetValue("plug" + k, out prop); if (p.State == 2)
                {
                    var by = p.Carrier >= 0 && p.Carrier < Run.Bodies.Count ? Run.Bodies[p.Carrier] : null; if (by == null || !by.Here || !by.Standing) { if (Run.Host) Tell("f9plug", k, 1, Run.OnFloor(p.At + Vector3.up * .5f) + Vector3.up * .4f); continue; } var you = by as PitSelf; if (you != null) { var hand = you.Hands[p.Hand & 1]; p.At = hand.At; carrying = true; plugHand = p.Hand & 1; if (prop != null && prop.Rig != null) prop.Rig.Root.SetPositionAndRotation(hand.At, hand.Turn); if (hand.Tracked && hand.Grip < .3f && p.Age > .3f) { p.Age = 0f; Request("f9drop", k, Run.OnFloor(hand.At) + Vector3.up * .35f, "", you); continue; } } else { p.At = by.Chest + PitNav.Flat(by.Look).normalized * .45f; if (prop != null && prop.Rig != null) prop.Rig.Root.SetPositionAndRotation(p.At, Quaternion.LookRotation(PitNav.Flat(by.Look).sqrMagnitude > .01f ? by.Look : Vector3.forward)); }
                    if (by.Owned && p.Age > .25f && Vector3.Distance(p.At, Hole(k)) < (you == null ? 1.7f : 1f)) { p.Age = 0f; Request("f9plug", k, new Vector3(0f, 0f, 3f), "", by); }
                }
                else if (p.State == 1)
                {
                    if (prop != null && prop.Rig != null) prop.Rig.Root.position = p.At; if (p.Age < .3f) continue; foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; var you = b as PitSelf; if (you == null) { if (Vector3.Distance(b.Chest, p.At) < 1.7f) { p.Age = 0f; Request("f9plug", k, new Vector3(0f, 0f, 2f), "", b); break; } continue; } for (int h = 0; h < 2; h++) if (you.Hands[h].Tracked && you.Hands[h].Grip > .6f && Vector3.Distance(you.Hands[h].At, p.At) < .55f && (h != you.Main || you.Hands[h].GripWas <= .6f)) { p.Age = 0f; PitSelf.Buzz(h, .8f, .08f); Request("f9plug", k, new Vector3(0f, h, 2f), "", you); break; } }
                }
            }
        }
        void DrawPlugs(PitFx fx, float beat)
        {
            for (int k = 1; k <= plugs.Count; k++)
            {
                var p = plugs[k - 1]; var a = p.From; var b = p.At; if ((b - Run.Eye).sqrMagnitude < 3600f) { var prior = a; const int n = 12; float slack = p.State == 2 ? .4f : 1f, floor = Place("plug" + k).y - .86f; for (int i = 1; i <= n; i++) { float s = i / (float)n; var q = Vector3.Lerp(a, b, s); q.y = Mathf.Max(floor + .05f, Mathf.Lerp(a.y, b.y, s * s) - Mathf.Sin(s * Mathf.PI) * 2.2f * slack); q += Vector3.Cross(Vector3.up, (b - a).normalized) * (Mathf.Sin(s * 9f + k) * .35f * slack * Mathf.Sin(s * Mathf.PI)); fx.Cord(prior, q, .05f, p.State == 3 ? new Color(.55f, .18f, .5f) : new Color(.16f, .12f, .25f), Run.Eye); if (p.State == 3) fx.Cord(prior, q, .022f, Color.Lerp(pink, gold, Mathf.Repeat(s * 3f - Run.Clock * 2f, 1f)), Run.Eye); prior = q; } }
                if (p.State == 1) { Face(fx, p.At + (Run.Eye - p.At).normalized * .3f, .32f + .06f * beat, PitBit.Ring, gold); Arrows(fx, p.At + Vector3.up * .5f, gold); } else if (p.State == 2) { var hole = Hole(k); Face(fx, hole + (Run.Eye - hole).normalized * .3f, .42f + .08f * beat, PitBit.Ring, pink); Arrows(fx, hole + Vector3.up * .8f, pink); }
            }
        }

        // ---------------------------------------------------------------- drawing

        void Fireworks(float dt) { if (Run.Quiet || (fire -= dt) > 0f) return; fire = Run.Fx.R(.25f, .7f); var at = Run.Eye + new Vector3(Run.Fx.R(-26f, 26f), Run.Fx.R(12f, 26f), Run.Fx.R(26f, 48f)); var ink = Color.HSVToRGB(Run.Fx.R(0f, 1f), .55f, 1f); Run.Fx.Pop(PitBit.Star, at, 1f, 9f, .35f, Color.white); Run.Fx.Pop(PitBit.Ring, at, 1.5f, 13f, .7f, ink); Run.Fx.Burst(PitBit.Star, at, 34, 13f, 1.4f, 1.7f, ink, 4f); Run.Sound.Play("shirtgun_burst", at, .8f); }
        static Color Fade(Color c, float a) { c.a = a; return c; }
        void Flat(PitFx fx, Vector3 at, float wide, PitBit cell, Color ink) { fx.Quad(at + new Vector3(-wide, 0, -wide), at + new Vector3(-wide, 0, wide), at + new Vector3(wide, 0, wide), at + new Vector3(wide, 0, -wide), cell, ink); }
        void Face(PitFx fx, Vector3 at, float wide, PitBit cell, Color ink) { var r = Run.Gaze * Vector3.right * wide; var u = Run.Gaze * Vector3.up * wide; fx.Quad(at - r - u, at - r + u, at + r + u, at + r - u, cell, ink); }
        /// <summary>Three arrows that run down to a place.</summary>
        void Arrows(PitFx fx, Vector3 at, Color ink) { for (int i = 0; i < 3; i++) { float k = Mathf.Repeat(Run.Clock * .9f - i * .33f, 1f); var c = at + Vector3.up * (1.5f - 1.2f * k); var r = Run.Gaze * Vector3.right * .3f; var u = Vector3.up * .25f; fx.Quad(c - r + u, c - r - u, c + r - u, c + r + u, PitBit.Chevron, Fade(ink, Mathf.Sin(k * Mathf.PI))); } }
        void Draw(PitFx fx)
        {
            if (RoomNow < 0 || Run.Floor == null || !Run.Floor.Ready) return; float beat = .5f + .5f * Mathf.Sin(Run.Clock * 5f); if (soap > .04f) DrawSoap(fx);
            if (point.HasValue) { var at = point.Value; float big = Mathf.Clamp(Vector3.Distance(at, Run.Eye) / 11f, 1f, 3.2f); for (int i = 0; i < 3; i++) { float k = Mathf.Repeat(Run.Clock * .9f - i * .33f, 1f); var c = at + Vector3.up * (2.6f - 1.7f * k) * big; var r = Run.Gaze * Vector3.right * (.55f * big); var u = Vector3.up * (.45f * big); fx.Quad(c - r + u, c - r - u, c + r - u, c + r + u, PitBit.Chevron, Fade(gold, Mathf.Sin(k * Mathf.PI))); } }
            Prop g; if (gift && props.TryGetValue("gift", out g)) { if (g.Rig != null) g.Rig.Root.rotation = Quaternion.Euler(0f, Run.Clock * 60f, 0f); Face(fx, g.At, .55f + .1f * beat, PitBit.Ring, gold); Arrows(fx, g.At + Vector3.up * .8f, gold); }
            DrawRides(fx, beat); if (plugs.Count > 0) DrawPlugs(fx, beat); if (grab > 0) DrawGrab(fx, beat);
            if (veil > .003f) { var c = Run.Eye + Run.Gaze * Vector3.forward * .24f; Vector3 r = Run.Gaze * Vector3.right * .9f, u = Run.Gaze * Vector3.up * .9f; fx.Fill(c - r - u, c - r + u, c + r + u, c + r - u, white ? new Color(1f, .98f, .92f, veil) : new Color(0f, 0f, 0f, veil)); }
        }
        /// <summary>A bar that fills, turned to the eye.</summary>
        void Bar(PitFx fx, Vector3 m, float full) { if (full <= 0f) return; var x = PitNav.Flat(Run.Gaze * Vector3.right).normalized; var near = (Run.Eye - m).normalized * .02f; fx.Fill(m - x * .42f - Vector3.up * .06f, m - x * .42f + Vector3.up * .06f, m + x * .42f + Vector3.up * .06f, m + x * .42f - Vector3.up * .06f, new Color(.08f, .05f, .12f, .95f)); fx.Fill(m + near - x * .4f - Vector3.up * .04f, m + near - x * .4f + Vector3.up * .04f, m + near + x * (.8f * full - .4f) + Vector3.up * .04f, m + near + x * (.8f * full - .4f) - Vector3.up * .04f, gold); }
    }
}
#endif
