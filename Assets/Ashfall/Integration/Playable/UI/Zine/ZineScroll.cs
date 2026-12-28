#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI.Zine
{
    /// <summary>
    /// 0.2.0 (author, build 3 item 3: "reinstate the nice scrolling"): a smooth vertical scroll window on a zine sheet, in place of
    /// ◂ PAGE ▸ lanes. Rows of cards move under a window cut into the sheet; the right stick glides them, the laser grabs and drags
    /// them (like the R26 backpack and outfit lists), and on release they ease onto a whole row. Cards are clipped cleanly at the
    /// window edges (paper by two world planes in ZinePaper, text by TextMeshPro's clip rect) and do not take the laser outside
    /// it. Only the rows near the window are built; rows that leave it are destroyed.
    /// </summary>
    public sealed class ZineScroll : MonoBehaviour
    {
        static readonly int ClipTopId = Shader.PropertyToID("_ZineClipTop"), ClipBottomId = Shader.PropertyToID("_ZineClipBottom"), ClipRectId = Shader.PropertyToID("_ClipRect");
        static readonly Dictionary<Material, Material> clipText = new Dictionary<Material, Material>();
        /// <summary>Glide speed under a full stick push, in rows per second.</summary>
        public const float StickRowsPerSecond = 4.5f;
        /// <summary>Laser travel (sheet metres) before a press on a card becomes a drag instead of a tap.</summary>
        public const float DragThreshold = .025f;

        Transform sheet, content;
        float top, bottom, pitch, offset, settleVelocity, lastInput = -10f;
        int rows, visibleRows;
        // 0.2.1 (scroll fix): direction of the last stick push or drag (+1 = later rows). A short flick that moved less than half a
        // row used to ease back onto the same row, so 0.12 s pushes never advanced (scroll1: primaries stuck on row 0, outfits on row 1).
        int settleDir;
        bool dragging;
        Func<int, Transform, bool> buildRow;
        readonly Dictionary<int, Transform> built = new Dictionary<int, Transform>();
        // Made on first use: Unity refuses a MaterialPropertyBlock built in a MonoBehaviour field initializer (it stayed null and
        // Clip threw ArgumentNullException from BuildOutfitWall in the arsenal and uifix runs).
        MaterialPropertyBlock block;
        Transform barThumb; float barTrack;

        /// <summary>Scrolled distance in sheet metres (0 = first row at the top of the window).</summary>
        public float Offset { get { return offset; } }
        public float MaxOffset { get { return Mathf.Max(0f, (rows - visibleRows) * pitch); } }
        /// <summary>The row nearest the top of the window.</summary>
        public int TopRow { get { return pitch > 0f ? Mathf.Clamp(Mathf.RoundToInt(offset / pitch), 0, Mathf.Max(0, rows - visibleRows)) : 0; } }
        public int Rows { get { return rows; } }
        public Transform Sheet { get { return sheet; } }
        public float WindowTop { get { return top; } }
        public float WindowBottom { get { return bottom; } }
        public bool Dragging { get { return dragging; } }
        public bool Settled { get { return !dragging && Mathf.Abs(offset - TopRow * pitch) < .0005f; } }
        public event Action<float> Moved;
        /// <summary>Raised after rows were built or destroyed (the page layers new paper back to front).</summary>
        public event Action RowsChanged;

        /// <summary>
        /// A window from <paramref name="windowTop"/> down to <paramref name="windowBottom"/> (sheet-local y, metres) on
        /// <paramref name="sheetRoot"/>. <paramref name="build"/> builds row r under the given parent, laid out as if the window
        /// were not scrolled (row r at r * pitch below row 0); it returns false when the row is empty.
        /// </summary>
        public static ZineScroll Create(Transform sheetRoot, string name, float windowTop, float windowBottom, float rowPitch, int rowCount, int rowsShown, float startOffset, Func<int, Transform, bool> build)
        {
            var go = new GameObject(name);
            go.layer = sheetRoot.gameObject.layer;
            go.transform.SetParent(sheetRoot, false);
            var s = go.AddComponent<ZineScroll>();
            s.sheet = sheetRoot; s.content = go.transform; s.top = windowTop; s.bottom = windowBottom; s.pitch = rowPitch;
            s.rows = Mathf.Max(0, rowCount); s.visibleRows = Mathf.Max(1, rowsShown); s.buildRow = build;
            s.offset = Mathf.Clamp(startOffset, 0f, s.MaxOffset);
            s.Refresh(true);
            return s;
        }

        /// <summary>A thin scroll bar (tape track, pink thumb) at sheet-local x, spanning the window.</summary>
        public void AddBar(float x, float width, int seed)
        {
            if (rows <= visibleRows) return;
            float h = top - bottom;
            var track = TornMesh.Attach(sheet, "Scroll bar", TornMesh.Get(new Vector2(width, h), seed, ZineEdge.Tape, ZineTheme.MaskTapeShown), ZineMaterials.World, -.002f, 1);
            track.transform.localPosition = new Vector3(x, (top + bottom) * .5f, -.002f);
            barTrack = h * Mathf.Clamp((float)visibleRows / rows, .15f, 1f);
            var thumb = TornMesh.Attach(sheet, "Scroll thumb", TornMesh.Get(new Vector2(width * 1.4f, barTrack), seed + 1, ZineEdge.Clean, ZineTheme.Pink), ZineMaterials.World, -.003f, 2);
            barThumb = thumb.transform;
            barThumb.localPosition = new Vector3(x, 0, -.003f);
            PlaceBar();
        }

        /// <summary>Right stick (axis +1 up). Pushing down brings later rows up, like the R26 lists.</summary>
        public void Stick(float axis, float seconds)
        {
            if (float.IsNaN(axis) || Mathf.Abs(axis) < .2f || dragging) return;
            float speed = StickRowsPerSecond * pitch * Mathf.InverseLerp(.2f, 1f, Mathf.Abs(axis));
            lastInput = Time.unscaledTime;
            settleDir = axis < 0f ? 1 : -1;
            SetOffset(offset - Mathf.Sign(axis) * speed * Mathf.Clamp(seconds, 0f, .1f));
        }

        public void BeginDrag() { dragging = true; settleVelocity = 0f; }
        public void DragTo(float next) { if (!dragging) BeginDrag(); lastInput = Time.unscaledTime; float clamped = Mathf.Clamp(next, 0f, MaxOffset); if (Mathf.Abs(clamped - offset) > 1e-4f) settleDir = clamped > offset ? 1 : -1; SetOffset(next); }
        public void EndDrag() { dragging = false; lastInput = Time.unscaledTime - 1f; }

        /// <summary>Jumps so <paramref name="row"/> is in the window (no animation): used when the page opens on a chosen card.</summary>
        public void ShowRow(int row)
        {
            int first = TopRow;
            if (row < first) SetOffset(row * pitch);
            else if (row >= first + visibleRows) SetOffset((row - visibleRows + 1) * pitch);
        }

        /// <summary>The laser on the sheet plane: its sheet-local y (NaN when it misses the plane), and whether it is inside the window.</summary>
        public bool Aim(Vector3 origin, Vector3 direction, out float y)
        {
            y = float.NaN;
            var plane = new Plane(sheet.forward, sheet.position);
            var ray = new Ray(origin, direction);
            if (!plane.Raycast(ray, out float d) || d <= 0f) return false;
            var local = sheet.InverseTransformPoint(ray.GetPoint(d));
            y = local.y;
            return local.y <= top && local.y >= bottom && Mathf.Abs(local.x) <= 10f;
        }

        public bool InWindow(Vector3 world) { float y = sheet.InverseTransformPoint(world).y; return y <= top && y >= bottom; }

        void SetOffset(float next)
        {
            next = Mathf.Clamp(next, 0f, MaxOffset);
            if (Mathf.Abs(next - offset) < 1e-6f) return;
            offset = next;
            Refresh(false);
            if (Moved != null) Moved(offset);
        }

        void Update()
        {
            if (dragging || Time.unscaledTime - lastInput < .12f) return;
            float goal = GoalRow() * pitch;
            if (Mathf.Abs(goal - offset) < .0005f) { settleDir = 0; if (offset != goal) SetOffset(goal); return; }
            SetOffset(Mathf.SmoothDamp(offset, goal, ref settleVelocity, .09f, Mathf.Infinity, Mathf.Min(Time.unscaledDeltaTime, .1f))); // .1 s cap: still settles at slow frame rates
        }

        /// <summary>The row the window eases onto: the next row in the direction of the last push once it moved 15% of a row, else the nearest.</summary>
        int GoalRow()
        {
            if (pitch <= 0f) return 0;
            int last = Mathf.Max(0, rows - visibleRows);
            float at = offset / pitch;
            int row = Mathf.RoundToInt(at);
            if (settleDir > 0 && at - Mathf.Floor(at) > .15f) row = Mathf.CeilToInt(at);
            else if (settleDir < 0 && Mathf.Ceil(at) - at > .15f) row = Mathf.FloorToInt(at);
            return Mathf.Clamp(row, 0, last);
        }

        void Refresh(bool first)
        {
            content.localPosition = new Vector3(0, offset, 0);
            int from = Mathf.Max(0, Mathf.FloorToInt(offset / pitch) - 1), to = Mathf.Min(rows - 1, Mathf.FloorToInt(offset / pitch) + visibleRows + 1);
            bool changed = false;
            var drop = new List<int>();
            foreach (var kv in built) if (kv.Key < from || kv.Key > to) drop.Add(kv.Key);
            foreach (int r in drop) { if (built[r] != null) Destroy(built[r].gameObject); built.Remove(r); changed = true; }
            for (int r = from; r <= to; r++)
            {
                if (built.ContainsKey(r)) continue;
                var root = new GameObject("Row " + r).transform;
                root.gameObject.layer = content.gameObject.layer;
                root.SetParent(content, false);
                buildRow(r, root);
                foreach (var c in root.GetComponentsInChildren<ZineControl>(true)) c.HitFilter = InWindow;
                foreach (var t in root.GetComponentsInChildren<TextMeshPro>(true)) UseClipMaterial(t);
                built[r] = root; changed = true;
            }
            foreach (var kv in built) Clip(kv.Value);
            PlaceBar();
            if (changed && !first && RowsChanged != null) RowsChanged();
        }

        /// <summary>Re-applies the window clip after the page layered or re-coloured its paper.</summary>
        public void Reclip() { foreach (var kv in built) Clip(kv.Value); }

        void Clip(Transform row)
        {
            if (row == null || sheet == null) return;
            if (block == null) block = new MaterialPropertyBlock();
            Vector3 up = sheet.up, topPoint = sheet.TransformPoint(0, top, 0), bottomPoint = sheet.TransformPoint(0, bottom, 0);
            var planeTop = new Vector4(-up.x, -up.y, -up.z, Vector3.Dot(up, topPoint));
            var planeBottom = new Vector4(up.x, up.y, up.z, -Vector3.Dot(up, bottomPoint));
            foreach (var r in row.GetComponentsInChildren<Renderer>(true))
            {
                if (r == null) continue;
                r.GetPropertyBlock(block);
                var text = r.GetComponent<TextMeshPro>();
                if (text != null)
                {
                    float yt = r.transform.InverseTransformPoint(topPoint).y, yb = r.transform.InverseTransformPoint(bottomPoint).y;
                    block.SetVector(ClipRectId, new Vector4(-10000f, Mathf.Min(yt, yb), 10000f, Mathf.Max(yt, yb)));
                }
                else { block.SetVector(ClipTopId, planeTop); block.SetVector(ClipBottomId, planeBottom); }
                r.SetPropertyBlock(block);
            }
        }

        static void UseClipMaterial(TextMeshPro text)
        {
            var shared = text.fontSharedMaterial;
            if (shared == null) return;
            if (!clipText.TryGetValue(shared, out var clip) || clip == null)
            {
                clip = new Material(shared) { name = shared.name + " (zine scroll clip)" };
                clip.EnableKeyword("UNITY_UI_CLIP_RECT");
                clipText[shared] = clip;
            }
            text.fontSharedMaterial = clip;
        }

        void PlaceBar()
        {
            if (barThumb == null) return;
            float h = top - bottom, travel = h - barTrack, t = MaxOffset > 0f ? offset / MaxOffset : 0f;
            var at = barThumb.localPosition;
            at.y = top - barTrack * .5f - travel * t;
            barThumb.localPosition = at;
        }
    }
}
#endif
