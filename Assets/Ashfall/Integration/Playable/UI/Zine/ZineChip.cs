#if UNITY_6000_0_OR_NEWER
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI.Zine
{
    /// <summary>
    /// The basic button: a label strip. Idle paper-dark with toner text. Hover lifts 8 mm and a pink marker circle draws
    /// round it. Pressed pushes 4 mm. Disabled: faded and struck through, no lift, still pointable (hover shows why).
    /// Chosen: the pink ring stays and a toner tick sits in the corner.
    /// </summary>
    public sealed class ZineChip : ZineControl
    {
        TextMeshPro caption, why;
        MeshRenderer strip, strike, tick;
        ZineMarkerRing ring;
        string label;

        public static ZineChip Create(Transform parent, string label, Vector2 size, ZineZone zone, int seed = 1)
        {
            var go = new GameObject("Chip " + label);
            go.layer = parent.gameObject.layer;
            go.transform.SetParent(parent, false);
            var chip = go.AddComponent<ZineChip>();
            chip.Size = size; chip.Zone = zone; chip.Seed = seed; chip.label = label;
            chip.Build();
            return chip;
        }

        void Build()
        {
            BuildFace();
            var shadow = Part(face, "Shadow", Size, ZineEdge.Tape, ZineTheme.Shadow, .0012f, Seed, -1);
            shadow.transform.localPosition = new Vector3(Deg(.25f), -Deg(.25f), .0012f);
            strip = Part(face, "Strip", Size, ZineEdge.Tape, ZineTheme.PaperDarkShown, 0f, Seed);
            caption = Label(face, "Caption", label, ZineFont.BarlowBold, ZineTheme.MenuText, ZineTheme.Toner, Size.x * .86f, new Vector3(0, 0, -.0006f));
            strike = Bar(face, "Strike-through", new Vector2(Size.x * .9f, Deg(.18f)), new Vector3(0, 0, -.0009f), ZineTheme.Toner, 3);
            strike.transform.localRotation = Quaternion.Euler(0, 0, -3f);
            float t = Deg(1.1f);
            tick = Bar(face, "Chosen tick", new Vector2(t, t), new Vector3(Size.x * .5f - t * .7f, Size.y * .5f - t * .7f, -.0008f), ZineTheme.Toner, 3);
            tick.transform.localRotation = Quaternion.Euler(0, 0, 45f);
            ring = new ZineMarkerRing(face, new Vector2(Size.x * .5f + Deg(.9f), Size.y * .5f + Deg(.9f)), Deg(.35f), -.001f, Seed, ZineTheme.Pink);
            why = Label(transform, "Why disabled", "", ZineFont.BarlowSemiBold, ZineTheme.FloorText * 1.15f, ZineTheme.Toner, Size.x * 1.6f, new Vector3(0, -Size.y * .5f - Deg(1.3f), -.001f));
            Part(why.transform, "Why backing", new Vector2(Size.x * 1.6f, Deg(1.9f)), ZineEdge.Tape, ZineTheme.MaskTapeShown, .0004f, Seed + 3);
            ShowState(ZineState.Idle);
        }

        /// <summary>Makes room for a picture beside the words.</summary>
        public void ShiftCaption(float x) { var p = caption.transform.localPosition; caption.transform.localPosition = new Vector3(x, p.y, p.z); }
        public void SetLabel(string value) { label = value; ZineText.Set(caption, value); }

        protected override void Apply()
        {
            if (strip == null) return;
            bool disabled = State == ZineState.Disabled;
            Recolour(strip, Size, Seed, ZineEdge.Tape, disabled ? ZineTheme.OffShown : ZineTheme.PaperDarkShown);
            // Disabled = a faded photocopy: grey ink, struck through.
            caption.color = disabled ? ZineTheme.OffInk : ZineTheme.Toner;
            strike.enabled = disabled;
            tick.enabled = State == ZineState.Chosen;
            bool showWhy = disabled && PointedAt && DisabledReason.Length > 0;
            ZineText.Set(why, showWhy ? DisabledReason : "");
            why.gameObject.SetActive(showWhy);
        }

        protected override void Animate()
        {
            if (ring == null) return;
            float draw = State == ZineState.Chosen ? 1f : (State == ZineState.Hover || State == ZineState.Pressed) ? hoverT : 0f;
            ring.Draw(draw);
        }

        void OnDestroy() { if (ring != null) ring.Destroy(); }
    }
}
#endif
