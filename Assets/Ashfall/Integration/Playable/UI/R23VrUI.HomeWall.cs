#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Builder;
using Ashfall.Integration.Playable.Input;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// Everything the zine wall pages share: hanging posters, placing text and controls, layering paper, and the laser. The
    /// home wall itself is V030VrUI.Wall.cs. Zine controls are hit-tested by the same analytic ray-rectangle test as the R23
    /// buttons (<see cref="ZineHit"/>), inside UpdatePointerCore.
    /// </summary>
    public sealed partial class R23VrUI
    {
        readonly List<ZineControl> zineControls = new List<ZineControl>();
        readonly ZineControl[] zineHovered = new ZineControl[2];
        Transform homeWall;
        /// <summary>The zine wall page being built (home wall, setlist, room flyer): posters hang on it and it is layered back to front.</summary>
        Transform zineWall;

        /// <summary>The home wall root while the home page shows (captures and tests).</summary>
        public Transform HomeWall { get { return homeWall; } }
        /// <summary>Pointable zine controls on the current page (captures and tests).</summary>
        public IReadOnlyList<ZineControl> ZineControls { get { return zineControls; } }

        static float W(float degrees) { return ZineTheme.Deg(degrees, ZineZone.Wall); }

        void ClearZineControls()
        {
            foreach (var c in zineControls) if (c != null) c.PointerExit();
            zineControls.Clear(); zineHovered[0] = zineHovered[1] = null; homeWall = null; zineWall = null; zineScroll = null; flyerKey = null; flyerStatus = null; setlistStatus = null;
        }

        T Track<T>(T control) where T : ZineControl { zineControls.Add(control); return control; }

        /// <summary>Nearest zine control under the ray (same analytic test as <see cref="PointerHit"/>).</summary>
        ZineControl ZineHit(Vector3 origin, Vector3 direction, bool valid, out Vector3 point, out float distance, int hand = -1)
        {
            ZineControl best = null; point = Vector3.zero; distance = float.PositiveInfinity;
            if (!valid) return null;
            var dir = direction.normalized;
            foreach (var c in zineControls)
            {
                float d;
                if (c == null || !c.Hit(origin, dir, out d) || d > 8f || d >= distance) continue;
                best = c; distance = d; point = origin + dir * d;
            }
            // What the laser is on lets go a little later than it takes hold: an unsteady hand on an edge does not switch back and forth.
            var had = hand < 0 ? null : zineHovered[hand]; float still;
            if (had != null && had != best && had.HitFilter == null && !(had is ZineWallPoster) && (best == null || best is ZineWallPoster) && zineControls.Contains(had) && had.Hit(origin, dir, out still, W(.3f)) && still <= 8f) { best = had; distance = still; point = origin + dir * still; }
            return best;
        }

        void StepZinePointer(int hand, ZineControl hit, bool held, Vector3 point)
        {
            zineHovered[hand] = hit;
            var lane = hit as ZineLane;
            if (lane != null && !held) lane.AimedArrow = lane.ArrowAt(point); // the arrow under the laser when the press begins
            // Copy: an activation may rebuild the page and clear the list.
            var controls = zineControls.ToArray();
            foreach (var c in controls) if (c != null) c.Pointer(hand, c == hit, held);
        }

        void DrawZinePointer(int hand, Vector3 origin, Vector3 direction, bool valid, ZineControl hit, Vector3 point)
        {
            // The head-locked START MATCH tab (item 7) is the one zine control the laser reaches during play.
            // 0.2.0 step 8: so are the end-of-match poster's buttons (V020VrUI.PlayControls.cs).
            bool showBeam = valid && (Page != R23UiPage.Playing || hit != null && (hit == hudStart || IsPlayControl(hit))) && Page != R23UiPage.Loading && Page != R23UiPage.Error;
            if (!showBeam) return;
            if (hit == null) { Vector3 paper; if (!dots[hand].gameObject.activeSelf && OnWall(origin, direction, out paper)) LaserTo(hand, origin, paper, zineWall.rotation, false); return; } // between two posters it ends on the wall, not behind it
            LaserTo(hand, origin, hit.OnFace(origin, direction, point), hit.transform.rotation, true);
        }
        /// <summary>Where the ray meets the plane of the wall, if that is near its sheets.</summary>
        bool OnWall(Vector3 origin, Vector3 direction, out Vector3 point)
        {
            point = Vector3.zero; if (zineWall == null) return false; float d; if (!new Plane(zineWall.forward, zineWall.position).Raycast(new Ray(origin, direction), out d) || d <= 0f || d > 6f) return false; point = origin + direction.normalized * d; var at = zineWall.InverseTransformPoint(point); return Mathf.Abs(at.x) < WallWidth * .62f && at.y < 1.75f && at.y > -.95f;
        }

        /// <summary>
        /// 0.5.1 the laser: line and dot are as wide as they look, not as they measure. The line used to run from 2 mm to 1 mm; at the wall
        /// that is less than one pixel of the headset, so its last half came and went in specks and it seemed to end short of the dot.
        /// Now it is about three pixels all the way, the dot has a dark rim that shows on paper, and both end in the same point.
        /// </summary>
        const float LaserDeg = .13f, LaserDotDeg = .72f; static Mesh laserDot;
        void LaserTo(int hand, Vector3 origin, Vector3 point, Quaternion facing, bool onSomething)
        {
            var eye = view != null ? view.transform.position : origin; float near = Mathf.Max(.25f, Vector3.Distance(eye, origin)), far = Mathf.Max(.25f, Vector3.Distance(eye, point)); var beam = beams[hand]; var dot = dots[hand];
            beam.enabled = true; beam.startWidth = ZineTheme.Deg(LaserDeg, near); beam.endWidth = ZineTheme.Deg(LaserDeg, far); beam.SetPosition(0, origin); beam.SetPosition(1, point);
            dot.gameObject.SetActive(true); dot.SetPositionAndRotation(point, facing); float wide = ZineTheme.Deg(onSomething ? LaserDotDeg : LaserDotDeg * .6f, far); var up = dot.parent != null ? dot.parent.lossyScale.x : 1f; dot.localScale = Vector3.one * (wide / Mathf.Max(.0001f, up));
        }
        /// <summary>A round dot one unit wide: white, a ring in the laser's color, a dark rim.</summary>
        static Mesh LaserDot()
        {
            if (laserDot != null) return laserDot; const int n = 28; float[] r = { .5f, .40f, .22f }; Color[] ink = { Hex(R25Theme.Void), Hex(R25Theme.Ember), Color.white }; var v = new List<Vector3>(); var c = new List<Color>(); var t = new List<int>();
            for (int k = 0; k < 3; k++) { int b = v.Count; v.Add(Vector3.zero); c.Add(ink[k]); for (int i = 0; i < n; i++) { float a = i * Mathf.PI * 2f / n; v.Add(new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0f) * r[k]); c.Add(ink[k]); t.Add(b); t.Add(b + 1 + (i + 1) % n); t.Add(b + 1 + i); } }
            laserDot = new Mesh { name = "Laser dot" }; laserDot.SetVertices(v); laserDot.SetColors(c); laserDot.SetUVs(0, new List<Vector2>(new Vector2[v.Count])); laserDot.SetTriangles(t, 0); laserDot.RecalculateBounds(); return laserDot;
        }

        // ---------------------------------------------------------------- the wall

        readonly Dictionary<Material, Material> homeWallMaterials = new Dictionary<Material, Material>();
        /// <summary>
        /// The zine module stacks paper layers 0.4-1.2 mm apart in z. At the wall's 2.3 m with the head camera's 4 cm near plane that is
        /// finer than the depth buffer resolves, so co-planar layers z-fight (fan-shaped streaks, clipped letters). On the wall, layers are
        /// drawn back to front by their z (sorting order) without writing depth; they still depth-test against the world.
        /// </summary>
        void LayerHomeWall()
        {
            var wallRoot = zineWall;
            if (wallRoot == null) return;
            var renderers = wallRoot.GetComponentsInChildren<Renderer>(true);
            var depths = new List<int>();
            foreach (var r in renderers) { int d = Mathf.RoundToInt(-wallRoot.InverseTransformPoint(r.transform.position).z * 10000f); if (!depths.Contains(d)) depths.Add(d); }
            depths.Sort();
            foreach (var r in renderers)
            {
                var m = r.sharedMaterial;
                if (m != null && m.renderQueue < 2500 && m.HasProperty("_ZWrite"))
                {
                    if (m.name.StartsWith("Zine photo", StringComparison.Ordinal)) { m.SetFloat("_ZWrite", 0f); m.renderQueue = 3000; } // per-card instance, animated by its card
                    else
                    {
                        Material wall;
                        if (!homeWallMaterials.TryGetValue(m, out wall) || wall == null)
                        { wall = new Material(m) { name = m.name + " (home wall)", renderQueue = 3000 }; wall.SetFloat("_ZWrite", 0f); homeWallMaterials[m] = wall; }
                        r.sharedMaterial = wall;
                    }
                }
                int rank = depths.IndexOf(Mathf.RoundToInt(-wallRoot.InverseTransformPoint(r.transform.position).z * 10000f));
                r.sortingOrder = 100 + rank * 8 + Mathf.Clamp(r.sortingOrder, -3, 4);
            }
        }

        float homeLift, homeScale = 1f;
        /// <summary>Panel-local height of the settled title wordmark: just above the posters.</summary>
        float HomeWordmarkY { get { return homeLift + WallTop * homeScale + .14f; } } // 0.3.0: above the TOUR banner

        /// <summary>
        /// The wall is laid out in degrees at the design distance (2.0 m). The lobby hangs the board 2.25 m away and the outer
        /// posters are further still, so the whole wall scales with the board distance (+10 % for the off-axis columns): sizes
        /// keep their angles (targets 3 x 6 degrees, text 1 degree and up).
        /// </summary>
        float HomeScale()
        {
            if (view == null || panel == null) return 1f;
            float distance = Mathf.Max(.5f, -panel.InverseTransformPoint(view.transform.position).z);
            return Mathf.Clamp(1.1f * distance / ZineTheme.WallDistance, 1f, 1.5f);
        }

        /// <summary>
        /// 0.3.0: the wall's zero line hangs at eye height at the board's distance. It then runs from about 20 degrees up to 22 degrees
        /// down (WallTop, PosterHeight in V030VrUI.Wall.cs), so the posters get their pictures and the stickers stay in reach.
        /// </summary>
        float HomeLift()
        {
            if (view == null || panel == null) return 0f;
            var eye = panel.InverseTransformPoint(view.transform.position);
            return Mathf.Clamp(eye.y, -.2f, 1.1f);
        }

        /// <summary>A poster sheet hung by its top edge at <paramref name="top"/> (centre x, top y): torn paper, shadow, tape.</summary>
        Transform Poster(string name, Vector3 top, Vector2 size, Color paper, int seed)
        {
            var root = Child(zineWall, name);
            root.localPosition = new Vector3(top.x, top.y - size.y * .5f, 0);
            TornMesh.Sheet(root, name + " paper", size, seed, ZineEdge.Torn, paper, ZineMaterials.World, .012f);
            DressSheet(root, name, size, seed);
            // Masking tape across the two top corners.
            var tape = new Vector2(W(3.4f), W(1.2f));
            for (int side = -1; side <= 1; side += 2)
            {
                var t = TornMesh.Attach(root, "Tape", TornMesh.Get(tape, seed + side + 3, ZineEdge.Tape, ZineTheme.MaskTapeShown), ZineMaterials.World, -.002f, 2);
                t.transform.localPosition = new Vector3(side * (size.x * .5f - W(.9f)), size.y * .5f - W(.2f), -.002f);
                t.transform.localRotation = Quaternion.Euler(0, 0, side * -28f);
            }
            return root;
        }

        /// <summary>Text placed by its top-left corner on a poster (local x from the poster's left edge, y down from its top).</summary>
        TextMeshPro PosterText(Transform poster, Vector2 size, string value, ZineFont font, float cap, Color colour, float x, float y, float width,
            TextAlignmentOptions align = TextAlignmentOptions.TopLeft, bool wrap = false, float height = 0f)
        {
            bool line = !wrap && height <= 0f;
            // Single lines: the TMP line box (Anton is 1.5 em) is taller than the capitals, so the box is centred on where the
            // capitals should sit (y .. y + cap) instead of hanging from its top; callers advance by Adv(cap).
            if (line) align = align == TextAlignmentOptions.TopRight ? TextAlignmentOptions.Right : align == TextAlignmentOptions.Top ? TextAlignmentOptions.Center : TextAlignmentOptions.Left;
            var t = ZineText.Create(poster, "Text " + value, value, font, cap, ZineTheme.WallDistance, colour, width, align, wrap, height);
            t.ForceMeshUpdate();
            float h = height > 0f ? height : t.preferredHeight;
            t.rectTransform.sizeDelta = new Vector2(width, h);
            float centre = line ? y + W(cap * .6f) : y + h * .5f;
            t.transform.localPosition = new Vector3(-size.x * .5f + x + width * .5f, size.y * .5f - centre, -.003f);
            return t;
        }

        /// <summary>A single line that keeps the first wording that fits its width; when none does, the shortest is set smaller (never under 1 degree).</summary>
        TextMeshPro PosterFit(Transform poster, Vector2 size, string[] wordings, ZineFont font, float cap, Color colour, float x, float y, float width,
            TextAlignmentOptions align = TextAlignmentOptions.TopLeft)
        {
            var t = PosterText(poster, size, wordings[0], font, cap, colour, x, y, width, align);
            for (int i = 1; i < wordings.Length && t.GetPreferredValues(t.text).x > width; i++) { ZineText.Set(t, wordings[i]); t.ForceMeshUpdate(); }
            for (float c = cap - .05f; c >= .999f && t.GetPreferredValues(t.text).x > width; c -= .05f) { ZineText.SetCap(t, c, ZineTheme.WallDistance); t.ForceMeshUpdate(); }
            return t;
        }

        /// <summary>A few hand-set lines in a box: wraps, and is set smaller (never under 1 degree) until all of it fits.</summary>
        TextMeshPro PosterWrap(Transform poster, Vector2 size, string value, ZineFont font, float cap, Color colour, float x, float y, float width, float height,
            TextAlignmentOptions align = TextAlignmentOptions.TopLeft)
        {
            var t = ZineText.Create(poster, "Text " + value, "", font, cap, ZineTheme.WallDistance, colour, width, align, true, height);
            t.lineSpacing = font == ZineFont.Marker ? -22f : font == ZineFont.Anton ? -14f : -10f;
            t.text = value ?? "";
            for (float c = cap; ; c -= .05f)
            {
                ZineText.SetCap(t, Mathf.Max(1f, c), ZineTheme.WallDistance); t.ForceMeshUpdate();
                if (c <= 1f || t.GetPreferredValues(t.text, width, 0f).y <= height && !t.isTextTruncated) break;
            }
            t.transform.localPosition = new Vector3(-size.x * .5f + x + width * .5f, size.y * .5f - y - height * .5f, -.003f);
            return t;
        }

        /// <summary>Line advance for a single line of capitals at <paramref name="cap"/> degrees.</summary>
        static float Adv(float cap) { return W(cap * 1.45f); }

        void Place(Component c, Vector2 poster, float x, float y, Vector2 size, float z = -.004f)
        {
            c.transform.localPosition = new Vector3(-poster.x * .5f + x + size.x * .5f, poster.y * .5f - y - size.y * .5f, z);
        }

        /// <summary>The control's caption TMP (ZineChip and ZineTearTab name it "Caption").</summary>
        static TextMeshPro Caption(Component control)
        {
            foreach (var t in control.GetComponentsInChildren<TextMeshPro>(true)) if (t.name == "Caption") return t;
            return null;
        }

        /// <summary>A caption too long for its chip (a long track title) is set smaller to fit, never under the
        /// wall's floor text size; only then would the ellipsis show.</summary>
        internal static void FitCaption(Component control)
        {
            var caption = Caption(control);
            if (caption == null) return;
            caption.ForceMeshUpdate();
            float room = caption.rectTransform.sizeDelta.x, need = caption.GetPreferredValues(caption.text).x;
            if (need <= room) return;
            float size = caption.fontSize;
            ZineText.SetCap(caption, ZineTheme.FloorText * 1.05f, ZineTheme.WallDistance);
            caption.fontSize = Mathf.Max(caption.fontSize, size * room / need * .98f);
            caption.ForceMeshUpdate();
        }

        // ---- QUICK MATCH

        static Transform FindDeep(Transform t, string name)
        {
            foreach (Transform c in t) { if (c.name == name) return c; var d = FindDeep(c, name); if (d != null) return d; }
            return null;
        }

        /// <summary>The rules line, longest wording first; shorter ones drop the least important parts.</summary>
        string[] QuickMatchRulesLines(R24PlayableMatchRules rules)
        {
            var parts = new List<string>();
            if (rules.ScoreLimit > 0) parts.Add("first to " + rules.ScoreLimit);
            if (rules.TimeLimit > 0) parts.Add(Mathf.RoundToInt(rules.TimeLimit / 60f) + " min");
            if (rules.FriendlyFire) parts.Add("friendly fire");
            var lines = new List<string>();
            for (int n = parts.Count; n >= 1; n--) lines.Add(string.Join(" · ", parts.GetRange(0, n).ToArray()));
            if (rules.ScoreLimit > 0) lines.Add("to " + rules.ScoreLimit);
            return lines.ToArray();
        }
    }
}
#endif
