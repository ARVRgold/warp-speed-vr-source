#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using Ashfall.Integration.Playable.UI.Zine;

namespace Ashfall.Integration.Playable.Input
{
    /// <summary>
    /// 0.5.1: the wheel in the look of the game: torn paper wedges on black, masking tape, Anton in the middle. Same size, same eight sectors, same hand movement.
    /// What you point at turns gold, comes toward you and grows; its name and its rounds stand in the middle, where the eyes are. All of it is three meshes (paper, marks, letters) and the pictures.
    /// </summary>
    public sealed partial class R23WeaponWheel
    {
        const int Above = 40; /* over everything the visor shows */ const float Rest = .215f, Popped = .236f, Pop = 1.36f, Hub = .100f;
        readonly Ink paper = new Ink(), marks = new Ink(); readonly Type51 letters = new Type51(); Mesh paperMesh, marksMesh, lettersMesh; TextMeshPro typesetter; readonly float[] popped = new float[R23WeaponWheelRules.MaximumSlots];
        bool paperStale, lettersStale, counted; int drawn = -2;

        int SlotAt(int sector) { return sector < 0 || utilities && (sector == 3 || sector == 4) ? -1 : R23WeaponWheelRules.SlotForSector(sector); }

        void InitializeLook()
        {
            Layer("Paper", 4120, null, out paperMesh); Layer("Marks", 4121, null, out marksMesh); var print = new Material(ZineFonts.HudMaterial(ZineFont.Anton)) { name = "Wheel letters", renderQueue = 4126 }; owned.Add(print); Layer("Letters", 4126, print, out lettersMesh);
            typesetter = ZineText.Create(root, "Typesetter", "", ZineFont.Anton, 1f, 1f, Color.white, 2f, hud: true); typesetter.overflowMode = TextOverflowModes.Overflow; typesetter.GetComponent<MeshRenderer>().enabled = false;
            pointer = new GameObject("Source clamped wheel pointer").transform; pointer.SetParent(root, false); var dot = new Ink(); dot.Disc(Vector2.zero, .0115f, ZineTheme.Toner, 20); dot.Disc(Vector2.zero, .0075f, ZineTheme.Pink, 16); Mesh dots; Layer("Pointer", 4127, null, out dots).SetParent(pointer, false); dot.Write(dots); pointer.gameObject.SetActive(false);
        }
        Transform Layer(string label, int queue, Material material, out Mesh mesh)
        {
            if (material == null) { material = new Material(ZineMaterials.HudInk) { name = "Wheel " + label, renderQueue = queue }; owned.Add(material); }
            mesh = new Mesh { name = "Wheel " + label }; mesh.MarkDynamic(); return Shape(label, mesh, material, root);
        }

        /// <summary>Drawn anew only when something on it changed: pointing somewhere else redraws the marks and the letters, never the paper.</summary>
        void UpdateHighlight()
        {
            if (!Ready && drawn != -2) return; if (stale) Refresh(); Pops(); int now = state.HighlightedSector; if (!Active && drawn != -2) { drawn = -1; lettersStale = true; return; }
            if (counted) { counted = false; lettersStale = true; } if (paperStale) { paperStale = false; DrawPaper(); lettersStale = true; } if (now == drawn && !lettersStale) return; drawn = now; lettersStale = false; DrawMarks(now); DrawLetters(now);
        }
        /// <summary>The picture pointed at comes out of the wheel within a tenth of a second.</summary>
        void Pops()
        {
            int slot = SlotAt(state.HighlightedSector); for (int i = 0; i < cards.Length; i++)
            {
                if (cards[i] == null) continue; var row = state.Slot(i); float to = Active && i == slot && row != null && row.CanEquip ? 1f : 0f; if (popped[i] == to && cards[i].localScale.x > 0f && !paperStale) continue; popped[i] = Active ? Mathf.MoveTowards(popped[i], to, Time.unscaledDeltaTime * 11f) : to;
                float k = Mathf.SmoothStep(0f, 1f, popped[i]); int s = R23WeaponWheelRules.SectorForSlot(i); cards[i].localPosition = At(s, Mathf.Lerp(RestAt(s), Popped, k)) + Vector3.back * (.004f * k); cards[i].localScale = Vector3.one * Mathf.Lerp(FitAt(s), Pop * .5f * (1f + FitAt(s)), k);
            }
        }
        /// <summary>The queue decides what lies on top: the picture pointed at over its neighbors.</summary>
        static Color IconInk(string id, int stars) { return !R23InventoryPresentation.Tiered(id) ? Color.white : stars > 1 ? Color.Lerp(Hex(R23InventoryPresentation.RarityColor(stars)), ZineTheme.Toner, .35f) : ZineTheme.Toner; }
        /// <summary>Where the rounds of a wedge stand: at its rim, clear of the picture and inside the paper.</summary>
        static Vector2 LabelAt(int sector) { return sector == 2 ? new Vector2(.258f, -.057f) : sector == 6 ? new Vector2(-.258f, -.057f) : (Vector2)At(sector, sector % 4 == 0 ? .303f : .295f); }
        /// <summary>The picture lies a little nearer to the middle where the label stands outside of it, and is smaller where the wedge is narrow for something lying across.</summary>
        static float RestAt(int sector) { return sector == 2 || sector == 6 ? Rest : .200f; } static float FitAt(int sector) { return sector == 2 || sector == 6 ? 1f : sector % 4 == 0 ? .82f : .93f; }

