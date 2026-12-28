#if UNITY_6000_0_OR_NEWER
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI.Zine
{
    /// <summary>
    /// Die-cut choice (mode, outfit, skin, toggle). Idle: flat with a slight curl. Hover: one corner peels up. Pressed:
    /// slaps down. Disabled: faded and crossed. Chosen: slapped flat with a toner stamp (WEARING / ON).
    /// </summary>
    public sealed class ZineSticker : ZineControl
    {
        public string StampText = "ON";
        public Color Ink = ZineTheme.Gold;
        TextMeshPro caption;
        MeshRenderer sticker, peel, crossA, crossB;
        ZineStamp stamp;
        string label;

        public static ZineSticker Create(Transform parent, string label, Vector2 size, ZineZone zone, Color ink, string stamp = "ON", int seed = 1)
        {
            var go = new GameObject("Sticker " + label);
            go.layer = parent.gameObject.layer;
            go.transform.SetParent(parent, false);
            var s = go.AddComponent<ZineSticker>();
            s.Size = size; s.Zone = zone; s.Seed = seed; s.label = label; s.Ink = ink; s.StampText = stamp;
            s.Build();
            return s;
        }

        void Build()
        {
            BuildFace();
            var shadow = Part(face, "Shadow", Size, ZineEdge.Clean, ZineTheme.Shadow, .0012f, Seed, -1);
            shadow.transform.localPosition = new Vector3(Deg(.2f), -Deg(.2f), .0012f);
            // Die-cut: a white kiss-cut border around the printed ink.
            Part(face, "Die-cut border", Size, ZineEdge.Clean, ZineTheme.PaperShown, .0002f, Seed);
            sticker = Part(face, "Sticker ink", Size - Vector2.one * Deg(.45f), ZineEdge.Clean, Ink, 0f, Seed, 1);
            caption = Label(face, "Caption", label, ZineFont.Anton, ZineTheme.RowTitle, ZineTheme.Toner, Size.x * .84f, new Vector3(0, 0, -.0006f));
            // Peeled corner: a paper-back triangle at the top right, shown on hover.
            float c = Mathf.Min(Size.x, Size.y) * .32f;
            var mesh = new Mesh { name = "Zine sticker peel" };
            mesh.vertices = new[] { new Vector3(0, 0, 0), new Vector3(-c, 0, 0), new Vector3(0, -c, 0) };
            mesh.colors = new[] { ZineTheme.PaperDarkShown, ZineTheme.PaperDarkShown, ZineTheme.Lit(ZineTheme.Faded) };
            mesh.triangles = new[] { 0, 2, 1 };
            mesh.RecalculateBounds();
            peel = TornMesh.Attach(face, "Peel", mesh, ZineMaterials.World, -.0012f, 4); TornMesh.Owns(peel, mesh);
            peel.transform.localPosition = new Vector3(Size.x * .5f, Size.y * .5f, -.0012f);
            float d = Mathf.Sqrt(Size.x * Size.x + Size.y * Size.y);
            crossA = Bar(face, "Cross A", new Vector2(d * .9f, Deg(.2f)), new Vector3(0, 0, -.0003f), ZineTheme.Lit(ZineTheme.Faded), 2);
            crossA.transform.localRotation = Quaternion.Euler(0, 0, Mathf.Atan2(Size.y, Size.x) * Mathf.Rad2Deg);
            crossB = Bar(face, "Cross B", new Vector2(d * .9f, Deg(.2f)), new Vector3(0, 0, -.0003f), ZineTheme.Lit(ZineTheme.Faded), 2);
            crossB.transform.localRotation = Quaternion.Euler(0, 0, -Mathf.Atan2(Size.y, Size.x) * Mathf.Rad2Deg);
            stamp = ZineStamp.CreateScrap(face, StampText, Zone, 1.15f, Seed + 5, ZineTheme.Toner);
            stamp.transform.localPosition = new Vector3(Size.x * .5f - stamp.Box.x * .35f, -Size.y * .5f - stamp.Box.y * .2f, -.0015f);
            ShowState(ZineState.Idle);
        }

        protected override void Apply()
        {
            if (sticker == null) return;
            bool disabled = State == ZineState.Disabled;
            Recolour(sticker, Size - Vector2.one * Deg(.45f), Seed, ZineEdge.Clean, disabled ? ZineTheme.OffShown : Ink);
            caption.color = disabled ? ZineTheme.OffInk : ZineTheme.Toner;
            crossA.enabled = crossB.enabled = disabled;
            stamp.gameObject.SetActive(State == ZineState.Chosen);
        }

        protected override void Animate()
        {
            if (face == null) return;
            bool chosen = State == ZineState.Chosen;
            // Idle curl 1.5 degrees; chosen = slapped flat; pressed = slapped down (slightly smaller).
            float curl = chosen ? 0f : 1.5f;
            face.localRotation = Quaternion.Euler(-curl, curl * .6f, 0);
            float slap = 1f - .03f * pressT;
            face.localScale = new Vector3(slap, slap, 1f);
            peel.enabled = State == ZineState.Hover && hoverT > .05f;
            peel.transform.localScale = Vector3.one * Mathf.SmoothStep(0, 1, hoverT);
        }

        protected override void OnActivated(int hand) { ZineFeedback.Play(ZineCue.StickerWear, hand); }
    }
}
#endif
