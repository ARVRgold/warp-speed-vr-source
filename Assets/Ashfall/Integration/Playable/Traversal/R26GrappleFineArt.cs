#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEngine;
using Ashfall.Integration.Playable.Networking;
using Object = UnityEngine.Object;

namespace Ashfall.Integration.Playable.Traversal
{
    internal sealed class R26GrappleFineArt : MonoBehaviour
    {
        const string ResourcePath = "R26Grapple/kestrel";
        static readonly Vector3 Muzzle = new Vector3(0, .04f, .32f);
        static readonly Vector3 Ferrule = new Vector3(0, .04f, .28f);
        static readonly Vector3 ReelPivot = new Vector3(0, .029f, .112f);
        static readonly string[] Slots = { "chassis", "reel", "docked", "claw", "lamps" };
        static readonly List<R26GrappleFineArt> Held = new List<R26GrappleFineArt>();
        static Dictionary<string, Mesh> meshes;
        static Material finish, light;
        static bool triedLoad;

        Transform reel;
        MeshRenderer docked;
        float activityUntil, spoolRate, angle;
        bool deployed, replica;
        int tetherFrame = -1;
        bool playerTether;
        R26GrappleTetherArt currentTether;

        internal Vector3 CableOutlet => transform.TransformPoint(Ferrule);
        internal float ReelAngle => angle;

        internal static bool TryBuild(Transform root)
        {
            if (!Load()) return false;

            var owner = root.gameObject.AddComponent<R26GrappleFineArt>();
            Add(root, "Kestrel chassis", "chassis", Vector3.zero, finish);
            owner.reel = Add(root, "Kestrel reel", "reel", ReelPivot, finish).transform;
            owner.docked = Add(root, "Kestrel docked claw", "docked", Vector3.zero, finish);
            Add(root, "Kestrel charge lights", "lamps", Vector3.zero, light);
            return true;
        }

        internal static Transform CreateClaw(Transform parent)
        {
            return Load() ? Add(parent, "Kestrel deployed claw", "claw", Vector3.zero, finish).transform : null;
        }

        static MeshRenderer Add(Transform parent, string name, string slot, Vector3 position, Material material)
        {
            var part = new GameObject(name);
            part.layer = parent.gameObject.layer;
            part.transform.SetParent(parent, false);
            part.transform.localPosition = position;
            part.AddComponent<MeshFilter>().sharedMesh = meshes[slot];
            var renderer = part.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = material;
            return renderer;
        }

        void OnEnable() { Held.Add(this); }

        void OnDisable()
        {
            Held.Remove(this);
            activityUntil = 0;
            spoolRate = 0;
            deployed = false;
            tetherFrame = -1;
            currentTether = null;
            if (docked != null) docked.enabled = true;
        }

        internal static R26GrappleFineArt LocalAtMuzzle(Vector3 origin)
        {
            foreach (var art in Held)
                if (!art.replica && (art.transform.TransformPoint(Muzzle) - origin).sqrMagnitude <= .012f * .012f)
                    return art;
            return null;
        }

        internal static R26GrappleFineArt RemoteFor(R24LanRemoteAvatar avatar, int hand)
        {
            if (avatar == null || avatar.HeldProfile != "grapple" ||
                !avatar.TryRemoteMuzzle(hand, out _, out _)) return null;
            Transform clone = null;
            // The clone's literal name includes a slash, which Transform.Find treats as a path.
            foreach (Transform child in avatar.transform)
                if (child.name == "Remote held / grapple" && child.gameObject.activeInHierarchy)
                {
                    clone = child;
                    break;
                }
            if (clone == null) return null;
            if (clone.TryGetComponent<R26GrappleFineArt>(out var owner)) return owner;

            var reel = clone.Find("Kestrel reel");
            var dock = clone.Find("Kestrel docked claw");
            if (reel == null || dock == null || !dock.TryGetComponent<MeshRenderer>(out var renderer))
                return null;
            owner = clone.gameObject.AddComponent<R26GrappleFineArt>();
            owner.replica = true;
            owner.reel = reel;
            owner.docked = renderer;
            return owner;
        }

        internal bool Present(R26GrappleTetherArt tether, bool player, bool payingOut, float pull)
        {
            // Presence and player-pull receipts can arrive in opposite orders.
            // Give their shared launcher one visible cable and one deployed claw.
            if (tetherFrame == Time.frameCount && currentTether != tether)
            {
                if (playerTether && !player) return false;
                currentTether?.SuppressDuplicate();
            }
            tetherFrame = Time.frameCount;
            currentTether = tether;
            playerTether = player;
            activityUntil = Time.unscaledTime + .09f;
            deployed = true;
            spoolRate = payingOut ? -1150 : Mathf.Lerp(0, 790, Mathf.Clamp01(pull));
            docked.enabled = false;
            return true;
        }

