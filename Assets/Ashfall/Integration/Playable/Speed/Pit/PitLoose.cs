#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    /// <summary>
    /// 0.5.1, only in THE PIT: nobody hangs in the air by the face. For the walls a body in the air is only its head, a ball of 12 cm. Thrown face first at a wall it comes to rest on whatever sticks out of it
    /// at that height: the edge of a frame, a pipe, a shelf. That is too high to step up on and too solid to fall through, so the body hangs there by its face for good (or in a corner, by a hair on each side).
    /// Here such a refused fall goes on from the nearest place beside it with room below, two centimeters a picture. Upstairs nothing changes: the switch is only on while a level of THE PIT runs.
    /// </summary>
    public sealed partial class R23VRRig
    {
        /// <summary>PitStage switches it on and off.</summary>
        internal bool PitLoosens;
        /// <summary>For the tests: how often a body was helped off, and the farthest it was moved for it in one picture.</summary>
        internal int PitLoosened; internal float PitLoosenedMost;
        int looseFrames; Vector3 looseWay;
        static readonly float[] looseRings = { .012f, .03f, .055f, .085f, .12f, .16f, .21f, .27f, .34f, .42f, .5f, .62f, .76f, .92f, 1.1f };

        /// <summary>asked: what the fall wanted; got: what the walls allowed.</summary>
        Vector3 PitLoose(Vector3 head, Vector3 asked, Vector3 got)
        {
            if (!PitLoosens || HeadCollision == null || asked.y > -.0004f || got.y < asked.y * .1f || Climbing != null && (Climbing.LeftAnchored || Climbing.RightAnchored)) { looseFrames = 0; looseWay = Vector3.zero; return got; }
            looseFrames++; if (looseFrames < (got.sqrMagnitude > .000004f ? 9 : 3)) return got; /* somebody who just lands, or slides on along a shelf, gets a moment */ var down = Vector3.up * Mathf.Min(asked.y, -.012f); Vector3 step;
            if (looseWay.sqrMagnitude > .0001f && LooseTry(head, looseWay, down, out step)) return step;
            foreach (float far in looseRings) for (int i = 0; i < 12; i++)
                {
                    var side = Quaternion.Euler(0f, i * 30f + far * 300f, 0f) * Vector3.forward * far; if (!LooseTry(head, side, down, out step)) continue; return step;
                }
            return got;
        }
        /// <summary>Is there room to fall at this place beside the head, and a free way to it? Never more than two centimeters of it in one picture, unless the first bit is just as tight as here.</summary>
        bool LooseTry(Vector3 head, Vector3 side, Vector3 down, out Vector3 step)
        {
            step = Vector3.zero; RaycastHit wall; if (HeadCollision.Ray(head, head + side, out wall) || !HeadCollision.HeadClear(head + side) || !HeadCollision.HeadClear(head + side + down)) return false; float far = side.magnitude; step = Vector3.ClampMagnitude(side, .02f);
            if (far > .02f && !HeadCollision.HeadClear(head + step)) { bool open = false; for (float d = .04f; d < Mathf.Min(far, .1f) && !open; d += .02f) { step = side * (d / far); open = HeadCollision.HeadClear(head + step); } if (!open) { if (far > .1f) return false; step = side; } } else if (far <= .02f) step = side + down;
            PitLoosened++; PitLoosenedMost = Mathf.Max(PitLoosenedMost, step.magnitude); looseWay = side - Vector3.ProjectOnPlane(step, Vector3.up); return true;
        }
    }
}
#endif
