#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Networking;
using UnityEngine;

namespace Ashfall.Integration.Playable.Traversal
{
    [DefaultExecutionOrder(1000)]
    internal sealed class R26GrappleTetherArt : MonoBehaviour
    {
        const float ClawEyeDepth = .054f;
        static Material braid;
        static bool triedBraid;
        LineRenderer source, core, ring, cable;
        Transform claw;
        R26GrappleFineArt launcher;
        Vector3[] path;
        int shownFrame = -1;

        internal static R26GrappleTetherArt Add(LineRenderer source, LineRenderer core = null, LineRenderer ring = null)
        {
            if (!triedBraid)
            {
                triedBraid = true;
                var texture = Resources.Load<Texture2D>("R26Grapple/kestrel-braid");
                if (texture != null && source.sharedMaterial != null)
                {
                    braid = new Material(source.sharedMaterial) { name = "Kestrel woven tether", hideFlags = HideFlags.DontSave };
                    braid.mainTexture = texture;
                }
            }

            var visual = source.gameObject.AddComponent<R26GrappleTetherArt>();
            visual.source = source;
            visual.core = core;
            visual.ring = ring;
            return visual;
        }

        internal bool Show(Color colour, bool payingOut, float pull, R24LanRemoteAvatar avatar = null, int hand = 0, bool player = false)
        {
            int count = source.positionCount;
            if (count < 2) return false;
            Vector3 origin = source.GetPosition(0);
            Vector3 end = source.GetPosition(count - 1);
            Vector3 last = source.GetPosition(count - 2);
            launcher = avatar == null ? R26GrappleFineArt.LocalAtMuzzle(origin) : R26GrappleFineArt.RemoteFor(avatar, hand);
            if (launcher == null || (end - launcher.CableOutlet).sqrMagnitude < .075f * .075f ||
                (end - last).sqrMagnitude < 1e-8f)
            {
                Hide();
                return false;
            }
            if (cable == null)
            {
                claw = R26GrappleFineArt.CreateClaw(transform);
                if (claw == null) return false;
                var go = new GameObject("Kestrel braided cable");
                go.layer = gameObject.layer;
                go.transform.SetParent(transform, false);
                cable = go.AddComponent<LineRenderer>();
                cable.sharedMaterial = braid != null ? braid : source.sharedMaterial;
                cable.useWorldSpace = true;
                cable.textureMode = LineTextureMode.Tile;
                cable.textureScale = new Vector2(20, 1);
                cable.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                cable.sortingOrder = source.sortingOrder + 1;
                cable.startWidth = .014f;
                cable.endWidth = .010f;
            }

            if (!launcher.Present(this, player, payingOut, pull))
            {
                SuppressDuplicate();
                return false;
            }
            if (path == null || path.Length != count) path = new Vector3[count];
            source.GetPositions(path);
            cable.positionCount = count;
            cable.startColor = cable.endColor = braid != null ? Color.Lerp(Color.white, colour, .34f) : colour;
            cable.enabled = true;
            claw.gameObject.SetActive(true);
            shownFrame = Time.frameCount;
            Draw();
            return true;
        }

        // Avatar poses settle late in the frame. Reconnect both ribbons at the displayed ferrule.
        void LateUpdate()
        {
            if (shownFrame == Time.frameCount && launcher != null) Draw();
        }

        void Draw()
        {
            int count = path.Length;
            Vector3 end = path[count - 1];
            Vector3 outlet = launcher.CableOutlet;
            Vector3 startDelta = outlet - path[0];
            Vector3 last = path[count - 2] + startDelta / (count - 1);
            Vector3 direction = (end - last).normalized;
            if (direction.sqrMagnitude < .5f) direction = (end - outlet).normalized;
            if (direction.sqrMagnitude < .5f) return;
            Vector3 up = Mathf.Abs(direction.y) < .98f ? Vector3.up : Vector3.right;
            claw.SetPositionAndRotation(end, Quaternion.LookRotation(direction, up));
            Vector3 eyeOffset = -direction * ClawEyeDepth;
            for (int i = 0; i < count; i++)
            {
                float t = (float)i / (count - 1);
                Vector3 at = path[i] + Vector3.Lerp(startDelta, eyeOffset, t);
                cable.SetPosition(i, at);
                source.SetPosition(i, at);
            }
        }

        internal void SuppressDuplicate()
        {
            source.enabled = false;
            if (core != null) core.enabled = false;
            if (ring != null) ring.enabled = false;
            Hide();
        }

        internal void Hide()
        {
            shownFrame = -1;
            launcher = null;
            if (cable != null) cable.enabled = false;
            if (claw != null) claw.gameObject.SetActive(false);
        }
    }

    [DefaultExecutionOrder(950)]
    internal sealed class R26GrapplePlayerTetherArt : MonoBehaviour
    {
        R26GrappleTetherArt art;
        LineRenderer line;
        Color colour;
        R24LanRemoteAvatar avatar;
        int hand;

        internal static void Add(LineRenderer line, Color colour)
        {
            var driver = line.gameObject.AddComponent<R26GrapplePlayerTetherArt>();
            driver.art = R26GrappleTetherArt.Add(line);
            driver.line = line;
            driver.colour = colour;
        }

        internal void Bind(R24LanRemoteAvatar actor, int attachedHand)
        {
            avatar = actor;
            hand = attachedHand;
        }

        void LateUpdate()
        {
            if (line.enabled && line.positionCount > 1) art.Show(colour, false, .65f, avatar, hand, player: true);
            else art.Hide();
        }

        void OnDisable()
        {
            if (art != null) art.Hide();
        }
    }
}
#endif
