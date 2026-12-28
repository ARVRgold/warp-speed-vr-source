#if UNITY_6000_0_OR_NEWER
using System;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI.Zine
{
    /// <summary>
    /// ◂ value ▸ lane for a setting with discrete values (borrowed from Sprayline). The value is in Anton; the arrows
    /// are drawn triangles (none of the zine fonts has ◂ ▸). Hover lifts the arrows pink; a press steps and the value
    /// flips like a page (0.18 s). ◂ ▸ only ever steps a value. Disabled: faded.
    /// </summary>
    public sealed class ZineLane : ZineControl
    {
        public string[] Values = { "OFF", "ON" };
        public int Index { get; private set; }
        public event Action<int> Changed;
        /// <summary>The arrow the laser is on (-1 / +1, 0 = the value): set by the page each frame; a press steps that way.</summary>
        public int AimedArrow;
        /// <summary>False: the ends stop (amounts); true: the values wrap (choices).</summary>
        public bool Wrap = true;
        TextMeshPro caption, value;
        MeshRenderer strip, leftArrow, rightArrow;
        float flip = 1f;
        string label;
        float share = .3f; // the caption's share of the width; the ◂ value ▸ part takes the rest

        public static ZineLane Create(Transform parent, string label, Vector2 size, ZineZone zone, string[] values, int index, int seed = 1, float captionShare = .3f)
        {
            var go = new GameObject("Lane " + label);
            go.layer = parent.gameObject.layer;
            go.transform.SetParent(parent, false);
            var lane = go.AddComponent<ZineLane>();
            lane.Size = size; lane.Zone = zone; lane.Seed = seed; lane.label = label; lane.Values = values; lane.share = Mathf.Clamp(captionShare, .1f, .6f);
            lane.Index = Mathf.Clamp(index, 0, values.Length - 1);
            lane.Build();
            return lane;
        }

        void Build()
        {
            BuildFace();
            strip = Part(face, "Strip", Size, ZineEdge.Torn, ZineTheme.PaperShown, 0f, Seed);
            // Caption on the left third; ◂ value ▸ on the right two thirds.
            caption = Label(face, "Caption", label, ZineFont.BarlowBold, ZineTheme.MenuText, ZineTheme.Toner, Size.x * share,
                new Vector3(-Size.x * (.48f - share * .5f), 0, -.0005f), TextAlignmentOptions.Left);
            float arrow = Deg(1.8f);
            leftArrow = ZineTapeSlider.Arrow(face, "Previous", new Vector3(LeftArrowX, 0, -.0006f), arrow, -1);
            rightArrow = ZineTapeSlider.Arrow(face, "Next", new Vector3(Size.x * .5f - arrow * .75f, 0, -.0006f), arrow, 1);
            float valueX = (LeftArrowX + Size.x * .5f - arrow * .75f) * .5f;
            value = Label(face, "Value", Values[Index], ZineFont.Anton, 1.6f, ZineTheme.Toner, Size.x * (1f - share) * .66f, new Vector3(valueX, 0, -.0005f));
            ShowState(ZineState.Idle);
        }

        /// <summary>Steps the value (wraps). Called by the arrow the laser was on.</summary>
        public void StepBy(int direction, int hand = 1)
        {
            if (!Interactable) { ZineFeedback.Play(ZineCue.Error, hand); return; }
            if (!Wrap && (Index + direction < 0 || Index + direction >= Values.Length)) { ZineFeedback.Play(ZineCue.Error, hand); return; }
            Index = (Index + direction + Values.Length) % Values.Length;
            ZineText.Set(value, Values[Index]);
            flip = ZineFeedback.ReduceMotion ? 1f : 0f;
            ZineFeedback.Play(ZineCue.PageTurn, hand);
            if (Changed != null) Changed(Index);
        }

        /// <summary>Which arrow a local hit point is on: -1, +1, or 0 for the label/value.</summary>
        public int ArrowAt(Vector3 worldPoint)
        {
            var local = face.InverseTransformPoint(worldPoint);
            float split = (LeftArrowX + Size.x * .5f) * .5f;
            if (local.x < -Size.x * (.5f - share)) return 0;
            return local.x < split ? -1 : 1;
        }

        float LeftArrowX { get { return -Size.x * (.42f - share); } }

        protected override void OnActivated(int hand) { StepBy(AimedArrow < 0 ? -1 : 1, hand); }

        protected override void Apply()
        {
            if (strip == null) return;
            bool disabled = State == ZineState.Disabled;
            Recolour(strip, Size, Seed, ZineEdge.Torn, disabled ? ZineTheme.OffShown : ZineTheme.PaperShown);
            Color ink = disabled ? ZineTheme.OffInk : ZineTheme.Toner;
            caption.color = ink; value.color = ink;
            bool hot = State == ZineState.Hover || State == ZineState.Pressed;
            ZineTapeSlider.SetArrowColour(leftArrow, hot ? ZineTheme.Pink : ink);
            ZineTapeSlider.SetArrowColour(rightArrow, hot ? ZineTheme.Pink : ink);
        }

        protected override void Animate()
        {
            if (value == null) return;
            float lift = -Deg(.35f) * hoverT * (State == ZineState.Disabled ? 0f : 1f);
            var l = leftArrow.transform.localPosition; l.z = -.0006f + lift; leftArrow.transform.localPosition = l;
            var r = rightArrow.transform.localPosition; r.z = -.0006f + lift; rightArrow.transform.localPosition = r;
            flip = Mathf.MoveTowards(flip, 1f, Time.unscaledDeltaTime / ZineTheme.PageFlip);
            value.transform.localScale = new Vector3(1f, Mathf.Abs(Mathf.Cos((1f - flip) * Mathf.PI)), 1f);
        }

        public override void Snap() { flip = 1f; base.Snap(); }

        void OnDestroy()
        {
            foreach (var a in new[] { leftArrow, rightArrow }) if (a != null) Destroy(a.GetComponent<MeshFilter>().sharedMesh);
        }
    }
}
#endif
