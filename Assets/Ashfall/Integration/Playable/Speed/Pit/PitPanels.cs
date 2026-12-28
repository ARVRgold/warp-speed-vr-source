#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using Ashfall.Core;
using Ashfall.Modules.Construction;
using Ashfall.Integration.Playable.Activities;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// What players build on a floor. Who decides whether a piece stands? The host's machine: a friend's builder only asks, and every machine shows
    /// the host's list, so all of them see and stand on the same pieces. Foes' shots, hail and foes who cannot get past wear them down.
    /// </summary>
    internal sealed class PitPanels
    {
        const int Most = 180; readonly PitRun run; readonly R23PlayableLoop loop; readonly R23VRActivities acts; readonly PitSelf you; internal PitLink Link; bool Guest { get { return Link != null && !Link.Host; } } bool Host { get { return Link != null && Link.Host; } }
        readonly Dictionary<string, PlacedPanel> list = new Dictionary<string, PlacedPanel>(StringComparer.Ordinal); readonly Dictionary<string, int> makers = new Dictionary<string, int>(StringComparer.Ordinal); PlacedPanel[] rows = new PlacedPanel[0]; bool dirty, bound; float look; Func<int, bool> priorAsk; Func<PlacedPanel[]> priorRows; int maker = -1; internal int Asked, Refused; internal string Why;
        internal int Count { get { return acts.PanelCount; } }

        internal PitPanels(PitRun run, R23PlayableLoop loop, PitSelf you, PitLink link)
        {
            this.run = run; this.loop = loop; this.you = you; Link = link; acts = loop.Activities; run.WallHit = Hit; run.Walled = Blocks; run.Build = Make; Break = Smash; if (link != null) { link.Build = Friend; link.Came += slot => { if (Host) list.Clear(); /* tell everything again */ }; } if (link == null) return;
            // The room of the other modes holds the builder on every machine, the host's too. As long as this floor runs, the host builds like somebody who is alone, and a friend asks us.
            bound = true; priorAsk = acts.SharedBuildRequested; priorRows = acts.SharedPanelsProvider; if (Guest) { acts.SharedPanelsProvider = () => rows; acts.SharedBuildRequested = Ask; } else { acts.SharedPanelsProvider = null; acts.SharedBuildRequested = null; }
        }
        void Smash(Vector3 at, float reach) { if (Guest || acts.PanelCount == 0) return; foreach (var p in acts.PanelSnapshot) if ((new Vector3(p.Shape.Center.X, p.Shape.Center.Y, p.Shape.Center.Z) - at).magnitude < reach) acts.TryDamagePanel(p.Id, 9999f); }
        internal void Close() { Break = null; run.WallHit = null; run.Walled = null; run.Build = null; list.Clear(); if (!bound) return; bound = false; rows = new PlacedPanel[0]; if (acts.SharedPanelsProvider != null) acts.ReconcileNetworkConstruction(); else acts.PitClear(); acts.SharedBuildRequested = priorAsk; acts.SharedPanelsProvider = priorRows; }

        // ---------------------------------------------------------------- a friend's side

        bool Ask(int hand) { var t = hand == 0 ? loop.Rig.Left : loop.Rig.Right; return Request(t.position, HandsWeapons.R23TrackedGripPose.Forward(t)); }
        bool Request(Vector3 from, Vector3 way) { if (!you.Here || you.Down) return false; var d = way.normalized; var head = loop.Rig.Head.transform.position - run.Stage.position; string N(float v) { return v.ToString("0.000", CultureInfo.InvariantCulture); } run.Net.Ask("build", acts.SelectedBuildTier | acts.SelectedBuildVariant << 2 | (acts.SelectedDismantle ? 16 : 0), from - run.Stage.position, N(d.x) + " " + N(d.y) + " " + N(d.z) + " " + N(head.x) + " " + N(head.y) + " " + N(head.z)); return true; }
        /// <summary>What the host says about its list.</summary>
        internal void Hear(string word, int a, int b, Vector3 v, string text)
        {
            if (!Guest) return; if (word == "unpanel") { if (text.Length == 0) list.Clear(); else list.Remove(text); dirty = true; return; }
            int cut = text.IndexOf('|'); float far; if (cut < 1 || !float.TryParse(text.Substring(cut + 1), NumberStyles.Float, CultureInfo.InvariantCulture, out far)) return; int tier = a >> 5 & 3, variant = a >> 7 & 3, axis = a >> 1 & 3; bool floor = (a & 1) != 0; if (tier > 2 || floor && variant != 0 || list.Count >= 250) return; var at = v + run.Stage.position; string id = text.Substring(0, cut);
            /* the builder tries every wall first under a name of its own counting, build_0_1: the host's must not be called the same */ list[id] = new PlacedPanel("host_" + id, a >> 10 == Link.Own ? null : "crew", new Panel(floor ? "floor" : "wall", new Float3(at.x, at.y, at.z), axis, (a & 8) != 0, far, tier, variant, (a & 16) != 0), b * .1f); dirty = true;
        }

        // ---------------------------------------------------------------- the host's side

        void Friend(int slot, int a, Vector3 v, string text)
        {
            Asked++; var w = text.Split(' '); var n = new float[6]; if (w.Length != 6 || !Has) return; for (int i = 0; i < 6; i++) if (!float.TryParse(w[i], NumberStyles.Float, CultureInfo.InvariantCulture, out n[i]) || Mathf.Abs(n[i]) > 9999f) return; var from = v + run.Stage.position; var head = new Vector3(n[3], n[4], n[5]) + run.Stage.position; var b = run.Bodies[slot]; if (!b.Standing || (head - b.Head).magnitude > 6f || (from - head).magnitude > 2.5f || (a & 3) > 2) return;
            maker = slot; Why = acts.PitBuild(from, new Vector3(n[0], n[1], n[2]), head, a & 3, a >> 2 & 3, (a & 16) != 0, Taken); if (Why != null) Refused++; look = 0f; Step(0f);
        }
        bool Has { get { return run.Script != null && run.Script.Has(PitPowers.Build); } }
        /// <summary>Nobody gets a wall through the stomach.</summary>
        bool Taken(Vector3 center, Vector3 half) { foreach (var b in run.Bodies) { if (!b.Here) continue; for (int i = 0; i < 3; i++) { var p = Vector3.Lerp(b.Feet + Vector3.up * .25f, b.Head, i * .5f) - center; var q = new Vector3(Mathf.Clamp(p.x, -half.x, half.x), Mathf.Clamp(p.y, -half.y, half.y), Mathf.Clamp(p.z, -half.z, half.z)); if ((p - q).magnitude < .2f) return true; } } return false; }
        /// <summary>For the test players: the builder's trigger, let go.</summary>
        bool Make(Vector3 from, Vector3 way) { if (!Has) return false; if (Guest) return Request(from, way); maker = you.Index; Why = acts.PitBuild(from, way, loop.Rig.Head.transform.position, 0, 0, false, null); return Why == null; }
        /// <summary>How many shots a built wall has stopped so far, on this machine.</summary>
        internal static int Stopped; /// <summary>Host: breaks what stands within so many meters of a place. Null while nobody can build.</summary>
        internal static Action<Vector3, float> Break;
        void Hit(Collider wall, float damage) { if (acts.PanelCount == 0 || !acts.IsBuildCollider(wall)) return; Stopped++; if (!Guest) acts.TryDamageCollider(wall, damage * 2f); }
        /// <summary>Those who walk do not walk through it: they stand before it and beat on it until it breaks.</summary>
        bool Blocks(PitFoe f, Vector3 step)
        {
            if (Guest || acts.PanelCount == 0) return false; var way = PitNav.Flat(step); if (way.sqrMagnitude < 1e-7f) return false; RaycastHit hit; if (!Physics.Raycast(f.Pos + Vector3.up * Mathf.Min(.9f, f.Tall * .6f), way.normalized, out hit, f.Radius + .3f, 1 << 8, QueryTriggerInteraction.Ignore) || Mathf.Abs(hit.normal.y) > .7f || !acts.IsBuildCollider(hit.collider)) return false;
            if (run.Clock > f.Knocks) { f.Knocks = run.Clock + .5f; acts.TryDamageCollider(hit.collider, 34f * Mathf.Max(1f, f.Heft)); if (!run.Quiet) { run.Sound.Play("shot_wall", hit.point, .8f); run.Fx.Sparks(hit.point, hit.normal, 6, Color.white, 4f); } } return true;
        }

        internal void Step(float dt)
        {
            if (Guest) { if (dirty || acts.PanelCount != rows.Length) { dirty = false; rows = new PlacedPanel[list.Count]; list.Values.CopyTo(rows, 0); acts.ReconcileNetworkConstruction(); Note(rows); } return; }
            if ((look -= dt) > 0f || acts.PanelCount == 0 && list.Count == 0) return; look = .1f; var now = acts.PanelSnapshot; if (now.Length > Most) Thin(now); Note(now); if (!Host) return;
            foreach (var p in now) { PlacedPanel old; bool had = list.TryGetValue(p.Id, out old); if (had && old.Shape.Tier == p.Shape.Tier && Mathf.Abs(old.Health - p.Health) < 4f) continue; list[p.Id] = p; int by; if (!makers.TryGetValue(p.Id, out by)) makers[p.Id] = by = maker >= 0 ? maker : you.Index; var s = p.Shape; Link.Tell("panel", (s.Kind == "floor" ? 1 : 0) | (s.Axis & 3) << 1 | (s.LowerSupport ? 8 : 0) | (s.TrailFoundation ? 16 : 0) | s.Tier << 5 | s.Variant << 7 | by << 10, Mathf.RoundToInt(p.Health * 10f), new Vector3(s.Center.X, s.Center.Y, s.Center.Z) - run.Stage.position, p.Id + "|" + s.Distance.ToString("0.###", CultureInfo.InvariantCulture)); }
            maker = -1; if (list.Count == now.Length) return; gone.Clear(); foreach (var k in list) { bool here = false; foreach (var p in now) if (p.Id == k.Key) { here = true; break; } if (!here) gone.Add(k.Key); } foreach (string id in gone) { list.Remove(id); makers.Remove(id); Link.Tell("unpanel", 0, 0, Vector3.zero, id); }
        }
        readonly List<string> gone = new List<string>(); string noted = "";
        /// <summary>For the tests: every machine writes down what stands here, so that the lists can be laid side by side.</summary>
        void Note(PlacedPanel[] now) { if (!PitTest.Driving) return; float x = 0f; string ids = ""; foreach (var p in now) { x += p.Shape.Center.X + 3f * p.Shape.Center.Y + 7f * p.Shape.Center.Z; ids += (p.Id.StartsWith("host_", StringComparison.Ordinal) ? p.Id.Substring(5) : p.Id) + " "; } string s = now.Length + " solid " + acts.PanelCount + " sum " + (x - now.Length * (run.Stage.position.x + 3f * run.Stage.position.y + 7f * run.Stage.position.z)).ToString("0.0", CultureInfo.InvariantCulture); if (s == noted) return; noted = s; Debug.Log("PIT PANELS " + (Guest ? "guest " : Host ? "host " : "alone ") + s + (Why == null ? "" : " refused: " + Why) + (Host ? " asked " + Asked + " refused " + Refused : "") + " | " + ids); }
        /// <summary>Too much: what stands farthest from everybody goes.</summary>
        void Thin(PlacedPanel[] now) { string worst = null; float most = 0f; foreach (var p in now) { var at = new Vector3(p.Shape.Center.X, p.Shape.Center.Y, p.Shape.Center.Z); float near = 1e9f; foreach (var b in run.Bodies) if (b.Here) near = Mathf.Min(near, (b.Feet - at).sqrMagnitude); if (near > most) { most = near; worst = p.Id; } } if (worst != null) acts.TryDamagePanel(worst, 9999f); }
        /// <summary>A room starts again.</summary>
        internal void Back() { if (!Guest) { acts.PitClear(); look = 0f; Step(0f); } }
    }
}
#endif
