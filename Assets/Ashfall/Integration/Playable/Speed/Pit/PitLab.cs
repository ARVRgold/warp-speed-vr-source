#if UNITY_6000_0_OR_NEWER && UNITY_EDITOR
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// The laboratory: no headset, no menu, only a floor, its foes and simulated players. Jobs come as text (tools/speed-pit/lab.sh):
    ///   look foe=oddsock,binbelly [clad]     every clip as a strip of pictures in the game's own shading; clad: every second one bulletproof
    ///   fight foes=oddsock*3,binbelly arms=brolly,gun:px4 skill=.5 level=1 n=12 players=1
    ///   floor slug=lost-and-found skill=.5 level=1 n=3 from=0 to=99
    ///   film foes=... or slug=... from=3 seconds=20    pictures at 30 a second
    ///   rooms slug=lost-and-found            two views of every room
    ///   reach slug=dead-air beat=14 [air] foe=bighush n=30 seconds=60    somebody who stands (or hangs) still at n places: does he get at every one of them, when and with what (0.5.0)
    ///   friends foes=oddsock*6 players=3     several machines and a bad line between them (PitLabFriends.cs)
    /// </summary>
    internal sealed partial class PitLab : MonoBehaviour
    {
        internal string Out; internal string[] Jobs; internal Action<bool> Ended; bool fine = true; readonly StringBuilder report = new StringBuilder(); Camera eye; const float Dt = 1f / 30f;
        void Start() { StartCoroutine(Guarded()); }
        IEnumerator Guarded()
        {
            eye = new GameObject("Lab eye").AddComponent<Camera>(); eye.enabled = false; eye.nearClipPlane = .05f; eye.farClipPlane = 480f; eye.fieldOfView = 60f; eye.clearFlags = CameraClearFlags.SolidColor; eye.backgroundColor = new Color(.13f, .12f, .16f); Application.runInBackground = true;
            foreach (string job in Jobs)
            {
                var o = new Dictionary<string, string>(StringComparer.Ordinal); var words = job.Trim().Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries); if (words.Length == 0) continue; for (int i = 1; i < words.Length; i++) { int cut = words[i].IndexOf('='); o[cut < 0 ? words[i] : words[i].Substring(0, cut)] = cut < 0 ? "1" : words[i].Substring(cut + 1); }
                PitPilot.Kite = Num(o, "kite", 0f); PitPilot.Brisk = Num(o, "brisk", 1f); PitPilot.Fly = Num(o, "fly", 0f); /* a style: see PitPilot */ Settings(o); Say("== " + job); float began = Time.realtimeSinceStartup; IEnumerator run = words[0] == "look" ? LookAt(o) : words[0] == "fight" ? Fight(o) : words[0] == "floor" ? Floor(o) : words[0] == "film" ? Film(o) : words[0] == "rooms" ? Rooms(o) : words[0] == "friends" ? Friends(o) : words[0] == "party" ? Party(o) : words[0] == "partylook" ? PartyLook(o) : words[0] == "crowd" ? CrowdOf(o) : words[0] == "reach" ? Reach(o) : words[0] == "clamber" ? Clamber(o) : words[0] == "shots" ? Shots(o) : null; if (run == null) { Say("?? no such job"); fine = false; continue; }
                var stack = new Stack<IEnumerator>(); stack.Push(run); while (stack.Count > 0) { bool more; try { more = stack.Peek().MoveNext(); } catch (Exception e) { Say("!! " + e); Debug.LogException(e); fine = false; break; } if (!more) { stack.Pop(); continue; } var inner = stack.Peek().Current as IEnumerator; if (inner != null && !(stack.Peek().Current is CustomYieldInstruction)) { stack.Push(inner); continue; } yield return stack.Peek().Current; }
                if (stage != null) { Destroy(stage.gameObject); stage = null; yield return null; } Say("   (" + (Time.realtimeSinceStartup - began).ToString("0.0") + " s)");
            }
            File.WriteAllText(Path.Combine(Out, "report.txt"), report.ToString()); Ended?.Invoke(fine);
        }
        // name=... goes before the picture files; hdr and aniso=9 are how 0.5.1 drew, to compare (0.5.2).
        string named = ""; void Settings(Dictionary<string, string> o) { named = Get(o, "name", ""); if (named != "") named += "-"; var pipe = UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline as UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset; if (pipe != null) pipe.supportsHDR = o.ContainsKey("hdr"); Texture.SetGlobalAnisotropicFilteringLimits((int)Num(o, "aniso", 4f), 16); }
        void Say(string s) { report.AppendLine(s); Debug.Log("PITLAB " + s); File.WriteAllText(Path.Combine(Out, "report.txt"), report.ToString()); }
        static string Get(Dictionary<string, string> o, string k, string or) { string v; return o.TryGetValue(k, out v) ? v : or; }
        static float Num(Dictionary<string, string> o, string k, float or) { string v; float f; return o.TryGetValue(k, out v) && float.TryParse(v, NumberStyles.Float, CultureInfo.InvariantCulture, out f) ? f : or; }
        static string F(float v, string f = "0") { return v.ToString(f, CultureInfo.InvariantCulture); }
        PitStage stage; PitRun Run { get { return stage.Run; } }

        IEnumerator Open(string slug, int level, bool quiet)
        {
            if (stage != null) { Destroy(stage.gameObject); yield return null; } stage = PitStage.Create(null, null); stage.StartCoroutine(stage.Prepare(new PitTrip { Slug = slug, Level = level }, quiet, true)); while (!stage.Ready && stage.Failure == null) yield return null; if (stage.Failure != null) throw new Exception("stage: " + stage.Failure); foreach (string lost in stage.Lost) Say("   missing " + lost); if (Run.Floor.Scene != null) Run.Floor.Scene.SetWorldVisible(true);
        }
        PitPuppet Man(float skill, int seed, string arms) { var p = new PitPuppet(); Run.Add(p); new PitPilot(p, skill, seed); if (arms != null) foreach (string a in arms.Split(',')) if (a != "") p.Pilot.Take(a); return p; }
        void Tick() { Run.Step(Dt); foreach (var f in Run.Foes) if (float.IsNaN(f.Pos.x) || f.Pos.y < PitStage.Home.y - 130f || f.Pos.y > PitStage.Home.y + 140f) throw new Exception(f.Kind + " left the world at " + f.Pos); }

        // ---------------------------------------------------------------- fights

        static List<KeyValuePair<string, int>> Parse(string foes) { var l = new List<KeyValuePair<string, int>>(); foreach (string w in foes.Split(',')) { var p = w.Split('*'); l.Add(new KeyValuePair<string, int>(p[0], p.Length > 1 ? int.Parse(p[1]) : 1)); } return l; }
        void Yard(string foes, string things = null) { Floors.Yard.OnFloor = ""; Floors.Yard.Room = null; Floors.Yard.Endless = false; Floors.Yard.Kit = new string[0]; var who = new List<string>(); foreach (var p in Parse(foes)) who.Add(p.Key); foreach (string p in new List<string>(who)) foreach (string b in PitBrains.Make(p).Brood) if (!who.Contains(b)) who.Add(b); Floors.Yard.Who = who.ToArray(); Floors.Yard.With = things == null ? new string[0] : things.Split(','); }
        IEnumerator Fight(Dictionary<string, string> o)
        {
            string foes = Get(o, "foes", "oddsock"), arms = Get(o, "arms", null); int n = (int)Num(o, "n", 12), players = (int)Num(o, "players", 1), level = (int)Num(o, "level", 1); float skill = Num(o, "skill", .5f), most = Num(o, "most", 180f); bool trace = o.ContainsKey("trace"); Yard(foes); yield return Open("yard", level, true);
            float time = 0f, taken = 0f, fired = 0f, landed = 0f; int lost = 0, stuck = 0, dodged = 0, blocked = 0, batted = 0; var pain = new Dictionary<string, float>(); float slice = Time.realtimeSinceStartup; int steps = 0; float worst = 0f; var clips = new Dictionary<string, int>(); string last = "";
            for (int run = 0; run < n; run++)
            {
                Run.Bodies.Clear(); Run.ClearFoes(); Run.Shots.Clear(); Run.Hazards.Clear(); Run.Items.Clear(); Run.Clock = 0f; Run.Dodges = Run.Blocks = Run.Bats = 0; var men = new List<PitPuppet>(); for (int i = 0; i < players; i++) { var p = Man(skill, run * 7 + i, arms); Vector3 at; float yaw; Run.Floor.Mark(0, "start" + (i + 1), out at, out yaw); p.Place(at, yaw); men.Add(p); }
                PitBrain.Seed(run * 13 + 5); Run.Script.Begin(0); if (o.ContainsKey("wet")) { Run.Script.Perform("powers", (int)PitPowers.Swim, 0, Vector3.zero, ""); Run.Water.Flood(999f, Color.blue, .03f); } /* 0.5.0: under water */ if (o.ContainsKey("space")) { Run.Script.Perform("powers", (int)(PitPowers.Swim | PitPowers.Float), 0, Vector3.zero, ""); Run.Weightless(true); } /* no gravity */ foreach (var m in men) { m.Pilot.Save(); } int spot = 0; foreach (var p in Parse(foes)) for (int i = 0; i < p.Value; i++) { Vector3 at; float yaw; bool high = Run.FoeModels.ContainsKey(p.Key) && PitBrains.Make(p.Key).Roosts; Run.Floor.Mark(0, (high ? "high" : "foe") + (1 + spot % (high ? 4 : 8)), out at, out yaw); spot++; Run.Spawn(p.Key, at, yaw, 0, 0); }
                float clock = 0f; bool all = false; while (clock < most && Run.Alive > 0 && !all) { Run.Script.Hold(); Tick(); clock += Dt; steps++; all = true; foreach (var m in men) all &= m.Down; if (trace && run == 0) foreach (var f in Run.Foes) { string now = f.Id + f.Rig.Action; if (f.Rig.Action != null && now != last) { last = now; Say("   " + F(clock, "0.0") + " " + f.Kind + f.Id + " " + f.Rig.Action + " far " + F(PitNav.Flat(f.Pos - men[0].Feet).magnitude, "0.0") + " hp " + F(f.Hp) + " me " + F(men[0].Health) + " " + men[0].Pilot.Doing); } } if (Time.realtimeSinceStartup - slice > .2f) { yield return null; slice = Time.realtimeSinceStartup; } }
                if (all) lost++; else if (clock >= most) { stuck++; string left = ""; foreach (var f in Run.Foes) if (!f.Dead) left += f.Kind + " hp" + F(f.Hp) + " at " + F(f.Pos.x, "0.0") + "," + F(f.Pos.y - 600f, "0.0") + "," + F(f.Pos.z, "0.0") + " " + f.Mood + "; "; Say("   run " + run + " not over after " + F(most) + " s: " + left + " pilot " + men[0].Pilot.Doing + " " + men[0].Pilot.Bag); }
                time += clock; float sum = 0f; foreach (var m in men) { sum += m.Taken; fired += m.Pilot.Fired; landed += m.Pilot.Landed; foreach (var k in m.By) { float v; pain.TryGetValue(k.Key, out v); pain[k.Key] = v + k.Value; } } taken += sum / players; worst = Mathf.Max(worst, sum / players); dodged += Run.Dodges; blocked += Run.Blocks; batted += Run.Bats;
            }
            var who = ""; foreach (var p in pain) who += p.Key + " " + F(p.Value / n / players) + ", "; Say("   " + F(time / n, "0.0") + " s, " + F(taken / n) + " health lost (worst " + F(worst) + "), beaten " + lost + "/" + n + (stuck > 0 ? ", STUCK " + stuck : "") + ", hit rate " + F(100f * landed / Mathf.Max(1f, fired)) + " %, jumped or ducked " + F(dodged / (float)n, "0.0") + ", blocked " + F(blocked / (float)n, "0.0") + ", batted " + F(batted / (float)n, "0.0") + "; by " + who + " [" + steps + " steps]"); if (stuck > 0) fine = false;
        }

        /// <summary>Is there a safe place? One body that never moves, never falls and never shoots, at n places all over the room, one after the other.</summary>
        IEnumerator Reach(Dictionary<string, string> o)
        {
            string slug = Get(o, "slug", PitFloors.First), foe = Get(o, "foe", ""); int beat = (int)Num(o, "beat", 0), n = (int)Num(o, "n", 30), level = (int)Num(o, "level", 1); float seconds = Num(o, "seconds", 60f), slow = Num(o, "slow", 25f); float hang = Num(o, "hang", 0f); /* so high above the floor, at a wall */ bool air = o.ContainsKey("air"), clear = o.ContainsKey("clear") && foe != ""; /* clear: whoever comes before the one we ask for is beaten at once */ yield return Open(slug, level, true); int room = Run.Floor.Rooms.FindIndex(r => r.Id == Run.Script.Beats[beat].Room); var box = Run.Floor.Rooms[room].Boxes[0]; foreach (var b in Run.Floor.Rooms[room].Boxes) box.Encapsulate(b);
            Say("   room " + Run.Script.Beats[beat].Room + " from " + (box.min - PitStage.Home).ToString("0.0") + " to " + (box.max - PitStage.Home).ToString("0.0")); var spots = new List<KeyValuePair<string, Vector3>>();
            if (air) { foreach (var m in Run.Floor.Rooms[room].Marks) if (m.Key.StartsWith("perch") || m.Key.StartsWith("start1") || m.Key.StartsWith("disc") || m.Key.StartsWith("item1")) spots.Add(new KeyValuePair<string, Vector3>(m.Key, new Vector3(m.Value.x, m.Value.y, m.Value.z))); }
            float low = Num(o, "low", -6f), high = Num(o, "high", 40f); Vector3 start; float yaw; Run.Floor.Mark(room, "start1", out start, out yaw); int made = 0; for (int i = 1; made < n && i < n * 40; i++)
            {
                var at = new Vector3(Mathf.Lerp(box.min.x + 1f, box.max.x - 1f, Halton(i, 2)), 0f, Mathf.Lerp(box.min.z + 1f, box.max.z - 1f, Halton(i, 3))); if (air) at.y = start.y + Mathf.Lerp(low, high, Halton(i, 5)); else { at.y = Mathf.Lerp(box.min.y, box.max.y, Halton(i, 5)); int node = Run.Floor.Nav.NearestHere(at, 4f, true, room); if (node < 0) continue; at = Run.Floor.Nav.Place(node); if (Run.Floor.RoomAt(at + Vector3.up) != room) continue; bool near = false; foreach (var q in spots) near |= (q.Value - at).magnitude < 1.2f; if (near) continue; if (hang > 0f && !Hung(at, hang, room, i, out at)) continue; }
                if (hang <= 0f && Physics.CheckSphere(at + Vector3.up * 1.1f, .4f, Run.Floor.Mask)) continue; made++; spots.Add(new KeyValuePair<string, Vector3>("spot" + made, at));
            }
            int never = 0, late = 0, down = 0; float all = 0f, slice = Time.realtimeSinceStartup; foreach (var spot in spots)
            {
                yield return Open(slug, level, true); var man = Man(0f, 1, null); man.Pilot.Pacifist = true; man.Pilot = null; PitBrain.Seed(5); man.Save(); Run.Script.Begin(beat); float met = -1f, first = -1f, before = 0f, gap = 0f, widest = 0f; int hits = 0; string far = ""; var passed = new Dictionary<PitShot, float>(); var ended = new Dictionary<PitShot, Vector3>(); /* everything thrown at the body: how near it came, where it was last */
                for (float t = 0f; t < (clear ? 300f : 180f) && (met < 0f || t - met < seconds); t += Dt)
                {
                    Tick(); PitFoe who = null; foreach (var f in Run.Foes) if (!f.Dead && (foe == "" || f.Kind == foe)) { who = f; break; } if (who == null) { if (met < 0f) { man.Health = 100f; man.Down = false; if (clear) foreach (var f in Run.Foes.ToArray()) if (!f.Dead && !f.Brain.Thing && f.Age > 4f) Run.Strike(f, -1, 9999f, f.Middle, Vector3.forward, man); } if (met >= 0f && Time.realtimeSinceStartup - slice < .2f) continue; } else if (met < 0f) { met = t; before = man.Taken; far = F(PitNav.Flat(who.Pos - spot.Value).magnitude) + " m off, " + F(spot.Value.y - start.y) + " up"; man.By.Clear(); }
                    if (met >= 0f) { man.Feet = spot.Value; man.Head = spot.Value + Vector3.up * 1.65f; man.Velocity = Vector3.zero; man.Push = Vector3.zero; if (who != null) man.Look = PitNav.Flat(who.Pos - spot.Value).normalized; man.Health = 100f; man.Down = false; gap += Dt; if (man.Taken > before) { before = man.Taken; hits++; if (first < 0f) first = t - met; widest = Mathf.Max(widest, gap); gap = 0f; } }
                    if (met >= 0f) foreach (var s in Run.Shots.Live) if (s.By != null) { float d = (s.At - man.Chest).magnitude, was; if (!passed.TryGetValue(s, out was) || d < was) { passed[s] = d; ended[s] = s.At - man.Chest; } }
                    if (Time.realtimeSinceStartup - slice > .2f) { yield return null; slice = Time.realtimeSinceStartup; }
                }
                widest = Mathf.Max(widest, gap); if (Run.Fetched > 0) down++; string by = Run.Fetched > 0 ? "FETCHED DOWN " + Run.Fetched + "x, " : ""; float sum = 0f; foreach (var k in man.By) { by += k.Key + " " + F(k.Value) + ", "; sum += k.Value; } all += sum; if (met < 0f) { Say("   " + spot.Key + ": nobody came"); fine = false; continue; } if (first < 0f) never++; else if (widest > slow) late++;
                Say("   " + spot.Key.PadRight(8) + (spot.Value - PitStage.Home).ToString("0.0").PadRight(24) + far.PadRight(18) + (first < 0f ? "NEVER HIT" : "first " + F(first) + " s, " + hits + " hits, " + F(sum) + " health, longest pause " + F(widest) + " s" + (widest > slow ? " LONG" : "")) + "; " + by + Thrown(passed, ended));
            }
            Say("   " + spots.Count + " places, never hit at " + never + ", longer than " + F(slow) + " s without a hit at " + late + (down > 0 ? ", fetched down at " + down : "") + "; mean " + F(all / Mathf.Max(1, spots.Count)) + " health in " + F(seconds) + " s"); if (never > 0) fine = false;
        }
        /// <summary>What was thrown at the body, kind by kind: how many, how many came within a meter, and where the others were at their nearest (seen from the chest).</summary>
        static string Thrown(Dictionary<PitShot, float> passed, Dictionary<PitShot, Vector3> ended)
        {
            var kinds = new Dictionary<string, List<PitShot>>(); foreach (var s in passed.Keys) { List<PitShot> l; if (!kinds.TryGetValue(s.Kind.Id, out l)) kinds[s.Kind.Id] = l = new List<PitShot>(); l.Add(s); } string say = ""; foreach (var k in kinds) { int near = 0; var off = ""; int told = 0; foreach (var s in k.Value) if (passed[s] < 1f) near++; else if (told++ < 3) off += " " + ended[s].ToString("0.0"); say += " | " + k.Key + " " + k.Value.Count + " thrown, " + near + " near" + off; } return say;
        }
        /// <summary>A place on a wall of this room: hands on it, back to the room, feet so high over the floor (lower where the ceiling is).</summary>
        bool Hung(Vector3 floor, float high, int room, int turn, out Vector3 at)
        {
            RaycastHit hit; at = floor; float top = Physics.Raycast(floor + Vector3.up * .5f, Vector3.up, out hit, 40f, Run.Floor.Mask, QueryTriggerInteraction.Ignore) ? hit.distance + .5f : 40f; high = Mathf.Min(high, top - 1.85f); if (high < .9f) return false; var from = floor + Vector3.up * (high + 1.2f);
            for (int k = 0; k < 8; k++) { var way = Quaternion.Euler(0f, (turn * 3 + k) % 8 * 45f, 0f) * Vector3.forward; if (!Physics.SphereCast(from, .2f, way, out hit, 9f, Run.Floor.Mask, QueryTriggerInteraction.Ignore) || Mathf.Abs(hit.normal.y) > .5f) continue; var p = from + way * (hit.distance - .12f) - Vector3.up * 1.2f; if (Run.Floor.RoomAt(p + Vector3.up) != room || Run.Floor.Nav.Walkable(p, .75f) || Physics.CheckSphere(p + Vector3.up * 1.2f, .15f, Run.Floor.Mask) || Physics.CheckSphere(p + Vector3.up * .4f, .15f, Run.Floor.Mask)) continue; at = p; return true; }
            return false;
        }
        static float Halton(int i, int b) { float f = 1f, r = 0f; while (i > 0) { f /= b; r += f * (i % b); i /= b; } return r; }

        // 0.5.3: walkers that stand on something they climbed onto and do nothing (the zombies on the window sills): how long, all of them and the longest.
        readonly Dictionary<PitFoe, float> perched = new Dictionary<PitFoe, float>(); readonly Dictionary<int, Vector3> perchedIn = new Dictionary<int, Vector3>();
        void Perched(int beat) { foreach (var f in Run.Foes) { bool still = !f.Dead && !f.Flying && !f.Brain.Thing && f.Radius < .6f && !f.Rig.Busy && f.Vel.sqrMagnitude < .05f; if (still) { float y; int k = Run.Floor.Nav.Nearest(f.Pos + Vector3.down * 1f, 1.2f); y = k < 0 ? f.Pos.y : Run.Floor.Nav.Place(k).y; still = f.Pos.y - y > .5f && f.Pos.y - y < 1.6f; } float s; perched.TryGetValue(f, out s); if (!still) { if (s > 0f) perched[f] = 0f; continue; } perched[f] = s += Dt; Vector3 v; perchedIn.TryGetValue(beat, out v); v.x += Dt; if (s > v.y) v.y = s; if (s > 2f && s - Dt <= 2f) v.z++; perchedIn[beat] = v; } }
        IEnumerator Floor(Dictionary<string, string> o)
        {
            perched.Clear(); perchedIn.Clear();
            string slug = Get(o, "slug", PitFloors.First), arms = Get(o, "arms", null); int n = (int)Num(o, "n", 1), players = (int)Num(o, "players", 1), level = (int)Num(o, "level", 1), from = (int)Num(o, "from", 0), to = (int)Num(o, "to", 99); float skill = Num(o, "skill", .5f), most = Num(o, "most", 1500f); yield return Open(slug, level, true); var beats = Run.Script.Beats; var secs = new float[beats.Length]; var falls = new int[beats.Length]; var lost = new float[beats.Length]; int done = 0; float slice = Time.realtimeSinceStartup; float total = 0f; int deaths = 0; var blows = new Dictionary<string, float>();
            for (int run = 0; run < n; run++)
            {
                if (run > 0) yield return Open(slug, level, true); for (int i = 0; i < players; i++) Man(skill, run * 7 + i, arms); PitBrain.Seed(run * 13 + 5); foreach (var b in Run.Bodies) b.Save(); Run.Script.Begin(from); int at = Run.Script.At; float seconds = 0f, before = 0f; int died = 0; string kit = "";
                while (!Run.Script.Done && seconds < most && Run.Script.At <= to)
                {
                    int was = Run.Script.At; Tick(); Perched(was); seconds += Dt; secs[was] += Dt / n; float now = 0f; foreach (PitPuppet p in Run.Bodies) now += p.Taken; lost[was] += (now - before) / n / players; before = now; if (Run.Script.Deaths != died) { died = Run.Script.Deaths; falls[was]++; string by = ""; foreach (PitPuppet p in Run.Bodies) by += p.Last + " "; Say("   run " + run + " all down in " + beats[was].Room + " at " + F(seconds) + " s by " + by); if (died > 25) { Say("   gives up"); break; } }
                    if (Run.Script.At != was) { kit = ""; foreach (PitPuppet p in Run.Bodies) kit += p.Pilot.Bag + "| "; if (run == 0) Say("   " + F(seconds) + " s: " + beats[was].Room + " done, now " + (Run.Script.At < beats.Length ? beats[Run.Script.At].Room : "end") + "; " + kit); }
                    if (Time.realtimeSinceStartup - slice > .2f) { yield return null; slice = Time.realtimeSinceStartup; }
                }
                foreach (PitPuppet p in Run.Bodies) foreach (var k in p.By) { float v; blows.TryGetValue(k.Key, out v); blows[k.Key] = v + k.Value / n / players; } total += seconds; deaths += died; if (Run.Script.Done || Run.Script.At > to) done++; else { fine = false; var p = (PitPuppet)Run.Bodies[0]; string left = ""; foreach (var f in Run.Foes) if (!f.Dead) left += f.Kind + " hp " + F(f.Hp) + " " + (f.Pos - PitStage.Home).ToString("0.0") + " " + f.Mood + "; "; Say("   STUCK in " + beats[Mathf.Min(beats.Length - 1, Run.Script.At)].Room + " after " + F(seconds) + " s; pilot " + p.Pilot.Doing + " at " + (p.Feet - PitStage.Home).ToString("0.0") + " hp " + F(p.Health) + "; left: " + left); string doors = ""; foreach (var d in Run.Floor.Doors) if ((d.At - p.Feet).magnitude < 9f) doors += d.Id + (d.Open ? " open " : " shut ") + (d.At - PitStage.Home).ToString("0.0") + " along " + d.Along(p.Feet).ToString("0.00") + "; "; Say("      room now " + Run.Script.RoomNow + ", bound for " + Run.Script.Bound + ", stands in " + Run.Floor.RoomAt(p.Feet) + " (box " + Run.Floor.BoxAt(p.Feet) + ", net " + Run.Floor.Nav.RoomAt(p.Feet) + "), " + p.Pilot.Where + "; doors: " + doors); }
            }
            for (int i = from; i < beats.Length && i <= to; i++) Say("   " + beats[i].Room.PadRight(4) + beats[i].Name.PadRight(18) + F(secs[i]).PadLeft(5) + " s " + F(lost[i]).PadLeft(5) + " health " + (falls[i] / (float)n).ToString("0.0", CultureInfo.InvariantCulture).PadLeft(5) + " falls" + (perchedIn.ContainsKey(i) ? ", stood up there " + F(perchedIn[i].x) + " s, longest " + F(perchedIn[i].y, "0.0") + " s, " + F(perchedIn[i].z) + " for more than two" : "")); Say("   total " + F(total / n / 60f, "0.0") + " min, " + F(deaths / (float)n, "0.0") + " falls, finished " + done + "/" + n); if (o.ContainsKey("by") || to - from < 2) { var most3 = new List<KeyValuePair<string, float>>(blows); most3.Sort((a, b) => b.Value.CompareTo(a.Value)); string by = ""; foreach (var k in most3) by += k.Key + " " + F(k.Value) + ", "; Say("   by " + by); }
        }

        // ---------------------------------------------------------------- pictures

        void Shoot(Texture2D sheet, int x, int y, int w, int h, Vector3 from, Vector3 at, float view)
        {
            var rt = RenderTexture.GetTemporary(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB, 4); eye.transform.SetPositionAndRotation(from, Quaternion.LookRotation(at - from)); eye.fieldOfView = view; Run.Eye = from; Run.Gaze = eye.transform.rotation; Run.Draw(0f); eye.targetTexture = rt; eye.Render(); eye.targetTexture = null; var prior = RenderTexture.active; RenderTexture.active = rt; sheet.ReadPixels(new Rect(0, 0, w, h), x, y); RenderTexture.active = prior; RenderTexture.ReleaseTemporary(rt);
        }
        void Save(Texture2D t, string file) { t.Apply(); File.WriteAllBytes(Path.Combine(Out, file), file.EndsWith("png") ? t.EncodeToPNG() : t.EncodeToJPG(90)); Destroy(t); }
        IEnumerator LookAt(Dictionary<string, string> o)
        {
            string foes = Get(o, "foe", "oddsock"); Yard(foes); yield return Open("yard", 1, false); var man = Man(0f, 1, null); man.Pilot.Pacifist = true; man.Here = false; foreach (var p in Parse(foes))
            {
                PitModel model; if (!Run.FoeModels.TryGetValue(p.Key, out model)) { Say("   no " + p.Key); fine = false; continue; } int across = 6, size = 300, rows = model.Clips.Length; var sheet = new Texture2D(across * size, rows * size, TextureFormat.RGB24, false); var rig = new PitRig(model, stage.transform, "Look"); var at = PitStage.Home + new Vector3(0, 0, -3f); rig.Root.SetPositionAndRotation(at, Quaternion.Euler(0, 205f, 0)); rig.Light = new Color(.95f, .92f, .86f); float tall = model.Size * 1.25f;
                for (int c = 0; c < rows; c++) for (int i = 0; i < across; i++) { if (o.ContainsKey("clad")) rig.Steel = i % 2; if (o.ContainsKey("wear")) rig.Wear = i / (across - 1f); rig.Play(c, 0f, true, Mathf.Max(.0001f, model.Clips[c].Seconds * i / (across - 1f)), 0f); rig.Step(0f, 0f, true); Shoot(sheet, i * size, (rows - 1 - c) * size, size, size, at + new Vector3(0, tall * .62f, -tall * 2.1f), at + Vector3.up * tall * .42f, 34f); }
                string names = ""; foreach (var clip in model.Clips) names += clip.Name + " " + F(clip.Seconds, "0.00") + "  "; Say("   " + p.Key + ": " + names); rig.Dispose(); Save(sheet, "look-" + p.Key + ".jpg"); yield return null;
            }
        }
        IEnumerator Rooms(Dictionary<string, string> o)
        {
            string slug = Get(o, "slug", PitFloors.First); Floors.Yard.OnFloor = slug; Floors.Yard.Who = new string[0]; Floors.Yard.With = new string[0]; Floors.Yard.Room = null; yield return Open("yard", 1, false); var rooms = Run.Floor.Rooms; int w = 640, h = 420; foreach (var r in rooms) foreach (var d in r.Renderers) if (d != null) d.enabled = true;
            for (int i = 0; i < rooms.Count; i++) { var sheet = new Texture2D(w * 2, h, TextureFormat.RGB24, false); Vector3 at; float yaw; if (!Run.Floor.Mark(i, "start1", out at, out yaw)) at = Run.OnFloor(rooms[i].Middle); var look = Quaternion.Euler(4f, yaw, 0) * Vector3.forward; Shoot(sheet, 0, 0, w, h, at + Vector3.up * 1.65f, at + Vector3.up * 1.65f + look, 80f); var b = rooms[i].Boxes[0]; Vector3 far = new Vector3(b.max.x - 1.2f, 0, b.max.z - 1.2f); far.y = Run.OnFloor(new Vector3(far.x, b.center.y, far.z)).y + 1.65f; Shoot(sheet, w, 0, w, h, far, b.center, 80f); Save(sheet, named + "room-" + rooms[i].Id + (o.ContainsKey("png") ? ".png" : ".jpg")); yield return null; } Say("   " + rooms.Count + " rooms, " + (UnityEngine.Profiling.Profiler.GetAllocatedMemoryForGraphicsDriver() >> 20) + " MB on the graphics card, textures " + (Texture.totalTextureMemory >> 20) + " MB");
        }
        IEnumerator Film(Dictionary<string, string> o)
        {
            string slug = Get(o, "slug", null), foes = Get(o, "foes", null), arms = Get(o, "arms", null), view = Get(o, "view", "over"); float skill = Num(o, "skill", .8f), seconds = Num(o, "seconds", 15f), skip = Num(o, "skip", 0f); int w = (int)Num(o, "w", 960), h = w * 9 / 16, level = (int)Num(o, "level", 1); if (slug == null) { Yard(foes); yield return Open("yard", level, false); } else yield return Open(slug, level, false);
            var man = Man(skill, 3, arms); PitBrain.Seed((int)Num(o, "seed", 3)); man.Save(); Run.Script.Begin((int)Num(o, "from", 0)); if (slug == null) { Run.Script.Hold(); int spot = 0; foreach (var p in Parse(foes)) for (int i = 0; i < p.Value; i++) { Vector3 at; float yaw; bool high = PitBrains.Make(p.Key).Roosts; Run.Floor.Mark(0, (high ? "high" : "foe") + (1 + spot % (high ? 4 : 8)), out at, out yaw); spot++; Run.Spawn(p.Key, at, yaw, 0, 0); } }
            string dir = Path.Combine(Out, Get(o, "name", "film")); Directory.CreateDirectory(dir); PitRig ghost = null; int frame = 0, every = (int)Num(o, "every", 1); /* only every n-th picture: a whole room on one sheet */ var from = Vector3.zero; for (float t = 0f; t < skip + seconds; t += Dt)
            {
                if (slug == null) Run.Script.Hold(); Tick(); if (t < skip) { if (frame++ % 60 == 0) yield return null; if (t + Dt >= skip) frame = 0; continue; } if (every > 1 && frame % every != 0) { frame++; Run.Fx.Step(Dt, man.Head, Quaternion.LookRotation(man.Look)); if (frame % 60 == 0) yield return null; continue; }
                Vector3 eyeAt, look; if (view == "eyes") { eyeAt = man.Head; look = man.Head + man.Look; } else { var back = -PitNav.Flat(man.Look).normalized; eyeAt = man.Head + back * 2.6f + Vector3.up * .55f + Vector3.Cross(Vector3.up, back) * .6f; RaycastHit hit; if (Physics.Linecast(man.Head, eyeAt, out hit, Run.Floor.Mask)) eyeAt = Vector3.Lerp(man.Head, hit.point, .9f); look = man.Head + man.Look * 4f; }
                string whom = Get(o, "look", null); /* look=redgiant: the eye stays on that one */ if (whom != null && whom[0] == '@') { Vector3 spot; float turned; if (Run.Floor.Mark(Mathf.Max(0, Run.Floor.RoomAt(man.Feet)), whom.Substring(1), out spot, out turned)) look = spot + Vector3.up * 1.2f; } /* look=@doug1: a place */ else if (whom != null) foreach (var f in Run.Foes) if (!f.Dead && f.Kind == whom) { look = f.Middle; break; } if (from == Vector3.zero) from = eyeAt; from = Vector3.Lerp(from, eyeAt, view == "eyes" ? 1f : .2f); var picture = new Texture2D(w, h, TextureFormat.RGB24, false); Run.Fx.Step(Dt, from, eye.transform.rotation); Run.Floor.Cull(man.Head); Shoot(picture, 0, 0, w, h, from, look, view == "eyes" ? 80f : 68f); Save(picture, Path.Combine(dir, frame.ToString("00000") + (o.ContainsKey("png") ? ".png" : ".jpg"))); frame++; yield return null;
            }
            ghost?.Dispose(); Say("   " + frame + " pictures in " + dir + "; health " + F(man.Health) + ", taken " + F(man.Taken) + ", foes left " + Run.Alive);
        }
    }

    public static partial class PitTest
    {
        /// <summary>Editor/Playable/PitLabRun.cs starts it.</summary>
        public static void Lab(string jobs, string folder, Action<bool> done) { var lab = new GameObject("Pit lab").AddComponent<PitLab>(); lab.Out = folder; lab.Jobs = jobs.Split(';'); lab.Ended = done; Directory.CreateDirectory(folder); }
    }
}
#endif
