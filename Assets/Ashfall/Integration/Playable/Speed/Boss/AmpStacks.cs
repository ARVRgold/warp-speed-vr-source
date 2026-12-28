#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Speed.AllNighter;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Boss
{
    /// <summary>
    /// Speaker stacks standing around a fight. RIOT breaks on them; NOISE COMPLAINT is about breaking them yourself. A broken stack
    /// howls for a while: step into the feedback and it throws you back into the air. Later the roadies drop a new one.
    /// </summary>
    public sealed class AmpStacks : MonoBehaviour
    {
        public const float Width = 2f, Tall = 4.2f, Deep = 1.1f, HowlSeconds = 11f, HowlRadius = 2.3f, HowlThrow = 19f;
        public sealed class Stack
        {
            internal Vector3 At; internal Quaternion Turn; internal SpeedProp Prop; internal BoxCollider Solid; internal bool Up, Landing; internal float BrokenAt = -9f, Age, BackIn, Health = 1f, Hum, Shake, ThrownAt = -9f; internal string Id;
            public bool Standing { get { return Up && !Landing; } } public Vector3 Position { get { return At; } } public float HealthLeft { get { return Health; } }
        }
        struct Bit { public Transform T; public Vector3 V, Spin; public float Life, Floor; public bool Rest; }

        public static AmpStacks Active { get; private set; }
        internal readonly List<Stack> All = new List<Stack>(); readonly List<Bit> bits = new List<Bit>();
        /// <summary>Hit points of a stack against guns and blades; 0: only a boss or a WARP breaks it.</summary>
        internal float Toughness;
        /// <summary>Seconds until a new one falls from the rafters; 0: broken stays broken.</summary>
        internal float RestockSeconds = 12f;
        /// <summary>A guest's copy of the host's stacks: it stands and breaks as the host says, and only your own WARP is quicker.</summary>
        internal bool Mirror;
        /// <summary>A stack went down: where, and whether you did it.</summary>
        internal event Action<Stack, bool> Broke;
        R23PlayableLoop loop; Mesh howl; readonly List<MeshRenderer> howls = new List<MeshRenderer>(); float beat; Vector3 bodyWas;

        internal static AmpStacks Raise(R23PlayableLoop loop)
        {
            if (Active != null) Destroy(Active.gameObject);
            var a = new GameObject("Speaker stacks").AddComponent<AmpStacks>(); a.transform.SetParent(loop.transform, false); a.loop = loop; Active = a; return a;
        }
        internal static void Clear() { if (Active != null) { Destroy(Active.gameObject); Active = null; } }
        void OnDestroy() { if (Active == this) Active = null; foreach (var s in All) { SpeedTargets.Remove(s.Solid); s.Prop?.Dispose(); } foreach (var b in bits) if (b.T != null) Destroy(b.T.gameObject); if (howl != null) Destroy(howl); }

        /// <summary>Stands count stacks around a point, each facing it, on open floor. Returns how many found a place.</summary>
        internal int Ring(BotPuppet eyes, Vector3 centre, int count, float near, float far)
        {
            int placed = 0;
            for (int i = 0; i < count; i++) { Vector3 at; if (Spot(eyes, centre, near, far, i * 360f / count, out at)) { Stand(at, centre, i * .12f); placed++; } }
            return placed;
        }
        bool Spot(BotPuppet eyes, Vector3 centre, float near, float far, float towards, out Vector3 at)
        {
            for (int t = 0; t < 4; t++)
            {
                if (!eyes.Place(centre, near, far, towards + t * 19f, out at, Tall + .4f, .95f)) continue;
                bool crowded = false; foreach (var s in All) crowded |= (s.At - at).sqrMagnitude < 49f; if (!crowded) return true;
            }
            at = Vector3.zero; return false;
        }

        /// <summary>Carries one stack that was left behind to where the fight is now.</summary>
        internal void Follow(BotPuppet eyes, Vector3 centre, float near, float far, float lost)
        {
            Stack behind = null; int close = 0; foreach (var s in All) { if (!s.Up) continue; float d = (s.At - centre).magnitude; if (d < far + 8f) close++; else if (d > lost && s.Standing) behind = s; }
            Vector3 at; if (behind == null || close >= 5 || !Spot(eyes, centre, near, far, UnityEngine.Random.Range(0f, 360f), out at)) return;
            Vector3 way = centre - at; way.y = 0f; behind.At = at; if (way.sqrMagnitude > .1f) behind.Turn = Quaternion.LookRotation(way); behind.Solid.transform.SetPositionAndRotation(at + Vector3.up * (Tall * .5f), behind.Turn); Drop(behind, 0f);
        }

        /// <summary>A guest's copy does what the host's stacks did.</summary>
        internal void Follow(Vector3[] at, float[] yaw, bool[] up, int count)
        {
            for (int i = 0; i < count; i++)
            {
                Quaternion turn = Quaternion.Euler(0f, yaw[i], 0f); if (i >= All.Count) { var fresh = Stand(at[i], at[i] + turn * Vector3.forward, up[i] ? i * .12f : 0f); if (!up[i]) { fresh.Up = fresh.Landing = false; fresh.Age = HowlSeconds; foreach (var p in new[] { "Low", "High", "Head" }) fresh.Prop.Show(p, false); fresh.Prop.Show("Wreck", true); fresh.Prop.Root.SetPositionAndRotation(at[i], turn); } continue; }
                var s = All[i]; if (!up[i]) { if (s.Up) Break(s, UnityEngine.Random.onUnitSphere, false); continue; }
                bool moved = (s.At - at[i]).sqrMagnitude > .5f; if (s.Up && !moved || !s.Up && Time.time - s.BrokenAt < 1.5f) continue;
                s.At = at[i]; s.Turn = turn; s.Solid.transform.SetPositionAndRotation(at[i] + Vector3.up * (Tall * .5f), turn); Hide(i); Drop(s, 0f);
            }
        }

        internal Stack Stand(Vector3 at, Vector3 facing, float delay = 0f)
        {
            Vector3 way = facing - at; way.y = 0f; var s = new Stack { At = at, Turn = way.sqrMagnitude > .1f ? Quaternion.LookRotation(way) : Quaternion.identity, Id = "amp/" + All.Count };
            s.Prop = SpeedProps.Create("speaker_stack", transform); foreach (var p in new[] { "Cone", "Plank", "Grille", "Wreck" }) s.Prop.Show(p, false);
            var solid = new GameObject("Stack body"); solid.transform.SetParent(transform, false); solid.layer = 0; solid.transform.SetPositionAndRotation(at + Vector3.up * (Tall * .5f), s.Turn); s.Solid = solid.AddComponent<BoxCollider>(); s.Solid.size = new Vector3(Width, Tall, Deep); s.Solid.enabled = false;
            All.Add(s); Drop(s, delay); SpeedTargets.Add(s.Solid, s.Id, (damage, where) => Hurt(s, damage, where)); return s;
        }
        void Drop(Stack s, float delay) { s.Up = s.Landing = true; s.Age = -delay; s.Health = 1f; s.Hum = 0f; s.Prop.Show("Wreck", false); foreach (var p in new[] { "Low", "High", "Head" }) s.Prop.Show(p, true); s.Prop.Root.SetPositionAndRotation(s.At + Vector3.up * 40f, s.Turn); s.Solid.enabled = false; }

        float Hurt(Stack s, float damage, Vector3 at)
        {
            if (!s.Standing) return 0f; s.Shake = 1f;
            if (Toughness <= 0f) return 0f;
            float loss = Mathf.Min(damage, s.Health * Toughness); s.Health -= loss / Toughness; if (s.Health <= .001f) Break(s, s.At - at, true); return loss;
        }

        /// <summary>The first standing stack that something moving from a to b runs through.</summary>
        internal Stack Touched(Vector3 a, Vector3 b, float radius)
        {
            foreach (var s in All)
            {
                if (!s.Standing) continue; Vector3 mid = s.At + Vector3.up * 1.2f; Vector3 ab = b - a; float l = ab.sqrMagnitude, t = l > 1e-6f ? Mathf.Clamp01(Vector3.Dot(mid - a, ab) / l) : 0f; Vector3 p = a + ab * t - mid;
                if (Mathf.Abs(p.y) < 2.4f && new Vector2(p.x, p.z).magnitude < radius + Width * .5f) return s;
            }
            return null;
        }
        internal Stack Nearest(Vector3 to) { Stack best = null; float d = float.MaxValue; foreach (var s in All) if (s.Standing && (s.At - to).sqrMagnitude < d) { d = (s.At - to).sqrMagnitude; best = s; } return best; }
        internal int Standing { get { int n = 0; foreach (var s in All) if (s.Standing) n++; return n; } }

        internal void Break(Stack s, Vector3 push, bool yours)
        {
            if (!s.Up) return; s.BrokenAt = Time.time; s.Up = s.Landing = false; s.Age = 0f; s.Health = 0f; s.BackIn = RestockSeconds; s.Solid.enabled = false;
            foreach (var p in new[] { "Low", "High", "Head" }) s.Prop.Show(p, false); s.Prop.Show("Wreck", true);
            push.y = 0f; push = push.sqrMagnitude > .01f ? push.normalized : s.Turn * Vector3.back; float floor = s.At.y;
            foreach (var p in new[] { "Low", "High", "Head" }) Throw(s, p, s.At, s.Turn, push * UnityEngine.Random.Range(5f, 10f) + Vector3.up * UnityEngine.Random.Range(5f, 9f), floor + (p == "Low" ? .2f : .3f), 60f, false);
            for (int i = 0; i < 6; i++)
            {
                string p = i < 2 ? "Cone" : i < 5 ? "Plank" : "Grille"; Vector3 from = s.At + s.Turn * new Vector3(UnityEngine.Random.Range(-.8f, .8f), UnityEngine.Random.Range(.6f, 3.6f), 0f);
                Throw(s, p, from, UnityEngine.Random.rotation, push * UnityEngine.Random.Range(3f, 14f) + UnityEngine.Random.insideUnitSphere * 7f + Vector3.up * UnityEngine.Random.Range(4f, 11f), floor + .12f, 420f, true);
            }
            if (Mirror && yours) SpeedRoomStage.AskBreak(All.IndexOf(s)); SpeedRoomStage.Hush();
            var fx = SpeedNightFx.Need(loop.Rig.Head.transform, loop.transform); var gold = new Color(1f, .74f, .22f); Vector3 mid = s.At + Vector3.up * 1.8f;
            fx.Star(mid, 5.5f, gold, .42f); fx.Star(mid + push, 3f, new Color(1f, .3f, .16f), .5f); fx.Ring(s.At + Vector3.up * .2f, Vector3.up, 9f, gold, .5f); for (int i = 0; i < 4; i++) fx.Zap(mid, mid + UnityEngine.Random.onUnitSphere * 4f, gold, .35f, .05f);
            SpeedModifierBus.RaiseSfx("warp_smash", mid, 1f); SpeedModifierBus.RaiseSfx("riff_chord", mid, .9f); SpeedRoomStage.Loud(); Broke?.Invoke(s, yours);
        }
        void Throw(Stack s, string part, Vector3 at, Quaternion turn, Vector3 v, float floor, float spin, bool small)
        {
            var mesh = s.Prop.Mesh(part); if (mesh == null || bits.Count > 60) return; var go = new GameObject("Bit " + part); go.transform.SetParent(transform, false); go.transform.SetPositionAndRotation(at, turn); SpeedGlowMaterials.Attach(go, mesh, s.Prop.Look);
            bits.Add(new Bit { T = go.transform, V = v, Spin = UnityEngine.Random.onUnitSphere * spin, Life = small ? 3.2f : 2.6f, Floor = floor });
        }

        void Update()
        {
            float dt = Mathf.Min(.05f, Time.deltaTime); if (dt <= 0f || loop == null || loop.Rig == null || loop.Rig.Head == null) return; beat = Mathf.Repeat(beat + dt * 2.1f, 1f); float thump = Mathf.Exp(-beat * 5f);
            // Your own WARP goes through a stack like through everything else.
            Vector3 body = loop.Rig.FeetWorld + Vector3.up; if (SpeedHeat.Warping && loop.Gameplay.Health > 0f) { var s = Touched(bodyWas, body, 1.2f); if (s != null && (body - bodyWas).sqrMagnitude < 400f) { Break(s, loop.Rig.MotionVelocity, true); if (SpeedHeat.Active != null) SpeedHeat.Active.Impact(body, loop.Rig.MotionVelocity); } } bodyWas = body;
            for (int i = 0; i < All.Count; i++)
            {
                var s = All[i]; s.Age += dt;
                if (s.Landing)
                {
                    float fall = s.Age / .62f; Vector3 at = s.At + Vector3.up * (40f * Mathf.Max(0f, 1f - fall * fall)); s.Prop.Root.SetPositionAndRotation(at, s.Turn); s.Prop.Root.gameObject.SetActive(s.Age >= 0f);
                    if (fall < 1f) continue; s.Landing = false; s.Age = 0f; s.Solid.enabled = true; s.Shake = 1f; SpeedModifierBus.RaiseSfx("warp_smash", s.At, .55f);
                    var fx = SpeedNightFx.Need(loop.Rig.Head.transform, loop.transform); fx.Ring(s.At + Vector3.up * .15f, Vector3.up, 5f, new Color(.8f, .7f, .55f), .5f);
                }
                if (s.Up)
                {
                    s.Shake = Mathf.MoveTowards(s.Shake, 0f, dt * 2.6f); float w = s.Shake * s.Shake * 3.2f; s.Prop.Root.SetPositionAndRotation(s.At, s.Turn * Quaternion.Euler(Mathf.Sin(s.Age * 41f) * w, 0f, Mathf.Sin(s.Age * 33f + 1f) * w * .7f));
                    s.Prop.Glow(Mathf.Clamp01(s.Hum + .30f + .45f * (1f - s.Health)), 0f, thump * (.35f + s.Hum));
                }
                else { Howl(i, s, dt); if (s.BackIn > 0f && (s.BackIn -= dt) <= 0f) { Hide(i); Drop(s, 0f); } }
            }
            for (int i = bits.Count - 1; i >= 0; i--)
            {
                var b = bits[i]; b.Life -= dt; if (b.T == null || b.Life <= 0f) { if (b.T != null) Destroy(b.T.gameObject); bits.RemoveAt(i); continue; }
                if (!b.Rest)
                {
                    b.V.y -= 20f * dt; Vector3 p = b.T.position + b.V * dt; if (p.y < b.Floor && b.V.y < 0f) { p.y = b.Floor; b.V = new Vector3(b.V.x * .55f, -b.V.y * .34f, b.V.z * .55f); b.Spin *= .5f; if (b.V.sqrMagnitude < 1.2f) b.Rest = true; }
                    b.T.position = p; b.T.rotation = Quaternion.AngleAxis(b.Spin.magnitude * dt, b.Spin.sqrMagnitude > .01f ? b.Spin.normalized : Vector3.up) * b.T.rotation;
                }
                if (b.Life < .4f) b.T.localScale = Vector3.one * Mathf.Max(.01f, b.Life / .4f); bits[i] = b;
            }
        }

        // ---- feedback: the way back up
        void Howl(int i, Stack s, float dt)
        {
            bool on = s.Age < HowlSeconds && s.Age > .5f; while (howls.Count <= i) howls.Add(null);
            if (!on) { Hide(i); return; }
            if (howls[i] == null) { var go = new GameObject("Feedback"); go.transform.SetParent(transform, false); go.transform.position = s.At; howls[i] = SpeedGlowMaterials.Attach(go, HowlMesh(), SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive, false, .35f, 9f)); }
            var t = howls[i].transform; if (!t.gameObject.activeSelf) t.gameObject.SetActive(true); t.position = s.At; float fade = Mathf.Clamp01(s.Age - .5f) * Mathf.Clamp01((HowlSeconds - s.Age) * .8f); t.localScale = new Vector3(fade, .55f + .45f * fade, fade); t.rotation = Quaternion.Euler(0f, s.Age * 70f, 0f);
            Vector3 feet = loop.Rig.FeetWorld, off = feet - s.At; if (off.y < -1.5f || off.y > 6f || new Vector2(off.x, off.z).magnitude > HowlRadius || Time.time - s.ThrownAt < .9f || !(loop.Gameplay.Health > 0f)) return;
            s.ThrownAt = Time.time; Vector3 look = loop.Rig.Head.transform.forward; look.y = 0f; SpeedModifierBus.RaiseVelocityImpulse((Vector3.up * 3f + look.normalized).normalized, HowlThrow); loop.Rig.TopUpSkyjackPack(.6f); SpeedModifierBus.RaiseSfx("riff_shock", Vector3.zero, .9f);
        }
        void Hide(int i) { if (i < howls.Count && howls[i] != null && howls[i].gameObject.activeSelf) howls[i].gameObject.SetActive(false); }
        Mesh HowlMesh()
        {
            if (howl != null) return howl; var b = new SpeedMeshBuilder { Shade = false }; var gold = new Color(1f, .72f, .20f);
            for (int ring = 0; ring < 5; ring++)
            {
                float y = .2f + ring * 1.5f, r = HowlRadius * (.55f + .1f * ring), a = .55f * (1f - ring / 5.5f); b.Pulse = new Vector2(ring * 1.2f, 1f);
                for (int k = 0; k < 24; k++) { float p = k / 24f * 6.2832f, q = (k + 1) / 24f * 6.2832f; Vector3 u = new Vector3(Mathf.Cos(p), 0, Mathf.Sin(p)) * r, w = new Vector3(Mathf.Cos(q), 0, Mathf.Sin(q)) * r; float jag = k % 2 == 0 ? .5f : .16f, jag2 = k % 2 == 0 ? .16f : .5f; Color c = gold, z = gold; c.a = a; z.a = 0f; b.QuadColors(u + Vector3.up * y, w + Vector3.up * y, w + Vector3.up * (y + jag2 + .4f), u + Vector3.up * (y + jag + .4f), c, c, z, z); }
            }
            return howl = b.Build("Feedback column");
        }
    }
}
#endif
