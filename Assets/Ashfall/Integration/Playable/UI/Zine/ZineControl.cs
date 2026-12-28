#if UNITY_6000_0_OR_NEWER
using System;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI.Zine
{
    /// <summary>The five visible states every pointable component has (DESIGN §6).</summary>
    public enum ZineState { Idle, Hover, Pressed, Disabled, Chosen }

    /// <summary>
    /// Base of every pointable zine component. Hit testing is the same analytic ray-rectangle test R23VrUI uses (no
    /// colliders), so the existing pointer code drives these unchanged. The "face" child lifts 8 mm toward the viewer
    /// on hover (0.12 s) and pushes 4 mm on press; <see cref="ZineFeedback.ReduceMotion"/> makes it instant.
    /// Local space: XY is the surface, -Z faces the viewer.
    /// </summary>
    public abstract class ZineControl : MonoBehaviour
    {
        /// <summary>Pointable rectangle, local metres.</summary>
        public Vector2 Size;
        public ZineZone Zone = ZineZone.Stand;
        public int Seed = 1;
        /// <summary>Why it is disabled; shown on hover (DESIGN §6: "still pointable, shows why on hover").</summary>
        public string DisabledReason = "";
        public event Action Activated;

        public ZineState State { get; private set; }
        public bool Chosen { get; private set; }
        public bool Interactable { get; private set; } = true;
        /// <summary>Optional: the laser only hits this control where the filter accepts the world point (cards inside a ZineScroll window).</summary>
        public Func<Vector3, bool> HitFilter;
        protected Transform face;
        protected float hoverT, pressT, lift;
        int pointerHand = -1;
        bool armed;

        protected float Distance { get { return ZineTheme.Distance(Zone); } }
        protected float Deg(float degrees) { return ZineTheme.Deg(degrees, Distance); }

        protected void BuildFace()
        {
            face = new GameObject("Face").transform;
            face.gameObject.layer = gameObject.layer;
            face.SetParent(transform, false);
        }

        public void SetChosen(bool value) { if (Chosen == value) return; Chosen = value; Refresh(); }
        public void SetInteractable(bool value, string reason = "") { Interactable = value; DisabledReason = reason ?? ""; Refresh(); }

        /// <summary>Resolved state: disabled beats pressed beats hover beats chosen.</summary>
        void Refresh()
        {
            var s = !Interactable ? ZineState.Disabled : pressed ? ZineState.Pressed : hovered ? ZineState.Hover : Chosen ? ZineState.Chosen : ZineState.Idle;
            if (s == State && initialised) { Apply(); return; }
            var old = State; State = s; initialised = true;
            OnStateChanged(old, s);
            Apply();
        }
        bool hovered, pressed, initialised;
        /// <summary>A laser is on it (true for a disabled control too, which then shows why).</summary>
        protected bool PointedAt { get { return hovered; } }

        /// <summary>Forces a state for galleries and tests (hover/pressed are pointer-driven in play).</summary>
        public void ShowState(ZineState state, bool pointedAt = false)
        {
            hovered = state == ZineState.Hover || pointedAt; pressed = state == ZineState.Pressed;
            Interactable = state != ZineState.Disabled; Chosen = state == ZineState.Chosen;
            Refresh();
            Snap();
        }

        /// <summary>Finishes running animations immediately (captures, reduce motion).</summary>
        public virtual void Snap()
        {
            hoverT = hovered || pressed ? 1f : 0f;
            pressT = pressed ? 1f : 0f;
            UpdateLift();
            Animate();
        }

        /// <summary>
        /// One pointer update per hand per frame, like R23VrUI.UpdatePointer: <paramref name="over"/> from <see cref="Hit"/>,
        /// <paramref name="held"/> = trigger above threshold. Activates on release over the control, as today.
        /// </summary>
        public void Pointer(int hand, bool over, bool held)
        {
            if (pointerHand >= 0 && pointerHand != hand && !over) return;
            bool wasHovered = hovered;
            hovered = over;
            pointerHand = over || held ? hand : -1;
            if (over && !wasHovered && Interactable) ZineFeedback.Play(ZineCue.Hover, hand);
            if (over && held && !armed) { armed = true; pressed = Interactable; if (pressed) OnPressBegin(hand); else ZineFeedback.Play(ZineCue.Error, hand); }
            else if (!held && armed)
            {
                armed = false;
                bool commit = over && pressed && Interactable && ReleaseCommits();
                pressed = false;
                if (commit) { OnActivated(hand); if (Activated != null) Activated(); }
                else OnPressCancelled(hand);
            }
            else if (!over) { if (armed && !HoldsWhenAway()) { armed = false; pressed = false; OnPressCancelled(hand); } }
            Refresh();
        }

        /// <summary>Pointer left every hand: no sticky focus (DESIGN §6 input rules).</summary>
        public void PointerExit() { hovered = false; if (!HoldsWhenAway()) { pressed = false; armed = false; } pointerHand = -1; Refresh(); }

        protected virtual bool ReleaseCommits() { return true; }
        protected virtual bool HoldsWhenAway() { return false; }
        protected virtual void OnPressBegin(int hand) { ZineFeedback.Play(ZineCue.Press, hand); }
        protected virtual void OnPressCancelled(int hand) { }
        protected virtual void OnActivated(int hand) { }
        protected virtual void OnStateChanged(ZineState from, ZineState to) { }
        protected void Fire() { if (Activated != null) Activated(); }

        /// <summary>Visuals for the current state (colours, stamps, rings).</summary>
        protected abstract void Apply();
        /// <summary>Per-frame animation driven by hoverT / pressT (rings drawing, flutter, fills).</summary>
        protected virtual void Animate() { }

        protected virtual void LateUpdate()
        {
            float dt = Time.unscaledDeltaTime;
            bool instant = ZineFeedback.ReduceMotion;
            float hTarget = State == ZineState.Hover || State == ZineState.Pressed ? 1f : 0f;
            hoverT = instant ? hTarget : Mathf.MoveTowards(hoverT, hTarget, dt / ZineTheme.HoverDraw);
            pressT = instant ? (State == ZineState.Pressed ? 1f : 0f) : Mathf.MoveTowards(pressT, State == ZineState.Pressed ? 1f : 0f, dt / ZineTheme.PressTime);
            UpdateLift();
            Animate();
        }

        void UpdateLift()
        {
            if (face == null) return;
            float target = State == ZineState.Disabled ? 0f : -ZineTheme.HoverLift * Mathf.SmoothStep(0, 1, hoverT) + ZineTheme.PressPush * pressT;
            // Lift sizes are for the stand; scale with zone distance so the parallax reads the same everywhere.
            lift = target * Distance / ZineTheme.StandDistance;
            var p = face.localPosition; p.z = lift; face.localPosition = p;
        }

        /// <summary>Where the ray meets the paper as it stands right now, lifted toward you or not: the dot lies on it for both eyes.</summary>
        internal Vector3 OnFace(Vector3 origin, Vector3 direction, Vector3 point)
        {
            if (face == null || Mathf.Abs(lift) < .0001f) return point; var plane = new Plane(transform.forward, face.position); float d; return plane.Raycast(new Ray(origin, direction), out d) && d > 0f ? origin + direction.normalized * d : point;
        }

        /// <summary>Analytic ray-rectangle hit, the same method as R23VrUI (no colliders). slack: that much further out on every side, meters.</summary>
        public bool Hit(Vector3 origin, Vector3 direction, out float distance, float slack = 0f)
        {
            distance = 0f;
            if (!isActiveAndEnabled) return false;
            var plane = new Plane(transform.forward, transform.position);
            var ray = new Ray(origin, direction);
            if (!plane.Raycast(ray, out distance) || distance <= 0f) return false;
            var local = transform.InverseTransformPoint(ray.GetPoint(distance));
            if (HitFilter != null && !HitFilter(ray.GetPoint(distance))) return false;
            return Mathf.Abs(local.x) <= Size.x * .5f + slack && Mathf.Abs(local.y) <= Size.y * .5f + slack;
        }

        // ---- shared visual helpers ----

        protected MeshRenderer Part(Transform parent, string name, Vector2 size, ZineEdge edge, Color colour, float z, int seed, int order = 0)
        {
            return TornMesh.Attach(parent, name, TornMesh.Get(size, seed, edge, colour), ZineMaterials.World, z, order);
        }

        protected MeshRenderer Bar(Transform parent, string name, Vector2 size, Vector3 at, Color colour, int order = 1)
        {
            var r = TornMesh.Attach(parent, name, TornMesh.Get(size, 0, ZineEdge.Clean, colour), ZineMaterials.World, at.z, order);
            r.transform.localPosition = at;
            return r;
        }

        protected TextMeshPro Label(Transform parent, string name, string value, ZineFont font, float capDegrees, Color colour, float width, Vector3 at,
            TextAlignmentOptions align = TextAlignmentOptions.Center)
        {
            var t = ZineText.Create(parent, name, value, font, capDegrees, Distance, colour, width, align);
            t.transform.localPosition = at;
            return t;
        }

        protected static void Recolour(MeshRenderer r, Vector2 size, int seed, ZineEdge edge, Color colour)
        {
            if (r == null) return;
            r.GetComponent<MeshFilter>().sharedMesh = TornMesh.Get(size, seed, edge, colour);
        }
    }

    /// <summary>
    /// The pink marker circle drawn around a hovered or chosen item (0.12 s), hand-drawn: slightly wobbly, overshooting
    /// its start like a real marker loop. Rebuilt only while it is drawing.
    /// </summary>
    public sealed class ZineMarkerRing
    {
        readonly Mesh mesh;
        readonly MeshRenderer renderer;
        readonly Vector2 radii;
        readonly float width;
        readonly int seed;
        float shown = -1f;
        const int Segments = 72;

        public ZineMarkerRing(Transform parent, Vector2 halfSize, float strokeWidth, float z, int seedValue, Color ink, int order = 6)
        {
            radii = halfSize; width = strokeWidth; seed = seedValue;
            mesh = new Mesh { name = "Zine marker ring" };
            mesh.MarkDynamic();
            renderer = TornMesh.Attach(parent, "Marker ring", mesh, ZineMaterials.World, z, order);
            Ink = ink;
            Draw(0f);
        }

        public Color Ink;
        public Transform Transform { get { return renderer.transform; } }

        /// <summary>Draws the first <paramref name="fraction"/> of the loop (0 hides it).</summary>
        public void Draw(float fraction)
        {
            fraction = Mathf.Clamp01(fraction);
            if (Mathf.Abs(fraction - shown) < .001f) return;
            shown = fraction;
            renderer.enabled = fraction > 0f;
            if (fraction <= 0f) return;
            int count = Mathf.Max(2, Mathf.CeilToInt(Segments * fraction) + 1);
            var v = new Vector3[count * 2];
            var c = new Color[count * 2];
            var t = new int[(count - 1) * 6];
            var rng = new System.Random(seed);
            float wobbleA = (float)rng.NextDouble() * 6.28f, wobbleB = (float)rng.NextDouble() * 6.28f, start = 2.2f + (float)rng.NextDouble() * .6f;
            const float turns = 1.08f;
            for (int i = 0; i < count; i++)
            {
                float u = (float)i / (count - 1) * fraction;
                float a = start + u * turns * Mathf.PI * 2f;
                float wobble = 1f + .035f * Mathf.Sin(a * 2f + wobbleA) + .02f * Mathf.Sin(a * 5f + wobbleB) + .03f * u;
                var dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                var centre = new Vector2(dir.x * radii.x, dir.y * radii.y) * wobble;
                float w = width * (.75f + .25f * Mathf.Sin(u * Mathf.PI));
                var normal = new Vector2(dir.x * radii.y, dir.y * radii.x).normalized;
                v[i * 2] = centre - normal * w * .5f;
                v[i * 2 + 1] = centre + normal * w * .5f;
                c[i * 2] = c[i * 2 + 1] = Ink;
                if (i < count - 1)
                {
                    int k = i * 6, b = i * 2;
                    t[k] = b; t[k + 1] = b + 1; t[k + 2] = b + 2; t[k + 3] = b + 1; t[k + 4] = b + 3; t[k + 5] = b + 2;
                }
            }
            mesh.Clear();
            mesh.vertices = v; mesh.colors = c; mesh.triangles = t;
            mesh.RecalculateBounds();
        }

        public void Destroy() { if (mesh != null) UnityEngine.Object.Destroy(mesh); }
    }
}
#endif
