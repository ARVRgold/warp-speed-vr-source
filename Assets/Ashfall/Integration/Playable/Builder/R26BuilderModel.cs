#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Builder
{
    // r24 BUILDER: the data of one creation. A creation is a set of primitive pieces laid over a catalog map
    // (the base map); it is never a map of its own, so every existing map system keeps working when it is played.
    // Everything here is plain data plus an undo history: no scene objects, so the same code runs in CPU checks.
    public enum R26BuilderShape { Cube = 0, Ramp = 1, Roof = 2, Cylinder = 3, Cone = 4, Pyramid = 5, Sphere = 6, Dome = 7 }
    public enum R26BuilderFinish { Matte = 0, Satin = 1, Metal = 2, Glow = 3 }

    [Serializable]
    public sealed class R26BuilderPiece
    {
        public int id, shape, color, finish, group;
        public int stock, stockMaterial; // Zero selects the original primitive or its original surface.
        public string paint;
        public bool ghost;                      // decoration only: no collision when the map is played
        public float px, py, pz;                // centre, metres, local to the map root
        public float qx, qy, qz, qw = 1;        // rotation
        public float sx = 1, sy = 1, sz = 1;    // full size in metres; every shape fills a 1 x 1 x 1 box at size one

        public Vector3 Position { get { return new Vector3(px, py, pz); } set { px = value.x; py = value.y; pz = value.z; } }
        public Vector3 Size { get { return new Vector3(sx, sy, sz); } set { sx = value.x; sy = value.y; sz = value.z; } }
        public Quaternion Rotation
        {
            get { var q = new Quaternion(qx, qy, qz, qw); float m = qx * qx + qy * qy + qz * qz + qw * qw; return m < 1e-6f ? Quaternion.identity : q.normalized; }
            set { qx = value.x; qy = value.y; qz = value.z; qw = value.w; }
        }
        public R26BuilderShape Shape { get { return (R26BuilderShape)Mathf.Clamp(shape, 0, R26BuilderRules.ShapeCount - 1); } }
        public R26BuilderPiece Clone() { return (R26BuilderPiece)MemberwiseClone(); }
        public bool SameAs(R26BuilderPiece o)
        {
            return o != null && id == o.id && stock == o.stock && stockMaterial == o.stockMaterial && shape == o.shape && color == o.color && finish == o.finish && group == o.group && ghost == o.ghost && paint == o.paint
                && px == o.px && py == o.py && pz == o.pz && qx == o.qx && qy == o.qy && qz == o.qz && qw == o.qw && sx == o.sx && sy == o.sy && sz == o.sz;
        }
        // Half extents of the world-axis box that holds the rotated piece.
        public Vector3 WorldHalfExtents()
        {
            var m = Matrix4x4.Rotate(Rotation); Vector3 h = Size * .5f;
            return new Vector3(Mathf.Abs(m.m00) * h.x + Mathf.Abs(m.m01) * h.y + Mathf.Abs(m.m02) * h.z,
                               Mathf.Abs(m.m10) * h.x + Mathf.Abs(m.m11) * h.y + Mathf.Abs(m.m12) * h.z,
                               Mathf.Abs(m.m20) * h.x + Mathf.Abs(m.m21) * h.y + Mathf.Abs(m.m22) * h.z);
        }
    }

    [Serializable]
    public sealed class R26BuilderDocument
    {
        public int version = 1;
        public string name = "", baseMap = R26BuilderRules.DefaultBaseMap, savedUtc = "";
        public R26BuilderPiece[] pieces = new R26BuilderPiece[0];
    }

    public static class R26BuilderRules
    {
        public const int ShapeCount = 8, FinishCount = 4, MaxPieces = 600, UndoDepth = 64, MaxId = 1000000000;
        public const string DefaultBaseMap = World.R23MapCatalog.DefaultId;
        public const float MinSize = .05f, MaxSize = 200f, MaxCoordinate = 20000f;
        public static readonly string[] ShapeNames = { "CUBE", "RAMP", "ROOF", "CYLINDER", "CONE", "PYRAMID", "SPHERE", "DOME" };
        public static readonly string[] FinishNames = { "MATTE", "SATIN", "METAL", "GLOW" };
        public static readonly float[] GridSteps = { .05f, .1f, .25f, .5f, 1f, 2f };
        public static readonly float[] AngleSteps = { 5f, 15f, 45f, 90f };
        // sRGB palette, original to Ashfall: four rows of six (neutrals, warm, cool, vivid accents).
        public static readonly string[] PaletteHex =
        {
            "F2EEE6","BDB8AE","7D7F86","4A4E57","25282E","101216",
            "E8D2A6","C99A5B","8A5A32","A63D2F","E0662B","F2B33D",
            "9CCB6B","3F8F4E","2F6F66","39C6B8","3E9BFF","2B4C9B",
            "7A52C7","D05BB2","E5484D","FFD84A","FF8A3D","FFFFFF",
        };
        public static int PaletteCount { get { return PaletteHex.Length; } }
        public static Color PaletteColor(int index)
        {
            Color c; index = Mathf.Clamp(index, 0, PaletteHex.Length - 1);
            return ColorUtility.TryParseHtmlString("#" + PaletteHex[index], out c) ? c : Color.white;
        }
        // x = metallic, y = smoothness, z = glow.
        public static Vector3 FinishSurface(int finish)
        {
            switch (Mathf.Clamp(finish, 0, FinishCount - 1))
            {
                case 1: return new Vector3(0, .62f, 0);
                case 2: return new Vector3(.9f, .72f, 0);
                case 3: return new Vector3(0, .3f, 1);
                default: return new Vector3(0, .18f, 0);
            }
        }
        static bool Finite(float v) { return !Single.IsNaN(v) && !Single.IsInfinity(v); }
        // Makes any piece read from disk or the network safe to build; returns false when it cannot be repaired.
        public static bool Sanitize(R26BuilderPiece p)
        {
            if (p == null || p.stock < 0 || p.stock > R242Stock.PieceCount || p.stockMaterial < 0 || p.stockMaterial > R242Stock.SurfaceCount) return false;
            if (!Finite(p.px) || !Finite(p.py) || !Finite(p.pz) || !Finite(p.qx) || !Finite(p.qy) || !Finite(p.qz) || !Finite(p.qw) || !Finite(p.sx) || !Finite(p.sy) || !Finite(p.sz)) return false;
            if (Mathf.Abs(p.px) > MaxCoordinate || Mathf.Abs(p.py) > MaxCoordinate || Mathf.Abs(p.pz) > MaxCoordinate) return false;
            p.shape = p.stock == 0 ? Mathf.Clamp(p.shape, 0, ShapeCount - 1) : 0; p.color = Mathf.Clamp(p.color, 0, PaletteCount - 1); p.finish = Mathf.Clamp(p.finish, 0, FinishCount - 1);
            if (p.group < 0 || p.group > MaxId) p.group = 0;
            p.sx = Mathf.Clamp(Mathf.Abs(p.sx), MinSize, MaxSize); p.sy = Mathf.Clamp(Mathf.Abs(p.sy), MinSize, MaxSize); p.sz = Mathf.Clamp(Mathf.Abs(p.sz), MinSize, MaxSize);
            p.Rotation = p.Rotation; // normalised, identity when degenerate
            return true;
        }
        public static string CleanName(string value)
        {
            var text = new System.Text.StringBuilder();
            foreach (char c in (value ?? "").ToUpperInvariant())
            {
                if (text.Length >= 24) break;
                if (c >= 'A' && c <= 'Z' || c >= '0' && c <= '9' || c == '-' || c == '_') text.Append(c);
                else if (c == ' ' && text.Length > 0 && text[text.Length - 1] != ' ') text.Append(' ');
            }
            return text.ToString().Trim();
        }
    }

    public static class R26BuilderSnap
    {
        public static float Step(float value, float step) { return step <= 0 ? value : Mathf.Round(value / step) * step; }
        public static Vector3 Point(Vector3 p, float step) { return step <= 0 ? p : new Vector3(Step(p.x, step), Step(p.y, step), Step(p.z, step)); }
        // Snaps the low corner of the piece's world box to the grid, so faces of grid-sized pieces meet exactly.
        public static Vector3 Centre(Vector3 centre, Vector3 halfExtents, float step)
        {
            if (step <= 0) return centre;
            return Point(centre - halfExtents, step) + halfExtents;
        }
        public static float Size(float value, float step)
        {
            float snapped = step <= 0 ? value : Mathf.Max(step, Step(value, step));
            return Mathf.Clamp(snapped, R26BuilderRules.MinSize, R26BuilderRules.MaxSize);
        }
        public static Quaternion Rotation(Quaternion q, float degrees)
        {
            if (degrees <= 0) return q;
            Vector3 e = q.eulerAngles;
            return Quaternion.Euler(Step(e.x, degrees), Step(e.y, degrees), Step(e.z, degrees));
        }
        public static bool AxisAligned(Quaternion q)
        {
            Vector3 e = q.eulerAngles;
            return Near90(e.x) && Near90(e.y) && Near90(e.z);
        }
        static bool Near90(float angle) { float r = Mathf.Repeat(angle, 90); return r < .01f || r > 89.99f; }
    }

    // The editable scene: pieces by id, selection-free, with an undo history of whole-piece before/after images.
    public sealed class R26BuilderScene
    {
        sealed class Delta { public int Id; public R26BuilderPiece Before, After; }
        sealed class StepRecord { public string Label; public readonly List<Delta> Deltas = new List<Delta>(); }

        readonly List<R26BuilderPiece> pieces = new List<R26BuilderPiece>();
        readonly Dictionary<int, R26BuilderPiece> byId = new Dictionary<int, R26BuilderPiece>();
        readonly List<StepRecord> undo = new List<StepRecord>(), redo = new List<StepRecord>();
        readonly Dictionary<int, R26BuilderPiece> stepBefore = new Dictionary<int, R26BuilderPiece>();
        readonly List<int> stepOrder = new List<int>();
        string stepLabel; int stepDepth, nextId = 1, nextGroup = 1;

        public string Name = "", BaseMap = R26BuilderRules.DefaultBaseMap;
        public bool Dirty { get; private set; }
        public int Count { get { return pieces.Count; } }
        public IList<R26BuilderPiece> Pieces { get { return pieces; } }
        public bool CanUndo { get { return undo.Count > 0; } }
        public bool CanRedo { get { return redo.Count > 0; } }
        public string UndoLabel { get { return undo.Count > 0 ? undo[undo.Count - 1].Label : ""; } }
        public string RedoLabel { get { return redo.Count > 0 ? redo[redo.Count - 1].Label : ""; } }
        public bool Full { get { return pieces.Count >= R26BuilderRules.MaxPieces; } }

        // View hooks. Changed fires for an added piece too (after Added); Reset means "rebuild everything".
        public event Action<R26BuilderPiece> Added, Changed;
        public event Action<int> Removed;
        public event Action Reset;

        public R26BuilderPiece Find(int id) { R26BuilderPiece p; return byId.TryGetValue(id, out p) ? p : null; }
        public int NewGroup() { return nextGroup++; }
        public void MarkSaved() { Dirty = false; }

        public void Load(R26BuilderDocument doc)
        {
            pieces.Clear(); byId.Clear(); undo.Clear(); redo.Clear(); stepBefore.Clear(); stepOrder.Clear(); stepDepth = 0; nextId = 1; nextGroup = 1;
            Name = doc == null ? "" : R26BuilderRules.CleanName(doc.name); BaseMap = doc == null || String.IsNullOrEmpty(doc.baseMap) ? R26BuilderRules.DefaultBaseMap : doc.baseMap;
            if (doc != null && doc.pieces != null)
                foreach (var source in doc.pieces)
                {
                    if (pieces.Count >= R26BuilderRules.MaxPieces) break;
                    if (source == null) continue; var p = source.Clone(); if (!R26BuilderRules.Sanitize(p)) continue;
                    if (p.id <= 0 || p.id > R26BuilderRules.MaxId || byId.ContainsKey(p.id)) { while (byId.ContainsKey(nextId)) nextId++; p.id = nextId; }
                    nextId = Math.Max(nextId, p.id + 1); nextGroup = Math.Max(nextGroup, p.group + 1);
                    pieces.Add(p); byId[p.id] = p;
                }
            Dirty = false; if (Reset != null) Reset();
        }
        public R26BuilderDocument ToDocument()
        {
            var doc = new R26BuilderDocument { name = Name, baseMap = BaseMap, savedUtc = DateTime.UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ"), pieces = new R26BuilderPiece[pieces.Count] };
            for (int i = 0; i < pieces.Count; i++) doc.pieces[i] = pieces[i].Clone();
            return doc;
        }

        // One undo step may hold many edits (a drag, a multi-piece paste). Steps nest; the outermost label wins.
        public void BeginStep(string label) { if (stepDepth++ == 0) { stepLabel = label; stepBefore.Clear(); stepOrder.Clear(); } }
        public void EndStep()
        {
            if (stepDepth == 0 || --stepDepth > 0) return;
            var record = new StepRecord { Label = stepLabel ?? "EDIT" };
            foreach (int id in stepOrder)
            {
                R26BuilderPiece before = stepBefore[id], after = Find(id);
                if (before == null && after == null) continue;
                if (before != null && after != null && before.SameAs(after)) continue;
                record.Deltas.Add(new Delta { Id = id, Before = before, After = after == null ? null : after.Clone() });
            }
            stepBefore.Clear(); stepOrder.Clear();
            if (record.Deltas.Count == 0) return;
            undo.Add(record); if (undo.Count > R26BuilderRules.UndoDepth) undo.RemoveAt(0);
            redo.Clear(); Dirty = true;
        }
        // Drops the edits of the open step and restores the pieces (a cancelled drag).
        public void CancelStep()
        {
            if (stepDepth == 0) return; stepDepth = 0;
            for (int i = stepOrder.Count - 1; i >= 0; i--) Restore(stepOrder[i], stepBefore[stepOrder[i]]);
            stepBefore.Clear(); stepOrder.Clear();
        }
        void Touch(int id) { if (stepDepth > 0 && !stepBefore.ContainsKey(id)) { var p = Find(id); stepBefore[id] = p == null ? null : p.Clone(); stepOrder.Add(id); } }

        // Adds a copy of the template with a fresh id. Null when the budget is spent or the piece is unusable.
        public R26BuilderPiece Add(R26BuilderPiece template)
        {
            if (template == null || Full) return null; var p = template.Clone(); if (!R26BuilderRules.Sanitize(p)) return null;
            bool own = stepDepth == 0; if (own) BeginStep("ADD");
            while (byId.ContainsKey(nextId)) nextId++;
            p.id = nextId++; Touch(p.id); pieces.Add(p); byId[p.id] = p;
            if (Added != null) Added(p); if (Changed != null) Changed(p);
            if (own) EndStep(); return p;
        }
        public bool Remove(int id)
        {
            var p = Find(id); if (p == null) return false;
            bool own = stepDepth == 0; if (own) BeginStep("DELETE");
            Touch(id); pieces.Remove(p); byId.Remove(id); if (Removed != null) Removed(id);
            if (own) EndStep(); return true;
        }
        // Call before changing a piece's fields in place, then Commit to publish the change to the view.
        public void Edit(int id) { Touch(id); }
        public void Commit(R26BuilderPiece p)
        {
            if (p == null || Find(p.id) != p) return;
            if (!R26BuilderRules.Sanitize(p)) { var before = stepBefore.ContainsKey(p.id) ? stepBefore[p.id] : null; if (before != null) Restore(p.id, before); return; }
            if (stepDepth == 0) Dirty = true;
            if (Changed != null) Changed(p);
        }
        public void Clear()
        {
            if (pieces.Count == 0) return;
            BeginStep("CLEAR"); for (int i = pieces.Count - 1; i >= 0; i--) Remove(pieces[i].id); EndStep();
        }

        void Restore(int id, R26BuilderPiece image)
        {
            var current = Find(id);
            if (image == null) { if (current != null) { pieces.Remove(current); byId.Remove(id); if (Removed != null) Removed(id); } return; }
            if (current == null)
            {
                var p = image.Clone(); pieces.Add(p); byId[id] = p; nextId = Math.Max(nextId, id + 1);
                if (Added != null) Added(p); if (Changed != null) Changed(p); return;
            }
            int index = pieces.IndexOf(current); var copy = image.Clone(); pieces[index] = copy; byId[id] = copy;
            if (Changed != null) Changed(copy);
        }
        public bool Undo()
        {
            if (stepDepth > 0 || undo.Count == 0) return false;
            var record = undo[undo.Count - 1]; undo.RemoveAt(undo.Count - 1);
            for (int i = record.Deltas.Count - 1; i >= 0; i--) Restore(record.Deltas[i].Id, record.Deltas[i].Before);
            redo.Add(record); Dirty = true; return true;
        }
        public bool Redo()
        {
            if (stepDepth > 0 || redo.Count == 0) return false;
            var record = redo[redo.Count - 1]; redo.RemoveAt(redo.Count - 1);
            foreach (var delta in record.Deltas) Restore(delta.Id, delta.After);
            undo.Add(record); Dirty = true; return true;
        }
    }
}
#endif
