#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;
using UnityEngine.XR;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// The player's HEAT (spec section 3). Every mode feeds one <see cref="HeatMeter"/> through the static calls below;
    /// this component finds the flight sources (skimming, riding roads), runs WARP, and tells hands, road, wind and
    /// music how hot you are. Stepped by <see cref="SpeedBoostSystem"/>, which turns the steps into speed.
    /// </summary>
    public sealed class SpeedHeat : MonoBehaviour
    {
        public static SpeedHeat Active { get; private set; }
        public static readonly HeatMeter Meter = new HeatMeter();

        /// <summary>HEAT exists right now: the toy is on and a match or race is live.</summary>
        public static bool Live { get; private set; }
        /// <summary>A race is running: gentler speed steps, hits cost HEAT, no road riding points.</summary>
        public static bool Racing;
        /// <summary>The music filter follows HEAT (matches and races; the home wall always plays open).</summary>
        public static bool MusicFollows { get { return Live; } }

        public static bool Warping { get { return Live && Meter.Warping; } }
        public static int Steps { get { return Live ? Meter.Step : 0; } }
        public static float Shown01 { get { return Live ? Meter.Shown01 : 0f; } }

        public static event Action WarpStarted, WarpEnded;
        public static event Action<int> StepRaised;

        // Speed values for steps 0..4. A match uses what KILL RUSH gave; a race stays closer to the course.
        static readonly float[] FightSpeed = { 1f, 1.1f, 1.22f, 1.4f, 1.55f }, FightThrust = { 0f, 4f, 9f, 16f, 22f }, FightTop = { 0f, 6f, 13f, 22f, 28f }, FightDrag = { 1f, 1f, 1f, .8f, .6f };
        static readonly float[] RaceThrust = { 0f, 1f, 2f, 3.5f, 5f }, RaceTop = { 0f, 2f, 4f, 6f, 8f };
        public const float WarpTop = 22f, WarpThrust = 45f, WarpDrag = .35f, WarpGround = 1.9f, WarpRamDamage = 80f, WarpSteer = 1.35f;

        public static float SpeedMult { get { int s = Steps; return Warping ? WarpGround : Racing ? 1f : FightSpeed[s]; } }
        public static float Thrust { get { int s = Steps; return (Warping ? WarpThrust : (Racing ? RaceThrust : FightThrust)[s]) * closeShare; } }
        public static float Top { get { int s = Steps; return ((Racing ? RaceTop : FightTop)[s] + (Warping ? WarpTop : 0f)) * closeShare; } }
        public static float Drag { get { int s = Steps; return Warping ? WarpDrag : Racing ? 1f : FightDrag[s]; } }

        // ---- maps made of rooms and corridors (gameplay.json "closeQuarters")
        /// <summary>The map is rooms and corridors: slides and point-blank kills heat you up, and WARP is a shove, not a rocket.</summary>
        public static bool Close { get; private set; }
        const float PointBlank = 5f;
        static float closeShare = 1f, closeHeat = 1f;
        /// <summary>Called when a map has loaded. A race never uses it.</summary>
        public static void SetMap(World.R27ForgeGameplay map)
        {
            Close = map != null && map.Close;
            closeShare = Close ? Mathf.Clamp(map.closeQuarters.warp, .1f, 1f) : 1f; closeHeat = Close ? Mathf.Clamp(map.closeQuarters.heat, .5f, 3f) : 1f;
            Meter.SetPace(Close ? Mathf.Max(6f, map.closeQuarters.speedKill) : 0f);
        }

        // ---- presentation, read by gloves, road, wind and music
        public static Color Colour
        {
            get
            {
                if (Warping) return new Color(1.5f, 1.25f, 1.6f);
                float h = Shown01;
                if (h < .25f) return Color.Lerp(new Color(.32f, .08f, .03f), new Color(1f, .55f, .10f), h * 4f);
                if (h < .75f) return Color.Lerp(new Color(1f, .55f, .10f), new Color(1.1f, .20f, .10f), (h - .25f) * 2f);
                return Color.Lerp(new Color(1.1f, .20f, .10f), new Color(1.35f, .62f, .45f), (h - .75f) * 4f);
            }
        }
        /// <summary>0..1 glow for the gloves; a full meter breathes so you feel it is waiting.</summary>
        public static float Glow
        {
            get
            {
                if (!Live) return 0f;
                if (Warping) return 1f;
                float h = Shown01, g = h * h * .75f;
                return Meter.Ready ? .8f + .2f * Mathf.Sin(Time.unscaledTime * 9f) : g;
            }
        }
        public static float WindGain { get { return Live ? 1f + .55f * (Warping ? 1f : Shown01) : 1f; } }

        // Music: low-pass opens with HEAT; a WARP cuts the music for half a beat, then lets everything through.
        static float musicOpen = 1f, warpCutUntil = -10f;
        public const float WarpCutSeconds = .24f;
        static float muffledUntil = -10f;
        /// <summary>MUTE hit you: the music goes behind a wall for a moment.</summary>
        public static void Muffle(float seconds) { muffledUntil = Time.unscaledTime + seconds; }
        public static float MusicCutoff { get { return Time.unscaledTime < muffledUntil ? 520f : musicOpen >= .995f ? 22000f : 1500f * Mathf.Pow(22000f / 1500f, musicOpen); } }
        public static float MusicGain { get { return Time.unscaledTime < warpCutUntil ? 0f : Warping ? 1.12f : 1f; } }

        /// <summary>Set by riffs, loud rules and the last minute of a match; reset with <see cref="ClearMods"/>.</summary>
        public static float GainMod = 1f, DrainMod = 1f, WarpMod, FloorMod; public static bool NoDrain;
        /// <summary>The last minute of a match (SpeedRush).</summary>
        public static bool Rush;
        public static void ClearMods() { GainMod = DrainMod = 1f; WarpMod = FloorMod = 0f; NoDrain = false; }

        R23VRRig rig;
        int shownStep;
        float skimHold, roadHold, rayTimer, warpHaptic; int rayIndex;
        bool loopOn;
        HeatFx fx;

        // ------------------------------------------------------------------ sources (static: any system may call them)

        public static void Earn(HeatEvent what) { if (Live) Meter.Add(what); }
        public static void Flow(HeatFlow what, float dt) { if (Live) Meter.Flow(what, dt); }
        /// <summary>Damage the local player dealt.</summary>
        public static void Dealt(float damage) { if (Live && damage > 0f && !float.IsInfinity(damage)) Meter.Damage(damage); }
        /// <summary>A hostile bullet cracked past your head. Counts as a dodge while you are moving, at most one a second.</summary>
        public static void NearMiss()
        {
            if (!Live || Time.unscaledTime < nextDodge || Active == null || Active.rig == null || Active.rig.MotionVelocity.sqrMagnitude < (Close ? 16f : 144f)) return;
            nextDodge = Time.unscaledTime + 1f; Meter.Add(HeatEvent.Dodge);
        }
        static float nextDodge;
        /// <summary>The local racer was hit.</summary>
        public static void TakeHit() { if (Live) Meter.Hit(); }

        public void Initialize(R23VRRig rig)
        {
            this.rig = rig; Active = this;
            if (fx == null) fx = new GameObject("HEAT hands, WARP streaks and comfort edge").AddComponent<HeatFx>();
            fx.transform.SetParent(transform, false);
            fx.Initialize(rig);
        }

        void OnEnable()
        {
            Active = this;
            SpeedModifierBus.OnKillConfirmed += Kill; SpeedModifierBus.OnPlayerDeath += Death; SpeedModifierBus.OnMatchReset += ResetHeat;
        }

        void OnDisable()
        {
            SpeedModifierBus.OnKillConfirmed -= Kill; SpeedModifierBus.OnPlayerDeath -= Death; SpeedModifierBus.OnMatchReset -= ResetHeat;
            EndLoop(); Hush(); Live = false; musicOpen = 1f;
            if (Active == this) Active = null;
        }

        public static bool IsLocal(string id)
        {
            return string.Equals(id, "player", StringComparison.OrdinalIgnoreCase) || string.Equals(id, "local", StringComparison.OrdinalIgnoreCase);
        }

        void Kill(string killer, string victim, Vector3 at, bool head)
        {
            if (!Live || !IsLocal(killer) || IsLocal(victim)) return;
            float speed = rig != null ? rig.MotionVelocity.magnitude : 0f;
            bool bold = speed >= Meter.SpeedKillAt || Close && rig != null && (at - rig.transform.position).sqrMagnitude < PointBlank * PointBlank;
            Meter.Add(bold ? HeatEvent.SpeedKill : HeatEvent.Kill);
        }

        void Death(string victim)
        {
            if (!string.IsNullOrEmpty(victim) && !IsLocal(victim)) return;
            if (Meter.Warping) Finish();
            Meter.Die();
        }

        public void ResetHeat()
        {
            if (Meter.Warping) Finish();
            Meter.Reset(); shownStep = Meter.Step; skimHold = roadHold = 0f;
        }

        // ------------------------------------------------------------------ frame

        /// <param name="live">A match or race is running and the player is alive and unblocked.</param>
        /// <param name="round">A match or race is running (dead or in a menu: the meter waits, it does not vanish).</param>
        public void Step(float dt, bool live, bool round)
        {
            Live = round && SpeedToybox.Heat;
            float want = !Live ? 1f : Meter.Warping ? 1f : Mathf.Clamp01(.12f + Meter.Value / 80f);
            musicOpen = Mathf.MoveTowards(musicOpen, want, dt * (want > musicOpen ? 1.6f : .5f));
            Crowd(dt);
            WarpPrompt.Step(dt, Live && live && Meter.Ready);
            if (!Live) { if (Meter.Warping || Meter.Value > 0f) ResetHeat(); fx.Step(dt, false, round); return; }
            float speed = rig != null ? rig.MotionVelocity.magnitude : 0f;
            if (!float.IsFinite(speed)) speed = 0f;
            // What the glider and tonight's riffs do to the meter.
            var glider = SpeedGliders.Current;
            Meter.GainScale = glider.HeatGain * GainMod * closeHeat; Meter.HitScale = glider.HeatHit; Meter.DrainScale = DrainMod; Meter.WarpSeconds = HeatMeter.StandardWarpSeconds + glider.WarpExtra + WarpMod;
            Meter.Floor = FloorMod; Meter.NoDrain = NoDrain || Rush;
            if (live)
            {
                Sense(dt, speed);
                if (Meter.Tick(dt, speed)) Finish();
                int step = Meter.Step;
                if (step > shownStep)
                {
                    SpeedModifierBus.RaiseSfx(step >= 4 && !Meter.Warping ? "heat_full" : "heat_step", Vector3.zero, .55f + .1f * step);
                    Haptic(.25f + .12f * step, step >= 4 ? .16f : .06f);
                    StepRaised?.Invoke(step);
                }
                shownStep = step;
                if (Meter.Warping) WarpFrame(dt);
            }
            fx.Step(dt, live, round);
        }

        // From half a meter up the crowd joins the band: first a murmur, at full HEAT the whole hall.
        float crowd; bool crowdOn;
        void Crowd(float dt)
        {
            float want = !Live ? 0f : Meter.Warping ? 1f : Mathf.Clamp01((Meter.Value - 45f) / 55f); crowd = Mathf.MoveTowards(crowd, want, dt * (want > crowd ? .8f : .4f));
            if (crowd > .02f) { crowdOn = true; SpeedModifierBus.RaiseSfx("loop:crowd_low", Vector3.zero, .38f * crowd); if (crowd > .55f) SpeedModifierBus.RaiseSfx("loop:crowd_high", Vector3.zero, .55f * (crowd - .55f)); else SpeedModifierBus.RaiseSfx("stop:crowd_high", Vector3.zero, 1f); }
            else if (crowdOn) Hush();
        }
        void Hush() { if (!crowdOn) return; crowdOn = false; crowd = 0f; SpeedModifierBus.RaiseSfx("stop:crowd_low", Vector3.zero, 1f); SpeedModifierBus.RaiseSfx("stop:crowd_high", Vector3.zero, 1f); }

        // Skimming within 3 m of a surface at 40 m/s, and riding a road. One short ray a frame, spread over six directions.
        void Sense(float dt, float speed)
        {
            skimHold -= dt; roadHold -= dt; rayTimer -= dt;
            if (rig == null || rig.Head == null || rig.PilotSeated) return;
            if (!Racing && SpeedModifierBus.OnSkyTrack) roadHold = .2f;
            if (rayTimer <= 0f)
            {
                rayTimer = .02f;
                Vector3 at = rig.Head.transform.position + Vector3.down * .5f;
                Vector3 ahead = speed > 1f ? rig.MotionVelocity / speed : rig.Head.transform.forward;
                Vector3 side = Vector3.Cross(Vector3.up, ahead); side = side.sqrMagnitude > .01f ? side.normalized : Vector3.right;
                Vector3 up = Vector3.Cross(ahead, side);
                if (speed >= HeatMeter.SpeedKillSpeed && !rig.Supported)
                {
                    Vector3 way; float reach = 3f;
                    switch (rayIndex++ % 6)
                    {
                        case 0: way = Vector3.down; reach = 3.6f; break;
                        case 1: way = side; break;
                        case 2: way = -side; break;
                        case 3: way = up; break;
                        case 4: way = (Vector3.down + ahead).normalized; reach = 4.2f; break;
                        default: way = Vector3.down; reach = 3.6f; break;
                    }
                    RaycastHit hit;
                    if (Physics.Raycast(at, way, out hit, reach, 1 << 0 | 1 << 8, QueryTriggerInteraction.Ignore)) skimHold = .25f;
                }
                if (!Racing && roadHold <= 0f && speed > 8f && SkyRoads.SpeedSkyRoads.RoadNear(rig.FeetWorld, 2.4f, 3f)) roadHold = .15f;
            }
            if (skimHold > 0f) Meter.Flow(HeatFlow.Skim, dt);
            if (roadHold > 0f) Meter.Flow(HeatFlow.Road, dt);
        }

        // ------------------------------------------------------------------ WARP

        /// <summary>Spends a full meter: +22 m/s now, four seconds of going through things. direction is the push.</summary>
        public bool TryWarp(Vector3 direction, bool free = false)
        {
            if (!Live || !Meter.TryWarp(free)) return false;
            if (!free) WarpPrompt.Used();
            warpCutUntil = Time.unscaledTime + WarpCutSeconds;
            Vector3 v = rig != null ? rig.MotionVelocity : Vector3.zero;
            if (direction.sqrMagnitude < .01f) direction = v.sqrMagnitude > 1f ? v : Vector3.forward;
            direction.Normalize();
            // From a standing start the kick has to clear the floor first.
            if (rig != null && rig.Supported) { direction = (direction + Vector3.up * .45f).normalized; }
            float along = Vector3.Dot(v, direction);
            SpeedModifierBus.RaiseVelocityImpulse(direction, Mathf.Max(WarpTop, 34f - along));
            SpeedModifierBus.RaiseSfx("warp_go", Vector3.zero, 1f);
            SpeedModifierBus.RaiseSfx("loop:warp_loop", Vector3.zero, .7f); loopOn = true;
            Haptic(1f, .22f); warpHaptic = .25f; shownStep = 4;
            fx.WarpBurst(rig != null ? rig.FeetWorld + Vector3.up : Vector3.zero, direction);
            WarpStarted?.Invoke();
            return true;
        }

        /// <summary>Something was smashed or rammed: a shock ring and a thump in both hands.</summary>
        public void Impact(Vector3 at, Vector3 direction)
        {
            fx.Shock(at, direction, new Color(1f, .9f, .6f, 1f), 5f); Haptic(1f, .12f); warpHaptic = .15f;
        }
        public void Shock(Vector3 at, Vector3 normal, Color colour, float size) { fx.Shock(at, normal, colour, size); }

        void WarpFrame(float dt)
        {
            warpHaptic -= dt;
            if (warpHaptic > 0f) return;
            warpHaptic = .12f; Haptic(.18f + .25f * (1f - Meter.Shown01), .05f);
        }

        void Finish()
        {
            EndLoop();
            SpeedModifierBus.RaiseSfx("warp_end", Vector3.zero, .8f);
            shownStep = Meter.Step;
            WarpEnded?.Invoke();
        }

        void EndLoop() { if (!loopOn) return; loopOn = false; SpeedModifierBus.RaiseSfx("stop:warp_loop", Vector3.zero, 0f); }

        internal static void Haptic(float amplitude, float seconds)
        {
            for (int h = 0; h < 2; h++)
            {
                var device = InputDevices.GetDeviceAtXRNode(h == 0 ? XRNode.LeftHand : XRNode.RightHand);
                if (device.isValid) device.SendHapticImpulse(0u, Mathf.Clamp01(amplitude), seconds);
            }
        }
    }
}
#endif
