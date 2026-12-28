#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using UnityEditor;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    // Rules agent (0.2.0, after AUDIT B5): smokes that only tested archive-map or Range content (maps that no longer ship) are
    // retired. Their entry points stay, so dispatchers and -executeMethod lines still resolve, but they report a
    // SKIPPED receipt instead of loading a map that is gone. The list and reasons are in campaign/speed/v020/rules/LOG.md.
    public static class RulesRetiredSmokes
    {
        public const string ArchiveOnly = "0.2.0 (B5): tests archive-map content only; archive maps no longer ship (forge maps only)";
        public const string RangeOnly = "0.2.0: tests Range-only content (baseline review rack, sandbox lane, grapple display, Range ghost recovery, Range vehicles); Range no longer ships";
        [Serializable] sealed class Receipt { public string fixture = "", reason = ""; public bool success = true, skipped = true, nativeExecuted = false, headsetVerified = false; }
        // A property, not a constant, so the code after each early return is not flagged unreachable.
        public static bool Retired { get { return true; } }
        public static string Json(string fixture, string reason = ArchiveOnly)
        {
            Debug.Log("RETIRED SMOKE SKIPPED " + fixture + ": " + reason);
            return JsonUtility.ToJson(new Receipt { fixture = fixture, reason = reason }, true);
        }
        // Batch -executeMethod entry points: log the skip and leave with exit 0.
        public static void Exit(string fixture, string reason = ArchiveOnly) { Json(fixture, reason); EditorApplication.Exit(0); }
    }
}
#endif
