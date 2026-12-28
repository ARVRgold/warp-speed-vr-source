#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.SkyRoads
{
    /// <summary>Roads nobody flew: the ones VANDAL sprays, and whatever else a show lays down. They live in their own ring of slots.</summary>
    public sealed partial class SpeedSkyRoads
    {
        internal const int ShowSlots = 160, ShowOwner = 900; const float ShowPiece = 1.7f;
        TrailEmitter show;

        /// <summary>Lays a stretch of road from a to b (call it again with the last b to go on). It lasts for seconds.</summary>
        internal void LayShow(Vector3 a, Vector3 b, float width, RoadKind kind, Color ink, Color accent, float seconds, bool start)
        {
            if (show == null) show = new TrailEmitter { SlotBase = PlayerSlots + BotSlots * BotRings, SlotCount = ShowSlots };
            Vector3 way = b - a; float length = way.magnitude; if (!(length > .05f) || !float.IsFinite(length)) return; way /= length; Vector3 side = Vector3.Cross(Vector3.up, way); side = side.sqrMagnitude > .01f ? side.normalized : Vector3.right; var hands = new HandSpan(side * width, width); var style = new SpeedTrailStyle(ink, accent, 0);
            if (start || !show.HasEndpoint) { show.LastRight = side; show.LastDirection = way; show.Endpoint = CrossSection(show, a, hands, way, 0f, side); show.HasEndpoint = true; }
            int pieces = Mathf.Clamp(Mathf.CeilToInt(length / ShowPiece), 1, ShowSlots - RetireAhead - 2); float step = length / pieces;
            for (int i = 1; i <= pieces; i++)
            {
                Vector3 end = a + way * step * i; float at = show.Endpoint.Distance; var middle = CrossSection(show, (show.Endpoint.Center + end) * .5f, hands, way, at + step * .5f, side); var next = CrossSection(show, end, hands, way, at + step, side); int slot = show.SlotBase + show.Next;
                AddSegment(show, ShowOwner, show.Endpoint, middle, next, way, step, style); show.Endpoint = next; show.LastRight = side; var s = slots[slot]; s.Kind = (int)kind; s.Glow = 1f; s.Expires = now + seconds + DissolveSeconds; Ribbon().MarkSegment(slot);
            }
        }
        /// <summary>All of the show's roads turn into something else, for this long.</summary>
        internal void TurnShow(RoadKind kind, Color ink, Color accent, float seconds)
        {
            for (int i = PlayerSlots + BotSlots * BotRings; i < SlotCount; i++) { var s = slots[i]; if (!s.Alive || s.OwnerId != ShowOwner) continue; s.Kind = (int)kind; s.PrimaryColor = ink; s.AccentColor = accent; s.Glow = 1f; s.Expires = now + seconds + DissolveSeconds; Ribbon().MarkSegment(i); }
        }
        /// <summary>The nearest hardened road a bot (or a hoverbike) laid under or beside these feet: who laid it, which way they went and its middle.</summary>
        internal static bool BotRoadUnder(Vector3 feet, float above, float lateral, out int bot, out Vector3 forward, out Vector3 centre, int only = -1)
        {
            bot = -1; forward = Vector3.forward; centre = feet; var roads = Active; float reach = Mathf.Max(above, lateral) + 1f; if (roads == null || roads.hardCount == 0 || !float.IsFinite(feet.sqrMagnitude) || BoxSqr(roads.hardBounds, feet) > reach * reach) return false; float best = float.MaxValue;
            for (int k = 0; k < roads.hardCount; k++)
            {
                Segment s = roads.slots[roads.hardened[k]]; if (s.OwnerId <= 0 || s.OwnerId >= ShowOwner || only >= 0 && s.OwnerId != only + 1 || BoxSqr(s.WorldBounds, feet) > reach * reach) continue;
                Vector3 local = Quaternion.Inverse(s.Rotation) * (feet - s.Center); float top = local.y - s.HalfSize.y, side = Mathf.Max(0f, Mathf.Abs(local.x) - s.HalfSize.x); if (top < -.8f || top > above || side > lateral || Mathf.Abs(local.z) > s.HalfSize.z + .4f) continue;
                float score = Mathf.Abs(top) + side + (roads.now - s.Born) * .05f; if (score >= best) continue; best = score; bot = s.OwnerId - 1; forward = s.Rotation * Vector3.forward; centre = s.Center + s.Rotation * new Vector3(0f, s.HalfSize.y, local.z);
            }
            return best < float.MaxValue;
        }
        internal static void ClearShow() { if (Active != null) Active.TurnShow(RoadKind.Plain, Color.gray, Color.gray, 0f); if (Active != null && Active.show != null) Active.show.HasEndpoint = false; }
    }
}
#endif
