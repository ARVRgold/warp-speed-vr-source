#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.UI.Zine
{
    /// <summary>
    /// The four placement zones (DESIGN §2): WALL (world fixed, 2.0 m, centre at eye height -5°), STAND (a clipboard on a
    /// mic stand 0.65 m away, 25° below the eye line, tilted to face the eye; it appears where you face and stays put;
    /// grab the pole to move it), HAND (held at ~0.40 m) and HUD (head-locked band, 1.5 m, centre -18°).
    /// Poses are returned so pages place themselves; nothing here moves on its own except the stand drag.
    /// </summary>
    public static class ZineZones
    {
        /// <summary>Wall pose in front of <paramref name="eye"/> along its level heading. Content faces the viewer (-Z toward them).</summary>
        public static Pose Wall(Transform eye)
        {
            var forward = Level(eye.forward);
            var dir = Quaternion.AngleAxis(5f, Vector3.Cross(Vector3.up, forward)) * forward; // 5 degrees below eye height
            var at = eye.position + dir * ZineTheme.WallDistance;
            return new Pose(at, Quaternion.LookRotation(forward, Vector3.up));
        }

        /// <summary>Stand pose: 0.65 m away, 25° below the eye line (0.59 m forward, 0.27 m down), tilted to face the eye.</summary>
        public static Pose Stand(Transform eye)
        {
            var forward = Level(eye.forward);
            float rad = ZineTheme.StandDrop * Mathf.Deg2Rad;
            var at = eye.position + forward * (ZineTheme.StandDistance * Mathf.Cos(rad)) - Vector3.up * (ZineTheme.StandDistance * Mathf.Sin(rad));
            return new Pose(at, Quaternion.LookRotation(at - eye.position, Vector3.up));
        }

        /// <summary>HUD band anchor in head-local space: 1.5 m out along -18°.</summary>
        public static Vector3 HudLocal(float degreesBelow = -ZineTheme.HudBandCentre)
        {
            float rad = degreesBelow * Mathf.Deg2Rad;
            return new Vector3(0f, -Mathf.Sin(rad) * ZineTheme.HudDistance, Mathf.Cos(rad) * ZineTheme.HudDistance);
        }

        /// <summary>Hand pose: the sheet sits 0.40 m from the eye along the hand ray, facing the eye.</summary>
        public static Pose Hand(Transform eye, Vector3 handPosition)
        {
            var dir = handPosition - eye.position;
            if (dir.sqrMagnitude < .0001f) dir = eye.forward;
            var at = eye.position + dir.normalized * ZineTheme.HandDistance;
            return new Pose(at, Quaternion.LookRotation(at - eye.position, Vector3.up));
        }

        static Vector3 Level(Vector3 v)
        {
            v.y = 0f;
            return v.sqrMagnitude < .0001f ? Vector3.forward : v.normalized;
        }
    }

    /// <summary>
    /// The mic stand that carries STAND pages. Summon places it where you face; grabbing the pole (grip) drags it in
    /// the horizontal plane and re-aims it at the eye; the open sound is a mic-stand clank. A visible gaffer pole and
    /// base, so the clipboard is never floating.
    /// </summary>
    public sealed class ZineStand : MonoBehaviour
    {
        public Transform Clipboard { get; private set; }
        Transform pole;
        int grabHand = -1;
        Vector3 grabOffset;
        float rise = 1f;

        public static ZineStand Create(Transform parent)
        {
            var go = new GameObject("Zine stand");
            go.layer = ZineText.UiLayer;
            go.transform.SetParent(parent, false);
            var s = go.AddComponent<ZineStand>();
            s.Clipboard = new GameObject("Clipboard").transform;
            s.Clipboard.gameObject.layer = go.layer;
            s.Clipboard.SetParent(go.transform, false);
            s.pole = new GameObject("Pole").transform;
            s.pole.gameObject.layer = go.layer;
            s.pole.SetParent(go.transform, false);
            TornMesh.Attach(s.pole, "Pole tube", TornMesh.Get(new Vector2(.022f, 1f), 0, ZineEdge.Clean, ZineTheme.Gaffer), ZineMaterials.World);
            return s;
        }

        /// <summary>Appears where the player faces (rises from the floor in 0.25 s unless reduce motion is on).</summary>
        public void Summon(Transform eye, int hand = 1)
        {
            var pose = ZineZones.Stand(eye);
            Place(pose, eye.position);
            rise = ZineFeedback.ReduceMotion ? 1f : 0f;
            gameObject.SetActive(true);
            ZineFeedback.Play(ZineCue.OpenStand, hand);
        }

        void Place(Pose pose, Vector3 eye)
        {
            transform.SetPositionAndRotation(pose.position, pose.rotation);
            Clipboard.localPosition = Vector3.zero;
            Clipboard.localRotation = Quaternion.identity;
            // Pole: from 6 cm under the clipboard down to the floor plane 1.6 m below the eye.
            float floor = eye.y - 1.6f, top = pose.position.y - .06f, length = Mathf.Max(.1f, top - floor);
            pole.position = new Vector3(pose.position.x, floor + length * .5f, pose.position.z);
            pole.rotation = Quaternion.LookRotation(Vector3.ProjectOnPlane(pose.rotation * Vector3.forward, Vector3.up), Vector3.up);
            pole.localScale = new Vector3(1f, length, 1f);
        }

        public bool PoleHit(Vector3 handPosition) { return Vector2.Distance(new Vector2(handPosition.x, handPosition.z), new Vector2(pole.position.x, pole.position.z)) < .08f; }

        public void BeginGrab(int hand, Vector3 handPosition) { grabHand = hand; grabOffset = transform.position - handPosition; }

        public void Drag(int hand, Vector3 handPosition, Transform eye)
        {
            if (hand != grabHand) return;
            var target = handPosition + grabOffset;
            target.y = transform.position.y;
            Place(new Pose(target, Quaternion.LookRotation(target - eye.position, Vector3.up)), eye.position);
        }

        public void EndGrab(int hand) { if (hand == grabHand) grabHand = -1; }

        void LateUpdate()
        {
            if (rise >= 1f) return;
            rise = Mathf.MoveTowards(rise, 1f, Time.unscaledDeltaTime / .25f);
            Clipboard.localPosition = new Vector3(0f, -(1f - Mathf.SmoothStep(0, 1, rise)) * .5f, 0f);
        }
    }
}
#endif
