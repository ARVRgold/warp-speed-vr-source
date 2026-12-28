#if UNITY_6000_0_OR_NEWER
using System;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI.Zine
{
    /// <summary>
    /// A value you can slide: masking tape with a bulldog clip; the value written in marker. Detent ticks every step
    /// (tape tick + 8 ms buzz per detent). Grab the clip (grip or trigger) and slide; the ◂ ▸ ends nudge one step.
    /// Hover highlights the clip pink. Disabled: faded tape.
    /// </summary>
    public sealed class ZineTapeSlider : ZineControl
    {
        public float Min = 0f, Max = 1f, Step = .1f;
        public Func<float, string> Format = v => Mathf.RoundToInt(v * 100f) + "%";
        public event Action<float> Changed;
        public float Value { get; private set; }
        TextMeshPro caption, value;
        MeshRenderer tape, clipJaw, clipHandle;
        Transform clip;
        MeshRenderer leftArrow, rightArrow;
        float trackHalf;
        int dragHand = -1;
        string label;

        public static ZineTapeSlider Create(Transform parent, string label, Vector2 size, ZineZone zone, float min, float max, float step, float value, int seed = 1)
        {
            var go = new GameObject("Tape slider " + label);
            go.layer = parent.gameObject.layer;
            go.transform.SetParent(parent, false);
            var s = go.AddComponent<ZineTapeSlider>();
            s.Size = size; s.Zone = zone; s.Seed = seed; s.label = label; s.Min = min; s.Max = max; s.Step = step;
            s.Build();
            s.SetValue(value, false);
            return s;
        }

        void Build()
        {
            BuildFace();
            float arrow = Deg(1.9f);
            trackHalf = Size.x * .5f - arrow * 1.25f;
            caption = Label(face, "Caption", label, ZineFont.BarlowBold, ZineTheme.MenuText, ZineTheme.PaperShown, Size.x * .5f,
                new Vector3(-Size.x * .22f, Size.y * .5f - Deg(ZineTheme.MenuText) * 1.1f, -.0004f), TextAlignmentOptions.Left);
            value = Label(face, "Value", "", ZineFont.Marker, 1.6f, ZineTheme.Gold, Size.x * .4f,
                new Vector3(Size.x * .27f, Size.y * .5f - Deg(1.6f) * 1.2f, -.0004f), TextAlignmentOptions.Right);
            float tapeH = Deg(1.6f), y = -Size.y * .5f + Deg(ZineTheme.TargetHeight) * .5f;
            tape = Part(face, "Tape", new Vector2(trackHalf * 2f, tapeH), ZineEdge.Tape, ZineTheme.MaskTapeShown, 0f, Seed);
            tape.transform.localPosition = new Vector3(0, y, 0);
            int steps = Mathf.Clamp(Mathf.RoundToInt((Max - Min) / Mathf.Max(.0001f, Step)), 1, 40);
            for (int i = 0; i <= steps; i++)
                Bar(face, "Detent", new Vector2(Deg(.12f), tapeH * (i % 5 == 0 ? .7f : .4f)), new Vector3(-trackHalf + trackHalf * 2f * i / steps, y, -.0003f), ZineTheme.Toner, 2);
            clip = new GameObject("Bulldog clip").transform;
            clip.gameObject.layer = gameObject.layer; clip.SetParent(face, false);
            clipJaw = Bar(clip, "Jaw", new Vector2(Deg(1.2f), tapeH * 1.5f), new Vector3(0, 0, -.0008f), ZineTheme.Silver, 3);
            clipHandle = Bar(clip, "Handle", new Vector2(Deg(.9f), Deg(1.1f)), new Vector3(0, tapeH * 1.05f, -.001f), ZineTheme.Toner, 4);
            leftArrow = Arrow(face, "Nudge left", new Vector3(-Size.x * .5f + arrow * .7f, y, -.0005f), arrow, -1);
            rightArrow = Arrow(face, "Nudge right", new Vector3(Size.x * .5f - arrow * .7f, y, -.0005f), arrow, 1);
            var back = Part(transform, "Backing", Size, ZineEdge.Torn, ZineTheme.Gaffer, .002f, Seed + 1, -2);
            back.name = "Backing";
            ShowState(ZineState.Idle);
        }

        internal static MeshRenderer Arrow(Transform parent, string name, Vector3 at, float size, int direction)
        {
            var mesh = new Mesh { name = "Zine arrow" };
            float h = size * .5f, w = size * .42f * direction;
            mesh.vertices = new[] { new Vector3(w, 0, 0), new Vector3(-w, h, 0), new Vector3(-w, -h, 0) };
            mesh.colors = new[] { Color.white, Color.white, Color.white };
            mesh.triangles = direction > 0 ? new[] { 0, 2, 1 } : new[] { 0, 1, 2 };
            mesh.RecalculateBounds();
            var r = TornMesh.Attach(parent, name, mesh, ZineMaterials.World, at.z, 4);
            r.transform.localPosition = at;
            return r;
        }

        public void SetValue(float v, bool notify = true)
        {
            float snapped = Mathf.Clamp(Min + Mathf.Round((v - Min) / Mathf.Max(.0001f, Step)) * Step, Min, Max);
            bool changed = !Mathf.Approximately(snapped, Value);
            if (changed && notify) ZineFeedback.Play(ZineCue.Detent, dragHand >= 0 ? dragHand : 1);
            Value = snapped;
            float t = Max > Min ? (Value - Min) / (Max - Min) : 0f;
            if (clip != null) clip.localPosition = new Vector3(-trackHalf + trackHalf * 2f * t, tape.transform.localPosition.y, 0);
            if (value != null) ZineText.Set(value, Format(Value));
            if (changed && notify && Changed != null) Changed(Value);
        }

        public void Nudge(int direction) { SetValue(Value + direction * Step); }

        /// <summary>Drag with a hand ray: call every frame while grip or trigger holds the clip.</summary>
        public void Drag(int hand, Vector3 origin, Vector3 direction)
        {
            var plane = new Plane(transform.forward, transform.position);
            float d;
            if (!plane.Raycast(new Ray(origin, direction), out d)) return;
            dragHand = hand;
            var local = face.InverseTransformPoint(origin + direction * d);
            SetValue(Min + (Max - Min) * Mathf.InverseLerp(-trackHalf, trackHalf, local.x));
        }

        public void EndDrag() { dragHand = -1; }

        protected override void Apply()
        {
            if (tape == null) return;
            bool disabled = State == ZineState.Disabled;
            Recolour(tape, new Vector2(trackHalf * 2f, Deg(1.6f)), Seed, ZineEdge.Tape, disabled ? ZineTheme.Lit(ZineTheme.Faded) : ZineTheme.MaskTapeShown);
            bool hot = State == ZineState.Hover || State == ZineState.Pressed;
            Recolour(clipJaw, new Vector2(Deg(1.2f), Deg(1.6f) * 1.5f), 0, ZineEdge.Clean, hot ? ZineTheme.Pink : disabled ? ZineTheme.Faded : ZineTheme.Silver);
            value.color = disabled ? ZineTheme.Faded : ZineTheme.Gold;
            caption.color = disabled ? ZineTheme.Faded : ZineTheme.PaperShown;
            SetArrowColour(leftArrow, disabled ? ZineTheme.Faded : hot ? ZineTheme.Pink : ZineTheme.PaperShown);
            SetArrowColour(rightArrow, disabled ? ZineTheme.Faded : hot ? ZineTheme.Pink : ZineTheme.PaperShown);
        }

        internal static void SetArrowColour(MeshRenderer arrow, Color colour)
        {
            var mesh = arrow.GetComponent<MeshFilter>().sharedMesh;
            mesh.colors = new[] { colour, colour, colour };
        }

        protected override void Animate()
        {
            if (clip == null) return;
            clip.localScale = Vector3.one * (1f + .12f * pressT);
        }

        void OnDestroy()
        {
            foreach (var a in new[] { leftArrow, rightArrow }) if (a != null) Destroy(a.GetComponent<MeshFilter>().sharedMesh);
        }
    }
}
#endif
