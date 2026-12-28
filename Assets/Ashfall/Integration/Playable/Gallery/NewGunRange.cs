#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;
using UnityEngine;

namespace Ashfall.Integration.Playable.Gallery
{
    // 0.4.1 ("you should have the actual gun floating there so I can pick it up and try it out, and a target somewhere"): a gun you have
    // just won turns in the air in front of you. It is the gallery's gun, loaded and yours to fire, and three targets stand down the street.
    public sealed partial class R23LobbyWeaponGallery
    {
        /// <summary>A shot of the preview gun: from the muzzle to where it ended (every pellet of a shotgun is one).</summary>
        public event Action<Vector3, Vector3> Fired;
        bool floating, firedThisSample; Vector3 floatAt, floatCentre; string centredFor; float floatAge;
        public bool Floating { get { return floating; } }

        /// <summary>On: the viewed gun turns around its own middle at this place (menu anchor space) instead of lying on the board.</summary>
        public void Float(bool on, Vector3 at = default(Vector3))
        {
            if (floating == on && floatAt == at) return;
            floating = on; floatAt = at; centredFor = null; floatAge = 0f;
            if (Active && holder < 0) { ResolveDockPose(); if (Ready) DisplayDock(); }
        }

        void StepFloat()
        {
            if (!floating || holder >= 0 || dockAnchor == null || !Active || !Ready || !IsWeaponReady(ViewedWeaponId)) return;
            if (centredFor != ViewedWeaponId)
            {
                // Its middle, seen from the grip it hangs by.
                dockPosition = dockAnchor.TransformPoint(floatAt); dockRotation = dockAnchor.rotation; DisplayDockPose();
                var back = Matrix4x4.TRS(dockPosition, dockRotation, Vector3.one).inverse; bool found = false; var box = new Bounds();
                menuDockFilters.Clear(); content.GetComponentsInChildren(false, menuDockFilters);
                foreach (var f in menuDockFilters)
                {
                    var r = f == null || f.sharedMesh == null ? null : f.GetComponent<MeshRenderer>(); if (r == null || !r.enabled) continue;
                    var b = f.sharedMesh.bounds; var pose = back * f.transform.localToWorldMatrix; if (pose.MultiplyPoint3x4(b.center).sqrMagnitude > 2.56f) continue;
                    for (int c = 0; c < 8; c++) { var p = pose.MultiplyPoint3x4(b.center + Vector3.Scale(b.extents, new Vector3((c & 1) == 0 ? -1 : 1, (c & 2) == 0 ? -1 : 1, (c & 4) == 0 ? -1 : 1))); if (!found) { box = new Bounds(p, Vector3.zero); found = true; } else box.Encapsulate(p); }
                }
                floatCentre = found ? box.center : Vector3.zero; centredFor = ViewedWeaponId;
            }
            floatAge += Mathf.Min(.05f, Time.unscaledDeltaTime);
            dockRotation = dockAnchor.rotation * Quaternion.AngleAxis(R23GalleryRules.UnityYawDegrees + floatAge * 42f, Vector3.up) * Quaternion.AngleAxis(-7f, Vector3.right);
            dockPosition = dockAnchor.TransformPoint(floatAt + Vector3.up * (Mathf.Sin(floatAge * 1.7f) * .025f)) - dockRotation * floatCentre;
            DisplayDockPose();
        }

        void TellFired(Vector3 from, Vector3 to) { firedThisSample = true; var f = Fired; if (f != null) f(from, to); }
        /// <summary>A gun without a tracer (a rocket tube, a launcher): along the hand.</summary>
        void FiredByHand()
        {
            if (firedThisSample || holder < 0) return; var hand = holder == 0 ? left : right; Vector3 way = R23TrackedGripPose.Forward(hand); RaycastHit hit;
            TellFired(hand.position, Nearest(hand.position, way, 60f, out hit) ? hit.point : hand.position + way * 60f);
        }
    }

    /// <summary>Three staring targets on springs down the left side of the home street. Shoot one in the eye and it goes over, then it is back.</summary>
    public sealed class NewGunTargets : MonoBehaviour
    {
        const float Radius = .46f, DownFor = 1.3f;
        // On the ground of the street, seen from the menu wall (its anchor is 1.30 m up).
        static readonly Vector3[] Spots = { new Vector3(-3.5f, -1.30f, 3.6f), new Vector3(-5.2f, -1.30f, 2.2f), new Vector3(-6.3f, -1.30f, .2f) };
        static readonly float[] Heights = { 1.75f, 1.35f, 2.05f };
        sealed class Eye { public Transform Root, Plate, Star; public BoxCollider Solid; public float Down = -1f, Up = 9f; }
        readonly List<Eye> eyes = new List<Eye>(); R23LobbyWeaponGallery gallery; Mesh face, back, star; static NewGunTargets shown;
        public static NewGunTargets Shown { get { return shown; } }
        /// <summary>Targets hit since they were put up.</summary>
        public int Hits { get; private set; }
        public Vector3 Middle(int i) { return eyes[i].Plate.TransformPoint(0f, Radius, 0f); }
        public int Count { get { return eyes.Count; } }

