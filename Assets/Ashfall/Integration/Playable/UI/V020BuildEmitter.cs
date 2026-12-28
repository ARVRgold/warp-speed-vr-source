#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Activities;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.0 (FEEDBACK-b3 item 6): the RIVET HIVE, a riveted tin build box duct-taped to the back of the build hand
    /// (the primary hand: right by default). It replaces the band's "build ∞" line. Turn the back of the hand to you:
    /// ten cells read the charges at a glance (one cell per charge: all lit while you have ten or more) with the
    /// exact number stamped on a tape label at the wrist end; infinite builds show a pink infinity loop instead of a
    /// number and every cell lit. When one of your pieces lands, the box kicks, the cells flash, and a jagged pink zap
    /// with a spray of paper scraps runs from its nozzle to the piece. Original art: primitives only, no lettering.
    /// The box follows the glove art (it is never a child of the glove root, so glove smokes and the corpse copy are
    /// untouched) and finds the back of the hand from the glove mesh itself.
    /// </summary>
    public sealed class V020BuildEmitter : MonoBehaviour
    {
        public const int Cells = 10;
        public const float PulseSeconds = .35f, ZapSeconds = .3f, ScrapSeconds = .24f;
        const int Scraps = 8, ZapPoints = 12;

        R23PlayableLoop loop;
        R23VRActivities activities;
        Transform device, gloveRoot, nozzleTip, countLabel;
        Vector3 anchorPosition; Quaternion anchorRotation = Quaternion.identity;
        Mesh anchoredMesh;
        int hand = -1;
        readonly MeshRenderer[] cells = new MeshRenderer[Cells];
        MeshRenderer nozzleGlow;
        LineRenderer infinity, zap;
        TextMeshPro count;
        readonly Transform[] scraps = new Transform[Scraps];
        readonly Vector3[] scrapOffset = new Vector3[Scraps];
        Material body, tape, paper, rivet, pink, cellOn, cellOff, cellFlash, glowOff, glowOn, zapMaterial;
        float pulseAt = -10f, zapAt = -10f;
        Vector3 zapFrom, zapTo;
        int shownBalance = int.MinValue, lit = -1;
        bool shownInfinite, subscribed;

        // ---- read by captures and tests ----
        public Transform Device { get { return device; } }
        public bool Visible { get { return device != null && device.gameObject.activeInHierarchy; } }
        public bool Infinite { get { return shownInfinite; } }
        public int LitCells { get { return Mathf.Max(0, lit); } }
        public string CountCaption { get { return count == null || !count.gameObject.activeSelf ? "" : count.text; } }
        public int Hand { get { return hand; } }
        public bool Pulsing { get { return Time.unscaledTime - pulseAt < PulseSeconds; } }
        public bool ZapVisible { get { return zap != null && zap.enabled; } }
        /// <summary>Plays the placement burst toward <paramref name="target"/> (also called by the build event).</summary>
        public void Emit(Vector3 target)
        {
            if (device == null) return;
            pulseAt = Time.unscaledTime;
            if (!device.gameObject.activeInHierarchy) return;
            zapAt = Time.unscaledTime; zapFrom = nozzleTip.position; zapTo = target;
            var rng = new System.Random(Environment.TickCount);
            for (int i = 0; i < Scraps; i++)
                scrapOffset[i] = new Vector3((float)rng.NextDouble() - .5f, (float)rng.NextDouble() - .5f, (float)rng.NextDouble() - .5f) * .35f;
            Animate(Time.unscaledTime);
        }

        void Awake() { activities = GetComponent<R23VRActivities>(); loop = GetComponentInParent<R23PlayableLoop>(); }

        void OnEnable() { Application.onBeforeRender += Follow; }
        void OnDisable() { Application.onBeforeRender -= Follow; if (device != null) device.gameObject.SetActive(false); }

        void OnDestroy()
        {
            if (activities != null && subscribed) activities.LocalBuildPlaced -= OnPlaced;
            if (device != null) Destroy(device.gameObject);
            if (zapRoot != null) Destroy(zapRoot.gameObject);
            foreach (var m in new[] { body, tape, paper, rivet, pink, cellOn, cellOff, cellFlash, glowOff, glowOn, zapMaterial }) if (m != null) Destroy(m);
        }

        void OnPlaced(Vector3 centre, int builtWith) { Emit(centre); }

        void LateUpdate()
        {
            if (activities == null) activities = GetComponent<R23VRActivities>();
            if (loop == null) loop = GetComponentInParent<R23PlayableLoop>();
            if (activities == null || loop == null || loop.Gameplay == null || loop.Rig == null) return;
            if (!subscribed) { activities.LocalBuildPlaced += OnPlaced; subscribed = true; }
            int want = loop.Rig.PrimaryHand == 0 ? 0 : 1;
            var glove = want == 0 ? loop.Gameplay.SourceLeftGloveRoot : loop.Gameplay.SourceRightGloveRoot;
            if (glove == null) return;
            if (device == null) Build();
            if (want != hand || glove != gloveRoot) { hand = want; gloveRoot = glove; anchoredMesh = null; device.SetParent(glove.parent, false); }
            bool on = activities.ConstructionEnabled && glove.gameObject.activeInHierarchy && loop.Ready;
            if (device.gameObject.activeSelf != on) device.gameObject.SetActive(on);
            if (!on) { zap.enabled = false; foreach (var s in scraps) s.gameObject.SetActive(false); return; }
            Anchor();
            Follow();
            RefreshCount();
            Animate(Time.unscaledTime);
        }

        // ------------------------------------------------------------------ placement on the hand

        /// <summary>Corrected-grip frame (z = knuckles / gun bore, y = thumb side) expressed in glove-root space.</summary>
        Quaternion GripInGlove { get { return Quaternion.Inverse(R23TrackedGripPose.GloveLocalRotation(hand)) * R23TrackedGripPose.LocalRotation; } }
        /// <summary>Back of the hand in the grip frame: +x for the right hand, −x for the left.</summary>
        float Side { get { return hand == 0 ? -1f : 1f; } }

        void Anchor()
        {
            // The biggest mesh under the glove root is the glove; find the back of the hand on it once per mesh.
            MeshFilter best = null;
            foreach (var f in gloveRoot.GetComponentsInChildren<MeshFilter>(true))
                if (f.sharedMesh != null && f.sharedMesh.isReadable && (best == null || f.sharedMesh.vertexCount > best.sharedMesh.vertexCount)) best = f;
            var mesh = best != null && best.sharedMesh.vertexCount >= 200 ? best.sharedMesh : null;
            if (mesh == anchoredMesh && anchoredMesh != null) return;
            var grip = GripInGlove;
            var toGrip = Matrix4x4.Rotate(Quaternion.Inverse(grip));
            Vector3 back = new Vector3(Side * .036f, .004f, -.012f); // fallback before the glove loads
            if (mesh != null)
            {
                var m = toGrip * gloveRoot.worldToLocalMatrix * best.transform.localToWorldMatrix;
                var v = mesh.vertices;
                float zMin = float.MaxValue, zMax = float.MinValue;
                for (int i = 0; i < v.Length; i++) { float z = m.MultiplyPoint3x4(v[i]).z; zMin = Mathf.Min(zMin, z); zMax = Mathf.Max(zMax, z); }
                // Between the wrist and the knuckles (curled fingers lie past them).
                float a = zMin + (zMax - zMin) * .22f, b = zMin + (zMax - zMin) * .52f;
                float top = float.MinValue;
                for (int i = 0; i < v.Length; i++) { var p = m.MultiplyPoint3x4(v[i]); if (p.z >= a && p.z <= b) top = Mathf.Max(top, Side * p.x); }
                Vector3 sum = Vector3.zero; int n = 0;
                for (int i = 0; i < v.Length; i++) { var p = m.MultiplyPoint3x4(v[i]); if (p.z >= a && p.z <= b && Side * p.x >= top - .006f) { sum += p; n++; } }
                if (n > 0) back = sum / n;
                anchoredMesh = mesh;
            }
            anchorPosition = grip * (back + new Vector3(Side * .001f, 0f, 0f));
            anchorRotation = grip * Quaternion.LookRotation(Vector3.forward, new Vector3(Side, 0f, 0f));
        }

        void Follow()
        {
            if (device == null || gloveRoot == null || !device.gameObject.activeSelf) return;
            float k = Mathf.Clamp01((Time.unscaledTime - pulseAt) / PulseSeconds);
            float kick = ZineFeedback.ReduceMotion ? 0f : (1f - k) * (1f - k);
            device.SetPositionAndRotation(gloveRoot.TransformPoint(anchorPosition), gloveRoot.rotation * anchorRotation);
            device.localScale = Vector3.one * (1f + .18f * kick);
        }

        // ------------------------------------------------------------------ count

        void RefreshCount()
        {
            int balance = activities.Balance;
            bool infinite = activities.InfiniteBuilds || balance >= 999;
            if (balance == shownBalance && infinite == shownInfinite) return;
            shownBalance = balance; shownInfinite = infinite;
            // One cell per charge: all ten lit while you have plenty, then you watch the last ten go out one by one.
            int on = infinite ? Cells : Mathf.Clamp(balance, 0, Cells);
            lit = on;
            count.gameObject.SetActive(!infinite);
            infinity.enabled = infinite;
            if (!infinite) ZineText.Set(count, Mathf.Max(0, balance).ToString());
            count.color = balance <= 0 && !infinite ? ZineTheme.Enemy : ZineTheme.Toner;
        }

        void Animate(float now)
        {
            if (device == null) return;
            float since = now - pulseAt;
            bool flash = since < .12f;
            for (int i = 0; i < Cells; i++)
            {
                // Infinite: a slow chase runs through the lit cells so the loop reads as "never runs out".
                bool on = i < lit;
                bool chaseDim = shownInfinite && !ZineFeedback.ReduceMotion && ((int)(now * 6f) % Cells) == i;
                cells[i].sharedMaterial = flash ? cellFlash : on && !chaseDim ? cellOn : cellOff;
            }
            nozzleGlow.sharedMaterial = since < PulseSeconds ? glowOn : glowOff;

            float z = now - zapAt;
            bool zapping = z < ZapSeconds;
            zap.enabled = zapping;
            if (zapping)
            {
                // Jagged, re-jittered every frame; the line thins out instead of fading (never transparent).
                var rng = new System.Random((int)(now * 60f));
                float length = Vector3.Distance(zapFrom, zapTo);
                Vector3 dir = (zapTo - zapFrom) / Mathf.Max(.001f, length);
                Vector3 n1 = Vector3.Cross(dir, Vector3.up); if (n1.sqrMagnitude < .01f) n1 = Vector3.Cross(dir, Vector3.right); n1.Normalize();
                Vector3 n2 = Vector3.Cross(dir, n1);
                float reach = Mathf.Clamp01(z / .08f);
                for (int i = 0; i < ZapPoints; i++)
                {
                    float u = (float)i / (ZapPoints - 1) * reach;
                    float j = i == 0 || i == ZapPoints - 1 ? 0f : Mathf.Min(.12f, length * .05f) * Mathf.Sin(u * Mathf.PI);
                    zap.SetPosition(i, zapFrom + dir * length * u + n1 * j * ((float)rng.NextDouble() * 2f - 1f) + n2 * j * ((float)rng.NextDouble() * 2f - 1f));
                }
                float w = Mathf.Lerp(.014f, .002f, z / ZapSeconds);
                zap.startWidth = w; zap.endWidth = w * .5f;
            }
            float s = z / ScrapSeconds;
            for (int i = 0; i < Scraps; i++)
            {
                bool on = s < 1f && s >= 0f;
                if (scraps[i].gameObject.activeSelf != on) scraps[i].gameObject.SetActive(on);
                if (!on) continue;
                // Each scrap leaves the nozzle on its own arc and lands on the piece.
                float u = Mathf.Clamp01(s * (1f + i * .06f));
                var arc = scrapOffset[i] * Mathf.Sin(u * Mathf.PI);
                scraps[i].position = Vector3.Lerp(zapFrom, zapTo, u * u * (3f - 2f * u)) + arc;
                scraps[i].rotation = Quaternion.Euler(u * 720f + i * 40f, u * 540f + i * 70f, 0f);
                scraps[i].localScale = Vector3.one * Mathf.Lerp(.018f, .03f, u);
            }
        }

        // ------------------------------------------------------------------ build

        static Material Lit(string name, Color colour, float metal, float smooth)
        {
            var shader = Shader.Find("Universal Render Pipeline/Lit");
            var m = new Material(shader) { name = name };
            m.SetColor("_BaseColor", colour); m.color = colour; m.SetFloat("_Metallic", metal); m.SetFloat("_Smoothness", smooth);
            return m;
        }

        static Material Unlit(string name, Color colour)
        {
            var m = new Material(Shader.Find("Universal Render Pipeline/Unlit")) { name = name };
            m.SetColor("_BaseColor", colour); m.color = colour;
            return m;
        }

        MeshRenderer Box(string name, Transform parent, Vector3 size, Vector3 at, Material material, Quaternion? rotation = null, PrimitiveType type = PrimitiveType.Cube)
        {
            var go = GameObject.CreatePrimitive(type);
            go.name = name;
            var collider = go.GetComponent<Collider>(); if (collider != null) { collider.enabled = false; Destroy(collider); }
            go.transform.SetParent(parent, false);
            go.transform.localPosition = at;
            go.transform.localRotation = rotation ?? Quaternion.identity;
            go.transform.localScale = size;
            var r = go.GetComponent<MeshRenderer>();
            r.sharedMaterial = material;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            return r;
        }

        void Build()
        {
            body = Lit("Rivet hive tin", new Color(.16f, .15f, .15f), .65f, .45f);
            tape = Lit("Rivet hive duct tape", ZineTheme.Silver * .8f, .2f, .55f);
            paper = Unlit("Rivet hive label", ZineTheme.PaperShown);
            rivet = Lit("Rivet hive rivets", new Color(.72f, .7f, .66f), .9f, .7f);
            pink = Lit("Rivet hive pink", ZineTheme.Pink, .1f, .4f);
            cellOn = Unlit("Rivet hive cell lit", ZineTheme.Gold);
            cellOff = Unlit("Rivet hive cell empty", new Color(.22f, .2f, .19f));
            cellFlash = Unlit("Rivet hive cell flash", new Color(1f, .97f, .9f));
            glowOff = Unlit("Rivet hive nozzle", new Color(.35f, .05f, .18f));
            glowOn = Unlit("Rivet hive nozzle lit", ZineTheme.Pink);
            zapMaterial = new Material(Resources.Load<Shader>("R23GunFeedback")) { name = "Rivet hive zap" };
            zapMaterial.SetColor("_Color", new Color(2.6f, .35f, 1.3f)); zapMaterial.SetFloat("_Cull", 0);

            device = new GameObject("V020 build emitter (rivet hive)").transform;
            device.gameObject.layer = 0;
            // Device space: x across the hand, y out of the back of the hand (the face you read), z toward the knuckles.
            Box("Duct tape strap", device, new Vector3(.074f, .004f, .026f), new Vector3(0, .002f, -.004f), tape);
            Box("Tin body", device, new Vector3(.046f, .014f, .058f), new Vector3(0, .009f, 0), body);
            Box("Gauge well", device, new Vector3(.038f, .0012f, .03f), new Vector3(0, .0162f, .006f), cellOff);
            for (int i = 0; i < Cells; i++)
            {
                int col = i % 5, row = i / 5;
                cells[i] = Box("Cell " + i, device, new Vector3(.0058f, .0014f, .0115f), new Vector3(-.0136f + col * .0068f, .0168f, -.0005f + row * .0135f), cellOff);
            }
            // Wrist end: a paper tape label with the count stamped on it (or the infinity loop).
            countLabel = Box("Count label", device, new Vector3(.04f, .0012f, .013f), new Vector3(0, .0162f, -.0205f), paper, Quaternion.Euler(0, 2.5f, 0)).transform;
            count = ZineText.Create(device, "Count", "", ZineFont.Anton, 1.15f, ZineTheme.HandDistance, ZineTheme.Toner, .036f);
            count.transform.localPosition = new Vector3(0, .0172f, -.0205f);
            count.transform.localRotation = Quaternion.LookRotation(Vector3.down, Vector3.forward);
            count.gameObject.layer = 0;
            var loopGo = new GameObject("Infinity loop"); loopGo.transform.SetParent(device, false);
            infinity = loopGo.AddComponent<LineRenderer>();
            infinity.useWorldSpace = false; infinity.loop = true; infinity.positionCount = 40; infinity.widthMultiplier = .0026f;
            infinity.sharedMaterial = glowOn; infinity.alignment = LineAlignment.TransformZ;
            loopGo.transform.localRotation = Quaternion.LookRotation(Vector3.down, Vector3.forward);
            loopGo.transform.localPosition = new Vector3(0, .0174f, -.0205f);
            for (int i = 0; i < 40; i++)
            {
                float t = i / 40f * Mathf.PI * 2f, d = 1f + Mathf.Sin(t) * Mathf.Sin(t);
                infinity.SetPosition(i, new Vector3(.0125f * Mathf.Cos(t) / d, .0125f * Mathf.Sin(t) * Mathf.Cos(t) / d, 0f));
            }
            infinity.enabled = false;
            // Knuckle end: the nozzle the builds come out of, with a pink ring and a glowing tip.
            var nozzleTurn = Quaternion.Euler(90f, 0f, 0f);
            Box("Nozzle", device, new Vector3(.012f, .009f, .012f), new Vector3(0, .009f, .036f), body, nozzleTurn, PrimitiveType.Cylinder);
            Box("Nozzle ring", device, new Vector3(.0145f, .0018f, .0145f), new Vector3(0, .009f, .0305f), pink, nozzleTurn, PrimitiveType.Cylinder);
            nozzleGlow = Box("Nozzle tip", device, new Vector3(.009f, .0008f, .009f), new Vector3(0, .009f, .0452f), glowOff, nozzleTurn, PrimitiveType.Cylinder);
            nozzleTip = nozzleGlow.transform;
            foreach (var x in new[] { -.019f, .019f }) foreach (var z in new[] { -.025f, .025f })
                Box("Rivet", device, new Vector3(.0042f, .0012f, .0042f), new Vector3(x, .0162f, z), rivet, null, PrimitiveType.Cylinder);
            // Strap stitches: two pink safety-pin bars over the tape at each side.
            foreach (var x in new[] { -.031f, .031f })
                Box("Safety pin", device, new Vector3(.0024f, .0016f, .02f), new Vector3(x, .0045f, -.004f), pink);

            // The zap and scraps live in world space (unscaled by the box's kick).
            var zapGo = new GameObject("V020 build zap");
            zapRoot = zapGo.transform;
            zap = zapGo.AddComponent<LineRenderer>();
            zap.useWorldSpace = true; zap.positionCount = ZapPoints; zap.sharedMaterial = zapMaterial; zap.enabled = false;
            zap.numCapVertices = 2;
            for (int i = 0; i < Scraps; i++)
            {
                var m = i % 3 == 0 ? pink : i % 3 == 1 ? cellOn : paper;
                scraps[i] = Box("Scrap " + i, zapRoot, new Vector3(1f, .35f, 1f), Vector3.zero, m, null, PrimitiveType.Quad).transform;
                scraps[i].gameObject.SetActive(false);
            }
            device.gameObject.SetActive(false);
        }

        Transform zapRoot;
    }
}
#endif
