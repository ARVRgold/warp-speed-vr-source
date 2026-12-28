#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed.AllNighter;
using Ashfall.Integration.Playable.Speed.Boss;
using Ashfall.Integration.Playable.World;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// THE HEIST: break three locks in a guarded ship, take what they held shut, and fly it out along the whole length of the place with
    /// a jet behind you. The flight is the reward: rings show the way, every ring is fuel and speed, and stopping is the only mistake.
    /// </summary>
    sealed class GigHeist : GigJob
    {
        const float Tough = 780f, Apart = 52f, RingRadius = 4.1f, Out = 2.1f; static readonly Color Gold = new Color(1f, .76f, .12f), Cold = new Color(.30f, .92f, 1f), Shut = new Color(1f, .13f, .16f);
        static readonly Vector3 Hinge = new Vector3(-.425f, .70f, .215f);
        sealed class Lock { internal SpeedProp Prop; internal BoxCollider Solid; internal SpeedMark Mark; internal Vector3 At, Face; internal float Health = 1f, Shake, Open = -1f; }
        sealed class Hoop { internal Transform Body; internal Renderer Skin; internal Vector3 At, Way; internal float S, Age = -1f; }

        readonly List<Lock> locks = new List<Lock>(); readonly List<Hoop> hoops = new List<Hoop>(); readonly List<MeshRenderer> bars = new List<MeshRenderer>(); readonly float[] barAge = new float[3]; static Mesh hoop, bar; MaterialPropertyBlock paint;
        SpeedProp core; SpeedMark mark; Vector3 home; FlightLine way; HeistJet jet; int broken, next, hits; float you, pace, off, clock, escape, spin; bool taken, told, slow; Vector3 last;
        internal static GigHeist Now;
        internal int Broken { get { return broken; } } internal bool Taken { get { return taken; } } internal int Hits { get { return hits; } } internal int Next { get { return next; } } internal int Rings { get { return hoops.Count; } } internal HeistJet Jet { get { return jet; } } internal Vector3 Core { get { return home; } } internal FlightLine Way { get { return way; } } internal float You { get { return you; } } internal float Escape { get { return escape; } }
        internal Vector3 Goal { get { return next < hoops.Count ? hoops[next].At : way == null ? home : way.At(way.Length); } }
        internal bool LockAt(int i, out Vector3 at, out Vector3 face, out Collider solid) { at = face = Vector3.zero; solid = null; if (i >= locks.Count) return false; at = locks[i].At; face = locks[i].Face; solid = locks[i].Solid; return locks[i].Open < 0f; }

        internal override R24PlayableMatchRules Rules(string map) { return R24PlayableMatchRules.ForPreset("waves", map).With("vehicles", false); }
        internal override NightPlan Plan(int seed) { return new GigPlan(seed, Gig, 9000, 5, i => i % 6 == 2 ? NightRole.Sniper : i % 6 == 4 ? NightRole.Flyer : i % 6 == 5 ? NightRole.Rusher : NightRole.Regular); }
        SpeedNightFx Fx { get { return SpeedNightFx.Need(Loop.Rig.Head.transform, Loop.transform); } }
        Vector3 World(R27ForgeMark p) { return Loop.Map.transform.TransformPoint(new Vector3(p.x, p.y, p.z)); }

        internal override void Begin()
        {
            Now = this; paint = new MaterialPropertyBlock(); var data = Loop.Map.ForgeGameplay == null ? null : Loop.Map.ForgeGameplay.gig; if (data == null || !data.Heist) { Debug.LogError("GIG the_heist needs a map with a \"gig\" block: " + Loop.Map.MapId); Lost = true; return; }
            foreach (var m in data.locks) Stand(World(m), Loop.Map.transform.rotation * Quaternion.Euler(0f, m.yaw, 0f)); home = World(data.core); core = SpeedProps.Create("heist_core", Run.transform); core.Tint(new Color32(0x2A, 0xD8, 0xFF, 0xFF), new Color32(0xFF, 0xF2, 0xD8, 0xFF)); core.Root.position = home; core.Root.localScale = Vector3.one * 1.5f;
            if (bar == null) { var b = new SpeedMeshBuilder { Shade = false }; b.Torus(Vector3.zero, Quaternion.identity, .82f, .035f, 36, 6, Color.white); b.Torus(Vector3.zero, Quaternion.identity, .74f, .012f, 36, 4, Color.white); bar = b.Build("Core cage"); bar.hideFlags = HideFlags.DontSave; }
            for (int i = 0; i < 3; i++) { barAge[i] = -1f; var go = new GameObject("Cage " + i); go.transform.SetParent(Run.transform, false); go.transform.position = home; bars.Add(SpeedGlowMaterials.Attach(go, bar, SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive))); }
            var through = new List<Vector3>(); foreach (var p in data.escape) through.Add(World(p)); way = new FlightLine(through); mark = SpeedMark.Create(Run.transform, "CORE", new Color32(0x4C, 0xE6, 0xFF, 0xFF)); Slam(Gig.Title, "BREAK THE THREE LOCKS", true); Debug.Log("GIG heist locks=" + locks.Count + " way=" + way.Length.ToString("0") + " m");
        }
        void Stand(Vector3 at, Quaternion turn)
        {
            var l = new Lock { At = at, Face = turn * Vector3.forward }; l.Prop = SpeedProps.Create("heist_lock", Run.transform); l.Prop.Tint(new Color32(0x8E, 0x16, 0x24, 0xFF), new Color32(0xFF, 0x3A, 0x30, 0xFF)); l.Prop.Root.SetPositionAndRotation(at, turn);
            var go = new GameObject("Lock body") { layer = 0 }; go.transform.SetParent(Run.transform, false); go.transform.SetPositionAndRotation(at + turn * new Vector3(0f, .75f, 0f), turn); l.Solid = go.AddComponent<BoxCollider>(); l.Solid.size = new Vector3(1.06f, 1.56f, .62f); SpeedTargets.Add(l.Solid, "lock/" + locks.Count, (damage, where) => Hurt(l, damage, where)); l.Mark = SpeedMark.Create(Run.transform, "LOCK", new Color32(0xFF, 0x45, 0x38, 0xFF)); locks.Add(l);
        }

        // ---- the locks
        float Hurt(Lock l, float damage, Vector3 where)
        {
            if (l.Open >= 0f || Run.Done) return 0f; l.Shake = 1f; float loss = Mathf.Min(damage, l.Health * Tough); l.Health -= loss / Tough; Fx.Star(where + l.Face * .1f, .5f, Gold, .14f); if (l.Health <= .001f) Break(l); return loss;
        }
        void Break(Lock l)
        {
            if (l.Open >= 0f) return; l.Open = 0f; l.Health = 0f; l.Solid.enabled = false; SpeedTargets.Remove(l.Solid); l.Prop.Show("Bulb", false); if (l.Mark != null) Object.Destroy(l.Mark.gameObject); l.Mark = null; Vector3 mid = l.At + Vector3.up * .8f + l.Face * .4f;
            Fx.Star(mid, 4.4f, Gold, .4f); Fx.Star(mid, 2.2f, Color.white, .22f); Fx.Ring(mid, l.Face, 4.5f, Shut, .45f); for (int i = 0; i < 5; i++) Fx.Zap(mid, mid + (Random.onUnitSphere + l.Face).normalized * Random.Range(1.5f, 3.6f), Cold, .4f, .05f); SpeedModifierBus.RaiseSfx("lock_break", mid, 1f); SpeedHeat.Earn(HeatEvent.RivalHit); Loop.Rig.TopUpSkyjackPack(.6f);
            if (broken < 3) barAge[broken] = 0f; broken++; int left = locks.Count - broken; if (left > 0) { Slam(left == 2 ? "TWO LOCKS LEFT" : "ONE LOCK LEFT", null, true); return; }
            told = true; SpeedModifierBus.RaiseSfx("crowd_cheer", Vector3.zero, .9f); SpeedModifierBus.RaiseSfx("loop:heist_siren", home + Vector3.up * 12f, .8f); Slam("IT IS OPEN", "TAKE THE CORE", true);
        }
        void Locks(float dt)
        {
            var eye = Loop.Rig.Head.transform; Vector3 body = Loop.Rig.FeetWorld + Vector3.up; float beat = .5f + .5f * Mathf.Sin(clock * 5f);
            foreach (var l in locks)
            {
                if (l.Open < 0f)
                {
                    // Your own WARP opens it like everything else.
                    if (SpeedHeat.Warping && Near(last, body, l.At + Vector3.up * .8f) < 1.9f && Loop.Gameplay.Health > 0f) { Break(l); SpeedHeat.Active?.Impact(body, Loop.Rig.MotionVelocity); continue; }
                    l.Shake = Mathf.MoveTowards(l.Shake, 0f, dt * 3f); float w = l.Shake * l.Shake * 2.2f; l.Prop.Root.rotation = Quaternion.LookRotation(l.Face) * Quaternion.Euler(Mathf.Sin(clock * 47f) * w * .5f, 0f, Mathf.Sin(clock * 39f) * w); l.Prop.Glow(Mathf.Clamp01(.25f + .2f * beat + .7f * (1f - l.Health)), 0f); l.Mark.Step(l.At + Vector3.up * 1.7f, eye, 7f); if ((l.At - body).sqrMagnitude < 3600f) Fx.Glow(l.At + Vector3.up * .75f + l.Face * .5f, .8f + .25f * beat, new Color(1f, .2f, .16f, .5f)); continue;
                }
                l.Open += dt; float t = Mathf.Clamp01(l.Open / .7f), swing = 1f - Mathf.Pow(1f - t, 3f); l.Prop.Turn("Door", Hinge, Quaternion.Euler(0f, -112f * swing - (l.Open > .5f ? 6f * Mathf.Exp(-(l.Open - .5f) * 3f) * Mathf.Sin(l.Open * 16f) : 0f), 0f)); l.Prop.Glow(Mathf.Max(.05f, 1f - l.Open * .7f), 0f); if (l.Open < 6f && Random.value < dt * 5f) { Vector3 p = l.At + Vector3.up * Random.Range(.3f, 1.2f) + l.Face * .3f; Fx.Zap(p, p + (Random.onUnitSphere + l.Face) * .7f, Cold, .15f, .025f); }
            }
        }
        static float Near(Vector3 a, Vector3 b, Vector3 p) { Vector3 d = b - a; if (d.sqrMagnitude > 400f) a = b; d = b - a; float t = d.sqrMagnitude < .0001f ? 0f : Mathf.Clamp01(Vector3.Dot(p - a, d) / d.sqrMagnitude); return Vector3.Distance(a + d * t, p); }

        // ---- the core
        void Cage(float dt)
        {
            for (int i = 0; i < bars.Count; i++)
            {
                if (bars[i] == null) continue; bool gone = barAge[i] >= 0f; if (gone) barAge[i] += dt; var t = bars[i].transform; t.localScale = Vector3.one * (gone ? 1f + barAge[i] * 4f : 1f + .03f * Mathf.Sin(clock * 4f + i)); t.rotation = Quaternion.Euler(64f * Mathf.Sin(clock * .5f + i * 2.1f), clock * (40f + i * 17f), i * 60f); Color c = Shut; c.a = gone ? Mathf.Clamp01(1f - barAge[i] * 1.6f) : .85f; paint.SetColor("_Color", c); bars[i].SetPropertyBlock(paint); if (gone && barAge[i] > .7f) { Object.Destroy(bars[i].gameObject); bars[i] = null; }
            }
            spin += dt * (taken ? 420f : told ? 160f : 45f); core.Turn("Reel", Vector3.zero, Quaternion.Euler(0f, spin, 0f)); if (taken) return; float beat = .5f + .5f * Mathf.Sin(clock * 6f); core.Root.SetPositionAndRotation(home + Vector3.up * (.06f * Mathf.Sin(clock * 1.7f)), Quaternion.Euler(0f, clock * 25f, 0f)); core.Glow(told ? .5f + .5f * beat : .2f, 0f, beat); Fx.Glow(home, told ? 1.5f + .4f * beat : .8f, new Color(.3f, .9f, 1f, told ? .7f : .3f)); if (told) mark.Step(home + Vector3.up * 1.1f, Loop.Rig.Head.transform, 4f); else mark.Step(home, Loop.Rig.Head.transform, 9999f);
        }
        void Reach(Vector3 chest)
        {
            if (!told || taken) return; float near = Mathf.Min(Vector3.Distance(home, chest), Mathf.Min(Vector3.Distance(home, Loop.Rig.LeftHandWorld), Vector3.Distance(home, Loop.Rig.RightHandWorld)) + 1f); if (near > Out) return;
            taken = true; escape = 0f; next = 0; you = 0f; pace = 20f; mark.Say("THIS WAY"); core.Root.localScale = Vector3.one * .9f; Build(); jet = new HeistJet(Loop, Run.transform, way); jet.Hit += Hurt; jet.Backed += () => { SpeedHeat.Earn(HeatEvent.RivalHit); Slam("IT DROPS BACK", null, true); };
            Vector3 go = way.Way(6f); go.y = 0f; SpeedModifierBus.RaiseVelocityImpulse((go.normalized + Vector3.up * .75f).normalized, 19f); Loop.Rig.TopUpSkyjackPack(1f); Fx.Star(home, 5f, Cold, .4f); Fx.Ring(home, Vector3.up, 7f, Cold, .5f); SpeedModifierBus.RaiseSfx("tape_win", Vector3.zero, .9f); SpeedModifierBus.RaiseSfx("groove_lock", Vector3.zero, 1f); Slam("NOW FLY", "IT CAME FOR THE CORE", true); Debug.Log("GIG heist core taken after " + Clock.ToString("0.0") + " s");
        }
        void Build()
        {
            if (hoop == null) { var b = new SpeedMeshBuilder { Shade = false }; b.Torus(Vector3.zero, Quaternion.identity, RingRadius, .17f, 44, 6, Color.white); b.Torus(Vector3.zero, Quaternion.identity, RingRadius * .9f, .05f, 44, 4, Color.white); hoop = b.Build("Heist ring"); hoop.hideFlags = HideFlags.DontSave; }
            int n = Mathf.Max(4, Mathf.RoundToInt((way.Length - 34f) / Apart)); for (int i = 0; i <= n; i++) { float s = Mathf.Lerp(34f, way.Length - 2f, i / (float)n); var go = new GameObject("Heist ring " + i); go.transform.SetParent(Run.transform, false); Vector3 w = way.Way(s); go.transform.SetPositionAndRotation(way.At(s), Quaternion.LookRotation(w)); hoops.Add(new Hoop { Body = go.transform, At = way.At(s), Way = w, S = s, Skin = SpeedGlowMaterials.Attach(go, hoop, SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive)) }); }
        }
        void Hurt(float damage, Vector3 from)
        {
            if (Run.Done || !(Loop.Gameplay.Health > 0f)) return; hits++; Loop.Gameplay.ApplyPlayerDamage(damage, from); if (Loop.OfflineScores != null) Loop.OfflineScores.Observe(Loop.Gameplay.LocalMatchHealth, Loop.MatchClock, null); SpeedModifierBus.RaiseSfx("boss_hurt", Vector3.zero, .7f); if (hits == 1) Slam("IT HIT YOU", "SWERVE WHEN THE LINE TURNS WHITE", false); else if (hits == 4) Slam("FOUR HITS", null, false);
        }

        // ---- the way out
        /// <summary>You come back on the wing, where you were, with the jet a little further back.</summary>
        internal override bool Return()
        {
            if (!taken || way == null) return false; float s = next > 0 ? hoops[next - 1].S + 4f : 6f; Vector3 at = way.At(s), w = way.Way(s); Loop.Rig.SetSpawn(at + Vector3.down * 1.1f, way.At(s + 24f)); Loop.Calibration.NotifyRootPoseReset(); SpeedModifierBus.RaiseVelocityImpulse((w + Vector3.up * .12f).normalized, 30f); Loop.Rig.TopUpSkyjackPack(1f); last = at; you = s; pace = 28f; jet?.Behind(s, 92f); Slam("AGAIN", "IT LOST YOU FOR A MOMENT", true); return true;
        }
        void Escape_(float dt, bool live, Vector3 chest)
        {
            escape += dt; float s = way.Nearest(chest, you - 16f, you + 80f); off = Vector3.Distance(way.At(s), chest); float ahead = off < 45f ? Mathf.Max(you, s) : you; pace = Mathf.Lerp(pace, Mathf.Clamp((ahead - you) / Mathf.Max(.001f, dt), 0f, 90f), 1f - Mathf.Exp(-2.2f * dt)); you = ahead; Vector3 v = Loop.Rig.MotionVelocity; float hard = Mathf.Clamp01(you / way.Length);
            jet.Step(dt, you, pace, chest, v, hard, live); if (live) Take(chest, v); Carry(v);
            bool drag = live && escape > 4f && pace < 15f; if (drag && !slow) Slam("FASTER", "IT IS RIGHT BEHIND YOU", false); if (drag) slow = true; else if (pace > 24f) slow = false;
        }
        /// <summary>It hangs under your chest and glows with the jet's breath.</summary>
        void Carry(Vector3 v)
        {
            var head = Loop.Rig.Head.transform; Vector3 f = head.forward; f.y = 0f; f = f.sqrMagnitude > .01f ? f.normalized : Vector3.forward; Vector3 at = head.position + Vector3.down * .52f + f * .17f; float gap = you - jet.S, hot = Mathf.Clamp01(1f - (gap - 14f) / 60f); core.Root.SetPositionAndRotation(at, Quaternion.LookRotation(f) * Quaternion.Euler(12f, 0f, 90f + 4f * Mathf.Sin(clock * 9f))); core.Glow(.35f + .65f * hot, jet.Aiming ? .5f + .5f * Mathf.Sin(clock * 40f) : 0f, Mathf.Repeat(clock * (2f + 4f * hot), 1f));
        }
        void Take(Vector3 chest, Vector3 v)
        {
            // A later ring counts for the ones before it.
            int hit = -1; for (int i = next; i < hoops.Count && i < next + 3; i++) { var h = hoops[i]; if (Near(last, chest, h.At) < RingRadius * (i == hoops.Count - 1 ? 2.2f : 1.3f)) hit = i; } if (hit < 0) return;
            for (int i = next; i <= hit; i++) hoops[i].Age = 0f; next = hit + 1; SpeedModifierBus.RaiseSfx("boost_ring", chest, 1f); SpeedHeat.Earn(HeatEvent.Ring); Loop.Rig.TopUpSkyjackPack(.45f); Fx.Star(hoops[hit].At, 3.2f, Gold, .3f); if (next >= hoops.Count) { Won = true; return; }
            // Toward the next one, and a little faster than you came.
            Vector3 to = (hoops[next].At - chest).normalized; float have = v.magnitude; if (have < 56f) SpeedModifierBus.RaiseVelocityImpulse((to * (have + 5f) - v).normalized, Mathf.Min(8f, (to * (have + 5f) - v).magnitude));
        }
        void Hang(float dt)
        {
            for (int i = 0; i < hoops.Count; i++)
            {
                var h = hoops[i]; if (h.Body == null) continue; if (h.Age >= 0f) h.Age += dt; bool on = h.Age >= 0f || i < next + 4; if (h.Body.gameObject.activeSelf != on) h.Body.gameObject.SetActive(on); if (!on) continue; float size = h.Age >= 0f ? 1f + h.Age * 2.6f : i == next ? 1f + .05f * Mathf.Sin(clock * 7f) : .9f; if (i == hoops.Count - 1) size *= 1.5f; h.Body.localScale = Vector3.one * size; h.Body.Rotate(0f, 0f, 34f * dt, Space.Self);
                Color c = h.Age >= 0f ? Gold : i == next ? Color.Lerp(Cold, Color.white, .35f + .35f * Mathf.Sin(clock * 7f)) : i == hoops.Count - 1 ? Gold : Cold; c.a = h.Age >= 0f ? Mathf.Clamp01(1f - h.Age * 3f) : i == next ? 1f : i == next + 1 ? .6f : i == next + 2 ? .36f : .2f; paint.SetColor("_Color", c); h.Skin.SetPropertyBlock(paint); if (h.Age > .5f) { Object.Destroy(h.Body.gameObject); h.Body = null; }
            }
            if (mark == null) return; if (Run.Done) { Object.Destroy(mark.gameObject); mark = null; return; } mark.Say(next >= hoops.Count - 1 ? "OUT" : "THIS WAY"); mark.Step(Goal + Vector3.up * (RingRadius + .3f), Loop.Rig.Head.transform, 16f);
        }

        internal override void Step(float dt, bool live)
        {
            if (way == null) return; clock += dt; Vector3 chest = Loop.Rig.Head.transform.position + Vector3.down * .42f; if (Run.Done && !Won) { if (taken) { jet.Step(dt, you, pace, chest, Vector3.zero, 0f, false); Hang(dt); } last = chest; return; }
            Locks(dt); Cage(dt); if (!taken) { if (live) Reach(chest); } else if (Won) { jet.Finish(); jet.Step(dt, you, pace, chest, Vector3.zero, 1f, false); Carry(Vector3.zero); Hang(dt); } else { Escape_(dt, live, chest); Hang(dt); } last = chest; if (!Won && Falls > Respawns) Lost = true;
        }
        internal override void End()
        {
            if (ReferenceEquals(Now, this)) Now = null; SpeedModifierBus.RaiseSfx("stop:heist_siren", Vector3.zero, 0f); SpeedModifierBus.RaiseSfx("stop:fpv_buzz", Vector3.zero, 0f); jet?.Close(); foreach (var l in locks) { SpeedTargets.Remove(l.Solid); l.Prop.Dispose(); } locks.Clear(); core?.Dispose();
        }
        internal override bool Second(ProgressionEvent e) { return Clock < 300f; }
        internal override bool Third(ProgressionEvent e) { return hits <= 3; }
        internal override string Label { get { return !taken ? Gig.Title + "  " + Clocked : jet != null && jet.Reeling ? "IT DROPPED BACK" : "JET " + Mathf.Clamp(Mathf.RoundToInt(you - jet.S), 1, 199) + " m BACK"; } }
        string Clocked { get { int s = Mathf.FloorToInt(Clock); return s / 60 + ":" + (s % 60).ToString("00"); } }
        internal override string Main { get { return !told ? locks.Count - broken + (locks.Count - broken == 1 ? " LOCK LEFT" : " LOCKS LEFT") : !taken ? "TAKE THE CORE" : way == null ? "FLY" : Mathf.Max(0, Mathf.RoundToInt((way.Length - you) / 5f) * 5) + " m TO GO"; } }
        internal override string WonTitle { get { return "GOT AWAY"; } }
        internal override string LostTitle { get { return taken ? "IT GOT YOU" : "THROWN OUT"; } }
    }
}
#endif
