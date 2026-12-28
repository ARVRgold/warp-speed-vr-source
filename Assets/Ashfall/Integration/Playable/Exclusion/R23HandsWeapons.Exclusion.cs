#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Exclusion;
using Ashfall.Integration.Playable.Expansion;
using UnityEngine;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    // Held art follows the tracked grip. World depth occludes it at surfaces.
    public sealed partial class R23HandsWeapons
    {
        // Root wires this to the rig's obstructed-view fade (B). While the view is
        // fully faded the weapon, its feedback and gloves are not drawn.
        public Func<bool> ViewObstructed;
        readonly R25ObstructionLatch leftGloveLatch = new R25ObstructionLatch();
        readonly R25ObstructionLatch rightGloveLatch = new R25ObstructionLatch();
        readonly List<Renderer> hiddenWeaponRenderers = new List<Renderer>();
        readonly List<Renderer> hiddenDualRenderers = new List<Renderer>();
        readonly List<Renderer> hiddenLeftGlove = new List<Renderer>();
        readonly List<Renderer> hiddenRightGlove = new List<Renderer>();
        readonly RaycastHit[] obstructionHits = new RaycastHit[32];
        bool weaponArtHidden, dualArtHidden, leftGloveHidden, rightGloveHidden;
        float obstructionClock = -1;

        public bool WeaponPresentationObstructed => ViewObstructed != null && ViewObstructed();
        public float WeaponPresentationRetract => 0f;

        Vector3 HandContactDelta(int hand) { return hand == 0 ? leftContactDelta : rightContactDelta; }
        Vector3 ClampedHandPosition(int hand) { var t = HandTransform(hand); return t == null ? Vector3.zero : t.position + HandContactDelta(hand); }

        bool IsWallOccluder(Collider c)
        {
            if (c == null || Excluded(c) || R23ImpactMarkSurface.ExcludesBallistic(c) || ImpactActorOrIgnored(c)) return false;
            if (WorldBulletActor != null && WorldBulletActor(c)) return false;
            return true;
        }

        // Bidirectional raycast with backfaces enabled so thin/single-sided walls and
        // box interiors both block weapons from shooting through geometry.
        bool WallSegmentBlocked(Vector3 from, Vector3 to)
        {
            Vector3 delta = to - from;
            float length = delta.magnitude;
            if (length < .0001f || float.IsNaN(length) || float.IsInfinity(length)) return false;
            Vector3 direction = delta / length;
            int mask = Physics.DefaultRaycastLayers & Ashfall.Integration.Playable.Bots.R24RagdollRules.GameplayQueryMask;
            bool previousBackfaces = Physics.queriesHitBackfaces;
            try
            {
                Physics.queriesHitBackfaces = true;
                int forward = Physics.RaycastNonAlloc(from, direction, obstructionHits, length, mask, QueryTriggerInteraction.Ignore);
                for (int i = 0; i < forward; i++)
                    if (IsWallOccluder(obstructionHits[i].collider)) return true;
                int reverse = Physics.RaycastNonAlloc(to, -direction, obstructionHits, length, mask, QueryTriggerInteraction.Ignore);
                for (int i = 0; i < reverse; i++)
                    if (IsWallOccluder(obstructionHits[i].collider)) return true;
            }
            finally { Physics.queriesHitBackfaces = previousBackfaces; }
            return false;
        }

        bool WeaponWallObstructed(Vector3 handPosition, Vector3 muzzlePosition)
        {
            if (head == null) return false;
            if (WeaponPresentationObstructed) return true;
            Vector3 eye = head.transform.position;
            return WallSegmentBlocked(eye, handPosition) || WallSegmentBlocked(eye, muzzlePosition) || WallSegmentBlocked(handPosition, muzzlePosition);
        }

        void PresentObstruction(bool late)
        {
            bool faded = WeaponPresentationObstructed;
            SetArtHidden(hiddenWeaponRenderers, weapon, ref weaponArtHidden, faded);
            var dualHost = ActiveDualView == null ? null : ActiveDualView.transform;
            SetArtHidden(hiddenDualRenderers, dualHost, ref dualArtHidden, faded && IsDual);
            if (faded && gunFeedback != null) gunFeedback.HideHeldPresentation();
            if (faded && mp9Laser != null) mp9Laser.Hide();
            if (late)
            {
                float now = Time.unscaledTime;
                float seconds = obstructionClock < 0 ? 0 : Mathf.Clamp(now - obstructionClock, 0, .25f);
                obstructionClock = now;
                bool enabled = R25Features.ObstructedWeaponPresentation && head != null;
                StepGlove(leftGloveLatch, leftVisual, enabled, seconds);
                StepGlove(rightGloveLatch, rightVisual, enabled, seconds);
            }
            SetArtHidden(hiddenLeftGlove, leftVisual, ref leftGloveHidden, faded || leftGloveLatch.Hidden);
            SetArtHidden(hiddenRightGlove, rightVisual, ref rightGloveHidden, faded || rightGloveLatch.Hidden);
        }

        void StepGlove(R25ObstructionLatch latch, Transform glove, bool enabled, float seconds)
        {
            if (!enabled || glove == null || !glove.gameObject.activeInHierarchy) { latch.Reset(); return; }
            if (glove == leftVisual ? LeftHandOccupied : RightHandOccupied) { latch.Reset(); return; }
            latch.Step(SegmentBlocked(head.transform.position, glove.position), seconds);
        }

        // Same predicate as Nearest(..., ballistic:true), with backfaces and bidirectional check.
        bool SegmentBlocked(Vector3 from, Vector3 to)
        {
            return WallSegmentBlocked(from, to);
        }

        // Hide by forceRenderingOff so no other owner's enabled/active state is
        // touched; restore exactly the renderers this class hid.
        static void SetArtHidden(List<Renderer> hidden, Transform root, ref bool state, bool hide)
        {
            if (hide == state) return;
            if (hide)
            {
                if (root == null) return;
                root.GetComponentsInChildren(true, hidden);
                for (int i = hidden.Count - 1; i >= 0; i--)
                {
                    if (hidden[i] == null || hidden[i].forceRenderingOff) hidden.RemoveAt(i);
                    else hidden[i].forceRenderingOff = true;
                }
            }
            else
            {
                for (int i = 0; i < hidden.Count; i++) if (hidden[i] != null) hidden[i].forceRenderingOff = false;
                hidden.Clear();
            }
            state = hide;
        }
    }
}
#endif
