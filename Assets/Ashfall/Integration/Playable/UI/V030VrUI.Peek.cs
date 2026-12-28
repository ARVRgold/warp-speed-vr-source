#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.UI.Zine;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.3.0: every menu sheet hangs on a loud printed backing, and one of the characters looks over its edge with its fingers hooked over the
    /// paper (Warp030/peek and backs, drawn by tools/speed-ui/v030/peek.py). It comes up when the sheet opens, sways, and ducks when pointed at.
    /// Nothing here takes a tap, and it stays off the text: the head is behind the paper, the fingertips end inside the sheet's margin.
    /// </summary>
    public sealed partial class R23VrUI
    {
        const float PeekHead = .36f, PeekHold = 34f / 192f; // the head's square on the wall; where the fingers fold, as a share of the hand

        /// <summary>What a sheet wears: the art, and where the head comes up. x is a share of the half width along the top edge; left: it leans in from the left edge at that share of the half height.</summary>
        static bool PeekOf(string sheet, int seed, out string art, out float along, out bool left)
        {
            art = null; along = .62f; left = false;
            switch (sheet)
            {
                case "Gear sheet": left = true; along = .42f; art = seed == 135 ? "outfits" : seed == 136 ? "paint" : seed == 137 ? "gliders" : "kit"; break; // tabs along the top
                case "Stats sheet": left = true; along = .40f; art = "stats"; break;
                case "Settings sheet": art = "settings"; along = .52f; break;
                case "Pause sheet": art = "pause"; along = .45f; break;
                case "Setlist sheet": art = "setlist"; break;
                case "Rules strip sheet": art = "rules"; break;
                case "Confirm sheet": art = "confirm"; along = .45f; break;
                case "Death sheet": art = "death"; along = .5f; break;
                case "Error sheet": art = "error"; along = .5f; break;
                case "Map sheet": art = "maps"; along = -.1f; break;
                case "Results sheet": art = "results"; along = .5f; break;
                case "Circuit sheet": art = "circuit"; along = -.72f; break; // the billed gig hangs top right
                case "Jacket sheet": art = "jacket"; break;
                case "Toybox sheet": art = "toybox"; break;
                case "Comfort sheet": art = "comfort"; break;
                case "Mixtape sheet": art = "mixtape"; break;
                case "Pick sheet": art = "picks"; break;
                case "Records sheet": art = "records"; break;
                // The home wall: backings only, and one guest over the banner, another one every day.
                case "Records poster": art = "records"; along = 0f; break;
                case "Circuit poster": art = "circuit"; along = 0f; break;
                case "Pit poster": art = "pit"; along = 0f; break;
                case "Pit sheet": case "Wanted sheet": case "Pit results": case "Pit pause sheet": art = "pit"; break; // somebody from down there: V040VrUI.PitWanted.cs
                case "Friends poster": art = "mixtape"; along = 0f; break;
                case "Room flyer": art = "confirm"; along = 0f; break;
                case "Tour banner": art = Guests[System.DateTime.Now.DayOfYear % Guests.Length]; along = -.66f; break;
            }
            return art != null;
        }

        static readonly string[] Guests = { "maps", "kit", "toybox", "outfits", "stats", "gliders", "results", "circuit", "paint", "picks", "comfort", "records", "rules", "error", "jacket", "settings", "pause", "mixtape", "setlist", "confirm" };

        void DressSheet(Transform root, string name, Vector2 size, int seed)
        {
            if (!PeekOf(name, seed, out var art, out float along, out bool left)) return;
            var back = WarpArt.Art("backs", art); var picture = WarpArt.Art("peek", art);
            bool poster = name.EndsWith("poster", System.StringComparison.Ordinal) || name == "Room flyer", banner = name == "Tour banner";
            if (back != null && !banner)
            {
                float tilt = (seed & 1) == 0 ? 1.1f : -1.1f; var big = size + Vector2.one * (poster ? .05f : .10f); float z = .0195f + seed % 7 * .0004f; // neighbors lie on each other
                var rim = TornMesh.Attach(root, "Backing rim", TornMesh.Get(big + Vector2.one * (poster ? .012f : .022f), seed + 61, ZineEdge.Torn, ZineTheme.PaperShown), ZineMaterials.World, z + .0002f, -4);
                rim.transform.localRotation = Quaternion.Euler(0, 0, tilt);
                var m = ZineMaterials.Photo(back, 0f); float b = ZineTheme.PaperBrightness; m.color = new Color(b, b, b, 1f);
                var backing = TornMesh.Attach(root, "Backing", TornMesh.Get(big, seed + 62, ZineEdge.Torn, Color.white), m, z, -3); backing.transform.localRotation = Quaternion.Euler(0, 0, tilt); TornMesh.Owns(backing, m);
            }
            if (art == "pit" && !poster) { PitGuest(root, name, size, along); return; }
            if (picture == null || poster) return;
            const float cut = 512f / 704f; float head = PeekHead, hand = head * .43f, handH = hand * 192f / 256f; var half = size * .5f;
            var headUv = new Rect(0, 1f - cut, 1, cut); var handUv = new Rect(0, 0, .5f, 1f - cut);
            Vector3 at = left ? new Vector3(-half.x - head * .17f, half.y * along, .012f) : new Vector3(half.x * along, half.y + head * .33f, .012f);
            var hidden = left ? new Vector3(head * .75f, 0, 0) : new Vector3(0, -head * .86f, 0);
            var face = CutOut(root, picture, headUv, at, new Vector2(head, head)); face.name = "Peeking " + art; face.sortingOrder = -2;
            var peek = face.gameObject.AddComponent<V030Peek>(); peek.Hang(art, at, hidden, left ? 13f : 0f, head * .42f);
            for (int side = -1; side <= 1; side += 2)
            {
                float fold = handH * .5f - handH * PeekHold - .010f; // from the hand's middle up to where the fingers bend
                var grip = left ? new Vector3(-half.x + fold, at.y + side * head * .52f, -.0036f) : new Vector3(at.x + side * head * .60f, half.y - fold + (banner ? .022f : 0f), -.0036f);
                var r = CutOut(root, picture, handUv, grip, new Vector2(hand, handH)); r.name = "Peeking hand"; r.sortingOrder = 4;
                if (left) r.transform.localRotation = Quaternion.Euler(0, 0, 90f);
                if (side > 0) r.transform.localScale = new Vector3(-1f, 1f, 1f); // the other hand is its mirror
            }
        }
    }

    /// <summary>The head behind a menu sheet. Up when the sheet opens, a slow sway, now and then a look below the edge, and gone while a laser points at it.</summary>
    sealed class V030Peek : MonoBehaviour
    {
        static string last; static float lastSeen = -9f, height, duckUntil = -9f;
        static readonly Vector3[] origin = new Vector3[2], direction = new Vector3[2]; static readonly float[] aimed = { -9f, -9f };
        Vector3 up, hidden; float tilt, reach;

        /// <summary>The menu lasers, so the head knows when it is pointed at.</summary>
        internal static void Aim(int hand, Vector3 from, Vector3 along) { if (hand < 0 || hand > 1) return; origin[hand] = from; direction[hand] = along; aimed[hand] = Time.unscaledTime; }

        public void Hang(string who, Vector3 at, Vector3 away, float lean, float radius)
        {
            up = at; hidden = away; tilt = lean; reach = radius;
            if (last != who || Time.unscaledTime - lastSeen > .4f) { height = ZineFeedback.ReduceMotion ? 1f : 0f; duckUntil = -9f; } // a sheet that is only redrawn keeps its guest where it was
            last = who; lastSeen = Time.unscaledTime; Pose();
        }

        void Update()
        {
            float now = Time.unscaledTime; lastSeen = now;
            if (ZineFeedback.ReduceMotion) { height = 1f; Pose(); return; }
            var centre = transform.parent.TransformPoint(up); var normal = transform.parent.forward; float r = reach * transform.parent.lossyScale.x;
            for (int i = 0; i < 2; i++)
            {
                if (now - aimed[i] > .1f) continue; float d = Vector3.Dot(direction[i], normal); if (Mathf.Abs(d) < .05f) continue;
                float t = Vector3.Dot(centre - origin[i], normal) / d; if (t > 0f && (origin[i] + direction[i] * t - centre).sqrMagnitude < r * r) duckUntil = now + .7f;
            }
            float wander = Mathf.Repeat(now, 13f); float goal = now < duckUntil ? 0f : wander > 12.2f ? .35f : 1f;
            height = Mathf.MoveTowards(height, goal, Mathf.Min(.05f, Time.unscaledDeltaTime) * (goal < height ? 7f : 3.6f)); Pose();
        }

        void Pose()
        {
            float now = Time.unscaledTime, k = height - 1f, rise = 1f + 2.4f * k * k * k + 1.4f * k * k; // comes up a little too far, then settles
            transform.localPosition = up + hidden * (1f - rise) + (ZineFeedback.ReduceMotion ? Vector3.zero : new Vector3(.004f * Mathf.Sin(now * .9f), .005f * Mathf.Sin(now * 1.7f), 0f) * height);
            transform.localRotation = Quaternion.Euler(0, 0, tilt + (ZineFeedback.ReduceMotion ? 0f : 3.2f * Mathf.Sin(now * 1.1f)));
        }
    }
}
#endif
