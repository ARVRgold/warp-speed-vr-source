#if UNITY_6000_0_OR_NEWER
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Modules.Player;
using Ashfall.Integration.Playable.HandsWeapons; using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>The ways through a room full of water, for test players only: a coarse grid of places a body fits into, and the shortest way from anywhere to one goal. Real players need no map, and foes swim straight.</summary>
    internal sealed class PitDeep
    {
        readonly PitRun run; int room = -1, nx, ny, nz; float cell = 1f; internal static int Stamp; int stamp; /* a gate broke, a pane burst: the ways are others */ Vector3 low; bool[] free; int[] cost; int goal = -1; float age; readonly Queue<int> open = new Queue<int>(); bool[] near; int keep = -1, keepFor = -1; float kept; readonly HashSet<long> shut = new HashSet<long>(); /* two free places with rock between them */
        internal PitDeep(PitRun run) { this.run = run; } internal bool For(PitRun other) { return run == other; }
        void Build(int r)
        {
            room = r; goal = keep = -1; shut.Clear(); var b = run.Floor.Rooms[r].Boxes[0]; foreach (var o in run.Floor.Rooms[r].Boxes) b.Encapsulate(o); float volume = b.size.x * b.size.y * b.size.z; cell = volume > 260000f ? 1.6f : volume > 40000f ? 1.5f : volume > 6000f ? 1f : .7f; low = b.min; nx = Mathf.Max(1, Mathf.CeilToInt(b.size.x / cell)); ny = Mathf.Max(1, Mathf.CeilToInt(b.size.y / cell)); nz = Mathf.Max(1, Mathf.CeilToInt(b.size.z / cell)); free = new bool[nx * ny * nz]; cost = new int[free.Length]; near = new bool[free.Length];
            for (int i = 0; i < free.Length; i++) { var p = At(i); bool inside = false; foreach (var o in run.Floor.Rooms[r].Boxes) inside |= o.Contains(p); free[i] = inside && !Physics.CheckSphere(p, .42f, run.Floor.Mask, QueryTriggerInteraction.Ignore); }
            for (int i = 0; i < free.Length; i++) { if (!free[i]) continue; int x = i % nx, y = i / nx % ny, z = i / nx / ny; near[i] = x > 0 && !free[i - 1] || x < nx - 1 && !free[i + 1] || y > 0 && !free[i - nx] || y < ny - 1 && !free[i + nx] || z > 0 && !free[i - nx * ny] || z < nz - 1 && !free[i + nx * ny]; }
            // Sand and rock are thin sheets and hollow behind: a wall between two places counts, too, and what lies behind it is another sea.
            pass = new byte[free.Length]; sea = new int[free.Length]; bool Sees(int i, int n) { Vector3 a = At(i), c = At(n); return free[n] && !Physics.Linecast(a, c, run.Floor.Mask, QueryTriggerInteraction.Ignore) && !Physics.Linecast(c, a, run.Floor.Mask, QueryTriggerInteraction.Ignore); }
            for (int i = 0; i < free.Length; i++) { if (!free[i]) continue; int x = i % nx, y = i / nx % ny, z = i / nx / ny; if (x < nx - 1 && Sees(i, i + 1)) pass[i] |= 1; if (y < ny - 1 && Sees(i, i + nx)) pass[i] |= 2; if (z < nz - 1 && Sees(i, i + nx * ny)) pass[i] |= 4; }
            int seas = 0; for (int i = 0; i < free.Length; i++) { if (!free[i] || sea[i] != 0) continue; sea[i] = ++seas; open.Clear(); open.Enqueue(i); while (open.Count > 0) { int k = open.Dequeue(); void Go(int n, bool ok) { if (ok && sea[n] == 0) { sea[n] = seas; open.Enqueue(n); } } Go(k + 1, (pass[k] & 1) != 0); Go(k + nx, (pass[k] & 2) != 0); Go(k + nx * ny, (pass[k] & 4) != 0); Go(k - 1, k % nx > 0 && (pass[k - 1] & 1) != 0); Go(k - nx, k / nx % ny > 0 && (pass[k - nx] & 2) != 0); Go(k - nx * ny, k / nx / ny > 0 && (pass[k - nx * ny] & 4) != 0); } }
        }
        byte[] pass; int[] sea; bool Open_(int i, int n) { int a = Mathf.Min(i, n), far = Mathf.Abs(i - n); return (pass[a] & (far == 1 ? 1 : far == nx ? 2 : 4)) != 0; }
        Vector3 At(int i) { return low + new Vector3(i % nx + .5f, i / nx % ny + .5f, i / nx / ny + .5f) * cell; }
        int Node(Vector3 p, int of = 0, bool seen = false) { var g = (p - low) / cell; int x = Mathf.Clamp((int)g.x, 0, nx - 1), y = Mathf.Clamp((int)g.y, 0, ny - 1), z = Mathf.Clamp((int)g.z, 0, nz - 1), best = -1; float least = 1e9f; for (int r = 0; r < 4 && best < 0; r++) for (int dz = -r; dz <= r; dz++) for (int dy = -r; dy <= r; dy++) for (int dx = -r; dx <= r; dx++) { int a = x + dx, b = y + dy, c = z + dz; if (a < 0 || b < 0 || c < 0 || a >= nx || b >= ny || c >= nz) continue; int i = (c * ny + b) * nx + a; if (!free[i] || of > 0 && sea[i] != of || seen && Physics.Linecast(p, At(i), run.Floor.Mask, QueryTriggerInteraction.Ignore)) continue; float d = (At(i) - p).sqrMagnitude; if (d < least) { least = d; best = i; } } return best; }
        /// <summary>Where to swim now to get to `to`: straight at it if nothing is in between.</summary>
        internal Vector3 Way(Vector3 from, Vector3 to, float dt)
        {
            if (Free(from, to)) { keep = -1; return (to - from).normalized; }
            // Under a door the map of the room ends: along the middle of the doorway, out on the side of a shut door one is on, or toward the goal.
            foreach (var d in run.Floor.Doors) { float along = d.Along(from); if (float.IsNaN(along)) continue; var ahead = d.Ahead * d.Far; float side = d.Open ? Vector3.Dot(to - d.At, ahead) : along; keep = -1; var axis = d.At + ahead * (along + Mathf.Sign(side)) ; axis.y = Mathf.Clamp(from.y, d.At.y + .5f, d.At.y + d.High - .9f); return (axis - from).normalized; }
            int r = run.Script == null ? -1 : run.Script.RoomNow; if (r < 0) return (to - from).normalized; if (r != room || stamp != Stamp) { stamp = Stamp; Build(r); } age += dt; int s = Node(from, 0, true); if (s < 0) s = Node(from); int g = s < 0 ? -1 : Node(to, sea[s]); if (g < 0 || s < 0) return (to - from).normalized;
            // On to the place it chose last, until it is there: whoever thinks again at every step turns back and forth at a corner.
            if (keep >= 0) { var d = At(keep) - from; kept += dt; if (keepFor == g && d.magnitude > .32f && kept < 2.5f + cell) return d.normalized; if (d.magnitude <= .32f) s = keep; keep = -1; }
            if (s == g) return (to - from).normalized; /* what lies lower than legs allow: from the nearest place straight at it */
            if (g != goal || age > 5f) { goal = g; age = 0f; int lid = run.Water.On ? Mathf.FloorToInt((run.Water.Top + .1f - low.y) / cell) : ny; /* nobody swims through the air */ for (int i = 0; i < cost.Length; i++) cost[i] = int.MaxValue; cost[g] = 0; open.Clear(); open.Enqueue(g); while (open.Count > 0) { int i = open.Dequeue(); int x = i % nx, y = i / nx % ny, z = i / nx / ny, c = cost[i] + (near[i] ? 3 : 2); void Go(int n, bool ok) { if (ok && free[n] && Open_(i, n) && n / nx % ny <= lid && c < cost[n] && (shut.Count == 0 || !shut.Contains((long)i << 32 | (uint)n))) { cost[n] = c; open.Enqueue(n); } } Go(i - 1, x > 0); Go(i + 1, x < nx - 1); Go(i - nx, y > 0); Go(i + nx, y < ny - 1); Go(i - nx * ny, z > 0); Go(i + nx * ny, z < nz - 1); } }
            if (cost[s] == int.MaxValue) return (to - from).normalized; int at = s; Vector3 aim = At(s); for (int k = 0; k < 9; k++) { int best = at, x = at % nx, y = at / nx % ny, z = at / nx / ny; void Try(int n, bool ok) { if (ok && free[n] && Open_(at, n) && cost[n] < cost[best]) best = n; } Try(at - 1, x > 0); Try(at + 1, x < nx - 1); Try(at - nx, y > 0); Try(at + nx, y < ny - 1); Try(at - nx * ny, z > 0); Try(at + nx * ny, z < nz - 1); if (best == at) break; if (!Free(k == 0 ? At(at) : from, At(best))) { if (k == 0) { shut.Add((long)at << 32 | (uint)best); shut.Add((long)best << 32 | (uint)at); goal = -1; } break; } at = best; if (Free(from, At(at))) { aim = At(at); keep = at; } else { if (k == 0 && (At(s) - from).magnitude < .4f) { aim = At(at); keep = at; } break; } } if (keep < 0) keep = s; keepFor = g; kept = 0f; aim = At(keep); var way = aim - from; return way.sqrMagnitude < .01f ? (to - from).normalized : way.normalized;
        }
        bool Free(Vector3 a, Vector3 b) { var d = b - a; float far = d.magnitude; return far < .05f || !Physics.CheckSphere(a, .345f, run.Floor.Mask, QueryTriggerInteraction.Ignore) /* a cast does not see what it touches already: whoever leans on a wall would swim into it for good */ && !Physics.SphereCast(a, .34f, d / far, out _, Mathf.Max(0f, far - .3f), run.Floor.Mask, QueryTriggerInteraction.Ignore); }
        internal bool Fits(Vector3 at) { return !Physics.CheckSphere(at, .3f, run.Floor.Mask, QueryTriggerInteraction.Ignore); }
    }

    /// <summary>The lab's stand-in player in the water: goes where it wants in all three directions, never through a wall.</summary>
    internal sealed partial class PitPilot
    {
        /// <summary>In the water a person does not wait until nobody is left: a can when it hurts, a box when the guns are empty.</summary>
        bool Needs() { bool land9 = Run.Script is Floors.BlockParty || Run.Script is Floors.HomeSweetHome /* floor 10: big arenas */; if (!wet && !(Run.Water.On && Run.Script.Has(PitPowers.Swim)) && !land9) return false; bool low = me.Health < 45f, dry = !bag.Exists(k => k.Arm.Mag > 0 && k.Loaded + k.Left > 0); if (!low && !dry) return false; foreach (var i in Run.Items.All) if (!i.Gone && !skip.Contains(i.Id) && !i.Had.Contains(me.Index) && (!land9 || Vector3.Distance(i.At, me.Feet) < 45f) && (low && i.What == "soda" || dry && (i.What == "ammo" || i.Gun))) return true; return false; }
        PitDeep deep; bool wet; const float Low = 1.2f; /* from the feet to where it swims */
        bool Wet() { return Run.Water.On && Run.Script != null && Run.Script.Has(PitPowers.Swim) && me.Feet.y + Low - .1f < Run.Water.Top; }
        Vector3 Way(Vector3 to, out float left)
        {
            if (!wet) { var way = Run.Floor.Nav.Way(me.Feet, to, false, out left); if (left < .5f && Run.Water.On && to.y < me.Feet.y - 1f && PitNav.Flat(to - me.Feet).magnitude > .6f) { left = PitNav.Flat(to - me.Feet).magnitude; return PitNav.Flat(to - me.Feet).normalized; } return way; }
            var from = me.Feet + Vector3.up * Low; to += Vector3.up * .6f; if (to.y > Run.Water.Top - .1f && PitNav.Flat(to - from).magnitude > 1.5f) to.y = Run.Water.Top - .15f; left = Vector3.Distance(from, to); if (deep == null) deep = new PitDeep(Run); return deep.Way(from, to, 1f / 30f);
        }
        float stranded, jammed; RaycastHit bumped; Vector3 jamAt;
        void Swim(Vector3 want, float dt)
        {
            bool rush = target == null && Run.Script.Has(PitPowers.Jet) && want.sqrMagnitude > 4f; var goal = Vector3.ClampMagnitude(want, 3.1f); if (rush) goal = want.normalized * 5.6f; if (Run.Water.Flow != null) goal += Run.Water.Flow(me.Chest) * .8f; goal += me.Push; var v = Vector3.Lerp(me.Velocity, goal, 1f - Mathf.Exp(-3.2f * dt)); var from = me.Feet + Vector3.up * Low; var step = v * dt; float far = step.magnitude; RaycastHit hit; int mask = Run.Floor.Mask;
            for (int i = 0; i < 3 && far > 1e-5f; i++) { if (!Physics.SphereCast(from, .3f, step / far, out hit, far + .03f, mask, QueryTriggerInteraction.Ignore)) { from += step; break; } float go = Mathf.Max(0f, hit.distance - .03f); bumped = hit; from += step / far * go; step = Vector3.ProjectOnPlane(step / far * (far - go), hit.normal); far = step.magnitude; v = Vector3.ProjectOnPlane(v, hit.normal); }
            if (want.magnitude > 1f && target == null) { if ((from - jamAt).magnitude > .5f) { jamAt = from; jammed = 0f; } else if ((jammed += dt) > 4f) { jammed = 0f; Debug.Log("DEEP pilot jammed at " + (from - PitStage.Home).ToString("0.0") + " wants " + want.ToString("0.0") + " against " + (bumped.collider == null ? "nothing" : bumped.collider.name + " " + (bumped.point - PitStage.Home).ToString("0.0")) + " " + Doing); } }
            if (from.y > Run.Water.Top - .12f) { from.y = Run.Water.Top - .12f; v.y = Mathf.Min(v.y, 0f); }
            // Out onto a ledge: whoever wants something up there and hangs at its edge.
            if (want.sqrMagnitude > 1f && from.y > Run.Water.Top - .35f) { if ((stranded += dt) > .5f) { var way = PitNav.Flat(want).normalized; for (float d = .5f; d < 1.9f; d += .35f) { var nav = Run.Floor.Nav; float y; var p = new Vector3(from.x + way.x * d, Run.Water.Top + .8f, from.z + way.z * d); if (nav.Floor(p, out y) && y > Run.Water.Top - .5f && y < Run.Water.Top + .75f && nav.Walkable(new Vector3(p.x, y, p.z), .4f)) { stranded = 0f; wet = false; me.Feet = new Vector3(p.x, y, p.z); me.Head = me.Feet + Vector3.up * 1.65f; me.Velocity = Vector3.zero; air = 0f; before = me.Feet; return; } } } } else stranded = 0f;
            me.Feet = from - Vector3.up * Low; RaycastHit bed; if (Physics.Raycast(from, Vector3.down, out bed, Low, mask, QueryTriggerInteraction.Ignore)) me.Feet.y = bed.point.y; me.Head = from + Vector3.up * .45f; if (me.Head.y - me.Feet.y < 1.2f) me.Head.y = me.Feet.y + 1.2f; me.Velocity = v; before = me.Feet; air = 0f; if (me.Down) return;
        }
    }

