#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Ashfall.Integration.Playable.Networking;
using UnityEngine.LowLevel;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.3.0: films the trailer. The real game runs in the editor with XR off and a fixed time step, a body is driven through it, and a
    /// camera records it: every frame is rendered at twice the size with 4x MSAA, halved, and piped straight into ffmpeg, so no frame is
    /// ever dropped or kept on disk. The shots are data (tools/speed-trailer/shots.py); tools/speed-trailer/render.sh runs this.
    ///   -executeMethod Ashfall.Editor.Playable.V030Trailer.Run -trailerShots shots.json -trailerOut dir
    /// Never in a build. The parts: this file boots, sets a place up and records; .Body.cs moves the player; .Eye.cs moves the camera.
    /// </summary>
    [InitializeOnLoad]
    public static partial class V030Trailer
    {
        /// <summary>One take. Every field is in shots.py with its default; the file that arrives here has all of them.</summary>
        [Serializable]
        sealed class Shot
        {
            public string id = "", place = "home", preset = "team_respawn", loud = "", weapon = "", style = "", events = "", hide = "";
            public int glider = -1, seed = 7, volume = 1, sub = 1, skip = 1, who = -1, level = 0;
            public float warm = 2f, seconds = 3f;
            public bool fresh, hud, heal = true;
            // race
            public float s = -1f, cruise = 46f; public float[] rivals = new float[0]; public bool toys = true;
            // body
            public string body = "stand", aim = "way"; public float[] path = new float[0]; public float speed = 45f, lead = .5f; public bool fire, glide = true, jet; public float burst = .5f, rest = .4f, stick; public float[] hands = new float[0];
            // camera
            public string cam = "fp", space = "world", track = "", ease = "smooth"; public float fov = 66f, fovTo = 0f, roll = 1f, shake = 0f, follow = 8f, ahead = 0f, tilt = 0f; public float[] eye = new float[0], to = new float[0];
        }
        [Serializable] sealed class ShotFile { public Shot[] shots = new Shot[0]; }

        const string Key = "Speed.V030Trailer";
        const BindingFlags Any = BindingFlags.Instance | BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public;
        const int Width = 1920, Height = 1080, Over = 2, Fps = 60;

        static V030Trailer() { EditorApplication.playModeStateChanged += Changed; }

        public static void Run()
        {
            EditorSceneManager.OpenScene(R23PlayableBuild.ScenePath);
            R23PlayableBuild.Xr().InitManagerOnStart = false;
            string output = R23PlayableBuild.Argument("-trailerOut"), file = R23PlayableBuild.Argument("-trailerShots");
            if (string.IsNullOrEmpty(output) || string.IsNullOrEmpty(file)) throw new Exception("-trailerOut <dir> and -trailerShots <file> required");
            Directory.CreateDirectory(output);
            SessionState.SetString(Key, output); SessionState.SetString(Key + ".file", file); SessionState.SetBool(Key + ".pass", false);
            EditorApplication.isPlaying = true;
        }

        static void Changed(PlayModeStateChange state)
        {
            if (SessionState.GetString(Key, "") == "") return;
            if (state == PlayModeStateChange.EnteredPlayMode)
            {
                folder = SessionState.GetString(Key, "."); work.Clear(); work.Push(Direct()); shot = null; rolling = false; report.Length = 0; Hook(true);
            }
            if (state == PlayModeStateChange.EnteredEditMode)
            {
                Hook(false); CloseFilm(); SessionState.EraseString(Key); R23PlayableBuild.Xr().InitManagerOnStart = true;
                EditorApplication.Exit(SessionState.GetBool(Key + ".pass", false) ? 0 : 2);
            }
        }

        // ---- two steps in every frame of the game: before its scripts (events, body), and after them (the picture)
        struct Early { } struct Late { }
        static void Hook(bool on)
        {
            var root = PlayerLoop.GetCurrentPlayerLoop(); var phases = root.subSystemList;
            for (int i = 0; i < phases.Length; i++)
            {
                var list = new List<PlayerLoopSystem>(phases[i].subSystemList ?? new PlayerLoopSystem[0]); list.RemoveAll(x => x.type == typeof(Early) || x.type == typeof(Late));
                if (on && phases[i].type == typeof(UnityEngine.PlayerLoop.Update)) list.Insert(0, new PlayerLoopSystem { type = typeof(Early), updateDelegate = Before });
                if (on && phases[i].type == typeof(UnityEngine.PlayerLoop.PostLateUpdate)) list.Add(new PlayerLoopSystem { type = typeof(Late), updateDelegate = After });
                phases[i].subSystemList = list.ToArray();
            }
            root.subSystemList = phases; PlayerLoop.SetPlayerLoop(root);
        }

        static string folder; static R23PlayableLoop loop; static Shot shot; static bool rolling, failed; static float clock; static int frame, frames;
        static readonly Stack<IEnumerator> work = new Stack<IEnumerator>();
        static readonly StringBuilder report = new StringBuilder();
        static void Note(string line) { report.AppendLine(line); Debug.Log("TRAILER " + line); }

        static void Before()
        {
            try
            {
                if (Application.targetFrameRate > 0) Application.targetFrameRate = -1; if (QualitySettings.vSyncCount > 0) QualitySettings.vSyncCount = 0;
                if (shot != null && live) { RunEvents(); MoveBody(Time.deltaTime); Guide(Time.deltaTime); }
                while (work.Count > 0)
                {
                    var top = work.Peek(); if (!top.MoveNext()) { work.Pop(); continue; }
                    if (top.Current is IEnumerator inner) { work.Push(inner); continue; }
                    return;
                }
            }
            catch (Exception e) { Debug.LogException(e); Note("EXCEPTION " + e.Message); failed = true; work.Clear(); }
            Done();
        }
        static void After()
        {
            if (shot == null || !live) return;
            try { MoveEye(Time.deltaTime); if (!loop.Lobby.Visible) FilmFingers(); Mute(); if (rolling) Film(); clock += Time.deltaTime; Tick(true, Time.captureDeltaTime); }
            catch (Exception e) { Debug.LogException(e); Note("EXCEPTION " + e.Message); failed = true; work.Clear(); shot = null; }
        }
        // Races, bullets and vehicles step on real time, which captureDeltaTime does not touch: tools/speed-trailer/clock.c gives this thread a
        // clock that moves one film frame per frame.
        [System.Runtime.InteropServices.DllImport("libdl.so.2")] static extern IntPtr dlsym(IntPtr from, string name);
        delegate int ClockCall(int on, double seconds); static ClockCall filmClock; static bool clockAsked;
        static void Tick(bool on, float seconds)
        {
            if (!clockAsked) { clockAsked = true; try { IntPtr f = dlsym(IntPtr.Zero, "trailer_clock"); if (f != IntPtr.Zero) filmClock = System.Runtime.InteropServices.Marshal.GetDelegateForFunctionPointer<ClockCall>(f); } catch (Exception e) { Note("film clock: " + e.Message); } if (filmClock == null) { Note("NO FILM CLOCK: races and bullets run on real time"); failed = true; } }
            filmClock?.Invoke(on ? 1 : 0, seconds);
        }
        static bool over;
        static void Done()
        {
            if (over) return; over = true; Tick(false, 0f); CloseFilm(); Time.captureDeltaTime = 0f;
            try { File.WriteAllText(Path.Combine(folder, "result.txt"), report.ToString()); } catch (Exception) { }
            SessionState.SetBool(Key + ".pass", !failed); shot = null; EditorApplication.isPlaying = false;
        }

        // ---- the day's work
        static bool live; static string worn = "";
        static IEnumerator Direct()
        {
            over = failed = live = false; refused = 0; loop = null; worn = ""; string root = Path.Combine(folder, "progress-root");
            if (Directory.Exists(root)) Directory.Delete(root, true); Directory.CreateDirectory(root); ProgressionRuntime.RootOverride = root; ProgressionRuntime.Reset(); SpeedComfort.Choose(false); SkyjackTest.LoadCourses();
            var file = JsonUtility.FromJson<ShotFile>(File.ReadAllText(SessionState.GetString(Key + ".file", "")));
            double until = EditorApplication.timeSinceStartup + 240;
            while (EditorApplication.timeSinceStartup < until) { loop = UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>(); if (loop != null && (loop.Ready || loop.Failure != null)) break; yield return null; }
            if (loop == null || !loop.Ready) { Note("boot failed: " + (loop == null ? "no loop" : loop.Failure)); failed = true; yield break; }
            Note("booted on " + SystemInfo.graphicsDeviceName + ", audio " + AudioSettings.outputSampleRate + " Hz " + AudioSettings.speakerMode);
            ProgressionRuntime.Service.UnlockAll = true; loop.Gameplay.NotifyFocus(true); string where = "";
            Integration.Playable.HandsWeapons.R26WeaponSkins.ForgetSaved(); // the guns wear what the game gives them, as in the campaign shots, not what this computer last chose
            foreach (var next in file.shots)
            {
                double began = EditorApplication.timeSinceStartup; string want = next.place + "|" + next.preset + "|" + next.loud + "|" + next.seed + "|" + next.volume;
                if (next.level > 0) { ProgressionRuntime.Service.UnlockAll = false; ProgressionRuntime.Service.Profile.Xp = ProgressionRuntime.Service.Catalog.TotalFor(next.level) + 40; ProgressionRuntime.Service.CatchUp(); }
                if (next.glider >= 0) SpeedGliders.TestEquip(next.glider); if (next.style != "" && next.style != worn && loop.Appearance != null) { worn = next.style; loop.Appearance.SelectStyle(worn); Time.captureDeltaTime = 0f; double dressed = EditorApplication.timeSinceStartup + 1.5; while (EditorApplication.timeSinceStartup < dressed) yield return null; } if (next.weapon != "") { bool axe = next.weapon == "axe"; SpeedStartingLoadout.SetSidearm(axe ? "axe" : SpeedStartingLoadout.DefaultSidearm); if (!axe) SpeedStartingLoadout.SetPrimary(next.weapon); } /* the races fly with the blade of the kit: without one it is the katana */
                if (next.fresh || want != where) { where = want; placed = false; yield return SetUp(next); if (!placed) { Note(next.id + " NOT FILMED: could not set up " + next.place); failed = true; where = ""; if (++refused >= 2) { Note("two places would not start: stopping, others wait for this computer"); yield break; } continue; } }
                yield return Take(next);
                Note(next.id + " " + frames + " frames in " + (EditorApplication.timeSinceStartup - began).ToString("0") + " s");
            }
        }

        static bool placed; static int refused;
        static IEnumerator SetUp(Shot next)
        {
            Time.captureDeltaTime = 0f; string kind = next.place, what = ""; int cut = kind.IndexOf(':'); if (cut > 0) { what = kind.Substring(cut + 1); kind = kind.Substring(0, cut); }
            if (loop.Heist != null || loop.MatchActive || !loop.Lobby.Visible) { loop.ReturnToLobby(); for (int i = 0; i < 6; i++) yield return null; }
            double until = EditorApplication.timeSinceStartup + 80;
            if (kind == "home") { placed = loop.Lobby.Visible; for (int i = 0; i < 30; i++) yield return null; yield break; }
            if (kind == "race")
            {
                SkyjackTest.Toys(next.toys); SkyjackTest.Start(loop, what); while (loop.Heist == null && EditorApplication.timeSinceStartup < until) yield return null;
                for (int i = 0; i < 12 && loop.Heist != null; i++) yield return null; placed = loop.Heist != null; yield break;
            }
            string map = what.Contains(":") ? what : "forge:" + what;
            if (kind == "gig") { int at = what.IndexOf('@'); string gig = at < 0 ? what : what.Substring(0, at); map = at < 0 ? "" : "forge:" + what.Substring(at + 1); SpeedGigTest.Start(loop, gig, map); while (!(loop.MatchActive && loop.Ready && SpeedGigTest.Running) && EditorApplication.timeSinceStartup < until) yield return null; }
            else
            {
                if (kind == "night") SpeedNightTest.Prepare(next.seed, next.volume);
                var rules = R24PlayableMatchRules.ForPreset(kind == "night" ? "waves" : next.preset, map); if (next.loud != "") rules = rules.With("loud", next.loud);
                var ask = typeof(R23PlayableLoop).GetMethod("RequestLocalMatch", Any); double again = 0;
                while (!(loop.MatchActive && loop.Ready && loop.Map != null && loop.Map.MapId == map) && loop.Failure == null && EditorApplication.timeSinceStartup < until)
                {   // the lobby may still be loading a map of its own, and drops a request that comes meanwhile: ask until it is taken
                    if (loop.Ready && !loop.MatchActive && EditorApplication.timeSinceStartup > again && !(bool)Get(loop, "switchingMap")) { again = EditorApplication.timeSinceStartup + 12; ask.Invoke(loop, new object[] { rules }); }
                    yield return null;
                }
            }
            if (!loop.MatchActive) yield break; loop.StartPlaying(); for (int i = 0; i < 20; i++) yield return null;
            Note("on " + loop.Map.MapId + " bounds " + loop.Map.Bounds.min.ToString("F0") + " to " + loop.Map.Bounds.max.ToString("F0")); placed = true;
        }

        static IEnumerator Take(Shot next)
        {
            shot = next; frames = 0; frame = 0; clock = -next.warm; UnityEngine.Random.InitState(next.seed); Time.captureDeltaTime = 1f / Fps; BeginBody(); BeginEye(); GuideBegin(); ReadEvents(); live = true; Tick(true, 1f / Fps); yield return null;
            if (loop.Heist != null && next.s >= 0f)
            {
                double until = EditorApplication.timeSinceStartup + 60; while (loop.Heist != null && !loop.Heist.Racing && EditorApplication.timeSinceStartup < until) { clock = -next.warm; yield return null; }
                JumpAlong(next); clock = -next.warm;
            }
            else if (loop.Heist != null) while (live && RaceClock() < next.s) { clock = RaceClock() - next.s; yield return null; } // the start: the film rolls so many seconds before the green light
            while (clock < -.5f / Fps && live) yield return null;
            int count = Mathf.RoundToInt(next.seconds * Fps); Time.captureDeltaTime = 1f / (Fps * Mathf.Max(1, next.sub)); yield return null;
            OpenFilm(next, count); rolling = true; while (rolling && frame < count * Mathf.Max(1, next.sub)) yield return null;
            rolling = false; live = false; Tick(false, 0f); CloseFilm(); shot = null; Time.captureDeltaTime = 0f; yield return null;
        }

        // ---- the film: 4K with 4x MSAA, halved, into ffmpeg
        static Camera eye; static RenderTexture big, small; static Texture2D copy; static byte[] raw; static System.Diagnostics.Process film; static StreamWriter told; static MethodInfo present, beforeRender;
        static readonly List<Renderer> dark = new List<Renderer>(256);
        static void OpenFilm(Shot next, int count)
        {
            frames = 0; frame = 0; string clip = Path.Combine(folder, next.id + ".mp4"); if (File.Exists(clip)) File.Delete(clip);
            string mix = next.sub > 1 ? "tmix=frames=" + Mathf.Max(1, next.sub / 2) + ",select='not(mod(n+1\\," + next.sub + "))'," : "";
            var info = new System.Diagnostics.ProcessStartInfo("/usr/bin/ffmpeg", "-y -hide_banner -loglevel error -f rawvideo -pix_fmt rgb24 -s " + Width + "x" + Height + " -r " + Fps * Mathf.Max(1, next.sub) + " -i - -vf \"" + mix + "vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv444p\" -r " + Fps + " -c:v libx264 -preset veryfast -crf 11 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart \"" + clip + "\"")
            { UseShellExecute = false, RedirectStandardInput = true, RedirectStandardError = false, CreateNoWindow = true };
            info.EnvironmentVariables.Remove("LD_LIBRARY_PATH"); film = System.Diagnostics.Process.Start(info); told = new StreamWriter(Path.Combine(folder, next.id + ".log.txt")) { AutoFlush = false };
            told.WriteLine("delta " + Time.deltaTime.ToString("0.00000") + " unscaled " + Time.unscaledDeltaTime.ToString("0.00000"));
        }
        static void CloseFilm()
        {
            if (told != null) { told.Dispose(); told = null; }
            if (film == null) return; try { film.StandardInput.BaseStream.Flush(); film.StandardInput.Close(); if (!film.WaitForExit(120000)) film.Kill(); else if (film.ExitCode != 0) { Note("ffmpeg exit " + film.ExitCode); failed = true; } } catch (Exception e) { Note("ffmpeg: " + e.Message); failed = true; }
            film.Dispose(); film = null;
        }
        static Vector3 headWas;
        static void Film()
        {
            if (film == null) return; if (shot.skip > 1 && frame % shot.skip != 0) { headWas = loop.Rig.Head.transform.position; frame++; return; }
            if (big == null) { big = new RenderTexture(Width * Over, Height * Over, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4, name = "Trailer 4K" }; big.Create(); small = new RenderTexture(Width, Height, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { name = "Trailer" }; small.Create(); copy = new Texture2D(Width, Height, TextureFormat.RGB24, false); raw = new byte[Width * Height * 3]; }
            Darken(); var was = RenderTexture.active; var rig = loop.Rig; Vector3 now = rig.Head.transform.position, lag = shot.cam == "chase" && shot.weapon == "blade" && frame > 0 ? now - headWas : Vector3.zero; headWas = now; Vector3 r0 = rig.Right.position, l0 = rig.Left.position;
            try
            {
                rig.Right.position = r0 - lag; rig.Left.position = l0 - lag; // your body is drawn where you were a picture ago: seen from outside, the hands and the sword belong there too
                if (beforeRender == null) beforeRender = typeof(Application).Assembly.GetType("UnityEngine.BeforeRenderHelper")?.GetMethod("Invoke", Any); beforeRender?.Invoke(null, null);
                Present(eye.transform.position); eye.targetTexture = big; eye.Render(); if (frame == 0) { Words(); if (shot.cam == "fp") Close(); } Graphics.Blit(big, small); RenderTexture.active = small; copy.ReadPixels(new Rect(0, 0, Width, Height), 0, 0, false);
                copy.GetRawTextureData<byte>().CopyTo(raw); film.StandardInput.BaseStream.Write(raw, 0, raw.Length);
            }
            finally { if (lag != Vector3.zero && frame % 60 == 1) { var h = rig.Head.transform; string g = ""; foreach (var r in rig.Right.GetComponentsInChildren<Renderer>()) if (r.name == "0" || r.name.EndsWith("/0", StringComparison.Ordinal) || r.name.StartsWith("Body", StringComparison.Ordinal)) g += " " + r.transform.parent.name + "/" + r.name + h.InverseTransformPoint(r.bounds.center + lag).ToString("F2"); told.WriteLine("hand " + h.InverseTransformPoint(r0).ToString("F2") + " lag " + h.InverseTransformVector(lag).ToString("F2") + g); }
                rig.Right.position = r0; rig.Left.position = l0; RenderTexture.active = was; eye.targetTexture = null; foreach (var r in dark) if (r != null) r.forceRenderingOff = false; dark.Clear(); }
            if (frame % 6 == 0 || shot.skip > 1) told.WriteLine(State()); if (frame % Mathf.Max(1, shot.sub) == 0) frames++; frame++;
           
        }
        /// <summary>Big maps show their small pieces by distance to the eye: the eye is the camera here.</summary>
        static void Present(Vector3 at)
        {
            if (loop.Heist != null) { SkyjackTest.PresentFor(at); return; } if (loop.Map == null || loop.Lobby.Visible) return;
            if (present == null) present = loop.Map.GetType().GetMethod("ForgePresentFor", Any); present?.Invoke(loop.Map, new object[] { at });
        }
        /// <summary>The band under your eyes and the wall panels belong to the player, not to the film.</summary>
        static void Darken()
        {
            dark.Clear(); if (!shot.hud && loop.UI != null)
            {
                foreach (var r in loop.UI.GetComponentsInChildren<Renderer>()) Dim(r); if (loop.UI.HudBand != null) foreach (var r in loop.UI.HudBand.GetComponentsInChildren<Renderer>()) Dim(r);
            }
            string gone = shot.hide + ",ammo panel,feedback ammo" + (shot.hud ? "" : ",SPEED Flight HUD,V020 build emitter,Racer tag,Remote name"); if (gone.Trim(',') == "") return; var names = gone.Split(new[] { ',' }, StringSplitOptions.RemoveEmptyEntries);
            foreach (var r in UnityEngine.Object.FindObjectsByType<Renderer>()) { bool hit = false, friend = FriendsOwn(r); for (var t = r.transform; t != null && !hit; t = t.parent) foreach (string n in names) if (t.name.IndexOf(n, StringComparison.OrdinalIgnoreCase) >= 0 && (!friend || n.StartsWith("Remote", StringComparison.Ordinal) || n.StartsWith("Racer", StringComparison.Ordinal))) { hit = true; break; } if (hit) Dim(r); }
        }
        static void Dim(Renderer r) { if (r.forceRenderingOff) return; r.forceRenderingOff = true; dark.Add(r); }
        /// <summary>Which words are in the world, so that stray labels can be found and hidden.</summary>
        static void Words()
        {
            foreach (var t in UnityEngine.Object.FindObjectsByType<TMPro.TextMeshPro>())
            {
                var r = t.GetComponent<Renderer>(); if (r == null || !r.enabled || dark.Contains(r) || string.IsNullOrEmpty(t.text)) continue; Vector3 v = eye.WorldToViewportPoint(t.transform.position); if (v.z < 0f || v.x < -.1f || v.x > 1.1f || v.y < -.1f || v.y > 1.1f) continue;
                string path = t.name; if (path.StartsWith("Racer tag")) continue; for (var p = t.transform.parent; p != null; p = p.parent) path = p.name + "/" + path; told.WriteLine("words \"" + t.text.Replace("\n", " ") + "\" at " + v.ToString("F2") + " " + path);
            }
        }

        /// <summary>What hangs right in front of the lens, by name.</summary>
        static void Close()
        {
            foreach (var r in UnityEngine.Object.FindObjectsByType<Renderer>())
            {
                if (!r.enabled || dark.Contains(r) || r is ParticleSystemRenderer || (eye.cullingMask & 1 << r.gameObject.layer) == 0) continue; Vector3 v = eye.WorldToViewportPoint(r.bounds.center); if (v.z < 0f || v.z > 3f || r.bounds.size.magnitude > 3f || v.x < 0f || v.x > 1f || v.y < 0f || v.y > 1f) continue;
                string path = r.name; for (var p = r.transform.parent; p != null && path.Length < 160; p = p.parent) path = p.name + "/" + path; told.WriteLine("close " + v.ToString("F2") + " size " + r.bounds.size.magnitude.ToString("0.00") + " " + path);
            }
        }

        // Nothing of the game is heard: Unity's mixer stands still without a sound device, so the effects are laid under the cut by mix.py.
        static void Mute() { if (loop.Soundscape != null) loop.Soundscape.SetVolumes(0f, 0f); if (loop.Voices != null) loop.Voices.MasterVolume = 0f; }

        static readonly CultureInfo C = CultureInfo.InvariantCulture;
        static Vector3 V(float[] a, int i) { return new Vector3(a[i * 3], a[i * 3 + 1], a[i * 3 + 2]); }
        static object Get(object of, string name)
        {
            for (var t = of.GetType(); t != null; t = t.BaseType) { var f = t.GetField(name, Any) ?? t.GetField("<" + name + ">k__BackingField", Any); if (f != null) return f.GetValue(of); var p = t.GetProperty(name, Any); if (p != null) return p.GetValue(of); }
            throw new MissingFieldException(of.GetType().Name, name);
        }
        static void Set(object of, string name, object value)
        {
            for (var t = of.GetType(); t != null; t = t.BaseType) { var f = t.GetField("<" + name + ">k__BackingField", Any) ?? t.GetField(name, Any); if (f != null) { f.SetValue(of, value); return; } }
            throw new MissingFieldException(of.GetType().Name, name);
        }
    }
}
#endif