        // ---------------------------------------------------------------- paper: what stays while the wheel is open

        void DrawPaper()
        {
            paper.Clear(); var dice = new System.Random(51); float R() { return (float)dice.NextDouble(); }
            // One black sheet under everything, torn round the edge: the fight shines through it a little.
            paper.Torn(Vector2.zero, .354f, .007f, 96, ZineTheme.WithAlpha(ZineTheme.Toner, .80f), dice);
            for (int s = 0; s < 8; s++)
            {
                int slot = SlotAt(s); bool tool = slot < 0, locked = slot >= state.Capacity; var row = slot >= 0 ? state.Slot(slot) : null; float middle = 90f - s * 45f, a = middle * Mathf.Deg2Rad; var way = new Vector2(Mathf.Cos(a), Mathf.Sin(a)); var side = new Vector2(-way.y, way.x); float tone = .97f + .05f * R(), tilt = (R() - .5f) * 1.6f;
                if (row == null && !tool)
                {
                    // Nothing here: the bare black sheet with a rim of printed dots; behind a lock two strips of tape.
                    for (int i = 0; i < 9; i++) { float b = (middle - 17f + i * 4.25f) * Mathf.Deg2Rad; paper.Disc(new Vector2(Mathf.Cos(b), Mathf.Sin(b)) * .322f, .0032f, ZineTheme.WithAlpha(ZineTheme.Faded, locked ? .35f : .7f), 8); }
                    if (locked) { var at = way * Rest; foreach (float turn in new[] { 40f, -47f }) { var d = Turn(way, turn + 8f * R()) * .052f; paper.Tape(at - d, at + d, .020f, ZineTheme.WithAlpha(ZineTheme.MaskTapeShown, .42f), dice); } }
                    continue;
                }
                var sheet = tool ? ZineTheme.MaskTapeShown : ZineTheme.PaperShown; sheet = new Color(sheet.r * tone, sheet.g * tone, sheet.b * tone, 1f);
                paper.Wedge(middle + tilt, 20.6f, .111f, .341f, sheet, dice, Vector2.zero);
                // Printed dots at the rim, smaller toward the middle.
                for (int k = 0; k < 4; k++) for (int i = 0; i < 17; i++) { float b = (middle - 17.4f + (i + (k & 1) * .5f) * 2.1f) * Mathf.Deg2Rad, far = .3295f - k * .0095f; paper.Disc(new Vector2(Mathf.Cos(b), Mathf.Sin(b)) * far, .0044f - k * .00095f, ZineTheme.WithAlpha(ZineTheme.Toner, .20f), 6); }
                if (tool && s == 3) { var at = way * .225f; paper.Strip(at + Vector2.down * .042f, at + Vector2.up * .042f, .024f, ZineTheme.StampRed); paper.Strip(at + Vector2.left * .042f, at + Vector2.right * .042f, .024f, ZineTheme.StampRed); }
                // A strip of tape holds it; a pink one: this is what you have in the hand.
                { bool mine = row != null && row.Equipped; var at = way * .343f + side * ((R() - .5f) * .05f); var d = Turn(mine ? side : way, (R() - .5f) * 26f) * (mine ? .040f : .021f); paper.Tape(at - d, at + d, mine ? .021f : .025f, mine ? ZineTheme.Pink : ZineTheme.WithAlpha(ZineTheme.MaskTapeShown, .93f), dice); }
            }
            paper.Torn(Vector2.zero, Hub + .0045f, .002f, 48, ZineTheme.PaperShown, dice); paper.Torn(Vector2.zero, Hub - .001f, .0015f, 48, ZineTheme.Toner, dice); paper.Write(paperMesh);
        }
        static Vector2 Turn(Vector2 v, float degrees) { float a = degrees * Mathf.Deg2Rad, c = Mathf.Cos(a), s = Mathf.Sin(a); return new Vector2(v.x * c - v.y * s, v.x * s + v.y * c); }