#if UNITY_EDITOR || UNITY_STANDALONE
    /// <summary>The headset made of code in the water: the same rules of what it wants, the gaze and the stick of a swimmer, the scooter's button, real hands on handles and wheels.</summary>
    internal sealed partial class PitWalker
    {
        Vector3 stood; /// <summary>Set down somewhere else: it looks where the floor turned it, as anybody with a headset would.</summary>
        void Turned(PitSelf you) { if ((you.Head - stood).magnitude > 4f) look = Rig.transform.forward; stood = you.Head; }
        PitDeep deep; float along = 1f, turnAt, slow, sidestep; Vector3 lastWet; readonly Vector3[] jobAt = new Vector3[2]; readonly float[] jobGrip = new float[2], jobPull = new float[2]; internal float Swum; float bent = 1.7f;
        bool SwimStep(float dt)
        {
            var stage = Stage; if (stage == null || !stage.Entered || stage.You == null || Frozen) return false; var run = stage.Run; var you = stage.You; var script = run.Script; if (script == null || !script.Started || !run.Water.On || !script.Has(PitPowers.Swim) || !Rig.Swimming && you.Head.y - .5f > run.Water.Top) return false;
            Turned(you); clock += dt; rest -= dt; shot -= dt; still = 0f; last = you.Feet; int main = Rig.PrimaryHand == 0 ? 0 : 1; hand[0] = new HandSample { Tracked = true }; hand[1] = new HandSample { Tracked = true }; if (deep == null || !deep.For(run)) deep = new PitDeep(run); var cuts = script as Floors.DeepCuts; var chest = you.Head + Vector3.down * .35f; Vector3 want = Vector3.zero; Vector3? gaze = null; bool button = false, job = false; Doing = "floats"; helps = null; Aim = null; float tall = 1.7f;
            if (!you.Down && you.Grip == null)
            {
                Aim = Fights ? Choose(run, you) : null; var must = script.PilotMust(you); var fallen = Heartless ? null : Fallen(run, you); var item = Aim == null ? Near(run, you) : Urgent(run, you); if (Works(script, you, clock, jobAt, jobGrip) && (Aim == null || must.HasValue || cuts == null)) { job = true; Aim = null; }
                void To(Vector3 at, float near, bool look) { if (at.y > run.Water.Top - .3f && PitNav.Flat(at - chest).magnitude > 2f) at.y = run.Water.Top - .4f; var d = at - chest; if (d.magnitude < near) return; want = deep.Way(chest, at, dt); if (look) gaze = you.Head + want * 4f; button = script.Has(PitPowers.Jet) && d.magnitude > 5f && look; if (at.y > run.Water.Top - .3f && chest.y > run.Water.Top - .9f && PitNav.Flat(d).magnitude < 3f) { button = clock % 1.1f > .8f; if (look) gaze = new Vector3(at.x, you.Head.y + .2f, at.z); } }
                if (job) { Doing = "works"; gaze = (jobAt[0] + jobAt[1]) * .5f; var h = WorksAt(script); if (h.HasValue && Vector3.Distance(chest, h.Value) > .95f) want = (h.Value - chest) * .8f; }
                else if (fallen != null) { helps = fallen; Doing = "helps " + fallen.Index; Aim = null; To(fallen.Chest, .55f, true); if (want == Vector3.zero) gaze = fallen.Chest; }
                else if (must.HasValue) { Doing = "must swim"; To(must.Value, .8f, Aim == null || Vector3.Distance(Aim.Middle, chest) > 9f); if (Aim != null && !gaze.HasValue) gaze = Aim.Middle; }
                else if (Aim != null && item == null)
                {
                    float far = Vector3.Distance(Aim.Middle, chest) - Aim.Radius, stand = Stand(you, far); gaze = Aim.Middle; if (run.Hits != landed || Aim != aimed) { landed = run.Hits; aimed = Aim; dry = 0f; } else dry += dt; if (dry > 4f) { stand = Mathf.Min(stand, 2f); if (dry > 9f) dry = 0f; } Doing = Now(you) + " swims at " + Aim.Kind; bool clear = run.Floor.Clear(you.Chest, Aim.Middle); if (clock > turnAt) { turnAt = clock + UnityEngine.Random.Range(1.2f, 2.8f); along = -along; }
                    if (!clear) To(Aim.Middle, .5f, true); else if (far > stand) want = deep.Way(chest, Aim.Middle, dt); else { var d = (Aim.Middle - chest).normalized; want = Vector3.Cross(Vector3.up, d) * (.5f * along); if (far < stand * .4f || !Aim.Brain.Worth && far < Aim.Brain.Shy) want -= d; } if (Aim.Is(PitMood.Hot) && far < 9f) want = Vector3.Cross(Vector3.up, (Aim.Middle - chest).normalized) * along + Vector3.up * (chest.y > run.Water.Top - 1.8f || along < 0f ? -.3f : .3f); /* aside */
                }
                else if (item != null) { var c = run.Items.Center(item); if (wants != item.Id) { wants = item.Id; wanting = 0f; } else if ((wanting += dt) > 16f) { skip.Add(item.Id); Debug.Log("PIT WALKER gives up on " + item.What + " at " + (item.At - PitStage.Home).ToString("0.0") + " swimming"); } Doing = "swims to " + item.What; Aim = null; if (script is Floors.HomeSweetHome bath) c = bath.Land9(c, you.Feet); /* floor 10: up the ramp */ To(c, .6f, true); if (c.y < you.Feet.y + .6f && PitNav.Flat(c - chest).magnitude < 1.3f) tall = 1.15f; /* bends down for what lies on the floor, slowly: quick hands would swim */ if (want == Vector3.zero) gaze = c; }
                else { var goal = Go ?? script.PilotGoal(you); if (goal.HasValue) { Doing = "swims"; To(goal.Value + (goal.Value.y < run.OnFloor(goal.Value).y + .3f ? Vector3.up * .9f : Vector3.zero), .35f, true); } }
                var stare = script.PilotLook(you); if (stare.HasValue && want == Vector3.zero) gaze = stare;
                foreach (var s in run.Shots.Live) { if (s.Friendly || s.Stuck || s.Gone) continue; var d = you.Chest - s.At; float time = d.magnitude / Mathf.Max(1f, s.V.magnitude); Vector3 on; if (time > .8f || time < .05f || you.Miss(s.At, s.At + s.V * (time + .2f), out on) > .7f) continue; sidestep = .35f; } if ((sidestep -= dt) > 0f && gaze.HasValue) want = Vector3.Cross(Vector3.up, (gaze.Value - chest).normalized) * along;
            }
            if (want.sqrMagnitude > .25f) { if ((you.Head - lastWet).magnitude > .35f) { Swum += (you.Head - lastWet).magnitude; lastWet = you.Head; slow = 0f; } else if ((slow += dt) > 2.4f) { along = -along; want = Vector3.Cross(Vector3.up, want).normalized * along + Vector3.up * (along > 0f ? .7f : -.4f); if (slow > 3.4f) { slow = 0f; Stuck++; Debug.Log("PIT WALKER stuck in the water at " + (you.Feet - PitStage.Home).ToString("0.0") + " " + Doing); } } } else { slow = 0f; lastWet = you.Head; }
            if (gaze.HasValue) { var d = gaze.Value - you.Head; if (d.sqrMagnitude > .01f) look = Vector3.Slerp(look, d.normalized, 1f - Mathf.Exp(-9f * dt)); } if (look.sqrMagnitude < .01f) look = Vector3.forward; look.Normalize(); float yaw = Mathf.Atan2(look.x, look.z) * Mathf.Rad2Deg, pitch = Mathf.Clamp(Mathf.Asin(Mathf.Clamp(look.y, -1f, 1f)) * Mathf.Rad2Deg, -80f, 80f); want = Vector3.ClampMagnitude(want, 1f); float sy = Mathf.Clamp(Vector3.Dot(want, look), -1f, 1f), sx = Mathf.Clamp(Vector3.Dot(want, Vector3.Cross(Vector3.up, PitNav.Flat(look).normalized)), -1f, 1f); if (!button && !script.Has(PitPowers.Jet) && want.y - look.y * sy > .45f) button = true; if (button && script.Has(PitPowers.Jet) && Vector3.Dot(want.normalized, look) < .8f) button = false;
            bent = Mathf.MoveTowards(bent, tall, .6f * dt); Rig.SmokeGrips[0] = job && run.Water.Space ? jobGrip[0] : 0f; Rig.SmokeGrips[1] = job && run.Water.Space ? jobGrip[1] : 0f; Rig.SmokeSwim(yaw, pitch, sx, sy, button, new Vector3(-.19f, -.24f, .34f), new Vector3(.17f, -.20f, .38f), dt, bent); hand[0].StickX = sx; hand[0].StickY = sy; if (button) hand[1 - main].Primary = true; if (job) for (int i = 0; i < 2; i++) { var way = (jobAt[i] - you.Head).normalized; Hold(i, jobAt[i], Vector3.up, way); hand[i].Grip = jobGrip[i]; } else Hands(stage, main, dt); for (int i = 0; i < 2; i++) { var t = i == 0 ? Rig.Left : Rig.Right; var p = Rig.transform.InverseTransformPoint(t.position); hand[i].Position = new Core.Float3(p.x, p.y, p.z); } Rig.SmokeTrackedHands(hand[0], hand[1]); return true;
        }
    }