        /// <summary>Puts the targets up, or takes them away.</summary>
        public static void Show(bool on, Transform anchor, Vector3 watcher, R23LobbyWeaponGallery gallery)
        {
            if (!on || anchor == null || gallery == null) { if (shown != null) { Destroy(shown.gameObject); shown = null; } return; }
            if (shown != null) return;
            shown = new GameObject("New gun targets").AddComponent<NewGunTargets>(); shown.transform.SetParent(anchor, false); shown.Build(watcher, gallery);
        }

        void Build(Vector3 watcher, R23LobbyWeaponGallery source)
        {
            gallery = source; gallery.Fired += Shot; Color ink = ZineTheme.Toner, paper = ZineTheme.PaperShown, pink = ZineTheme.Pink, gold = ZineTheme.Gold;
            face = Rings(new[] { Radius, Radius * .90f, Radius * .60f, Radius * .52f, Radius * .24f }, new[] { ink, paper, ink, pink, ink }, true); back = Rings(new[] { Radius }, new[] { ink }, false); star = Burst(gold);
            for (int i = 0; i < Spots.Length; i++)
            {
                var e = new Eye(); e.Root = new GameObject("Target " + i).transform; e.Root.SetParent(transform, false); e.Root.localPosition = Spots[i]; Vector3 to = watcher - e.Root.position; to.y = 0f; if (to.sqrMagnitude > .01f) e.Root.rotation = Quaternion.LookRotation(-to); // its face looks along -z, like every sheet
                float pole = Heights[i] - Radius; var foot = TornMesh.Attach(e.Root, "Pole", TornMesh.Get(new Vector2(.07f, pole), 700 + i, ZineEdge.Torn, ink), ZineMaterials.World); foot.transform.localPosition = new Vector3(0f, pole * .5f, .01f);
                var stand = TornMesh.Attach(e.Root, "Foot", TornMesh.Get(new Vector2(.62f, .10f), 710 + i, ZineEdge.Torn, ink), ZineMaterials.World); stand.transform.localPosition = new Vector3(0f, .05f, 0f);
                e.Plate = new GameObject("Plate").transform; e.Plate.SetParent(e.Root, false); e.Plate.localPosition = new Vector3(0f, pole, 0f);
                TornMesh.Attach(e.Plate, "Face", face, ZineMaterials.World).transform.localPosition = new Vector3(0f, Radius, -.012f); TornMesh.Attach(e.Plate, "Back", back, ZineMaterials.World).transform.localPosition = new Vector3(0f, Radius, .012f);
                e.Star = TornMesh.Attach(e.Root, "Star", star, ZineMaterials.World).transform; e.Star.localPosition = new Vector3(0f, Heights[i], -.10f); e.Star.gameObject.SetActive(false);
                e.Solid = e.Plate.gameObject.AddComponent<BoxCollider>(); e.Solid.center = new Vector3(0f, Radius, 0f); e.Solid.size = new Vector3(Radius * 1.9f, Radius * 1.9f, .05f); eyes.Add(e);
            }
            Physics.SyncTransforms();
        }

        void Shot(Vector3 from, Vector3 to)
        {
            for (int i = 0; i < eyes.Count; i++)
            {
                var e = eyes[i]; if (e.Down >= 0f || (Middle(i) - to).magnitude > Radius + .12f) continue;
                e.Down = 0f; e.Solid.enabled = false; e.Star.gameObject.SetActive(true); Hits++; SpeedModifierBus.RaiseSfx("momentum_hit", Middle(i), .9f); return;
            }
        }

