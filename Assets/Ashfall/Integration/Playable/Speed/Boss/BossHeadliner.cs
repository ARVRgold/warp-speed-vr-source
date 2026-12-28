#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.Networking;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Boss
{
    /// <summary>
    /// THE HEADLINER: three songs, and an opening at the end of each.
    /// One, THE LIGHTS: four stage lights hunt you; stay out of the light and shoot them out. Two, THE CHASE: off in an ULTRALIGHT,
    /// leaving a trail of rings; every ring throws you at the next one until you are close enough. Three, THE DROP: the stage comes
    /// down and you both hang in the wind above it; break the three records, or go straight through on one well-saved WARP.
    /// </summary>
    public sealed class BossHeadliner : SpeedBoss
    {
        enum Do { Lights, Dark, Takeoff, Chase, Crash, Rise, Drop, Down }
        protected override int FullOpenings { get { return 3; } } protected override int GuestOpenings { get { return 2; } }

        static readonly Color Violet = new Color(.60f, .36f, 1f), White = new Color(1f, .96f, .86f), Gold = new Color(1f, .78f, .22f), Red = new Color(1f, .14f, .12f);
        Do now = Do.Lights; float age, floor, hot, blind, caught; Vector3 stage, from, to; int opened;
        /// <summary>Which song is on: it only moves on when an opening was used.</summary>
        int Song { get { return Openings - Left + 1; } }

        internal override string Doing { get { return now.ToString(); } }
        internal Vector3 Stage_ { get { return stage; } }
        protected override string Hint
        {
            get
            {
                switch (now)
                {
                    case Do.Lights: return hot > .25f ? "GET OUT OF THE LIGHT" : "SHOOT OUT THE LIGHTS: " + Standing + " LEFT";
                    case Do.Takeoff: case Do.Chase: return streak > 0 ? "NEXT RING" : "THROUGH THE RINGS, AND CATCH UP";
                    case Do.Rise: case Do.Drop: return !InWind ? "GET BACK INTO THE WIND" : SpeedHeat.Meter.Ready ? "WARP STRAIGHT THROUGH" : "BREAK THE RECORDS, OR SAVE A WARP: " + Records;
                    default: return "";
                }
            }
        }

        protected override void Begin()
        {
            Runtime.PuppetHandsFree(Index); stage = Booked(out booked) ? booked : OpenAir(PlayerFeet); floor = stage.y; Feet = stage + Vector3.up * 34f; Grounded = false;
            SpeedVoice.Preload("headliner_intro", "headliner_taunt", "headliner_attack", "headliner_open", "headliner_hurt", "headliner_beaten", "headliner_win"); Hang(0f); Lights();
        }
        protected override void Clean()
        {
            foreach (var l in lamps) l.Dispose(); lamps.Clear(); foreach (var r in rings) if (r.Body != null) Object.Destroy(r.Body.gameObject); rings.Clear(); DropCraft(); EndWind(); foreach (var l in lines) if (l != null) Object.Destroy(l.gameObject); lines.Clear();
        }
        void Go(Do next) { now = next; age = 0f; }
        static void Slam(R23PlayableLoop loop, string title, string sub) { if (loop.UI != null) loop.UI.GigSlam(title, sub, true); }

        /// <summary>A map may keep a stage for this, with its lights hung (gameplay.json "gig"). Only THE CIRCUIT's own show plays there: in a night it comes to where you are.</summary>
        Vector3 booked; readonly List<Vector3> hung = new List<Vector3>();
        bool Booked(out Vector3 at)
        {
            at = Vector3.zero; hung.Clear(); var g = Guest || Loop.Map.ForgeGameplay == null ? null : Loop.Map.ForgeGameplay.gig; if (g == null || !g.Stage) return false; at = Loop.Map.transform.TransformPoint(new Vector3(g.stage.x, g.stage.y, g.stage.z)); RaycastHit hit; if (Physics.Raycast(at + Vector3.up * 2f, Vector3.down, out hit, 8f, World, QueryTriggerInteraction.Ignore)) at = hit.point;
            if (g.stage_lights != null) foreach (var l in g.stage_lights) hung.Add(Loop.Map.transform.TransformPoint(new Vector3(l.x, l.y, l.z))); return true;
        }
        /// <summary>A place with floor below and a lot of sky above, as near to you as there is.</summary>
        Vector3 OpenAir(Vector3 near)
        {
            var b = Loop.Map.Bounds; Vector3 best = near; float score = float.NegativeInfinity; RaycastHit hit;
            for (int i = 0; i < 60; i++)
            {
                Vector3 p = i == 0 ? near : new Vector3(b.center.x + Random.Range(-.32f, .32f) * b.size.x, near.y, b.center.z + Random.Range(-.32f, .32f) * b.size.z); if (!Physics.Raycast(new Vector3(p.x, b.max.y + 5f, p.z), Vector3.down, out hit, b.size.y + 60f, World, QueryTriggerInteraction.Ignore)) continue;
                p = hit.point; if (Loop.Map.IsBelowFallFailsafe(p.y) || p.y > near.y + 30f) continue; if (Physics.SphereCast(p + Vector3.up * 14f, 11f, Vector3.up, out hit, 60f, World, QueryTriggerInteraction.Ignore)) continue;
                int walls = 0; for (int k = 0; k < 8; k++) if (Physics.Raycast(p + Vector3.up * 14f, Way(k * 45f), 26f, World, QueryTriggerInteraction.Ignore)) walls++;
                float s = -walls * 14f - Vector3.Distance(p, near) * .18f - Flat(p - b.center).magnitude * .55f - Mathf.Abs(p.y - near.y) * .6f; if (s <= score) continue; score = s; best = p;
            }
            return best;
        }

        // ---- hanging in the air like a conductor
        void Hang(float beat)
        {
            Grounded = false; Diving = Gliding = Riding = false; Crouch = 0f; Vector3 d = Flat(PlayerFeet - Feet); if (d.sqrMagnitude > .01f) Yaw = Mathf.LerpAngle(Yaw, HeadingOf(d), 1f - Mathf.Exp(-4f * Time.deltaTime));
            float a = Clock * (2.2f + beat); LeftHand = new Vector3(-.52f - .16f * Mathf.Sin(a), 1.38f + .32f * Mathf.Sin(a * 1.5f), .34f); RightHand = new Vector3(.52f + .16f * Mathf.Sin(a + .8f), 1.42f + .32f * Mathf.Cos(a * 1.5f), .34f); Aim = Vector3.zero;
            Fx.Glow(Feet + Vector3.up * 1.1f, 3.4f, new Color(Violet.r, Violet.g, Violet.b, .38f)); Fx.Glow(Feet + Quaternion.Euler(0f, Yaw, 0f) * RightHand, .5f, Violet); Fx.Glow(Feet + Quaternion.Euler(0f, Yaw, 0f) * LeftHand, .5f, Violet);
        }
        void Glide(Vector3 to_, float rate, float dt) { Vector3 next = Vector3.Lerp(Feet, to_, 1f - Mathf.Exp(-rate * dt)); Velocity = (next - Feet) / Mathf.Max(.001f, dt); Feet = next; }

        protected override void Introduce(float dt, float share)
        {
            Glide(stage + Vector3.up * Mathf.Lerp(34f, 19f, share), 3f, dt); Hang(2f); for (int i = 0; i < lamps.Count; i++) { bool on = share > .25f + i * .17f; if (on && !lamps[i].On) { lamps[i].On = true; SpeedModifierBus.RaiseSfx("boss_spotlight", lamps[i].At, .9f); Fx.Star(lamps[i].Lens, 3f, White, .25f); } lamps[i].Step(this, dt, false); }
        }

        protected override void Guard(float dt)
        {
            age += dt; blind = Mathf.Max(0f, blind - dt);
            switch (now)
            {
                case Do.Lights: Lighting(dt); break;
                case Do.Dark: Falling(dt, .95f, 6.6f); break;
                case Do.Takeoff: Launching(dt); break;
                case Do.Chase: Chasing(dt); break;
                case Do.Crash: Crashing(dt); break;
                case Do.Rise: Rising(dt); break;
                case Do.Drop: Dropping(dt); break;
                default: Next(); break;
            }
        }
        void Next() { int s = Song; if (s <= 1) Lights(); else if (s == 2) Takeoff(); else Rise(); }

        // ================================================================ one: the lights
        sealed class Lamp : System.IDisposable
        {
            internal SpeedProp Prop; internal Transform Body; Transform cone, pool; MeshRenderer coneSkin, poolSkin; readonly MaterialPropertyBlock tint = new MaterialPropertyBlock(); SphereCollider solid; internal Vector3 Home, At, Aim, Lens; internal bool On, Broken, Lit; internal float Health = Tough, Wait, Phase; Vector3 fall; float spin;
            internal const float Scale = 3.1f, Tough = 420f, Wide = 3.0f;
            internal static Lamp Create(Transform parent, Vector3 at, int seed)
            {
                var l = new Lamp { Home = at, At = at, Phase = seed * 1.7f }; l.Body = new GameObject("Stage light").transform; l.Body.SetParent(parent, false); l.Body.position = at; l.Prop = SpeedProps.Create("stage_light", l.Body); l.Prop.Root.localScale = Vector3.one * Scale; l.Prop.Tint(Violet, White);
                var b = new SpeedMeshBuilder(); var black = SpeedPalette.Ink * 1.7f; black.a = 1f; b.Box(new Vector3(0f, .22f, 0f), new Vector3(4.4f, .16f, .16f), Quaternion.identity, black); b.Box(new Vector3(0f, .72f, 0f), new Vector3(4.4f, .16f, .16f), Quaternion.identity, black); for (int i = 0; i < 6; i++) b.Box(new Vector3(-1.85f + i * .74f, .47f, 0f), new Vector3(.09f, .70f, .09f), Quaternion.Euler(0f, 0f, i % 2 == 0 ? 44f : -44f), SpeedPalette.Steel);
                for (int s = -1; s <= 1; s += 2) { b.Sphere(new Vector3(s * 2.35f, .47f, 0f), .52f, 8, 12, black); b.Shade = false; b.Torus(new Vector3(s * 2.35f, .10f, 0f), Quaternion.identity, .34f, .07f, 14, 5, Violet); b.Shade = true; }
                var truss = new GameObject("Truss"); truss.transform.SetParent(l.Body, false); SpeedGlowMaterials.Attach(truss, b.Build("Light truss"), SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Opaque, false));
                l.solid = l.Body.gameObject.AddComponent<SphereCollider>(); l.solid.radius = 1.6f; l.solid.center = Vector3.down * 1.2f; l.solid.isTrigger = false; l.Body.gameObject.layer = 0;
                var c = new GameObject("Light cone"); c.transform.SetParent(parent, false); l.cone = c.transform; l.coneSkin = SpeedGlowMaterials.Attach(c, LightCone(), SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive, false)); c.SetActive(false);
                var p = new GameObject("Light pool"); p.transform.SetParent(parent, false); l.pool = p.transform; l.poolSkin = SpeedGlowMaterials.Attach(p, Pool(), SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive, false)); p.SetActive(false); return l;
            }
            static Mesh disc; static Mesh Pool() { if (disc != null) return disc; var b = new SpeedMeshBuilder { Shade = false }; Color mid = Color.white, rim = Color.white, off = Color.white; mid.a = .15f; rim.a = .60f; off.a = 0f; const int n = 36; for (int i = 0; i < n; i++) { float p = i / (float)n * 6.28318f, q = (i + 1) / (float)n * 6.28318f; Vector3 a = new Vector3(Mathf.Cos(p), 0f, Mathf.Sin(p)), c = new Vector3(Mathf.Cos(q), 0f, Mathf.Sin(q)); b.QuadColors(Vector3.zero, Vector3.zero, c * .9f, a * .9f, mid, mid, mid, mid); b.QuadColors(a * .9f, c * .9f, c, a, rim, rim, rim, rim); b.QuadColors(a, c, c * 1.12f, a * 1.12f, rim, rim, off, off); } return disc = b.Build("Light pool"); }
            internal void Listen(BossHeadliner boss) { SpeedTargets.Add(solid, "stage light", (damage, at) => boss.HitLamp(this, damage, at)); }

            /// <summary>Hunts, shines, or falls.</summary>
            internal void Step(BossHeadliner boss, float dt, bool hunt)
            {
                Lit = false;
                if (Broken)
                {
                    if (Body == null) return; fall += Vector3.down * 20f * dt; RaycastHit g; if (fall.sqrMagnitude > .01f && Physics.Raycast(Body.position, fall.normalized, out g, fall.magnitude * dt + .9f, World, QueryTriggerInteraction.Ignore)) { boss.Fx.Star(g.point, 3.4f, Gold, .3f); boss.Fx.Ring(g.point + Vector3.up * .1f, Vector3.up, 5f, White, .4f); SpeedModifierBus.RaiseSfx("riff_landing", g.point, .8f); fall = Vector3.zero; spin = 0f; Object.Destroy(Body.gameObject, 2.5f); Body = null; Prop = null; return; }
                    Body.position += fall * dt; Body.rotation *= Quaternion.Euler(spin * dt, spin * .6f * dt, spin * .8f * dt); if (Body.position.y < boss.floor - 80f) { Object.Destroy(Body.gameObject); Body = null; } return;
                }
                float t = boss.Clock + Phase; At = Home + new Vector3(Mathf.Sin(t * .43f) * 2.2f, Mathf.Sin(t * .9f) * .5f, Mathf.Cos(t * .37f) * 2.2f); Body.position = At; Vector3 hub = At + Vector3.down * .45f * Scale;
                Vector3 look = Aim - hub; if (look.sqrMagnitude < 1f) look = Vector3.down; Quaternion turn = Quaternion.LookRotation(look.normalized, Vector3.up); float yaw = turn.eulerAngles.y; Body.rotation = Quaternion.Euler(0f, yaw, 0f); Vector3 pin = new Vector3(0f, -.45f, 0f); Prop.Turn("Head", pin, Quaternion.Euler(turn.eulerAngles.x, 0f, 0f)); Lens = hub + look.normalized * .28f * Scale;
                bool shine = On && Wait <= 0f; Wait = Mathf.Max(0f, Wait - dt); cone.gameObject.SetActive(shine); pool.gameObject.SetActive(shine); Prop.Glow(shine ? .8f : .1f, shine ? .5f : 0f); if (!shine) return;
                if (hunt) Hunt(boss, dt);
                look = Aim - Lens; float far = look.magnitude; Vector3 dir = look / Mathf.Max(.01f, far); RaycastHit hit; float reach = far + 14f; bool ground = Physics.Raycast(Lens, dir, out hit, reach, World, QueryTriggerInteraction.Ignore); if (ground) reach = hit.distance; float wide = Wide * Mathf.Clamp(reach / 22f, .5f, 1.5f);
                Vector3 toYou = boss.PlayerChest - Lens; float along = Vector3.Dot(toYou, dir); Lit = boss.PlayerUp && !boss.Hidden && along > 1f && along < reach + 1.4f && (toYou - dir * along).magnitude < wide * along / reach + .35f && Clear(Lens, boss.PlayerChest);
                Color colour = Color.Lerp(White, Red, boss.hot); cone.SetPositionAndRotation(Lens, Quaternion.LookRotation(dir)); cone.localScale = new Vector3(wide, wide, reach); colour.a = Lit ? .50f : .26f; tint.SetColor(ColourId, colour); coneSkin.SetPropertyBlock(tint);
                if (ground) { Quaternion lie = Quaternion.FromToRotation(Vector3.up, hit.normal); pool.SetPositionAndRotation(hit.point + hit.normal * .07f, lie); pool.localScale = Vector3.one * wide; colour.a = .75f; tint.SetColor(ColourId, colour); poolSkin.SetPropertyBlock(tint); } else pool.gameObject.SetActive(false);
                boss.Fx.Glow(Lens, Lit ? 3.6f : 2.1f, Lit ? Color.Lerp(White, Red, boss.hot) : White);
            }
            Vector3 last; void Hunt(BossHeadliner boss, float dt)
            {
                bool sees = boss.PlayerUp && !boss.Hidden && Clear(Lens, boss.PlayerChest); if (sees) last = boss.PlayerFeet + boss.PlayerVelocity * .12f; float t = boss.Clock * 1.1f + Phase * 3f; Vector3 want = sees ? last : last + new Vector3(Mathf.Cos(t), 0f, Mathf.Sin(t)) * 7f; float d = Vector3.Distance(Aim, want);
                Aim = Vector3.MoveTowards(Aim, want, (Mathf.Lerp(7.5f, 11.5f, boss.Hard) + (4 - boss.Standing) * .7f + Mathf.Max(0f, d - 12f) * 1.5f) * dt);
            }
            internal void Break(BossHeadliner boss)
            {
                Broken = true; SpeedTargets.Remove(solid); if (solid != null) solid.enabled = false; cone.gameObject.SetActive(false); pool.gameObject.SetActive(false); Prop.Glow(0f, 0f); fall = Random.insideUnitSphere * 5f + Vector3.up * 3f; spin = Random.Range(120f, 260f);
                boss.Fx.Star(Lens, 6f, White, .3f); boss.Fx.Star(Lens, 3.4f, Gold, .45f); for (int i = 0; i < 7; i++) boss.Fx.Zap(Lens, Lens + Random.onUnitSphere * 5f, White, .4f, .05f);
            }
            public void Dispose() { SpeedTargets.Remove(solid); if (cone != null) Object.Destroy(cone.gameObject); if (pool != null) Object.Destroy(pool.gameObject); if (Body != null) Object.Destroy(Body.gameObject); Body = null; }
        }
        static readonly int ColourId = Shader.PropertyToID("_Color");
        readonly List<Lamp> lamps = new List<Lamp>(); int Standing { get { int n = 0; foreach (var l in lamps) if (!l.Broken) n++; return n; } }

        void Lights()
        {
            foreach (var l in lamps) l.Dispose(); lamps.Clear(); int n = Guest ? 3 : 4; bool again = opened > 0; if (again) n = 2; float turn = Random.Range(0f, 90f); hot = 0f; blind = 0f;
            for (int i = 0; i < n; i++)
            {
                Vector3 at = stage; for (int k = 0; k < 8; k++) { Vector3 over = stage + Way(turn + i * 360f / n + k * 11f) * Mathf.Lerp(20f, 11f, k / 7f); RaycastHit g; float y = Floor(over + Vector3.up * 26f, 0f, 60f, out g) ? Mathf.Clamp(g.point.y, floor, floor + 12f) : floor; at = new Vector3(over.x, y + 14f + i % 2 * 3f, over.z); if (!Physics.CheckSphere(at, 3f, World, QueryTriggerInteraction.Ignore) && Clear(at, stage + Vector3.up * 14f, 1f)) break; }
                if (hung.Count >= 4) at = hung[(i * 2 + (i >= hung.Count / 2 ? 1 : 0) + opened) % hung.Count]; // the map's own rig, corners first
                var l = Lamp.Create(Loop.transform, at, i); l.Listen(this); l.Aim = stage + Way(turn + i * 360f / n) * 6f; l.On = again; lamps.Add(l);
            }
            Go(Do.Lights); if (again) SpeedModifierBus.RaiseSfx("boss_spotlight", stage, 1f);
        }
        float HitLamp(Lamp l, float damage, Vector3 at)
        {
            if (l.Broken || !l.On || now != Do.Lights) return 0f; float took = Mathf.Min(l.Health, damage); l.Health -= took; Fx.Star(at, .7f, Gold, .14f); if (l.Health <= 0f) Out(l); return took;
        }
        void Out(Lamp l)
        {
            if (l.Broken) return; l.Break(this); int left = Standing; SpeedModifierBus.RaiseSfx("kill_drum_" + Mathf.Clamp(5 - left, 1, 8), Vector3.zero, 1f); SpeedModifierBus.RaiseSfx("boss_hurt", l.At, .7f); SpeedHeat.Earn(HeatEvent.HazardPass);
            if (left > 0) return; Go(Do.Dark); hot = 0f; from = Feet; Vector3 p; to = Place(PlayerFeet, 8f, 17f, Yaw, out p) ? p : stage; SpeedModifierBus.RaiseSfx("crowd_cheer", Vector3.zero, .8f);
        }
        void Lighting(float dt)
        {
            if (age < dt * 1.5f && opened == 0) Slam(Loop, "SONG ONE", "THE LIGHTS");
            Vector3 over = stage + new Vector3(Mathf.Sin(Clock * .31f) * 7f, 19f + Mathf.Sin(Clock * .8f), Mathf.Cos(Clock * .27f) * 7f); Glide(over, 1.6f, dt); Hang(hot * 6f); int lit = 0;
            foreach (var l in lamps) { l.Step(this, dt, true); if (l.Lit) lit++; if (!l.Broken && PlayerUp && Vector3.Distance(PlayerChest, l.At + Vector3.down * 1.2f) < 3.4f && (SpeedHeat.Warping || PlayerVelocity.magnitude > 30f)) { Out(l); if (now != Do.Lights) return; } }
            foreach (var l in lamps) if (!l.On && !l.Broken) l.On = true;
            if (blind <= 0f && lit > 0) { if (hot <= .01f) SpeedModifierBus.RaiseSfx("boss_spotlight", Vector3.zero, .6f); hot += dt / Mathf.Lerp(1.35f, .85f, Hard) * (1f + .2f * (lit - 1)); } else hot = Mathf.Max(0f, hot - dt * 1.1f);
            if (hot < 1f) return; hot = 0f; blind = 1.4f; SpeedVoice.Say("headliner_attack", SpeedVoice.Line, 1f, Voice); SpeedModifierBus.RaiseSfx("boss_snipe", PlayerChest, 1f);
            Vector3 at = PlayerChest, source = at; foreach (var l in lamps) if (l.Lit) { Fx.Zap(l.Lens, at + Vector3.down * .3f, White, .4f, .06f); source = l.Lens; l.Wait = .8f; } Fx.Star(at + Vector3.down * .5f + (source - at).normalized * .9f, 1.5f, White, .2f); Strike(32f, source, Vector3.up * 1.3f + Flat(at - stage).normalized * .4f, 17f);
        }

        /// <summary>From wherever this one is to the floor near you, and open.</summary>
        void Falling(float dt, float seconds, float open)
        {
            float t = Mathf.Clamp01(age / seconds); Vector3 at = Vector3.Lerp(from, to, t); at.y = Mathf.Lerp(from.y, to.y, t * t) + Mathf.Sin(t * Mathf.PI) * 2f; Velocity = (at - Feet) / Mathf.Max(.001f, dt); Feet = at; Grounded = false; Diving = true; Riding = false; Crouch = .3f; LeftHand = new Vector3(-.7f, 1.6f, 0f); RightHand = new Vector3(.7f, 1.6f, 0f); Yaw += 420f * dt; foreach (var l in lamps) l.Step(this, dt, false); StepCraft(dt);
            if (t < 1f) return; Feet = to; Grounded = true; Diving = false; Velocity = Vector3.zero; Fx.Ring(Feet + Vector3.up * .1f, Vector3.up, 6f, Violet, .45f); SpeedModifierBus.RaiseSfx("riff_landing", Feet, 1f); opened++; Go(Do.Down); OpenUp(Guest ? open - .8f : open);
        }

        protected override void Opened_(float dt)
        {
            age += dt; foreach (var l in lamps) l.Step(this, dt, false); StepCraft(dt); StepRings(dt);
            if (wind != null) { Wind(dt); Vector3 v = PlayerFeet, side = Flat(Feet - v); side = side.sqrMagnitude > .1f ? side.normalized : Way(Yaw); Vector3 want = v + side * 6.5f + Vector3.up * .6f; want = Column(want, WindRadius * .8f); Glide(want, 2.6f, dt); Grounded = false; Diving = true; Crouch = .25f; Yaw += 200f * dt; LeftHand = new Vector3(-.6f, 1.7f, .1f); RightHand = new Vector3(.6f, 1.5f, -.1f); }
            else { Grounded = true; Diving = false; Velocity = Vector3.zero; Vector3 d = Flat(PlayerFeet - Feet); if (d.sqrMagnitude > .01f) Yaw = Mathf.MoveTowardsAngle(Yaw, HeadingOf(d), 260f * dt); Crouch = .66f + Mathf.Sin(Clock * 4f) * .03f; LeftHand = new Vector3(-.26f, .62f, .38f); RightHand = new Vector3(.16f, 1.02f, .30f); }
            for (int i = 0; i < 3; i++) { float k = Clock * 4.6f + i * 2.094f; Fx.Glow(Head + new Vector3(Mathf.Cos(k) * .32f, .26f, Mathf.Sin(k) * .32f), .2f, new Color(1f, .85f, .25f, .95f)); }
        }
        protected override void Closed(bool used)
        {
            if (used) opened = 0; if (wind != null && Song != 3) EndWind(); if (!used) Lift(14f, 14f); foreach (var r in rings) if (r.Body != null) Object.Destroy(r.Body.gameObject); rings.Clear(); Next();
        }

        // ================================================================ two: the chase
        Transform craft, frame; readonly Transform[] rotors = new Transform[4]; Vector3 flat, course = Vector3.forward, goal; float pace, sinceRing, burst, wreck; int streak, rounds; bool down; Vector3 wreckV;
        sealed class Hoop { internal Transform Body; internal MeshRenderer Skin; internal Vector3 At, Way; internal float Age; internal bool Done; }
        readonly List<Hoop> rings = new List<Hoop>(); Vector3 lastYou; static Mesh hoop; const float HoopRadius = 4.2f;

        void Takeoff()
        {
            foreach (var l in lamps) l.Dispose(); lamps.Clear(); DropCraft(); Go(Do.Takeoff); streak = 0; from = Feet; Slam(Loop, "SONG TWO", "THE CHASE"); SpeedModifierBus.RaiseSfx("boss_rev", Feet, 1f); SpeedVoice.Say("headliner_taunt", SpeedVoice.Line, 1f, Voice);
            craft = new GameObject("Headliner ultralight").transform; craft.SetParent(Loop.transform, false);
            if (SpeedUltralightArt.Ready)
            {
                SpeedUltralightArt.Add(craft, "Gondola", "gondola"); SpeedUltralightArt.Add(craft, "Lamps", "glow"); frame = new GameObject("Frame").transform; frame.SetParent(craft, false); frame.localPosition = SpeedUltralight.Hub; SpeedUltralightArt.Add(frame, "Wings", "frame"); SpeedUltralightArt.Add(frame, "Wing lamps", "frameglow");
                for (int i = 0; i < 4; i++) { var duct = new GameObject("Duct").transform; duct.SetParent(frame, false); duct.localPosition = SpeedUltralight.Ducts[i] - SpeedUltralight.Hub; SpeedUltralightArt.Add(duct, "Duct", "duct"); SpeedUltralightArt.Add(duct, "Duct lamps", "ductglow"); rotors[i] = new GameObject("Rotor").transform; rotors[i].SetParent(duct, false); rotors[i].localPosition = SpeedUltralight.RotorInDuct; SpeedUltralightArt.Add(rotors[i], "Blades", "rotor"); }
            }
            craft.position = Feet + Vector3.up * 24f; down = false; course = Way(Yaw); pace = 14f; sinceRing = 0f; burst = 4f; Runtime.PuppetGun(Index, "ump"); PickGoal();
        }
        void DropCraft() { if (craft != null) Object.Destroy(craft.gameObject); craft = frame = null; down = false; }
        void Launching(float dt)
        {
            // It comes down over the stage, picks its pilot up, and is gone.
            float t = Mathf.Clamp01(age / 1.5f); Vector3 meet = from + Vector3.up * 9f; craft.SetPositionAndRotation(Vector3.Lerp(from + Vector3.up * 30f, meet, t * (2f - t)), Quaternion.Euler(0f, Yaw, 0f)); Spin(dt); Vector3 seat = Seat; Vector3 at = Vector3.Lerp(from, seat, t * t); Velocity = (at - Feet) / Mathf.Max(.001f, dt); Feet = at; Grounded = false; Diving = false; Crouch = .1f; LeftHand = new Vector3(-.3f, 2f, .1f); RightHand = new Vector3(.3f, 2f, .1f);
            Fx.Glow(craft.position + Vector3.up, 5f, new Color(Violet.r, Violet.g, Violet.b, .5f)); if (t < 1f) return; Go(Do.Chase); lastYou = PlayerChest; course = Way(HeadingOf(Flat(Feet - PlayerFeet)));
        }
        Vector3 Seat { get { return craft.position + craft.rotation * new Vector3(0f, .23f, 0f); } }
        void Spin(float dt) { for (int i = 0; i < 4; i++) if (rotors[i] != null) rotors[i].localRotation *= Quaternion.Euler(0f, (i % 2 == 0 ? 1f : -1f) * 1400f * dt, 0f); }
        void PickGoal()
        {
            var b = Loop.Map.Bounds; for (int i = 0; i < 10; i++) { Vector3 p = stage + Way(Random.Range(0f, 360f)) * Random.Range(28f, Mathf.Clamp(Mathf.Min(b.extents.x, b.extents.z) * .62f, 40f, 120f)); RaycastHit g; float y = Physics.Raycast(p + Vector3.up * 130f, Vector3.down, out g, 260f, World, QueryTriggerInteraction.Ignore) ? g.point.y : floor; p.y = Mathf.Max(floor, Mathf.Min(y, floor + 40f)) + Random.Range(11f, 30f); if (!b.Contains(new Vector3(p.x, b.center.y, p.z))) continue; goal = p; if (craft == null || Vector3.Distance(p, craft.position) > 34f && Clear(craft.position, p, 2.4f)) return; }
        }
        void Chasing(float dt)
        {
            if (craft == null) { Takeoff(); return; }
            Vector3 at = craft.position; float far = Vector3.Distance(at, PlayerChest); if (Vector3.Distance(at, goal) < 16f || age % 7f < dt) PickGoal();
            // Out of reach but never out of sight, a little slower for every ring you took, and it runs dry in the end.
            float want = (far > 75f ? 17f : far > 45f ? 24f : Mathf.Lerp(31f, 38f, Hard)) - Mathf.Min(10f, streak * 1.7f) - Mathf.Clamp((age - 38f) * .5f, 0f, 14f); pace = Mathf.MoveTowards(pace, Mathf.Max(10f, want), 12f * dt);
            Vector3 dir = (goal - at).normalized; RaycastHit wall; float look = 9f + pace * .8f; if (Physics.SphereCast(at + Vector3.up, 2.6f, course, out wall, look, World, QueryTriggerInteraction.Ignore)) dir = (Vector3.ProjectOnPlane(course, wall.normal).normalized + wall.normal * .9f + Vector3.up * .7f).normalized;
            course = Vector3.RotateTowards(course, dir, (wall.collider != null ? 2.6f : 1.05f) * dt, 0f).normalized; course.y = Mathf.Clamp(course.y, -.45f, .55f); course.Normalize(); Vector3 step = course * pace * dt; if (Physics.SphereCast(at + Vector3.up, 1.4f, course, out wall, step.magnitude + .4f, World, QueryTriggerInteraction.Ignore)) { step = wall.normal * 6f * dt + Vector3.up * 9f * dt; course = Vector3.Reflect(course, wall.normal); }
            at += step; float bank = Mathf.Clamp(Vector3.SignedAngle(Flat(course), Flat(dir), Vector3.up) * -.8f, -42f, 42f); craft.SetPositionAndRotation(at, Quaternion.Slerp(craft.rotation, Quaternion.LookRotation(course) * Quaternion.Euler(6f, 0f, bank), 1f - Mathf.Exp(-4f * dt))); Spin(dt);
            Feet = Seat; Velocity = course * pace; Yaw = HeadingOf(Flat(course)); Grounded = true; Diving = false; Crouch = 1.7088f - 1.2f; LeftHand = new Vector3(-.20f, 1.30f, .36f); Vector3 aimed = PlayerChest + PlayerVelocity * far / 90f - Chest; bool shooting = rounds > 0; Aim = shooting ? aimed.normalized : Vector3.zero; RightHand = shooting ? Quaternion.Euler(0f, -Yaw, 0f) * (aimed.normalized * .5f) + new Vector3(.2f, 1.25f, 0f) : new Vector3(.20f, 1.30f, .36f);
            Fx.Zap(at + craft.right * 1.6f, at + craft.right * 1.6f - course * 2f, Violet, .35f, .06f); Fx.Zap(at - craft.right * 1.6f, at - craft.right * 1.6f - course * 2f, Violet, .35f, .06f); Fx.Glow(at + Vector3.up, 6f, new Color(Violet.r, Violet.g, Violet.b, .30f));
            sinceRing += pace * dt; if (sinceRing > Mathf.Lerp(24f, 30f, Hard)) { sinceRing = 0f; Hang_(at + Vector3.up * .9f, course); }
            StepRings(dt); if (now != Do.Chase) return;
            burst -= dt; if (burst <= 0f && rounds == 0 && PlayerUp && !Hidden && far < 90f && far > 14f && Clear(Chest, PlayerChest)) { rounds = 5; burst = 0f; } if (rounds > 0 && burst <= 0f) { Runtime.PuppetShoot(Index, aimed.normalized, Mathf.Lerp(3.2f, 1.8f, Hard)); rounds--; burst = rounds > 0 ? .13f : Mathf.Lerp(4.2f, 2.6f, Hard); }
            if (PlayerUp && (far < 7.5f || far < 12f && SpeedHeat.Warping)) Caught();
        }
        void Caught()
        {
            Go(Do.Crash); SpeedModifierBus.RaiseSfx("momentum_hit", craft.position, 1f); SpeedModifierBus.RaiseSfx("warp_ram", craft.position, 1f); Fx.Star(craft.position + Vector3.up, 6f, Gold, .4f); for (int i = 0; i < 6; i++) Fx.Zap(craft.position, craft.position + Random.onUnitSphere * 6f, White, .4f, .06f); down = true; wreck = 0f; wreckV = course * pace * .5f + Vector3.up * 5f; Runtime.PuppetHandsFree(Index);
            from = Feet; Vector3 p; to = Place(PlayerFeet, 6f, 18f, HeadingOf(Flat(course)), out p) ? p : stage; float speed = PlayerVelocity.magnitude; if (speed > 16f) SpeedModifierBus.RaiseVelocityImpulse(-PlayerVelocity.normalized, speed - 12f);
        }
        void Crashing(float dt) { StepRings(dt); Falling(dt, 1.15f, 6.8f); }
        void StepCraft(float dt)
        {
            if (craft == null || !down) return; wreck += dt; RaycastHit g; wreckV += Vector3.down * 16f * dt; if (wreckV.sqrMagnitude > .1f && Physics.Raycast(craft.position + Vector3.up, wreckV.normalized, out g, wreckV.magnitude * dt + 1.6f, World, QueryTriggerInteraction.Ignore)) { if (wreckV.magnitude > 5f) { Fx.Star(g.point, 5f, Gold, .35f); Fx.Ring(g.point + Vector3.up * .1f, Vector3.up, 7f, Violet, .5f); SpeedModifierBus.RaiseSfx("boss_hurt", g.point, .8f); } wreckV = Vector3.zero; } else { craft.position += wreckV * dt; craft.rotation *= Quaternion.Euler(0f, 260f * dt, 40f * dt); }
            if (Random.value < dt * 14f) Fx.Zap(craft.position + Vector3.up, craft.position + Vector3.up + Random.onUnitSphere * 2.4f, Gold, .2f, .04f); if (wreck > 5f) craft.localScale = Vector3.one * Mathf.Max(.01f, 1f - (wreck - 5f) * 2f); if (wreck > 5.5f) DropCraft();
        }

        void Hang_(Vector3 at, Vector3 way)
        {
            if (Physics.CheckSphere(at, 2f, World, QueryTriggerInteraction.Ignore)) return; if (hoop == null) { var b = new SpeedMeshBuilder { Shade = false }; b.Torus(Vector3.zero, Quaternion.identity, HoopRadius, .16f, 40, 6, Color.white); b.Torus(Vector3.zero, Quaternion.identity, HoopRadius * .90f, .05f, 40, 4, Color.white); hoop = b.Build("Headliner ring"); }
            var go = new GameObject("Headliner ring"); go.transform.SetParent(Loop.transform, false); go.transform.SetPositionAndRotation(at, Quaternion.LookRotation(way)); go.transform.localScale = Vector3.one * .1f; var r = new Hoop { Body = go.transform, At = at, Way = way, Skin = SpeedGlowMaterials.Attach(go, hoop, SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive, false)) }; rings.Add(r); if (rings.Count > 9) { Object.Destroy(rings[0].Body.gameObject); rings.RemoveAt(0); }
        }
        readonly MaterialPropertyBlock paint = new MaterialPropertyBlock();
        void StepRings(float dt)
        {
            Vector3 you = PlayerChest; int next = -1; for (int i = 0; i < rings.Count; i++) if (!rings[i].Done) { next = i; break; }
            for (int i = rings.Count - 1; i >= 0; i--)
            {
                var r = rings[i]; r.Age += dt; float size = r.Done ? 1f + r.Age * 3f : Mathf.Clamp01(r.Age * 4f); r.Body.localScale = Vector3.one * size; r.Body.rotation *= Quaternion.Euler(0f, 0f, 40f * dt); Color c = r.Done ? Gold : i == next ? Color.Lerp(Gold, White, .5f + .5f * Mathf.Sin(Clock * 9f)) : Violet; c.a = r.Done ? Mathf.Clamp01(1f - r.Age * 3f) : Mathf.Clamp01((14f - r.Age) * .7f); paint.SetColor(ColourId, c); r.Skin.SetPropertyBlock(paint);
                if (!r.Done && now == Do.Chase && PlayerUp)
                {
                    float was = Vector3.Dot(lastYou - r.At, r.Way), at = Vector3.Dot(you - r.At, r.Way); if (was * at <= 0f && Vector3.Distance(you, lastYou) < 25f && Vector3.Distance(Vector3.Lerp(lastYou, you, Mathf.Abs(was) / Mathf.Max(.001f, Mathf.Abs(was) + Mathf.Abs(at))), r.At) < HoopRadius + .7f) { Taken(i); continue; }
                }
                if (r.Age > (r.Done ? .35f : 14f)) { Object.Destroy(r.Body.gameObject); rings.RemoveAt(i); }
            }
            lastYou = you;
        }
        void Taken(int i)
        {
            var r = rings[i]; r.Done = true; r.Age = 0f; streak++; for (int k = 0; k < i; k++) rings[k].Age = Mathf.Max(rings[k].Age, 13.4f); Vector3 aim = i + 1 < rings.Count ? rings[i + 1].At : craft.position + Vector3.up; Vector3 dir = (aim - PlayerChest).normalized, v = PlayerVelocity; float want = Mathf.Max(46f, Mathf.Min(62f, v.magnitude + 9f)); Vector3 push = dir * want - v; SpeedModifierBus.RaiseVelocityImpulse(push.normalized, push.magnitude);
            Loop.Rig.TopUpSkyjackPack(1f); SpeedHeat.Earn(HeatEvent.GoldRing); SpeedModifierBus.RaiseSfx("track_surge", Vector3.zero, .9f); SpeedModifierBus.RaiseSfx("kill_drum_" + Mathf.Clamp(streak, 1, 8), Vector3.zero, .7f); Fx.Ring(r.At, r.Way, HoopRadius * 2f, Gold, .35f);
        }

        // ================================================================ three: the drop
        const float WindRadius = 17f, WindTop = 58f; Transform wind; Mesh streaks; Vector3[] streakAt; readonly List<Transform> debris = new List<Transform>(); readonly List<Vector3> debrisSpin = new List<Vector3>(); readonly List<SpeedProp> props = new List<SpeedProp>(); SpeedMark mark; float shot, nextShot; readonly List<ChargeLane> lines = new List<ChargeLane>(); readonly Vector3[] lineWay = new Vector3[3]; int fan; bool aiming; Vector3 shotFrom;
        sealed class Disc { internal Transform Body; internal SphereCollider Solid; internal float Health = 330f; }
        readonly List<Disc> discs = new List<Disc>(); int Records { get { return discs.Count; } }
        bool InWind { get { Vector3 d = PlayerFeet - stage; float up = d.y; d.y = 0f; return d.magnitude < WindRadius + 1f && up > -2f; } }
        Vector3 Column(Vector3 p, float r) { Vector3 d = p - stage; float y = d.y; d.y = 0f; d = Vector3.ClampMagnitude(d, r); return stage + d + Vector3.up * y; }

        void Rise()
        {
            if (wind != null) { Go(Do.Drop); Discs(); nextShot = 1.2f; return; }
            DropCraft(); Go(Do.Rise); from = Feet; Slam(Loop, "SONG THREE", "THE STAGE COMES DOWN"); SpeedModifierBus.RaiseSfx("boss_down", stage, 1f); SpeedModifierBus.RaiseSfx("sting_headliner", Vector3.zero, .9f); for (int i = 0; i < 4; i++) Fx.Ring(stage + Vector3.up * (1f + i * 3f), Vector3.up, 12f + i * 5f, i % 2 == 0 ? Violet : White, .5f + i * .15f);
            BuildWind(); mark = SpeedMark.Create(Loop.transform, "THE WIND", Violet); Vector3 toward = stage + Vector3.up * 22f - PlayerFeet; float d = toward.magnitude; Loop.Rig.TopUpSkyjackPack(1f); Vector3 fling = (Flat(toward) * .8f + Vector3.up * Mathf.Max(14f, 26f - Flat(toward).magnitude * .1f)); SpeedModifierBus.RaiseVelocityImpulse(fling.normalized, Mathf.Clamp(fling.magnitude, 20f, 44f));
        }
        void Rising(float dt)
        {
            Wind(dt); float t = Mathf.Clamp01(age / 1.8f); Vector3 at = Vector3.Lerp(from, stage + Vector3.up * WindTop, t * t * (3f - 2f * t)); Velocity = (at - Feet) / Mathf.Max(.001f, dt); Feet = at; Hang(4f); if (t < 1f) return; Discs(); Go(Do.Drop); nextShot = 2f;
        }
        void Discs()
        {
            foreach (var d in discs) Drop(d); discs.Clear(); var b = new SpeedMeshBuilder(); var black = new Color(.05f, .045f, .06f, 1f); b.Frustum(Vector3.zero, Quaternion.identity, 1.25f, 1.25f, .07f, 30, black, black); b.Shade = false; b.Frustum(new Vector3(0f, -.01f, 0f), Quaternion.identity, .42f, .42f, .09f, 20, Violet, Violet); b.Torus(new Vector3(0f, .035f, 0f), Quaternion.identity, 1.25f, .035f, 34, 5, Violet); b.Torus(new Vector3(0f, .075f, 0f), Quaternion.identity, .86f, .012f, 30, 4, new Color(.3f, .24f, .42f)); b.Torus(new Vector3(0f, .075f, 0f), Quaternion.identity, .64f, .012f, 30, 4, new Color(.3f, .24f, .42f)); var mesh = b.Build("Record");
            for (int i = 0; i < 3; i++) { var go = new GameObject("Record"); go.transform.SetParent(Loop.transform, false); SpeedGlowMaterials.Attach(go, mesh, SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Opaque, false)); var d = new Disc { Body = go.transform, Solid = go.AddComponent<SphereCollider>() }; go.layer = 0; d.Solid.radius = 1.3f; SpeedTargets.Add(d.Solid, "record", (damage, at) => HitDisc(d, damage, at)); discs.Add(d); }
        }
        void Drop(Disc d) { SpeedTargets.Remove(d.Solid); if (d.Body != null) Object.Destroy(d.Body.gameObject); }
        float HitDisc(Disc d, float damage, Vector3 at)
        {
            if (now != Do.Drop || d.Health <= 0f) return 0f; float took = Mathf.Min(d.Health, damage); d.Health -= took; Fx.Star(at, .6f, White, .13f); if (d.Health > 0f) return took;
            Vector3 c = d.Body.position; Fx.Star(c, 4f, Violet, .35f); for (int i = 0; i < 6; i++) Fx.Zap(c, c + Random.onUnitSphere * 3.4f, White, .35f, .05f); SpeedModifierBus.RaiseSfx("boss_hurt", c, .8f); SpeedModifierBus.RaiseSfx("kill_drum_" + (5 - discs.Count), Vector3.zero, 1f); discs.Remove(d); Drop(d); if (discs.Count == 0) Fell_(4.8f); return took;
        }
        void Fell_(float seconds) { foreach (var l in lines) l.Hide(); aiming = false; foreach (var d in discs) Drop(d); discs.Clear(); opened++; Go(Do.Down); OpenUp(seconds); }
        protected override bool Cracks(float amount)
        {
            if (now == Do.Chase && craft != null && Vector3.Distance(PlayerChest, craft.position) < 13f) { Caught(); return false; }
            if (now != Do.Drop || !SpeedHeat.Warping || Vector3.Distance(PlayerChest, Chest) > 9f) return false; Through(); return true;
        }
        void Through() { Tricks++; Fx.Star(Chest, 8f, Color.white, .35f); Fx.Star(Chest, 5f, Gold, .5f); for (int i = 0; i < 3; i++) Fx.Ring(Chest, Random.onUnitSphere, 6f + i * 4f, i == 1 ? Gold : Violet, .5f); SpeedModifierBus.RaiseSfx("warp_ram", Chest, 1f); SpeedModifierBus.RaiseSfx("crowd_high", Vector3.zero, .8f); Fell_(7.2f); }

        void Dropping(float dt)
        {
            Wind(dt); Vector3 you = PlayerFeet; float a = Clock * .7f; Vector3 over = Column(stage + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * 10f, WindRadius); over.y = Mathf.Clamp(InWind ? you.y + 1.5f + Mathf.Sin(Clock * .9f) * 4f : floor + WindTop, floor + 16f, floor + WindTop + 8f); Vector3 off = over - you; if (off.magnitude < 7f) over = you + off.normalized * 8f; Glide(over, 1.5f, dt); Hang(3f);
            for (int i = 0; i < discs.Count; i++) { float k = Clock * 1.9f + i * 6.28318f / discs.Count; Vector3 at = Chest + new Vector3(Mathf.Cos(k) * 2.9f, Mathf.Sin(k * 1.3f + i) * .8f, Mathf.Sin(k) * 2.9f); discs[i].Body.position = at; discs[i].Body.rotation = Quaternion.LookRotation(Vector3.Cross(Vector3.up, at - Chest).normalized, (at - Chest).normalized) * Quaternion.Euler(0f, Clock * 420f, 0f); Fx.Glow(at, 2.2f, new Color(Violet.r, Violet.g, Violet.b, .22f)); }
            // HEAT comes with the wind, so one WARP is always on its way.
            if (InWind && SpeedHeat.Live && !SpeedHeat.Warping && !SpeedHeat.Meter.Ready) SpeedHeat.Meter.Add(dt * 3.4f);
            if (PlayerUp && SpeedHeat.Warping && Vector3.Distance(PlayerChest, Chest) < 5f) { Through(); return; }
            Lines(dt);
        }
        /// <summary>A fan of light from the hands: where it will cut is shown first, and it does not follow you any more at the end.</summary>
        void Lines(float dt)
        {
            nextShot -= dt; while (lines.Count < 3) { var l = ChargeLane.Create(Loop.transform); l.Hide(); lines.Add(l); }
            if (!aiming) { if (nextShot > 0f || !PlayerUp || Hidden) return; aiming = true; shot = 0f; fan = opened > 0 || Hard > .4f ? 3 : 2; SpeedModifierBus.RaiseSfx("boss_spotlight", Chest, 1f); if (Random.value < .4f) SpeedVoice.Say("headliner_attack", SpeedVoice.Line, 1f, Voice); }
            float tell = Mathf.Lerp(1.25f, .85f, Hard); shot += dt; float share = shot / tell; if (share < .74f) { shotFrom = Chest; Vector3 dir = (PlayerChest + PlayerVelocity * .12f - shotFrom).normalized; for (int i = 0; i < fan; i++) lineWay[i] = Quaternion.AngleAxis((i - (fan - 1) * .5f) * 15f, Vector3.up) * dir; }
            if (share < 1f) { for (int i = 0; i < 3; i++) if (i < fan) lines[i].Show(shotFrom + lineWay[i] * 1.2f, lineWay[i], 48f, .7f, share, share >= .74f, true, Violet, dt); else lines[i].Hide(); return; }
            aiming = false; nextShot = Mathf.Lerp(2.4f, 1.4f, Hard); SpeedModifierBus.RaiseSfx("boss_snipe", shotFrom, 1f); bool hit = false; for (int i = 0; i < fan; i++) { lines[i].Hide(); Vector3 end = shotFrom + lineWay[i] * 60f; Fx.Beam(shotFrom, end, White, .35f); Fx.Zap(shotFrom, end, Violet, .35f, .22f); float along = Mathf.Clamp(Vector3.Dot(PlayerChest - shotFrom, lineWay[i]), 0f, 60f); if (!hit && Vector3.Distance(shotFrom + lineWay[i] * along, PlayerChest) < 1.15f) { hit = true; Strike(28f, shotFrom, lineWay[i] + Vector3.up * .4f, 12f); } }
        }

        void BuildWind()
        {
            wind = new GameObject("Wind").transform; wind.SetParent(Loop.transform, false); wind.position = stage; streaks = new Mesh { name = "Wind streaks" }; streaks.MarkDynamic(); const int n = 110; streakAt = new Vector3[n]; for (int i = 0; i < n; i++) streakAt[i] = Spot(); SpeedGlowMaterials.Attach(wind.gameObject, streaks, SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive, false)); BuildTower();
            string[] junk = { "Plank", "Cone", "Grille", "Plank", "Cone" }; for (int i = 0; i < 16; i++)
            {
                Transform t; if (i % 4 == 3) { var p = SpeedProps.Create("stage_light", wind); p.Root.localScale = Vector3.one * Random.Range(1.6f, 2.8f); p.Glow(.5f, 0f); props.Add(p); t = p.Root; }
                else { var p = SpeedProps.Create("speaker_stack", wind); foreach (var part in new[] { "Low", "High", "Head", "Cone", "Plank", "Grille", "Wreck" }) p.Show(part, part == junk[i % junk.Length]); p.Root.localScale = Vector3.one * Random.Range(1.4f, 3.2f); props.Add(p); t = p.Root; }
                float a = i * 2.399f, r = Mathf.Lerp(9f, WindRadius + 6f, (i * 37 % 16) / 15f); t.localPosition = new Vector3(Mathf.Cos(a) * r, Random.Range(4f, WindTop + 12f), Mathf.Sin(a) * r); debris.Add(t); debrisSpin.Add(Random.onUnitSphere * Random.Range(30f, 130f));
            }
        }
        /// <summary>From far away the wind is a tower of light: a shell you only see from outside, and rings that climb it.</summary>
        void BuildTower()
        {
            if (shell == null)
            {
                var b = new SpeedMeshBuilder { Shade = false }; const int n = 40; float[] up = { 0f, 5f, 20f, WindTop + 14f }, a = { .34f, .20f, .09f, 0f };
                for (int k = 0; k < n; k++)
                {
                    float p = k / (float)n * 6.28318f, q = (k + 1) / (float)n * 6.28318f; Vector3 l = new Vector3(Mathf.Cos(p), 0f, Mathf.Sin(p)) * WindRadius, r = new Vector3(Mathf.Cos(q), 0f, Mathf.Sin(q)) * WindRadius;
                    for (int s = 0; s < 3; s++) { Color low = Violet, high = Violet; low.a = a[s]; high.a = a[s + 1]; b.QuadColors(l + Vector3.up * up[s], l + Vector3.up * up[s + 1], r + Vector3.up * up[s + 1], r + Vector3.up * up[s], low, high, high, low); }
                }
                shell = b.Build("Wind shell"); b = new SpeedMeshBuilder { Shade = false }; b.Torus(Vector3.zero, Quaternion.identity, WindRadius, .13f, 48, 4, Color.white); band = b.Build("Wind ring");
            }
            var tower = new GameObject("Wind shell"); tower.transform.SetParent(wind, false); SpeedGlowMaterials.Attach(tower, shell, SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive, true));
            for (int i = 0; i < bands.Length; i++) { var go = new GameObject("Wind ring"); go.transform.SetParent(wind, false); bands[i] = SpeedGlowMaterials.Attach(go, band, SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive, false)); }
        }
        static Mesh shell, band; readonly MeshRenderer[] bands = new MeshRenderer[6];
        void Climb()
        {
            const float tall = WindTop + 14f; for (int i = 0; i < bands.Length; i++)
            {
                if (bands[i] == null) continue; float y = Mathf.Repeat(Clock * 17f + i * tall / bands.Length, tall), t = y / tall; var way = bands[i].transform; way.localPosition = Vector3.up * y; float wide = .94f + .07f * Mathf.Sin(Clock * 2.1f + i * 1.7f); way.localScale = new Vector3(wide, 1f, wide); way.localRotation = Quaternion.Euler(Mathf.Sin(Clock * 1.3f + i) * 4f, 0f, Mathf.Cos(Clock * 1.1f + i * 2f) * 4f);
                Color c = i % 3 == 0 ? White : Violet; c.a = .62f * Mathf.Clamp01(t * 6f) * Mathf.Clamp01((1f - t) * 2.2f); paint.SetColor(ColourId, c); bands[i].SetPropertyBlock(paint);
            }
        }
        static Vector3 Spot() { Vector2 c = Random.insideUnitCircle * (WindRadius + 1f); return new Vector3(c.x, Random.Range(0f, WindTop + 24f), c.y); }
        void Wind(float dt)
        {
            if (wind == null) return; Climb(); Vector3 eye = Loop.Rig.Head.transform.position - stage; int n = streakAt.Length; if (verts == null) { verts = new Vector3[n * 4]; cols = new Color[n * 4]; tris = new int[n * 6]; for (int i = 0; i < n; i++) { int v = i * 4, k = i * 6; tris[k] = v; tris[k + 1] = v + 1; tris[k + 2] = v + 2; tris[k + 3] = v; tris[k + 4] = v + 2; tris[k + 5] = v + 3; } }
            for (int i = 0; i < n; i++)
            {
                Vector3 p = streakAt[i]; p.y += (30f + i % 5 * 7f) * dt; if (p.y > WindTop + 24f) { p = Spot(); p.y = 0f; } streakAt[i] = p; Vector3 side = Vector3.Cross(Vector3.up, eye - p); side = side.sqrMagnitude > .01f ? side.normalized * (.03f + i % 3 * .012f) : Vector3.right * .03f; float len = 3.4f + i % 4; int v = i * 4; verts[v] = p - side; verts[v + 1] = p + side; verts[v + 2] = p + side + Vector3.up * len; verts[v + 3] = p - side + Vector3.up * len; Color c = i % 4 == 0 ? White : Violet; float near = Mathf.Clamp01((eye - p).magnitude / 4f); c.a = .5f * near * Mathf.Clamp01(p.y / 8f); Color tail = c; tail.a = 0f; cols[v] = cols[v + 1] = tail; cols[v + 2] = cols[v + 3] = c;
            }
            streaks.Clear(); streaks.vertices = verts; streaks.colors = cols; streaks.triangles = tris; streaks.bounds = new Bounds(Vector3.up * WindTop * .5f, new Vector3(60f, WindTop + 60f, 60f));
            for (int i = 0; i < debris.Count; i++) { var t = debris[i]; if (t == null) continue; Vector3 p = t.localPosition; p.y -= (2.2f + i % 4 * 1.6f) * dt; if (p.y < 1f) p.y = WindTop + 14f; t.localPosition = p; t.localRotation *= Quaternion.Euler(debrisSpin[i] * dt); }
            bool inside = InWind; if (mark != null) mark.Step(stage + Vector3.up * Mathf.Clamp(PlayerFeet.y - floor + 4f, 14f, WindTop), Loop.Rig.Head.transform, inside ? 999f : 4f);
            if (!inside || !PlayerUp) return; float up = PlayerFeet.y - floor, wish = Mathf.Clamp((WindTop - 6f - up) * .9f, -4f, 21f), have = PlayerVelocity.y; if (have < wish) SpeedModifierBus.RaiseVelocityImpulse(Vector3.up, Mathf.Min(wish - have, 46f * dt)); Vector3 out_ = Flat(PlayerFeet - stage); if (out_.magnitude > WindRadius - 4f) SpeedModifierBus.RaiseVelocityImpulse(-out_.normalized, 9f * dt); Loop.Rig.TopUpSkyjackPack(dt * .5f);
        }
        Vector3[] verts; Color[] cols; int[] tris;
        void EndWind()
        {
            foreach (var d in discs) Drop(d); discs.Clear(); foreach (var p in props) p.Dispose(); props.Clear(); debris.Clear(); debrisSpin.Clear(); if (mark != null) Object.Destroy(mark.gameObject); mark = null; if (wind != null) Object.Destroy(wind.gameObject); wind = null; if (streaks != null) Object.Destroy(streaks); streaks = null;
        }

        // ---- for the tests
        internal int LampsLeft { get { return Standing; } }
        internal bool BreakOne() { foreach (var l in lamps) if (!l.Broken) { Out(l); return true; } if (discs.Count > 0) { HitDisc(discs[0], 9999f, discs[0].Body.position); return true; } return false; }
        internal bool NextRing(out Vector3 at, out Vector3 way) { foreach (var r in rings) if (!r.Done && r.Age > .3f) { at = r.At; way = r.Way; return true; } at = way = Vector3.zero; return false; }
    }
}
#endif
