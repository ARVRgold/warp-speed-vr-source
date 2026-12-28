#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.BotMove;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// SPEED punk delta-wing hang-gliders: one over the local player while gliding (above and slightly
    /// behind the head, pitched and banked with the flight so it frames the upper view without covering
    /// forward sights) and a pooled one over every flying bot. Procedural, unlit, vertex-coloured meshes
    /// on <see cref="SpeedGlowMaterials"/> (Single-Pass Instanced stereo safe). No colliders, no text.
    /// The local wing turns see-through while the player looks up at it.
    /// </summary>
    public sealed partial class SpeedGliderVisuals : MonoBehaviour
    {
        // Placement (metres / degrees / seconds).
        public const float HeadLift = .48f, HeadBack = .15f, BotHeadHeight = 1.7f;
        public const float DeploySeconds = .18f, FoldSeconds = .25f;
        public const float LocalScale = .85f, BotScale = 1f;
        const float MaxVisualPitch = 28f, MaxBotPitch = 35f, BankFollow = .75f, AngleSharpness = 9f;
        const int BotBudget = 24;
        // Look-through: the local wing fades as the head pitches up toward it (2026-12-09 playtest: "gets in your way").
        // Opaque below FadeStartDeg of look-up, LookThroughAlpha by FadeFullDeg; FadeSharpness smooths the change.
        const float FadeStartDeg = 8f, FadeFullDeg = 35f, LookThroughAlpha = .16f, FadeSharpness = 10f;

        public bool Visible = true;
        public int ActiveBotGliders { get; private set; }
        public bool LocalDeployed => local != null && local.Deploy > .01f;
        /// <summary>Degrees left of your own spin out in a race (0.5.6): the wing rolls around you, your view does not.</summary>
        internal float LocalSpin;

        sealed class Glider
        {
            internal GameObject Root;
            internal Transform Transform;
            internal MeshRenderer Body, Glow;
            internal float Deploy, Pitch, Bank, Yaw, Speed, Spin;
            internal bool Seen, Initialized;
            internal Vector3 Anchor;
            /// <summary>Which glider this is; Baked is null for DELTA (the two procedural meshes).</summary>
            internal string Kind = "delta";
            internal SpeedGliderRig Baked;
            internal int Stickers; internal string StickersOn; internal List<MeshRenderer> Slapped;
        }

        R23VRRig rig;
        Mesh bodyMesh, glowMesh;
        Material bodyMaterial, glowMaterial, localBodyFade, localGlowFade;
        float localAlpha = 1f;
        GameObject world;
        Glider local;
        readonly Dictionary<int, Glider> botGliders = new Dictionary<int, Glider>(16);
        readonly List<Glider> pool = new List<Glider>(8);
        readonly List<SpeedTrailSample> samples = new List<SpeedTrailSample>(32);
        readonly List<int> released = new List<int>(16);
        bool subscribed;

        public void Initialize(R23VRRig rig)
        {
            this.rig = rig;
            if (bodyMesh == null) BuildMeshes(out bodyMesh, out glowMesh);
            bodyMaterial = SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Opaque, false);
            glowMaterial = SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive, false, .3f, 5f);
            if (local == null) local = NewGlider("SPEED glider (local)");
            // The local wing owns faded copies (bots keep the shared opaque materials).
            if (localBodyFade == null) localBodyFade = new Material(SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Transparent, false)) { name = "SPEED glider look-through" };
            if (localGlowFade == null) localGlowFade = new Material(glowMaterial) { name = "SPEED glider neon look-through" };
            if (!subscribed) { Application.onBeforeRender += PlaceLocalLate; subscribed = true; }
        }

        void OnDestroy()
        {
            if (subscribed) { Application.onBeforeRender -= PlaceLocalLate; subscribed = false; }
            if (world != null) Dispose(world);
            world = null;
            local = null;
            botGliders.Clear();
            pool.Clear();
            if (localBodyFade != null) Dispose(localBodyFade);
            if (localGlowFade != null) Dispose(localGlowFade);
            localBodyFade = localGlowFade = null;
            if (bodyMesh != null) Dispose(bodyMesh);
            if (glowMesh != null) Dispose(glowMesh);
            bodyMesh = glowMesh = null;
        }

        /// <summary>Fold everything away immediately (map load, match reset).</summary>
        public void ResetGliders()
        {
            if (local != null) { local.Deploy = 0f; local.Initialized = false; Show(local, false); }
            LocalSpin = 0f; foreach (var pair in botGliders) Release(pair.Value);
            botGliders.Clear();
            ActiveBotGliders = 0;
            botKinds.Clear();
        }

        public void Step(float dt, R26BotRuntime bots)
        {
            if (rig == null || local == null || !float.IsFinite(dt) || dt < 0f) return;
            dt = Mathf.Min(dt, .1f);
            if (!Visible) { ResetGliders(); return; }
            StepLocal(dt);
            StepBots(dt, bots);
        }

        // ------------------------------------------------------------------ local player

        bool wasLocalGliding;
        readonly Dictionary<int, string> botKinds = new Dictionary<int, string>(16);

        // Every third bot flies something you may not have yet; the rest keep the DELTA.
        string BotKind(int emitter)
        {
            if (botKinds.TryGetValue(emitter, out string kind)) return kind;
            int n = botKinds.Count;
            kind = n % 3 == 1 ? SpeedGliders.All[1 + (n / 3 + emitter) % (SpeedGliders.All.Length - 1)].Id : "delta";
            botKinds[emitter] = kind;
            return kind;
        }

        static void Wear(Glider glider, string kind)
        {
            if (glider.Kind == kind) return;
            glider.Kind = kind;
            if (glider.Baked != null) { glider.Baked.Dispose(); glider.Baked = null; }
            if (kind != "delta" && SpeedGliderModels.TryCreate(kind, glider.Transform, null, out var baked)) glider.Baked = baked;
            glider.Body.enabled = glider.Glow.enabled = glider.Baked == null;
        }

        // The stickers of the rivals you have beaten one on one (yours, or on a friend's card).
        static void Stick(Glider glider, int mask)
        {
            if (glider.Stickers == mask && (mask == 0 || glider.StickersOn == glider.Kind)) return;
            if (glider.Slapped != null) foreach (var r in glider.Slapped) if (r != null) Dispose(r.gameObject);
            glider.Stickers = mask; glider.StickersOn = glider.Kind; glider.Slapped = null; if (mask == 0) return;
            Transform right = glider.Baked != null ? glider.Baked.Wing(1) : glider.Body.transform, left = glider.Baked != null ? glider.Baked.Wing(-1) : glider.Body.transform;
            glider.Slapped = SpeedGliderStickers.Dress(glider.Kind, mask, right, left);
            if (glider.Baked == null) foreach (var r in glider.Slapped) Settle(r.transform, r.transform.localPosition.x);
            Fade(glider, 1f);
        }
        // The DELTA's sail billows: lay the sticker on the cloth itself.
        static void Settle(Transform t, float side)
        {
            Vector3 p = t.localPosition; bool top = (t.localRotation * Vector3.back).y > 0f; float x = Mathf.Abs(p.x) / TipRight.x, lead = Mathf.Lerp(Nose.z, TipRight.z, x), trail = Mathf.Lerp(Tail.z, TipRight.z, x);
            float s = Mathf.Clamp01((lead - p.z) / Mathf.Max(.01f, lead - trail)); int half = side < 0f ? -1 : 1; const float d = .05f;
            Vector3 at = Sail(half, x, s), dx = Sail(half, x + d, s) - Sail(half, x - d, s), dz = Sail(half, x, s - d) - Sail(half, x, s + d), n = Vector3.Cross(dz, dx).normalized; if (n.y < 0f) n = -n; if (!top) n = -n;
            Quaternion spin = Quaternion.Inverse(Quaternion.LookRotation(-(top ? Vector3.up : Vector3.down), Vector3.forward)) * t.localRotation; t.localPosition = at + n * .020f; t.localRotation = Quaternion.LookRotation(-n, Vector3.forward) * spin;
        }
        static readonly int FadeId = Shader.PropertyToID("_Fade"); static MaterialPropertyBlock fadeBlock;
        static void Fade(Glider glider, float alpha)
        {
            if (glider.Slapped == null) return; if (fadeBlock == null) fadeBlock = new MaterialPropertyBlock(); fadeBlock.SetFloat(FadeId, alpha);
            foreach (var r in glider.Slapped) if (r != null) r.SetPropertyBlock(fadeBlock);
        }

        void StepLocal(float dt)
        {
            bool gliding = SpeedModifierBus.IsGliding && rig.IsGliding && !rig.Supported && rig.Head != null &&
                !rig.GameplayBlocked && !rig.Paused;
            if (gliding != wasLocalGliding && rig.Head != null)
            {
                SpeedModifierBus.RaiseSfx(gliding ? "glider_open" : "glider_fold", rig.Head.transform.position, gliding ? 0.58f : 0.42f);
                wasLocalGliding = gliding;
            }
            local.Deploy = Advance(local.Deploy, gliding, dt);
            if (local.Deploy <= .001f) { local.Initialized = false; Show(local, false); return; }

            Vector3 velocity = rig.MotionVelocity; local.Speed = velocity.magnitude;
            Vector3 flat = new Vector3(velocity.x, 0f, velocity.z);
            Vector3 heading = flat.sqrMagnitude > 4f ? flat : Vector3.ProjectOnPlane(rig.Head.transform.forward, Vector3.up);
            if (heading.sqrMagnitude < .0001f) heading = Vector3.ProjectOnPlane(rig.transform.forward, Vector3.up);
            float yaw = Mathf.Atan2(heading.x, heading.z) * Mathf.Rad2Deg;
            float pitch = Mathf.Clamp(SpeedModifierBus.PitchAngleDeg, -MaxVisualPitch, MaxVisualPitch);
            float bank = Mathf.Clamp(SpeedModifierBus.FlightBankDeg, -50f, 50f) * BankFollow;
            SmoothAngles(local, yaw, pitch, bank, dt);
            Wear(local, SpeedGliders.Current.Id); Stick(local, SpeedGliderStickers.Mine);
            FadeLocal(dt);
            Show(local, true);
            PlaceLocal();
        }

        void FadeLocal(float dt)
        {
            float lookUp = Mathf.Asin(Mathf.Clamp(rig.Head.transform.forward.y, -1f, 1f)) * Mathf.Rad2Deg;
            float target = Mathf.Lerp(1f, LookThroughAlpha, Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(FadeStartDeg, FadeFullDeg, lookUp)));
            localAlpha = local.Initialized ? Mathf.Lerp(localAlpha, target, 1f - Mathf.Exp(-FadeSharpness * dt)) : target;
            Fade(local, Mathf.Lerp(.35f, 1f, localAlpha));
            if (local.Baked != null)
            {
                local.Baked.Fade(localAlpha);
                local.Baked.Glow(SpeedHeat.Live ? SpeedHeat.Shown01 : 0f, SpeedHeat.Warping);
                return;
            }
            bool fading = localAlpha < .985f && localBodyFade != null && localGlowFade != null;
            Material body = fading ? localBodyFade : bodyMaterial, glow = fading ? localGlowFade : glowMaterial;
            if (fading)
            {
                localBodyFade.color = new Color(1f, 1f, 1f, localAlpha);
                localGlowFade.color = new Color(1f, 1f, 1f, localAlpha);
            }
            if (local.Body != null && local.Body.sharedMaterial != body) local.Body.sharedMaterial = body;
            if (local.Glow != null && local.Glow.sharedMaterial != glow) local.Glow.sharedMaterial = glow;
        }

        void PlaceLocalLate()
        {
            if (local != null && local.Root != null && local.Root.activeSelf && rig != null && rig.Head != null) PlaceLocal();
        }

        void PlaceLocal()
        {
            Quaternion yawOnly = Quaternion.Euler(0f, local.Yaw, 0f);
            Vector3 forward = yawOnly * Vector3.forward;
            Vector3 anchor = rig.Head.transform.position + Vector3.up * HeadLift - forward * HeadBack;
            local.Spin = LocalSpin; if (LocalSpin != 0f) anchor = Around(anchor, rig.Head.transform.position - Vector3.up * .1f, local);
            Pose(local, anchor, LocalScale);
        }

        // ------------------------------------------------------------------ bots

        void StepBots(float dt, R26BotRuntime bots)
        {
            foreach (var pair in botGliders) pair.Value.Seen = false;
            samples.Clear();
            if (bots != null) bots.CollectFlyingTrails(samples);
            if (SpeedRoom.Live) SpeedRoomRoads.Collect(samples);
            {
                for (int i = 0; i < samples.Count; i++)
                {
                    var sample = samples[i];
                    if (!sample.Flying || sample.NoWing || !float.IsFinite(sample.Feet.sqrMagnitude) || !float.IsFinite(sample.Velocity.sqrMagnitude)) continue;
                    if (!botGliders.TryGetValue(sample.EmitterId, out var glider))
                    {
                        if (botGliders.Count >= BotBudget) continue;
                        string kind = sample.Glider ?? BotKind(sample.EmitterId);
                        glider = FromPool(kind);
                        glider.Deploy = 0f; glider.Initialized = false;
                        Wear(glider, kind);
                        if (glider.Baked != null) { if (sample.Team >= 0) glider.Baked.Tint(sample.PrimaryColor, sample.AccentColor); else glider.Baked.ResetTint(); }
                        Stick(glider, sample.Stickers);
                        botGliders[sample.EmitterId] = glider;
                    }
                    glider.Seen = true;
                    Vector3 v = sample.Velocity, flat = new Vector3(v.x, 0f, v.z);
                    float yaw = flat.sqrMagnitude > .04f ? Mathf.Atan2(flat.x, flat.z) * Mathf.Rad2Deg : glider.Yaw;
                    float speed = v.magnitude; glider.Speed = speed;
                    float pitch = speed > .5f ? Mathf.Clamp(Mathf.Asin(Mathf.Clamp(v.y / speed, -1f, 1f)) * Mathf.Rad2Deg, -MaxBotPitch, MaxBotPitch) : 0f;
                    // Same hand-height bank rule as the player (left hand high = bank right).
                    float bank = sample.Spin != 0f ? 0f : Mathf.Clamp((sample.LeftHand.y - sample.RightHand.y) / .36f, -1f, 1f) * 50f * BankFollow;
                    SmoothAngles(glider, yaw, pitch, bank, dt);
                    Quaternion yawOnly = Quaternion.Euler(0f, glider.Yaw, 0f);
                    glider.Anchor = sample.Feet + Vector3.up * (BotHeadHeight + HeadLift) - (yawOnly * Vector3.forward) * HeadBack;
                    glider.Spin = sample.Spin; if (glider.Spin != 0f) glider.Anchor = Around(glider.Anchor, sample.Feet + Vector3.up * SpinCentre, glider);
                }
            }

            released.Clear();
            int active = 0;
            foreach (var pair in botGliders)
            {
                var glider = pair.Value;
                glider.Deploy = Advance(glider.Deploy, glider.Seen, dt);
                if (!glider.Seen && glider.Deploy <= .001f) { released.Add(pair.Key); continue; }
                Show(glider, true);
                Pose(glider, glider.Anchor, BotScale);
                active++;
            }
            for (int i = 0; i < released.Count; i++)
            {
                Release(botGliders[released[i]]);
                botGliders.Remove(released[i]);
            }
            ActiveBotGliders = active;
        }

        // ------------------------------------------------------------------ shared pose helpers

        /// <summary>A pilot who spins out turns about the chest, this high above the feet.</summary>
        internal const float SpinCentre = 1.2f;
        static Vector3 Around(Vector3 at, Vector3 centre, Glider glider) { return centre + Quaternion.AngleAxis(glider.Spin, Quaternion.Euler(-glider.Pitch, glider.Yaw, 0f) * Vector3.forward) * (at - centre); }

        static float Advance(float deploy, bool wanted, float dt)
        {
            return Mathf.MoveTowards(deploy, wanted ? 1f : 0f, dt / (wanted ? DeploySeconds : FoldSeconds));
        }

        static void SmoothAngles(Glider glider, float yaw, float pitch, float bank, float dt)
        {
            if (!glider.Initialized) { glider.Yaw = yaw; glider.Pitch = pitch; glider.Bank = bank; glider.Initialized = true; return; }
            float k = 1f - Mathf.Exp(-AngleSharpness * dt);
            glider.Yaw = Mathf.LerpAngle(glider.Yaw, yaw, k);
            glider.Pitch = Mathf.Lerp(glider.Pitch, pitch, k);
            glider.Bank = Mathf.Lerp(glider.Bank, bank, k);
        }

        static void Pose(Glider glider, Vector3 anchor, float scale)
        {
            if (glider.Baked != null)
            {
                // The baked gliders unfold themselves; only the parent moves.
                glider.Transform.SetPositionAndRotation(anchor, Quaternion.Euler(-glider.Pitch, glider.Yaw, glider.Spin - glider.Bank));
                glider.Transform.localScale = Vector3.one * scale;
                glider.Baked.Pose(glider.Deploy, glider.Bank, Mathf.Clamp01((glider.Speed - 20f) / 50f), Time.time);
                return;
            }
            // Pop-in: back-out easing overshoots slightly as the wing snaps open.
            float t = Mathf.Clamp01(glider.Deploy), u = t - 1f;
            const float c1 = 1.70158f, c3 = c1 + 1f;
            float pop = Mathf.Max(0f, 1f + c3 * u * u * u + c1 * u * u);
            // Unfurl: span opens faster than chord so the wing visibly spreads.
            Vector3 size = new Vector3(Mathf.Lerp(.08f, 1f, pop), Mathf.Lerp(.4f, 1f, t), Mathf.Lerp(.55f, 1f, pop)) * scale;
            // Positive pitch = nose up (Unity's X rotation is nose-down), positive bank = roll right.
            Quaternion rotation = Quaternion.Euler(-glider.Pitch, glider.Yaw, glider.Spin - glider.Bank);
            glider.Transform.SetPositionAndRotation(anchor, rotation);
            glider.Transform.localScale = size;
        }

        // ------------------------------------------------------------------ pooling

        Glider NewGlider(string name)
        {
            var root = new GameObject(name);
            root.transform.SetParent(World().transform, false);
            var body = new GameObject("Carbon frame and sail");
            body.transform.SetParent(root.transform, false);
            var bodyRenderer = SpeedGlowMaterials.Attach(body, bodyMesh, bodyMaterial);
            var glow = new GameObject("Neon wingtips");
            glow.transform.SetParent(root.transform, false);
            var glowRenderer = SpeedGlowMaterials.Attach(glow, glowMesh, glowMaterial);
            root.SetActive(false);
            return new Glider { Root = root, Transform = root.transform, Body = bodyRenderer, Glow = glowRenderer };
        }

        // One of the same kind when there is one, so nothing is rebuilt in the middle of a fight.
        Glider FromPool(string kind)
        {
            for (int i = 0; i < pool.Count; i++) if (pool[i].Kind == kind) { var same = pool[i]; pool.RemoveAt(i); return same; }
            if (kind == "delta" || pool.Count < 6) return NewGlider("SPEED glider (bot)");
            var any = pool[pool.Count - 1]; pool.RemoveAt(pool.Count - 1); return any;
        }

        void Release(Glider glider)
        {
            if (glider == null || glider.Root == null) return;
            glider.Deploy = 0f; glider.Initialized = false;
            Show(glider, false);
            pool.Add(glider);
        }

        static void Show(Glider glider, bool visible)
        {
            if (glider.Root != null && glider.Root.activeSelf != visible) glider.Root.SetActive(visible);
        }

        GameObject World()
        {
            if (world != null) return world;
            world = new GameObject("SPEED gliders");
            if (world.scene != gameObject.scene) SceneManager.MoveGameObjectToScene(world, gameObject.scene);
            return world;
        }

        static void Dispose(Object obj)
        {
            if (Application.isPlaying) Destroy(obj);
            else DestroyImmediate(obj);
        }

        // ------------------------------------------------------------------ procedural punk delta wing
        // Local frame: +Z nose, +Y up, +X right. Origin = hang point. Span 2.9 m, chord 1.72 m.

        static readonly Vector3 Nose = new Vector3(0f, .05f, 1.0f), Tail = new Vector3(0f, .02f, -.72f);
        static readonly Vector3 TipLeft = new Vector3(-1.45f, .15f, -.52f), TipRight = new Vector3(1.45f, .15f, -.52f);
        const int SpanBands = 16, ChordRows = 4;

        static Vector3 Tip(int side) => side < 0 ? TipLeft : TipRight;

        // Sail surface: leading edge to trailing edge at span fraction t, with billow that fades to the tip.
        static Vector3 Sail(int side, float t, float s)
        {
            Vector3 tip = Tip(side);
            Vector3 lead = Vector3.Lerp(Nose, tip, t), trail = Vector3.Lerp(Tail, tip, t);
            float billow = .075f * (1f - t * .85f) * 4f * s * (1f - s);
            return Vector3.Lerp(lead, trail, s) + Vector3.up * billow;
        }

        static Color SailBand(float t)
        {
            if (t >= .17f && t < .25f) return SpeedPalette.Crimson;
            if (t >= .28f && t < .32f) return SpeedPalette.Volt;
            if (t >= .60f && t < .67f) return SpeedPalette.Crimson;
            if (t >= .70f && t < .73f) return SpeedPalette.Volt;
            if (t >= .92f) return SpeedPalette.Hex(0x0C, 0x0C, 0x10);
            return SpeedPalette.Hex(0x1B, 0x18, 0x24);
        }

        static void BuildMeshes(out Mesh body, out Mesh glow)
        {
            var b = new SpeedMeshBuilder { Shade = true, Ambient = .62f };
            Color carbon = SpeedPalette.Hex(0x0F, 0x0F, 0x14), steel = SpeedPalette.Steel;

            // 1. Sail: span bands x chord rows, wound so each half's normal faces up.
            for (int side = -1; side <= 1; side += 2)
            {
                for (int i = 0; i < SpanBands; i++)
                {
                    float t0 = i / (float)SpanBands, t1 = (i + 1) / (float)SpanBands;
                    Color color = SailBand((t0 + t1) * .5f);
                    for (int j = 0; j < ChordRows; j++)
                    {
                        float s0 = j / (float)ChordRows, s1 = (j + 1) / (float)ChordRows;
                        Vector3 a = Sail(side, t0, s0), c = Sail(side, t1, s0), d = Sail(side, t1, s1), e = Sail(side, t0, s1);
                        if (side > 0) b.Quad(a, c, d, e, color); else b.Quad(a, e, d, c, color);
                    }
                }
            }

            // 2. Blackened carbon-steel airframe.
            Tube(b, Nose, TipLeft, .045f, carbon);
            Tube(b, Nose, TipRight, .045f, carbon);
            Tube(b, Nose + Vector3.down * .015f, Tail + Vector3.down * .015f, .04f, carbon);
            Tube(b, Vector3.Lerp(Nose, TipLeft, .55f) + Vector3.down * .03f, Vector3.Lerp(Nose, TipRight, .55f) + Vector3.down * .03f, .032f, steel);
            Vector3 apex = new Vector3(0f, -.02f, .18f);
            Vector3 baseLeft = new Vector3(-.36f, -.3f, .06f), baseRight = new Vector3(.36f, -.3f, .06f);
            Tube(b, apex, baseLeft, .03f, steel);
            Tube(b, apex, baseRight, .03f, steel);
            Tube(b, baseLeft, baseRight, .032f, carbon);
            Tube(b, new Vector3(0f, .05f, .18f), new Vector3(0f, .26f, .18f), .025f, steel);
            b.Box(Nose + new Vector3(0f, .0f, .02f), new Vector3(.11f, .07f, .1f), Quaternion.identity, carbon);

            // 3. Punk livery, unshaded so it stays loud from below: chevrons and a lightning bolt per wing,
            //    drawn on both faces of the sail (the pilot sees the underside).
            b.Shade = false;
            for (int face = -1; face <= 1; face += 2)
            {
                float lift = .014f * face;
                Vector3 normal = Vector3.up * face;
                b.Chevron(new Vector3(0f, Keel(.42f) + lift, .42f), Vector3.right, Vector3.forward, normal, .78f, .34f, .09f, 0f, SpeedPalette.Volt);
                b.Chevron(new Vector3(0f, Keel(.06f) + lift, .06f), Vector3.right, Vector3.forward, normal, .9f, .36f, .08f, 0f, SpeedPalette.Crimson);
                for (int side = -1; side <= 1; side += 2)
                {
                    Bolt(b, side, lift, side < 0 ? SpeedPalette.Volt : SpeedPalette.Crimson);
                }
            }
            body = b.Build("SPEED punk delta-wing glider");

            // 4. Neon: wingtip orbs (crimson port, volt starboard), trailing-edge strips, kingpost beacon.
            var g = new SpeedMeshBuilder { Shade = false, Pulse = new Vector2(0f, 1f) };
            g.Sphere(TipLeft, .075f, 6, 8, SpeedPalette.Crimson);
            g.Sphere(TipRight, .075f, 6, 8, SpeedPalette.Volt);
            g.Sphere(new Vector3(0f, .27f, .18f), .04f, 5, 6, SpeedPalette.Volt);
            g.Pulse = new Vector2(.5f, .6f);
            for (int side = -1; side <= 1; side += 2)
            {
                Color strip = SpeedPalette.WithAlpha(side < 0 ? SpeedPalette.Crimson : SpeedPalette.Volt, .85f);
                Ribbon(g, Tail + Vector3.down * .01f, Tip(side) + Vector3.down * .01f, .028f, strip);
                Ribbon(g, Nose + Vector3.up * .03f, Tip(side) + Vector3.up * .03f, .016f, SpeedPalette.WithAlpha(strip, .55f));
            }
            glow = g.Build("SPEED glider neon");
        }

        static float Keel(float z)
        {
            // Height of the sail's centerline (span fraction 0) at local z, including billow.
            float s = Mathf.Clamp01((Nose.z - z) / (Nose.z - Tail.z));
            return Sail(1, 0f, s).y;
        }

        static void Bolt(SpeedMeshBuilder b, int side, float lift, Color color)
        {
            // Lightning bolt zig-zag in (span fraction, chord fraction) space.
            Vector2[] path = { new Vector2(.38f, .12f), new Vector2(.50f, .42f), new Vector2(.43f, .48f), new Vector2(.56f, .86f) };
            for (int i = 0; i < path.Length - 1; i++)
            {
                Vector3 a = Sail(side, path[i].x, path[i].y) + Vector3.up * lift;
                Vector3 c = Sail(side, path[i + 1].x, path[i + 1].y) + Vector3.up * lift;
                float width = Mathf.Lerp(.07f, .035f, i / (float)(path.Length - 2));
                Ribbon(b, a, c, width, color);
            }
        }

        static void Ribbon(SpeedMeshBuilder b, Vector3 a, Vector3 c, float width, Color color)
        {
            Vector3 along = c - a;
            if (along.sqrMagnitude < 1e-6f) return;
            Vector3 side = Vector3.Cross(Vector3.up, along).normalized * (width * .5f);
            b.QuadColors(a - side, a + side, c + side, c - side, color, color, color, color);
        }

        static void Tube(SpeedMeshBuilder b, Vector3 from, Vector3 to, float thickness, Color color)
        {
            Vector3 along = to - from;
            float length = along.magnitude;
            if (length < 1e-4f) return;
            Vector3 direction = along / length;
            Vector3 hint = Mathf.Abs(direction.y) > .99f ? Vector3.forward : Vector3.up;
            b.Box((from + to) * .5f, new Vector3(thickness, thickness, length), Quaternion.LookRotation(direction, hint), color);
        }
    }
}
#endif
