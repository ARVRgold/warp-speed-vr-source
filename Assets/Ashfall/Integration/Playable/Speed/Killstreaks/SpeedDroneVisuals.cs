#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace Ashfall.Integration.Playable.Speed
{
    internal sealed class SpeedDroneVisuals
    {
        internal static readonly Color Crimson = new Color(1f, .055f, .18f);
        internal static readonly Color Volt = new Color(.84f, 1f, .20f);
        internal static readonly Color Amber = new Color(1f, .38f, .09f);
        static readonly int TintId = Shader.PropertyToID("_Tint");
        const int RingSegments = 72;

        readonly Transform root = new GameObject("SPEED Killstreaks").transform;
        readonly List<Mesh> meshes = new List<Mesh>();
        readonly List<Blast> blasts = new List<Blast>(3);
        readonly MaterialPropertyBlock tint = new MaterialPropertyBlock();

        internal readonly Material Steel, Armor, Rubber, Red, Green, Effects, Overlay;

        struct Blast
        {
            internal Transform Root, Core, Shell;
            internal Renderer CoreRenderer, ShellRenderer;
            internal LineRenderer Ring;
            internal float Age, Radius;
        }

        internal SpeedDroneVisuals()
        {
            Shader shader = Resources.Load<Shader>("SpeedReconMarker");
            Steel = Material(shader, new Color(.21f, .25f, .31f), metal: true, opaque: true);
            Armor = Material(shader, new Color(.095f, .10f, .135f), metal: true, opaque: true);
            Rubber = Material(shader, new Color(.044f, .050f, .065f), metal: true, opaque: true);
            Red = Material(shader, Crimson, opaque: true);
            Green = Material(shader, Volt, opaque: true);
            Effects = Material(shader, Color.white);
            Overlay = Material(shader, Crimson, overlay: true);
        }

        static Material Material(Shader shader, Color color, bool metal = false, bool opaque = false, bool overlay = false)
        {
            var material = new Material(shader) { name = "SPEED drone finish" };
            material.SetColor(TintId, color);
            material.SetFloat("_Metal", metal ? 1 : 0);
            material.SetInt("_ZWrite", opaque ? 1 : 0);
            material.SetInt("_ZTest", (int)(overlay ? CompareFunction.Always : CompareFunction.LessEqual));
            material.renderQueue = (int)(overlay ? RenderQueue.Overlay : opaque ? RenderQueue.Geometry : RenderQueue.Transparent);
            return material;
        }

        internal Transform Node(string name, Transform parent = null)
        {
            var node = new GameObject(name).transform;
            node.SetParent(parent != null ? parent : root, false);
            return node;
        }

        internal Transform Part(Transform parent, string name, PrimitiveType shape, Material material,
            Vector3 offset, Vector3 size, Vector3 euler = default)
        {
            var obj = GameObject.CreatePrimitive(shape);
            var collider = obj.GetComponent<Collider>();
            if (collider != null)
            {
                collider.enabled = false;
                Object.Destroy(collider);
            }
            obj.name = name;
            var part = obj.transform;
            part.SetParent(parent, false);
            part.localPosition = offset;
            part.localRotation = Quaternion.Euler(euler);
            part.localScale = size;
            Style(obj.GetComponent<Renderer>(), material);
            return part;
        }

        internal void Mesh(Transform parent, string name, Material material, Vector3[] vertices, int[] triangles)
        {
            var node = Node(name, parent);
            var mesh = new Mesh { name = name, vertices = vertices, triangles = triangles };
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            meshes.Add(mesh);
            node.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh;
            Style(node.gameObject.AddComponent<MeshRenderer>(), material);
        }

        static void Style(Renderer renderer, Material material)
        {
            renderer.sharedMaterial = material;
            renderer.shadowCastingMode = ShadowCastingMode.Off;
            renderer.receiveShadows = false;
            renderer.lightProbeUsage = LightProbeUsage.Off;
            renderer.reflectionProbeUsage = ReflectionProbeUsage.Off;
        }

        internal LineRenderer Line(Transform parent, string name, Material material, float width, int count, bool loop = false)
        {
            var line = Node(name, parent).gameObject.AddComponent<LineRenderer>();
            line.useWorldSpace = false;
            line.positionCount = count;
            line.loop = loop;
            line.startWidth = line.endWidth = width;
            Style(line, material);
            return line;
        }

        internal LineRenderer Ring(Transform parent, string name, Material material, float width)
        {
            var ring = Line(parent, name, material, width, RingSegments, true);
            for (int i = 0; i < RingSegments; i++)
            {
                float angle = i * Mathf.PI * 2 / RingSegments;
                ring.SetPosition(i, new Vector3(Mathf.Cos(angle), 0, Mathf.Sin(angle)));
            }
            return ring;
        }

        internal void Tint(Renderer renderer, Color color, float alpha = 1f)
        {
            color.a = alpha;
            tint.SetColor(TintId, color);
            renderer.SetPropertyBlock(tint);
        }

        internal void Explosion(Vector3 position, float radius)
        {
            var burst = Node("Concussive explosion");
            burst.position = position;
            var core = Part(burst, "Hot core", PrimitiveType.Sphere, Effects, Vector3.zero, Vector3.one);
            var shell = Part(burst, "Fireball", PrimitiveType.Sphere, Effects, Vector3.zero, Vector3.one);
            var blast = new Blast
            {
                Root = burst, Radius = radius, Core = core, Shell = shell,
                CoreRenderer = core.GetComponent<Renderer>(), ShellRenderer = shell.GetComponent<Renderer>(),
                Ring = Ring(burst, "Pressure wave", Effects, .14f),
            };
            PresentBlast(blast);
            blasts.Add(blast);
        }

        internal void Step(float dt)
        {
            for (int i = blasts.Count - 1; i >= 0; i--)
            {
                var blast = blasts[i];
                blast.Age += dt;
                if (blast.Age >= .85f)
                {
                    Object.Destroy(blast.Root.gameObject);
                    blasts.RemoveAt(i);
                    continue;
                }
                PresentBlast(blast);
                blasts[i] = blast;
            }
        }

        void PresentBlast(Blast blast)
        {
            float progress = blast.Age / .85f;
            float expand = 1 - Mathf.Pow(1 - progress, 3);
            blast.Core.localScale = Vector3.one * blast.Radius * (.09f + .65f * expand);
            blast.Shell.localScale = Vector3.one * blast.Radius * (.15f + .94f * expand);
            blast.Shell.localPosition = Vector3.up * (progress * blast.Radius * .18f);
            blast.Ring.transform.localScale = Vector3.one * blast.Radius * (.05f + expand);
            Tint(blast.CoreRenderer, Volt * 2.5f, .95f * Mathf.Max(0, 1 - progress * 2.9f));
            Tint(blast.ShellRenderer, Color.Lerp(Amber * 1.55f, Crimson, progress), .68f * (1 - progress));
            Tint(blast.Ring, Amber * 1.35f, .86f * (1 - progress));
        }

        internal void Dispose()
        {
            // The scene may have gone first.
            if (root != null) { root.gameObject.SetActive(false); Object.Destroy(root.gameObject); }
            foreach (var mesh in meshes) Object.Destroy(mesh);
            foreach (var material in new[] { Steel, Armor, Rubber, Red, Green, Effects, Overlay }) Object.Destroy(material);
        }
    }
}
#endif
