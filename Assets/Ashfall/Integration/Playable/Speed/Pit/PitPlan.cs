#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Ashfall.Integration.Playable.UI.Zine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// 0.5.1: the plan of one storey of a room, printed from the floor's own geometry the first time the map is opened there: everything above the head is cut off, the rest seen
    /// from above in five steps of toner, a thick line where the walls are, a thin one along every ledge, and what lies a storey lower in shade. Nothing is drawn by hand, so the
    /// plan cannot disagree with the room.
    /// </summary>
    internal sealed class PitPlan
    {
        internal const float Cut = 1.7f, Storey = 1.9f; const int Long = 512;
        internal string Slug; internal int Room; internal float Y; internal Rect Area; internal Texture2D Print; internal float Milliseconds; internal bool Whole; /* the room fits on the sheet */ internal float At, Sea = -999f; /* how high the water stands, -999: dry */

        /// <summary>Which part of the room belongs on the sheet: all of it with a rim of what is next door, or, where it is too long for that, the part around a point.</summary>
        internal static Rect Window(PitFloor floor, int room, Vector3 at, out bool whole)
        {
            const float Most = 58f, Least = 15f; var boxes = floor.Rooms[room].Boxes; var all = boxes[0]; foreach (var b in boxes) all.Encapsulate(b); float w = all.size.x, d = all.size.z, rim = Mathf.Clamp(Mathf.Max(w, d) * .1f, 2f, 5f); w += rim * 2f; d += rim * 2f; whole = Mathf.Max(w, d) <= Most;
            float wide = Mathf.Clamp(w, Least, Most), deep = Mathf.Clamp(d, Least, Most); wide = Mathf.Max(wide, deep * .72f); deep = Mathf.Max(deep, wide * .62f);
            float x = all.center.x, z = all.center.z; if (wide < w) x = Mathf.Clamp(at.x, all.min.x - rim + wide * .5f, all.max.x + rim - wide * .5f); if (deep < d) z = Mathf.Clamp(at.z, all.min.z - rim + deep * .5f, all.max.z + rim - deep * .5f); return new Rect(x - wide * .5f, z - deep * .5f, wide, deep);
        }
        /// <summary>Does this plan still do for somebody who stands here?</summary>
        internal bool Fits(string slug, int room, Vector3 feet) { if (slug != Slug || room != Room || Mathf.Abs(feet.y - Y) > Storey) return false; if (Whole) return true; float x = (feet.x - Area.center.x) / Area.width, z = (feet.z - Area.center.y) / Area.height; return Mathf.Abs(x) < .34f && Mathf.Abs(z) < .34f; }

        static readonly int DarkId = Shader.PropertyToID("_PitDark"); static readonly Color32 Key = new Color32(255, 0, 255, 255);

        internal static PitPlan Make(PitStage stage, int room, float y, Vector3 at)
        {
            float began = Time.realtimeSinceStartup; var floor = stage.Run.Floor; var p = new PitPlan { Slug = floor.Slug, Room = room, Y = y }; p.Area = Window(floor, room, at, out p.Whole); p.Sea = SeaOf(stage.Run); var a = p.Area; int w = a.width >= a.height ? Long : Mathf.RoundToInt(Long * a.width / a.height), h = a.width >= a.height ? Mathf.RoundToInt(Long * a.height / a.width) : Long;
            RenderTexture target = null; GameObject go = null; var off = new List<Renderer>(256); var on = new List<Renderer>(64); float dark = Shader.GetGlobalFloat(DarkId); bool fog = RenderSettings.fog;
            try
            {
                // Only this room and what is next to it, without anybody in it; all of it for this one synchronous picture only.
                var show = new HashSet<Renderer>(); void Take(int i) { if (i < 0 || i >= floor.Rooms.Count) return; foreach (var r in floor.Rooms[i].Renderers) if (r != null) show.Add(r); } Take(room); foreach (var d in floor.Doors) if (d.A == room) Take(d.B); else if (d.B == room) Take(d.A); if (floor.Slug == "plain" || show.Count == 0) foreach (var r in stage.GetComponentsInChildren<MeshRenderer>()) if (r.gameObject.layer == 0 && !(r.transform.IsChildOf(stage.transform) && r.name == "Pit water")) show.Add(r);
                foreach (var r in UnityEngine.Object.FindObjectsByType<Renderer>()) { if (r.gameObject.layer != 0 || r.forceRenderingOff || !r.enabled || show.Contains(r) || r.name == "Pit water") continue; r.forceRenderingOff = true; off.Add(r); } foreach (var r in show) if (!r.enabled) { r.enabled = true; on.Add(r); }
                RenderSettings.fog = false; Shader.SetGlobalFloat(DarkId, 0f);
                target = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32) { name = "Pit plan", useMipMap = false, antiAliasing = 1 }; if (!target.Create()) throw new InvalidOperationException("no target for the plan");
                go = new GameObject("Pit plan eye"); var eye = go.AddComponent<Camera>(); eye.enabled = false; var data = eye.GetUniversalAdditionalCameraData(); data.allowXRRendering = false; data.renderPostProcessing = false; data.antialiasing = AntialiasingMode.None; eye.orthographic = true; eye.aspect = a.width / a.height; eye.orthographicSize = a.height * .5f; eye.nearClipPlane = .05f; eye.farClipPlane = 60f; eye.cullingMask = 1; eye.allowHDR = false; eye.allowMSAA = false; eye.clearFlags = CameraClearFlags.SolidColor; eye.backgroundColor = new Color(1f, 0f, 1f, 1f); eye.targetTexture = target;
                go.transform.SetPositionAndRotation(new Vector3(a.center.x, y + Cut + .05f, a.center.y), Quaternion.LookRotation(Vector3.down, Vector3.forward)); RenderPipeline.SubmitRenderRequest(eye, new RenderPipeline.StandardRequest { destination = target });
                var was = RenderTexture.active; try { RenderTexture.active = target; p.Print = new Texture2D(w, h, TextureFormat.RGBA32, false) { name = "Pit plan " + floor.Slug + " " + floor.Rooms[room].Id, wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear }; p.Print.ReadPixels(new Rect(0, 0, w, h), 0, 0); } finally { RenderTexture.active = was; }
                var ink = p.Print.GetPixels32(); p.Toner(ink, w, h, floor.Nav); p.Print.SetPixels32(ink); p.Print.Apply(false, true);
            }
            catch (Exception e) { Debug.LogWarning("PIT plan: " + e.Message); if (p.Print != null) UnityEngine.Object.Destroy(p.Print); p.Print = null; }
            finally { foreach (var r in off) if (r != null) r.forceRenderingOff = false; foreach (var r in on) if (r != null) r.enabled = false; RenderSettings.fog = fog; Shader.SetGlobalFloat(DarkId, dark); if (go != null) UnityEngine.Object.Destroy(go); if (target != null) { target.Release(); UnityEngine.Object.Destroy(target); } }
            p.Milliseconds = (Time.realtimeSinceStartup - began) * 1000f; Debug.Log("PIT plan " + p.Slug + " " + floor.Rooms[room].Id + " at " + (y - PitStage.Home.y).ToString("0.0") + ", " + a.width.ToString("0") + " x " + a.height.ToString("0") + " m, " + p.Milliseconds.ToString("0") + " ms"); return p;
        }
        internal static float SeaOf(PitRun run) { return run.Water.On && !run.Water.Space ? run.Water.Top : -999f; }
        static bool Void(Color32 c) { return c.r > 250 && c.g < 6 && c.b > 250; }

        /// <summary>From the picture to the print: the paper where there is nothing, five steps of ink where there is a floor, lines round it.</summary>
        void Toner(Color32[] px, int w, int h, PitNav nav)
        {
            int n = px.Length; var none = new bool[n]; var light = new byte[n]; var count = new int[256]; int all = 0; for (int i = 0; i < n; i++) { var c = px[i]; if (Void(c)) { none[i] = true; continue; } int l = (c.r * 54 + c.g * 183 + c.b * 19) >> 8; light[i] = (byte)l; count[l]++; all++; }
            var level = new byte[256]; int seen = 0, tone = 0; for (int l = 0; l < 256; l++) { level[l] = (byte)tone; seen += count[l]; while (tone < 4 && seen >= (tone + 1) * all / 5) tone++; }
            // How high the floor is, cell by cell: what lies a storey lower goes into the shade, a step that nobody walks up gets a line.
            int cw = Mathf.CeilToInt(Area.width / PitNav.Cell) + 1, ch = Mathf.CeilToInt(Area.height / PitNav.Cell) + 1; var ground = new float[cw * ch]; for (int z = 0; z < ch; z++) for (int x = 0; x < cw; x++) { float low, high; ground[z * cw + x] = nav.Heights(Area.xMin + (x + .5f) * PitNav.Cell, Area.yMin + (z + .5f) * PitNav.Cell, out low, out high) ? !float.IsNaN(high) && high < Y + Cut && Mathf.Abs(high - Y) < Mathf.Abs(low - Y) ? high : low : float.NaN; }
            Color paper = ZineTheme.Paper, ink = ZineTheme.Toner; float perX = Area.width / w, perZ = Area.height / h; Color32 bare = paper, line = ink;
            for (int z = 0; z < h; z++) for (int x = 0; x < w; x++)
                {
                    int i = z * w + x; if (none[i]) { px[i] = bare; continue; } var c = px[i]; float top = Mathf.Max(1f, Mathf.Max(c.r, Mathf.Max(c.g, c.b))); var hue = Color.Lerp(Color.white, new Color(c.r / top, c.g / top, c.b / top, 1f), .8f); float k = (level[light[i]] + 2.4f) / 6.4f;
                    int cx = Mathf.Min(cw - 1, (int)(x * perX / PitNav.Cell)), cz = Mathf.Min(ch - 1, (int)(z * perZ / PitNav.Cell)); float g = ground[cz * cw + cx]; if (!float.IsNaN(g) && g < Y - Storey) k *= .55f; var tone_ = new Color(paper.r * hue.r, paper.g * hue.g, paper.b * hue.b, 1f);
                    if (!float.IsNaN(g) && g < Sea - .15f) { /* water: blue, with a wave every meter and a half */ tone_ = Color.Lerp(tone_, new Color(.36f, .74f, .95f, 1f), .72f); float wave = Mathf.Repeat((z * perZ + .16f * Mathf.Sin(x * perX * 4.2f)) / 1.5f, 1f); if (wave < Mathf.Max(.09f, 1.6f * perZ / 1.5f)) k = Mathf.Min(1f, k + .45f); } px[i] = Color.Lerp(ink, tone_, k);
                }
            // Ledges, then walls on top of them.
            void Dot(int x, int z, float much) { if (x < 0 || z < 0 || x >= w || z >= h) return; int i = z * w + x; if (!none[i]) px[i] = Color32.Lerp(px[i], line, much); }
            float sx = PitNav.Cell / perX, sz = PitNav.Cell / perZ; for (int z = 0; z < ch; z++) for (int x = 0; x < cw; x++)
                {
                    float g = ground[z * cw + x]; if (float.IsNaN(g)) continue; if (x + 1 < cw && Mathf.Abs(ground[z * cw + x + 1] - g) > .6f) { int px0 = Mathf.RoundToInt((x + 1) * sx); for (int s = (int)(z * sz); s <= (int)((z + 1) * sz); s++) { Dot(px0, s, .75f); Dot(px0 - 1, s, .45f); } }
                    if (z + 1 < ch && Mathf.Abs(ground[(z + 1) * cw + x] - g) > .6f) { int pz0 = Mathf.RoundToInt((z + 1) * sz); for (int s = (int)(x * sx); s <= (int)((x + 1) * sx); s++) { Dot(s, pz0, .75f); Dot(s, pz0 - 1, .45f); } }
                }
            const int Thick = 2; for (int z = 0; z < h; z++) for (int x = 0; x < w; x++)
                { int i = z * w + x; if (!none[i]) continue; bool wall = false; for (int dz = -Thick; dz <= Thick && !wall; dz++) for (int dx = -Thick; dx <= Thick && !wall; dx++) { int nx = x + dx, nz = z + dz; if (nx >= 0 && nz >= 0 && nx < w && nz < h && !none[nz * w + nx]) wall = true; } if (wall) px[i] = line; }
        }
        /// <summary>Not thrown away yet, and the water stands where it stood.</summary>
        internal bool Good(PitRun run) { return !gone && Mathf.Abs(Sea - SeaOf(run)) < .4f; } bool gone;
        internal void Dispose() { gone = true; if (Print != null) UnityEngine.Object.Destroy(Print); Print = null; }
    }

    internal sealed partial class PitStage
    {
        readonly List<PitPlan> plans = new List<PitPlan>(); /// <summary>The plan of where you are; the last five are kept.</summary>
        internal PitPlan Plan(Vector3 feet)
        {
            int room = Run.Floor.RoomAt(You == null ? feet : You.Head); if (room < 0) room = Run.Script == null ? -1 : Run.Script.RoomNow; if (room < 0 || Run.Floor.Rooms[room].Boxes.Length == 0) return null; float sea = PitPlan.SeaOf(Run); for (int i = plans.Count - 1; i >= 0; i--) { var p = plans[i]; if (!p.Fits(Run.Floor.Slug, room, feet)) continue; if (Mathf.Abs(p.Sea - sea) < .4f) { p.At = Run.Clock; return p; } p.Dispose(); plans.RemoveAt(i); }
            var under = Run.OnFloor(feet); var made = PitPlan.Make(this, room, feet.y - under.y > PitPlan.Storey ? feet.y : under.y, feet); made.At = Run.Clock; if (plans.Count >= 5) { int old = 0; for (int i = 1; i < plans.Count; i++) if (plans[i].At < plans[old].At) old = i; plans[old].Dispose(); plans.RemoveAt(old); } plans.Add(made); return made;
        }
        /// <summary>The map has just been opened.</summary>
        internal void PlanAsked() { if (Run != null && Run.Script != null && Run.Script.LandMoves) NoPlans(); }
        internal void NoPlans() { foreach (var p in plans) p.Dispose(); plans.Clear(); }
        /// <summary>Where to go now, the same as the arrows on the floor say: the next room, an errand, somebody who hides.</summary>
        internal bool Whither(out Vector3 at, out string word)
        {
            at = Vector3.zero; word = ""; if (Run == null || Run.Script == null || You == null) return false; int to = Run.Script.Bound; if (to >= 0)
            {
                var d = Run.Floor.DoorBetween(Run.Floor.RoomAt(You.Head), to) ?? Run.Floor.DoorBetween(Run.Script.RoomNow, to); float yaw; if (d != null && Run.Floor.RoomAt(You.Head) != to) at = d.At; else if (!Run.Floor.Mark(to, "start1", out at, out yaw)) at = Run.Floor.Rooms[to].Middle; word = "NEXT ROOM"; return true;
            }
            if (Run.Script.Errand.HasValue) { at = Run.Script.Errand.Value; word = "HERE"; return true; } if (hiding.HasValue) { at = hiding.Value; word = "THE LAST ONE"; return true; } return false;
        }
        /// <summary>The words of the goal as they stand on the visor.</summary>
        internal string GoalNow = "";
    }
}
#endif