#endif
}

#if UNITY_EDITOR || UNITY_STANDALONE
namespace Ashfall.Integration.Playable
{
    public sealed partial class R23VRRig
    {
        /// <summary>One frame of somebody in the water: where the head looks, the stick, the jump button (of the hand that does not shoot), both hands in the space of the head.</summary>
        internal void SmokeSwim(float yaw, float pitch, float stickX, float stickY, bool button, Vector3 left, Vector3 right, float seconds, float tall = 1.7f)
        {
            if (UnityEngine.XR.XRSettings.isDeviceActive) throw new System.InvalidOperationException("Smoke body requires XR disabled");
            if (enabled) enabled = false; SpeedModifierBus.OnVelocityImpulseRequested -= QueueFlightImpulse; SpeedModifierBus.OnVelocityImpulseRequested += QueueFlightImpulse; Tracking = SessionFocused = DisplayRunning = true; TraversalInputAllowed = true; var head = Head.transform;
            head.localPosition = new Vector3(0f, tall, 0f); head.localRotation = Quaternion.Euler(-pitch, Mathf.DeltaAngle(transform.eulerAngles.y, yaw), 0f); var look = head.rotation; var hold = look * Quaternion.Inverse(R23TrackedGripPose.LocalRotation); Left.SetPositionAndRotation(head.position + look * left, hold); Right.SetPositionAndRotation(head.position + look * right, hold);
            if (!input.LeftReady) { stickX = stickY = 0f; button = false; } HandSample Side(int i) { return new HandSample { Tracked = true, Primary = i != (PrimaryHand == 0 ? 0 : 1) && button, StickX = i == 0 ? stickX : 0f, StickY = i == 0 ? stickY : 0f, Grip = SmokeGrips[i], Position = F(transform.InverseTransformPoint((i == 0 ? Left : Right).position)) }; }
            LeftInput = Side(0); RightInput = Side(1); LeftAimTracked = RightAimTracked = true; LeftAimPosition = Left.position; RightAimPosition = Right.position; LeftAimRotation = RightAimRotation = look;
            if (UseSourceHeadHull && !CarrierActive) SynchronizeSourceHead(); if (Calibration != null) Calibration.Tick(true, true, false, seconds);
            Advance(R23InputProjection.Sample(true, true, F(transform.InverseTransformPoint(head.position)), LeftInput, RightInput, MotionPaused, PrimaryHand, ReservePrimaryMarkTurn, gripSprint), seconds); TickHeadRecovery(); Physics.SyncTransforms();
        }
    }
}
#endif

