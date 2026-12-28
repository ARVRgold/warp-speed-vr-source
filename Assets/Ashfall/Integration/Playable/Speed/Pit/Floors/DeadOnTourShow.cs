#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>What every machine does by itself on this floor: windows with boards, the road that comes, arrows, light, the crowd in the stands. The host only says when.</summary>
    internal sealed partial class DeadOnTour
    {
        static readonly Color gold = new Color(1f, .82f, .25f), green = new Color(.45f, 1f, .25f), plum = new Color(.55f, .25f, .62f), orange = new Color(1f, .5f, .15f), moon = new Color(.72f, .82f, 1f);
        internal override bool LandMoves { get { return van != null; } }
        bool drawing; PitBoards boards; PitVan van; Vector3? point; float waveFor, waveAt, waveTo, dimTo = 1f, dimBy = 9f, veil, veilTo, veilBy = 1f, gazeFor; bool white; Vector3 gazeAt; readonly List<GameObject> solids = new List<GameObject>();

        void Clean() { veil = veilTo = 0f; Tidy(); }
        /// <summary>Nothing of the last room lives on.</summary>
        void Tidy()
        {
            boards?.Dispose(); boards = null; van?.Dispose(); van = null; point = null; dimTo = 1f; dimBy = 9f; grab = 0; share = 0f; gazeFor = 0f; waveFor = 0f; gateAt = 0f; if (RoomNow >= 0) middle = Run.Floor.Rooms[RoomNow].Middle; for (int i = 0; i < 4; i++) pilotAt[i] = -1; foreach (var g in solids) Gone_(g); solids.Clear(); Run.Crowd?.NoExtras(); Fan.Friendly = Fan.Held = false; Fan.Hurry = 1f; Fan.LureUntil = -9f; EarBones.Next = 0; Earring.Loose = false; Pallbearer.Van = null; Deadhead.Caught = 0; twins = 0; Untwin(); Unglaze(); Doug(0, 0, Vector3.zero, ""); hook?.Dispose(); hook = null; home = false; party = 0f; rope = 1.7f; Shift(0f, 0f); Whole(); See("ca", false); See("dawn", false); Things2(); if (yard) YardMarks(); if (!drawing) { drawing = true; if (!Run.Quiet) Run.Fx.Extra += Draw; }
        }
        /// <summary>The plain yard has no windows and no van: here they are, for tests.</summary>
        void YardMarks()
        {
            var m = Run.Floor.Rooms[0].Marks; void Put(string name, float x, float y, float z, float yaw) { var p = PitStage.Home + new Vector3(x, y, z); m[name] = new Vector4(p.x, p.y, p.z, yaw); } Put("frame1", -4f, 1f, 5.4f, 180f); Put("frame2", 0f, 1f, 5.4f, 180f); Put("frame3", 4f, 1f, 5.4f, 180f); for (int i = 1; i <= 3; i++) Put("outside" + i, (i - 2) * 4f, 0f, 8.4f, 180f);
            for (int i = 1; i <= 3; i++) { Put("lane" + i, (i - 2) * 3.1f, 0f, -6.3f, 0f); Put("hood" + i, (i - 2) * .8f, .92f, -3.85f, 180f); } Put("van", 0f, 0f, -6.3f, 0f); Put("wheel", -.5f, 1.08f, -5.68f, 0f); Put("wiper", -.06f, 1.14f, -5.64f, 0f); Put("blade1", -.55f, 1.12f, -4.58f, 180f); Put("blade2", .55f, 1.12f, -4.58f, 180f);
        }
        void Things2()
        {
            foreach (string id in new[] { "hornhearse", "piano", "barrel", "dryer", "tollbell", "braid", "bones", "lamp_red" })
            {
                var m = Run.Prop(id); if (m == null || Run.FoeModels.ContainsKey(id)) continue; if (m.Hits == null || m.Hits.Length == 0) { bool middle = id == "tollbell" || id == "piano" || id == "braid"; float wide = id == "hornhearse" ? 1f : id == "bones" ? 1.5f : Mathf.Max(.36f, m.Height * .5f); var at = middle ? Vector3.zero : new Vector3(0f, m.Height * .5f, 0f); m.Hits = new[] { new PitHit { Bone = 0, Shape = 0, At = m.Unbind[0].MultiplyPoint3x4(at), Size = Vector3.one * wide, Kind = PitHitKind.Body } }; } Run.FoeModels[id] = m;
            }
        }
        bool Spot(string mark, out Vector3 at, out float yaw) { return Run.Floor.Mark(RoomNow, mark, out at, out yaw); }
        Vector3 Place(string mark) { Vector3 at; float yaw; return Run.Floor.Mark(RoomNow, mark, out at, out yaw) ? at : Run.Floor.Rooms[Mathf.Max(0, RoomNow)].Middle; }
        float Yaw(string mark) { Vector3 at; float yaw; Run.Floor.Mark(RoomNow, mark, out at, out yaw); return yaw; }
        protected override void Dim(float to, float seconds) { dimTo = to; dimBy = 1f / Mathf.Max(.1f, seconds); }

        internal override void Perform(string word, int a, int b, Vector3 v, string text)
        {
            if (word == "room" && a != RoomNow) Tidy(); if (word == "goal" || word == "slam") { text = Keys(text); if (Run.Quiet) Debug.Log("TOUR7 " + (RoomNow < 0 ? "" : Here) + " " + BeatSeconds.ToString("0") + " s: " + word + " " + text + " | alive " + Run.Alive); } base.Perform(word, a, b, v, text); if (van != null && van.Hears(word, a, b, v, text)) return; switch (word)
            {
                case "frames": boards?.Dispose(); boards = null; if (a > 0) { boards = new PitBoards(Run) { Wide = yard ? .95f : 1.4f, Nailed = (i, who) => Request("f7nail", i, Vector3.zero, "", who) }; for (int i = 1; i <= a; i++) boards.Add(Place("frame" + i), Yaw("frame" + i), b); } Panes(yard ? 0 : a); break;
                case "f7board": boards?.Set(a, b); break;
                case "shutup": if (boards != null) boards.Open = a == 0; break;
                case "van": van?.Dispose(); van = null; Shift(0f, 0f); if (a != 0) { van = new PitVan(Run, Place("lane2"), Yaw("lane2"), Vector3.Distance(Place("lane1"), Place("lane2")), Place("wheel"), Place("wiper"), new[] { Place("hood1"), Place("hood2"), Place("hood3") }, new[] { Place("blade1"), Place("blade2") }) { Turned = (s, g, who) => Request("f7steer", Mathf.RoundToInt(s * 1000f), new Vector3(g, 0f, 0f), "", who), Wipe = who => Request("f7wipe", who.Index, Vector3.zero, "", who), Tell = Tell }; Cabin(); } break;
                case "f7slap": if (a >= 0 && a < Run.Bodies.Count && Run.Bodies[a].Owned && Run.Bodies[a].Standing) { var blame = Run.Blame; Run.Blame = "fan"; Run.Bodies[a].Hurt(6f, v, PitPain.Bash, Vector3.zero); Run.Blame = blame; } break;
                case "f7head": foreach (var f in Run.Foes) if (f.Id == a && f.Brain is Deadhead head) { head.Told((Deadhead.Where)b, v, text); break; } break;
                case "f7arm": foreach (var f in Run.Foes) if (f.Id == a && !f.Dead && f.Brain is TourBrain hers) { hers.Hands_(v, b); break; } break;
                case "f7wave": waveFor = a / 100f; waveAt = 0f; waveTo = b; if (!Run.Quiet) Run.Sound.Play("fan_cheer", Run.Eye + Vector3.up * 6f, .9f); break;
                case "point": point = a != 0 ? v : (Vector3?)null; break;
                case "lift": if (a >= 0 && a < Run.Bodies.Count && Run.Bodies[a].Owned && Run.Bodies[a].Standing) Run.Bodies[a].Place(v + new Vector3((a % 2) * .7f, .1f, (a / 2) * .7f), b); break;
                case "grab": Grab(a, b, v, text); if (stem != null) { solids.Remove(stem); Gone_(stem); stem = null; } if (a == 3) stem = Box(Low(Place("tail"), .9f) + Out_ * 2.7f, b, new Vector3(1.05f, 1.8f, 5.6f)); break;
                case "pulled": share = a / 1000f; Tug(b); break;
                case "base": { int cut = text.IndexOf('|'); Prop p; if (props.TryGetValue(text.Substring(0, cut), out p) && p.Rig != null) { p.Rig.SetBase(text.Substring(cut + 1), .5f); p.Rig.Release(.5f); } break; }
                case "look": gazeAt = v; gazeFor = a / 10f; break;
                case "f7pane": if (a == 0) Glaze(b); else Crack(a, b); break;
                case "f7watch": if (text == "crowd") { See("cs", false); See("ca", true); } Watch(text, a, v.x, b); break;
                case "f7gate": gateAt = a; break;
                case "f7doug": Doug(a, b, v, text); break;
                case "f7twin": twins = a; if (a == 0) Untwin(); break;
                case "f7part": Eaten(text, v); break;
                case "f7bone": EarBones.Next = a; break;
                case "f7loose": Earring.Loose = a != 0; break;
                case "f7act": foreach (var f in Run.Foes) if (f.Id == a && f.Brain is Earworm w) w.Act_ = b; break;
                case "f7hurry": Fan.Hurry = a / 100f; break;
                case "f7rope": rope = a / 10f; break;
                case "f7hook": HookOut(v); break;
                case "f7home": home = a != 0; See("dawn", home); Homeward(); break;
                case "fireworks": party = 9f; break;
                case "veil": veilTo = a / 100f; white = b != 0; veilBy = 1f / Mathf.Max(.05f, v.x); break;
            }
        }
        internal override void Asked(string word, int a, Vector3 v, string text, PitBody from)
        {
            base.Asked(word, a, v, text, from); switch (word)
            {
                case "f7nail": if (boards != null && boards.Room(a)) Tell("f7board", a, boards.On(a) + 1); break;
                case "f7steer": van?.Heard(a / 1000f, v.x, from); break;
                case "f7wipe": Tell("f7wipe", a); break;
                case "f7toss": Tell("f7head", a, (int)Deadhead.Where.Tossed, v, text); break;
                case "pull": if (grab > 0 && share < 1f) { share = Mathf.Min(1f, share + a / 1000f); Tell("pulled", Mathf.RoundToInt(share * 1000f), from == null ? -1 : from.Index); } break;
            }
        }
        GameObject stem; static void Gone_(GameObject g) { if (g == null) return; g.SetActive(false); UnityEngine.Object.Destroy(g); }
        /// <summary>0.5.3: nobody falls out of a window. A pane one does not see, for the player's body alone: layer 2 stops no bullet, no arrow, no hand and no fan.</summary>
        void Panes(int n) { foreach (var g in sills) { solids.Remove(g); Gone_(g); } sills.Clear(); for (int i = 1; i <= n; i++) { var g = Box(Place("frame" + i) + Vector3.up * .95f + Quaternion.Euler(0f, Yaw("frame" + i), 0f) * Vector3.back * .06f, Yaw("frame" + i), new Vector3(3.2f, 2.3f, .12f)); g.layer = 2; sills.Add(g); } } readonly List<GameObject> sills = new List<GameObject>();
        GameObject Box(Vector3 middle, float yaw, Vector3 size) { var g = new GameObject("Tour solid"); g.layer = 0; g.transform.SetParent(Run.Stage, false); g.transform.SetPositionAndRotation(middle, Quaternion.Euler(0, yaw, 0)); g.AddComponent<BoxCollider>().size = size; solids.Add(g); return g; }
        /// <summary>Walls nobody sees round the floor of the van, low enough to shoot over; whoever gets out all the same is set back.</summary>
        void Cabin() { var at = Place("van"); Box(at + new Vector3(0f, .5f, 1.24f), 0f, new Vector3(3f, 1f, .2f)); Box(at + new Vector3(0f, .7f, -2.5f), 0f, new Vector3(3f, 1.4f, .2f)); Box(at + new Vector3(-1.45f, .5f, -.7f), 0f, new Vector3(.2f, 1f, 4.2f)); Box(at + new Vector3(1.45f, .5f, .58f), 0f, new Vector3(.2f, 1f, 1.6f)); Box(at + new Vector3(1.45f, .5f, -2.4f), 0f, new Vector3(.2f, 1f, .9f)); Box(at + new Vector3(1.45f, .27f, -1.1f), 0f, new Vector3(.2f, .54f, 1.8f)); /* the open door: only so high that nobody steps out, everything above is for bullets */ cabin = at; } Vector3 cabin;
        void Belted() { var you = Me; if (you == null || !you.Standing || van == null) return; var d = you.Feet - cabin; if (Mathf.Abs(d.x) > 1.6f || d.z > 1.4f || d.z < -2.7f || d.y < -.5f) you.Place(cabin + new Vector3(.4f, .05f, -.05f), 0f); }

        internal override void Frame(float dt)
        {
            base.Frame(dt); if (RoomNow < 0) return; Horizon(); if (Here == "07") { solo = Mathf.MoveTowards(solo, Run.Clock - Tools.ChainGuitar.Loud < .2f && Run.Clock >= Tools.ChainGuitar.Loud ? 1f : .15f, dt * 5f); Heat(solo); if (Run.Score != null) Run.Score.Heat = solo; } if (Run.Floor.Dim != dimTo) Run.Floor.Dim = Mathf.MoveTowards(Run.Floor.Dim, dimTo, dt * dimBy); veil = Mathf.MoveTowards(veil, veilTo, dt * veilBy); if (gazeFor > 0f) gazeFor -= dt; if (grab > 0) Hands_(dt); boards?.Step(dt); Twins(dt); Dougs(dt); Hooked(dt); Eating(dt); Stands(); if (party > 0f) { party -= dt; Fireworks(dt); } if (home) Homeward(); WaveOn(dt); Belted(); if (van != null) { van.Step(dt); if (!Run.Quiet) foreach (var f in Run.Foes) if (Mathf.Abs(f.Pos.x - van.Origin.x) > van.Side || f.Pos.z > van.Origin.z + 2f) f.Rig.Light = new Color(.86f, .8f, 1f); /* nobody painted light on the road: by the moon, or the hearse ahead is a black box */ Shift(van.Dist, van.X); if (van.Rattle > .5f) Run.Rattle = Mathf.Max(Run.Rattle, .4f); }
        }
        float solo; sealed class Land { public Transform[] All; public Vector3[] Home; public Renderer[] Seen; public float Z; public bool Gate; } List<Land> land; /// <summary>How far down the road the stadium stands; 0: not in sight.</summary>
        float gateAt;
        /// <summary>The road under the van and what stands beside it: four strips of sixty meters go round and round, and at the end of the last night there is the stadium.</summary>
        void Shift(float far, float side)
        {
            if (yard || far == 0f && land == null) return; if (land == null)
            {
                land = new List<Land>(); foreach (string id in new[] { "w1", "w2", "w3", "w4", "wz" }) { var r = Run.Floor.Find(id); if (r == null) continue; var all = new List<Transform>(); if (Run.Floor.Scene != null) foreach (int c in r.Chunks) { var t = Run.Floor.Scene.TrackChunk(c); if (t != null) all.Add(t); } var l = new Land { All = all.ToArray(), Home = new Vector3[all.Count], Seen = r.Renderers ?? new Renderer[0], Gate = id == "wz", Z = id == "wz" ? 180f : (land.Count - 1) * 60f }; for (int i = 0; i < all.Count; i++) l.Home[i] = all[i].position; land.Add(l); }
            }
            foreach (var l in land)
            {
                float z; bool seen; if (l.Gate) { seen = !home; z = gateAt > 0f ? gateAt - l.Z - far : 0f; /* far ahead all night long, and at last it comes closer */ } else { int k = far == 0f ? 0 : Mathf.Max(0, Mathf.CeilToInt((far - l.Z - 80f) / 240f)); float start = l.Z + 240f * k; z = 240f * k - far; seen = far == 0f || gateAt <= 0f || start < gateAt - 1f; }
                Put_(l, new Vector3(-side, 0f, z)); foreach (var r in l.Seen) if (r != null) r.forceRenderingOff = !seen;
            }
        }
        static void Put_(Land l, Vector3 by) { for (int i = 0; i < l.All.Length; i++) if (l.All[i] != null) l.All[i].position = l.Home[i] + by; }
        readonly Dictionary<string, Land> parts = new Dictionary<string, Land>();
        /// <summary>A part of the picture that can move or go: the faces at a pane (p1 to p10), a block of the stands (c1 to c8), the whole stadium asleep (cs) and awake (ca).</summary>
        Land Part(string id) { Land l; if (parts.TryGetValue(id, out l)) return l; var r = Run.Floor == null || yard || Run.Floor.Scene == null ? null : Run.Floor.Find(id); if (r == null) return null; var all = new List<Transform>(); foreach (int c in r.Chunks) { var t = Run.Floor.Scene.TrackChunk(c); if (t != null) all.Add(t); } l = new Land { All = all.ToArray(), Home = new Vector3[all.Count], Seen = r.Renderers ?? new Renderer[0] }; for (int i = 0; i < all.Count; i++) l.Home[i] = all[i].position; parts[id] = l; return l; }
        const float Far = 260f; /* the longest look of this floor is 242 m; at the usual 170 the night sky beside the road ends in a black hole */ void Horizon() { var you = Me; var eye = you == null || you.Loop == null || you.Loop.Rig == null ? null : you.Loop.Rig.Head; if (eye != null && eye.farClipPlane < Far) eye.farClipPlane = Far; }
        void See(string id, bool seen) { var l = Part(id); if (l != null) foreach (var r in l.Seen) if (r != null) r.forceRenderingOff = !seen; }
        void Lift_(string id, float up) { var l = Part(id); if (l != null) Put_(l, Vector3.up * up); }
        float Bounce { get { float beat = Run.Score == null || Run.Score.BeatSeconds < .1f ? .5f : Run.Score.BeatSeconds; return Mathf.Abs(Mathf.Sin(Run.Clock / beat * Mathf.PI * .5f)); } }
        /// <summary>The far crowd moves with the music: the blocks of the stands (and the wave goes through them), the faces behind a pane he has just hit, the town that is awake.</summary>
        void Stands()
        {
            if (Run.Quiet) return; if (Here == "10") for (int i = 1; i <= 8; i++) { float a = Mathf.Abs(Mathf.DeltaAngle(waveTo, -180f + 45f * i - 22.5f)), head = 180f * (1f - Mathf.Clamp01(waveAt / Mathf.Max(.1f, waveFor))), up = waveFor <= 0f || waveAt > waveFor ? 0f : Mathf.Clamp01(1f - Mathf.Abs(a - head) / 40f); Lift_("c" + i, (i % 2 == 0 ? Bounce : 1f - Bounce) * .1f + up * .8f); }
            else if (Here == "06") { for (int i = 1; i < panes.Length; i++) { float since = Run.Clock - cracked[i]; if (panes[i] > 0 && panes[i] < 3 && since < 1.2f) Lift_("p" + i, .16f * Mathf.Abs(Mathf.Sin(since * 9f)) * (1.2f - since)); } } else if (Here == "11" && Run.Crowd != null && Run.Crowd.Extras.Count > 0) Lift_("ca", Bounce * .3f);
        }

        // ---------------------------------------------------------------- people in the stands, in the windows, on the hills

        int standing = PitCrowd.Sway;
        /// <summary>So many fans who only watch: at these marks, a few each. They share the picture of the horde: not one more draw call.</summary>
        void Watch(string prefix, int each, float wide, int set)
        {
            var c = Run.Crowd; standing = set; if (Run.Quiet || c == null) return; c.NoExtras(); if (each == 0) return; int n = Run.Floor.Marks(RoomNow, prefix); for (int i = 1; i <= n; i++) { Vector3 at; float yaw; Spot(prefix + i, out at, out yaw); var q = Quaternion.Euler(0f, yaw, 0f); for (int k = 0; k < each && c.Extras.Count < PitCrowd.Most; k++) c.Extras.Add(new PitCrowd.Extra { At = at + q * new Vector3((k - (each - 1) * .5f) * wide + ((i * 7 + k * 5) % 5 - 2) * .12f, 0f, ((i * 3 + k * 2) % 3 - 1) * .3f), Yaw = yaw + ((i * 11 + k * 17) % 7 - 3) * 5f, Phase = (i * 5 + k * 3) % 4 * .5f, Size = .95f + (i * 7 + k) % 5 * .03f, Set = set, Light = Run.Floor.LightAt(at + Vector3.up) }); }
        }
        /// <summary>The wave: arms go up from the far side round both ends to where it arrives, and there he comes up.</summary>
        void WaveOn(float dt)
        {
            if (waveFor <= 0f) return; waveAt += dt; bool over = waveAt > waveFor + 1f; if (Run.Crowd != null) foreach (var e in Run.Crowd.Extras) { var d = e.At - middle; float a = Mathf.Abs(Mathf.DeltaAngle(waveTo, Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg)), head = 180f * (1f - Mathf.Clamp01(waveAt / waveFor)), up = over ? 0f : Mathf.Clamp01(1f - Mathf.Abs(a - head) / 28f); e.Lift = Mathf.Sin(up * Mathf.PI * .5f) * .7f; e.Set = up > .05f ? PitCrowd.Cheer : standing; } if (over) waveFor = 0f;
        }
        Vector3 middle;

        // ---------------------------------------------------------------- glass, mirrors, DOUG, the hook, the towers

        int[] panes = new int[0]; float[] cracked = new float[0]; void Unglaze() { panes = new int[0]; } void Glaze(int n) { panes = new int[n + 1]; cracked = new float[n + 1]; glass = new GameObject[n + 1]; for (int i = 1; i <= n; i++) glass[i] = Box(Place("pane" + i) + Vector3.up * 1.65f, Yaw("pane" + i), new Vector3(5.6f, 3.4f, .12f)); } GameObject[] glass = new GameObject[0];
        /// <summary>One more crack, or no window any more: then the three who leaned on it are gone from behind it, too, and come out as real ones (host).</summary>
        void Crack(int i, int n) { if (i < 1 || i >= panes.Length) return; panes[i] = n; cracked[i] = Run.Clock; if (n >= 3) { See("p" + i, false); solids.Remove(glass[i]); Gone_(glass[i]); } if (Run.Quiet) return; var at = Place("pane" + i) + Vector3.up * 1.6f; Run.Sound.Play(n >= 3 ? "glass_burst" : "glass_crack", at, 1f); if (n < 3) return; var q = Quaternion.Euler(0f, Yaw("pane" + i), 0f); for (int k = 0; k < 5; k++) Run.Fx.Burst(PitBit.Star, at + q * new Vector3((k - 2) * 1.1f, 0f, .2f), 12, 6f, .3f, 1.2f, new Color(.8f, 1f, 1f), 8f); if (Run.Crowd != null) foreach (var e in Run.Crowd.Extras) if ((e.At - Place("pane" + i)).sqrMagnitude < 16f) e.Off = true; }
        /// <summary>The glass of the shop windows: two streaks of light that shift as one walks past, and what he did to it.</summary>
        void DrawGlass(PitFx fx)
        {
            for (int i = 1; i < panes.Length; i++)
            {
                if (panes[i] >= 3) continue; var foot = Place("pane" + i); if ((foot - Run.Eye).sqrMagnitude > 1600f) continue; var q = Quaternion.Euler(0f, Yaw("pane" + i), 0f); Vector3 x = q * Vector3.right, y = Vector3.up, o = foot + q * Vector3.forward * .02f; float s = Mathf.Repeat(Vector3.Dot(Run.Eye - foot, x) * .22f, 1f) * 3.4f - 1.7f; for (int k = 0; k < 2; k++) { float c = Mathf.Clamp(s + k * .9f, -2.2f, 1.6f), w = k == 0 ? .5f : .16f; fx.Fill(o + x * c + y * .05f, o + x * (c + .9f) + y * 3.2f, o + x * (c + .9f + w) + y * 3.2f, o + x * (c + w) + y * .05f, new Color(.8f, .95f, 1f, .1f)); }
                if (panes[i] == 0) continue; var hit = o + x * ((i % 3 - 1) * .5f) + y * 1.5f; int arms = panes[i] == 1 ? 7 : 13; float grow = Mathf.Clamp01((Run.Clock - cracked[i]) * 5f), far = (panes[i] == 1 ? 1.1f : 2.3f) * grow; var ink = new Color(.92f, 1f, 1f, .75f); for (int k = 0; k < arms; k++) { float a = (k + .35f * ((k * 7 + i) % 5)) / arms * 6.2832f, l = far * (.6f + .4f * ((k * 5 + i) % 4) / 3f); var way = x * Mathf.Cos(a) + y * Mathf.Sin(a) * .62f; var mid = hit + way * (l * .5f) + (x * Mathf.Sin(a) - y * Mathf.Cos(a)) * (.08f * (k % 2 == 0 ? 1 : -1)); fx.Cord(hit, mid, .02f, ink, Run.Eye); fx.Cord(mid, hit + way * l, .013f, ink, Run.Eye); }
            }
        }

        int twins; readonly Dictionary<int, PitRig> twin = new Dictionary<int, PitRig>(); void Untwin() { foreach (var t in twin) t.Value.Dispose(); twin.Clear(); }
        PitRig Twin(int id, string kind, int variant) { PitRig t; if (twin.TryGetValue(id, out t)) return t; PitModel m; if (!Run.FoeModels.TryGetValue(kind, out m)) return null; t = new PitRig(m, Run.Stage, "In the mirror " + id, variant); twin[id] = t; return t; }
        /// <summary>Behind the mirrors lies the same room once more (L7): whoever stands here stands there, too. 2: the brides are seen in there before they are in here.</summary>
        void Twins(float dt)
        {
            if (twins == 0 || Run.Quiet) return; Vector3 wall; float y; Spot("mirror1", out wall, out y); float z = wall.z * 2f; if (twins == 2) { for (int i = 0; i < 2; i++) { var t = Twin(-1 - i, "splitends", i); if (t == null) continue; var at = Place("mirrored" + (i * 2 + 1)); var d = PitNav.Flat(Run.Eye - at); t.Root.SetPositionAndRotation(at, Quaternion.Euler(0f, Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, 0f)); t.Light = Run.Floor.LightAt(at + Vector3.up); if (t.Action == null && t.Model.Has("taunt")) t.Play("taunt"); t.Step(dt); } return; }
            for (int i = -2; i < 0; i++) { PitRig t; if (twin.TryGetValue(i, out t)) { t.Dispose(); twin.Remove(i); } } foreach (var f in Run.Foes) { if (f.Kind == "braid" || f.Rig.Root == null) continue; var t = Twin(f.Id, f.Kind, f.Variant); if (t == null) continue; t.Root.SetPositionAndRotation(new Vector3(f.Pos.x, f.Pos.y, z - f.Pos.z), Quaternion.Euler(0f, 180f - f.Yaw, 0f)); t.Root.localScale = Vector3.one * f.Scale; t.Light = f.Rig.Light; t.SetBase(f.Rig.Base); if (t.Action != f.Rig.Action) { if (f.Rig.Action == null) t.Release(); else t.Play(f.Rig.Action, 1f, true); } t.Step(dt); } List<int> gone = null; foreach (var t in twin) { bool here = false; foreach (var f in Run.Foes) here |= f.Id == t.Key; if (!here) (gone ?? (gone = new List<int>())).Add(t.Key); } if (gone != null) foreach (int i in gone) { twin[i].Dispose(); twin.Remove(i); }
        }

        PitRig doug, spade; float dougTalks; string dougDoes = "dig";
        /// <summary>DOUG, the grave digger: no fan, no foe. 0 away, 1 stands there and does that, 2 does something else for a while.</summary>
        void Doug(int what, int yaw, Vector3 at, string clip)
        {
            if (what == 0) { doug?.Dispose(); spade?.Dispose(); doug = spade = null; return; } if (Run.Quiet) return; if (what == 2) { dougTalks = 3f; return; } doug?.Dispose(); spade?.Dispose(); spade = null; dougDoes = clip; var m = Run.Prop("doug"); if (m == null && !Run.FoeModels.TryGetValue("fan", out m)) return; doug = new PitRig(m, Run.Stage, "Doug", 2); doug.Root.SetPositionAndRotation(at, Quaternion.Euler(0f, yaw, 0f)); doug.Root.localScale = Vector3.one * 1.04f; doug.Light = Run.Floor.LightAt(at + Vector3.up); if (!m.Has("dig") && Run.Prop("shovel") != null) spade = new PitRig(Run.Prop("shovel"), Run.Stage, "Doug's shovel");
        }
        void Dougs(float dt) { if (doug == null) return; dougTalks -= dt; string clip = dougTalks > 0f ? doug.Model.Has("talk") ? "talk" : "knock" : doug.Model.Has(dougDoes) ? dougDoes : "idle"; if (doug.Action != clip) doug.Play(clip, 1f, true); doug.Step(dt); if (spade == null) return; Vector3 hand; if (doug.TryPoint("handR", out hand)) spade.Root.SetPositionAndRotation(hand, doug.Root.rotation * Quaternion.Euler(150f + 14f * Mathf.Sin(Run.Clock * 3f), 0f, 0f)); spade.Light = doug.Light; spade.Step(dt); }

        PitRig hook; Vector3 hookFrom; float hookFor;
        /// <summary>THE HOOK flies out of him and hangs in the air over the three bones, humming; on the way home it swings behind the windshield.</summary>
        void HookOut(Vector3 from) { hookFrom = from; hookFor = 0f; if (Run.Quiet) return; hook?.Dispose(); var m = Run.Prop("hook"); if (m == null) return; hook = new PitRig(m, Run.Stage, "THE HOOK"); hook.Root.localScale = Vector3.one * 2.6f; if (m.Has("hum")) hook.SetBase("hum"); Run.Sound.Play("pick_found", from, 1f); }
        void Hooked(float dt) { if (hook == null) return; hookFor += dt; Vector3 to; float yaw; if (home) { to = Place("wheel") + new Vector3(.95f, .5f, .3f); hook.Root.localScale = Vector3.one * 1.1f; } else if (!Spot("bone2", out to, out yaw)) return; else to += Vector3.up * 1.5f; float k = Mathf.SmoothStep(0f, 1f, hookFor / 2.2f); var at = Vector3.Lerp(hookFrom, to, k) + Vector3.up * (Mathf.Sin(k * Mathf.PI) * 1.4f + .05f * Mathf.Sin(Run.Clock * 2.6f)); hook.Root.SetPositionAndRotation(at, Quaternion.Euler(0f, home ? 180f : Run.Clock * 40f, 8f * Mathf.Sin(Run.Clock * 2f))); hook.Light = Color.white * 1.1f; hook.Glow = 1.3f; hook.Step(dt); if ((int)(Run.Clock * 3f) != (int)((Run.Clock - dt) * 3f)) Run.Fx.Burst(PitBit.Note, at, 1, .7f, .12f, 1.4f, gold, -.4f); }

        sealed class Bite { public Transform[] What; public Vector3[] Home; public Renderer[] Seen; public Vector3 To; public float For; } readonly List<Bite> bites = new List<Bite>();
        /// <summary>A light tower, the whole stage: it tears loose, flies into his mouth and is gone.</summary>
        void Eaten(string part, Vector3 mouth) { var r = Run.Floor.Find(part); if (r == null || Run.Floor.Scene == null) return; var all = new List<Transform>(); foreach (int c in r.Chunks) { var t = Run.Floor.Scene.TrackChunk(c); if (t != null) all.Add(t); } var b = new Bite { What = all.ToArray(), Home = new Vector3[all.Count], Seen = r.Renderers ?? new Renderer[0], To = mouth }; for (int i = 0; i < all.Count; i++) b.Home[i] = all[i].position; bites.Add(b); Run.Shake(mouth, 1f); if (!Run.Quiet) Run.Sound.Play("board_rip", mouth, 1f); }
        void Eating(float dt) { foreach (var b in bites) { if (b.For > 2f) continue; b.For += dt; float k = Mathf.Clamp01(b.For / 1.5f); k *= k; for (int i = 0; i < b.What.Length; i++) { if (b.What[i] == null) continue; var middle = b.Seen.Length > 0 && b.Seen[0] != null ? b.Seen[0].localBounds.center : Vector3.zero; var scale = Vector3.one * (1f - .93f * k); b.What[i].localScale = scale; b.What[i].position = Vector3.Lerp(b.Home[i], b.To - b.What[i].rotation * Vector3.Scale(middle, scale), k) + Vector3.up * (6f * k * (1f - k)); } if (b.For >= 1.5f) foreach (var r in b.Seen) if (r != null) r.forceRenderingOff = true; } }
        void Whole() { foreach (var b in bites) { for (int i = 0; i < b.What.Length; i++) if (b.What[i] != null) { b.What[i].localScale = Vector3.one; b.What[i].position = b.Home[i]; } foreach (var r in b.Seen) if (r != null) r.forceRenderingOff = false; } bites.Clear(); foreach (var p in parts) { Put_(p.Value, Vector3.zero); See(p.Key, true); } }

        bool home; float party, fire, went;
        /// <summary>The way home: the whole town stands beside the road and waves; whoever is left behind stands in front again.</summary>
        void Homeward() { var c = Run.Crowd; if (!home || c == null || van == null) return; if (hook == null) HookOut(Place("wheel") + new Vector3(.95f, .5f, .3f)); if (c.Extras.Count == 0) { for (int i = 0; i < 28; i++) c.Extras.Add(new PitCrowd.Extra { Yaw = i % 2 == 0 ? 90f : -90f, Phase = i % 4 * .5f, Size = .95f + i % 5 * .03f, Set = PitCrowd.Cheer, Light = new Color(1f, .86f, .7f) }); } const float gap = 5.5f; float all = c.Extras.Count / 2 * gap; for (int i = 0; i < c.Extras.Count; i++) { float s = Mathf.Repeat(i / 2 * gap - van.Dist, all) - 14f; c.Extras[i].At = van.Place(van.Dist + s, (i % 2 == 0 ? -1f : 1f) * (11f + i % 3 * .8f), 0f); c.Extras[i].Yaw = i % 2 == 0 ? 115f : -115f; } }
        void Fireworks(float dt) { if (Run.Quiet || (fire -= dt) > 0f) return; fire = Run.Fx.R(.25f, .7f); var at = Place("start1") + new Vector3(Run.Fx.R(-22f, 22f), Run.Fx.R(12f, 22f), Run.Fx.R(24f, 40f)); var ink = Color.HSVToRGB(Run.Fx.R(0f, 1f), .55f, 1f); Run.Fx.Pop(PitBit.Star, at, 1f, 9f, .35f, Color.white); Run.Fx.Pop(PitBit.Ring, at, 1.5f, 13f, .7f, ink); Run.Fx.Burst(PitBit.Star, at, 34, 13f, 1.4f, 1.7f, ink, 4f); Run.Sound.Play("shirtgun_burst", at, .8f); }

        // ---------------------------------------------------------------- drawing

        static Color Fade(Color c, float a) { c.a = a; return c; }
        void Flat(PitFx fx, Vector3 at, float wide, PitBit cell, Color ink) { fx.Quad(at + new Vector3(-wide, 0, -wide), at + new Vector3(-wide, 0, wide), at + new Vector3(wide, 0, wide), at + new Vector3(wide, 0, -wide), cell, ink); }
        void Face(PitFx fx, Vector3 at, float wide, PitBit cell, Color ink) { var r = Run.Gaze * Vector3.right * wide; var u = Run.Gaze * Vector3.up * wide; fx.Quad(at - r - u, at - r + u, at + r + u, at + r - u, cell, ink); }
        void Draw(PitFx fx)
        {
            if (RoomNow < 0 || Run.Floor == null || !Run.Floor.Ready) return; float beat = .5f + .5f * Mathf.Sin(Run.Clock * 5f);
            if (Earring.Loose)
            {
                // 0.5.3: "a loop" is one of HIS: arrows drop on the nearest that can come off.
                PitFoe loop = null; float least = 1e9f; foreach (var f in Run.Foes) if (!f.Dead && f.Brain is Earring && !f.Is(PitMood.Hidden)) { float far = (f.Middle - Run.Eye).sqrMagnitude; if (far < least) { least = far; loop = f; } }
                if (loop != null) { var top = loop.Rig.Point("saw"); float big = Mathf.Clamp(Mathf.Sqrt(least) * .05f, .35f, .9f); for (int i = 0; i < 3; i++) { float k = Mathf.Repeat(Run.Clock * .9f - i * .33f, 1f); var c = top + Vector3.up * (big * (4.2f - 3f * k)); var r = Run.Gaze * Vector3.right * big; var u = Vector3.up * (big * .8f); fx.Quad(c - r + u, c - r - u, c + r - u, c + r + u, PitBit.Chevron, Fade(gold, Mathf.Sin(k * Mathf.PI))); } }
            }
            if (point.HasValue) { var at = point.Value; for (int i = 0; i < 3; i++) { float k = Mathf.Repeat(Run.Clock * .9f - i * .33f, 1f); var c = at + Vector3.up * (2.6f - 1.7f * k); var r = Run.Gaze * Vector3.right * .55f; var u = Vector3.up * .45f; fx.Quad(c - r + u, c - r - u, c + r - u, c + r + u, PitBit.Chevron, Fade(gold, Mathf.Sin(k * Mathf.PI))); } }
            if (panes.Length > 0) DrawGlass(fx); if (grab > 0) DrawGrab(fx, beat); if (yard && van != null) for (int i = 0; i < 24; i++) for (int s = 0; s < 4; s++) { float z = i * 4f - van.Dist % 4f; var c = van.Place(van.Dist + z, (s - 1.5f) * van.Wide, .02f); fx.Quad(c + new Vector3(-.06f, 0, -.8f), c + new Vector3(-.06f, 0, .8f), c + new Vector3(.06f, 0, .8f), c + new Vector3(.06f, 0, -.8f), PitBit.Streak, new Color(1f, .9f, .6f, .8f)); }
            if (veil > .003f) { var c = Run.Eye + Run.Gaze * Vector3.forward * .24f; Vector3 r = Run.Gaze * Vector3.right * .9f, u = Run.Gaze * Vector3.up * .9f; fx.Fill(c - r - u, c - r + u, c + r + u, c + r - u, white ? new Color(1f, .98f, .92f, veil) : new Color(0f, 0f, 0f, veil)); }
        }
    }
}
#endif
