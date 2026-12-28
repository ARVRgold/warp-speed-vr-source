#if UNITY_6000_0_OR_NEWER
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI.Zine
{
    /// <summary>
    /// Commit strip (PLAY NOW, CONTINUE, START, END ROOM): a perforated toner tab. Hover lifts and the perforation
    /// flutters. Hold the trigger 0.35 s: a gold fill runs along the perforation; release early cancels; full = commit
    /// with a rip and a strong buzz. Disabled: faded, says why. <see cref="Hazard"/> adds the toner/gold stripe border
    /// for destructive actions. A stray squeeze cannot commit: only a held press reaches the end of the perforation.
    /// </summary>
    public sealed class ZineTearTab : ZineControl
    {
        public bool Hazard;
        /// <summary>0.5.1, the first button a new player ever presses: pink, and a short click is enough.</summary>
        public bool First;
        TextMeshPro caption, why;
        MeshRenderer body, fill, stripesTop, stripesBottom;
        Transform perforation;
        MeshRenderer[] dashes;
        float hold;
        int holdHand = -1;
        bool committed;
        string label;

        public float HoldProgress { get { return hold; } }

        public static ZineTearTab Create(Transform parent, string label, Vector2 size, ZineZone zone, bool hazard = false, int seed = 1)
        {
            var go = new GameObject("Tear tab " + label);
            go.layer = parent.gameObject.layer;
            go.transform.SetParent(parent, false);
            var tab = go.AddComponent<ZineTearTab>();
            tab.Size = size; tab.Zone = zone; tab.Seed = seed; tab.label = label; tab.Hazard = hazard;
            tab.Build();
            return tab;
        }

        void Build()
        {
            BuildFace();
            var shadow = Part(face, "Shadow", Size, ZineEdge.Torn, ZineTheme.Shadow, .0012f, Seed, -1);
            shadow.transform.localPosition = new Vector3(Deg(.25f), -Deg(.25f), .0012f);
            body = Part(face, "Tab", Size, ZineEdge.Torn, ZineTheme.Toner, 0f, Seed);
            if (Hazard)
            {
                stripesTop = Stripes(face, "Hazard top", new Vector2(Size.x, Deg(.55f)), new Vector3(0, Size.y * .5f - Deg(.45f), -.0005f));
                stripesBottom = Stripes(face, "Hazard bottom", new Vector2(Size.x, Deg(.55f)), new Vector3(0, -Size.y * .5f + Deg(.45f), -.0005f));
            }
            // The perforation runs along the bottom third; the fill grows along it.
            float y = -Size.y * .5f + Deg(Hazard ? 1.05f : .7f);
            perforation = new GameObject("Perforation").transform;
            perforation.gameObject.layer = gameObject.layer;
            perforation.SetParent(face, false);
            perforation.localPosition = new Vector3(0, y, -.0006f);
            int count = Mathf.Max(6, Mathf.RoundToInt(Size.x / Deg(.55f)));
            dashes = new MeshRenderer[count];
            float pitch = Size.x * .92f / count;
            for (int i = 0; i < count; i++)
                dashes[i] = Bar(perforation, "Dash", new Vector2(pitch * .55f, Deg(.16f)), new Vector3(-Size.x * .46f + pitch * (i + .5f), 0, 0), ZineTheme.PaperShown, 2);
            fill = Bar(perforation, "Hold fill", new Vector2(1f, Deg(.32f)), new Vector3(0, 0, -.0003f), ZineTheme.Gold, 3);
            caption = Label(face, "Caption", label, ZineFont.Anton, Mathf.Max(ZineTheme.RowTitle, ZineTheme.Angle(Size.y * .38f, Distance)), ZineTheme.PaperShown, Size.x * .88f,
                new Vector3(0, Deg(.35f), -.0007f));
            why = Label(transform, "Why disabled", "", ZineFont.BarlowSemiBold, ZineTheme.FloorText * 1.15f, ZineTheme.Toner, Size.x * 1.2f, new Vector3(0, -Size.y * .5f - Deg(1.3f), -.001f));
            Part(why.transform, "Why backing", new Vector2(Size.x * 1.2f, Deg(1.9f)), ZineEdge.Tape, ZineTheme.MaskTapeShown, .0004f, Seed + 3);
            SetHold(0f);
            ShowState(ZineState.Idle);
        }

        MeshRenderer Stripes(Transform parent, string name, Vector2 size, Vector3 at)
        {
            // Diagonal toner/gold stripes as one mesh of parallelograms over a gold strip.
            var root = Bar(parent, name, size, at, ZineTheme.Gold, 1);
            float pitch = size.y * 2.2f;
            int n = Mathf.CeilToInt(size.x / pitch) + 1;
            var v = new System.Collections.Generic.List<Vector3>(); var c = new System.Collections.Generic.List<Color>(); var t = new System.Collections.Generic.List<int>();
            for (int i = 0; i < n; i++)
            {
                float x0 = -size.x * .5f + i * pitch, x1 = x0 + pitch * .5f, slant = size.y;
                float a0 = Mathf.Max(-size.x * .5f, x0), a1 = Mathf.Min(size.x * .5f, x1), b0 = Mathf.Max(-size.x * .5f, x0 + slant), b1 = Mathf.Min(size.x * .5f, x1 + slant);
                if (a0 >= a1 && b0 >= b1) continue;
                int k = v.Count;
                v.Add(new Vector3(a0, -size.y * .5f, 0)); v.Add(new Vector3(b0, size.y * .5f, 0)); v.Add(new Vector3(b1, size.y * .5f, 0)); v.Add(new Vector3(a1, -size.y * .5f, 0));
                for (int j = 0; j < 4; j++) c.Add(ZineTheme.Toner);
                t.AddRange(new[] { k, k + 1, k + 2, k, k + 2, k + 3 });
            }
            var mesh = new Mesh { name = "Zine hazard stripes" };
            mesh.SetVertices(v); mesh.SetColors(c); mesh.SetTriangles(t, 0); mesh.RecalculateBounds();
            TornMesh.Attach(root.transform, "Stripes", mesh, ZineMaterials.World, -.0002f, 2);
            return root;
        }

        void SetHold(float value)
        {
            hold = Mathf.Clamp01(value);
            float w = Size.x * .92f * hold;
            fill.enabled = hold > 0f;
            fill.transform.localScale = new Vector3(Mathf.Max(.0001f, w), 1f, 1f);
            fill.transform.localPosition = new Vector3(-Size.x * .46f + w * .5f, 0, -.0003f);
        }

        /// <summary>Galleries: show the hold at a given progress.</summary>
        public void ShowHold(float progress) { ShowState(ZineState.Pressed); SetHold(progress); }

        protected override bool ReleaseCommits() { return First && !committed; } // a tap never commits; only a full hold does
        protected override void OnPressBegin(int hand) { holdHand = hand; committed = false; ZineFeedback.Play(ZineCue.TearHold, hand); }
        protected override void OnPressCancelled(int hand) { holdHand = -1; if (!committed) SetHold(0f); }

        protected override void Apply()
        {
            if (body == null) return;
            bool disabled = State == ZineState.Disabled;
            Recolour(body, Size, Seed, ZineEdge.Torn, disabled ? ZineTheme.OffShown : First ? ZineTheme.Pink : ZineTheme.Toner);
            caption.color = disabled ? ZineTheme.OffInk : First ? ZineTheme.Toner : ZineTheme.PaperShown;
            if (stripesTop != null) { stripesTop.gameObject.SetActive(!disabled); stripesBottom.gameObject.SetActive(!disabled); }
            bool showWhy = disabled && DisabledReason.Length > 0;
            ZineText.Set(why, showWhy ? DisabledReason : "");
            why.gameObject.SetActive(showWhy);
            if (State != ZineState.Pressed && !committed) SetHold(0f);
        }

        protected override void Animate()
        {
            if (perforation == null) return;
            // Flutter: the perforation shivers while hovered.
            float flutter = (State == ZineState.Hover ? hoverT : 0f) * (ZineFeedback.ReduceMotion ? 0f : 1f);
            perforation.localRotation = Quaternion.Euler(0, 0, flutter * .6f * Mathf.Sin(Time.unscaledTime * 38f));
            if (State == ZineState.Pressed && holdHand >= 0 && !committed)
            {
                SetHold(hold + Time.unscaledDeltaTime / ZineTheme.TearHold);
                if (hold >= 1f)
                {
                    committed = true;
                    ZineFeedback.Play(ZineCue.TearCommit, holdHand);
                    Fire();
                }
            }
        }
    }
}
#endif