#if UNITY_EDITOR
namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>"swim" for tools/speed-pit/play.sh: the real rig in a pool, everything a swimmer can do, measured. "sea slug=... rooms=..." : any rooms flooded, pictures from above, from below and at the surface.</summary>
    internal sealed partial class PitSmoke
    {
        float sYaw, sPitch, sX, sY, sTall = 1.7f; bool sButton; Vector3 sLeft = rest0, sRight = rest1; static readonly Vector3 rest0 = new Vector3(-.19f, -.24f, .34f), rest1 = new Vector3(.17f, -.20f, .38f);
        void SwimFrame(float dt) { loop.Rig.SmokeSwim(sYaw, sPitch, sX, sY, sButton, sLeft, sRight, dt, sTall); }
        IEnumerator Secs(float s, System.Action<float> each = null) { for (float t = 0f; t < s; t += PitTest.Dt) { each?.Invoke(t); yield return null; } }
        void Rests() { sX = sY = 0f; sButton = false; sLeft = rest0; sRight = rest1; }
        string At_() { return "at " + (Stage.You.Feet - PitStage.Home).ToString("0.00") + " head " + F(Stage.You.Head.y - 600f, "0.00") + " v " + loop.Rig.MotionVelocity.ToString("0.00") + (loop.Rig.Swimming ? " swims" : loop.Rig.SmokeGrounded ? " stands" : " falls"); }
        static void Brick(Transform root, Vector3 at, Vector3 size) { var g = GameObject.CreatePrimitive(PrimitiveType.Cube); g.transform.SetParent(root, false); g.transform.localPosition = at; g.transform.localScale = size; g.layer = 0; g.GetComponent<Renderer>().sharedMaterial = new Material(Shader.Find("Universal Render Pipeline/Unlit")) { color = new Color(.8f, .55f, .3f) }; }
        IEnumerator Swim(Dictionary<string, string> o)
        {
            Floors.Yard.OnFloor = ""; Floors.Yard.Room = null; Floors.Yard.Endless = false; Floors.Yard.Who = new[] { "oddsock" }; Floors.Yard.With = new string[0]; Floors.Yard.Kit = new string[0]; yield return Down(new PitTrip { Slug = "yard" }); if (Stage == null) yield break; var run = Stage.Run; var you = Stage.You; var rig = loop.Rig; var home = PitStage.Home;
            var root = Stage.transform.Find("Plain yard"); Brick(root, new Vector3(-6f, 2.65f, 8f), new Vector3(4f, 5.3f, 4f)); Brick(root, new Vector3(6.5f, 2.75f, 8f), new Vector3(3f, 5.5f, 4f)); /* a wall with a hole of 1.5 x 2.1 */ Brick(root, new Vector3(-4.4f, 3.5f, -3f), new Vector3(7.2f, 7f, .6f)); Brick(root, new Vector3(4.4f, 3.5f, -3f), new Vector3(7.2f, 7f, .6f)); Brick(root, new Vector3(0f, 4.55f, -3f), new Vector3(1.6f, 4.9f, .6f)); Physics.SyncTransforms();
            float top = home.y + 5f; run.Script.Tell("powers", (int)PitPowers.Swim); run.Script.Tell("flood", 500, Mathf.RoundToInt(top * 100f), new Vector3(.01f, .1f, .16f)); man.Instead = SwimFrame; Rests();
            you.Place(home + new Vector3(0, 0, 3f), 0f); sYaw = 0f; yield return Secs(1f); Check("stands on the bed without sinking or rising", rig.Swimming && you.Feet.y - home.y < .35f && you.Feet.y - home.y > -.05f, At_());
            // The stick with the eyes: level, up, down, sideways.
            you.Place(home + new Vector3(0f, 1.5f, -1f), 0f); /* the plain yard has boxes at the sides */ yield return Secs(.4f); var a = you.Head; sY = 1f; yield return Secs(2f); var d = you.Head - a; Check("forward along the gaze", d.z > 4f && Mathf.Abs(d.y) < .5f && Mathf.Abs(d.x) < .2f, d.ToString("0.00") + " in 2 s, " + At_()); Rests(); a = you.Head; yield return Secs(2f); Check("glides to a stop", rig.MotionVelocity.magnitude < .45f, F((you.Head - a).magnitude, "0.00") + " m further, " + At_());
            you.Place(home + new Vector3(0f, .3f, 1f), 0f); sPitch = 40f; yield return Secs(.3f); a = you.Head; sY = 1f; yield return Secs(1.2f); d = you.Head - a; Check("looking up swims up", d.y > 1.3f && d.z > 1.3f, d.ToString("0.00")); sPitch = -40f; yield return Secs(1.5f); a = you.Head; yield return Secs(.6f); Check("looking down swims down", you.Head.y < a.y - .3f || rig.SmokeGrounded, (you.Head - a).ToString("0.00") + " " + At_()); Rests(); sPitch = 0f;
            you.Place(home + new Vector3(-3f, 1.5f, 1f), 0f); yield return Secs(.3f); a = you.Head; sX = 1f; yield return Secs(1.5f); d = you.Head - a; Check("sideways", d.x > 2f && Mathf.Abs(d.z) < .3f, d.ToString("0.00")); Rests();
            // Arms: both hands pull from the front past the hips, three times.
            you.Place(home + new Vector3(0f, 1.5f, -1f), 0f); yield return Secs(.3f); a = you.Head; float before = you.Strokes; yield return Secs(3.6f, t => { float k = t % 1.2f, s = k < .5f ? k / .5f : 1f - (k - .5f) / .7f; float z = Mathf.Lerp(.55f, -.15f, Mathf.SmoothStep(0, 1, s)); float w = k < .5f ? .34f : .16f; sLeft = new Vector3(-w, -.25f, z); sRight = new Vector3(w, -.25f, z); }); d = you.Head - a; Check("three breast strokes", d.z > 1.6f, d.ToString("0.00") + " strokes " + F(you.Strokes - before, "0.00")); Rests(); yield return Secs(1f);
            a = you.Head; you.Place(home + new Vector3(0f, 1.5f, 0f), 0f); yield return Secs(.3f); a = you.Head; yield return Secs(3f, t => { float s = Mathf.Sin(t * 9f); sLeft = rest0 + new Vector3(0, 0, s * .03f); sRight = rest1 + new Vector3(0, s * .03f, 0); }); Check("hands that tremble do not swim", (you.Head - a).magnitude < .5f, (you.Head - a).ToString("0.00")); Rests();
            // The button, the surface, floating, the ledge.
            you.Place(home + new Vector3(0f, .3f, 4f), 0f); yield return Secs(.3f); a = you.Head; sButton = true; yield return Secs(1f); Check("the button lifts", you.Head.y > a.y + 1.2f, F(you.Head.y - a.y, "0.00") + " m in 1 s"); sButton = false; sPitch = 60f; sY = 1f; yield return Secs(3f); Rests(); sPitch = 0f; float lowest = 99f, highest = -99f; yield return Secs(3f, t => { if (t > 1f) { float h = you.Head.y - top; lowest = Mathf.Min(lowest, h); highest = Mathf.Max(highest, h); } }); Check("floats at the surface, eyes out", lowest > .05f && highest < .5f, F(lowest, "0.00") + " to " + F(highest, "0.00") + " " + At_()); Snap("surface");
            foreach (var goal in new[] { new Vector3(-6f, 5.3f, 8f), new Vector3(6.5f, 5.5f, 8f) }) foreach (float tall in new[] { 1.7f, 1.2f })
                {
                    sTall = tall; you.Place(home + new Vector3(goal.x, 3f, 3.2f), 0f); sYaw = 0f; yield return Secs(.3f); sPitch = 45f; sY = 1f; yield return Secs(1.5f); sPitch = 0f; sY = 1f; float t = 0f; int hops = 0; while (t < 8f && !(rig.SmokeGrounded && !rig.Swimming && you.Feet.y > home.y + goal.y - .1f)) { t += PitTest.Dt; sButton = t % 1.1f > .8f; if (t % 1.1f < PitTest.Dt) hops++; yield return null; } Check("hops onto a ledge " + F(goal.y - 5f, "0.0") + " m over the water, head at " + F(tall), t < 8f, F(t) + " s, " + At_()); Rests(); yield return Secs(.4f);
                }
            sTall = 1.7f; a = you.Head; sYaw = 180f; sY = 1f; yield return Secs(1.4f); Rests(); yield return Secs(1f); Check("back into the water", rig.Swimming, At_());
            // Narrow: a hole 1.6 x 2.1, straight and at an angle; then a wall one swims against and along.
            foreach (float yaw in new[] { 180f, 205f }) { you.Place(home + new Vector3(yaw > 190f ? .9f : 0f, .2f, 0f), yaw); sYaw = yaw; yield return Secs(.3f); sY = 1f; float t = 0f; while (t < 6f && you.Head.z > home.z - 5f) { t += PitTest.Dt; yield return null; } Check("through a hole of 1.6 x 2.1 m, " + F(yaw - 180f, "0") + " degrees off", you.Head.z <= home.z - 5f, F(t) + " s " + At_()); Rests(); yield return Secs(.3f); }
            you.Place(home + new Vector3(3f, 2f, 0f), 215f); sYaw = 215f; yield return Secs(.3f); a = you.Head; sY = 1f; yield return Secs(2.5f); Check("slides along a wall", (you.Head - a).x < -1f, (you.Head - a).ToString("0.00") + " " + At_()); Rests(); you.Place(home + new Vector3(3f, 2f, 0f), 180f); sYaw = 180f; sY = 1f; yield return Secs(2f); sY = -1f; yield return Secs(1.5f); Check("and off it again", you.Freed == 0 && you.Head.z > home.z - 1.2f, At_() + " freed " + you.Freed); Rests();
            // Straight up and down with the stick: never taken for stuck.
            you.Place(home + new Vector3(3f, .5f, 2f), 0f); sYaw = 0f; sPitch = 85f; sY = 1f; yield return Secs(1f); sY = -1f; yield return Secs(1f); sY = 1f; yield return Secs(1f); Check("up, down, up on the spot", you.Freed == 0, "freed " + you.Freed); Rests(); sPitch = 0f;
            // Knocked down in the water, a blow, turning.
            you.Place(home + new Vector3(0f, 3f, 3f), 0f); yield return Secs(.3f); you.SafeFor = 0f; a = you.Head; you.Hurt(12f, you.Chest + Vector3.forward, PitPain.Bash, Vector3.back * 4f); yield return Secs(.8f); Check("a blow pushes a swimmer a little", (you.Head - a).z < -.2f && (you.Head - a).z > -3f, (you.Head - a).ToString("0.00"));
            sYaw = 90f; yield return Secs(.4f); a = you.Head; sY = 1f; yield return Secs(1f); Check("turns with the head", (you.Head - a).x > 1.5f, (you.Head - a).ToString("0.00")); Rests();
            // The scooter.
            run.Script.Tell("powers", (int)(PitPowers.Swim | PitPowers.Jet)); you.Place(home + new Vector3(0f, 2.2f, -1.5f), 0f); sYaw = 0f; yield return Secs(.3f); a = you.Head; sButton = true; float fast = 0f; yield return Secs(1.3f, t => fast = Mathf.Max(fast, rig.MotionVelocity.magnitude)); Check("the scooter pulls", fast > 5.2f && fast < 7.2f, F(fast, "0.0") + " m/s, " + (you.Head - a).ToString("0.00")); Rests(); yield return Secs(1f);
            you.GoDown(); a = you.Head; yield return Secs(1.5f); Check("down in the water: sinks slowly", you.Down && you.Head.y <= a.y + .05f && you.Head.y > a.y - 2f, (you.Head - a).ToString("0.00")); yield return Secs(6f); man.Instead = null; Water.Dry(run); loop.ReturnToLobby(); yield return null; yield return null; Check("dry at home", loop.Pit == null && !rig.Swimming && rig.PitSwims == null && Shader.GetGlobalVector("_PitWater").w == 0f, "swims " + rig.Swimming);
        }
        /// <summary>wedge slug=deep-cuts room=04 top=-10.1,-4.6 seconds=120 fps=60 : somebody who swims about without sense, against floors, edges and corners. Nobody may ever stick fast.</summary>
        IEnumerator Wedge(Dictionary<string, string> o)
        {
            string s; string Get(string k, string or) { return o.TryGetValue(k, out s) ? s : or; } float N(string t) { return float.Parse(t, System.Globalization.CultureInfo.InvariantCulture); }
            Floors.Yard.OnFloor = Get("slug", "deep-cuts"); Floors.Yard.Room = Get("room", "04"); Floors.Yard.Endless = false; Floors.Yard.Who = new[] { "oddsock" }; Floors.Yard.With = new string[0]; Floors.Yard.Kit = new string[0]; yield return Down(new PitTrip { Slug = "yard" }); if (Stage == null) yield break; var run = Stage.Run; var you = Stage.You; var rig = loop.Rig; run.ClearFoes(); float was = PitTest.Dt; PitTest.Dt = Time.captureDeltaTime = 1f / N(Get("fps", "60")); int room = run.Floor.Find(Get("room", "04")).Index; run.Script.Tell("room", room); run.Script.Tell("powers", (int)PitPowers.Swim); var box = run.Floor.Rooms[room].Boxes[0]; man.Instead = SwimFrame; Rests(); var rnd = new System.Random(int.Parse(Get("seed", "5"))); float R(float a, float b) { return a + (b - a) * (float)rnd.NextDouble(); } int fast = 0; float swum = 0f;
            foreach (string level in Get("top", "-10.1,-4.6").Split(','))
            {
                float top = N(level) + PitStage.Home.y; run.Script.Tell("flood", 500, Mathf.RoundToInt(top * 100f), new Vector3(.05f, .1f, .1f)); float turn = 0f, still = 0f, longest = 0f; var at = you.Feet; Vector3 last = you.Head; you.Place(new Vector3(box.center.x, top - 3f, box.center.z), 0f); yield return Secs(.4f);
                for (float t = 0f; t < N(Get("seconds", "120")); t += PitTest.Dt)
                {
                    if ((turn -= PitTest.Dt) < 0f) { turn = R(.5f, 1.6f); sYaw = R(-180f, 180f); sPitch = rnd.Next(5) < 3 ? R(-70f, -5f) : R(-5f, 80f); sX = R(-.4f, .4f); sY = 1f; sButton = rnd.Next(6) == 0; }
                    swum += (you.Head - last).magnitude; last = you.Head; if ((you.Feet - at).magnitude > .12f) { at = you.Feet; still = 0f; } else still += PitTest.Dt; longest = Mathf.Max(longest, still); if (still > 6f) { fast++; Say("    fast at " + (you.Feet - PitStage.Home).ToString("0.000") + " head " + (you.Head - PitStage.Home).ToString("0.000") + " top " + level + " swims " + rig.Swimming + " head clear " + rig.HeadCollision.HeadClear(you.Head) + " body clear " + rig.HeadCollision.PullBodyClear(rig.transform.position, you.Head) + " grounded " + rig.SmokeGrounded + " root " + (rig.transform.position - PitStage.Home).ToString("0.000")); still = 0f; you.Place(new Vector3(box.center.x, top - 3f, box.center.z), 0f); }
                    yield return null;
                }
                Say("    water at " + level + ": still for " + F(longest) + " s at most");
            }
            Check("nobody sticks fast in room " + Get("room", "04"), fast == 0, fast + " times, swum " + F(swum, "0") + " m"); PitTest.Dt = Time.captureDeltaTime = was; Rests(); sYaw = sPitch = 0f; man.Instead = null; Water.Dry(run);
        }
        static class Water { internal static void Dry(PitRun run) { run.Script.Tell("flood"); } }
        /// <summary>sea slug=dead-air rooms=10,11 top=3 deep=.01,.1,.16 haze=.05 : the look.</summary>
        PitRun Run_() { return Stage.Run; }
        /// <summary>One moment of DEEP CUTS from one eye: "deep beat=8 wait=4 tell=leave:1 at=-6,-65,431 look=18,-58,438 times=1,3.4,6.5 name=wall". Places are those of the floor file; tell: word:a:b[:x,y,z][:text], several with +. foe=id: looks at that foe instead. make=id:far:high,...: puts foes there first, so far in front of the start. bare: they may hurt and hold you.</summary>
        IEnumerator DeepLook(Dictionary<string, string> o)
        {
            string s; string Get(string k, string or) { return o.TryGetValue(k, out s) ? s : or; } float N(string t) { return float.Parse(t, System.Globalization.CultureInfo.InvariantCulture); } Vector3 V(string t) { var c = t.Split(','); return new Vector3(N(c[0]), N(c[1]), N(c[2])); }
            yield return Down(new PitTrip { Slug = "deep-cuts", Beat = (int)N(Get("beat", "8")), Level = (int)N(Get("level", "1")) }); if (Stage == null) yield break; var run = Stage.Run; var you = Stage.You; string name = Get("name", "deep"); float t = 0f, wait = N(Get("wait", "4")); bool free = o.ContainsKey("free"); if (!free) { man.Instead = SwimFrame; Rests(); } Vector3 look = Vector3.zero, home = run.Floor.World(Vector3.zero);
            void Aim_() { if (free) return; if (o.ContainsKey("at")) { var at = home + V(o["at"]); you.Place(at + Vector3.down * 1.1f, sYaw); } string id = Get("foe", ""); PitFoe foe = null; if (id.Length > 0) foreach (var f in run.Foes) if (!f.Dead && f.Kind == id) foe = f; if (foe == null && !o.ContainsKey("look")) return; look = foe != null ? foe.Middle : home + V(o["look"]); var d = look - you.Head; sYaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; sPitch = Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude) * Mathf.Rad2Deg; you.SafeFor = o.ContainsKey("bare") ? 0f : 1f; you.Blink = 0f; }
            while (t < wait) { t += PitTest.Dt; Aim_(); yield return null; }
            foreach (string w in Get("make", "").Split(',')) { if (w.Length == 0) continue; var c = w.Split(':'); var way = Quaternion.Euler(0f, sYaw, 0f) * Vector3.forward; var f = run.Spawn(c[0], you.Feet + way * (c.Length > 1 ? N(c[1]) : 5f) + Vector3.up * (c.Length > 2 ? N(c[2]) : 0f), sYaw + 180f, 0, run.Floor.RoomAt(you.Chest), 1f, false); Say("    made " + (f == null ? "NOTHING" : f.Kind)); }
            foreach (string w in Get("tell", "").Split('+')) { if (w.Length == 0) continue; var c = w.Split(':'); run.Script.Tell(c[0], c.Length > 1 ? char.IsLetter(c[1], 0) ? run.Foes.Find(f => !f.Dead && f.Kind == c[1])?.Id ?? 0 : (int)N(c[1]) : 0, c.Length > 2 ? (int)N(c[2]) : 0, c.Length > 3 && c[3].Length > 0 ? V(c[3]) : Vector3.zero, c.Length > 4 ? c[4] : ""); }
            t = 0f; foreach (string w in Get("times", "1").Split(',')) { float to = N(w); while (t < to) { t += PitTest.Dt; Aim_(); yield return null; } Snap(name + "-" + w); yield return null; t += PitTest.Dt; } yield return null; man.Instead = null; Say("    done, alive " + run.Alive + ", lost " + you.Taken.ToString("0.0"));
        }
        IEnumerator Sea(Dictionary<string, string> o)
        {
            string s; string Get(string k, string or) { return o.TryGetValue(k, out s) ? s : or; } float N(string t) { return float.Parse(t, System.Globalization.CultureInfo.InvariantCulture); }
            Floors.Yard.OnFloor = Get("slug", "dead-air"); Floors.Yard.Room = null; Floors.Yard.Endless = false; Floors.Yard.Who = Get("foes", "pufferpunk,hammerhead,jellyroll").Split(','); Floors.Yard.With = new[] { "oyster", "hoop" }; Floors.Yard.Kit = new string[0]; var rooms = Get("rooms", "10").Split(','); Floors.Yard.Room = rooms[0]; yield return Down(new PitTrip { Slug = "yard" }); if (Stage == null) yield break; var run = Stage.Run; var you = Stage.You; var c = Get("deep", ".01,.1,.16").Split(','); float haze = N(Get("haze", ".05")), over = N(Get("top", "3")); man.Instead = SwimFrame; Rests();
            foreach (string id in rooms)
            {
                run.ClearFoes(); int room = run.Floor.Find(id).Index; run.Script.Tell("room", room); var box = run.Floor.Rooms[room].Boxes[0]; Vector3 at; float yaw; if (!run.Floor.Mark(room, "start1", out at, out yaw)) at = run.OnFloor(box.center); float top = over > 900f ? 999f : at.y + over; run.Script.Tell("powers", (int)PitPowers.Swim); run.Script.Tell("flood", Mathf.RoundToInt(haze * 10000f), Mathf.RoundToInt(top * 100f), new Vector3(N(c[0]), N(c[1]), N(c[2]))); var ahead = Quaternion.Euler(0, yaw, 0) * Vector3.forward; int k = 0; foreach (string w in Floors.Yard.Who) for (int i = 0; i < 2; i++) { var p = at + ahead * (4f + 3f * i + k) + Vector3.Cross(Vector3.up, ahead) * (k * 1.6f - 2f) + Vector3.up * 1.6f; var f = run.Spawn(w, p, yaw + 180f, 0, room, 1f, false); f?.Rethink(Still()); k++; }
                foreach (var view in new[] { new Vector4(1.0f, 0f, 0f, 0), new Vector4(1.6f, 25f, 0f, 1), new Vector4(1.6f, 70f, 0f, 2), new Vector4(over - 1.45f, 0f, 0f, 3), new Vector4(over + .6f, -18f, 0f, 4), new Vector4(over * .5f, -25f, 35f, 5) }) { if (over > 900f && view.w > 2f && view.w < 5f) continue; float y = over > 900f && view.w == 5f ? 3f : view.x; you.Place(at + Vector3.up * Mathf.Max(0f, y - 1.0f), yaw + view.z); sYaw = yaw + view.z; sPitch = view.y; you.Blink = 0f; if (view.w == 4f) run.Script.Tell("powers", (int)PitPowers.Swim); yield return Secs(.75f); if (view.w == 0f) Say("    water " + Shader.GetGlobalVector("_PitWater").ToString("0.0000") + " top " + Shader.GetGlobalVector("_PitWaterTop").ToString("0.00") + " frame " + F(Time.unscaledDeltaTime, "0.0000") + " clock " + F(Run_().Clock)); Snap(id + "-" + "low,up,ceiling,surface,above,side".Split(',')[(int)view.w]); yield return null; yield return null; }
            }
            man.Instead = null; Say("    done");
        }
    }
}
#endif
#endif