        void Update()
        {
            float dt = Mathf.Min(.05f, Time.unscaledDeltaTime);
            foreach (var e in eyes)
            {
                float lean;
                if (e.Down >= 0f)
                {
                    e.Down += dt; lean = 84f * Mathf.Clamp01(e.Down / .11f); if (e.Down > .11f) lean -= 9f * Mathf.Sin((e.Down - .11f) * 26f) * Mathf.Exp(-(e.Down - .11f) * 7f);
                    float s = e.Down / .22f; if (s < 1f) { e.Star.localScale = Vector3.one * (.5f + s * 1.1f); e.Star.localRotation = Quaternion.Euler(0f, 0f, s * 40f); } else if (e.Star.gameObject.activeSelf) e.Star.gameObject.SetActive(false);
                    if (e.Down > DownFor) { e.Down = -1f; e.Up = 0f; e.Solid.enabled = true; }
                }
                else { e.Up += dt; lean = 84f * Mathf.Exp(-e.Up * 6f) * Mathf.Cos(e.Up * 17f); }
                e.Plate.localRotation = Quaternion.Euler(lean, 0f, 0f);
            }
        }

        void OnDestroy() { if (gallery != null) gallery.Fired -= Shot; Destroy(face); Destroy(back); Destroy(star); if (shown == this) shown = null; }

        // Rings cut by hand: no edge is a perfect circle. Facing -z (or +z for the back). Each ring ends where the next one begins, so nothing lies on top of anything and flickers.
        static Mesh Rings(float[] radii, Color[] colors, bool front)
        {
            const int N = 44; var v = new List<Vector3>(); var c = new List<Color>(); var uv = new List<Vector2>(); var t = new List<int>();
            Vector3 Edge(int k, int i)
            {
                if (k >= radii.Length) return Vector3.zero; float a = (i % N) * Mathf.PI * 2f / N, w = radii[k] * (1f + (Mathf.PerlinNoise(k * 7.3f + 2f + Mathf.Cos(a) * 3f, k * 3.1f + 2f + Mathf.Sin(a) * 3f) - .5f) * .09f);
                bool slit = front && k == radii.Length - 1; return new Vector3(Mathf.Cos(a) * w * (slit ? .55f : 1f), Mathf.Sin(a) * w * (slit ? 1.5f : 1f), 0f);
            }
            void Tri(Vector3 p, Vector3 q, Vector3 r, Color ink)
            {
                if (!front) { var x = q; q = r; r = x; } // seen from -z (front) or from +z
                foreach (var at in new[] { p, r, q }) { t.Add(v.Count); v.Add(at); c.Add(ink); uv.Add(new Vector2(at.x, at.y) / (radii[0] * 2.2f) + Vector2.one * .5f); }
            }
            for (int k = 0; k < radii.Length; k++) for (int i = 0; i < N; i++)
            {
                Vector3 a = Edge(k, i), b = Edge(k, i + 1), d = Edge(k + 1, i), e = Edge(k + 1, i + 1); Tri(a, b, e, colors[k]); if (k + 1 < radii.Length) Tri(a, e, d, colors[k]);
            }
            if (front) { Vector3 m = new Vector3(-radii[0] * .20f, radii[0] * .24f, -.02f); for (int i = 0; i < 12; i++) { float a = i * Mathf.PI / 6f, b = (i + 1) * Mathf.PI / 6f, r = radii[0] * .10f; Tri(m, m + new Vector3(Mathf.Cos(a) * r, Mathf.Sin(a) * r, 0f), m + new Vector3(Mathf.Cos(b) * r, Mathf.Sin(b) * r, 0f), Color.white); } }
            var mesh = new Mesh { name = "Target rings" }; mesh.SetVertices(v); mesh.SetColors(c); mesh.SetUVs(0, uv); mesh.SetTriangles(t, 0); mesh.RecalculateNormals(); mesh.RecalculateBounds(); return mesh;
        }
        static Mesh Burst(Color ink)
        {
            const int N = 22; var v = new List<Vector3> { Vector3.zero }; var c = new List<Color> { ink }; var uv = new List<Vector2> { Vector2.one * .5f }; var t = new List<int>();
            for (int i = 0; i < N; i++) { float a = i * Mathf.PI * 2f / N, r = (i & 1) == 0 ? Radius * (1.05f + (i % 3) * .14f) : Radius * .45f; v.Add(new Vector3(Mathf.Cos(a) * r, Mathf.Sin(a) * r, 0f)); c.Add(ink); uv.Add(Vector2.one * .5f); }
            for (int i = 0; i < N; i++) { t.Add(0); t.Add(1 + (i + 1) % N); t.Add(1 + i); }
            var m = new Mesh { name = "Target star" }; m.SetVertices(v); m.SetColors(c); m.SetUVs(0, uv); m.SetTriangles(t, 0); m.RecalculateNormals(); m.RecalculateBounds(); return m;
        }
    }
}
#endif
