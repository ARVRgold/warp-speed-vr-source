#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;
using Ashfall.Modules.Construction;
using Ashfall.Modules.ConstructionCandidate;

namespace Ashfall.Integration.Playable.Activities
{
    // THE PIT with friends: the host's machine builds what a friend asks for, by the same rules and the same geometry as its own pieces.
    public sealed partial class R23VRActivities
    {
        /// <summary>null: it stands. Otherwise why not. (Aiming at a piece that stands already puts one behind it; nobody breaks their own wall by pressing twice.)</summary>
        internal string PitBuild(Vector3 origin, Vector3 way, Vector3 head, int tier, int variant, bool fold, Func<Vector3, Vector3, bool> taken)
        {
            if (construction == null || !constructionEnabled || structurePaused || way.sqrMagnitude < .5f) return "off"; Physics.SyncTransforms(); way.Normalize(); var pose = new BuilderState(F(origin), F(way), F(head), true, true, buildPieces ? tier : 0, buildPieces, variant);
            if (fold) { var gone = construction.Dismantle(pose, tick); if (gone.Accepted) ReconcileStructure(); return gone.Accepted ? null : gone.Reason; }
            var before = PanelSnapshot; PlacedPanel[] plan; int cost; var result = construction.Evaluate(pose, tick, false, out plan, out cost); if (!result.Accepted) return result.Reason;
            foreach (var p in plan) { bool old = false; foreach (var o in before) if (o.Id == p.Id) { old = true; break; } if (!old && taken != null) foreach (var box in CandidateGeometry.Boxes(p.Shape)) if (taken(U(box.Center), U(CandidateGeometry.HalfSize(box)))) return "somebody stands there"; }
            result = construction.Evaluate(pose, tick, true, out plan, out cost); if (!result.Accepted) return result.Reason; ReconcileStructure(); return null;
        }
        /// <summary>A room starts again: nothing stands there any more.</summary>
        internal void PitClear() { if (PanelCount > 0) ResetRound(); }
    }
}
#endif
