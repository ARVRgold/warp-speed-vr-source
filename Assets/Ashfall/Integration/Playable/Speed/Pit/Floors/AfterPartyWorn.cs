#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    /// <summary>What you wear tonight, stuck on your other forearm: the last six kinds, with a dot for every one of a kind. And the small signs at the doors.</summary>
    internal sealed partial class AfterParty
    {
        readonly List<int> order = new List<int>(); readonly List<PitRig> pinned = new List<PitRig>(); readonly List<Vector3> dots = new List<Vector3>(); Vector3 dotSide, dotUp; string pinnedFor = ""; float doorAt = -99f; Vector3 doorMark; float doorYaw;
        const int Pinned = 6; const float PinSize = .30f;

        void Unpin() { foreach (var r in pinned) r.Dispose(); pinned.Clear(); dots.Clear(); order.Clear(); pinnedFor = ""; doorAt = -99f; }
        void Badges(float dt)
        {
            if (Run.Quiet) return; foreach (var b in Run.Bodies) { var you = b as PitSelf; if (you == null) continue; var h = you.Hands[1 - you.Main]; Pin(h.At, h.Turn, you.Standing, dt); return; }
        }
        /// <summary>Two beside each other, three rows from the wrist up to the elbow, on the side of the thumb.</summary>
        internal void Pin(Vector3 wrist, Quaternion turn, bool seen, float dt)
        {
            string now = string.Join(",", order.ToArray()); if (now != pinnedFor)
            {
                foreach (var r in pinned) r.Dispose(); pinned.Clear(); pinnedFor = now; for (int i = order.Count - 1; i >= 0 && pinned.Count < Pinned; i--) { var model = Run.Prop(PitWear.Front + PitWear.Ids[order[i]]); if (model == null) continue; var rig = new PitRig(model, Run.Stage, "Worn " + PitWear.Ids[order[i]]); rig.Root.localScale = Vector3.one * PinSize; pinned.Add(rig); }
            }
            dots.Clear(); if (pinned.Count == 0) return; Vector3 up = turn * Vector3.up, ahead = turn * Vector3.forward, side = turn * Vector3.right; dotSide = side; dotUp = ahead; var light = Color.Lerp(Run.Floor.LightAt(wrist), Color.white, .45f);
            for (int i = 0; i < pinned.Count; i++)
            {
                var rig = pinned[i]; rig.Renderer.enabled = seen; if (!seen) continue; bool alone = i == pinned.Count - 1 && i % 2 == 0; float x = alone ? 0f : i % 2 == 0 ? -.042f : .042f; var at = wrist - ahead * (.115f + .080f * (i / 2)) + side * x + up * (.050f + .004f * (i % 2)); float lean = (i * 37 % 5 - 2) * 5f;
                rig.Root.SetPositionAndRotation(at, Quaternion.LookRotation(up, ahead) * Quaternion.Euler(0, 0, lean)); rig.Light = light; rig.Step(dt); int n = Worn[order[order.Count - 1 - i]]; for (int k = 0; k < n; k++) dots.Add(at + up * .008f - ahead * .036f + side * ((k - (n - 1) * .5f) * .016f));
            }
        }
        void DrawWorn(PitFx fx) { foreach (var at in dots) for (int ring = 0; ring < 2; ring++) { float w = ring == 0 ? .0085f : .006f; var p = at + Vector3.Cross(dotUp, dotSide) * (.001f * ring); fx.Quad(p - dotSide * w - dotUp * w, p - dotSide * w + dotUp * w, p + dotSide * w + dotUp * w, p + dotSide * w - dotUp * w, PitBit.Disc, ring == 0 ? new Color(.06f, .04f, .08f) : amber); } }

        // ---- the doors
        /// <summary>Everybody comes through this one: three arrows run into the room for a while.</summary>
        void Watch(Vector3 at) { doorAt = Run.Clock; doorMark = at; var to = PitNav.Flat(Center - at).normalized; doorYaw = Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg; if (Run.Quiet) return; Run.Fx.Pop(PitBit.Star, at + Vector3.up * 2f, .4f, 2.6f, .4f, amber); Run.Sound.Play("door_open", at + Vector3.up, 1f); }
        void DrawDoor(PitFx fx)
        {
            float t = Run.Clock - doorAt; if (t < 0f || t > 6f) return; var ahead = Polar(1f, doorYaw); var side = Vector3.Cross(Vector3.up, ahead); float fade = Mathf.Clamp01((6f - t) * 1.5f);
            for (int i = 0; i < 3; i++) { float run = Mathf.Repeat(t * .8f + i / 3f, 1f), w = .55f; var at = new Vector3(doorMark.x, Center.y + .04f, doorMark.z) + ahead * (.6f + run * 3.2f); var ink = new Color(1f, .67f, .18f, fade * Mathf.Sin(run * Mathf.PI)); fx.Quad(at - side * w - ahead * w, at - side * w + ahead * w, at + side * w + ahead * w, at + side * w - ahead * w, PitBit.Chevron, ink); }
        }
        /// <summary>Somebody comes in: dust at a door, a cough of fluff at a vent, a shadow under a hole in the ceiling.</summary>
        void Comes(Vector3 at, string set)
        {
            if (Run.Quiet) return; if (set == "hole") { var floor = new Vector3(at.x, Center.y, at.z); Run.Fx.Flat(PitBit.Ring, floor, 1.8f, .5f, .8f, amber); Run.Fx.Burst(PitBit.Puff, at, 6, 1.5f, .3f, .7f, new Color(.7f, .55f, .8f), 1f); }
            else if (set == "vent") Run.Fx.Burst(PitBit.Fluff, at + Vector3.up * .5f, 8, 2.4f, .2f, .8f, new Color(.8f, .85f, .9f), 2f, PitNav.Flat(Center - at).normalized, .7f); else if (set == "hang") Run.Fx.Pop(PitBit.Star, at, .2f, 1.4f, .3f, cyan); else if (set != "high") Run.Fx.Dust(at, .55f, new Color(.62f, .42f, .66f));
        }
        void Opens() { if (Run.Quiet) return; Run.Sound.Play("crowd_roar", Center + Vector3.up * 3f, .7f); for (int i = 0; i < 6; i++) Run.Fx.Burst(PitBit.Note, Center + Polar(4.5f, i * 60f) + Vector3.up * .4f, 5, 3f, .3f, 1.6f, i % 2 == 0 ? hot : cyan, -.6f, Vector3.up, .5f); }
    }
}
#endif
