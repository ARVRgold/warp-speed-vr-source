#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed.AllNighter;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// GRAVITY RUN: no jetpack. Dive down the chute with the flood behind you, off the lip into the town, and up the cableway from pad
    /// to pad while the valley fills. Nobody shoots; the water is enough.
    /// </summary>
    sealed class GigGravityRun : GigJob
    {
        const float Radius = 4.6f, Bite = 3.6f, Tick = .4f, HeadStart = 7f;
        // Everything here is in the map's own metres.
        static readonly Vector3[] Chute = { P(232f, 166.8f, -62f), P(221f, 166.1f, -72.2f), P(210f, 165.2f, -82.4f), P(198.9f, 163f, -92.5f), P(187.9f, 154.7f, -102.7f), P(176.9f, 142.9f, -112.9f), P(165.9f, 131f, -123.1f), P(154.9f, 119f, -133.3f), P(143.8f, 106.9f, -143.5f), P(132.8f, 94.6f, -153.6f), P(121.8f, 82.1f, -163.8f), P(110.8f, 72f, -174f), P(106f, 69.9f, -178.4f), P(99.3f, 70.4f, -184.6f) };
        static readonly Vector3[] Rings = { P(221f, 170.2f, -72f), P(176.9f, 146.6f, -112.9f), P(132.8f, 98.8f, -153.6f), P(88f, 74f, -195f), P(46.5f, 10f, -190f), P(63.9f, 62.8f, -174.9f), P(74.7f, 110.4f, -150f), P(-26.6f, 153.9f, -150f), P(-162.5f, 179.6f, -141.2f), P(-252f, 178f, -165f) };
        // Where you stand up again after each of them.
        static readonly Vector3[] Stands = { P(229f, 166.8f, -64.8f), P(187.9f, 154.7f, -102.7f), P(143.8f, 106.9f, -143.5f), P(113f, 73.6f, -172f), P(52f, 4.2f, -186f), P(92.8f, 74.7f, -150f), P(29.2f, 114.7f, -150f), P(-82f, 149.7f, -150f), P(-207.3f, 166.7f, -136f) };
        static Vector3 P(float x, float y, float z) { return new Vector3(x, y, z); }
        sealed class Hoop { internal Transform Body; internal Renderer Skin; internal Vector3 At, Way; internal float Age = -1f; }

        SpeedFlood flood; readonly Hoop[] hoops = new Hoop[Rings.Length]; static Mesh hoop; SpeedMark mark; int next; float bite, kick, wet, shown = 99f; bool touched, warned; Vector3 last; MaterialPropertyBlock paint; float finalAhead;
        internal static SpeedFlood Water; internal static int Next; internal static Vector3 Goal, Pad;

        internal override R24PlayableMatchRules Rules(string map) { return R24PlayableMatchRules.ForPreset("waves", map).With("jetpack", false).With("vehicles", false).With("fling", 3.0f).With("walk", 2.5f).With("grapple_gun", false); }
        internal override NightPlan Plan(int seed) { return new GigPlan(seed, Gig, 1, 1, null); }
        internal override bool Company { get { return false; } }
        Vector3 World(Vector3 p) { return Loop.Map.transform.TransformPoint(p); }

        internal override void Begin()
        {
            paint = new MaterialPropertyBlock(); if (hoop == null) { var b = new SpeedMeshBuilder { Shade = false }; b.Torus(Vector3.zero, Quaternion.identity, Radius, .20f, 44, 6, Color.white); b.Torus(Vector3.zero, Quaternion.identity, Radius * .9f, .06f, 44, 4, Color.white); hoop = b.Build("Gravity ring"); hoop.hideFlags = HideFlags.DontSave; }
            for (int i = 0; i < Rings.Length; i++)
            {
                Vector3 at = World(Rings[i]), from = i == 0 ? World(Chute[0]) : World(Rings[i - 1]), to = i + 1 < Rings.Length ? World(Rings[i + 1]) : at + (at - from); RaycastHit hit; if (i == Rings.Length - 1 && Physics.Raycast(at + Vector3.up * 14f, Vector3.down, out hit, 40f, BotMove.R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore)) at = hit.point + Vector3.up * 3.4f;
                Vector3 way = i == 4 ? Vector3.up : ((at - from).normalized + (to - at).normalized).normalized; if (i == 5) way = (to - at + Vector3.up * 10f).normalized; var go = new GameObject("Gravity ring " + i); go.transform.SetParent(Run.transform, false); go.transform.SetPositionAndRotation(at, Quaternion.LookRotation(way, Mathf.Abs(way.y) > .95f ? Vector3.forward : Vector3.up));
                hoops[i] = new Hoop { Body = go.transform, At = at, Way = way, Skin = SpeedGlowMaterials.Attach(go, hoop, SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive)) };
            }
            flood = SpeedFlood.Create(Run.transform, Loop.Map.transform, Chute); flood.T = -2.5f; Water = flood; mark = SpeedMark.Create(Run.transform, "THIS WAY", new Color32(0xFF, 0xC2, 0x1F, 0xFF)); Loop.Rig.TopUpSkyjackPack(0f); Stand(0); Slam(Gig.Title, "NO JETPACK. DIVE.", true);
        }

        /// <summary>Feet on the ground at the last ring, looking at the next one.</summary>
        void Stand(int ring)
        {
            Vector3 at = World(Stands[Mathf.Clamp(ring, 0, Stands.Length - 1)]); RaycastHit hit; if (Physics.Raycast(at + Vector3.up * 2.2f, Vector3.down, out hit, 9f, BotMove.R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore)) at = hit.point; Loop.Rig.SetSpawn(at + Vector3.up * .06f, hoops[Mathf.Min(next, hoops.Length - 1)].At); Loop.Calibration.NotifyRootPoseReset(); last = at;
        }
        internal override bool Return()
        {
            if (flood == null) return false; int ring = Mathf.Max(0, next - 1); Vector3 at = World(Stands[Mathf.Clamp(ring, 0, Stands.Length - 1)]); flood.T = Mathf.Min(flood.T, flood.Due(at) - HeadStart); Stand(ring); wet = 0f; Slam("AGAIN", "THE WATER FELL BACK", true); return true;
        }

        internal override void Step(float dt, bool live)
        {
            if (flood == null) return; Vector3 feet = Loop.Rig.FeetWorld, chest = feet + Vector3.up * 1.1f; Hang(dt, chest); if (Run.Done) { flood.T += dt * .25f; return; }
            flood.T += dt; float ahead = flood.Ahead(feet); shown = Mathf.Lerp(shown > 90f ? ahead : shown, ahead, 1f - Mathf.Exp(-6f * dt));
            SpeedModifierBus.RaiseSfx("loop:hz_waterfall", flood.Voice(chest), Mathf.Lerp(1f, .22f, Mathf.Clamp01(ahead / 14f)));
            if (!live) { last = chest; if (Falls > Respawns) Lost = true; return; }
            if (ahead < 4f && !warned) { warned = true; Slam("IT IS RIGHT BEHIND YOU", null, false); } else if (ahead > 8f) warned = false;
            Swim(feet, dt); Take(chest); last = chest; if (Falls > Respawns) Lost = true;
        }

        /// <summary>In it: it carries you up and along, and it hurts.</summary>
        void Swim(Vector3 feet, float dt)
        {
            Vector3 pull; float deep = flood.Depth(feet, out pull); if (deep < .3f) { wet = Mathf.Max(0f, wet - dt); return; }
            if (!touched || wet <= 0f) { SpeedModifierBus.RaiseSfx("hz_sluice", feet, 1f); SpeedNightFx.Active?.Ring(new Vector3(feet.x, feet.y + deep, feet.z), Vector3.up, 4f, new Color(.93f, .89f, .8f), .5f); } touched = true; wet = 1.2f;
            Vector3 have = Loop.Rig.MotionVelocity, want = pull.sqrMagnitude > 0f ? pull * 1.05f : new Vector3(have.x * .96f, 0f, have.z * .96f); want.y = Mathf.Max(want.y, 0f) + Mathf.Clamp(deep, 0f, 2.2f) * 5.5f; Vector3 push = (want - have) * (1f - Mathf.Exp(-4.5f * dt)); if (have.y > want.y) push.y = 0f;
            // Standing on the bottom swallows a small push: one kick gets the feet off it.
            if ((kick -= dt) <= 0f && deep > .5f && have.y < .8f) { kick = .45f; push.y = Mathf.Max(push.y, 6.5f); } if (push.sqrMagnitude > .0001f) SpeedModifierBus.RaiseVelocityImpulse(push.normalized, push.magnitude);
            bite += dt; if (bite < Tick) return; bite = 0f; Loop.Gameplay.ApplyPlayerDamage(Bite, feet); if (Loop.OfflineScores != null) Loop.OfflineScores.Observe(Loop.Gameplay.LocalMatchHealth, Loop.MatchClock, null);
        }

        void Take(Vector3 chest)
        {
            // A later ring counts for the ones before it: the way is yours to find.
            int hit = -1; for (int i = next; i < hoops.Length && i < next + 3; i++) { var h = hoops[i]; Vector3 a = last - h.At, b = chest - h.At, d = b - a; float t = d.sqrMagnitude < .0001f ? 0f : Mathf.Clamp01(-Vector3.Dot(a, d) / d.sqrMagnitude); if ((a + d * t).magnitude < Radius * (i == hoops.Length - 1 ? 1.7f : 1.25f)) hit = i; }
            if (hit < 0) return; for (int i = next; i <= hit; i++) hoops[i].Age = 0f; next = hit + 1; bool end = next >= hoops.Length; SpeedModifierBus.RaiseSfx("boost_ring", chest, 1f); SpeedHeat.Earn(HeatEvent.Ring); SpeedNightFx.Active?.Star(hoops[hit].At, 3.4f, new Color(1f, .76f, .12f), .3f);
            if (end) { finalAhead = flood.Ahead(chest); Won = true; return; } Vector3 v = Loop.Rig.MotionVelocity; if (v.sqrMagnitude > 25f && hit != 4) SpeedModifierBus.RaiseVelocityImpulse(v.normalized, 3.5f);
        }

        void Hang(float dt, Vector3 you)
        {
            Next = next; Goal = hoops[Mathf.Min(next, hoops.Length - 1)].At; Pad = World(Stands[Mathf.Clamp(next - 1, 0, Stands.Length - 1)]);
            for (int i = 0; i < hoops.Length; i++)
            {
                var h = hoops[i]; if (h.Body == null) continue; bool drowned = h.Age < 0f && flood.Level > h.At.y + 2f; if (h.Age >= 0f) h.Age += dt; float size = h.Age >= 0f ? 1f + h.Age * 2.6f : i == next ? 1f + .05f * Mathf.Sin(Time.time * 7f) : .86f; h.Body.localScale = Vector3.one * size; h.Body.Rotate(0f, 0f, 34f * dt, Space.Self);
                Color c = h.Age >= 0f ? new Color(1f, .76f, .12f) : i == next ? Color.Lerp(new Color(1f, .70f, .10f), Color.white, .4f + .4f * Mathf.Sin(Time.time * 7f)) : new Color(.66f, .34f, 1f); c.a = h.Age >= 0f ? Mathf.Clamp01(1f - h.Age * 3f) : i == next ? 1f : i == next + 1 ? .62f : .3f; if (drowned) c.a = 0f; paint.SetColor("_Color", c); h.Skin.SetPropertyBlock(paint); if (h.Age > .5f) { Object.Destroy(h.Body.gameObject); h.Body = null; }
            }
            if (Run.Done) { if (mark != null) Object.Destroy(mark.gameObject); mark = null; } else { mark.Say(next == hoops.Length - 1 ? "OUT" : next == 4 ? "PAD" : "THIS WAY"); mark.Step(Goal + Vector3.up * (Radius + .4f), Loop.Rig.Head.transform, 14f); }
        }
        internal override void End() { SpeedModifierBus.RaiseSfx("stop:hz_waterfall", Vector3.zero, 0f); Water = null; }
        internal override bool Second(ProgressionEvent e) { return finalAhead >= 10f; }
        internal override bool Third(ProgressionEvent e) { return !touched; }
        internal override string Label { get { return next >= hoops.Length ? Gig.Title : wet > .6f ? "GET OUT OF THE WATER" : "RING " + Mathf.Min(next + 1, hoops.Length) + " OF " + hoops.Length; } }
        internal override string Main { get { return flood == null ? "DIVE" : shown <= .3f ? "IT HAS YOU" : Mathf.FloorToInt(Mathf.Min(shown, 60f)) + " S AHEAD"; } }
        internal override string WonTitle { get { return "HIGH AND DRY"; } }
        internal override string LostTitle { get { return "WASHED OUT"; } }
    }
}
#endif
