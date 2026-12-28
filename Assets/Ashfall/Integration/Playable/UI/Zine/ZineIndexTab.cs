#if UNITY_6000_0_OR_NEWER
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI.Zine
{
    /// <summary>
    /// A folder tab on the gear clipboard (KIT, OUTFITS, PAINT). Behind: darker paper, set back. Hover: lifts. Pressed /
    /// chosen: comes to the front in full paper. A trapezoid outline so it reads as a tab, not a button.
    /// </summary>
    public sealed class ZineIndexTab : ZineControl
    {
        TextMeshPro caption;
        MeshRenderer tab;
        Mesh mesh;
        string label;

        public static ZineIndexTab Create(Transform parent, string label, Vector2 size, ZineZone zone, int seed = 1)
        {
            var go = new GameObject("Index tab " + label);
            go.layer = parent.gameObject.layer;
            go.transform.SetParent(parent, false);
            var t = go.AddComponent<ZineIndexTab>();
            t.Size = size; t.Zone = zone; t.Seed = seed; t.label = label;
            t.Build();
            return t;
        }

        void Build()
        {
            BuildFace();
            mesh = new Mesh { name = "Zine index tab" };
            float hw = Size.x * .5f, hh = Size.y * .5f, slope = Size.y * .35f;
            mesh.vertices = new[] { new Vector3(-hw, -hh, 0), new Vector3(-hw + slope, hh, 0), new Vector3(hw - slope, hh, 0), new Vector3(hw, -hh, 0) };
            mesh.triangles = new[] { 0, 1, 2, 0, 2, 3 };
            Colour(ZineTheme.PaperDarkShown);
            tab = TornMesh.Attach(face, "Tab", mesh, ZineMaterials.World, 0f, 0);
            caption = Label(face, "Caption", label, ZineFont.BarlowBold, ZineTheme.MenuText, ZineTheme.Toner, Size.x - slope * 2.2f, new Vector3(0, 0, -.0005f));
            ShowState(ZineState.Idle);
        }

        void Colour(Color c) { mesh.colors = new[] { c, c, c, c }; mesh.RecalculateBounds(); }

        protected override void Apply()
        {
            if (tab == null) return;
            bool front = State == ZineState.Chosen || State == ZineState.Pressed;
            bool disabled = State == ZineState.Disabled;
            Colour(disabled ? ZineTheme.OffShown : front ? ZineTheme.PaperShown : ZineTheme.Lit(ZineTheme.Hex(0xB8AE96)));
            caption.color = disabled ? ZineTheme.OffInk : ZineTheme.Toner;
            // Tabs behind sit back (0.15° of depth at the zone distance); the chosen one is flush with the sheet.
            float back = front ? 0f : Deg(.15f);
            tab.transform.localPosition = new Vector3(0f, 0f, back);
            caption.transform.localPosition = new Vector3(0f, 0f, back - .0005f);
        }

        void OnDestroy() { if (mesh != null) Destroy(mesh); }
    }
}
#endif
