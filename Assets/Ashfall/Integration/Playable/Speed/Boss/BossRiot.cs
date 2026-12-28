#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Boss
{
    /// <summary>
    /// RIOT: circles you on a hoverbike, revs, and charges in a straight line behind a blinding headlight. RIOT cannot see past that
    /// headlight either: stand in front of an amp stack, get out of the way, and unload while the bike lies on its back. If you are up
    /// in the air the charge comes up there too, and if you hide where no bike can see you, RIOT hangs in the open sky near you
    /// and comes from there.
    /// </summary>
    public sealed class BossRiot : SpeedBoss
    {
        enum Do { Circle, Rev, Charge, Skid, Down, Mount }
        const float SeatEye = 1.2f, StrikeRadius = 1.9f, StrikeDamage = 42f, Beam = 46f;

        protected override int FullOpenings { get { return 4; } }
        protected override int GuestOpenings { get { return 2; } }

        readonly BikeMotor bike = new BikeMotor(); SpeedProp art; AmpStacks amps; bool ownAmps; Transform cone; MeshRenderer coneSkin; MaterialPropertyBlock tint; ChargeLane road;
        Do now = Do.Circle; float age, side = 1f, wait, unseen, stuck, lane, charge, wobble, nextRing; bool struck, locked, second, shortFall, hang; Vector3 hangAt; Vector3 way = Vector3.forward, from, was, body, bodyV, wreckV, wreckAt; Quaternion wreckTurn; float wreckSpin;
        string hint = "";

        protected override string Hint { get { return now == Do.Rev ? "BAIT THE CHARGE INTO AN AMP" : now == Do.Charge ? "GET OUT OF THE WAY" : Opened == 0 || Shrugged > 12 ? "BAIT THE CHARGE INTO AN AMP" : hint; } }

        internal override string Doing { get { return now.ToString(); } }

        protected override void Begin()
        {
            Riding = true; bike.Map = Loop.Map; Runtime.PuppetHandsFree(Index); road = ChargeLane.Create(Loop.transform); Vector3 at; Vector3 away = Flat(Feet - PlayerFeet); if (!Place(PlayerFeet, 26f, 42f, away.sqrMagnitude > 1f ? HeadingOf(away) : Yaw, out at)) at = Feet;
            bike.Set(at + Vector3.up * 6f, HeadingOf(Flat(PlayerFeet - at))); bike.Hop(-1f); art = SpeedProps.Create("riot_bike", Loop.transform);
            var lamp = new GameObject("Riot headlight"); lamp.transform.SetParent(Loop.transform, false); cone = lamp.transform; coneSkin = SpeedGlowMaterials.Attach(lamp, LightCone(), SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive, false)); tint = new MaterialPropertyBlock(); lamp.SetActive(false);
            ownAmps = AmpStacks.Active == null; amps = AmpStacks.Active != null ? AmpStacks.Active : AmpStacks.Raise(Loop);
            if (ownAmps) { Vector3 centre = PlayerFeet; RaycastHit floor; if (Floor(centre, 1.5f, 60f, out floor)) centre = floor.point; int n = amps.Ring(this, centre, Guest ? 5 : 7, 12f, 26f); Debug.Log("BOSS riot stacks=" + n); }
            SpeedVoice.Preload("riot_intro", "riot_taunt", "riot_attack", "riot_open", "riot_hurt", "riot_beaten", "riot_win"); wait = 1.6f; Sit();
        }
        protected override void Clean()
        {
            if (cone != null) Object.Destroy(cone.gameObject); if (road != null) Object.Destroy(road.gameObject); if (ownAmps) AmpStacks.Clear();
            // The bike stays where it fell for a moment, the way its rider does.
            if (art != null && !art.Gone) { if (Beaten) { art.Root.gameObject.AddComponent<Leftover>().Prop = art; } else art.Dispose(); art = null; }
        }
        sealed class Leftover : MonoBehaviour { internal SpeedProp Prop; float age; void Update() { age += Time.deltaTime; if (age > 2.6f) transform.localScale = Vector3.one * Mathf.Max(.01f, 1f - (age - 2.6f) * 2.5f); if (age > 3f) Prop.Dispose(); } }

        void Go(Do next) { now = next; age = 0f; }

        // ---- on the bike
        protected override void Introduce(float dt, float share)
        {
            // One proud lap with the front wheel in the air.
            Circle(dt, 20f); if (share > .45f && lane < 1f) { lane = 2f; SpeedModifierBus.RaiseSfx("boss_rev", bike.At, .9f); } wobble = Mathf.Sin(share * Mathf.PI) * 26f; Sit();
        }

        protected override void Guard(float dt)
        {
            age += dt; wobble = Mathf.MoveTowards(wobble, 0f, dt * 60f);
            switch (now)
            {
                case Do.Circle:
                    Circle(dt, 23f + 6f * Hard); wait -= dt; Vector3 to = PlayerChest - bike.At; float far = to.magnitude; bool sees = !Hidden && PlayerUp && far < 78f && Clear(bike.At + Vector3.up * 1.2f, PlayerChest);
                    unseen = sees ? 0f : Hidden || !PlayerUp ? Mathf.Min(unseen, 3f) : unseen + dt; if (wait <= 0f && sees && far > 13f && !bike.Air) Rev(1f);
                    else if (unseen > 7f) { unseen = 4f; if (OpenSky(out hangAt)) { hang = true; Fx.Ring(bike.At, Vector3.up, 5f, InkOf(Id), .4f); bike.Set(hangAt, HeadingOf(Flat(PlayerFeet - hangAt))); Fx.Ring(hangAt, Vector3.up, 7f, InkOf(Id), .5f); Rev(1.25f); } else if (Hard > .3f) Return(); } break;
                case Do.Rev: Revving(dt); break;
                case Do.Charge: Charging(dt); break;
                case Do.Skid:
                    bike.Step(dt, bike.Heading + side * 140f, 0f, 210f, 34f, 0f);
                    if (age > .75f) { if (second) { second = false; if (!Hidden && PlayerUp) { Rev(.62f); break; } } Rest(); } break;
                case Do.Mount: Mounting(dt); return;
                default: Rest(); break;
            }
            if (bike.Falling > 1.6f || Lost(bike.At)) Return();
            Sit(); Follow(dt);
        }
        /// <summary>A clear place in the air with a free run at you, the far ones first.</summary>
        bool OpenSky(out Vector3 at)
        {
            float turn = HeadingOf(Flat(bike.At - PlayerFeet));
            for (int i = 0; i < 54; i++)
            {
                // Under a ceiling the last tries are close and low.
                bool low = i >= 30; at = PlayerFeet + Way(turn + i * 137.5f) * (low ? Mathf.Lerp(14f, 5f, (i - 30) / 23f) : Mathf.Lerp(24f, 8f, i / 29f)) + Vector3.up * (low ? .6f + i % 3 * .8f : 1.5f + i % 4 * 2.5f); Vector3 chest = at + Vector3.up * .85f;
                if (!Physics.CheckSphere(chest, 1.1f, World, QueryTriggerInteraction.Ignore) && Clear(chest, PlayerChest, .4f)) return true;
            }
            at = bike.At; return false;
        }
        void Rest() { hang = false; side = Random.value < .4f ? -side : side; wait = Random.Range(2.3f, 4f) * Mathf.Lerp(1.15f, .7f, Hard); if (SecondHalf) wait *= .75f; Go(Do.Circle); }

        void Circle(float dt, float speed)
        {
            Vector3 me = bike.At, you = PlayerFeet, off = Flat(me - you); float r = off.magnitude, want = unseen > 5f ? 6f : 27f; float turn = HeadingOf(off) + side * Mathf.Lerp(24f, 60f, Mathf.Clamp01(1f - Mathf.Abs(r - want) / 30f)); Vector3 goal = you + Way(turn) * want; goal.y = me.y;
            bike.Step(dt, bike.Steer(goal, Clock), speed, 165f, 30f, 3.2f);
            stuck = bike.HitWall || bike.Speed < 5f ? stuck + dt : 0f; if (stuck > .9f) { stuck = 0f; side = -side; if (!bike.Air) bike.Hop(9f); }
        }

        void Rev(float length)
        {
            Go(Do.Rev); charge = length * Mathf.Lerp(1.3f, .85f, Hard); struck = locked = false; Vector3 to = PlayerChest - Lamp; way = to.normalized;
            SpeedModifierBus.RaiseSfx("boss_rev", bike.At, 1f); if (Random.value < .6f) SpeedVoice.Say("riot_attack", SpeedVoice.Line, 1f, Voice);
        }
        Vector3 Lamp { get { return bike.At + bike.Pose * new Vector3(0f, .57f, 1.35f); } }
        void Revving(float dt)
        {
            float share = age / charge; Vector3 to = PlayerChest - Lamp;
            if (share < .7f) { way = Vector3.Slerp(way, to.normalized, 1f - Mathf.Exp(-(7f + 5f * Hard) * dt)); }
            else if (!locked) { locked = true; way = Aim_(to); SpeedModifierBus.RaiseSfx("riff_fuse", bike.At, .8f); }
            if (hang) { bike.Set(hangAt + Vector3.up * (Mathf.Sin(age * 9f) * .12f), HeadingOf(way)); bike.Air = true; Fx.Glow(bike.At, 1.8f, new Color(1f, .45f, .12f, .8f)); } else bike.Step(dt, HeadingOf(way), 0f, 320f, 60f, 0f); wobble = Mathf.Sin(age * 47f) * (2f + 6f * share);
            Headlight(Mathf.Clamp01(share * 1.3f), locked);
            if (age >= charge) { Go(Do.Charge); from = was = bike.At; SpeedModifierBus.RaiseSfx("boss_charge", bike.At, 1f); wobble = 16f; }
        }
        /// <summary>Low targets are run down along the ground, high ones along a straight line up to them.</summary>
        Vector3 Aim_(Vector3 to) { float up = Mathf.Atan2(to.y, Mathf.Max(.1f, Flat(to).magnitude)) * Mathf.Rad2Deg; if (up < 9f && !hang && !bike.Air) { Vector3 f = Flat(to); return f.normalized; } up = Mathf.Min(up, 42f) * Mathf.Deg2Rad; return (Flat(to).normalized * Mathf.Cos(up) + Vector3.up * Mathf.Sin(up)).normalized; }

        void Charging(float dt)
        {
            float speed = 48f + 16f * Hard; was = bike.At; Vector3 chest = Vector3.up * .85f; RaycastHit wall = default; bool hit = false;
            if (way.y > .05f || hang)
            {
                float run = speed * dt; hit = Physics.SphereCast(was + chest - way * .3f, .5f, way, out wall, run + .7f, World, QueryTriggerInteraction.Ignore); bike.At += way * (hit ? Mathf.Max(0f, wall.distance - .6f) : run); bike.Heading = HeadingOf(way); bike.Speed = speed; bike.Air = true; bike.Velocity = way * speed; wobble = -Mathf.Asin(way.y) * Mathf.Rad2Deg;
            }
            else { bike.Speed = Mathf.Max(bike.Speed, speed * .8f); bike.Step(dt, HeadingOf(way), speed, 12f, 400f, 0f); hit = bike.HitWall && bike.HitSpeed > 26f && Vector3.Dot(Flat(bike.Wall.normal).normalized, way) < -.45f; wall = bike.Wall; }
            Headlight(1f, true); Fx.Glow(bike.At + Vector3.up * .3f - way * 1.2f, 1.6f, new Color(1f, .35f, .12f, .8f));
            var stack = amps != null ? amps.Touched(was + chest, bike.At + chest, .8f) : null;
            if (!struck && PlayerUp && Near(was + chest, bike.At + chest, PlayerFeet + Vector3.up * .9f) < StrikeRadius) { struck = true; Strike(StrikeDamage, bike.At, way * .8f + Vector3.up, 18f); Thud("warp_ram", .9f); }
            if (stack != null) { amps.Break(stack, way, false); ThrowOff(Guest ? 4.2f : 5f, false); return; }
            if (hit) { Fx.Star(wall.point, 3f, new Color(1f, .7f, .3f), .3f); SpeedModifierBus.RaiseSfx("warp_smash", wall.point, .8f); ThrowOff(2.4f, true); return; }
            float past = Vector3.Dot(bike.At - PlayerFeet, way), done = (bike.At - from).magnitude;
            if (age > 2.4f || done > 95f || past > 19f && age > .4f) { second = SecondHalf && !struck && Random.value < .55f + .4f * Hard && !secondDone; secondDone = second; Dark(); Go(Do.Skid); side = Random.value < .5f ? -1f : 1f; }
        }
        bool secondDone;
        static float Near(Vector3 a, Vector3 b, Vector3 p) { Vector3 ab = b - a; float l = ab.sqrMagnitude; return Vector3.Distance(p, a + ab * (l > 1e-6f ? Mathf.Clamp01(Vector3.Dot(p - a, ab) / l) : 0f)); }

        /// <summary>A WARP straight into the bike throws RIOT off as well.</summary>
        protected override bool Cracks(float amount)
        {
            if (now == Do.Down || now == Do.Mount || !HitterWarps || amount < 60f || Vector3.Distance(HitterFeet, bike.At) > (Runtime.Online ? 11f : 6f)) return false;
            ThrowOff(3f, true); return true;
        }

        // ---- off the bike
        void ThrowOff(float seconds, bool light)
        {
            Dark(); Go(Do.Down); shortFall = light; Riding = false; secondDone = second = false; Vector3 back = -way; back.y = 0f; if (back.sqrMagnitude < .01f) back = -bike.Forward;
            body = bike.At + Vector3.up * .4f + back * .6f; bodyV = back * Random.Range(3f, 6f) + Vector3.up * 8f + Vector3.Cross(Vector3.up, back) * Random.Range(-3f, 3f);
            wreckAt = bike.At; wreckTurn = bike.Pose; wreckV = back * 4f + Vector3.up * 6f + Vector3.Cross(Vector3.up, back) * (Random.value < .5f ? 4f : -4f); wreckSpin = Random.value < .5f ? 420f : -420f;
            Fx.Star(bike.At + Vector3.up, 4f, new Color(1f, .5f, .15f), .4f); OpenUp(seconds + .35f);
        }
        protected override void Opened_(float dt)
        {
            age += dt; Tumble(dt); bool flying = age < .3f || !Land(ref body, ref bodyV, dt); Feet = body; Velocity = flying ? bodyV : Vector3.zero; Grounded = !flying; Diving = flying;
            if (!flying)
            {
                // On one knee, seeing stars.
                float up = Mathf.Clamp01((.7f - OpenFor) / .7f); Crouch = Mathf.Lerp(.78f, .15f, up) + Mathf.Sin(Clock * 3.1f) * .04f; Yaw += Mathf.Sin(Clock * 2.3f) * 14f * dt;
                LeftHand = Vector3.Lerp(new Vector3(-.12f, 1.0f, .24f), new Vector3(-.3f, .95f, .2f), up) + new Vector3(Mathf.Sin(Clock * 4f) * .04f, 0f, 0f); RightHand = Vector3.Lerp(new Vector3(.34f, .28f, .32f), new Vector3(.3f, .95f, .2f), up); Aim = Vector3.zero;
                for (int i = 0; i < 3; i++) { float a = Clock * 4.2f + i * 2.094f; Fx.Glow(Head + new Vector3(Mathf.Cos(a) * .34f, .28f + Mathf.Sin(a * 2f) * .04f, Mathf.Sin(a) * .34f), .22f, new Color(1f, .85f, .25f, .95f)); }
            }
            else { Crouch = .5f; Yaw += 540f * dt; LeftHand = new Vector3(-.62f, 1.3f, .1f); RightHand = new Vector3(.62f, 1.3f, .1f); }
            if (Time.frameCount % 9 == 0) Fx.Zap(wreckAt + Vector3.up * .4f, wreckAt + Random.onUnitSphere * 1.3f, new Color(1f, .7f, .25f), .12f, .03f);
        }
        bool Land(ref Vector3 at, ref Vector3 v, float dt)
        {
            RaycastHit floor; v.y -= 20f * dt; Vector3 step = v * dt; float l = step.magnitude;
            if (l > .001f && Physics.SphereCast(at + Vector3.up * .8f, .35f, step / l, out floor, l + .05f, World, QueryTriggerInteraction.Ignore) && floor.normal.y < .5f) { v = Vector3.Reflect(v, floor.normal) * .4f; step = v * dt; }
            at += step; if (Physics.Raycast(at + Vector3.up * 1.2f, Vector3.down, out floor, 1.3f + Mathf.Max(0f, -v.y * dt), World, QueryTriggerInteraction.Ignore) && v.y <= 0f) { at.y = floor.point.y; v = Vector3.MoveTowards(Flat(v), Vector3.zero, 40f * dt); return true; }
            if (Lost(at)) { at = wreckAt; v = Vector3.zero; return true; }
            return false;
        }
        void Tumble(float dt)
        {
            if (art == null) return; bool down = Land(ref wreckAt, ref wreckV, dt) && age > .3f;
            if (!down) wreckTurn = Quaternion.AngleAxis(wreckSpin * dt, wreckTurn * Vector3.forward) * wreckTurn;
            else { Vector3 f = Flat(wreckTurn * Vector3.forward); if (f.sqrMagnitude < .01f) f = Vector3.forward; wreckTurn = Quaternion.Slerp(wreckTurn, Quaternion.LookRotation(f) * Quaternion.Euler(0f, 0f, wreckSpin > 0f ? 158f : -158f), 1f - Mathf.Exp(-10f * dt)); }
            art.Root.SetPositionAndRotation(wreckAt + Vector3.up * (down ? .62f : .3f), wreckTurn); art.Glow(.15f, 0f, .2f + .2f * Mathf.Sin(Clock * 37f)); Show(.15f);
        }

        protected override void Closed(bool used) { Go(Do.Mount); wreckV = wreckAt; SpeedModifierBus.RaiseSfx("boss_rev", wreckAt, .7f); hint = Left == 1 ? "ONE MORE" : ""; }
        void Mounting(float dt)
        {
            // The bike comes when it is called; the landing throws everybody nearby into the air.
            float t = Mathf.Clamp01(age / .85f), s = t * t * (3f - 2f * t); Vector3 seat = body + Vector3.up * .42f, at = Vector3.Lerp(wreckV, seat, s) + Vector3.up * Mathf.Sin(t * Mathf.PI) * 1.6f; Quaternion turn = Quaternion.Slerp(wreckTurn, Quaternion.Euler(0f, Yaw, 0f), s);
            art.Root.SetPositionAndRotation(at, turn); Show(.3f); Crouch = .15f; Diving = false; Feet = body + Vector3.up * (t > .7f ? Mathf.Sin((t - .7f) / .3f * Mathf.PI * .5f) * 1.1f : 0f); Grounded = t < .7f; Velocity = Vector3.zero; LeftHand = new Vector3(-.16f, 1.52f, .20f); RightHand = new Vector3(.34f, .95f, .1f);
            if (t < 1f) return;
            Riding = true; bike.Set(body, Yaw); SpeedModifierBus.RaiseSfx("warp_smash", body, .7f); Lift(9f, 15f); Rest(); wait = Mathf.Min(wait, 2.4f); Sit();
        }

        void Return()
        {
            Vector3 at; Dark(); if (!Place(PlayerFeet, 18f, 40f, Random.Range(0f, 360f), out at)) { RaycastHit floor; at = Floor(PlayerFeet, 2f, 80f, out floor) ? floor.point : PlayerFeet; }
            bike.Set(at + Vector3.up * 9f, HeadingOf(Flat(PlayerFeet - at))); bike.Hop(-1f); Fx.Ring(at, Vector3.up, 6f, InkOf(Id), .5f); second = false; Rest();
        }

        /// <summary>The fight moved on: the roadies carry the stacks after it.</summary>
        void Follow(float dt)
        {
            if (!ownAmps || amps == null || Clock < nextRing) return; nextRing = Clock + 1.6f; RaycastHit floor; if (!Floor(PlayerFeet, 1.5f, 50f, out floor)) return; amps.Follow(this, floor.point, 12f, 27f, 46f);
        }

        void Sit()
        {
            Quaternion pose = bike.Pose * Quaternion.Euler(-wobble * .5f, 0f, 0f); float heat = now == Do.Charge ? .9f : now == Do.Rev ? .3f + .6f * Mathf.Clamp01(age / Mathf.Max(.1f, charge)) : .25f; art.Root.SetPositionAndRotation(bike.At, pose); art.Glow(heat, 0f, .25f + .25f * Mathf.Sin(Clock * 23f)); Show(heat);
            Feet = bike.At; Velocity = bike.Velocity; Yaw = bike.Heading; Crouch = 1.7088f - SeatEye + (now == Do.Charge ? .16f : 0f); Grounded = !bike.Air; Diving = false; Aim = Vector3.zero;
            Quaternion local = Quaternion.Euler(0f, -Yaw, 0f) * pose; LeftHand = local * new Vector3(-.38f, .60f, .55f); RightHand = local * new Vector3(.38f, .60f, .55f);
            if (now == Do.Circle || now == Do.Skid) Dark();
            if (!Beaten) Fx.Glow(Lamp, now == Do.Rev ? 1.2f + 2.6f * Mathf.Clamp01(age / Mathf.Max(.1f, charge)) : now == Do.Charge ? 4f : .8f, new Color(1f, .93f, .72f, .9f));
        }
        /// <summary>Friends in a room draw the bike from where the host's stands.</summary>
        void Show(float heat) { SpeedRoomStage.Prop("riot_bike", art.Root.position, art.Root.rotation, heat); }
        void Headlight(float power, bool white)
        {
            if (cone == null) return; if (!cone.gameObject.activeSelf) cone.gameObject.SetActive(true);
            // A short, hot beam in the air and the road it is going to take on the ground.
            float r = Mathf.Lerp(.5f, 1.5f, power); cone.SetPositionAndRotation(Lamp, Quaternion.LookRotation(way)); cone.localScale = new Vector3(r, r, Mathf.Lerp(5f, 13f, power));
            Color c = white ? new Color(1f, .97f, .86f, .75f) : new Color(1f, .72f, .30f, .25f + .35f * power); if (white && now == Do.Rev && Mathf.Repeat(age * 14f, 1f) < .5f) c.a *= .55f; tint.SetColor("_Color", c); coneSkin.SetPropertyBlock(tint); SpeedRoomStage.Cone(Lamp, way, cone.localScale, c);
            bool air = way.y > .05f; Vector3 start = now == Do.Charge ? from : bike.At; float gone = now == Do.Charge ? (bike.At - from).magnitude : 0f;
            road.Show(start + way * Mathf.Max(1.4f, gone) - (air ? Vector3.zero : Vector3.up * .3f), way, Mathf.Max(8f, Beam - gone * .4f), StrikeRadius, power, white, air, new Color(1f, .42f, .10f), Time.deltaTime);
        }
        void Dark() { if (cone != null && cone.gameObject.activeSelf) cone.gameObject.SetActive(false); if (road != null) road.Hide(); }
    }
}
#endif
