#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>A foe that comes in hordes. Its rig still thinks, listens and gets hit like any other; who draws it is up to PitCrowd.</summary>
    internal interface IPitFan { /// <summary>Nothing has come off: a far one may be drawn from the baked poses.</summary>
        bool Whole { get; } /// <summary>Meters it still stands in the ground.</summary>
        float Sunk { get; } }

    /// <summary>
    /// THE CROWD (0.5.0): up to 36 fans at once for the price of two or three foes. Foes/fan/kit.bytes brings trunks, shirts and heads that go together in sixty ways.
    /// Beyond nine meters, or when the eight seats are taken, all of them are one mesh in baked poses that a picture holds (PIT_FAR); nearer ones sit in one of eight seats of a second mesh with real bones. Two materials, four drawing calls, however many come.
    /// What finds no seat is drawn by its own rig, as before. Only looks: rules, hits and the network know nothing of it.
    /// </summary>
    internal sealed class PitCrowd
    {
        internal const int Most = 36, Poses = 8, Sets = 4; const int Wide = 1024, Rows = 5, BoneRows = 768; const uint Magic = 0x4B544950;
        internal const int Walk = 0, Sway = 1, Cheer = 2, Fall = 3; internal static float Reach = 9f;
        sealed class Piece { public byte[] V; public ushort[] I; public int Count, From; public Vector3[] Pose; }
        readonly Dictionary<string, Piece> pieces = new Dictionary<string, Piece>(StringComparer.Ordinal); readonly PitRun run; readonly PitModel model; readonly GameObject body; readonly Mesh farMesh, nearMesh; readonly Material farPaint, nearPaint; readonly Texture2D pose, poseN; readonly MeshRenderer farLook, nearLook;
        internal readonly int Seats; readonly int bones, seatV, seatI; readonly Vector4[] slots = new Vector4[Most * Rows], skeleton = new Vector4[BoneRows], roots = new Vector4[24], seatLight = new Vector4[8];
        readonly PitFoe[] slotOf = new PitFoe[Most], seatOf; readonly bool[] far = new bool[Most], drawn = new bool[Most]; readonly int[] farFrom = new int[Most + 1], farStart = new int[Most + 1]; readonly uint[] farIndex, farNow; readonly Mesh[] alone = new Mesh[Most]; int farCount = -1, sat;
        static readonly int IdSlots = Shader.PropertyToID("_Slots"), IdBones = Shader.PropertyToID("_Bones"), IdRoot = Shader.PropertyToID("_Root"), IdLight = Shader.PropertyToID("_SeatLight");
        /// <summary>For the tests: what the last picture cost.</summary>
        internal int Fars, Nears, Alones, Corners; internal double Millis; readonly System.Diagnostics.Stopwatch watch = new System.Diagnostics.Stopwatch();

        internal static IEnumerator Load(PitRun run)
        {
            PitModel fan; if (run.Quiet || !run.FoeModels.TryGetValue("fan", out fan)) yield break; byte[] data = null; using (var request = ContentRequest.Get(PitFiles.Url("Foes/fan/kit.bytes"))) { request.timeout = 20; yield return request.SendWebRequest(); if (request.result == UnityWebRequest.Result.Success) data = request.downloadHandler.data; }
            if (data == null) { Debug.LogWarning("PIT CROWD no kit"); yield break; } try { run.Crowd = new PitCrowd(run, fan, data); } catch (Exception e) { Debug.LogWarning("PIT CROWD " + e.Message); }
        }
        static string Name(BinaryReader r) { var b = r.ReadBytes(16); int n = Array.IndexOf(b, (byte)0); return Encoding.ASCII.GetString(b, 0, n < 0 ? 16 : n); }
        /// <summary>The i-th of the sixty: body, shirt, head.</summary>
        static void Mix(int i, bool distant, string[] names) { int c = i * 23 % 60; string b = "abcd".Substring(c % 4, 1), f = distant ? "f" : ""; names[0] = f + "trunk_" + b; names[1] = f + "shirt_" + b + "_" + (1 + c / 4 % 3); names[2] = f + "head_" + (1 + c / 12 % 5); }

        PitCrowd(PitRun run, PitModel fan, byte[] data)
        {
            this.run = run; model = fan; bones = fan.Bones.Length; Seats = Mathf.Min(8, Mathf.Min(BoneRows / 3, 256) / bones); seatOf = new PitFoe[Seats]; int total = 0; using (var r = new BinaryReader(new MemoryStream(data)))
            {
                if (r.ReadUInt32() != Magic || r.ReadUInt32() != 1) throw new InvalidDataException("not a kit of version 1"); int n = r.ReadInt32(), s = r.ReadInt32(), k = r.ReadInt32(); if (s != Sets || k != Poses) throw new InvalidDataException("a kit of " + s + " sets, " + k + " poses"); for (int i = 0; i < s; i++) { Name(r); r.ReadSingle(); r.ReadUInt32(); }
                for (int i = 0; i < n; i++)
                {
                    string name = Name(r); int V = r.ReadInt32(), I = r.ReadInt32(); var p = new Piece { Count = V, V = Pack(r.ReadBytes(V * PitModel.Stride), V), I = new ushort[I] }; for (int j = 0; j < I; j++) p.I[j] = (ushort)r.ReadUInt32();
                    if (name[0] == 'f') { p.From = total; total += V; p.Pose = new Vector3[Sets * Poses * V * 2]; for (int j = 0; j < p.Pose.Length; j++) p.Pose[j] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle()); } pieces[name] = p;
                }
            }
            // ---- far: every corner of every pose stands in a picture
            int high = (Sets * Poses * total + Wide - 1) / Wide; var where = new ushort[Wide * high * 4]; var normal = new Color32[Wide * high]; foreach (var p in pieces.Values) if (p.Pose != null) { for (int q = 0; q < Sets * Poses; q++) for (int v = 0; v < p.Count; v++) { int to = q * total + p.From + v, from = (q * p.Count + v) * 2; var a = p.Pose[from]; var m = p.Pose[from + 1].normalized; where[to * 4] = Mathf.FloatToHalf(a.x); where[to * 4 + 1] = Mathf.FloatToHalf(a.y); where[to * 4 + 2] = Mathf.FloatToHalf(a.z); where[to * 4 + 3] = Mathf.FloatToHalf(1f); normal[to] = new Color32((byte)Mathf.RoundToInt((m.x * .5f + .5f) * 255f), (byte)Mathf.RoundToInt((m.y * .5f + .5f) * 255f), (byte)Mathf.RoundToInt((m.z * .5f + .5f) * 255f), 255); } p.Pose = null; }
            pose = new Texture2D(Wide, high, TextureFormat.RGBAHalf, false, true) { name = "pit crowd", filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp }; pose.SetPixelData(where, 0); pose.Apply(false, true); poseN = new Texture2D(Wide, high, TextureFormat.RGBA32, false, true) { name = "pit crowd n", filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp }; poseN.SetPixels32(normal); poseN.Apply(false, true);
            var names = new string[3]; var corners = new List<byte>(); var index = new List<uint>(); int at = 0; for (int i = 0; i < Most; i++)
            {
                Mix(i, true, names); farFrom[i] = at; farStart[i] = index.Count; foreach (string name in names) { var p = Get(name); for (int v = 0; v < p.Count; v++) { int o = v * PitModel.Stride; for (int b = 0; b < 12; b++) corners.Add(p.V[o + b]); for (int b = 24; b < 36; b++) corners.Add(p.V[o + b]); corners.AddRange(BitConverter.GetBytes((float)(p.From + v))); corners.AddRange(BitConverter.GetBytes((float)i)); } foreach (ushort t in p.I) index.Add((uint)(t + at)); at += p.Count; }
            }
            farFrom[Most] = at; farStart[Most] = index.Count; farIndex = index.ToArray(); farNow = new uint[farIndex.Length]; var none = MeshUpdateFlags.DontRecalculateBounds | MeshUpdateFlags.DontValidateIndices; farMesh = new Mesh { name = "pit crowd far" }; farMesh.SetVertexBufferParams(at, new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.Float32, 3), new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4), new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.Float32, 2), new VertexAttributeDescriptor(VertexAttribute.TexCoord1, VertexAttributeFormat.Float32, 2)); var all = corners.ToArray(); farMesh.SetVertexBufferData(all, 0, 0, all.Length, 0, none); farMesh.SetIndexBufferParams(farIndex.Length, IndexFormat.UInt32); farMesh.bounds = new Bounds(Vector3.zero, Vector3.one * 4000f);
            // ---- near: eight seats, each as big as the biggest fan
            for (int i = 0; i < Most; i++) { Mix(i, false, names); int v = 0, t = 0; foreach (string name in names) { var p = Get(name); v += p.Count; t += p.I.Length; } seatV = Mathf.Max(seatV, v); seatI = Mathf.Max(seatI, t); }
            if (seatV * Seats > 65535) Seats = 65535 / seatV; nearMesh = new Mesh { name = "pit crowd near" }; nearMesh.MarkDynamic(); nearMesh.SetVertexBufferParams(seatV * Seats, Layout); nearMesh.SetIndexBufferParams(seatI * Seats, IndexFormat.UInt16); nearMesh.SetVertexBufferData(new byte[seatV * Seats * PitModel.Stride], 0, 0, seatV * Seats * PitModel.Stride, 0, none); nearMesh.SetIndexBufferData(new ushort[seatI * Seats], 0, 0, seatI * Seats, none); nearMesh.subMeshCount = 1; nearMesh.SetSubMesh(0, new SubMeshDescriptor(0, seatI * Seats) { vertexCount = seatV * Seats }, none); nearMesh.bounds = farMesh.bounds; seatBytes = new byte[seatV * PitModel.Stride]; seatIndex = new ushort[seatI];
            var shader = Resources.Load<Shader>("PitCrowd"); farPaint = new Material(shader) { name = "pit crowd far" }; farPaint.EnableKeyword("PIT_FAR"); farPaint.SetTexture("_Skin", fan.Skin); farPaint.SetTexture("_Pose", pose); farPaint.SetTexture("_PoseN", poseN); farPaint.SetVector("_Kit", new Vector4(total, Wide, 0, 0)); nearPaint = new Material(shader) { name = "pit crowd near" }; nearPaint.SetTexture("_Skin", fan.Skin); nearPaint.SetFloat("_Each", bones);
            body = new GameObject("Pit crowd"); body.transform.SetParent(run.Stage, false); body.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity); farLook = Look("Far", farMesh, farPaint); nearLook = Look("Near", nearMesh, nearPaint); run.Fx.Extra += Shades; Debug.Log("PIT CROWD " + pieces.Count + " pieces, far " + at + " corners for " + Most + ", near " + Seats + " seats of " + seatV + ", " + bones + " bones, picture " + Wide + " x " + high);
        }
        static readonly VertexAttributeDescriptor[] Layout = { new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.Float32, 3), new VertexAttributeDescriptor(VertexAttribute.Normal, VertexAttributeFormat.Float32, 3), new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4), new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.Float32, 2), new VertexAttributeDescriptor(VertexAttribute.TexCoord1, VertexAttributeFormat.UNorm8, 4), new VertexAttributeDescriptor(VertexAttribute.TexCoord2, VertexAttributeFormat.UNorm8, 4) };
        MeshRenderer Look(string name, Mesh mesh, Material paint) { var go = new GameObject(name); go.transform.SetParent(body.transform, false); go.AddComponent<MeshFilter>().sharedMesh = mesh; var r = go.AddComponent<MeshRenderer>(); r.sharedMaterial = paint; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.motionVectorGenerationMode = MotionVectorGenerationMode.ForceNoMotion; r.enabled = false; return r; }
        Piece Get(string name) { Piece p; if (!pieces.TryGetValue(name, out p)) throw new InvalidDataException("the kit has no " + name); return p; }
        /// <summary>From the order of the file (uv before color) to the order of the mesh.</summary>
        static byte[] Pack(byte[] v, int n) { var to = new byte[v.Length]; for (int i = 0; i < n; i++) { int at = i * PitModel.Stride; Buffer.BlockCopy(v, at, to, at, 24); Buffer.BlockCopy(v, at + 32, to, at + 24, 4); Buffer.BlockCopy(v, at + 24, to, at + 28, 8); Buffer.BlockCopy(v, at + 36, to, at + 36, 8); } return to; }
        readonly string[] mix = new string[3]; readonly byte[] seatBytes; readonly ushort[] seatIndex;
        /// <summary>The whole fan of a slot in one piece, its bones moved to a seat.</summary>
        int Join(int slot, int shift, int first, byte[] corners, ushort[] index) { Mix(slot, false, mix); int v = 0, t = 0; foreach (string name in mix) { var p = Get(name); Buffer.BlockCopy(p.V, 0, corners, v * PitModel.Stride, p.V.Length); if (shift > 0) for (int i = 0; i < p.Count; i++) { int o = (v + i) * PitModel.Stride + 36; for (int b = 0; b < 4; b++) corners[o + b] = (byte)(corners[o + b] + shift); } foreach (ushort k in p.I) index[t++] = (ushort)(k + v + first); v += p.Count; } for (int i = t; i < index.Length; i++) index[i] = (ushort)first; return v; }
        void Sit(int seat, int slot) { int v = Join(slot, seat * bones, seat * seatV, seatBytes, seatIndex); var none = MeshUpdateFlags.DontRecalculateBounds | MeshUpdateFlags.DontValidateIndices; nearMesh.SetVertexBufferData(seatBytes, 0, seat * seatV * PitModel.Stride, v * PitModel.Stride, 0, none); nearMesh.SetIndexBufferData(seatIndex, 0, seat * seatI, seatI, none); }
        Mesh Alone(int slot) { if (alone[slot] != null) return alone[slot]; var c = new byte[seatV * PitModel.Stride]; var t = new ushort[seatI]; int v = Join(slot, 0, 0, c, t); var m = new Mesh { name = "pit fan " + slot }; var none = MeshUpdateFlags.DontRecalculateBounds | MeshUpdateFlags.DontValidateIndices; m.SetVertexBufferParams(v, Layout); m.SetVertexBufferData(c, 0, 0, v * PitModel.Stride, 0, none); m.SetIndexBufferParams(seatI, IndexFormat.UInt16); m.SetIndexBufferData(t, 0, 0, seatI, none); m.subMeshCount = 1; m.SetSubMesh(0, new SubMeshDescriptor(0, seatI) { vertexCount = v }, none); m.bounds = model.Mesh.bounds; m.UploadMeshData(true); return alone[slot] = m; }

        /// <summary>Its place in the baked poses, or -1: it does something only bones can do.</summary>
        static int Simple(PitFoe f, IPitFan fan, out float at, out bool loops) { at = 0f; loops = true; if (!fan.Whole) return -1; string what = f.Rig.Action; if (what == null) { bool moves = f.Rig.Base == "move"; if (f.Rig.Base == "stun") return -1; at = Mathf.Repeat(f.Rig.Beat * .5f, 1f) * Poses; return moves ? Walk : Sway; } if (what == "die") { loops = false; at = Mathf.Min(Poses - 1f, f.Rig.ActionTime / 1.2f * (Poses - 1)); return Fall; } at = Mathf.Repeat((f.Rig.Beat + f.Id % 2) * .5f, 1f) * Poses; switch (what) { case "sway": case "spawn": case "hurt": return Sway; case "cheer": case "knock": case "taunt": case "lean": return Cheer; case "home": return Walk; default: return -1; } }
        /// <summary>Somebody who only stands around: in the stands, behind a shop window. Nobody shoots at it, no machine speaks about it; it takes a slot that no foe needs.</summary>
        internal sealed class Extra { public Vector3 At; public float Yaw, Phase, Size = 1f, Lift; public int Set = Sway, Slot = -1; public Color Light = new Color(.6f, .6f, .7f); public bool Off; }
        internal readonly List<Extra> Extras = new List<Extra>();
        void PlaceExtras()
        {
            float beat = run.Score == null ? run.Clock * 2f : (float)(run.Score.Beat % 4096.0); foreach (var e in Extras) { if (e.Slot >= 0 && (slotOf[e.Slot] != null || e.Off)) { if (slotOf[e.Slot] == null) far[e.Slot] = false; extra[e.Slot] = false; e.Slot = -1; } if (e.Off) continue; if (e.Slot < 0) { for (int i = Most - 1; i >= 0 && e.Slot < 0; i--) if (slotOf[i] == null && !extra[i]) e.Slot = i; if (e.Slot < 0) continue; extra[e.Slot] = true; }
                far[e.Slot] = true; Fars++; var m = Matrix4x4.TRS(e.At + Vector3.up * e.Lift, Quaternion.Euler(0, e.Yaw, 0), Vector3.one * e.Size); int row = e.Slot * Rows; slots[row] = m.GetRow(0); slots[row + 1] = m.GetRow(1); slots[row + 2] = m.GetRow(2); slots[row + 3] = new Vector4(e.Light.r, e.Light.g, e.Light.b, 0f); slots[row + 4] = new Vector4(Mathf.Repeat((beat + e.Phase) * .5f, 1f) * Poses, e.Set, 1f, 0f); }
        }
        internal void NoExtras() { foreach (var e in Extras) if (e.Slot >= 0) { extra[e.Slot] = false; if (slotOf[e.Slot] == null) far[e.Slot] = false; } Extras.Clear(); }
        readonly bool[] extra = new bool[Most]; int stepped;
        /// <summary>Everybody puts a foot down at the same moment: that is one sound, not thirty-six.</summary>
        void Stomp() { if (run.Score == null || run.Sound == null) return; int beat = (int)(run.Score.Beat % 1e6); if (beat == stepped) return; stepped = beat; int n = 0; var sum = Vector3.zero; float least = 1e9f; var near = Vector3.zero; foreach (var f in run.Foes) if (f.Brain is IPitFan && !f.Dead && f.Vel.sqrMagnitude > .09f) { n++; sum += f.Pos; float d = (f.Pos - run.Eye).sqrMagnitude; if (d < least) { least = d; near = f.Pos; } } if (n > 3) run.Sound.Play("fan_stomp", Vector3.Lerp(near, sum / n, .4f), Mathf.Clamp(.25f + n * .025f, .3f, 1f)); }
        struct Near { public PitFoe Foe; public int Slot, Set; public float Far, At; public bool Loops; } readonly List<Near> close = new List<Near>();
        /// <summary>Once per picture, after everybody has moved.</summary>
        internal void Draw()
        {
            watch.Restart(); for (int i = 0; i < Most; i++) { var f = slotOf[i]; if (f != null && (f.Rig.Root == null || !run.Foes.Contains(f))) { slotOf[i] = null; far[i] = false; } } close.Clear(); Fars = Nears = Alones = 0;
            foreach (var f in run.Foes)
            {
                var fan = f.Brain as IPitFan; if (fan == null || !ReferenceEquals(f.Model, model)) continue; int slot = Array.IndexOf(slotOf, f); if (slot < 0) { for (int k = 0; k < Most && slot < 0; k++) { int s = (f.Id + k) % Most; if (slotOf[s] == null && !extra[s]) slot = s; } for (int k = 0; k < Most && slot < 0; k++) if (slotOf[k] == null) slot = k; if (slot < 0) { f.Rig.Lent = false; f.Rig.Renderer.forceRenderingOff = false; Alones++; continue; } slotOf[slot] = f; far[slot] = false; f.Rig.Renderer.GetComponent<MeshFilter>().sharedMesh = Alone(slot); }
                float at, away = Vector3.Distance(f.Middle, run.Eye); bool loops; int set = Simple(f, fan, out at, out loops); bool off = set >= 0 && away > (far[slot] ? Reach - .4f : Reach + .4f); far[slot] = off; if (!off) { close.Add(new Near { Foe = f, Slot = slot, Far = away + (set < 0 ? 0f : 1.5f) - (Seat(f) >= 0 ? 1f : 0f) /* who sits stays: no swapping to and fro */ - (away < 2.6f ? 4f : 0f) /* whoever is in your face comes first: no blocky head there */, Set = set, At = at, Loops = loops }); continue; }
                Away(f, slot, set, at, loops);
            }
            // The nearest get the seats; whoever sits keeps its seat as long as it can.
            close.Sort((a, b) => a.Far.CompareTo(b.Far)); for (int i = 0; i < Seats; i++) { var s = seatOf[i]; if (s == null) continue; int rank = -1; for (int k = 0; k < close.Count && rank < 0; k++) if (close[k].Foe == s) rank = k; if (rank < 0 || rank >= Seats) Leave(i); }
            for (int i = 0; i < close.Count; i++)
            {
                var n = close[i]; int seat = Seat(n.Foe); if (seat < 0 && i < Seats) { seat = Array.IndexOf(seatOf, null); if (seat >= 0) { seatOf[seat] = n.Foe; Sit(seat, n.Slot); } } if (seat < 0) { if (n.Set >= 0) { far[n.Slot] = true; Away(n.Foe, n.Slot, n.Set, n.At, n.Loops); } else { Lend(n.Foe, false); Alones++; } continue; } far[n.Slot] = false;
                Lend(n.Foe, true); n.Foe.Rig.Awake = true; Nears++; Put(seat * 3, n.Foe, 0f, roots); var c = n.Foe.Rig.Light; seatLight[seat] = new Vector4(c.r, c.g, c.b, n.Foe.Rig.Flash); Array.Copy(n.Foe.Rig.Rows, 0, skeleton, seat * bones * 3, bones * 3);
            }
            PlaceExtras(); Stomp(); Refill(); int sit = 0; for (int i = 0; i < Seats; i++) if (seatOf[i] != null) sit = i + 1; if (sit != sat && sit > 0) { sat = sit; nearMesh.SetSubMesh(0, new SubMeshDescriptor(0, seatI * sit) { vertexCount = seatV * sit }, MeshUpdateFlags.DontRecalculateBounds | MeshUpdateFlags.DontValidateIndices); } Corners = 0; farLook.enabled = Fars > 0; nearLook.enabled = Nears > 0; if (Fars > 0) { farPaint.SetVectorArray(IdSlots, slots); for (int i = 0; i < Most; i++) if (far[i]) Corners += farFrom[i + 1] - farFrom[i]; } if (Nears > 0) { nearPaint.SetVectorArray(IdBones, skeleton); nearPaint.SetVectorArray(IdRoot, roots); nearPaint.SetVectorArray(IdLight, seatLight); Corners += Nears * seatV; } Corners += Alones * seatV; Millis = watch.Elapsed.TotalMilliseconds;
        }
        void Away(PitFoe f, int slot, int set, float at, bool loops) { Fars++; Put(slot * Rows, f, ((IPitFan)f.Brain).Sunk, slots); var c = f.Rig.Light; slots[slot * Rows + 3] = new Vector4(c.r, c.g, c.b, f.Rig.Flash); slots[slot * Rows + 4] = new Vector4(at, set, loops ? 1f : 0f, 0f); Lend(f, true); int seat = Seat(f); if (seat >= 0) Leave(seat); }
        int Seat(PitFoe f) { return Array.IndexOf(seatOf, f); }
        void Leave(int seat) { seatOf[seat] = null; for (int b = 0; b < bones * 3; b++) skeleton[seat * bones * 3 + b] = Vector4.zero; }
        static void Lend(PitFoe f, bool on) { bool back = f.Rig.Lent && !on; f.Rig.Lent = on; f.Rig.Awake = !on; if (back) f.Rig.Step(0f, 0f, true); /* its own bones for its own renderer, at once */ if (f.Rig.Renderer.forceRenderingOff != on) f.Rig.Renderer.forceRenderingOff = on; }
        static void Put(int row, PitFoe f, float sunk, Vector4[] to) { var m = f.Rig.Root.localToWorldMatrix; var y = m.GetRow(1); y.w -= sunk; to[row] = m.GetRow(0); to[row + 1] = y; to[row + 2] = m.GetRow(2); }
        /// <summary>Only the far ones are in the list of triangles; it is written again when somebody comes or goes.</summary>
        void Refill() { bool same = farCount >= 0; for (int i = 0; i < Most; i++) { bool on = far[i] && (slotOf[i] != null || extra[i]); if (on != drawn[i]) { drawn[i] = on; same = false; } } if (same) return; farCount = 0; for (int i = 0; i < Most; i++) if (drawn[i]) { int n = farStart[i + 1] - farStart[i]; Array.Copy(farIndex, farStart[i], farNow, farCount, n); farCount += n; } var none = MeshUpdateFlags.DontRecalculateBounds | MeshUpdateFlags.DontValidateIndices; if (farCount > 0) farMesh.SetIndexBufferData(farNow, 0, 0, farCount, none); farMesh.subMeshCount = 1; farMesh.SetSubMesh(0, new SubMeshDescriptor(0, farCount) { vertexCount = farFrom[Most] }, none); }
        /// <summary>A round shade under each, drawn with the bits.</summary>
        void Shades(PitFx fx) { foreach (var f in run.Foes) { var fan = f.Brain as IPitFan; if (fan == null || f.Is(PitMood.Hidden | PitMood.Air)) continue; float r = .42f * f.Scale * (1f - Mathf.Clamp01(fan.Sunk / 1.75f)); var p = f.Pos + Vector3.up * .025f; if (r < .05f || (p - run.Eye).sqrMagnitude > 1600f) continue; fx.Quad(p + new Vector3(-r, 0, -r), p + new Vector3(-r, 0, r), p + new Vector3(r, 0, r), p + new Vector3(r, 0, -r), PitBit.Disc, new Color(.03f, .02f, .08f, .42f)); } }
        internal void Dispose() { if (run.Fx != null) run.Fx.Extra -= Shades; foreach (var m in alone) if (m != null) UnityEngine.Object.Destroy(m); UnityEngine.Object.Destroy(farMesh); UnityEngine.Object.Destroy(nearMesh); UnityEngine.Object.Destroy(farPaint); UnityEngine.Object.Destroy(nearPaint); UnityEngine.Object.Destroy(pose); UnityEngine.Object.Destroy(poseN); if (body != null) UnityEngine.Object.Destroy(body); }
    }
}
#endif
