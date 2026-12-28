#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.BotMove;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Ashfall.Integration.Playable.Speed.SkyRoads
{
    public sealed partial class SpeedSkyRoads : MonoBehaviour, IR26BotRoads
    {
        public static SpeedSkyRoads Active { get; private set; }

        // F1 (B5): every flier owns a fixed ring of segment slots, so bot trails can no longer push the player's
        // road out of a shared budget. Spacing grows with speed (at most 10 segments a second), so the player's
        // 560 slots hold the full 28 s road, and the 56 s of a WARP road (0.3.0). Each bot keeps its newest 36 segments; a full ring dissolves
        // its oldest segments before their slots are reused.
        internal const int PlayerSlots = 560, BotSlots = 36, BotRings = R26BotRuntime.MaximumBots;
        internal const int SlotCount = PlayerSlots + BotSlots * BotRings + ShowSlots;
        const float Spacing = 1.4f, SecondsPerSegment = .1f, Lifetime = 28f, HardenDelay = .55f, DissolveSeconds = .85f;
        const int RetireAhead = 10;
        /// <summary>What the player's road is made of (0.3.0): HEAT and WARP make it gold, riffs set it burning or live.</summary>
        public enum RoadKind { Plain = 0, Gold = 1, Burning = 2, LiveWire = 3 }
        /// <summary>Kind for the player's new segments outside WARP (riffs write it; reset with the roads).</summary>
        public static RoadKind PlayerKind = RoadKind.Plain;
        /// <summary>Extra lifetime for the player's new segments (riffs).</summary>
        public static float PlayerLifeScale = 1f;
        /// <summary>Extra width for the player's new segments (LONG PLAY).</summary>
        public static float PlayerWidthScale = 1f;
        const float WarpWidth = 1.35f, WarpMaxWidth = 3.6f, HeatWidthStep = .07f;
        const float MinWidth = .40f, MaxWidth = 2.80f, MinAirSpeed = 9f;
        const float Thickness = .10f, FeetOffset = .12f, OwnerClearance = .12f, HeadClearance = .28f;
        // F2 (audit B6): every road, the player's and the bots', is on the foot-probe-only layer: the player's head
        // sweep and body pass through it and only the foot probe stands on it, so a road is ridable from above and
        // never a wall you crash into (it was layer 8, solid from every side). Climbing still grabs roads
        // (TrySampleClimb is layer-free) and the track assist is geometric. Bullets and bot sight lines are stopped by
        // RaycastRoads/LineBlocked instead (item 13, offline); blasts still pass. To make roads solid again, set 8.
        const int SurfaceLayer = Ashfall.Integration.Playable.World.R23PlayableMap.FootProbeOnlyLayer;

        readonly struct HandSpan
        {
            internal readonly Vector3 Offset;
            internal readonly float Width;

            internal HandSpan(Vector3 offset, float width)
            {
                Offset = offset;
                Width = width;
            }

            internal static HandSpan Interpolate(HandSpan a, HandSpan b, float t) =>
                new HandSpan(Vector3.Lerp(a.Offset, b.Offset, t), Mathf.Lerp(a.Width, b.Width, t));
        }

        internal struct Section
        {
            internal Vector3 Center, Right, Normal;
            internal float Width, Distance;
        }

        // One preallocated record per slot; slots are reused, never reallocated.
        internal sealed class Segment
        {
            internal bool Alive;
            internal int OwnerId;
            internal Color PrimaryColor, AccentColor;
            internal int PatternId;
            internal Section Start, Middle, End;
            internal Vector3 Center, HalfSize;
            internal Quaternion Rotation;
            internal Bounds WorldBounds;
            internal float Born, HardenedAt = -1f, Expires, Glow;
            internal int Kind;
            internal SpeedSkyRoadContact Contact;
        }

        sealed class TrailEmitter
        {
            internal int SlotBase, SlotCount, Next;
            internal Section Endpoint;
            internal bool HasEndpoint, Local;
            internal Vector3 PreviousPoint, LastRight, LastDirection;
            internal HandSpan PreviousHands, MiddleHands;
            internal bool HasMiddle;
            internal float Carry;
            internal int LastSeenFrame;
        }

        readonly Segment[] slots = CreateSlots();
        readonly Stack<SpeedSkyRoadContact> pool = new Stack<SpeedSkyRoadContact>(64);
        readonly Dictionary<int, TrailEmitter> emitters = new Dictionary<int, TrailEmitter>(16);
        readonly List<SpeedTrailSample> botSamples = new List<SpeedTrailSample>(32);

        R23VRRig rig;
        GameObject world;
        SpeedSkyRoadMesh ribbon;
        float now;
        int frameCounter;
        int firstSlot;   // F2: lowest alive slot (draw range start; shrinks as trails burn away)
        int usedSlots;   // highest alive slot + 1 (draw range end; 0 when the sky is empty)
        int aliveCount;
        // F2: hardened slots this frame, for the bots' road queries (rebuilt in UpdateSurfaces, no allocation).
        readonly int[] hardened = new int[SlotCount]; int hardCount; Bounds hardBounds;
        // Warp Speed playtest 1 item 13: bounds of the bullet-stopping segments per block of 12 consecutive slots
        // (a ring writes its slots in order, so a block is a short stretch of one trail). Rebuilt in UpdateSurfaces.
        const int BlockSize = 12, BlockCount = (SlotCount + BlockSize - 1) / BlockSize;
        readonly Bounds[] blockBounds = new Bounds[BlockCount];
        readonly bool[] blockLive = new bool[BlockCount];

        static Segment[] CreateSlots()
        {
            var result = new Segment[SlotCount];
            for (int i = 0; i < result.Length; i++) result[i] = new Segment();
            return result;
        }

        public void Initialize(R23VRRig rig)
        {
            if (rig == null) throw new ArgumentNullException(nameof(rig));
            if (this.rig == rig) return;
            ResetRoads();
            this.rig = rig;
            if (isActiveAndEnabled) Active = this;
        }

        void OnEnable()
        {
            SpeedModifierBus.OnMatchReset += ResetRoads;
            if (rig != null) Active = this;
        }

        void OnDisable()
        {
            SpeedModifierBus.OnMatchReset -= ResetRoads;
            if (Active == this) Active = null;
            ResetRoads();
            ribbon?.Dispose();
            ribbon = null;
            if (world != null) DisposeObject(world);
            world = null;
            pool.Clear();
        }

        public void Step(float dt) => Step(dt, null);
        int layKind; float layGlow; // what the road being laid right now is made of (bots and friends)

        public void Step(float dt, R26BotRuntime bots)
        {
            if (!isActiveAndEnabled || rig == null || dt <= 0f || !float.IsFinite(dt)) return;
            now += dt;
            frameCounter++;
            UpdateSurfaces();

            // 1. Player sky roadway trail (EmitterId = 0) — uses team palette + personal pattern/color override
            var playerStyle = SpeedTrailStyles.ResolveLocalPlayer(SpeedModifierBus.LocalTeam);
            Vector3 velocity = rig.MotionVelocity;
            Vector3 point = rig.FeetWorld - Vector3.up * FeetOffset;
            Vector3 left = rig.LeftHandWorld, right = rig.RightHandWorld;
            var hands = new HandSpan(right - left, Vector3.Distance(left, right));
            bool flying = rig.LastFrame.Tracked && !rig.LastFrame.Paused && !rig.GameplayBlocked && !rig.PilotSeated &&
                !rig.Supported && (rig.IsGliding || rig.Jetting || rig.FlightArmsSpread && velocity.sqrMagnitude > MinAirSpeed * MinAirSpeed);
            StepEmitter(0, flying, point, hands, velocity, rig.transform.forward, rig.transform.right, dt, playerStyle);

            // 2. Flying bot sky roadway trails (EmitterId = bot.Index + 1) — team palette + individual bot marker pattern
            // 3. Everybody else in the room (people from the back of the rings; on a guest the host's bots too).
            botSamples.Clear();
            if (bots != null) bots.CollectFlyingTrails(botSamples);
            if (SpeedRoom.Live) SpeedRoomRoads.Collect(botSamples, true);
            {
                for (int i = 0; i < botSamples.Count; i++)
                {
                    var sample = botSamples[i];
                    Vector3 botPoint = sample.Feet - Vector3.up * FeetOffset;
                    var botHands = new HandSpan(sample.RightHand - sample.LeftHand, Vector3.Distance(sample.LeftHand, sample.RightHand));
                    Vector3 fwd = sample.Velocity.sqrMagnitude > 0.01f ? sample.Velocity.normalized : Vector3.forward;
                    Vector3 side = Vector3.Cross(Vector3.up, fwd);
                    if (side.sqrMagnitude < 0.01f) side = Vector3.right;
                    var botStyle = new SpeedTrailStyle(sample.PrimaryColor, sample.AccentColor, sample.PatternId);
                    layKind = sample.Kind; layGlow = sample.Glow;
                    StepEmitter(sample.EmitterId, sample.Flying, botPoint, botHands, sample.Velocity, fwd, side.normalized, dt, botStyle, sample.Stretch > 0f ? sample.Stretch : 1f);
                }
            }

            // Break trails for any bot that stopped flying this tick
            foreach (var kv in emitters)
            {
                if (kv.Key != 0 && kv.Value.LastSeenFrame != frameCounter)
                    kv.Value.HasEndpoint = false;
            }

            // Only slots that changed this frame are uploaded; one renderer, one material, one draw.
            ribbon?.Flush(slots, firstSlot, usedSlots, aliveCount, now, DissolveSeconds);
            // Intentionally silent on harden: no arpeggios or glissandos while flying.
        }

        void StepEmitter(int emitterId, bool flying, Vector3 point, HandSpan hands, Vector3 velocity, Vector3 fallbackFwd, Vector3 fallbackRight, float dt, SpeedTrailStyle style, float stretch = 1f)
        {
            if (!emitters.TryGetValue(emitterId, out var emitter))
            {
                if (!flying) return;
                emitter = new TrailEmitter();
                AssignRing(emitter, emitterId);
                emitters[emitterId] = emitter;
            }
            emitter.LastSeenFrame = frameCounter;

            if (!flying || !float.IsFinite(point.sqrMagnitude) || !float.IsFinite(hands.Width))
            {
                emitter.HasEndpoint = false;
                return;
            }

            Vector3 delta = point - emitter.PreviousPoint;
            float distance = delta.magnitude;
            if (!emitter.HasEndpoint || dt > .25f || distance > Mathf.Max(2f, 2f * velocity.magnitude * dt + .5f) ||
                (distance > .02f && Vector3.Dot(emitter.LastDirection, delta / distance) < -.25f))
            {
                emitter.LastRight = Vector3.zero;
                emitter.LastDirection = velocity.sqrMagnitude > .001f ? velocity.normalized : fallbackFwd;
                emitter.Endpoint = CrossSection(emitter, point, hands, emitter.LastDirection, 0f, fallbackRight);
                emitter.HasEndpoint = true;
                emitter.Carry = 0f;
                emitter.HasMiddle = false;
            }
            else if (distance > .0001f)
            {
                Vector3 direction = delta / distance;
                // Longer segments at speed: at most 10 a second, so the slot ring holds the whole lifetime.
                float speed = velocity.magnitude;
                float halfStep = Mathf.Max(Spacing, float.IsFinite(speed) ? speed * SecondsPerSegment : Spacing) * .5f * stretch;
                float travelled = halfStep - Mathf.Min(emitter.Carry, halfStep);
                while (travelled <= distance)
                {
                    float t = travelled / distance;
                    HandSpan span = HandSpan.Interpolate(emitter.PreviousHands, hands, t);
                    if (!emitter.HasMiddle) emitter.MiddleHands = span;
                    else
                    {
                        Vector3 end = Vector3.Lerp(emitter.PreviousPoint, point, t);
                        Vector3 chord = end - emitter.Endpoint.Center;
                        if (chord.sqrMagnitude > .0001f)
                        {
                            float length = chord.magnitude;
                            Vector3 travel = chord / length;
                            var middle = CrossSection(emitter, (emitter.Endpoint.Center + end) * .5f, emitter.MiddleHands, travel,
                                emitter.Endpoint.Distance + length * .5f, fallbackRight);
                            emitter.LastRight = middle.Right;
                            var next = CrossSection(emitter, end, span, direction, emitter.Endpoint.Distance + length, fallbackRight);
                            AddSegment(emitter, emitterId, emitter.Endpoint, middle, next, travel, length, style);
                            emitter.Endpoint = next;
                            emitter.LastRight = next.Right;
                        }
                    }
                    emitter.HasMiddle = !emitter.HasMiddle;
                    travelled += halfStep;
                }
                emitter.Carry = Mathf.Clamp(halfStep + distance - travelled, 0f, halfStep);
                emitter.LastDirection = direction;
            }
            emitter.PreviousPoint = point;
            emitter.PreviousHands = hands;
        }

        static void AssignRing(TrailEmitter emitter, int emitterId)
        {
            if (emitterId <= 0)
            {
                emitter.SlotBase = 0;
                emitter.SlotCount = PlayerSlots;
                emitter.Local = true;
            }
            else
            {
                emitter.SlotBase = PlayerSlots + ((emitterId - 1) % BotRings) * BotSlots;
                emitter.SlotCount = BotSlots;
            }
            emitter.Next = 0;
        }

        Section CrossSection(TrailEmitter emitter, Vector3 point, HandSpan hands, Vector3 travel, float distance, Vector3 fallbackRight)
        {
            Vector3 right = Vector3.ProjectOnPlane(hands.Offset, travel);
            if (right.sqrMagnitude < .0025f) right = Vector3.ProjectOnPlane(emitter.LastRight, travel);
            if (right.sqrMagnitude < .0025f) right = Vector3.Cross(Vector3.up, travel);
            if (right.sqrMagnitude < .0025f) right = Vector3.ProjectOnPlane(fallbackRight, travel);
            right.Normalize();
            return new Section
            {
                Center = point, Right = right, Normal = Vector3.Cross(travel, right).normalized,
                Width = emitter.Local && SpeedHeat.Live
                    ? Mathf.Clamp(hands.Width * (SpeedHeat.Warping ? WarpWidth : 1f + HeatWidthStep * SpeedHeat.Steps), MinWidth, SpeedHeat.Warping ? WarpMaxWidth : MaxWidth * (1f + HeatWidthStep * SpeedHeat.Steps * .5f)) * Mathf.Clamp(PlayerWidthScale, 1f, 2.2f)
                    : Mathf.Clamp(hands.Width, MinWidth, MaxWidth), Distance = distance
            };
        }

        void AddSegment(TrailEmitter emitter, int ownerId, Section start, Section middle, Section end, Vector3 direction, float length, SpeedTrailStyle style)
        {
            int slot = emitter.SlotBase + emitter.Next;
            emitter.Next = (emitter.Next + 1) % emitter.SlotCount;
            Segment segment = slots[slot];
            if (segment.Alive)
            {
                // Ring wrapped before this segment finished dissolving: reuse its slot.
                DisableContact(segment);
                segment.Alive = false;
                aliveCount--;
            }

            Vector3 center = middle.Center - middle.Normal * (Thickness * .5f);
            var half = new Vector3(middle.Width * .5f, Thickness * .5f, length * .5f + .025f);
            Vector3 extent = Abs(middle.Right) * half.x + Abs(middle.Normal) * half.y + Abs(direction) * half.z;
            segment.Alive = true;
            segment.OwnerId = ownerId;
            segment.PrimaryColor = style.Primary;
            segment.AccentColor = style.Accent;
            segment.PatternId = style.PatternId;
            segment.Start = start;
            segment.Middle = middle;
            segment.End = end;
            segment.Born = now;
            segment.HardenedAt = -1f;
            segment.Expires = now + Lifetime;
            segment.Kind = layKind; segment.Glow = layGlow;
            if (ownerId == 0)
            {
                bool warp = SpeedHeat.Warping || SpeedBootleg.Yours; // the tape turns your road gold
                segment.Kind = (int)(warp && PlayerKind == RoadKind.Plain ? RoadKind.Gold : PlayerKind);
                segment.Glow = warp ? 1f : SpeedHeat.Shown01 * .85f;
                segment.Expires = now + Mathf.Min(Lifetime * Mathf.Max(2f, PlayerLifeScale), Lifetime * PlayerLifeScale * (warp ? 2f : 1f));
            }
            segment.Center = center;
            segment.HalfSize = half;
            segment.Rotation = Quaternion.LookRotation(direction, middle.Normal);
            segment.WorldBounds = new Bounds(center, extent * 2f);
            segment.Contact = null;
            aliveCount++;
            if (aliveCount == 1) { firstSlot = slot; usedSlots = slot + 1; }
            else { if (slot < firstSlot) firstSlot = slot; if (slot + 1 > usedSlots) usedSlots = slot + 1; }
            IncludeInBlock(slot, segment.WorldBounds);   // item 13: stops bullets from its first frame
            Ribbon().MarkSegment(slot);

            // Start dissolving the segment whose slot this ring reuses RetireAhead writes from now.
            int retire = emitter.SlotBase + (emitter.Next + RetireAhead - 1) % emitter.SlotCount;
            Segment old = slots[retire];
            if (retire != slot && old.Alive && old.Expires > now + DissolveSeconds)
            {
                old.Expires = now + DissolveSeconds;
                Ribbon().MarkTiming(retire);
            }
        }

        void UpdateSurfaces()
        {
            hardCount = 0;
            Array.Clear(blockLive, 0, BlockCount);
            if (aliveCount == 0) { firstSlot = usedSlots = 0; return; }
            Bounds ownerBounds = OwnerBounds();
            ownerBounds.Expand(OwnerClearance * 2f);
            Vector3 head = rig.Head != null ? rig.Head.transform.position : rig.FeetWorld + Vector3.up * 1.65f;
            bool sync = false;
            int lo = int.MaxValue, hi = 0;
            for (int i = firstSlot; i < usedSlots; i++)
            {
                Segment segment = slots[i];
                if (!segment.Alive) continue;
                if (now >= segment.Expires)
                {
                    Expire(i);
                    continue;
                }
                if (i < lo) lo = i;
                hi = i + 1;

                if (now >= segment.Expires - DissolveSeconds)
                    DisableContact(segment);
                else
                {
                    IncludeInBlock(i, segment.WorldBounds);   // item 13: every non-dissolving segment stops bullets
                    if (segment.Contact == null && segment.HardenedAt < 0f && now >= segment.Born + HardenDelay &&
                        !segment.WorldBounds.Intersects(ownerBounds) &&
                        BoxDistanceSquared(segment, head) > HeadClearance * HeadClearance)
                    {
                        var contact = pool.Count > 0 ? pool.Pop() : NewContact();
                        contact.Harden(segment.Center, segment.Rotation, segment.HalfSize);
                        segment.Contact = contact;
                        segment.HardenedAt = now;
                        ribbon?.MarkTiming(i);
                        sync = true;
                    }
                }
                if (segment.Contact != null)
                {
                    if (hardCount == 0) hardBounds = segment.WorldBounds; else hardBounds.Encapsulate(segment.WorldBounds);
                    hardened[hardCount++] = i;
                }
            }
            // F2: the alive span (and so the mesh draw range) shrinks as trails burn away.
            if (hi == 0) firstSlot = usedSlots = 0;
            else { firstSlot = lo; usedSlots = hi; }
            // One transform sync a frame, however many segments hardened.
            if (sync) Physics.SyncTransforms();
        }

        Bounds OwnerBounds()
        {
            CharacterController body = rig.Body;
            if (body == null || !body.enabled)
                return new Bounds(rig.FeetWorld + Vector3.up * .9f, new Vector3(.6f, 1.8f, .6f));

            Vector3 scale = Abs(body.transform.lossyScale);
            float radius = body.radius * Mathf.Max(scale.x, scale.z);
            float stem = Mathf.Max(0f, body.height * scale.y * .5f - radius);
            Vector3 extent = Vector3.one * radius + Abs(body.transform.up) * stem;
            return new Bounds(body.transform.TransformPoint(body.center), extent * 2f);
        }

        public bool TrySampleClimb(Vector3 handWorld, float radius, out RaycastHit hit, out Collider col)
        {
            hit = default;
            col = null;
            if (!(radius > 0f)) return false;
            float best = radius * radius;
            for (int i = firstSlot; i < usedSlots; i++)
            {
                Segment segment = slots[i];
                if (!segment.Alive || segment.Contact == null || segment.WorldBounds.SqrDistance(handWorld) > best) continue;
                BoxCollider box = segment.Contact.Box;
                if (!box.enabled) continue;
                Vector3 nearest = box.ClosestPoint(handWorld);
                float distance = (handWorld - nearest).sqrMagnitude;
                if (distance > best || !RayFromOutside(segment, box, handWorld, nearest, out var sample)) continue;
                best = distance;
                hit = sample;
                col = box;
            }
            return col != null;
        }

        /// <summary>
        /// Hardened sky-road segment the feet are standing/running on: within 0..1.35 m above its top
        /// surface and halfWidth + 0.35 m of its centerline. Forward/right follow the travel direction.
        /// </summary>
        public bool TryQueryTrackBelow(Vector3 feetWorld, Vector3 velocity, out Vector3 trackForward, out Vector3 trackCenter, out Vector3 trackRight, out float trackHalfWidth)
        {
            trackForward = trackCenter = trackRight = Vector3.zero;
            trackHalfWidth = 0f;
            if (aliveCount == 0 || !float.IsFinite(feetWorld.sqrMagnitude) || !float.IsFinite(velocity.sqrMagnitude)) return false;
            Segment best = null; Vector3 bestLocal = Vector3.zero; float bestScore = float.MaxValue;
            for (int i = firstSlot; i < usedSlots; i++)
            {
                Segment segment = slots[i];
                if (!segment.Alive || segment.Contact == null || segment.Contact.Box == null || !segment.Contact.Box.enabled) continue;
                if (segment.WorldBounds.SqrDistance(feetWorld) > TrackQueryReach * TrackQueryReach) continue;
                Vector3 local = Quaternion.Inverse(segment.Rotation) * (feetWorld - segment.Center);
                float above = local.y - segment.HalfSize.y;
                if (above < -TrackSurfaceSlop || above > TrackQueryHeight) continue;
                if (Mathf.Abs(local.z) > segment.HalfSize.z + TrackSurfaceSlop) continue;
                float lateral = Mathf.Abs(local.x);
                if (lateral > segment.HalfSize.x + TrackEdgeMargin) continue;
                float score = Mathf.Max(0f, above) + lateral * .25f;
                if (score >= bestScore) continue;
                best = segment; bestLocal = local; bestScore = score;
            }
            if (best == null) return false;
            Vector3 direction = best.Rotation * Vector3.forward, right = best.Rotation * Vector3.right, normal = best.Rotation * Vector3.up;
            float sign = Vector3.Dot(velocity, direction) >= 0f ? 1f : -1f;
            trackForward = direction * sign;
            trackRight = right * sign;
            trackCenter = best.Center + normal * best.HalfSize.y + direction * bestLocal.z;
            trackHalfWidth = best.HalfSize.x;
            return true;
        }
        const float TrackQueryHeight = 1.35f, TrackEdgeMargin = .35f, TrackSurfaceSlop = .08f, TrackQueryReach = 1.6f;

        // ---- F2: IR26BotRoads, the roads as the bots see them (hardened, standable segments only) ----
        public bool Deck(R26Vec feet, float above, float below, out R26BotDeck deck)
        {
            deck = default;
            if (hardCount == 0) return false;
            var f = new Vector3(feet.X, feet.Y, feet.Z); float reach = (below + 1f) * (below + 1f);
            if (BoxSqr(hardBounds, f) > reach) return false;
            float best = float.MaxValue;
            for (int k = 0; k < hardCount; k++)
            {
                Segment segment = slots[hardened[k]];
                if (segment.Contact == null || BoxSqr(segment.WorldBounds, f) > reach) continue;
                Vector3 local = Quaternion.Inverse(segment.Rotation) * (f - segment.Center);
                float top = local.y - segment.HalfSize.y;
                if (top < -below || top > above || Mathf.Abs(local.z) > segment.HalfSize.z + .05f || Mathf.Abs(local.x) > segment.HalfSize.x + .15f) continue;
                Vector3 normal = segment.Rotation * Vector3.up;
                if (normal.y < R26BotBody.FloorNormal || Mathf.Abs(top) >= best) continue;
                best = Mathf.Abs(top);
                deck = new R26BotDeck
                {
                    Point = new R26Vec(feet.X, feet.Y - top / normal.y, feet.Z), Forward = Bot(segment.Rotation * Vector3.forward),
                    Right = Bot(segment.Rotation * Vector3.right), Normal = Bot(normal), HalfWidth = segment.HalfSize.x, Offset = local.x
                };
            }
            return best < float.MaxValue;
        }

        public bool Nearest(R26Vec from, R26Vec dir, float range, float minAlign, out R26BotDeck deck)
        {
            deck = default;
            if (hardCount == 0 || !(range > 0f)) return false;
            var f = new Vector3(from.X, from.Y, from.Z); float best = range * range; bool found = false;
            if (BoxSqr(hardBounds, f) > best) return false;
            for (int k = 0; k < hardCount; k++)
            {
                Segment segment = slots[hardened[k]];
                if (segment.Contact == null || BoxSqr(segment.WorldBounds, f) > best) continue;
                Vector3 forward = segment.Rotation * Vector3.forward, normal = segment.Rotation * Vector3.up;
                if (normal.y < R26BotBody.FloorNormal) continue;
                var flat = new Vector2(forward.x, forward.z); float flatLength = flat.magnitude;
                if (flatLength < .01f || Mathf.Abs((flat.x * dir.X + flat.y * dir.Z) / flatLength) < minAlign) continue;
                Vector3 top = segment.Center + normal * segment.HalfSize.y;
                Vector3 point = top + forward * Mathf.Clamp(Vector3.Dot(f - top, forward), -segment.HalfSize.z, segment.HalfSize.z);
                float distance = (point - f).sqrMagnitude;
                if (distance >= best) continue;
                best = distance; found = true;
                deck = new R26BotDeck { Point = Bot(point), Forward = Bot(forward), Right = Bot(segment.Rotation * Vector3.right), Normal = Bot(normal), HalfWidth = segment.HalfSize.x };
            }
            return found;
        }

        // ---- Warp Speed playtest 1 item 13: trails are bulletproof ----
        // Every visible segment (alive and not yet dissolving: fresh or hardened, the player's or a bot's) stops
        // bullets and bot sight lines from any side. Bodies still pass through from the side and below, because the
        // colliders stay on the foot-probe-only layer 22: this is a managed ray test against the segments' oriented
        // boxes behind per-block bounds, so it needs no physics layer change and allocates nothing.
        // Offline only. Sky roads are not networked: in a LAN match the host's authoritative hit traces cannot see a
        // guest's road and a guest never sees anyone else's, so roads stay see-through there and every peer agrees on
        // every hit (the loop sets Networked whenever a LAN lobby is hosting or joined).
        public bool Networked { get; set; }

        /// <summary>Nearest bullet-stopping road along a ray (unit direction) closer than maxDistance.</summary>
        public static bool RaycastRoads(Vector3 origin, Vector3 direction, float maxDistance, out float distance, out Vector3 normal)
        {
            distance = 0f; normal = Vector3.up;
            var roads = Active;
            if (roads == null || roads.Networked || roads.aliveCount == 0 || !(maxDistance > 0f) || float.IsInfinity(maxDistance) ||
                !float.IsFinite(origin.sqrMagnitude) || !float.IsFinite(direction.sqrMagnitude) || direction.sqrMagnitude < .5f) return false;
            return roads.Raycast(origin, direction, maxDistance, false, out distance, out normal, out _);
        }

        /// <summary>True when a bullet-stopping road crosses the segment from..to (bot sight and firing lanes).</summary>
        public static bool LineBlocked(Vector3 from, Vector3 to)
        {
            Vector3 delta = to - from; float length = delta.magnitude;
            return length > .001f && RaycastRoads(from, delta / length, length, out _, out _);
        }

        /// <summary>True when a road runs under these feet (0.3.0 HEAT): standing on one or flying just over it. Your own
        /// road only counts once it is a couple of seconds old, or every flight would count as riding.</summary>
        public static bool RoadNear(Vector3 feet, float above, float lateral)
        {
            var roads = Active;
            if (roads == null || roads.hardCount == 0 || !float.IsFinite(feet.sqrMagnitude)) return false;
            float reach = Mathf.Max(above, lateral);
            if (BoxSqr(roads.hardBounds, feet) > reach * reach) return false;
            for (int k = 0; k < roads.hardCount; k++)
            {
                Segment segment = roads.slots[roads.hardened[k]];
                if (segment.OwnerId == 0 && roads.now - segment.Born < 2f || BoxSqr(segment.WorldBounds, feet) > reach * reach) continue;
                Vector3 local = Quaternion.Inverse(segment.Rotation) * (feet - segment.Center);
                float top = local.y - segment.HalfSize.y;
                if (top > -.3f && top < above && Mathf.Abs(local.x) < segment.HalfSize.x + lateral * .4f && Mathf.Abs(local.z) < segment.HalfSize.z + .1f) return true;
            }
            return false;
        }

        /// <summary>The player's hardened, not dissolving road under this point: its kind (see <see cref="RoadKind"/>), else -1.
        /// The road riffs ask this for bots.</summary>
        public static int PlayerRoadUnder(Vector3 feet, float above, out Vector3 forward)
        {
            forward = Vector3.forward;
            var roads = Active;
            if (roads == null || roads.hardCount == 0 || BoxSqr(roads.hardBounds, feet) > above * above) return -1;
            for (int k = 0; k < roads.hardCount; k++)
            {
                Segment segment = roads.slots[roads.hardened[k]];
                if (segment.OwnerId != 0 || BoxSqr(segment.WorldBounds, feet) > above * above) continue;
                Vector3 local = Quaternion.Inverse(segment.Rotation) * (feet - segment.Center);
                float top = local.y - segment.HalfSize.y;
                if (top < -.4f || top > above || Mathf.Abs(local.x) > segment.HalfSize.x + .3f || Mathf.Abs(local.z) > segment.HalfSize.z + .1f) continue;
                forward = segment.Rotation * Vector3.forward;
                return segment.Kind;
            }
            return -1;
        }

        // ---- the player's road as a thing to use (LIVE WIRE, LIT FUSE, MAINS HUM). Slots are the ring's own numbers.
        internal static int PlayerSlotMax { get { return PlayerSlots; } }
        /// <summary>One piece of the player's road: false when it is gone or already dissolving.</summary>
        internal static bool PlayerPiece(int slot, out Vector3 centre, out Vector3 up)
        {
            centre = Vector3.zero; up = Vector3.up; var roads = Active;
            if (roads == null || slot < 0 || slot >= PlayerSlots) return false;
            Segment s = roads.slots[slot];
            if (!s.Alive || s.OwnerId != 0 || roads.now >= s.Expires - DissolveSeconds) return false;
            centre = s.Center; up = s.Rotation * Vector3.up; return true;
        }
        /// <summary>The nearest piece of the player's road to a point, or -1.</summary>
        internal static int PlayerPieceNear(Vector3 point, float within)
        {
            var roads = Active; int best = -1; float near = within * within;
            if (roads == null) return -1;
            for (int i = roads.firstSlot; i < Mathf.Min(roads.usedSlots, PlayerSlots); i++)
            {
                Segment s = roads.slots[i];
                if (!s.Alive || s.OwnerId != 0 || roads.now >= s.Expires - DissolveSeconds) continue;
                float d = BoxSqr(s.WorldBounds, point); if (d > near) continue;
                near = d; best = i; if (d <= 0f && (s.Center - point).sqrMagnitude < 1f) break;
            }
            return best;
        }
        /// <summary>Takes a piece of the player's road away: it dissolves now.</summary>
        internal static void BurnPiece(int slot)
        {
            Vector3 c, u; if (PlayerPiece(slot, out c, out u)) Active.slots[slot].Expires = Active.now + DissolveSeconds;
        }

        internal bool TryRaycastBuildSurface(Vector3 origin, Vector3 direction, float maxDistance, out Vector3 surface, out float distance)
        {
            // Building uses the local player's own road, including in a LAN host's world.
            return Raycast(origin, direction, maxDistance, true, out distance, out _, out surface);
        }

        bool Raycast(Vector3 origin, Vector3 direction, float maxDistance, bool localRoadOnly,
            out float distance, out Vector3 normal, out Vector3 surface)
        {
            distance = maxDistance; normal = Vector3.up; surface = Vector3.zero;
            if (aliveCount == 0) return false;
            bool found = false;
            int lastSlot = localRoadOnly ? Mathf.Min(usedSlots, PlayerSlots) : usedSlots;
            int b0 = firstSlot / BlockSize, b1 = Mathf.Min(BlockCount, (lastSlot + BlockSize - 1) / BlockSize);
            for (int b = b0; b < b1; b++)
            {
                if (!blockLive[b] || !RayHitsBounds(origin, direction, blockBounds[b], distance)) continue;
                int s0 = Mathf.Max(b * BlockSize, firstSlot), s1 = Mathf.Min(b * BlockSize + BlockSize, lastSlot);
                for (int i = s0; i < s1; i++)
                {
                    Segment segment = slots[i];
                    if (!segment.Alive || now >= segment.Expires - DissolveSeconds || !RayHitsBounds(origin, direction, segment.WorldBounds, distance)) continue;
                    Quaternion inverse = Quaternion.Inverse(segment.Rotation);
                    if (!RayEntersBox(inverse * (origin - segment.Center), inverse * direction, segment.HalfSize, distance, out float enter, out Vector3 face)) continue;
                    distance = enter; normal = segment.Rotation * face; found = true;
                    if (localRoadOnly)
                    {
                        Vector3 hit = origin + direction * enter;
                        Vector3 up = segment.Rotation * Vector3.up;
                        surface = hit + up * (segment.HalfSize.y - Vector3.Dot(hit - segment.Center, up));
                    }
                }
            }
            return found;
        }

        void IncludeInBlock(int slot, Bounds bounds)
        {
            int b = slot / BlockSize;
            if (blockLive[b]) blockBounds[b].Encapsulate(bounds);
            else { blockBounds[b] = bounds; blockLive[b] = true; }
        }

        // Slab test, managed (Bounds.IntersectRay is a native call; bullets and bots ask many times a frame).
        static bool RayHitsBounds(Vector3 o, Vector3 d, Bounds b, float maxDistance)
        {
            Vector3 c = b.center, e = b.extents;
            float t0 = 0f, t1 = maxDistance;
            if (!Slab(o.x - c.x, d.x, e.x, ref t0, ref t1)) return false;
            if (!Slab(o.y - c.y, d.y, e.y, ref t0, ref t1)) return false;
            return Slab(o.z - c.z, d.z, e.z, ref t0, ref t1);
        }

        static bool Slab(float o, float d, float half, ref float t0, ref float t1)
        {
            if (Mathf.Abs(d) < 1e-8f) return o >= -half && o <= half;
            float inv = 1f / d, a = (-half - o) * inv, b = (half - o) * inv;
            if (a > b) { float swap = a; a = b; b = swap; }
            if (a > t0) t0 = a;
            if (b < t1) t1 = b;
            return t0 <= t1;
        }

        // Ray against a centred box in its own frame. Only an entry from outside counts (a muzzle inside the 10 cm
        // deck does not stop its own bullet); face is the entered face's outward normal.
        static bool RayEntersBox(Vector3 o, Vector3 d, Vector3 half, float maxDistance, out float enter, out Vector3 face)
        {
            enter = float.NegativeInfinity; face = Vector3.up; float exit = maxDistance;
            for (int axis = 0; axis < 3; axis++)
            {
                float oa = o[axis], da = d[axis], ha = half[axis];
                if (Mathf.Abs(da) < 1e-8f) { if (oa < -ha || oa > ha) return false; continue; }
                float inv = 1f / da, a = (-ha - oa) * inv, b = (ha - oa) * inv, side = -1f;
                if (a > b) { float swap = a; a = b; b = swap; side = 1f; }
                if (a > enter) { enter = a; face = Vector3.zero; face[axis] = side; }
                if (b < exit) exit = b;
                if (enter > exit) return false;
            }
            return enter >= 0f && enter <= maxDistance;
        }

        static R26Vec Bot(Vector3 v) => new R26Vec(v.x, v.y, v.z);
        // Point-to-box squared distance in managed code (Bounds.SqrDistance is a native call; bots ask many times a frame).
        static float BoxSqr(Bounds b, Vector3 p)
        {
            Vector3 c = b.center, e = b.extents;
            float x = Mathf.Max(0f, Mathf.Abs(p.x - c.x) - e.x), y = Mathf.Max(0f, Mathf.Abs(p.y - c.y) - e.y), z = Mathf.Max(0f, Mathf.Abs(p.z - c.z) - e.z);
            return x * x + y * y + z * z;
        }

        static bool RayFromOutside(Segment segment, BoxCollider box, Vector3 hand, Vector3 nearest, out RaycastHit hit)
        {
            Vector3 away = hand - nearest;
            if (away.sqrMagnitude > .000001f)
                return box.Raycast(new Ray(hand + away.normalized * .02f, -away.normalized), out hit, away.magnitude + .04f);

            Vector3 local = Quaternion.Inverse(segment.Rotation) * (hand - segment.Center);
            Vector3 margin = segment.HalfSize - Abs(local);
            int axis = margin.x < margin.y ? 0 : 1;
            if (margin.z < margin[axis]) axis = 2;
            Vector3 outward = Vector3.zero;
            outward[axis] = local[axis] < 0f ? -1f : 1f;
            outward = segment.Rotation * outward;
            return box.Raycast(new Ray(hand + outward * (Mathf.Max(0f, margin[axis]) + .02f), -outward), out hit, .04f);
        }

        static float BoxDistanceSquared(Segment segment, Vector3 point)
        {
            Vector3 local = Quaternion.Inverse(segment.Rotation) * (point - segment.Center);
            return Vector3.Max(Vector3.zero, Abs(local) - segment.HalfSize).sqrMagnitude;
        }

        static Vector3 Abs(Vector3 v) => new Vector3(Mathf.Abs(v.x), Mathf.Abs(v.y), Mathf.Abs(v.z));

        GameObject World()
        {
            if (world != null) return world;
            world = new GameObject("SPEED sky roads");
            if (world.scene != gameObject.scene) SceneManager.MoveGameObjectToScene(world, gameObject.scene);
            return world;
        }

        SpeedSkyRoadMesh Ribbon() => ribbon ??= new SpeedSkyRoadMesh(World(), SlotCount);

        SpeedSkyRoadContact NewContact()
        {
            var node = new GameObject("Sky road surface") { layer = SurfaceLayer };
            node.transform.SetParent(World().transform, false);
            var contact = node.AddComponent<SpeedSkyRoadContact>();
            contact.Initialize();
            return contact;
        }

        void DisableContact(Segment segment)
        {
            if (segment.Contact == null) return;
            segment.Contact.Recycle();
            pool.Push(segment.Contact);
            segment.Contact = null;
        }

        void Expire(int slot)
        {
            Segment segment = slots[slot];
            DisableContact(segment);
            segment.Alive = false;
            aliveCount--;
            ribbon?.MarkCleared(slot);
        }

        public void ResetRoads()
        {
            for (int i = 0; i < usedSlots; i++)
            {
                Segment segment = slots[i];
                DisableContact(segment);
                if (!segment.Alive) continue;
                segment.Alive = false;
                ribbon?.MarkCleared(i);
            }
            aliveCount = 0; hardCount = 0;
            firstSlot = usedSlots = 0;
            Array.Clear(blockLive, 0, BlockCount);
            emitters.Clear(); show = null;
            now = 0f; PlayerKind = RoadKind.Plain; PlayerLifeScale = PlayerWidthScale = 1f;
            ribbon?.Flush(slots, firstSlot, usedSlots, aliveCount, now, DissolveSeconds);
        }

        internal static void DisposeObject(UnityEngine.Object obj)
        {
            if (Application.isPlaying) Destroy(obj);
            else DestroyImmediate(obj);
        }
    }
}
#endif
