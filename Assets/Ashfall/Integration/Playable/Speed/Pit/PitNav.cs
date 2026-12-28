#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// Where feet can go: a half-meter grid over every room with up to two storeys per cell, measured once from the floor's own collision.
    /// Foes follow distance fields (one per goal), so forty foes cost the same as one.
    /// </summary>
    internal sealed class PitNav
    {
        internal const float Cell = .5f, Climb = .46f, Tall = 1.35f; const int Straight = 10, Slant = 14;
        internal readonly int Mask; readonly Vector3 origin; readonly int wide, deep; readonly float[] height; readonly byte[] room, tight; readonly bool[] shut;
        internal int Nodes { get; private set; } internal bool Ready { get; private set; } internal int Rays;

        internal sealed class Field { internal int[] Cost; internal int Goal = -1; internal Vector3 At; internal float Age = 99f, Used = 99f; internal bool Big; }
        readonly List<Field> fields = new List<Field>(); readonly List<int>[] buckets = new List<int>[Slant + 1];

        internal PitNav(Bounds bounds, int mask)
        {
            Mask = mask; origin = bounds.min - new Vector3(Cell, 0, Cell); wide = Mathf.CeilToInt(bounds.size.x / Cell) + 3; deep = Mathf.CeilToInt(bounds.size.z / Cell) + 3;
            height = new float[wide * deep * 2]; room = new byte[wide * deep]; tight = new byte[wide * deep * 2]; shut = new bool[wide * deep]; for (int i = 0; i < height.Length; i++) height[i] = float.NaN;
            for (int i = 0; i < buckets.Length; i++) buckets[i] = new List<int>();
        }

        // boxes: the walkable insides per room (world space). Sliced: a few milliseconds a frame.
        internal IEnumerator Build(IList<Bounds[]> rooms, float budgetSeconds)
        {
            var hits = new RaycastHit[24]; float started = Time.realtimeSinceStartup;
            for (int r = 0; r < rooms.Count; r++) foreach (var box in rooms[r])
                {
                    int x0 = Mathf.Max(0, Mathf.FloorToInt((box.min.x - origin.x) / Cell)), x1 = Mathf.Min(wide - 1, Mathf.FloorToInt((box.max.x - origin.x) / Cell)), z0 = Mathf.Max(0, Mathf.FloorToInt((box.min.z - origin.z) / Cell)), z1 = Mathf.Min(deep - 1, Mathf.FloorToInt((box.max.z - origin.z) / Cell));
                    for (int z = z0; z <= z1; z++) for (int x = x0; x <= x1; x++)
                        {
                            int c = z * wide + x; if (room[c] != 0) continue; var at = Center(x, z); if (at.x < box.min.x || at.x > box.max.x || at.z < box.min.z || at.z > box.max.z) continue;
                            room[c] = (byte)(r + 1); Measure(c, at, box, hits);
                            if (Time.realtimeSinceStartup - started > budgetSeconds) { yield return null; started = Time.realtimeSinceStartup; }
                        }
                }
            Tighten(); Ready = true;
        }
        Vector3 Center(int x, int z) { return new Vector3(origin.x + (x + .5f) * Cell, 0f, origin.z + (z + .5f) * Cell); }
        /// <summary>One ray gives one hit per mesh: under an arch of the same mesh as the floor it never sees the floor, and every arch became a wall for foes. Layered: on from every hit, down to the last floor (0.5.0, floors with water).</summary>
        internal bool Layered;
        /// <summary>Floor 8: heights somebody stands at, per room. Where one cell has more than two storeys (a deck between the forest floor and a cornice), the two next to these heights count instead of the highest and the lowest.</summary>
        internal IList<float[]> Levels; readonly List<float> storeys = new List<float>(); float Off(float y, float[] levels) { float least = 99f; foreach (float l in levels) least = Mathf.Min(least, Mathf.Abs(l - y)); return least; }
        int Down(Vector3 from, float far, RaycastHit[] hits) { int n = 0; float left = far; while (n < hits.Length && left > .1f && Physics.Raycast(from, Vector3.down, out hits[n], left, Mask, QueryTriggerInteraction.Ignore)) { float d = hits[n].distance + .05f; hits[n].distance += far - left; n++; from.y -= d; left -= d; } return n; }
        void Measure(int c, Vector3 at, Bounds box, RaycastHit[] hits)
        {
            Rays++; int n = Layered ? Down(new Vector3(at.x, box.max.y - .05f, at.z), box.size.y + 1.5f, hits) : Physics.RaycastNonAlloc(new Vector3(at.x, box.max.y - .05f, at.z), Vector3.down, hits, box.size.y + 1.5f, Mask, QueryTriggerInteraction.Ignore); if (n == 0) return;
            Array.Sort(hits, 0, n, Lower.Instance); float low = float.NaN, high = float.NaN, above = box.max.y + 1f;
            var levels = Levels == null || room[c] < 1 || room[c] > Levels.Count ? null : Levels[room[c] - 1]; storeys.Clear();
            // From the ceiling down: a surface counts when somebody can stand on it (flat enough, room for a head, room for shoulders).
            for (int i = 0; i < n; i++)
            {
                float y = hits[i].point.y; bool fits = above - y >= Tall && hits[i].normal.y > .72f && !Physics.CheckSphere(new Vector3(at.x, y + .75f, at.z), .24f, Mask, QueryTriggerInteraction.Ignore);
                if (fits) { if (float.IsNaN(high)) high = y; low = y; if (levels != null) storeys.Add(y); }
                above = y;
            }
            if (levels != null && levels.Length > 0 && storeys.Count > 2) { int a = 0, b = -1; for (int i = 1; i < storeys.Count; i++) if (Off(storeys[i], levels) < Off(storeys[a], levels) - .05f) a = i; for (int i = 0; i < storeys.Count; i++) if (Mathf.Abs(storeys[i] - storeys[a]) > Climb && (b < 0 || Off(storeys[i], levels) < Off(storeys[b], levels) - .05f)) b = i; high = b < 0 ? storeys[a] : Mathf.Max(storeys[a], storeys[b]); low = b < 0 ? storeys[a] : Mathf.Min(storeys[a], storeys[b]); }
            if (float.IsNaN(low)) return; height[c * 2] = low; Nodes++; if (high - low > Climb) { height[c * 2 + 1] = high; Nodes++; }
        }
        sealed class Lower : IComparer<RaycastHit> { internal static readonly Lower Instance = new Lower(); public int Compare(RaycastHit a, RaycastHit b) { return a.distance.CompareTo(b.distance); } }

        static readonly int[] StepX = { 1, -1, 0, 0, 1, 1, -1, -1 }, StepZ = { 0, 0, 1, -1, 1, -1, 1, -1 };
        // The node one step away that can be walked to, or -1.
        int Next(int node, int d)
        {
            int c = node >> 1, x = c % wide + StepX[d], z = c / wide + StepZ[d]; if (x < 0 || z < 0 || x >= wide || z >= deep) return -1; int n = z * wide + x; if (shut[n]) return -1; float y = height[node];
            if (Mathf.Abs(height[n * 2] - y) <= Climb) return n * 2; if (Mathf.Abs(height[n * 2 + 1] - y) <= Climb) return n * 2 + 1; return -1; // comparisons with NaN are false
        }
        // tight: a node beside a wall or an edge; big foes stay off those.
        void Tighten()
        {
            for (int node = 0; node < height.Length; node++) { if (float.IsNaN(height[node])) continue; int open = 0; for (int d = 0; d < 8; d++) if (Next(node, d) >= 0) open++; tight[node] = (byte)(open < 8 ? 1 : 0); }
        }

        internal int Node(Vector3 at, float reach = 1.2f)
        {
            int x = Mathf.FloorToInt((at.x - origin.x) / Cell), z = Mathf.FloorToInt((at.z - origin.z) / Cell); if (x < 0 || z < 0 || x >= wide || z >= deep) return -1; int c = z * wide + x, best = -1; float least = reach;
            for (int k = 0; k < 2; k++) { float d = Mathf.Abs(height[c * 2 + k] - at.y); if (d <= least) { least = d; best = c * 2 + k; } }
            return best;
        }
        /// <summary>The place somebody stands on: the layer under the feet; right beside a block, whose top fills this cell, the floor of the cell next to it.</summary>
        int Under(Vector3 at)
        {
            int own = Node(at, Climb); if (own >= 0) return own; int x = Mathf.FloorToInt((at.x - origin.x) / Cell), z = Mathf.FloorToInt((at.z - origin.z) / Cell), best = -1; float least = 99f;
            for (int dz = -1; dz <= 1; dz++) for (int dx = -1; dx <= 1; dx++) { int nx = x + dx, nz = z + dz; if (nx < 0 || nz < 0 || nx >= wide || nz >= deep) continue; for (int k = 0; k < 2; k++) { int node = (nz * wide + nx) * 2 + k; if (float.IsNaN(height[node]) || Mathf.Abs(height[node] - at.y) > Climb) continue; float d = Flat(Place(node) - at).sqrMagnitude; if (d < least) { least = d; best = node; } } }
            return best >= 0 ? best : Node(at, 1.3f);
        }
        /// <summary>The nearest place to stand around a point (from: only places from where that goal can be reached).</summary>
        internal int Nearest(Vector3 at, float reach = 3f, bool roomy = false) { return Nearest(at, reach, roomy, null); }
        /// <summary>The same, but never through a wall into the next room.</summary>
        internal int NearestHere(Vector3 at, float reach, bool roomy, int home) { return Nearest(at, reach, roomy, null, home + 1); }
        int Nearest(Vector3 at, float reach, bool roomy, Field from, int home = 0)
        {
            int cx = Mathf.FloorToInt((at.x - origin.x) / Cell), cz = Mathf.FloorToInt((at.z - origin.z) / Cell), most = Mathf.CeilToInt(reach / Cell), best = -1; float least = float.PositiveInfinity;
            for (int z = Mathf.Max(0, cz - most); z <= Mathf.Min(deep - 1, cz + most); z++) for (int x = Mathf.Max(0, cx - most); x <= Mathf.Min(wide - 1, cx + most); x++)
                    for (int k = 0; k < 2; k++) { int node = (z * wide + x) * 2 + k; if (float.IsNaN(height[node]) || shut[z * wide + x] || home > 0 && room[z * wide + x] != home || roomy && tight[node] != 0 || from != null && from.Cost[node] == int.MaxValue) continue; var p = Place(node); float dy = p.y - at.y, d = (p.x - at.x) * (p.x - at.x) + (p.z - at.z) * (p.z - at.z) + dy * dy * (dy > 0 ? 4f : 1.2f); if (d < least) { least = d; best = node; } }
            return best;
        }
        /// <summary>The place nearest to a point that somebody can walk to from here (0.5.1).</summary>
        internal bool Within(Vector3 from, Vector3 near, out Vector3 at) { at = from; var f = To(from, false); if (f == null || f.Goal < 0) return false; int n = Nearest(near, 9f, true, f); if (n < 0) n = Nearest(near, 9f, false, f); if (n < 0) return false; at = Place(n); return true; }
        /// <summary>The heights one can stand at over a point: the lower and, if there is one, the upper storey (NaN: none).</summary>
        internal bool Heights(float px, float pz, out float low, out float high) { low = high = float.NaN; int x = Mathf.FloorToInt((px - origin.x) / Cell), z = Mathf.FloorToInt((pz - origin.z) / Cell); if (x < 0 || z < 0 || x >= wide || z >= deep) return false; low = height[(z * wide + x) * 2]; high = height[(z * wide + x) * 2 + 1]; return !float.IsNaN(low); }
        internal Vector3 Place(int node) { int c = node >> 1; var p = Center(c % wide, c / wide); p.y = height[node]; return p; }
        internal int RoomAt(Vector3 at) { int x = Mathf.FloorToInt((at.x - origin.x) / Cell), z = Mathf.FloorToInt((at.z - origin.z) / Cell); return x < 0 || z < 0 || x >= wide || z >= deep ? -1 : room[z * wide + x] - 1; }
        internal bool Walkable(Vector3 at, float reach = .7f) { int n = Node(at, reach); return n >= 0 && !shut[n >> 1]; }

        /// <summary>Floor 8: behind some doors the floor of one room ends a hand before that of the next begins. Feet do not notice it, a grid of rays does: whatever cell in the doorway has no floor at the height of the sill gets it.</summary>
        internal void Bridge(Vector3 at, float yaw, float width)
        {
            Vector3 side = Quaternion.Euler(0, yaw, 0) * Vector3.right, on = Quaternion.Euler(0, yaw, 0) * Vector3.forward; for (float s = -width * .5f + .3f; s <= width * .5f - .29f; s += Cell * .5f) for (float k = -1f; k <= 1.01f; k += Cell * .5f)
                {
                    var p = at + side * s + on * k; int x = Mathf.FloorToInt((p.x - origin.x) / Cell), z = Mathf.FloorToInt((p.z - origin.z) / Cell); if (x < 0 || z < 0 || x >= wide || z >= deep) continue; int c = z * wide + x; if (Node(new Vector3(p.x, at.y, p.z), Climb) >= 0) continue; if (Physics.CheckSphere(new Vector3(p.x, at.y + .75f, p.z), .2f, Mask, QueryTriggerInteraction.Ignore)) continue;
                    if (room[c] == 0) { var q = p + on * (k < 0f ? -1f : 1f); room[c] = (byte)(RoomAt(q) + 1); } int slot = float.IsNaN(height[c * 2]) ? c * 2 : c * 2 + 1; if (float.IsNaN(height[slot])) Nodes++; height[slot] = at.y; tight[slot] = 1; Bridged++;
                }
        }
        internal int Bridged;
        /// <summary>A closed door is a wall.</summary>
        internal void Shut(Vector3 at, float yaw, float width, bool on)
        {
            var side = Quaternion.Euler(0, yaw, 0) * Vector3.right; for (float s = -width * .5f; s <= width * .5f + .01f; s += Cell * .5f) for (int k = -1; k <= 1; k++)
                { var p = at + side * s + Quaternion.Euler(0, yaw, 0) * Vector3.forward * (k * Cell * .5f); int x = Mathf.FloorToInt((p.x - origin.x) / Cell), z = Mathf.FloorToInt((p.z - origin.z) / Cell); if (x >= 0 && z >= 0 && x < wide && z < deep) shut[z * wide + x] = on; }
            foreach (var f in fields) f.Age = 99f;
        }

        /// <summary>Floor 10: under something round and low bodies squeeze in and hang there. Nobody walks to such a place any more; what lies above it stays.</summary>
        internal void Blot(Vector3 low, Vector3 high)
        {
            for (int z = Mathf.Max(0, Mathf.FloorToInt((low.z - origin.z) / Cell)); z <= Mathf.Min(deep - 1, Mathf.FloorToInt((high.z - origin.z) / Cell)); z++) for (int x = Mathf.Max(0, Mathf.FloorToInt((low.x - origin.x) / Cell)); x <= Mathf.Min(wide - 1, Mathf.FloorToInt((high.x - origin.x) / Cell)); x++) for (int k = 0; k < 2; k++) { int node = (z * wide + x) * 2 + k; if (height[node] >= low.y && height[node] <= high.y) height[node] = float.NaN; }
            foreach (var f in fields) f.Age = 99f;
        }

        internal void Step(float dt) { for (int i = fields.Count - 1; i >= 0; i--) { var f = fields[i]; f.Age += dt; f.Used += dt; if (f.Used > 6f) { fields.RemoveAt(i); spare.Push(f); } } worked = false; }
        bool worked; readonly Stack<Field> spare = new Stack<Field>(); // a map of ways is up to a megabyte: used again, not thrown away
        Field To(Vector3 goal, bool big)
        {
            Field near = null; foreach (var f in fields) if (f.Big == big && (f.At - goal).sqrMagnitude < 4f && (near == null || (f.At - goal).sqrMagnitude < (near.At - goal).sqrMagnitude)) near = f;
            // At most one field is worked out per frame; meanwhile the old one is good enough.
            if (near != null && ((near.At - goal).sqrMagnitude < .16f && near.Age < 2f || near.Age < .3f || worked)) { near.Used = 0f; return near; }
            if (worked && fields.Count > 0 && near == null) return null;
            if (near == null) { if (fields.Count >= 14) { near = fields[0]; foreach (var f in fields) if (f.Used > near.Used) near = f; } else fields.Add(near = spare.Count > 0 ? spare.Pop() : new Field { Cost = new int[height.Length] }); }
            near.Big = big; near.At = goal; near.Age = near.Used = 0f; worked = true; Flood(near, goal); return near;
        }
        void Flood(Field f, Vector3 goal)
        {
            var cost = f.Cost; for (int i = 0; i < cost.Length; i++) cost[i] = int.MaxValue; int seed = Under(goal); if (seed < 0 || f.Big && tight[seed] != 0) { int other = Nearest(goal, 3f, f.Big); if (other >= 0) seed = other; } f.Goal = seed; if (seed < 0) return; int reached = Pour(cost, seed);
            // Somebody stands on a crate or in a gap behind the furniture, where nobody can walk: then everybody comes as near as they can, instead of standing still.
            for (int tries = 0; tries < 4 && reached < Island; tries++) { int beside = Beside(goal, cost, f.Big); if (beside < 0) break; reached += Pour(cost, beside); }
        }
        const int Island = 60; // places to stand: 15 square meters
        /// <summary>The nearest floor next to an island, in the same room, not above it and at most a table's height below.</summary>
        int Beside(Vector3 goal, int[] cost, bool big)
        {
            int cx = Mathf.FloorToInt((goal.x - origin.x) / Cell), cz = Mathf.FloorToInt((goal.z - origin.z) / Cell), home = RoomAt(goal) + 1, best = -1; const int most = 5; float least = 2.4f * 2.4f; if (home <= 0) return -1;
            for (int z = Mathf.Max(0, cz - most); z <= Mathf.Min(deep - 1, cz + most); z++) for (int x = Mathf.Max(0, cx - most); x <= Mathf.Min(wide - 1, cx + most); x++)
                { int c = z * wide + x; if (shut[c] || room[c] != home) continue; for (int k = 0; k < 2; k++) { int node = c * 2 + k; float y = height[node]; if (float.IsNaN(y) || cost[node] != int.MaxValue || y > goal.y + .3f || y < goal.y - 1.7f || big && tight[node] != 0) continue; float d = Flat(Place(node) - goal).sqrMagnitude; if (d < least) { least = d; best = node; } } }
            return best;
        }
        /// <summary>Works out how far it is to seed from everywhere it can be reached; says how many places that are.</summary>
        int Pour(int[] cost, int seed)
        {
            int reached = 0; foreach (var b in buckets) b.Clear(); cost[seed] = 0; buckets[0].Add(seed); int left = 1, now = 0, size = buckets.Length;
            while (left > 0)
            {
                var b = buckets[now % size];
                for (int i = 0; i < b.Count; i++)
                {
                    int node = b[i]; left--; if (cost[node] != now) continue; reached++;
                    for (int d = 0; d < 8; d++)
                    {
                        int next = Next(node, d); if (next < 0) continue; if (d >= 4 && (Next(node, StepX[d] > 0 ? 0 : 1) < 0 || Next(node, StepZ[d] > 0 ? 2 : 3) < 0)) continue;
                        int c = now + (d < 4 ? Straight : Slant); if (c < cost[next]) { cost[next] = c; buckets[c % size].Add(next); left++; }
                    }
                }
                b.Clear(); now++; if (now > 1600) break; // 80 m
            }
            return reached;
        }
        /// <summary>Which way to walk from here to there (flat, length 1; zero: arrived or no way). meters: how far it still is.</summary>
        internal Vector3 Way(Vector3 from, Vector3 goal, bool big, out float meters)
        {
            meters = Flat(goal - from).magnitude; var f = To(goal, big); if (f == null || f.Goal < 0) return Vector3.zero; int node = Under(from); if (node < 0 || f.Cost[node] == int.MaxValue) { int up = node; node = Nearest(from, 3f, false, f); if (node < 0 || up >= 0 && height[node] > height[up] + .1f) return Vector3.zero; /* down from a crate, yes; up on one, no */ var back = Flat(Place(node) - from); if (back.magnitude > .4f) return back.normalized; }
            meters = f.Cost[node] * Cell / Straight; if (f.Cost[node] <= Slant) return Flat(goal - from).normalized;
            // Look a few steps down the slope and walk to the farthest that is straight ahead.
            int at = node; Vector3 aim = Vector3.zero; for (int k = 0; k < 6; k++)
            {
                int best = -1, least = f.Cost[at]; for (int d = 0; d < 8; d++) { int n = Next(at, d); if (n < 0 || f.Cost[n] >= least || d >= 4 && (Next(at, StepX[d] > 0 ? 0 : 1) < 0 || Next(at, StepZ[d] > 0 ? 2 : 3) < 0)) continue; int bias = f.Cost[n] + (f.Big ? tight[n] * 12 : tight[n] * 4); if (bias < least || best < 0) { least = Mathf.Min(least, bias); best = n; } }
                if (best < 0) break; at = best; var p = Place(at); if (k > 0 && !Line(from, p)) break; aim = p;
            }
            return aim == Vector3.zero ? Flat(goal - from).normalized : Flat(aim - from).normalized;
        }
        /// <summary>For the tests: what this map knows about the way from here to there.</summary>
        internal string Tell(Vector3 from, Vector3 goal)
        {
            float left; var way = Way(from, goal, false, out left); var f = To(goal, false); int node = Under(from); string s = "way " + way.ToString("0.00") + " left " + left.ToString("0.0") + " node " + node + (node < 0 ? "" : " " + (Place(node) - PitStage.Home).ToString("0.00") + " cost " + (f == null ? -1 : f.Cost[node]) + (shut[node >> 1] ? " shut" : "")); if (f != null && f.Goal >= 0) s += " goal " + (Place(f.Goal) - PitStage.Home).ToString("0.00");
            RaycastHit hit; if (Physics.Raycast(from + Vector3.up * .3f, Vector3.down, out hit, 3f, ~0, QueryTriggerInteraction.Ignore)) s += " on " + hit.collider.name + " " + (hit.point.y - PitStage.Home.y).ToString("0.00"); foreach (var c in Physics.OverlapSphere(from + Vector3.up * .8f, .6f, ~0, QueryTriggerInteraction.Ignore)) s += " | " + c.name + " " + c.gameObject.layer; return s;
        }
        /// <summary>Straight walking between two points without leaving the grid.</summary>
        internal bool Line(Vector3 a, Vector3 b)
        {
            float d = Flat(b - a).magnitude; int n = Mathf.CeilToInt(d / (Cell * .5f)); float y = a.y; for (int i = 1; i <= n; i++) { var p = Vector3.Lerp(a, b, i / (float)n); p.y = y; int node = Node(p, Climb + .06f); if (node < 0 || shut[node >> 1]) return false; y = height[node]; } return true;
        }
        /// <summary>The floor under a walker, smoothed between cells.</summary>
        internal bool Floor(Vector3 at, out float y)
        {
            y = at.y; int node = Node(at, 1.0f); if (node < 0) return false; float sum = 0f, weight = 0f; float fx = (at.x - origin.x) / Cell - .5f, fz = (at.z - origin.z) / Cell - .5f; int x0 = Mathf.FloorToInt(fx), z0 = Mathf.FloorToInt(fz);
            for (int dz = 0; dz < 2; dz++) for (int dx = 0; dx < 2; dx++)
                { int x = x0 + dx, z = z0 + dz; if (x < 0 || z < 0 || x >= wide || z >= deep) continue; float w = (dx == 0 ? 1 - (fx - x0) : fx - x0) * (dz == 0 ? 1 - (fz - z0) : fz - z0); int c = z * wide + x; for (int k = 0; k < 2; k++) { float h = height[c * 2 + k]; if (Mathf.Abs(h - height[node]) <= Climb) { sum += h * w; weight += w; break; } } }
            y = weight > .01f ? sum / weight : height[node]; return true;
        }
        internal static Vector3 Flat(Vector3 v) { v.y = 0f; return v; }

        /// <summary>A place to stand between near and far meters from a point, in the same room; tried in a fixed order from the seed.</summary>
        internal bool Spot(Vector3 around, float near, float far, int seed, out Vector3 at, bool roomy = false)
        {
            var random = new System.Random(seed); int home = RoomAt(around); at = around;
            for (int i = 0; i < 24; i++)
            {
                float a = (float)random.NextDouble() * Mathf.PI * 2f, r = Mathf.Lerp(near, far, Mathf.Sqrt((float)random.NextDouble())); var p = around + new Vector3(Mathf.Sin(a) * r, 0f, Mathf.Cos(a) * r); int n = Node(p, 2.5f);
                if (n < 0 || shut[n >> 1] || home >= 0 && room[n >> 1] - 1 != home || roomy && tight[n] != 0) continue; at = Place(n); return true;
            }
            return false;
        }
    }
}
#endif