        // ---------------------------------------------------------------- marks: what you point at

        void DrawMarks(int sector)
        {
            marks.Clear(); int slot = SlotAt(sector); var row = slot >= 0 && slot < state.Capacity ? state.Slot(slot) : null; bool tool = sector >= 0 && slot < 0, on = tool || row != null && row.CanEquip;
            if (on) { var dice = new System.Random(sector + 7); marks.Wedge(90f - sector * 45f, 22.2f, .108f, .364f, ZineTheme.Pink, dice, new Vector2(.0055f, -.0055f)); marks.Wedge(90f - sector * 45f, 22.0f, .108f, .362f, ZineTheme.Gold, new System.Random(sector + 7), Vector2.zero); if (tool && sector == 3) { var at = (Vector2)At(3, .235f); marks.Strip(at + Vector2.down * .054f, at + Vector2.up * .054f, .031f, ZineTheme.StampRed); marks.Strip(at + Vector2.left * .054f, at + Vector2.right * .054f, .031f, ZineTheme.StampRed); } }
            else { float d = .030f; marks.Strip(new Vector2(-d, -d), new Vector2(d, d), .013f, ZineTheme.PaperShown); marks.Strip(new Vector2(-d, d), new Vector2(d, -d), .013f, ZineTheme.PaperShown); }
            if (row != null && row.Stars > 1 && R23InventoryPresentation.Tiered(row.WeaponId)) { var ink = Hex(R23InventoryPresentation.RarityColor(row.Stars)); for (int i = 0; i < row.Stars; i++) marks.Star(new Vector2((i - (row.Stars - 1) * .5f) * .021f, .074f), .0105f, ink); }
            // The rounds stand on small black labels, as pressed with a label maker; red when nothing is left.
            for (int i = 0; i < state.Capacity && i < cards.Length; i++) { var s = state.Slot(i); string says = s == null || i == slot && on ? "" : Little(s); if (says == "") continue; var at = LabelAt(R23WeaponWheelRules.SectorForSlot(i)); var half = new Vector2(.0085f + .0052f * says.Length, 0f); marks.Tape(at - half, at + half, .0295f, s.Empty ? ZineTheme.StampRed : ZineTheme.Toner, new System.Random(i)); }
            marks.Write(marksMesh);
        }

        // ---------------------------------------------------------------- letters

        void DrawLetters(int sector)
        {
            letters.Clear(); int pointed = SlotAt(sector); for (int i = 0; i < state.Capacity && i < cards.Length; i++)
            {
                var row = state.Slot(i); if (row == null || i == pointed && row.CanEquip) continue; string says = Little(row); if (says == "") continue; letters.Set(typesetter, says, LabelAt(R23WeaponWheelRules.SectorForSlot(i)), .0185f, .012f * says.Length + .004f, ZineTheme.PaperShown, 0f);
            }
            var held = pointed >= 0 && pointed < state.Capacity ? state.Slot(pointed) : null; string name = held != null ? held.Label.Replace("\u2605", "").Trim() : !utilities ? "" : sector == 4 ? "BACKPACK" : sector == 3 ? "REVIVE PADDLES" : ""; if (name == "") { letters.Write(lettersMesh); return; }
            // One line if it is short, two otherwise: broken where the halves come out most alike.
            string first = name, second = ""; if (name.Length > 10) { int best = -1; for (int i = 1; i < name.Length - 1; i++) if (name[i] == ' ' || name[i] == '-') if (best < 0 || Mathf.Abs(i - name.Length / 2) < Mathf.Abs(best - name.Length / 2)) best = i; if (best > 0) { first = name.Substring(0, name[best] == '-' ? best + 1 : best); second = name.Substring(best + 1); } }
            string count = held == null ? "" : held.Empty ? "EMPTY" : Big(held); bool low = count != ""; float y = low ? .022f : 0f;
            if (second == "") letters.Set(typesetter, first, new Vector2(0f, y), .034f, .166f, ZineTheme.PaperShown, 0f); else { letters.Set(typesetter, first, new Vector2(0f, y + .0195f), .028f, .160f, ZineTheme.PaperShown, 0f); letters.Set(typesetter, second, new Vector2(0f, y - .0165f), .028f, .172f, ZineTheme.PaperShown, 0f); }
            if (low) letters.Set(typesetter, count, new Vector2(0f, second == "" ? -.034f : -.044f), .032f, .140f, held.Empty ? ZineTheme.Enemy : ZineTheme.Gold, 0f); letters.Write(lettersMesh);
        }
        static string Little(R23WeaponWheelSlot row) { return row.Empty ? "EMPTY" : row.Rounds >= 0 ? row.Reserve >= 0 ? row.Rounds + "/" + row.Reserve : row.Rounds.ToString() : row.Count > 1 ? "x" + row.Count : ""; }
        static string Big(R23WeaponWheelSlot row) { return row.Rounds >= 0 && row.Reserve >= 0 ? row.Rounds + " / " + row.Reserve : row.Rounds >= 0 ? row.Rounds.ToString() : row.Count > 1 ? "x" + row.Count : ""; }

