#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using Ashfall.Integration.Playable.UI.Zine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.0 PLAN step 8 (DESIGN §12, mockup 09), second pass: the next step is the player's choice, and the poster no longer gets left
    /// behind by a fast finish.
    /// <list type="bullet">
    /// <item>Local matches: PLAY AGAIN (tear tab: hold 0.35 s, a stray squeeze cannot restart), CHANGE MAP and HOME on the poster.
    /// The fuse still returns you to the warm-up by itself, but it pauses for as long as either laser rests on the poster or stub.</item>
    /// <item>LAN: the host's room clock owns the next round (one clock for every peer), so no buttons and no pause; the fuse line
    /// says who moves the room on. HOME stays on the pause menu, with its leave-room confirm.</item>
    /// <item>Lazy follow (both): while you are still in the air and faster than 5 m/s, the poster keeps 1.8 m in front of you and
    /// turns toward your heading at most 60°/s (yaw only, never pitch or roll). Once you land or slow below 5 m/s it stays put
    /// for good.</item>
    /// </list>
    /// The buttons are zine controls drawn with no depth test above the poster (paper queue 4113, text 4114 over the poster's
    /// 4109-4111) and held in the UI pointer list each frame (<see cref="R23VrUI.HoldPlayControl"/>).
    /// </summary>
    public sealed partial class R26MatchEndCelebration
    {
        public const float PosterDistance = 1.8f, FollowStopSpeed = 5f, FollowDegreesPerSecond = 60f;
        const float ActionRowY = -.30f, FuseY = -.395f;
        const double TapeSeconds = 7; // between two songs of a MIXTAPE the score is a glance, the standings follow
        const string PlayAgainLabel = "PLAY AGAIN", ChangeMapLabel = "CHANGE MAP", HomeLabel = "HOME";

        readonly List<ZineControl> actions = new List<ZineControl>(3);
        readonly Dictionary<TMP_FontAsset, Material> actionText = new Dictionary<TMP_FontAsset, Material>();
        Material actionPaper;
        bool following, fusePaused, fuseShownPaused, actionTaken;
        float followYaw;

        /// <summary>The poster's buttons while they show (evidence and tests).</summary>
        public IReadOnlyList<ZineControl> Actions { get { return actions; } }
        /// <summary>True while a laser rests on the poster and the local fuse is held.</summary>
        public bool FusePaused { get { return fusePaused; } }
        /// <summary>The fuse line as shown (evidence and tests).</summary>
        public string FuseLine { get { return countdown == null ? "" : countdown.text; } }
        /// <summary>The poster root (null when hidden).</summary>
        public Transform Poster { get { return panel == null ? null : panel.transform; } }
        /// <summary>True while the poster still follows your heading.</summary>
        public bool Following { get { return following; } }

        Vector3 PanelShift { get { return new Vector3((StubWidth + StubGap) * .5f, 0, 0); } }

        void StartFollow()
        {
            var view = root.Rig.Head.transform;
            Vector3 forward = Vector3.ProjectOnPlane(view.forward, Vector3.up);
            followYaw = forward.sqrMagnitude < .0001f ? panel.transform.eulerAngles.y : Mathf.Atan2(forward.x, forward.z) * Mathf.Rad2Deg;
            following = !root.Rig.Supported && root.Rig.MotionVelocity.magnitude >= FollowStopSpeed;
        }

        void StepFollow()
        {
            if (!following || panel == null) return;
            var rig = root.Rig;
            if (rig == null || rig.Head == null || rig.Supported || rig.MotionVelocity.magnitude < FollowStopSpeed) { following = false; return; }
            var view = rig.Head.transform;
            Vector3 forward = Vector3.ProjectOnPlane(view.forward, Vector3.up);
            if (forward.sqrMagnitude > .0001f)
                followYaw = Mathf.MoveTowardsAngle(followYaw, Mathf.Atan2(forward.x, forward.z) * Mathf.Rad2Deg, FollowDegreesPerSecond * Time.unscaledDeltaTime);
            var turn = Quaternion.Euler(0, followYaw, 0);
            panel.transform.SetPositionAndRotation(view.position + turn * Vector3.forward * PosterDistance - turn * PanelShift, turn);
        }

        /// <summary>Local matches only: PLAY AGAIN, CHANGE MAP, HOME along the bottom of the poster; the fuse line moves under them.</summary>
        void BuildActions(bool local)
        {
            if (!local || panel == null || root.UI == null) return;
            actionTaken = false;
            var row = new GameObject("Results actions").transform; row.gameObject.layer = 5;
            row.SetParent(panel.transform, false); row.localPosition = new Vector3(0, ActionRowY, -.012f);
            float chipH = ZineTheme.Deg(3.3f, PosterDistance), tabH = ZineTheme.Deg(4.5f, PosterDistance);
            var again = ZineTearTab.Create(row, PlayAgainLabel, new Vector2(.38f, tabH), ZineZone.Wall, false, 911);
            again.transform.localPosition = new Vector3(-.39f, 0, 0);
            again.Activated += PlayAgain;
            R23VrUI.FitCaption(again);
            var maps = ZineChip.Create(row, ChangeMapLabel, new Vector2(.43f, chipH), ZineZone.Wall, 912);
            maps.transform.localPosition = new Vector3(.055f, 0, 0);
            maps.Activated += ChangeMap;
            var home = ZineChip.Create(row, HomeLabel, new Vector2(.25f, chipH), ZineZone.Wall, 913);
            home.transform.localPosition = new Vector3(.44f, 0, 0);
            home.Activated += GoHome;
            actions.Add(again); actions.Add(maps); actions.Add(home);
            OverPoster(row);
            foreach (Transform t in row.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = 5;
        }

        /// <summary>The zine world paper and text become no-depth-test copies drawn just above the poster's own layers.</summary>
        void OverPoster(Transform row)
        {
            if (actionPaper == null) actionPaper = new Material(ZineMaterials.HudInk) { name = "Results action paper", renderQueue = 4113 };
            foreach (var r in row.GetComponentsInChildren<Renderer>(true)) r.sortingOrder += ButtonLift;
            foreach (var r in row.GetComponentsInChildren<MeshRenderer>(true))
                if (r.sharedMaterial == ZineMaterials.World || r.sharedMaterial == ZineMaterials.HudInk) r.sharedMaterial = actionPaper;
            foreach (var t in row.GetComponentsInChildren<TextMeshPro>(true))
            {
                if (t.font == null) continue;
                Material m;
                if (!actionText.TryGetValue(t.font, out m))
                {
                    ZineFont match = ZineFont.Barlow; bool found = false;
                    foreach (ZineFont f in Enum.GetValues(typeof(ZineFont))) if (t.font == ZineFonts.Get(f)) { match = f; found = true; break; }
                    if (!found) continue;
                    m = new Material(ZineFonts.HudMaterial(match)) { name = "Results action text " + match, renderQueue = 4114 };
                    actionText[t.font] = m;
                }
                t.fontSharedMaterial = m;
            }
        }

        /// <summary>Every frame while the panel shows: hold the buttons in the pointer list, pause the local fuse, follow.</summary>
        void StepActions(double now)
        {
            StepFollow();
            if (actions.Count == 0) { fusePaused = false; return; }
            foreach (var a in actions) root.UI.HoldPlayControl(a);
            fusePaused = !actionTaken && (PointsAtPoster(0) || PointsAtPoster(1));
            if (fusePaused) localEnds += Time.unscaledDeltaTime;
        }

        bool PointsAtPoster(int hand)
        {
            var rig = root.Rig;
            if (rig == null || panel == null) return false;
            bool tracked = hand == 0 ? rig.LeftAimTracked : rig.RightAimTracked;
            var grip = hand == 0 ? rig.Left : rig.Right;
            if (!tracked || grip == null) return false;
            return PosterUnderRay(hand == 0 ? rig.LeftAimPosition : rig.RightAimPosition, HandsWeapons.R23TrackedGripPose.Forward(grip));
        }

        /// <summary>True when a world ray meets the poster or its stub within 8 m (the fuse-pause test; public for smokes).</summary>
        public bool PosterUnderRay(Vector3 worldOrigin, Vector3 worldDirection)
        {
            if (panel == null) return false;
            Vector3 origin = panel.transform.InverseTransformPoint(worldOrigin);
            Vector3 direction = panel.transform.InverseTransformDirection(worldDirection.normalized);
            if (Mathf.Abs(direction.z) < 1e-5f) return false;
            float travel = -origin.z / direction.z;
            if (travel <= 0 || travel > 8f) return false;
            Vector3 p = origin + direction * travel;
            return p.x >= -PosterWidth * .5f && p.x <= PosterWidth * .5f + StubGap + StubWidth && Mathf.Abs(p.y) <= PosterHeight * .5f;
        }

        /// <summary>The fuse line: local matches count down to the warm-up and can be paused; LAN shows the host's clock.</summary>
        string FuseText(bool local, bool nextRound, int seconds)
        {
            if (!local) return (nextRound ? "NEXT LEVEL IN " : "THE HOST'S ROOM MOVES ON IN ") + seconds + " s";
            if (Speed.SpeedMixtape.Runs(root.ActualMatchRules)) return "THE TAPE GOES ON IN " + seconds + " s";
            if (fusePaused) return "PAUSED WHILE YOU POINT AT THE POSTER";
            return "BACK TO WARM-UP IN " + seconds + " s  -  POINT AT THE POSTER TO PAUSE";
        }

        void PlayAgain()
        {
            if (actionTaken || root == null || root.UI == null) return;
            actionTaken = true;
            Debug.Log("V020 MATCHEND action=play_again"); Progression.ProgressionRuntime.Tally("again");
            Clear(); root.ReturnToMapLobby();
            if (!root.UI.RequestMatchStart()) Debug.LogWarning("V020 MATCHEND play again: match start refused (left in the warm-up)");
        }

        void ChangeMap()
        {
            if (actionTaken || root == null || root.UI == null) return;
            actionTaken = true;
            Debug.Log("V020 MATCHEND action=change_map");
            Clear(); root.ReturnToMapLobby(); root.UI.OpenMaps();
        }

        void GoHome()
        {
            if (actionTaken || root == null || root.UI == null) return;
            actionTaken = true;
            Debug.Log("V020 MATCHEND action=home");
            Clear(); root.ReturnToMapLobby(); root.UI.MatchEndHome();
        }

        void ClearActions()
        {
            foreach (var a in actions) if (a != null && root != null && root.UI != null) root.UI.ReleasePlayControl(a);
            actions.Clear();
            following = false; fusePaused = false;
            foreach (var m in actionText.Values) if (m != null) Destroy(m);
            actionText.Clear();
            if (actionPaper != null) Destroy(actionPaper);
            actionPaper = null;
        }
    }
}
#endif
