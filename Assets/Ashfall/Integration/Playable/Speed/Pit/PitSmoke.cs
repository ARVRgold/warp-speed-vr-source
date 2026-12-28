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
    /// THE PIT in the real game: menu world, real rig, real guns, real loop, played by PitWalker. Editor only (tools/speed-pit/play.sh).
    /// Jobs: "tour" (every thing in the hand, going down, being carried, restart, leaving), "floor slug=... from=0 to=99 level=1 every=6" (plays a floor and takes pictures).
    /// </summary>
    [DefaultExecutionOrder(900)]
    internal sealed partial class PitSmoke : MonoBehaviour
    {
        internal string Out; internal string[] Jobs; internal Action<bool> Ended; readonly StringBuilder report = new StringBuilder(); int good, bad, shots; R23PlayableLoop loop; PitWalker man; readonly Queue<string> wanted = new Queue<string>(); string film; int filmed, filmEvery = 2;
        static string F(float v, string f = "0.0") { return v.ToString(f, CultureInfo.InvariantCulture); }
        void Say(string s) { report.AppendLine(s); Debug.Log("PIT SMOKE " + s); File.WriteAllText(Path.Combine(Out, "report.txt"), report.ToString()); }
        bool Check(string what, bool ok, string detail = "") { if (ok) good++; else bad++; Say((ok ? "  ok    " : "  FAIL  ") + what + (detail.Length > 0 ? "  (" + detail + ")" : "")); return ok; }
        IEnumerator Start()
        {
            float until = Time.realtimeSinceStartup + 200f; while (Time.realtimeSinceStartup < until) { loop = FindAnyObjectByType<R23PlayableLoop>(); if (loop != null && (loop.Ready || loop.Failure != null)) break; yield return null; }
            if (loop == null || !loop.Ready) { Check("the game starts", false, loop == null ? "no loop" : loop.Failure); End(); yield break; } PitTest.Driving = true; PitTest.Dt = Time.captureDeltaTime = 1f / 36f; Application.targetFrameRate = -1; man = gameObject.AddComponent<PitWalker>(); man.Loop = loop; for (int i = 0; i < 5; i++) yield return null;
            foreach (string job in Jobs) { if (job.Trim().Length == 0) continue; Say("== " + job.Trim()); var part = job.Trim().Split(' ')[0]; PitScore.Counted = part != "song"; var o = new Dictionary<string, string>(); foreach (string w in job.Trim().Split(' ')) { int c = w.IndexOf('='); o[c < 0 ? w : w.Substring(0, c)] = c < 0 ? "1" : w.Substring(c + 1); } var run = part == "tour" ? Tour(o) : part == "floor" ? Floor(o) : part == "song" ? Song(o) : part == "swim" ? Swim(o) : part == "sea" ? Sea(o) : part == "float" ? Float(o) : part == "wedge" ? Wedge(o) : part == "doors" ? DoorTest(o) : part == "bow" ? Archer(o) : part == "shield" ? Squires(o) : part == "signs" ? Signs(o) : part == "potions" ? Bottles(o) : part == "axes" ? Axes(o) : part == "dragon" ? Dragon(o) : part == "hook" ? Hook(o) : part == "five" ? FiveTest(o) : part == "beat" ? BeatTest(o) : part == "deep" ? DeepLook(o) : part == "map" ? MapTest(o) : part == "cling" ? Cling(o) : part == "pick" ? PickTest(o) : part == "fling" ? FlingTest(o) : part == "blind" ? BlindTest(o) : part == "thrown" ? ThrownTest(o) : part == "bag" ? BagTest(o) : part == "bare" ? Bare(o) : part == "upstairs" ? Upstairs(o) : null; if (run == null) { Check("job " + part, false); continue; } yield return Guard(run); if (loop.Pit != null) loop.ReturnToLobby(); yield return Wait(.3f); }
            End();
        }
        // Coroutines swallow exceptions: a broken job must fail loudly and the rest go on.
        IEnumerator Guard(IEnumerator run)
        {
            var stack = new Stack<IEnumerator>(); stack.Push(run); while (stack.Count > 0) { bool more; try { more = stack.Peek().MoveNext(); } catch (Exception e) { Debug.LogException(e); Check("no exception", false, e.GetType().Name + " " + e.Message); yield break; } if (!more) { stack.Pop(); continue; } var c = stack.Peek().Current; if (c is IEnumerator) { stack.Push((IEnumerator)c); continue; } yield return c; }
        }
        void End() { Say((bad == 0 ? "PASS " : "FAIL ") + good + " checks good, " + bad + " bad"); PitTest.Driving = false; PitTest.Dt = Time.captureDeltaTime = 0f; Ended(bad == 0); }
        static IEnumerator Wait(float seconds) { float t = 0f; while (t < seconds) { t += PitTest.Dt; yield return null; } }
        IEnumerator For(Func<bool> done, float most) { float t = 0f; while (!done() && t < most) { t += PitTest.Dt; yield return null; } }

        IEnumerator Down(PitTrip trip, bool leave = true)
        {
            loop.StartPit(trip); float until = Time.realtimeSinceStartup + 120f; while (loop.PitLoading && Time.realtimeSinceStartup < until) yield return null; yield return null; yield return null;
            Check("floor " + trip.Slug + " opens", loop.Pit != null && loop.Pit.Stage.Entered, loop.Pit == null ? "no stage" : F(loop.Pit.Stage.LoadSeconds) + " s");
        }
        PitStage Stage { get { return loop.Pit == null ? null : loop.Pit.Stage; } }

        // ---------------------------------------------------------------- pictures: what the headset would show, taken after everything has moved

        void LateUpdate()
        {
            if (loop == null || !loop.Ready) return; if (film != null && Time.frameCount % filmEvery == 0) Picture(Path.Combine(film, (filmed++).ToString("00000") + ".jpg"), 960, 640); while (wanted.Count > 0) Picture(Path.Combine(Out, (++shots).ToString("00") + "-" + wanted.Dequeue() + ".jpg"), 1200, 800);
        }
        void Snap(string name) { wanted.Enqueue(name); } float photoView = 84f;
        void Picture(string file, int w, int h)
        {
            var eye = new GameObject("Pit photo").AddComponent<Camera>(); eye.CopyFrom(loop.Rig.Head); eye.stereoTargetEye = StereoTargetEyeMask.None; eye.transform.SetPositionAndRotation(loop.Rig.Head.transform.position, loop.Rig.Head.transform.rotation); eye.fieldOfView = photoView; foreach (var skin in FindObjectsByType<Appearance.R23PlayerAppearance>()) skin.SendMessage("RefreshTrackedArmsBeforeRender", SendMessageOptions.DontRequireReceiver);
            var rt = RenderTexture.GetTemporary(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB, 2); var prior = RenderTexture.active; eye.targetTexture = rt; eye.Render(); RenderTexture.active = rt; var t = new Texture2D(w, h, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, w, h), 0, 0); t.Apply(); File.WriteAllBytes(file, t.EncodeToJPG(88)); Destroy(t); RenderTexture.active = prior; eye.targetTexture = null; RenderTexture.ReleaseTemporary(rt); DestroyImmediate(eye.gameObject);
        }

        // ---------------------------------------------------------------- tour

        // The song in four parts: they start together, a part that comes in later is in step, the shouts come, it stops.
        IEnumerator Song(Dictionary<string, string> o)
        {
            Floors.Yard.OnFloor = ""; Floors.Yard.Room = null; Floors.Yard.Who = new string[0]; Floors.Yard.With = new string[0]; Floors.Yard.Kit = new string[0]; yield return Down(new PitTrip { Slug = "yard" }); if (Stage == null) yield break; var score = Stage.Run.Score; yield return score.LoadSong("take-it-back"); man.Frozen = true; int[] heard = new int[3]; var was = score.Shouted; score.Shouted = w => { heard[w]++; was?.Invoke(w); if (w == 2) Snap("shout"); };
            IEnumerator Real(float s) { float end = Time.realtimeSinceStartup + s; while (Time.realtimeSinceStartup < end) yield return null; }
            score.Song(1, 0); yield return Real(2f); Check("drums alone", score.PartState().StartsWith("1000", StringComparison.Ordinal), score.PartState()); score.Song(7, -1); yield return Real(1f); Check("bass and guitar join in step", score.PartState().StartsWith("1110", StringComparison.Ordinal) && score.PartDrift() < 900, score.PartState() + " " + score.PartDrift() + " samples apart, bar " + F((float)score.SongBar)); score.Song(15, score.Section("last chorus") - 2); yield return Real(9f); Check("all four", score.PartState().StartsWith("1111", StringComparison.Ordinal) && score.PartDrift() < 900, score.PartState() + " " + score.PartDrift() + " samples apart, bar " + F((float)score.SongBar)); Check("TAKE IT BACK", heard[0] > 0 && heard[0] == heard[1] && heard[1] == heard[2], heard[0] + " " + heard[1] + " " + heard[2]); score.Song(0, 0); yield return Real(2.5f); Check("it stops", score.PartState().StartsWith("0000", StringComparison.Ordinal), score.PartState()); man.Frozen = false;
        }
        IEnumerator Tour(Dictionary<string, string> o)
        {
            Floors.Yard.OnFloor = ""; Floors.Yard.Room = null; Floors.Yard.Endless = false; Floors.Yard.Who = new[] { "oddsock", "binbelly", "brollybat" }; Floors.Yard.With = new string[0]; Floors.Yard.Kit = new string[0]; int before = FindObjectsByType<AudioSource>().Length, things = FindObjectsByType<Transform>().Length;
            yield return Down(new PitTrip { Slug = "yard" }); if (Stage == null) yield break; var run = Stage.Run; var you = Stage.You; var guns = loop.Gameplay;
            Check("empty hands", !guns.HasWeapon && you.Tools.Bag.Count == 0); Check("on foot", loop.Rig.JetLocked && loop.Rig.GlideLocked); Check("whole", guns.Health > 99f, F(guns.Health)); yield return Wait(.6f); Check("stands on the floor", loop.Rig.SmokeGrounded, loop.Rig.SmokeState); Snap("arrival");

            // Fists.
            yield return Bout("fists", "oddsock", 2, 30f); yield return Bout("fists", "binbelly", 1, 50f);
            // Everything that can be found, from a pedestal, by reaching for it.
            foreach (string what in new[] { "brolly", "pan", "cleaver", "axe", "hotsauce", "records", "theremin", "micdrop", "shirtgun", "gun:px4", "gun:m1014", "gun:katana", "gun:mp5", "gun:uzis", "gun:p90", "gun:vec", "gun:pump12" })
            {
                run.Items.Put(what, Ahead(2.4f), 0f, true); man.Fights = false; float t = 0f; while (!you.Tools.Has(what) && t < 12f) { t += PitTest.Dt; yield return null; } man.Fights = true;
                if (!Check("takes " + what, you.Tools.Has(what), F(t) + " s, bag " + Bag(you))) { run.Items.Clear(); continue; } yield return Wait(.35f); string held = you.Tools.Held == null ? "nothing" : you.Tools.Held.What; Check("holds " + what, held == what && (what[0] != 'g' || guns.HasWeapon && !you.Tools.InHand(0) && !you.Tools.InHand(1)), held + ", game gun " + guns.HasWeapon); Snap("holds-" + what.Replace(':', '-')); man.Prefer = what; yield return Bout(what, "binbelly", what == "gun:m1014" ? 1 : 2, 60f); /* the walker cannot put shells in one by one: seven must do */ man.Prefer = null; int shoots = 0; foreach (var c in you.Tools.Bag) if (PitTools.Shoots(c.What)) shoots++; Check("bag has room for two of each kind", shoots <= PitTools.Room && you.Tools.Bag.Count - shoots <= PitTools.Room, Bag(you)); run.Items.Clear();
            }
            // The wheel.
            var options = new List<UI.R23LoadoutOption>(); loop.PitWheel(options); int odd = 0; foreach (var c in you.Tools.Bag) if (!c.IsGun) odd++; Check("the wheel shows the odd things you carry and no fists", options.Count == odd, options.Count + " entries"); Check("back to fists", you.Tools.Pick("pit:fists") && you.Tools.Held == null && !guns.HasWeapon); foreach (var c in you.Tools.Bag) { Check("picks " + c.What, you.Tools.Pick("pit:" + c.What) && you.Tools.Held == c); }

            // A soda, tape.
            yield return For(() => !you.Down, 8f); guns.ApplyPlayerGain(100f, 0f); yield return Wait(.5f); you.SafeFor = 0f; you.Hurt(50f, you.Chest + Vector3.forward, PitPain.Bash, Vector3.zero); yield return Wait(.2f); float low = guns.Health; Check("a blow hurts", low < 60f && low > 40f, F(low)); run.Items.Put("soda", Ahead(1.6f), 0f, false); run.Items.Put("tape", Ahead(2.2f), 0f, false); yield return Wait(4f); Check("soda heals, tape protects", guns.Health > low + 20f && guns.Shield > 20f, F(guns.Health) + " + " + F(guns.Shield));
            you.Hurt(200f, you.Chest + Vector3.forward, PitPain.Bash, Vector3.zero); you.SafeFor = 0f; you.Hurt(60f, you.Chest, PitPain.Bash, Vector3.zero); you.SafeFor = 0f; you.Hurt(60f, you.Chest, PitPain.Bash, Vector3.zero); you.SafeFor = 0f; you.Hurt(60f, you.Chest, PitPain.Bash, Vector3.zero); Check("goes down", you.Down, F(guns.Health)); Snap("down"); int deaths = run.Script.Deaths; yield return For(() => run.Script.Deaths > deaths && !you.Down, 8f); Check("comes back at the checkpoint", !you.Down && run.Script.Deaths == deaths + 1 && guns.Health > 95f, F(guns.Health) + ", bag " + Bag(you)); Snap("again");

            // Held by a foe and pulled.
            var f = run.Spawn("binbelly", run.OnFloor(you.Feet + Vector3.forward * 5f), 180f, 0, 0); f.Rethink(Still()); man.Frozen = true; var from = you.Feet; var grip = new PitGrip { By = f, Pull = 4f, Near = 1.2f, Strength = 60f, Damage = 2f, Every = .5f, Most = 6f, Point = "mouth" }; you.SafeFor = 0f; run.Grab(you, grip); yield return Wait(1.6f); Check("a foe can pull you", (you.Feet - from).magnitude > 1.5f, F((you.Feet - from).magnitude) + " m"); man.Frozen = false; yield return For(() => you.Grip == null, 6f); Check("punching breaks it", you.Grip == null); run.ClearFoes();

            // Pause, restart, away.
            float clock = run.Clock; loop.UI.ToggleMenu(); yield return Wait(.5f); Check("the pause menu stops time", run.Clock - clock < .1f, F(run.Clock - clock, "0.00")); loop.StartPlaying(); yield return Wait(.3f); loop.RestartRound(); yield return Wait(.4f); Check("restart", Stage != null && !you.Down && run.Foes.Count == 0); Check("walker never stuck", man.Stuck == 0, man.Stuck + " times, walked " + F(man.Walked, "0") + " m");
            loop.ReturnToLobby(); yield return null; yield return null; yield return null; Check("home again", loop.Pit == null && loop.Lobby.Visible && !loop.Rig.JetLocked && !loop.Rig.GlideLocked && !loop.Rig.PitCarried); int after = FindObjectsByType<Transform>().Length, sources = 0; foreach (var a in FindObjectsByType<AudioSource>()) if (!a.name.StartsWith("Actor source hurt cue", StringComparison.Ordinal)) sources++; /* those the game makes at the first blow and keeps */ Check("nothing left behind", after <= things + 25 && sources <= before + 2, things + " to " + after + " objects, " + before + " to " + sources + " sound sources");
            if (sources > before + 2) { var count = new SortedDictionary<string, int>(StringComparer.Ordinal); foreach (var a in FindObjectsByType<AudioSource>()) { var p = a.transform; string way = p.name; while (p.parent != null && way.Length < 70) { p = p.parent; way = p.name + "/" + way; } int k; count.TryGetValue(way, out k); count[way] = k + 1; } foreach (var p in count) Debug.Log("PIT SOURCES " + p.Value + " " + p.Key); }
            string pit = ""; foreach (var t in FindObjectsByType<Transform>()) if (t.name.StartsWith("Pit ", StringComparison.Ordinal) && !t.name.StartsWith("Pit poster", StringComparison.Ordinal) /* hangs on the home wall */ || t.name.StartsWith("Tool ", StringComparison.Ordinal) || t.name.StartsWith("Foe ", StringComparison.Ordinal)) pit += t.name + " "; Check("no pit objects", pit.Length <= name.Length + 1, pit);
        }
        static IEnumerator Still() { while (true) yield return null; }
        static string Bag(PitSelf you) { string s = ""; foreach (var c in you.Tools.Bag) s += c.What + " "; return s.Trim(); }
        Vector3 Ahead(float far) { var you = Stage.You; var way = PitNav.Flat(PitStage.Home + new Vector3(0, 0, 2f) - you.Feet); if (way.magnitude < 1.5f) way = Vector3.forward; return Stage.Run.OnFloor(you.Feet + way.normalized * far + Vector3.up * .5f); }
        IEnumerator Bout(string arm, string foe, int n, float most)
        {
            var run = Stage.Run; var you = Stage.You; loop.Gameplay.ApplyPlayerGain(100f, 0f); int bullets = Stage.GunHits, hits = run.Hits, blocks = run.Blocks, bats = run.Bats; float dealt = 0f; Action<PitFoe, float, int> count = (f, a, by) => dealt += a; run.Damaged += count; for (int i = 0; i < n; i++) { Vector3 at; if (!run.Floor.Nav.Spot(you.Feet, 5f, 7.5f, 7 + i * 5 + shots, out at)) at = Ahead(5f); run.Spawn(foe, at, 180f, 0, 0); }
            float t = 0f; bool snapped = false; int first = run.Hits; while (run.Alive > 0 && t < most) { t += PitTest.Dt; if (!snapped && (run.Hits > first || t > 7f)) { snapped = true; Snap("fight-" + arm.Replace(':', '-') + "-" + foe); } if (you.Down) break; yield return null; } run.Damaged -= count; Check(arm + " beats " + n + " " + foe, run.Alive == 0, F(t) + " s, " + (run.Hits - hits) + " hits, " + F(dealt, "0") + " damage, health " + F(loop.Gameplay.Health, "0") + ", blocked " + (run.Blocks - blocks)+ ", batted " + (run.Bats - bats) + (arm.StartsWith("gun:", StringComparison.Ordinal) ? ", gun hits " + (Stage.GunHits - bullets) + ", loaded " + loop.Gameplay.Ammo + "/" + loop.Gameplay.Reserve : "") + (run.Alive > 0 ? ", " + man.Doing + ", ammo " + loop.Gameplay.Ammo + "/" + loop.Gameplay.Reserve : "")); if (you.Down) yield return For(() => !you.Down, 8f); run.ClearFoes(); run.Shots.Clear(); yield return Wait(.3f);
        }

        // ---------------------------------------------------------------- a floor

        IEnumerator Floor(Dictionary<string, string> o)
        {
            string s; string slug = o.TryGetValue("slug", out s) ? s : PitFloors.First; Func<string, float, float> num = (k, v) => o.TryGetValue(k, out s) ? float.Parse(s, CultureInfo.InvariantCulture) : v; int from = (int)num("from", 0), to = (int)num("to", 99); float every = num("every", 6f), most = num("most", 260f); var trip = new PitTrip { Slug = slug, Level = (int)num("level", 1), Beat = from }; if (o.TryGetValue("with", out s)) trip.Bag = new List<string>(s.Split(','));
            Floors.OnAir.Shove = (int)num("roof", 0); yield return Down(trip); if (Stage == null) yield break; var run = Stage.Run; if (trip.Bag != null) { yield return Wait(.5f); Say("    carries " + Bag(Stage.You)); Check("everything it brought is there", Stage.You.Tools.Bag.Count == Mathf.Min(4, trip.Bag.Count), Bag(Stage.You)); } if (o.TryGetValue("film", out s)) { film = Path.Combine(Out, "film"); Directory.CreateDirectory(film); }
            int at = -1; float began = 0f, taken = 0f, wall = Time.realtimeSinceStartup, nextShot = 0f; int deaths = 0, frames = 0; bool stuck = false; while (Stage != null && !run.Script.Done && run.Script.At <= to)
            {
                if (run.Script.At != at) { if (at >= 0) Say("    " + run.Script.Beats[at].Room + " " + run.Script.Beats[at].Name + ": " + F(run.Script.Seconds - began, "0") + " s, " + F(Stage.You.Taken - taken, "0") + " health, falls " + (run.Script.Deaths - deaths) + ", bag " + Bag(Stage.You)); at = run.Script.At; began = run.Script.Seconds; taken = Stage.You.Taken; deaths = run.Script.Deaths; nextShot = run.Script.Seconds + 1f; }
                if (run.Script.Seconds >= nextShot) { nextShot += every; Snap(run.Script.Beats[at].Room + "-" + run.Script.Beats[at].Name.Replace(' ', '_') + "-" + (int)run.Script.Seconds); } if (run.Script.Seconds - began > most || run.Script.Deaths - deaths > 6) { stuck = true; break; } frames++; yield return null;
            }
            film = null; if (stuck) { string left = ""; foreach (var f in run.Foes) if (!f.Dead) left += f.Kind + " hp " + F(f.Hp, "0") + " at " + (f.Pos - PitStage.Home).ToString("0.0") + " " + f.Mood + "; "; Say("    stuck in " + run.Script.Beats[at].Room + ": " + man.Doing + " at " + (Stage.You.Feet - PitStage.Home).ToString("0.0") + " bound " + run.Script.Bound + "; left " + left); } Check("floor " + slug + " played", !stuck, F(run.Script.Seconds / 60f) + " min, " + run.Script.Deaths + " falls, walker stuck " + man.Stuck + ", " + frames + " frames in " + F(Time.realtimeSinceStartup - wall, "0") + " s");
        }
    }

    public static partial class PitTest
    {
        /// <summary>Editor/Playable/PitPlayRun.cs starts it in the real scene.</summary>
        public static void Smoke(string jobs, string folder, Action<bool> done) { Directory.CreateDirectory(folder); var s = new GameObject("Smoke of the pit").AddComponent<PitSmoke>(); s.Out = folder; s.Jobs = jobs.Split(';'); s.Ended = done; }
    }
}
#endif