        // ---------------------------------------------------------------- scissors and glue

        /// <summary>Flat colored shapes in one mesh, drawn in the order they come.</summary>
        sealed class Ink
        {
            readonly List<Vector3> at = new List<Vector3>(4096); readonly List<Color> ink = new List<Color>(4096); readonly List<int> order = new List<int>(12288);
            internal void Clear() { at.Clear(); ink.Clear(); order.Clear(); }
            internal void Write(Mesh mesh) { mesh.Clear(); if (at.Count > 65000) mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32; mesh.SetVertices(at); mesh.SetColors(ink); mesh.SetTriangles(order, 0); mesh.RecalculateBounds(); }
            int Add(Vector2 p, Color c) { at.Add(new Vector3(p.x, p.y, -.010f)); ink.Add(c); return at.Count - 1; }
            void Tri(int a, int b, int c) { order.Add(a); order.Add(b); order.Add(c); }
            internal void Disc(Vector2 middle, float radius, Color c, int n) { int m = Add(middle, c); for (int i = 0; i < n; i++) { float a = i * Mathf.PI * 2f / n; Add(middle + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * radius, c); } for (int i = 0; i < n; i++) Tri(m, m + 1 + (i + 1) % n, m + 1 + i); }
            /// <summary>A disc torn by hand.</summary>
            internal void Torn(Vector2 middle, float radius, float deep, int n, Color c, System.Random dice) { int m = Add(middle, c); for (int i = 0; i < n; i++) { float a = i * Mathf.PI * 2f / n, r = radius - deep * (.55f * (float)dice.NextDouble() + .45f * (.5f + .5f * Mathf.Sin(a * 9f + 1.3f))); Add(middle + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * r, c); } for (int i = 0; i < n; i++) Tri(m, m + 1 + (i + 1) % n, m + 1 + i); }
            /// <summary>A piece of the wheel, middle and half its width in degrees, torn on all sides.</summary>
            internal void Wedge(float middle, float half, float low, float high, Color c, System.Random dice, Vector2 off)
            {
                const int Wide = 14, Deep = 5; int start = at.Count; float slack = .0035f; for (int k = 0; k <= Deep; k++) for (int i = 0; i <= Wide; i++)
                    {
                        float r = Mathf.Lerp(low, high, k / (float)Deep), side = (i == 0 ? 1f : i == Wide ? -1f : 0f) * slack * (float)dice.NextDouble() / r; if (k == Deep) r -= .0075f * (float)dice.NextDouble(); else if (k == 0) r += .003f * (float)dice.NextDouble();
                        // The gap to the next piece is as wide outside as inside.
                        float edge = half * Mathf.Deg2Rad - .0022f / r, a = middle * Mathf.Deg2Rad - edge + 2f * edge * i / Wide + side; Add(new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * r + off, c);
                    }
                for (int k = 0; k < Deep; k++) for (int i = 0; i < Wide; i++) { int p = start + k * (Wide + 1) + i, q = p + Wide + 1; Tri(p, p + 1, q); Tri(p + 1, q + 1, q); }
            }
            internal void Strip(Vector2 a, Vector2 b, float wide, Color c) { var d = (b - a).normalized; var s = new Vector2(-d.y, d.x) * (wide * .5f); int m = Add(a - s, c); Add(a + s, c); Add(b + s, c); Add(b - s, c); Tri(m, m + 1, m + 2); Tri(m, m + 2, m + 3); }
            /// <summary>A strip of tape: straight along, ragged at both ends.</summary>
            internal void Tape(Vector2 a, Vector2 b, float wide, Color c, System.Random dice)
            {
                var d = (b - a).normalized; var s = new Vector2(-d.y, d.x); const int N = 5; int m = at.Count; for (int i = 0; i <= N; i++) { float t = (i / (float)N - .5f) * wide; Add(a + s * t - d * (.004f * (float)dice.NextDouble()), c); Add(b + s * t + d * (.004f * (float)dice.NextDouble()), c); } for (int i = 0; i < N; i++) { int p = m + i * 2; Tri(p, p + 2, p + 1); Tri(p + 1, p + 2, p + 3); }
            }
            internal void Star(Vector2 middle, float radius, Color c) { int m = Add(middle, c); for (int i = 0; i < 10; i++) { float a = Mathf.PI * .5f + i * Mathf.PI / 5f; Add(middle + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * (i % 2 == 0 ? radius : radius * .45f), c); } for (int i = 0; i < 10; i++) Tri(m, m + 1 + (i + 1) % 10, m + 1 + i); }
        }

