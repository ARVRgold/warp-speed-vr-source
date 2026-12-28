#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Networking;
using Ashfall.Integration.Playable.World;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>One floor: its geometry, rooms, doors, named places and light. Only the room you are in and what its open doors show is drawn.</summary>
    internal sealed partial class PitFloor
    {
        internal sealed class Room { internal string Id, Name; internal int Index; internal Bounds[] Boxes; internal int[] Chunks, See; internal Color Light; internal float Level; internal readonly Dictionary<string, Vector4> Marks = new Dictionary<string, Vector4>(StringComparer.Ordinal); internal Renderer[] Renderers; internal bool Shown = true; internal Vector3 Middle; }
        internal sealed class Door { internal string Id, Kind; internal int A, B; internal Vector3 At; internal float Yaw, Wide, High; internal bool Open; internal PitRig Rig; internal BoxCollider Solid; internal Vector3 Shift; internal int Far; /* +1: room B lies ahead of it, -1: behind it, 0: unknown */ internal Vector3 Ahead { get { return Quaternion.Euler(0f, Yaw, 0f) * Vector3.forward; } }
            /// <summary>How far past the middle of the door (toward room B), or NaN outside of its doorway.</summary>
            internal float Along(Vector3 p) { var v = p - At; if (Far == 0 || v.y < -.6f || v.y > High + .6f || v.x * v.x + v.z * v.z > 6f) return float.NaN; var f = Ahead; float a = Vector3.Dot(v, f); return Mathf.Abs(a) > 1.35f || Mathf.Abs(v.x * f.z - v.z * f.x) > Wide * .5f + .1f ? float.NaN : a * Far; } }
        internal string Slug, Title, Failure; /// <summary>pit.json "water": per room { deep, haze, top }.</summary>
        internal PitNode Seas; internal bool Ready; internal float Progress; internal readonly List<Room> Rooms = new List<Room>(); internal readonly List<Door> Doors = new List<Door>(); internal PitNav Nav; internal R23PlayableMap Scene; internal readonly int Mask = Bots.R24RagdollRules.WorldMask;
        readonly Dictionary<string, int> roomAt = new Dictionary<string, int>(StringComparer.Ordinal); Vector3 home; readonly Transform stage; byte[] probes; Vector3 probeAt; Vector3Int probeSize; float probeCell = 2.5f; internal float Seconds;
        internal PitFloor(Transform stage) { this.stage = stage; home = stage.position; }
        internal Vector3 World(Vector3 p) { return home + p; }

        internal IEnumerator Load(string slug, string title, Camera eye, PitRun run)
        {
            float started = Time.realtimeSinceStartup; Slug = slug; Title = title; PitNode data = null;
            using (var request = ContentRequest.Get(PitFiles.Url("Floors/" + slug + "/pit.json")))
            { request.timeout = 15; yield return request.SendWebRequest(); if (request.result != UnityWebRequest.Result.Success) { Failure = title + " is not installed"; yield break; } try { data = PitNode.Parse(request.downloadHandler.text); } catch (Exception e) { Failure = "pit.json: " + e.Message; } }
            if (Failure != null) yield break; Progress = .05f;
            Scene = new GameObject("Pit floor " + slug).AddComponent<R23PlayableMap>(); Scene.transform.SetParent(stage, false); if (eye != null) Scene.BindViewCamera(eye); Scene.SetWorldVisible(false); Scene.LoadTrack("pit-" + slug, title, "Pit/Floors/" + slug);
            while (Scene.IsLoading) { Progress = Mathf.Min(.6f, Progress + Time.unscaledDeltaTime * .1f); yield return null; }
            if (!Scene.IsLoaded) { Failure = Scene.LoadError ?? "the floor did not load"; yield break; }
            var light = data["probes"]; if (light.Exists)
                using (var request = ContentRequest.Get(PitFiles.Url("Floors/" + slug + "/" + light["file"].S("probes.bytes"))))
                { yield return request.SendWebRequest(); if (request.result == UnityWebRequest.Result.Success) { probes = request.downloadHandler.data; probeCell = light["cell"].F(2.5f); probeAt = World(light["origin"].V3()); var n = light["size"].V3(); probeSize = new Vector3Int((int)n.x, (int)n.y, (int)n.z); if (probes.Length < probeSize.x * probeSize.y * probeSize.z * 3) { Debug.LogWarning("PIT light grid is too short"); probes = null; } } }
            Seas = data["water"]; try { Read(data); } catch (Exception e) { Failure = "pit.json: " + e.Message; yield break; }
            Scene.SetWorldVisible(true); Physics.SyncTransforms(); Progress = .7f; var all = new Bounds(); bool any = false; var boxes = new List<Bounds[]>(); foreach (var r in Rooms) { boxes.Add(r.Boxes); foreach (var b in r.Boxes) if (any) all.Encapsulate(b); else { all = b; any = true; } }
            Nav = new PitNav(all, Mask) { Layered = Seas != null || data["strips"].Exists || data["strip"].Exists, Levels = data["strips"].Exists || data["strip"].Exists ? Levels(data["inair"]) : null }; var build = Nav.Build(boxes, .012f); while (build.MoveNext()) { Progress = Mathf.Min(.95f, Progress + .002f); yield return null; }
            if (data["strips"].Exists) foreach (var d in Doors) Nav.Bridge(d.At, d.Yaw, d.Wide); /* floor 8 */
            foreach (var d in Doors) { Dress(d, run); Nav.Shut(d.At, d.Yaw, d.Wide, true); }
            yield return ReadShots(); /* after the places to stand are measured: foes and feet keep the plain boxes */
            Seconds = Time.realtimeSinceStartup - started; Progress = 1f; Ready = true; Debug.Log("PIT FLOOR " + slug + ": " + Rooms.Count + " rooms, " + Doors.Count + " doors, " + Nav.Nodes + " places to stand, " + Seconds.ToString("0.00") + " s");
        }
        /// <summary>The test yard: one bright box with a step, two pillars and marks all round. No files.</summary>
        internal void Plain(PitRun run, float w = 16f, float l = 20f, float h = 7f)
        {
            Slug = "plain"; Title = "THE YARD"; var root = new GameObject("Plain yard").transform; root.SetParent(stage, false); var paint = new Material(Shader.Find("Universal Render Pipeline/Unlit") ?? Shader.Find("Unlit/Color"));
            void Box(Vector3 at, Vector3 size, Color ink) { var g = GameObject.CreatePrimitive(PrimitiveType.Cube); g.transform.SetParent(root, false); g.transform.localPosition = at; g.transform.localScale = size; g.layer = 0; var m = new Material(paint); m.color = ink; if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", ink); g.GetComponent<Renderer>().sharedMaterial = m; }
            Box(new Vector3(0, -.5f, 0), new Vector3(w + 1, 1, l + 1), new Color(.62f, .58f, .5f)); Box(new Vector3(0, h * .5f, l * .5f + .25f), new Vector3(w + 1, h, .5f), new Color(.42f, .5f, .56f)); Box(new Vector3(0, h * .5f, -l * .5f - .25f), new Vector3(w + 1, h, .5f), new Color(.42f, .5f, .56f)); Box(new Vector3(w * .5f + .25f, h * .5f, 0), new Vector3(.5f, h, l), new Color(.36f, .44f, .5f)); Box(new Vector3(-w * .5f - .25f, h * .5f, 0), new Vector3(.5f, h, l), new Color(.36f, .44f, .5f));
            Box(new Vector3(-w * .28f, 1.2f, 1.5f), new Vector3(1.1f, 2.4f, 1.1f), new Color(.7f, .45f, .3f)); Box(new Vector3(w * .28f, 1.2f, 1.5f), new Vector3(1.1f, 2.4f, 1.1f), new Color(.7f, .45f, .3f));
            var r = new Room { Id = "yard", Name = "THE YARD", Light = new Color(.95f, .92f, .86f), Level = 1f, Chunks = new int[0], See = new int[0], Renderers = new Renderer[0] }; var box = new Bounds(); box.SetMinMax(World(new Vector3(-w * .5f, 0, -l * .5f)), World(new Vector3(w * .5f, h, l * .5f))); r.Boxes = new[] { box }; r.Middle = box.center; roomAt["yard"] = 0; Rooms.Add(r);
            void Put(string name, float x, float y, float z, float yaw) { var p = World(new Vector3(x, y, z)); r.Marks[name] = new Vector4(p.x, p.y, p.z, yaw); }
            for (int i = 0; i < 4; i++) Put("start" + (i + 1), i * 1.2f - 1.8f, 0, -l * .5f + 2f, 0f); for (int i = 0; i < 8; i++) Put("foe" + (i + 1), (i % 4 - 1.5f) * w * .22f, 0, l * .5f - 2f - (i / 4) * 2.5f, 180f); for (int i = 0; i < 4; i++) { Put("high" + (i + 1), (i - 1.5f) * w * .22f, h - .1f, l * .2f, 180f); Put("item" + (i + 1), (i - 1.5f) * 2f, 0, -l * .5f + 4f, 0f); } Put("nook", 0, 0, -l * .5f + 4f, 0f);
            Physics.SyncTransforms(); Nav = new PitNav(box, Mask); var build = Nav.Build(new List<Bounds[]> { r.Boxes }, 9f); while (build.MoveNext()) { } Progress = 1f; Ready = true;
        }
        void Read(PitNode data)
        {
            foreach (var n in data["rooms"].Rows)
            {
                var r = new Room { Id = n["id"].S(), Name = n["name"].S(), Index = Rooms.Count, Light = n["light"].C(Color.white), Level = n["level"].F(1f) }; roomAt[r.Id] = r.Index; Rooms.Add(r); var boxes = new List<Bounds>();
                foreach (var b in n["boxes"].Rows) { var box = new Bounds(); box.SetMinMax(World(new Vector3(b[0].F(), b[1].F(), b[2].F())), World(new Vector3(b[3].F(), b[4].F(), b[5].F()))); boxes.Add(box); } if (boxes.Count == 0) throw new FormatException("room " + r.Id + " has no box"); r.Boxes = boxes.ToArray(); r.Middle = boxes[0].center;
                var chunks = new List<int>(); foreach (var c in n["chunks"].Rows) chunks.Add(c.I()); r.Chunks = chunks.ToArray(); var drawn = new List<Renderer>(); foreach (int c in r.Chunks) { var t = Scene.TrackChunk(c); if (t != null) drawn.AddRange(t.GetComponentsInChildren<Renderer>(true)); } r.Renderers = drawn.ToArray();
            }
            int k = 0; foreach (var n in data["rooms"].Rows) { var see = new List<int>(); foreach (var s in n["see"].Rows) { int i; if (roomAt.TryGetValue(s.S(), out i)) see.Add(i); } Rooms[k++].See = see.ToArray(); }
            foreach (var pair in data["marks"].Pairs) { int i; if (!roomAt.TryGetValue(pair.Key, out i)) continue; foreach (var m in pair.Value.Pairs) { var p = World(m.Value.V3()); Rooms[i].Marks[m.Key] = new Vector4(p.x, p.y, p.z, m.Value[3].F()); } }
            foreach (var d in data["doors"].Rows) { int a, b; if (!roomAt.TryGetValue(d["a"].S(), out a)) a = -1; if (!roomAt.TryGetValue(d["b"].S(), out b)) b = -1; Doors.Add(new Door { Id = d["id"].S(), Kind = d["kind"].S("door"), A = a, B = b, At = World(d["at"].V3()), Yaw = d["yaw"].F(), Wide = d["w"].F(2f), High = d["h"].F(2.5f) }); } foreach (var d in Doors) { if (d.A < 0 || d.B < 0) continue; for (float far = 1.4f; far < 3.1f && d.Far == 0; far += .4f) { var p = d.At + Vector3.up * .5f; bool on = In(d.B, p + d.Ahead * far), back = In(d.B, p - d.Ahead * far); if (on != back) d.Far = on ? 1 : -1; } }
        }
        void Dress(Door d, PitRun run)
        {
            var wall = new GameObject("Pit door " + d.Id); wall.transform.SetParent(stage, false); wall.transform.SetPositionAndRotation(d.At, Quaternion.Euler(0, d.Yaw, 0)); wall.layer = 0; d.Solid = wall.AddComponent<BoxCollider>(); d.Solid.size = new Vector3(d.Wide + .2f, d.High + .2f, .25f); d.Solid.center = new Vector3(0, d.High * .5f, 0);
            var model = run.Prop(d.Kind) ?? run.Prop("door"); if (model != null) { d.Rig = new PitRig(model, stage, "Door " + d.Id); d.Rig.Root.SetPositionAndRotation(d.At, Quaternion.Euler(0, d.Yaw, 0)); d.Rig.Root.localScale = new Vector3(d.Wide / Mathf.Max(.1f, model.Data["wide"].F(d.Wide)), d.High / Mathf.Max(.1f, model.Height), 1f); d.Rig.Light = LightAt(d.At + Vector3.up); }
        }

        /// <summary>Floor 8: the heights of all marks somebody stands at, room by room (see PitNav.Levels).</summary>
        List<float[]> Levels(PitNode air) { var all = new List<float[]>(); foreach (var r in Rooms) { var none = new HashSet<string>(); foreach (var n in air[r.Id].Rows) none.Add(n.S()); var ys = new List<float>(); foreach (var m in r.Marks) if (!none.Contains(m.Key) && !ys.Exists(y => Mathf.Abs(y - m.Value.y) < .3f)) ys.Add(m.Value.y); all.Add(ys.ToArray()); } return all; }
        internal Room Find(string id) { int i; return roomAt.TryGetValue(id, out i) ? Rooms[i] : null; }
        // On the sill of a shut door the head may reach into the next room: the room you came from stays the one that is drawn.
        bool Inside(int room, Vector3 at, float more) { foreach (var b in Rooms[room].Boxes) if (at.x >= b.min.x - more && at.x <= b.max.x + more && at.z >= b.min.z - more && at.z <= b.max.z + more && at.y >= b.min.y - .6f && at.y <= b.max.y + .6f) return true; return false; }
        internal bool In(int room, Vector3 at) { foreach (var b in Rooms[room].Boxes) if (at.x >= b.min.x - .05f && at.x <= b.max.x + .05f && at.z >= b.min.z - .05f && at.z <= b.max.z + .05f && at.y >= b.min.y - .6f && at.y <= b.max.y + .6f) return true; return false; }
        /// <summary>The room of a place. The strip under a door belongs to one room's boxes; while the door is shut, whoever stands beyond it is in the other room (else he sees the old room and nothing of the new one, seen Dec 25, 2026).</summary>
        internal int RoomAt(Vector3 at) { int i = BoxAt(at); if (i < 0) return i; foreach (var d in Doors) { if (d.Open || d.A < 0 || d.B < 0 || d.A != i && d.B != i) continue; float along = d.Along(at); if (along > 0f) return d.B; if (along < 0f) return d.A; } return i; }
        internal int BoxAt(Vector3 at) { for (int i = 0; i < Rooms.Count; i++) foreach (var b in Rooms[i].Boxes) if (at.x >= b.min.x - .05f && at.x <= b.max.x + .05f && at.z >= b.min.z - .05f && at.z <= b.max.z + .05f && at.y >= b.min.y - .6f && at.y <= b.max.y + .6f) return i; return -1; }
        internal bool Mark(int room, string name, out Vector3 at, out float yaw) { Vector4 m; at = Vector3.zero; yaw = 0f; if (room < 0 || room >= Rooms.Count || !Rooms[room].Marks.TryGetValue(name, out m)) return false; at = new Vector3(m.x, m.y, m.z); yaw = m.w; return true; }
        internal int Marks(int room, string prefix) { int n = 0; while (Rooms[room].Marks.ContainsKey(prefix + (n + 1))) n++; return n; }
        internal Door DoorBetween(int a, int b) { foreach (var d in Doors) if (d.A == a && d.B == b || d.A == b && d.B == a) return d; return null; }
        internal Door FindDoor(string id) { foreach (var d in Doors) if (d.Id == id) return d; return null; }
        internal void SetDoor(Door d, bool open, PitRun run, bool quiet = false)
        {
            if (d == null || d.Open == open) return; d.Open = open; d.Solid.enabled = !open; Nav.Shut(d.At, d.Yaw, d.Wide, !open); if (d.Rig != null) d.Rig.Play(open ? "open" : "shut", quiet ? 20f : 1f, true); if (!quiet) { run.Sound.Play(open ? "door_open" : "door_shut", d.At + Vector3.up, 1f); }
            if (!open && !quiet) foreach (var b in run.Bodies)
            {
                // Whoever is in the way of a shutting door is put out of it, into the room everybody goes to: inside the door nobody can move (seen floating on floor 6).
                if (!b.Owned || !b.Standing) continue; float along = d.Along(b.Feet + Vector3.up * .3f); if (float.IsNaN(along) || Mathf.Abs(along) > .4f) continue; int to = run.Script == null ? -1 : run.Script.Bound; float side = to == d.B ? 1f : to == d.A ? -1f : along < 0f ? -1f : 1f;
                var feet = b.Feet + d.Ahead * (d.Far * (side * .52f - along)); if (run.Water.On) feet.y = Mathf.Max(d.At.y, Mathf.Min(feet.y, d.At.y + d.High - (b.Head.y - b.Feet.y) - .25f)); /* a swimmer under the lintel: not with the head into it */ b.Place(feet, Mathf.Atan2(b.Look.x, b.Look.z) * Mathf.Rad2Deg); var me = b as PitSelf; if (me != null) me.Blink = .3f; Debug.Log("PIT door " + d.Id + " put " + b.Index + " out of its way, " + along.ToString("0.00"));
            }
        }

        /// <summary>Is this a wall, a floor or a thing of this floor (not a door, not a foe)?</summary>
        internal bool Owns(Collider c) { return Scene != null && c.transform.IsChildOf(Scene.transform) || Scene == null && c.transform.parent != null && c.transform.parent.name == "Plain yard"; }
        /// <summary>Lowest floor of a room.</summary>
        internal float Bottom(int room) { float y = float.PositiveInfinity; foreach (var b in Rooms[room].Boxes) y = Mathf.Min(y, b.min.y); return y; }
        internal bool Near(int room, Vector3 at, float more) { foreach (var b in Rooms[room].Boxes) { var g = b; g.Expand(more * 2f); if (g.Contains(at)) return true; } return false; }
        /// <summary>Nothing solid between two points (doors count, foes do not).</summary>
        internal bool Clear(Vector3 a, Vector3 b) { return !Physics.Linecast(a, b, Mask, QueryTriggerInteraction.Ignore); }
        /// <summary>Keeps a flyer inside its room.</summary>
        internal Vector3 Inside(Vector3 at, int room, float radius, float tall)
        {
            if (room < 0 || room >= Rooms.Count) return at; Vector3 best = at; float least = float.PositiveInfinity; float m = Mathf.Min(.6f, radius); if (Seas != null && In(room, at + Vector3.right * m) && In(room, at + Vector3.left * m) && In(room, at + Vector3.forward * m) && In(room, at + Vector3.back * m) && In(room, at + Vector3.up * tall) && In(room, at + Vector3.down * .15f)) return at; /* wet floors: a canyon of many boxes is one sea, no fish stops at the seam between two of them */ foreach (var b in Rooms[room].Boxes) { var p = new Vector3(Mathf.Clamp(at.x, b.min.x + m, Mathf.Max(b.min.x + m, b.max.x - m)), Mathf.Clamp(at.y, b.min.y + .15f, Mathf.Max(b.min.y + .15f, b.max.y - tall)), Mathf.Clamp(at.z, b.min.z + m, Mathf.Max(b.min.z + m, b.max.z - m))); float d = (p - at).sqrMagnitude; if (d < least) { least = d; best = p; } } return best;
        }

        /// <summary>The painted light of a place, for whatever moves through it.</summary>
        internal Color LightAt(Vector3 at)
        {
            if (probes == null) { int i = RoomAt(at); return i < 0 ? new Color(.75f, .75f, .75f) : Rooms[i].Light * Rooms[i].Level; }
            var g = (at - probeAt) / probeCell - Vector3.one * .5f; int x = Mathf.Clamp(Mathf.FloorToInt(g.x), 0, probeSize.x - 2), y = Mathf.Clamp(Mathf.FloorToInt(g.y), 0, Mathf.Max(0, probeSize.y - 2)), z = Mathf.Clamp(Mathf.FloorToInt(g.z), 0, probeSize.z - 2); float fx = Mathf.Clamp01(g.x - x), fy = probeSize.y > 1 ? Mathf.Clamp01(g.y - y) : 0f, fz = Mathf.Clamp01(g.z - z); Vector3 sum = Vector3.zero; float weight = 0f;
            for (int k = 0; k < 8; k++) { int ix = x + (k & 1), iy = Mathf.Min(probeSize.y - 1, y + (k >> 1 & 1)), iz = z + (k >> 2); float w = ((k & 1) == 0 ? 1 - fx : fx) * ((k >> 1 & 1) == 0 ? 1 - fy : fy) * ((k >> 2) == 0 ? 1 - fz : fz); int p = (iz * probeSize.y + iy) * probeSize.x + ix; p *= 3; int r = probes[p], gg = probes[p + 1], b = probes[p + 2]; if (r + gg + b == 0) continue; sum += new Vector3(r, gg, b) * w; weight += w; } // black cells lie inside walls
            if (weight < .01f) return new Color(.3f, .3f, .35f); sum /= weight * 255f; return new Color(sum.x, sum.y, sum.z) * Dim;
        }
        internal float Dim = 1f;

        // ---- what is drawn
        int shownFor = -2, stoodIn = -2; int doorState;
        static readonly int DarkId = Shader.PropertyToID("_PitDark"); float dark;
        /// <summary>The painted rooms darken with the figures, a little less, so that nobody walks into walls; below a quarter they go out.</summary>
        void Darken(float dim) { float to = dim >= 1f ? 0f : 1f - Mathf.Pow(Mathf.Max(0f, dim), .6f) * Mathf.Clamp01(dim * 4f); if (Mathf.Abs(to - dark) < .002f && (to > 0f || dark == 0f)) return; dark = to; Shader.SetGlobalFloat(DarkId, to); }
        internal void Cull(Vector3 eye)
        {
            Darken(Dim);
            int here = RoomAt(eye), at = shownFor >= 0 && Inside(shownFor, eye, .3f) ? shownFor : here, state = 0; for (int i = 0; i < Doors.Count; i++) if (Doors[i].Open || Doors[i].Rig != null && Doors[i].Rig.ActionLeft > 0f) state |= 1 << (i & 31); if (at < 0) at = shownFor; if (at == shownFor && here == stoodIn && state == doorState || at < 0) return; shownFor = at; stoodIn = here; doorState = state; Views++;
            var on = new bool[Rooms.Count]; on[at] = true; foreach (int s in Rooms[at].See) if (Slug == "on-air" /* 0.4.1: under the open sky a shut door hides nothing */ || Linked(at, s, state)) on[s] = true; if (here >= 0) on[here] = true; SeeBeyond(at, state, on); ShotsSee(on); /* just inside a door that has shut behind you: the room you stand in is always drawn */ for (int i = 0; i < Rooms.Count; i++) if (Rooms[i].Shown != on[i]) { Rooms[i].Shown = on[i]; foreach (var r in Rooms[i].Renderers) if (r != null) r.enabled = on[i]; }
            foreach (var d in Doors) if (d.Rig != null) d.Rig.Renderer.enabled = d.A >= 0 && on[d.A] || d.B >= 0 && on[d.B];
        }
        bool Linked(int a, int b, int state)
        {
            // Along open doors from a to b, through seen rooms only.
            var reach = new HashSet<int> { a }; for (int pass = 0; pass < 4; pass++) for (int i = 0; i < Doors.Count; i++) { var d = Doors[i]; if ((state & 1 << (i & 31)) == 0) continue; if (reach.Contains(d.A)) reach.Add(d.B); else if (reach.Contains(d.B)) reach.Add(d.A); } if (reach.Contains(b)) return true; return DoorBetween(a, b) == null && Touching(a, b);
        }
        bool Touching(int a, int b) { foreach (var p in Rooms[a].Boxes) foreach (var q in Rooms[b].Boxes) { var g = p; g.Expand(.3f); if (g.Intersects(q)) return true; } return false; }
        internal int Views; // goes up whenever other rooms are drawn
        /// <summary>Does any of it reach into a room that is drawn? What stands outside of all rooms always counts as seen.</summary>
        internal bool Seen(Bounds b) { bool inside = false; for (int i = 0; i < Rooms.Count; i++) foreach (var p in Rooms[i].Boxes) { if (!b.Intersects(p)) continue; if (Rooms[i].Shown) return true; inside = true; } return !inside; }
        internal bool Drawn(int room) { return room < 0 || room >= Rooms.Count || Rooms[room].Shown; }
        internal void Step(float dt) { Nav.Step(dt); foreach (var d in Doors) if (d.Rig != null && (d.Rig.Busy && d.Rig.ActionLeft > 0f || d.Rig.Renderer.isVisible)) d.Rig.Step(dt); }
        internal void Dispose() { Darken(1f); ForgetSolids(); foreach (var d in Doors) { d.Rig?.Dispose(); if (d.Solid != null) UnityEngine.Object.Destroy(d.Solid.gameObject); } if (Scene != null) { Scene.DisposeMap(); UnityEngine.Object.Destroy(Scene.gameObject); } var plain = stage.Find("Plain yard"); if (plain != null) UnityEngine.Object.Destroy(plain.gameObject); Scene = null; Ready = false; }
    }
}
#endif
