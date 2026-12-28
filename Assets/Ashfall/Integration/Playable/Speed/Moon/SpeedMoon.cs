#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.World;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// The plywood moon of THE GREEN ROOM (0.4.0). A map with a `moonMotion` block has a crescent one can stand on, hanging in its well: it rests
    /// at the stage (west), rides up to the top floor, rests there, rides down to the second floor (east), and back. Everything follows from the
    /// match clock, so every player in the room sees it at the same place; in the warmup it goes by the host's clock (alone: its own time). It carries whoever stands on it:
    /// the player through R23VRRig.Moon.cs, bots through R26BotRuntime.Moon.cs. The way it takes is checked offline by
    /// tools/speed-maps/green_room_checks.py (`place` is the same rule as `Where` here): nothing of the building stands in it, and wherever it
    /// stops or passes there is room for a standing body below it, so it never crushes anybody.
    /// Its looks (moonMotion.parts) are drawn with the map's own materials; light is painted on, because no lamp of the map can follow it.
    /// </summary>
    public sealed class SpeedMoon : MonoBehaviour
    {
        public const int Layer = 8;                                         // what players build: bodies, bots and bullets meet it, dropped guns fall past it
        const float Hear = 26f, Warn = 3f;
        public static SpeedMoon Active { get; private set; }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() { Active = null; }

        R23PlayableLoop loop; R27ForgeGameplay owner; R27ForgeMoon data; double clock, ahead; bool placed, looped; int phase = -1, warned = -1;
        readonly List<UnityEngine.Object> owned = new List<UnityEngine.Object>(); readonly List<Collider> body = new List<Collider>(); Renderer warning;

        /// <summary>Middle of its deck, map meters.</summary>
        internal Vector3 Deck { get; private set; }
        /// <summary>How far the last step moved it (world).</summary>
        internal Vector3 Moved { get; private set; }
        internal bool Riding { get { return (phase & 1) == 1; } }
        internal int Triangles { get; private set; } internal int Carried { get; private set; }
        /// <summary>One line for the tests.</summary>
        public static string State { get { return Active == null ? "no moon" : "moon at " + Active.Deck.ToString("F2") + " phase " + Active.phase + " triangles " + Active.Triangles + " colliders " + Active.body.Count; } }

        /// <summary>Once a frame, in a match or not. `heard`: the player is in the world and may hear it.</summary>
        internal static void Step(R23PlayableLoop loop, float dt, bool match, bool heard)
        {
            var map = loop.Map; var play = map != null && map.IsLoaded && map.IsForge ? map.ForgeGameplay : null; if (Active != null && Active.owner != play) Clear();
            if (Active == null) { if (play == null || play.moonMotion == null || !play.moonMotion.On) return; Create(loop, play); }
            Active.Run(dt, match, heard);
        }
        internal static void Clear() { if (Active != null) { Destroy(Active.gameObject); Active = null; } }
        static void Create(R23PlayableLoop loop, R27ForgeGameplay play)
        {
            var go = new GameObject("The moon"); var at = loop.Map.TrackGeometry; go.transform.SetParent(at != null ? at : loop.Map.transform, false); go.layer = Layer;
            var m = go.AddComponent<SpeedMoon>(); Active = m; m.loop = loop; m.owner = play; m.data = play.moonMotion; m.Build();
        }
        void OnDestroy() { if (looped) SpeedModifierBus.RaiseSfx("stop:hz_reel", Vector3.zero, 0f); foreach (var o in owned) if (o != null) Destroy(o); owned.Clear(); if (Active == this) Active = null; }

        // ---- the clock

        /// <summary>Where the deck is `t` seconds into the match. Phase 0 rest west, 1 up, 2 rest on top, 3 down to the east, 4 rest east, 5 up, 6 rest on top, 7 down to the west.</summary>
        internal static Vector3 Where(R27ForgeMoon d, double t, out int phase, out float left)
        {
            double half = d.ride + (double)d.rest, lap = half * 4, at = t % lap; if (at < 0) at += lap; int k = Math.Min(3, (int)(at / half)); float into = (float)(at - k * half); bool rides = into >= d.rest;
            phase = k * 2 + (rides ? 1 : 0); left = rides ? d.rest + d.ride - into : d.rest - into; bool west = k == 0 || k == 3; var low = west ? d.west : d.east;
            float up = (k & 1) == 1 ? 1f : 0f; if (rides) { float q = Mathf.Clamp01((into - d.rest) / d.ride); up = (k & 1) == 1 ? 1f - q : q; }
            float s = up * up * up * (up * (6f * up - 15f) + 10f), y = low[1] + (d.top[1] - low[1]) * s; var turn = west ? d.turnWest : d.turnEast; float x = Mathf.Clamp01((y - turn[0]) / (turn[1] - turn[0])); x = x * x * (3f - 2f * x);
            return new Vector3(low[0] + (d.top[0] - low[0]) * x, y, 0f);
        }

        void Run(float dt, bool match, bool heard)
        {
            var room = loop.LanSession != null ? loop.LanSession.Lobby : null; bool shared = room != null && room.State != Networking.R24LanLobbyState.Offline && room.ClockSynchronized;
            // Between two matches the room's clock leads. After the last second it goes on from there, so that nobody sees the moon jump behind the results.
            if (match) { if (shared && loop.MatchClock > clock) ahead = loop.MatchClock - room.EstimatedHostTime; } else if (shared && loop.LanSession.Room.Stage == Networking.R26RoomStage.FreeRoam) ahead = 0;
            clock = match ? loop.MatchClock : shared ? room.EstimatedHostTime + ahead : clock + dt; int now; float left; Vector3 deck = Where(data, clock, out now, out left), was = transform.position; bool jump = !placed || (deck - Deck).sqrMagnitude > 1f;
            if (jump || deck != Deck)
            {
                Deck = deck; transform.localPosition = deck; Moved = jump ? Vector3.zero : transform.position - was; Physics.SyncTransforms(); placed = true;
                if (!jump) { var bots = BotMove.R26BotRuntime.Active; Carried = bots == null ? 0 : bots.RideMoon(this); }
            }
            else Moved = Vector3.zero;
            if (warning != null) { bool lit = !Riding && left < Warn ? Mathf.Repeat(left, .5f) < .3f : true; if (warning.enabled != lit) warning.enabled = lit; }
            Sound(now, left, heard);
        }

        void Sound(int now, float left, bool heard)
        {
            Vector3 at = transform.position + Vector3.up * 1.2f; bool changed = now != phase; bool first = phase < 0; phase = now;
            Vector3 ear = loop.Rig != null && loop.Rig.Head != null ? loop.Rig.Head.transform.position : at; float near = heard ? Mathf.Clamp01(1f - Vector3.Distance(at, ear) / Hear) : 0f;
            if (Riding && near > 0f) { looped = true; SpeedModifierBus.RaiseSfx("loop:hz_reel", at, .5f * near); } else if (looped) { looped = false; SpeedModifierBus.RaiseSfx("stop:hz_reel", Vector3.zero, 0f); }
            if (!heard || first) return;
            if (changed) SpeedModifierBus.RaiseSfx("locked_thunk", at, Riding ? .55f : .85f);
            else if (!Riding && left < Warn && warned != now) { warned = now; SpeedModifierBus.RaiseSfx("hz_animatronic", at, .5f); }
            if (Riding || left > Warn) warned = -1;
        }

        // ---- who stands on it

        /// <summary>Feet (world) on the deck, with room for the step the moon just took.</summary>
        internal bool Under(Vector3 feet, float slack)
        {
            Vector3 p = transform.InverseTransformPoint(feet); return Mathf.Abs(p.x) < data.half && Mathf.Abs(p.z) < data.thick + .1f && p.y > -slack && p.y < slack;
        }
        internal bool Owns(Collider c) { return c != null && c.transform == transform; }
        /// <summary>Online a rider's place goes out in the moon's own frame, as a car's passenger's does (R24LanPose.CarId; the city's cars use the same numbers, but no map has both):
        /// the others put them on the moon they see themselves, so nobody hangs a step behind the deck while it rides.</summary>
        internal const byte NetId = 64;
        internal static void Mark(Networking.R24LanPose pose, Vector3 feet)
        {
            var m = Active; if (m == null || pose == null || !m.Under(feet, .35f)) return; var p = m.transform.InverseTransformPoint(feet);
            pose.CarId = NetId; pose.CarX = (short)Mathf.RoundToInt(100f * p.x); pose.CarZ = (short)Mathf.RoundToInt(100f * p.z);
        }

        // ---- building it, once per map

        void Box(float x0, float y0, float x1, float y1) { var b = gameObject.AddComponent<BoxCollider>(); b.center = new Vector3((x0 + x1) * .5f, (y0 + y1) * .5f, 0f); b.size = new Vector3(x1 - x0, y1 - y0, 2f * data.thick); body.Add(b); }
        void Build()
        {
            var r = gameObject.AddComponent<Rigidbody>(); r.isKinematic = true; r.useGravity = false; r.interpolation = RigidbodyInterpolation.None; float h = data.half, b = data.below, a = data.above;
            Box(-h * .80f, -b * .30f, h * .80f, 0f); Box(-h * .66f, -b * .68f, h * .66f, -b * .30f); Box(-h * .40f, -b, h * .40f, -b * .68f);
            for (int s = -1; s <= 1; s += 2) { float x0 = s < 0 ? -h : h * .80f, x1 = s < 0 ? -h * .80f : h; Box(x0, -b * .42f, x1, a * .60f); Box(s < 0 ? -h * .96f : h * .78f, a * .60f, s < 0 ? -h * .78f : h * .96f, a); }
            if (data.parts != null) foreach (var p in data.parts) try { Draw(p); } catch (Exception e) { Debug.LogWarning("SPEED moon: part " + p.material + " left out: " + e.Message); }
        }

        /// <summary>One material's mesh out of the map's gameplay.json. 18 bytes per corner: position (3 x int16 over 24 m), normal (3 x int8 and a spare byte),
        /// uv (2 x uint16 between uvLow and uvHigh), light and color (3 bytes times `bright` and a spare byte); then uint16 indices.</summary>
        void Draw(R27ForgeMoonPart p)
        {
            Material paint; if (!loop.Map.TryReadSourceMaterial(p.material, out paint)) throw new InvalidOperationException("the map has no such material");
            byte[] raw = Convert.FromBase64String(p.data); int n = p.corners, t = p.triangles * 3; if (n < 3 || n > 65535 || t < 3 || raw.Length != n * 18 + t * 2) throw new InvalidOperationException("wrong length");
            var v = new Vector3[n]; var normal = new Vector3[n]; var uv = new Vector2[n]; var c = new Color[n]; const float M = 24f / 32767f;
            for (int i = 0; i < n; i++)
            {
                int k = i * 18; v[i] = new Vector3(BitConverter.ToInt16(raw, k) * M, BitConverter.ToInt16(raw, k + 2) * M, BitConverter.ToInt16(raw, k + 4) * M); normal[i] = new Vector3((sbyte)raw[k + 6], (sbyte)raw[k + 7], (sbyte)raw[k + 8]).normalized;
                uv[i] = new Vector2(Mathf.Lerp(p.uvLow[0], p.uvHigh[0], BitConverter.ToUInt16(raw, k + 10) / 65535f), Mathf.Lerp(p.uvLow[1], p.uvHigh[1], BitConverter.ToUInt16(raw, k + 12) / 65535f)); float q = p.bright / 255f; c[i] = new Color(raw[k + 14] * q, raw[k + 15] * q, raw[k + 16] * q, raw[k + 17] / 255f);
            }
            var order = new int[t]; for (int i = 0; i < t; i++) order[i] = BitConverter.ToUInt16(raw, n * 18 + i * 2);
            var mesh = new Mesh { name = "Moon " + p.material, indexFormat = IndexFormat.UInt16 }; mesh.vertices = v; mesh.normals = normal; mesh.uv = uv; mesh.colors = c; mesh.triangles = order; mesh.RecalculateBounds(); mesh.UploadMeshData(true); owned.Add(mesh); Triangles += t / 3;
            var go = new GameObject("Moon " + p.name); go.layer = loop.Map.gameObject.layer; go.transform.SetParent(transform, false); go.AddComponent<MeshFilter>().sharedMesh = mesh; var view = go.AddComponent<MeshRenderer>(); view.sharedMaterial = paint;
            view.shadowCastingMode = ShadowCastingMode.Off; view.receiveShadows = false; view.lightProbeUsage = LightProbeUsage.Off; view.reflectionProbeUsage = ReflectionProbeUsage.Off; view.motionVectorGenerationMode = MotionVectorGenerationMode.ForceNoMotion; if (p.name == "bulbs") warning = view;
        }
    }
}
#endif