        /// <summary>Several lines of one face in one mesh: TextMeshPro sets each line once, its letters are moved to where they belong.</summary>
        sealed class Type51
        {
            readonly List<Vector3> at = new List<Vector3>(512); readonly List<Color32> ink = new List<Color32>(512); readonly List<Vector4> first = new List<Vector4>(512); readonly List<Vector2> second = new List<Vector2>(512); readonly List<int> order = new List<int>(768);
            internal void Clear() { at.Clear(); ink.Clear(); first.Clear(); second.Clear(); order.Clear(); }
            /// <summary>cap: height of the capitals; most: the widest the line may get, a longer one is set smaller.</summary>
            internal void Set(TextMeshPro set, string line, Vector2 middle, float cap, float most, Color color, float turn)
            {
                const float Unit = .03f; set.color = Color.white; set.fontSize = Unit / (.1f * ZineFonts.CapRatio(set.font)); set.text = line; set.ForceMeshUpdate(true, true); var info = set.textInfo; if (info.meshInfo == null || info.meshInfo.Length == 0) return; var m = info.meshInfo[0]; int letters = 0; float l = float.PositiveInfinity, r = float.NegativeInfinity, b = float.PositiveInfinity;
                for (int i = 0; i < info.characterCount; i++) { var c = info.characterInfo[i]; if (!c.isVisible) continue; letters++; l = Mathf.Min(l, c.bottomLeft.x); r = Mathf.Max(r, c.topRight.x); b = Mathf.Min(b, c.baseLine); } if (letters == 0) return;
                float k = Mathf.Min(cap / Unit, most / Mathf.Max(.0001f, r - l)); var from = new Vector2((l + r) * .5f, b + Unit * .5f); Color32 dye = color; float a = turn * Mathf.Deg2Rad, cos = Mathf.Cos(a), sin = Mathf.Sin(a);
                for (int i = 0; i < info.characterCount; i++)
                {
                    var c = info.characterInfo[i]; if (!c.isVisible) continue; int start = at.Count; for (int n = 0; n < 4; n++) { int v = c.vertexIndex + n; var p = ((Vector2)m.vertices[v] - from) * k; at.Add(new Vector3(middle.x + p.x * cos - p.y * sin, middle.y + p.x * sin + p.y * cos, -.0102f)); var uv = m.uvs0[v]; uv.w *= k; first.Add(uv); second.Add(m.uvs2[v]); ink.Add(dye); }
                    order.Add(start); order.Add(start + 1); order.Add(start + 2); order.Add(start + 2); order.Add(start + 3); order.Add(start);
                }
            }
            internal void Write(Mesh mesh) { mesh.Clear(); if (at.Count == 0) return; mesh.SetVertices(at); mesh.SetColors(ink); mesh.SetUVs(0, first); mesh.SetUVs(1, second); mesh.SetTriangles(order, 0); mesh.RecalculateBounds(); }
        }
    }
}
#endif
