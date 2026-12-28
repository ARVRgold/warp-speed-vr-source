#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.UI.Zine;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// 0.5.1: the golden pick comes to whoever has found it. It hides high up or behind things; seen from near by it glides to a place in front of the chest that a person on a chair
    /// reaches too, and stays there. The very first one says what to press and what it is good for; after that only a small tag hangs on it. Every machine does this for its own
    /// player: the pick belongs to all, so whoever takes it first has it for everybody, as before.
    /// </summary>
    internal sealed partial class PitStage
    {
        const string PickTold = "speed.pit.pick.told"; const float PickSees = 7f, PickKeeps = 13f, PickPace = 2.2f, PickAhead = .58f, PickBelow = .1f; /* above the goal and the radio on the visor */
        sealed class PickCopy { internal Vector3 Home, Spot; internal bool Comes, Has; internal ZineTag Tag, Why; internal float Seen, Look; internal string Says = ""; internal bool Said; }
        readonly Dictionary<PitItem, PickCopy> picks = new Dictionary<PitItem, PickCopy>(); readonly List<PitItem> pickGone = new List<PitItem>(); bool pickFirst, pickAsked;
        /// <summary>For the tests: how far the nearest pick is from the eye, and what hangs on it.</summary>
        internal float PickFar = -1f; internal string PickSays = "";
        internal static void ForgetPick() { PlayerPrefs.DeleteKey(PickTold); }

        void Picks(float dt)
        {
            if (Silent || Loop == null || You == null || Run.Items == null) return; PickFar = -1f; PickSays = ""; if (!pickAsked) { pickAsked = true; pickFirst = PlayerPrefs.GetInt(PickTold, 0) == 0; }
            foreach (var kv in picks) if (kv.Key.Gone || !Run.Items.All.Contains(kv.Key)) pickGone.Add(kv.Key);
            foreach (var i in pickGone) { var c = picks[i]; Bare(c); picks.Remove(i); if (pickFirst && c.Seen > 0f) Told(); } pickGone.Clear();
            for (int n = 0; n < Run.Items.All.Count; n++)
            {
                var i = Run.Items.All[n]; if (i.What != "pick" || i.Gone) continue; PickCopy c; if (!picks.TryGetValue(i, out c)) picks[i] = c = new PickCopy { Home = i.At };
                Vector3 at = Run.Items.Center(i), eye = You.Head; float lift = at.y - i.At.y, far = Vector3.Distance(at, eye), home = Vector3.Distance(c.Home, You.Chest);
                if ((c.Look -= dt) <= 0f)
                {
                    c.Look = .2f; bool sees = PickSeen(Run.Floor, eye, at); if (!c.Comes) c.Comes = !paused && You.Standing && far < PickSees && sees && !Fighting(9f); else if (!You.Standing || home > PickKeeps || Fighting(5f)) { c.Comes = false; c.Has = false; }
                    if (sees && far < PickSees && c.Tag == null) Tagged(i, c); else if (c.Tag != null && (far > PickSees + 2f || !sees && !c.Comes)) Bare(c);
                }
                if (c.Comes)
                {
                    // A place before the chest. It is kept while one reaches for it, and chosen anew only when one walks away from it.
                    if (!c.Has || PitNav.Flat(c.Spot - eye).magnitude > .82f || Mathf.Abs(c.Spot.y - eye.y) > .7f) { c.Has = Before(eye, out c.Spot); if (!c.Has) c.Spot = eye + Vector3.down * PickBelow; }
                    var to = c.Spot - at; float step = Mathf.Min(to.magnitude, PickPace * Mathf.Clamp(to.magnitude, .25f, 1f) * dt); if (to.sqrMagnitude > .000001f) i.At += to.normalized * step; c.Seen += far < 1.4f ? dt : 0f;
                }
                else if (i.At != c.Home) i.At = Vector3.MoveTowards(i.At, c.Home, PickPace * 1.4f * dt);
                at = i.At + Vector3.up * lift; far = Vector3.Distance(at, eye); if (PickFar < 0f || far < PickFar) { PickFar = far; PickSays = c.Tag == null ? "" : c.Says; }
                if (c.Tag == null) continue; float size = Mathf.Clamp(far / 1.7f, .34f, 4f) * (c.Why == null ? .9f : 1.35f); c.Tag.transform.position = at + Vector3.up * (.13f + .04f * size + (c.Why == null ? 0f : .064f * size)); c.Tag.transform.localScale = Vector3.one * size; if (c.Why != null) { c.Why.transform.position = at + Vector3.up * (.13f + .032f * size); c.Why.transform.localScale = Vector3.one * size * .82f; }
            }
        }
        /// <summary>One sees it, or would if one stooped: some lie under a board, and nobody on a chair stoops.</summary>
        internal static bool PickSeen(PitFloor floor, Vector3 eye, Vector3 at) { return floor.Clear(eye, at) || PitNav.Flat(at - eye).magnitude < 3.2f && Mathf.Abs(at.y - eye.y) < 2.4f && (floor.Clear(eye + Vector3.down * .55f, at) || floor.Clear(eye + Vector3.down * 1f, at)); }
        void Told() { pickFirst = false; PlayerPrefs.SetInt(PickTold, 1); PlayerPrefs.Save(); }
        void Bare(PickCopy c) { if (c.Tag != null) Object.Destroy(c.Tag.gameObject); if (c.Why != null) Object.Destroy(c.Why.gameObject); c.Tag = c.Why = null; if (pickFirst && c.Seen > 5f) Told(); }
        void Tagged(PitItem i, PickCopy c)
        {
            if (pickFirst) { c.Says = Run.Script.Keys("GOLDEN PICK: {grip} TO GRAB"); string what = Worth(); c.Tag = ZineTag.Create(Run.Stage, Vector3.zero, c.Says); c.Why = ZineTag.Create(Run.Stage, Vector3.zero, what); c.Says += " / " + what; if (!c.Said) { c.Said = true; Radio.Say("r_f51_pick"); } }
            else { c.Says = "GOLDEN PICK"; c.Tag = ZineTag.Create(Run.Stage, Vector3.zero, c.Says); }
        }
        /// <summary>What it pays, from the catalog itself: experience at once, and at a number of them something to wear.</summary>
        internal static string Worth()
        {
            var service = ProgressionRuntime.Service; if (service == null) return "FOR YOUR COLLECTION"; string pays = "+" + service.Catalog.Xp.PitPick + " XP"; int have = service.Profile.AllPitPicks, next = int.MaxValue; string things = "";
            foreach (var u in service.Catalog.Pit) if (u.OrKind == "pit-picks" && u.OrCount > have && u.OrCount < next) next = u.OrCount; if (next == int.MaxValue) return pays;
            foreach (var u in service.Catalog.Pit) if (u.OrKind == "pit-picks" && u.OrCount == next) { int cut = u.Id.IndexOf(':'); things += (things.Length > 0 ? " + " : "") + u.Id.Substring(0, cut).ToUpperInvariant(); } return pays + ". " + next + " OF THEM: NEW " + things;
        }
        /// <summary>Somebody awake is after us near by: this is no time for picking.</summary>
        bool Fighting(float near) { foreach (var f in Run.Foes) if (!f.Dead && f.Brain != null && !f.Brain.Dozes && !f.Brain.Thing && (f.Pos - You.Feet).sqrMagnitude < near * near) return true; return false; }
        /// <summary>A free place ahead, else a little to the side of it.</summary>
        bool Before(Vector3 eye, out Vector3 spot)
        {
            var ahead = PitNav.Flat(You.Look); ahead = ahead.sqrMagnitude < .01f ? Vector3.forward : ahead.normalized; for (int k = 0; k < 7; k++) { spot = eye + Quaternion.Euler(0f, (k % 2 == 0 ? 1 : -1) * ((k + 1) / 2) * 28f, 0f) * ahead * PickAhead + Vector3.down * PickBelow; if (!Physics.CheckSphere(spot, .13f, Run.Floor.Mask, QueryTriggerInteraction.Ignore) && Run.Floor.Clear(eye, spot)) return true; }
            spot = eye; return false;
        }
    }
}
#endif
