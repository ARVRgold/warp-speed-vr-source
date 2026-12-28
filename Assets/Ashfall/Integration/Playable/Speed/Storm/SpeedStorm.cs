#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Speed.AllNighter;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Weather with a will (0.3.0, RELAY). A map with lightning markers has a strike every quarter minute on one of its tall points: too
    /// close hurts, close enough fills your HEAT. In LIGHTNING ROD the sky picks whoever has the most HEAT instead, follows them for a few
    /// seconds, and hits the spot where they were an instant before. Whoever keeps moving gets away with it; whoever stands there does not.
    /// A bolt meant for you also jumps to the three nearest enemies around it: a bot at a run has left the circle by the time it lands.
    /// </summary>
    public sealed class SpeedStorm : MonoBehaviour
    {
        const float Gather = 3.4f, Lock = .62f, BotLock = .30f, Rest = 6.2f, Reach = 6.8f, Tall = 9f, Charged = 26f, Every = 16f, Warn = 2.2f, Sky = 150f, Jump = 12f;
        static readonly Color Bolt = new Color(.72f, .80f, 1f), Violet = new Color(.62f, .42f, 1f), Gold = new Color(1f, .78f, .24f);
        public static SpeedStorm Active { get; private set; }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() { Active = null; }

        R23PlayableLoop loop; readonly List<Vector3> tips = new List<Vector3>(); bool hunt; float clock, crackle; int beat = -1, told, charges;
        // The hunt: -1 is you, a bot by its number, None is nobody.
        const int None = int.MinValue; enum Mood { Rest, Gather, Lock } Mood mood; float left; int rod = None; Vector3 spot, sky; SpeedMark mark; float[] heat = new float[0];
        sealed class Flash { public Vector3[] Path; public float Age, Next; public int Left; public Vector3 At; } readonly List<Flash> flashes = new List<Flash>();

        /// <summary>Enemies that a bolt meant for you has caught, and all of them.</summary>
        internal int Led { get; private set; } internal int Caught { get; private set; } internal int Strikes { get; private set; } internal int Hits { get; private set; }
        internal bool Yours { get { return hunt && rod == -1 && mood != Mood.Rest; } }
        internal float Left { get { return mood == Mood.Gather ? left : mood == Mood.Lock ? 0f : 99f; } } internal Vector3 Spot { get { return spot; } }
        internal string State { get { return mood + " rod " + (rod == None ? "none" : rod == -1 ? "you" : "bot" + rod) + " strikes " + Strikes + " caught " + Caught + " led " + Led + " hits on you " + Hits; } }

        /// <summary>Once a frame: a map with markers has its weather while a match runs.</summary>
        internal static void Step(R23PlayableLoop loop, float dt, bool match, bool live)
        {
            if (!match) { Clear(); return; } if (Active == null) { var data = loop.Map != null && loop.Map.IsLoaded && loop.Map.IsForge ? loop.Map.ForgeGameplay : null; if (data == null || data.lightning == null || data.lightning.Length == 0) return; Create(loop, false); } if (Active != null) Active.Run(dt, live);
        }
        internal static void Clear() { if (Active != null) { Destroy(Active.gameObject); Active = null; } }
        /// <summary>LIGHTNING ROD, on whatever map it is.</summary>
        internal static SpeedStorm Hunt(R23PlayableLoop loop) { Clear(); return Create(loop, true); }
        static SpeedStorm Create(R23PlayableLoop loop, bool hunt)
        {
            var s = new GameObject("Storm").AddComponent<SpeedStorm>(); s.transform.SetParent(loop.transform, false); s.loop = loop; s.hunt = hunt; s.left = 8f; Active = s; var data = loop.Map.IsForge ? loop.Map.ForgeGameplay : null;
            if (data != null && data.lightning != null) foreach (var p in data.lightning) s.tips.Add(loop.Map.transform.TransformPoint(new Vector3(p.x, p.y, p.z))); if (hunt) s.mark = SpeedMark.Create(s.transform, "HOTTEST", new Color32(0xB8, 0x8C, 0xFF, 0xFF)); SpeedModifierBus.OnKillConfirmed += s.Killed; return s;
        }
        void OnDestroy() { SpeedModifierBus.OnKillConfirmed -= Killed; if (Active == this) Active = null; }

        void Run(float dt, bool live)
        {
            clock += dt; SpeedNightFx.Need(loop.Rig.Head.transform, loop.transform); if (hunt) Hunting(dt, live); else Weather(live);
            for (int i = flashes.Count - 1; i >= 0; i--) { var f = flashes[i]; f.Age += dt; if (f.Age >= f.Next && f.Left > 0) { f.Left--; f.Next = f.Age + .085f; Draw(f, f.Left == 0 ? .30f : .16f); } if (f.Age < .16f) Fx.Glow(f.At + Vector3.up * 2f, 26f * (1f - f.Age / .16f) + 6f, new Color(.80f, .86f, 1f, .5f)); if (f.Age > .6f) flashes.RemoveAt(i); }
        }
        SpeedNightFx Fx { get { return SpeedNightFx.Active; } }

        // ---- the weather of a map: the match clock decides, so everybody in a room sees the same strike

        void Weather(bool live)
        {
            if (tips.Count == 0) return; float now = Mathf.Max(0f, (float)loop.MatchClock), phase = Mathf.Repeat(now, Every); int k = Mathf.FloorToInt(now / Every); Vector3 tip = tips[(int)(Scramble((uint)k + 77u) % (uint)tips.Count)];
            if (phase > Every - Warn) { float t = 1f - (Every - phase) / Warn; Crackle(tip, t, 5f + 5f * t); if (beat != k) { beat = k; SpeedModifierBus.RaiseSfx("riff_shock", tip, .7f); } return; }
            if (beat != k - 1 || phase > 1f || k == 0) return; beat = -2; tip = tips[(int)(Scramble((uint)(k - 1) + 77u) % (uint)tips.Count)]; Strike(tip, live, None);
        }
        static uint Scramble(uint x) { x ^= x >> 16; x *= 0x7feb352dU; x ^= x >> 15; x *= 0x846ca68bU; return x ^ (x >> 16); }
        void Crackle(Vector3 at, float strength, float size)
        {
            Fx.Glow(at, size * .5f, new Color(Violet.r, Violet.g, Violet.b, .25f + .45f * strength)); crackle -= Time.deltaTime; if (crackle > 0f) return; crackle = Mathf.Lerp(.16f, .05f, strength); Vector3 to = at + Random.onUnitSphere * size * .55f; Fx.Zap(at, to, Bolt, .16f, .03f + .04f * strength);
        }

        // ---- the hunt

        void Killed(string killer, string victim, Vector3 at, bool head) { int i = Index(killer); if (i >= 0 && i < heat.Length) heat[i] = Mathf.Min(100f, heat[i] + 30f); }
        static int Index(string id) { int i; return id != null && id.StartsWith("botmove/", System.StringComparison.Ordinal) && int.TryParse(id.Substring(8), out i) ? i : -1; }
        bool Player(out Vector3 feet) { feet = loop.Rig.FeetWorld; return loop.Gameplay.LocalMatchHealth == null || loop.Gameplay.Health > 0f; }
        bool Find(int who, out Vector3 feet)
        {
            feet = Vector3.zero; if (who == None) return false; if (who == -1) return Player(out feet); SpeedBootleg.Runner r; var bots = R26BotRuntime.Active; if (bots == null || !bots.ReadRunner(who, out r)) return false; feet = r.Feet; return r.Up;
        }
        /// <summary>The bots have HEAT too, by the same idea as yours: speed and kills. It shows as sparks on them.</summary>
        int Hottest(float dt)
        {
            var bots = R26BotRuntime.Active; int n = bots == null ? 0 : bots.BodyCount; if (heat.Length != n) System.Array.Resize(ref heat, n); int best = None; float most = 12f; Vector3 feet;
            for (int i = 0; i < n; i++) { SpeedBootleg.Runner r; if (!bots.ReadRunner(i, out r) || !r.Up) { heat[i] = 0f; continue; } float v = r.Velocity.magnitude; heat[i] = Mathf.Clamp(heat[i] + (v > 9f ? 5.5f : v > 4f ? 1.6f : -3.5f) * dt, 0f, 96f); float h = heat[i] + (rod == i ? 9f : 0f); if (h > most) { most = h; best = i; } }
            if (Player(out feet)) { float h = (SpeedHeat.Meter.Warping ? 110f : SpeedHeat.Meter.Value) + (rod == -1 ? 9f : 0f); if (h > most) best = -1; } return best;
        }
        void Hunting(float dt, bool live)
        {
            left -= dt; Vector3 feet; int hot = Hottest(dt); if (mood != Mood.Lock && hot != rod) { rod = hot; if (mood == Mood.Gather && rod == -1) Tell(); }
            bool there = Find(rod, out feet); bool you = rod == -1; mark.gameObject.SetActive(there && !you && mood != Mood.Lock); if (there && !you) mark.Step(feet + Vector3.up * 2.3f, loop.Rig.Head.transform, 4f);
            if (mood == Mood.Rest) { if (left <= 0f && there) { mood = Mood.Gather; left = Gather; sky = feet + Vector3.up * Sky + Quaternion.Euler(0f, Random.value * 360f, 0f) * Vector3.forward * 26f; SpeedModifierBus.RaiseSfx("riff_shock", feet + Vector3.up * 12f, .9f); if (you) Tell(); } return; }
            if (mood == Mood.Gather)
            {
                if (!there) { mood = Mood.Rest; left = 1.2f; return; } float t = 1f - Mathf.Clamp01(left / Gather); Vector3 over = feet + Vector3.up * (you ? 3.4f : 1.9f); Crackle(over, t, 2.2f + 2f * t);
                Fx.Beam(Vector3.Lerp(sky, over, .15f), over, new Color(Violet.r, Violet.g, Violet.b, .10f + .30f * t), .12f + .5f * t); Circle(feet, Mathf.Lerp(Reach * 1.8f, Reach, t), new Color(Violet.r, Violet.g, Violet.b, .35f + .4f * t)); if (you) Circle(feet, Jump, new Color(Gold.r, Gold.g, Gold.b, .25f + .35f * t));
                if (left <= (you ? Lock : BotLock)) { mood = Mood.Lock; spot = Ground(feet); left = you ? Lock : BotLock; SpeedModifierBus.RaiseSfx("boss_open", spot, .8f); Fx.Ring(spot + Vector3.up * .15f, Vector3.up, Reach, Color.white, left + .1f); } return;
            }
            Circle(spot, Reach, Color.white); if (you) Circle(spot, Jump, Gold); Fx.Beam(sky, spot, new Color(1f, 1f, 1f, .35f), .35f); if (left > 0f) return;
            mood = Mood.Rest; left = Rest; int was = rod; rod = None; Strike(spot, live, was);
        }
        void Tell() { if (told++ < 3) loop.UI.GigSlam("IT WANTS YOU", "LEAD IT ONTO THEM", false); else loop.UI.GigSlam("YOU ARE THE ROD", null, false); }
        static Vector3 Ground(Vector3 feet) { RaycastHit hit; return Physics.Raycast(feet + Vector3.up * 1.2f, Vector3.down, out hit, 40f, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore) ? hit.point : feet; }
        void Circle(Vector3 feet, float radius, Color colour)
        {
            Vector3 at = Ground(feet) + Vector3.up * .12f, last = Vector3.zero; if (feet.y - at.y > 14f) at.y = feet.y - 1f; for (int i = 0; i <= 10; i++) { float a = i * .6283f + clock * .8f; Vector3 p = at + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * radius; if (i > 0 && i % 2 == 1) Fx.Beam(last, p, colour, .10f); last = p; }
        }

        // ---- a strike

        void Strike(Vector3 at, bool live, int meant)
        {
            Strikes++; var f = new Flash { At = at, Left = 3, Path = new Vector3[9] }; Vector3 top = at + new Vector3(Random.Range(-34f, 34f), Sky, Random.Range(-34f, 34f)); for (int i = 0; i < f.Path.Length; i++) { float t = i / (float)(f.Path.Length - 1), wild = Mathf.Sin(t * Mathf.PI) * 9f; f.Path[i] = Vector3.Lerp(top, at, t) + new Vector3(Random.Range(-wild, wild), 0f, Random.Range(-wild, wild)); }
            flashes.Add(f); SpeedModifierBus.RaiseSfx("hz_lightning", at, 1f); Fx.Star(at + Vector3.up * .8f, 9f, new Color(.86f, .90f, 1f), .32f); Fx.Ring(at + Vector3.up * .2f, Vector3.up, Reach * 1.5f, Violet, .5f);
            var bots = R26BotRuntime.Active; int down = 0; if (bots != null && live) { int n = bots.BodyCount; var up = new bool[n]; SpeedBootleg.Runner r; for (int i = 0; i < n; i++) up[i] = bots.ReadRunner(i, out r) && r.Up; bots.ApplyKillstreakBlast(at + Vector3.up, Reach, 520f, "LIGHTNING"); if (meant == -1) Leap(bots, at); for (int i = 0; i < n; i++) if (up[i] && bots.ReadRunner(i, out r)) { if (!r.Up) { down++; Fx.Zap(at + Vector3.up, r.Feet + Vector3.up, Bolt, .4f, .10f); } if ((r.Feet - at).sqrMagnitude < Reach * Reach && i < heat.Length) heat[i] *= .3f; } }
            Speed.Boss.SpeedTargets.Blast(at + Vector3.up, Reach, 260f); Caught += down; if (meant == -1) Led += down; if (down > 0) { loop.UI.GigSlam(meant == -1 ? down > 1 ? down + " AT ONCE" : "LED IT IN" : "STRUCK DOWN", meant == -1 ? "THE BOLT WAS YOURS" : null, true); SpeedModifierBus.RaiseSfx("crowd_cheer", Vector3.zero, .8f); }
            Vector3 me; if (!live || !Player(out me)) return; Vector3 d = me - at; float flat = new Vector2(d.x, d.z).magnitude; var meter = SpeedHeat.Meter;
            if (flat < Reach && d.y > -3f && d.y < Tall) { Hits++; loop.Gameplay.ApplyPlayerDamage(Mathf.Lerp(95f, 45f, flat / Reach), at + Vector3.up * 3f); if (loop.OfflineScores != null) loop.OfflineScores.Observe(loop.Gameplay.LocalMatchHealth, loop.MatchClock, null); if (!meter.Warping) meter.Set(meter.Value * .35f); Fx.Zap(at + Vector3.up * 4f, me + Vector3.up, Color.white, .35f, .08f); }
            else if (d.magnitude < Charged && SpeedToybox.Heat && !meter.Warping) { meter.Set(Mathf.Min(100f, meter.Value + 24f)); Fx.Zap(at + Vector3.up * 2f, loop.Rig.LeftHandWorld, Gold, .35f, .04f); Fx.Zap(at + Vector3.up * 2f, loop.Rig.RightHandWorld, Gold, .35f, .04f); SpeedModifierBus.RaiseSfx("heat_step", me + Vector3.up, 1f); if (charges++ < 2) loop.UI.GigSlam("CHARGED", "CLOSE TO THE BOLT, NOT IN IT", true); }
        }
        /// <summary>From the bolt to the nearest enemy still up, three times at most.</summary>
        void Leap(R26BotRuntime bots, Vector3 at)
        {
            for (int k = 0; k < 3; k++)
            {
                int next = -1; float best = Jump * Jump; Vector3 feet = at; SpeedBootleg.Runner r; for (int i = 0; i < bots.BodyCount; i++) { if (!bots.ReadRunner(i, out r) || !r.Up || bots.PuppetFriend(i)) continue; float d = (r.Feet - at).sqrMagnitude; if (d < best) { best = d; next = i; feet = r.Feet; } }
                if (next < 0) return; bots.ApplyKillstreakBlast(feet + Vector3.up, 1.6f, 900f, "LIGHTNING"); Fx.Zap(at + Vector3.up * 5f, feet + Vector3.up, Color.white, .45f, .16f); Fx.Star(feet + Vector3.up, 2.4f, new Color(.86f, .90f, 1f), .28f); if (bots.ReadRunner(next, out r) && r.Up) return;
            }
        }
        void Draw(Flash f, float life)
        {
            for (int i = 1; i < f.Path.Length; i++) { Fx.Zap(f.Path[i - 1], f.Path[i], Bolt, life, .34f); if (i % 2 == 0 && i < f.Path.Length - 1) Fx.Zap(f.Path[i], f.Path[i] + new Vector3(Random.Range(-22f, 22f), Random.Range(-26f, -8f), Random.Range(-22f, 22f)), Violet, life * .8f, .12f); }
        }
    }

    /// <summary>LIGHTNING ROD: a team deathmatch under a sky that hits whoever is hottest.</summary>
    sealed class GigLightningRod : GigJob
    {
        SpeedStorm storm;
        internal override Match.R24PlayableMatchRules Rules(string map) { return Match.R24PlayableMatchRules.ForPreset("team_respawn", map).With("score_limit", 25).With("time_limit", 300); }
        internal override int[] Crew { get { return new[] { 3, 4 }; } }
        internal override void Begin() { storm = SpeedStorm.Hunt(Loop); Slam(Gig.Title, "THE HOTTEST GETS HIT", true); }
        internal override void Step(float dt, bool live) { }
        internal override void End() { SpeedStorm.Clear(); }
        internal override bool Second(Progression.ProgressionEvent e) { return storm != null && storm.Led >= 3; }
        internal override bool Third(Progression.ProgressionEvent e) { return e.Warps >= 2; }
        internal override string WonTitle { get { return "THE SKY PICKED A SIDE"; } }
        internal override string LostTitle { get { return "STRUCK OFF"; } }
    }
}
#endif