        void LateUpdate()
        {
            if (reel == null) return;
            if (Time.unscaledTime >= activityUntil)
            {
                deployed = false;
                spoolRate = Mathf.MoveTowards(spoolRate, 0, Time.unscaledDeltaTime * 4000);
            }
            docked.enabled = !deployed;
            angle += spoolRate * Time.unscaledDeltaTime;
            reel.localRotation = Quaternion.AngleAxis(Mathf.Repeat(angle, 360), Vector3.right);
        }

        static bool Load()
        {
            if (triedLoad) return meshes != null;
            triedLoad = true;
            var data = Resources.Load<TextAsset>(ResourcePath);
            var albedo = Resources.Load<Texture2D>(ResourcePath + "-albedo");
            var surface = Resources.Load<Texture2D>(ResourcePath + "-surface");
            var fine = Resources.Load<Shader>("R26WeaponSkinFine");
            var lit = Shader.Find("Universal Render Pipeline/Lit");
            if (data == null || albedo == null || surface == null || fine == null || !fine.isSupported || lit == null)
            {
                Debug.LogWarning("Kestrel grapple art unavailable. Using the standard launcher.");
                return false;
            }

            var loaded = new Dictionary<string, Mesh>();
            try
            {
                using (var reader = new BinaryReader(new MemoryStream(data.bytes, false)))
                {
                    if (reader.ReadInt32() != 0x53363252 || reader.ReadInt32() != 2 ||
                        reader.ReadInt32() != Slots.Length)
                        throw new InvalidDataException("Kestrel skinbin header");

                    foreach (string slot in Slots)
                    {
                        // The exporter sorts slots by name. Validate them before exposing any renderers.
                        int length = reader.ReadInt32();
                        if (length < 1 || length > 16) throw new InvalidDataException("Kestrel slot name");
                        string name = Encoding.ASCII.GetString(reader.ReadBytes(length));
                        if (Array.IndexOf(Slots, name) < 0 || loaded.ContainsKey(name) || reader.ReadInt32() != 0)
                            throw new InvalidDataException("Kestrel slot " + name);
                        loaded.Add(name, ReadMesh(reader, name));
                    }

                    if (reader.BaseStream.Position != reader.BaseStream.Length)
                        throw new InvalidDataException("Kestrel skinbin trailing bytes");
                }
            }
            catch (Exception error) when (error is IOException || error is InvalidDataException)
            {
                foreach (var mesh in loaded.Values) Object.Destroy(mesh);
                Debug.LogWarning("Kestrel grapple art unavailable. Using the standard launcher. " + error.Message);
                return false;
            }

            finish = new Material(fine) { name = "Kestrel baked finishes", hideFlags = HideFlags.DontSave };
            finish.SetTexture("_AlbedoTex", albedo);
            finish.SetTexture("_SurfaceTex", surface);
            light = new Material(lit) { name = "Kestrel charge diodes", hideFlags = HideFlags.DontSave };
            light.color = new Color(.03f, .54f, .49f);
            light.EnableKeyword("_EMISSION");
            light.SetColor("_EmissionColor", new Color(.065f, .80f, .65f));
            meshes = loaded;
            return true;
        }

        static Mesh ReadMesh(BinaryReader reader, string name)
        {
            int vertices = reader.ReadInt32(), indices = reader.ReadInt32();
            if (vertices < 1 || vertices > 65535 || indices < 3 || indices > 196605 || indices % 3 != 0 ||
                reader.BaseStream.Length - reader.BaseStream.Position < vertices * 52L + indices * 4L)
                throw new InvalidDataException("Kestrel mesh size " + name);

            var positions = new Vector3[vertices];
            var normals = new Vector3[vertices];
            var tangents = new Vector4[vertices];
            var uv = new Vector2[vertices];
            var metals = new Color32[vertices];
            for (int i = 0; i < vertices; i++)
            {
                positions[i] = new Vector3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                normals[i] = new Vector3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                tangents[i] = new Vector4(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                uv[i] = new Vector2(reader.ReadSingle(), reader.ReadSingle());
                uint packed = reader.ReadUInt32();
                metals[i] = new Color32((byte)packed, 0, 0, 255);
                if (!Finite(positions[i].sqrMagnitude) || !Finite(normals[i].sqrMagnitude) ||
                    !Finite(tangents[i].sqrMagnitude) || !Finite(uv[i].sqrMagnitude))
                    throw new InvalidDataException("Kestrel mesh vertex " + name);
            }

            var triangles = new int[indices];
            for (int i = 0; i < indices; i++)
            {
                triangles[i] = reader.ReadInt32();
                if ((uint)triangles[i] >= (uint)vertices) throw new InvalidDataException("Kestrel mesh index " + name);
            }

            var mesh = new Mesh { name = "Kestrel " + name, hideFlags = HideFlags.DontSave };
            mesh.vertices = positions;
            mesh.normals = normals;
            mesh.tangents = tangents;
            mesh.uv = uv;
            mesh.colors32 = metals;
            mesh.triangles = triangles;
            mesh.UploadMeshData(false); // Existing held-art camera and bounds checks can read the mesh.
            return mesh;
        }

        static bool Finite(float value) { return !float.IsNaN(value) && !float.IsInfinity(value); }
    }
}
#endif
