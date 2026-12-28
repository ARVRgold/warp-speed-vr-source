#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>Something to pick up. Everybody gets their own copy, so nobody is ever left without.</summary>
    internal sealed class PitItem
    {
        internal int Id; internal string What; internal Vector3 At, V; internal float Yaw, Age; internal bool Stand, Falls, Gone, Shared; internal PitRig Rig, Pedestal; internal readonly HashSet<int> Had = new HashSet<int>(); internal string World; internal bool Used, Kept; internal int Loaded = -1; internal float Ring, Lift; /* Kept: somebody's own, left or lost here; Loaded: the rounds still in it (-1: a fresh one) */ // World: the game's own weapon that stands here
        internal bool Gun { get { return What.StartsWith("gun:", System.StringComparison.Ordinal); } } internal string Name { get { return Gun ? What.Substring(4) : What; } } internal bool Wide { get { return What == "soda" || What == "tape" || What == "ammo"; } }
    }

    internal sealed class PitItems
    {
        readonly PitRun run; internal readonly List<PitItem> All = new List<PitItem>(); int next = 1; internal System.Action<PitItem, bool> Present; // the loop shows and hides real guns
        internal System.Action<PitItem, PitBody> Taken; internal PitItems(PitRun run) { this.run = run; }
        /// <summary>Host: puts it there for everybody.</summary>
        internal void Put(string what, Vector3 at, float yaw, bool stand) { int id = next++; Make(id, what, at, yaw, stand, false); run.Net?.Tell("item", id, stand ? 1 : 0, at, what + "|" + yaw.ToString("0", System.Globalization.CultureInfo.InvariantCulture)); }
        internal void Drop(string what, Vector3 at) { int id = next++; Make(id, what, at, 0f, false, true); run.Net?.Tell("item", id, 2, at, what + "|0"); }
        const int Mine = 900000; int left = Mine; /// <summary>On this machine only: what this body had to leave or lost lies here for it alone, until the room is over.</summary>
        internal PitItem Keep(string what, Vector3 at, float yaw, float lift, int loaded, PitBody owner)
        {
            var i = Make(++left, what, at, yaw, false, false, lift, loaded); i.Kept = i.Used = true; i.Age = -1.2f; foreach (var b in run.Bodies) if (b != owner) i.Had.Add(b.Index); return i;
        }
        internal PitItem Make(int id, string what, Vector3 at, float yaw, bool stand, bool falls, float lift = 0f, int loaded = -1)
        {
            if (id >= next && id < Mine) next = id + 1; var i = new PitItem { Id = id, What = what, At = at, Yaw = yaw, Stand = stand, Falls = falls, Shared = what == "pick", Lift = lift, Loaded = loaded }; if (falls) i.V = new Vector3(Mathf.Sin(id * 2.4f) * 1.2f, 3.4f, Mathf.Cos(id * 2.4f) * 1.2f); All.Add(i);
            if (!run.Quiet) { if (stand) { var foot = run.Prop("pedestal"); if (foot != null) { i.Pedestal = new PitRig(foot, run.Stage, "Pedestal"); i.Pedestal.Root.SetPositionAndRotation(at, Quaternion.Euler(0, yaw, 0)); i.Pedestal.Light = run.Floor.LightAt(at + Vector3.up); i.Pedestal.Step(0f); } } var model = i.Gun ? null : run.Prop(PitWear.Plain(what)); if (model != null) i.Rig = new PitRig(model, run.Stage, "Item " + what); Present?.Invoke(i, true); }
            return i;
        }
        internal Vector3 Center(PitItem i) { return i.At + Vector3.up * (i.Lift > 0f ? i.Lift : i.Stand ? 1.12f : i.Falls ? .22f : .35f); }
        internal void Step(float dt)
        {
            for (int n = 0; n < All.Count; n++)
            {
                var i = All[n]; if (i.Gone) continue; i.Age += dt; if (i.Falls && i.V != Vector3.zero && run.Water.Wet(i.At)) { i.V *= Mathf.Exp((run.Water.Space ? -.45f : -2.4f) * dt); var to = i.At + i.V * dt; if (Physics.CheckSphere(to, .3f, run.Floor.Mask, QueryTriggerInteraction.Ignore)) i.V = Vector3.zero; else i.At = to; if (i.Age > (run.Water.Space ? 7f : 2.5f)) i.V = Vector3.zero; /* in the water it floats where it was lost */ } else if (i.Falls && i.V != Vector3.zero) { i.V.y -= 12f * dt; var to = i.At + i.V * dt; RaycastHit hit; if (Physics.Linecast(i.At + Vector3.up * .1f, to, out hit, run.Floor.Mask, QueryTriggerInteraction.Ignore)) { if (hit.normal.y > .5f) { i.At = Settle(hit.point); i.V = Vector3.zero; } else { i.V = Vector3.Reflect(i.V, hit.normal) * .4f; } } else i.At = to; if (i.Age > 4f && i.V != Vector3.zero) { i.V = Vector3.zero; i.At = Settle(i.At); } }
                var c = Center(i); if (i.Rig != null) { i.Rig.Root.SetPositionAndRotation(c + Vector3.up * (.05f * Mathf.Sin(i.Age * 2.4f)), Quaternion.Euler(0, i.Yaw + i.Age * 55f, 0)); i.Rig.Light = Color.Lerp(run.Floor.LightAt(c), Color.white, .45f); i.Rig.Step(dt); }
                if (!run.Quiet && (int)(i.Age * 1.6f) != (int)((i.Age - dt) * 1.6f)) run.Fx.Pop(PitBit.Star, c + run.Fx.Sphere() * .22f, .02f, .11f, .6f, new Color(1f, .95f, .55f));
                if (i.Age < .5f) continue; foreach (var b in run.Bodies) { if (!b.Owned || !b.Standing || i.Had.Contains(b.Index) || !b.Reaches(c, i.Wide) && !b.Points(i, c, true)) continue; if (!PitWear.Take(b, i.What, i)) continue; Claim(i, b); break; }
                // Guns have the game's own ring; the other things get theirs here.
                if (!run.Quiet && !i.Gone && !i.Gun && !i.Wide && (i.Ring -= dt) <= 0f) { foreach (var b in run.Bodies) if (b.Owned && b.Standing && !i.Had.Contains(b.Index) && b.Points(i, c, false)) { i.Ring = .32f; run.Fx.Pop(PitBit.Ring, c, .5f, .62f, .4f, new Color(1f, .8f, .2f)); break; } }
            }
            All.RemoveAll(i => i.Gone && i.Rig == null);
        }
        /// <summary>What a foe loses beside a wall must not end up in it, where no hand gets it: the nearest place one can stand on. Ledges off the walking grid keep theirs.</summary>
        Vector3 Settle(Vector3 at) { var nav = run.Floor.Nav; if (nav == null || nav.Walkable(at, .3f)) return at; int node = nav.NearestHere(at, 1.6f, false, run.Floor.RoomAt(at)); if (node < 0) return at; var to = nav.Place(node); return Mathf.Abs(to.y - at.y) < 1.2f ? to : at; }
        /// <summary>It is theirs now.</summary>
        internal void Claim(PitItem i, PitBody b)
        {
            Vector3 c = Center(i); i.Had.Add(b.Index); if (!run.Quiet) { run.Sound.Play(i.What == "soda" ? "pickup_soda" : i.What == "pick" ? "pick_found" : i.What == "tape" ? "pickup_armor" : i.What == "ammo" ? "pickup_ammo" : "pickup_item", c, 1f); run.Fx.Pop(PitBit.Star, c, .2f, .9f, .25f, new Color(1f, .9f, .3f)); } Taken?.Invoke(i, b); if (run.Host) run.Script?.Had(i.What, b.Index); else run.Net.Ask("had", b.Index, i.At, i.What); if (i.Shared) { if (run.Host) run.Script?.Found(i.What); run.Net?.Ask("picked", i.Id, i.At, i.What); } Hide(i);
        }
        // Gone here once every body of this machine has it.
        internal void Hide(PitItem i) { bool all = true; foreach (var b in run.Bodies) if (b.Owned && !i.Had.Contains(b.Index)) all = false; if (all || i.Shared) Remove(i); }
        internal void Remove(PitItem i) { i.Gone = true; Present?.Invoke(i, false); i.Rig?.Dispose(); i.Rig = null; if (i.Pedestal != null) { /* the pedestal stays until the floor is cleared */ stands.Add(i.Pedestal); i.Pedestal = null; } }
        internal void Sight(PitFloor floor, bool all, int turn) { for (int n = 0; n < All.Count; n++) if (all || (n & 7) == turn) { All[n].Rig?.Sight(floor); All[n].Pedestal?.Sight(floor); } if (all) foreach (var s in stands) s.Sight(floor); }
        readonly List<PitRig> stands = new List<PitRig>();
        // 0.5.3: a room that rolls away under the players (the mine cart, ASHLEY) takes along what lies and stands in it. It used to hang beside the cart all the way.
        internal System.Action<PitItem> Moved; readonly Dictionary<PitItem, Vector3> laid = new Dictionary<PitItem, Vector3>(); readonly Dictionary<PitRig, Vector3> footed = new Dictionary<PitRig, Vector3>(); bool carries;
        internal bool Carried(PitItem i) { return carries && laid.ContainsKey(i); }
        internal void Carry(int room, Vector3 by)
        {
            if (!carries) { carries = true; laid.Clear(); footed.Clear(); foreach (var i in All) { if (run.Floor.RoomAt(i.At + Vector3.up * .3f) != room) continue; if (!i.Gone) laid[i] = i.At; if (i.Pedestal != null) footed[i.Pedestal] = i.At; } foreach (var s in stands) if (s.Root != null && run.Floor.RoomAt(s.Root.position + Vector3.up * .3f) == room) footed[s] = s.Root.position; }
            foreach (var p in laid) if (!p.Key.Gone) { p.Key.At = p.Value + by; Moved?.Invoke(p.Key); } foreach (var p in footed) if (p.Key.Root != null) p.Key.Root.position = p.Value + by;
        }
        internal void CarryBack() { if (!carries) return; Carry(-1, Vector3.zero); carries = false; laid.Clear(); footed.Clear(); }
        internal bool Waiting(string what) { foreach (var i in All) if (!i.Gone && i.What == what) return true; return false; }
        internal void Clear() { foreach (var i in All) { if (!i.Gone) { Present?.Invoke(i, false); i.Rig?.Dispose(); } i.Pedestal?.Dispose(); } All.Clear(); foreach (var s in stands) s.Dispose(); stands.Clear(); }
        internal void Dispose() { Clear(); }
    }
}
#endif
