#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.LowLevel;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.Speed.Pit;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.4.0: films THE PIT. The real crawl runs in the editor with a headset made of code (PitWalker), foes and rooms are the real ones, and a camera
    /// records it with the film machine of the 0.3.0 trailer (V030Trailer.cs: OpenFilm, CloseFilm, the 4K picture). The shots are data
    /// (tools/speed-trailer/pit/shots.py); tools/speed-trailer/pit/render.sh runs this.
    ///   -executeMethod Ashfall.Editor.Playable.V030Trailer.RunPit -trailerShots shots.json -trailerOut dir
    /// Never in a build. This file sets up and records; V040TrailerPitEye.cs is the camera; V040TrailerPitCrew.cs moves friends and reads the crawl
    /// (its classes are internal, so everything goes by name).
    /// </summary>
    public static partial class V030Trailer
    {
        [Serializable]
        sealed class PitShot
        {
            public string id = "", floor = "", me = "", walker = "fight", look = "", prefer = "", wait = "", hide = "", style = "", hands = "";
            public string[] bag = new string[0], cues = new string[0], friends = new string[0];
            public int beat = -1, level = 1, seed = 7, skip = 1;
            public float play = 0f, warm = 1f, most = 40f, seconds = 4f, slow = 1f; public bool heal = true, keep, hud, clad;
            // camera
            public string cam = "fp", who = "", track = "", ease = "smooth"; public float fov = 72f, fovTo = 0f, follow = 8f, turn = 4f, shake = .3f, tilt = 0f, roll = 0f; public bool size = true, solid = true; public float[] eye = new float[0], to = new float[0];
        }
        [Serializable] sealed class PitShotFile { public PitShot[] shots = new PitShot[0]; }
        const string PitKey = "Speed.V040TrailerPit";

        [InitializeOnLoadMethod] static void PitWatch() { EditorApplication.playModeStateChanged += PitChanged; }

        public static void RunPit()
        {
            EditorSceneManager.OpenScene(R23PlayableBuild.ScenePath); R23PlayableBuild.Xr().InitManagerOnStart = false;
            string output = R23PlayableBuild.Argument("-trailerOut"), file = R23PlayableBuild.Argument("-trailerShots"); if (string.IsNullOrEmpty(output) || string.IsNullOrEmpty(file)) throw new Exception("-trailerOut <dir> and -trailerShots <file> required");
            Directory.CreateDirectory(output); SessionState.SetString(PitKey, output); SessionState.SetString(PitKey + ".file", file); SessionState.SetBool(PitKey + ".pass", false); EditorApplication.isPlaying = true;
        }
        static void PitChanged(PlayModeStateChange state)
        {
            if (SessionState.GetString(PitKey, "") == "") return;
            if (state == PlayModeStateChange.EnteredPlayMode) { Integration.Playable.HandsWeapons.R26WeaponSkins.ForgetSaved(); folder = SessionState.GetString(PitKey, "."); work.Clear(); work.Push(PitDirect()); shot = null; pit = null; rolling = false; report.Length = 0; PitHook(true); }
            if (state == PlayModeStateChange.EnteredEditMode) { PitHook(false); CloseFilm(); SessionState.EraseString(PitKey); R23PlayableBuild.Xr().InitManagerOnStart = true; EditorApplication.Exit(SessionState.GetBool(PitKey + ".pass", false) ? 0 : 2); }
        }

        // ---- three steps in every frame: before the scripts (cues, hands), after the crawl has moved (camera, so that sparks turn to it), and at the end (the picture)
        struct PitEarly { } struct PitMiddle { } struct PitLate { }
        static void PitHook(bool on)
        {
            var root = PlayerLoop.GetCurrentPlayerLoop(); var phases = root.subSystemList;
            for (int i = 0; i < phases.Length; i++)
            {
                var list = new List<PlayerLoopSystem>(phases[i].subSystemList ?? new PlayerLoopSystem[0]); list.RemoveAll(x => x.type == typeof(PitEarly) || x.type == typeof(PitMiddle) || x.type == typeof(PitLate));
                if (on && phases[i].type == typeof(UnityEngine.PlayerLoop.Update)) list.Insert(0, new PlayerLoopSystem { type = typeof(PitEarly), updateDelegate = PitBefore });
                if (on && phases[i].type == typeof(UnityEngine.PlayerLoop.PreLateUpdate)) list.Insert(0, new PlayerLoopSystem { type = typeof(PitMiddle), updateDelegate = PitMoved });
                if (on && phases[i].type == typeof(UnityEngine.PlayerLoop.PostLateUpdate)) list.Add(new PlayerLoopSystem { type = typeof(PitLate), updateDelegate = PitAfter });
                phases[i].subSystemList = list.ToArray();
            }
            root.subSystemList = phases; PlayerLoop.SetPlayerLoop(root);
        }

        static PitShot pit; static float since; static int cueAt, cueRolled; static readonly List<string> cuesOnce = new List<string>(), cuesRolling = new List<string>();
        static void PitBefore()
        {
            try
            {
                if (Application.targetFrameRate > 0) Application.targetFrameRate = -1; if (QualitySettings.vSyncCount > 0) QualitySettings.vSyncCount = 0;
                if (pit != null && live) { PitCues(); PitHands(); }
                while (work.Count > 0) { var top = work.Peek(); if (!top.MoveNext()) { work.Pop(); continue; } if (top.Current is IEnumerator inner) { work.Push(inner); continue; } return; }
            }
            catch (Exception e) { Debug.LogException(e); Note("EXCEPTION " + e.Message); failed = true; work.Clear(); }
            PitDone();
        }
        static void PitMoved()
        {
            if (pit == null || !live) return;
            try { float dt = Time.deltaTime; PitFriends(dt); if (pit.cam != "fp") { PitEye(dt); Set(stageRun, "Eye", eye.transform.position); Set(stageRun, "Gaze", eye.transform.rotation); Call(Get(stageRun, "Floor"), "Cull", eye.transform.position); } }
            catch (Exception e) { Debug.LogException(e); Note("EXCEPTION " + e.Message); failed = true; work.Clear(); pit = null; }
        }
        static void PitAfter()
        {
            if (pit == null || !live) return;
            try { if (pit.cam == "fp") PitEye(Time.deltaTime); if (pit.hands == "palms" || pit.hands == "low") PitFists(); else FilmFingers(); FilmFriendsLate(Time.deltaTime); Mute(); PitTell(); if (rolling) { PitFilm(); clock += Time.deltaTime; } since += Time.deltaTime; Tick(true, Time.captureDeltaTime); }
            catch (Exception e) { Debug.LogException(e); Note("EXCEPTION " + e.Message); failed = true; work.Clear(); pit = null; }
        }
        /// <summary>Bare hands that fight are fists: the walker presses no trigger, so the game leaves the index finger out.</summary>
        static void PitFists()
        {
            if (pit.hands == "palms" || Array.Exists(pit.bag, b => b != "")) return; var gloves = Get(loop.Gameplay, "visuals"); if (gloves == null) return;
            for (int i = 0; i < 2; i++) Call(gloves, "PoseHand", i, "knife", true, true, 1f, 1f, .25f);
        }
        static void PitDone()
        {
            if (over) return; over = true; Tick(false, 0f); CloseFilm(); PitPace(0f);
            try { File.WriteAllText(Path.Combine(folder, "result.txt"), report.ToString()); } catch (Exception) { }
            SessionState.SetBool(PitKey + ".pass", !failed); shot = null; pit = null; EditorApplication.isPlaying = false;
        }
        /// <summary>Seconds of the crawl in one picture; 0: real time again.</summary>
        static void PitPace(float dt) { PitTest.Driving = dt > 0f; PitTest.Dt = Time.captureDeltaTime = dt; PitType("PitScore").GetField("Counted", Any).SetValue(null, dt > 0f); }

        // ---- the day's work
        static object stage, stageRun, you; static MonoBehaviour walker; static string pitWorn = "";
        static IEnumerator PitDirect()
        {
            over = failed = live = false; loop = null; stage = stageRun = you = null; pitWorn = ""; string root = Path.Combine(folder, "progress-root");
            if (Directory.Exists(root)) Directory.Delete(root, true); Directory.CreateDirectory(root); ProgressionRuntime.RootOverride = root; ProgressionRuntime.Reset(); SpeedComfort.Choose(false);
            var file = JsonUtility.FromJson<PitShotFile>(File.ReadAllText(SessionState.GetString(PitKey + ".file", ""))); double until = EditorApplication.timeSinceStartup + 240;
            while (EditorApplication.timeSinceStartup < until) { loop = UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>(); if (loop != null && (loop.Ready || loop.Failure != null)) break; yield return null; }
            if (loop == null || !loop.Ready) { Note("boot failed: " + (loop == null ? "no loop" : loop.Failure)); failed = true; yield break; }
            Note("booted on " + SystemInfo.graphicsDeviceName); ProgressionRuntime.Service.UnlockAll = true; loop.Gameplay.NotifyFocus(true); string where = "";
            walker = (MonoBehaviour)new GameObject("Trailer walker").AddComponent(PitType("PitWalker")); Set(walker, "Loop", loop); PitPace(1f / Fps); for (int i = 0; i < 5; i++) yield return null;
            foreach (var next in file.shots)
            {
                double began = EditorApplication.timeSinceStartup;
                if (next.style != "" && next.style != pitWorn && loop.Appearance != null) { pitWorn = next.style; if (stage != null) { PitLeave(); where = ""; } PitPace(0f); loop.Appearance.SelectStyle(pitWorn); double dressed = EditorApplication.timeSinceStartup + 2; while (EditorApplication.timeSinceStartup < dressed) yield return null; }
                if (next.floor != where || stage == null)
                {
                    where = next.floor; PitLeave(); PitPace(0f); for (int i = 0; i < 10; i++) yield return null; PitPace(1f / Fps); var trip = Activator.CreateInstance(PitType("PitTrip"), true); Set(trip, "Slug", next.floor); Set(trip, "Level", next.level); Set(trip, "Beat", Mathf.Max(0, next.beat)); Call(loop, "StartPit", trip);
                    until = EditorApplication.timeSinceStartup + 150; while ((bool)Get(loop, "PitLoading") && EditorApplication.timeSinceStartup < until) yield return null; yield return null; yield return null;
                    var gate = Get(loop, "Pit"); stage = gate == null ? null : Get(gate, "Stage"); if (stage == null || !(bool)Get(stage, "Entered")) { Note(next.id + " NOT FILMED: " + next.floor + " did not open"); failed = true; stage = null; where = ""; continue; }
                    stageRun = Get(stage, "Run"); you = Get(stage, "You"); PitListen(); Set(stage, "FiveWith", (Func<List<Integration.Playable.Networking.R24LanRemoteAvatar>>)FilmMates); Note(next.floor + " opened after " + (EditorApplication.timeSinceStartup - began).ToString("0") + " s");
                }
                yield return PitTake(next); Note(next.id + " " + frames + " frames in " + (EditorApplication.timeSinceStartup - began).ToString("0") + " s" + (taken ? "" : " NOT TAKEN"));
            }
            PitLeave();
        }
        static void PitLeave() { PitFriendsGone(); if (stage != null || Get(loop, "Pit") != null) loop.ReturnToLobby(); stage = stageRun = you = null; }

        static bool taken;
        static IEnumerator PitTake(PitShot next)
        {
            taken = false; frames = frame = 0; clock = 0f; since = 0f; UnityEngine.Random.InitState(next.seed); PitPace(1f / Fps); var script = Get(stageRun, "Script"); var tools = Get(you, "Tools"); Set(walker, "Frozen", true); Set(walker, "Fights", false); Set(walker, "Go", null); PitFriendsGone();
            Set(stageRun, "Level", ((Array)PitType("PitLevel").GetField("All", Any).GetValue(null)).GetValue(next.level));
            if (!next.keep) { Call(tools, "Clear"); Call(you, "Save"); PitFriendsCome(next.friends); Call(script, "Begin", Mathf.Max(0, next.beat)); foreach (string what in next.bag) if (!(bool)Call(tools, "Take", what, null)) Call(tools, "Owe", what); }
            if (!next.keep && next.play == 0f) { Call(script, "Hold"); Call(stageRun, "ClearFoes"); }
            shot = new Shot { id = next.id, skip = next.skip, seconds = next.seconds, hide = next.hide, hud = next.hud, cam = next.cam, fov = next.fov, ease = next.ease }; pit = next; cueAt = cueRolled = 0; pitMoves.Clear(); reachTo = 0f; cuesOnce.Clear(); cuesRolling.Clear(); foreach (string c in next.cues) (c[0] == 'r' ? cuesRolling : cuesOnce).Add(c[0] == 'r' ? c.Substring(1) : c);
            if (next.me != "") { float yaw; var at = Spot(next.me, out yaw); Call(you, "Place", at, yaw); } PitEyeBegins(); PitWalks(next.walker); Set(walker, "Prefer", next.prefer == "" ? null : next.prefer); aside = Vector3.zero; heard.Clear(); FilmBodyOn(true); live = true; Tick(true, Time.captureDeltaTime); yield return null; bool held = next.play == 0f || next.keep;
            while (live && (since < next.warm || !PitReady(next.wait))) { if (!held && next.play > 0f && since > next.play) { held = true; Call(script, "Hold"); } if (since > next.warm + next.most) { Note(next.id + " waited in vain for " + next.wait + ": " + PitWho()); break; } if ((int)(since * 60f) % 120 == 0) Debug.Log("TRAILER wait " + since.ToString("0.0") + " " + PitWho()); yield return null; }
            if (live) { taken = true; /* waited in vain: the picture may still be good, and result.txt says so */ float dt = Mathf.Clamp(next.slow, .05f, 1f) / Fps; PitPace(dt); int count = Mathf.RoundToInt(next.seconds * Fps); OpenFilm(shot, count); clock = 0f; heard.Clear(); rolling = true; while (rolling && pit != null && frame < count) yield return null; }
            rolling = false; live = false; FilmBodyOn(false); Tick(false, 0f); CloseFilm(); shot = null; pit = null; PitPace(1f / Fps); yield return null;
        }

        /// <summary>hide = "matte:a,b;c,d": of what c and d do not hide, only what a or b names is drawn, once on white and once on black, so that it can be cut out exactly (matte.py) and stand on the end card.</summary>
        static void OnlyThese(string[] keep)
        {
            foreach (var r in UnityEngine.Object.FindObjectsByType<Renderer>()) { bool mine = false; for (var t = r.transform; t != null && !mine; t = t.parent) foreach (string n in keep) if (t.name.IndexOf(n, StringComparison.OrdinalIgnoreCase) >= 0) { mine = true; break; } if (!mine) Dim(r); }
            foreach (var t in UnityEngine.Object.FindObjectsByType<Terrain>()) t.drawTreesAndFoliage = false;
        }

        /// <summary>The picture: V030Trailer.Film without the parts that ask a race or a map.</summary>
        static void PitFilm()
        {
            if (film == null) return; if (shot.skip > 1 && frame % shot.skip != 0) { frame++; return; }
            if (big == null) { big = new RenderTexture(Width * Over, Height * Over, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4, name = "Trailer 4K" }; big.Create(); small = new RenderTexture(Width, Height, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { name = "Trailer" }; small.Create(); copy = new Texture2D(Width, Height, TextureFormat.RGB24, false); raw = new byte[Width * Height * 3]; }
            string hide = shot.hide; bool matte = hide.StartsWith("matte:", StringComparison.Ordinal); if (matte) shot.hide = hide.Contains(";") ? hide.Substring(hide.IndexOf(';') + 1) : ""; Darken(); shot.hide = hide; if (matte) OnlyThese(hide.Substring(6).Split(';')[0].Split(',')); var was = RenderTexture.active; var ground = eye.clearFlags; var paper = eye.backgroundColor;
            try
            {
                if (beforeRender == null) beforeRender = typeof(Application).Assembly.GetType("UnityEngine.BeforeRenderHelper")?.GetMethod("Invoke", Any); beforeRender?.Invoke(null, null);
                eye.targetTexture = big; if (matte) { eye.clearFlags = CameraClearFlags.SolidColor; eye.backgroundColor = Color.white; eye.Render(); Graphics.Blit(big, small); RenderTexture.active = small; copy.ReadPixels(new Rect(0, 0, Width, Height), 0, 0, false); copy.GetRawTextureData<byte>().CopyTo(raw); film.StandardInput.BaseStream.Write(raw, 0, raw.Length); eye.backgroundColor = Color.black; } eye.Render(); if (frame == 0) { Words(); Close(); } Graphics.Blit(big, small); RenderTexture.active = small; copy.ReadPixels(new Rect(0, 0, Width, Height), 0, 0, false);
                copy.GetRawTextureData<byte>().CopyTo(raw); film.StandardInput.BaseStream.Write(raw, 0, raw.Length);
            }
            finally { eye.clearFlags = ground; eye.backgroundColor = paper; RenderTexture.active = was; eye.targetTexture = null; foreach (var r in dark) if (r != null) r.forceRenderingOff = false; dark.Clear(); }
            if (frame % 6 == 0 || shot.skip > 1) told.WriteLine(PitState()); frames++; frame++;
        }
    }
}
#endif
