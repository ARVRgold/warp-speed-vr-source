#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Speed.SkyRoads;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Boss
{
    /// <summary>
    /// VANDAL: keeps to the far roofs, sprays a road at you that burns, and shoots down the end of it. But every road cools: for a few
    /// seconds it is gold, and a gold road runs both ways. Get on it and it carries you straight to the hand that sprayed it.
    /// </summary>
    public sealed class BossVandal : SpeedBoss
    {
        enum Do { Perch, Draw, Burn, Gold, Caught, Away }
        const float RoadWidth = 2.6f, BurnReach = 1.6f, RideReach = 3.0f, RideSpeed = 50f, Catch = 9f, SnipeDamage = 40f;
        protected override int FullOpenings { get { return 3; } } protected override int GuestOpenings { get { return 2; } }
        Do now = Do.Perch; float age, wait, laid, long_, burnAt, unseen, shot, tellAt, extend, stuck, leave = -1f, shy = 24f; int blind; Vector3 a, b, way, aim, awayTo; readonly RoadRide ride = new RoadRide(); bool riding, rode, fired, shut; float rideBest, rideSince; ChargeLane lane; string say = "";
        static readonly Color Ink = new Color(.50f, 1f, .12f), Fire = new Color(1f, .36f, .06f), Gold_ = new Color(1f, .76f, .16f);

        internal override string Doing { get { return now.ToString(); } }
        internal Vector3 RoadStart { get { return a; } } internal Vector3 RoadEnd { get { return b; } } internal bool Riding_ { get { return riding; } }
        protected override string Hint { get { return now == Do.Gold ? riding ? "HOLD ON" : "GOLD! GET ON THE ROAD" : now == Do.Burn ? "LET IT COOL. IT TURNS GOLD" : now == Do.Draw ? "GET CLEAR OF THE PAINT" : Opened == 0 || Shrugged > 12 ? "THE ROAD TURNS GOLD. THEN RIDE IT" : say; } }

        protected override void Begin()
        {
            Runtime.PuppetGun(Index, "awp"); lane = ChargeLane.Create(Loop.transform); Vector3 at; if (Roost(out at)) Feet = at; aim = PlayerChest; Stand(false);
            SpeedVoice.Preload("vandal_intro", "vandal_taunt", "vandal_attack", "vandal_open", "vandal_hurt", "vandal_beaten", "vandal_win"); wait = .6f;
        }
        protected override void Clean() { if (lane != null) Object.Destroy(lane.gameObject); lane = null; SpeedSkyRoads.ClearShow(); }
        void Go(Do next) { now = next; age = 0f; }
        Quaternion Turn { get { return Quaternion.Euler(0f, Yaw, 0f); } }

        /// <summary>Somewhere high and far with a clear line to you.</summary>
        bool Roost(out Vector3 at)
        {
            at = Feet; float best = float.NegativeInfinity, least = blind > 2 ? 11f : 22f; bool seen = false;
            // You sit under something no roof looks into: after a hop or two for nothing the search comes down and closer, floor by floor.
            for (int i = 0; i < (blind > 0 ? 21 : 9); i++)
            {
                Vector3 p; if (!(i < 6 ? Runtime.RoofSite(out p) : i < 9 ? Place(PlayerFeet, i < 8 ? 40f : 24f, i < 8 ? 75f : 44f, Random.Range(0f, 360f), out p) : Place(PlayerFeet, least + 1f, blind > 2 ? 24f : 46f, i * 30f + Random.Range(0f, 30f), out p, 2.4f, .4f))) continue;
                bool clear = Clear(p + Vector3.up * 1.5f, PlayerChest); float d = Vector3.Distance(p, PlayerFeet), score = (clear ? 60f : 0f) - Mathf.Abs(d - 62f) * .6f + Mathf.Min(24f, p.y - PlayerFeet.y) * .8f - (Vector3.Distance(p, Feet) < 18f ? 40f : 0f) + Random.Range(0f, 8f);
                if (d < least || score <= best) continue; best = score; at = p; seen = clear; shy = Mathf.Min(24f, d * .62f);
            }
            if (blind > 0 && !seen && InSight(out Vector3 room)) { at = room; shy = Mathf.Min(24f, Vector3.Distance(at, PlayerFeet) * .62f); return true; }
            return best > float.NegativeInfinity;
        }

        /// <summary>Rooms and corridors: from your own eyes outward, along lines with nothing in the way, wherever there is a floor below.</summary>
        bool InSight(out Vector3 at)
        {
            at = Feet; Vector3 eye = PlayerChest; float best = float.NegativeInfinity;
            for (int i = 0; i < 20; i++)
            {
                Vector3 dir = (Way(i * 18f + Random.Range(0f, 18f)) + Vector3.up * Random.Range(-.10f, .28f)).normalized; RaycastHit hit; float free = Physics.Raycast(eye, dir, out hit, 46f, World, QueryTriggerInteraction.Ignore) ? hit.distance - 1f : 46f;
                for (float share = 1f; share > .4f && free * share > 5f; share -= .28f)
                {
                    if (!Floor(eye + dir * free * share, .2f, 14f, out hit)) continue; Vector3 p = hit.point;
                    if (Loop.Map.IsBelowFallFailsafe(p.y) || Physics.CheckSphere(p + Vector3.up * .8f, .4f, World, QueryTriggerInteraction.Ignore) || Physics.Raycast(p + Vector3.up * .2f, Vector3.up, 1.9f, World, QueryTriggerInteraction.Ignore) || !Clear(p + Vector3.up * 1.5f, eye)) continue;
                    float score = Mathf.Min(30f, Vector3.Distance(p, PlayerFeet)) + Mathf.Clamp(p.y - PlayerFeet.y, 0f, 8f) - (Vector3.Distance(p, Feet) < 5f ? 12f : 0f) + Random.Range(0f, 6f); if (score > best) { best = score; at = p; }
                }
            }
            return best > float.NegativeInfinity;
        }

        void Stand(bool spray)
        {
            Vector3 d = Flat(PlayerFeet - Feet); if (d.sqrMagnitude > .01f) Yaw = Mathf.MoveTowardsAngle(Yaw, HeadingOf(d), 500f * Time.deltaTime); Grounded = true; Diving = Gliding = false; Velocity = Vector3.zero; Crouch = .22f + Mathf.Sin(Clock * 2f) * .02f;
            Vector3 shoulder = Feet + Vector3.up * 1.36f, to = (aim - shoulder).normalized; RightHand = Quaternion.Inverse(Turn) * (to * .34f) + new Vector3(.18f, 1.30f, 0f); Aim = to;
            LeftHand = spray ? Quaternion.Inverse(Turn) * ((b - shoulder).normalized * .62f) + new Vector3(-.18f, 1.34f, 0f) : Quaternion.Inverse(Turn) * (to * .66f) + new Vector3(.02f, 1.26f, 0f);
        }
        Vector3 Can { get { return Feet + Turn * LeftHand; } }

        protected override void Introduce(float dt, float share) { aim = Vector3.Lerp(aim, PlayerChest, dt * 4f); Stand(true); b = Feet + Turn * new Vector3(-6f, 6f + Mathf.Sin(share * 14f) * 5f, 3f); Fx.Zap(Can, Can + (Random.onUnitSphere + Vector3.up) * 1.6f, Ink, .3f, .05f); }

        protected override void Guard(float dt)
        {
            age += dt; float near = Vector3.Distance(PlayerChest, Chest); bool sees = PlayerUp && !Hidden && Clear(Feet + Vector3.up * 1.5f, PlayerChest);
            if (near < Catch + 1f && PlayerUp && now != Do.Away && (riding || SpeedHeat.Warping || now != Do.Perch || leave >= 0f)) { Caught_(riding ? 5f : 3.8f); return; }
            // You came by yourself: a moment to pack up, and gone.
            if (!riding && now != Do.Away && near < shy && PlayerUp) { if (leave < 0f) { leave = 0f; SpeedModifierBus.RaiseSfx("boss_spray", Chest, .7f); } leave += dt; Fx.Glow(Chest + Random.insideUnitSphere * .8f, 1.6f, new Color(Ink.r, Ink.g, Ink.b, .5f)); if (leave > Mathf.Lerp(1.3f, .75f, Hard)) { Leave(); return; } } else if (leave >= 0f && near > shy + 6f) leave = -1f;
            switch (now)
            {
                case Do.Perch:
                    aim = Vector3.Lerp(aim, PlayerChest, 1f - Mathf.Exp(-5f * dt)); Stand(false); lane.Hide(); wait -= dt; unseen = sees ? 0f : unseen + dt; if (unseen > (blind > 0 ? 1.4f : 2.6f)) { if (PlayerUp && !Hidden) blind++; Leave(); break; }
                    if (wait <= 0f && sees) { blind = 0; Go(Do.Draw); rode = riding = shut = false; SpeedModifierBus.RaiseSfx("boss_spray", Chest, 1f); if (Random.value < .5f) SpeedVoice.Say("vandal_attack", SpeedVoice.Line, 1f, Voice); } break;
                case Do.Draw: Drawing(dt); break;
                case Do.Burn: Burning(dt, sees); break;
                case Do.Gold: Golden(dt); break;
                case Do.Away: Going(dt); break;
                default: Go(Do.Perch); wait = .8f; break;
            }
        }

        void Drawing(float dt)
        {
            float length = Mathf.Lerp(1.05f, .75f, Hard), share = age / length; if (share < .75f) { Vector3 feet = PlayerFeet + Flat(PlayerVelocity) * .25f; RaycastHit floor; if (Floor(feet, .6f, 3f, out floor)) feet = floor.point + Vector3.up * .35f; a = Feet + Vector3.up * .15f; way = (feet - a).normalized; long_ = Mathf.Min(150f, Vector3.Distance(a, feet) + 7f); a += way * 1.6f; b = a + way * long_; }
            aim = Vector3.Lerp(aim, PlayerChest, dt * 4f); Stand(true); lane.Show(a, way, long_, RoadWidth * .5f, Mathf.Clamp01(share + .2f), share >= .75f, true, Ink, dt); Fx.Glow(Can, .5f + share * .6f, Ink);
            if (share < 1f) return; Go(Do.Burn); laid = 0f; shot = 0f; fired = false; burnAt = -1f; aim = PlayerChest; SpeedModifierBus.RaiseSfx("pedal_fuzz", a, .9f);
        }
        void Burning(float dt, bool sees)
        {
            var roads = SpeedSkyRoads.Active; float before = laid; laid = Mathf.Min(long_, laid + 135f * dt); if (roads != null && laid > before) roads.LayShow(a + way * before, a + way * laid, RoadWidth, SpeedSkyRoads.RoadKind.Burning, Fire, Ink, 12f, before <= 0f);
            lane.Hide(); if (laid < long_) { Stand(true); Fx.Star(a + way * laid, 1.6f, Fire, .12f); } else Snipe(dt, sees);
            if (PlayerUp && Clock - burnAt > .34f && Beside(PlayerFeet + Vector3.up * .7f, laid) < BurnReach) { burnAt = Clock; Strike(10f + 4f * Hard, PlayerFeet, Vector3.up, 5f); Fx.Star(PlayerFeet + Vector3.up * .3f, 1.2f, Fire, .2f); }
            if (age < Mathf.Lerp(3.9f, 3.1f, Hard) || shot > .55f && !fired) return;
            Go(Do.Gold); extend = 3.6f; if (roads != null) roads.TurnShow(SpeedSkyRoads.RoadKind.Gold, Gold_, Color.white, extend + .4f); SpeedModifierBus.RaiseSfx("pedal_grab", PlayerFeet, 1f); SpeedModifierBus.RaiseSfx("riff_take", Vector3.zero, .8f); for (int i = 0; i < 5; i++) Fx.Star(a + way * long_ * (i / 4f), 2.2f, Gold_, .35f);
        }
        float Beside(Vector3 p, float upTo) { float t = Mathf.Clamp(Vector3.Dot(p - a, way), 0f, upTo); return Vector3.Distance(p, a + way * t); }

        void Snipe(float dt, bool sees)
        {
            shot += dt; float tell = Mathf.Lerp(1.5f, 1.05f, Hard); if (fired) { aim = Vector3.Lerp(aim, PlayerChest, dt * 2f); Stand(false); if (SecondHalf && shot > tell + .6f && age < 2.4f) { fired = false; shot = tell * .35f; } return; }
            // The rifle is slower than you: keep flying across it.
            if (shot < tell * .86f) aim = Vector3.Lerp(aim, PlayerChest, 1f - Mathf.Exp(-(3.4f + 2.6f * Hard) * dt)); Stand(false); Vector3 muzzle; Runtime.TryMuzzle(Index, out muzzle); float share = shot / tell; Fx.Beam(muzzle, muzzle + (aim - muzzle).normalized * (Vector3.Distance(aim, muzzle) + 14f), new Color(1f, .08f, .10f, Mathf.Lerp(.35f, 1f, share)), Mathf.Lerp(.015f, .05f, share)); if (share > .8f) Fx.Glow(muzzle, .9f, new Color(1f, .2f, .2f));
            if (shot < tell) return; fired = true; SpeedModifierBus.RaiseSfx("boss_snipe", muzzle, 1f); Vector3 dir = (aim - muzzle).normalized; float range = 220f; RaycastHit wall; if (Physics.Raycast(muzzle, dir, out wall, range, World, QueryTriggerInteraction.Ignore)) range = wall.distance; Vector3 end = muzzle + dir * range;
            float along = Mathf.Clamp(Vector3.Dot(PlayerChest - muzzle, dir), 0f, range); Vector3 close = muzzle + dir * along; bool hit = Vector3.Distance(PlayerChest, close) < .6f, shield = hit && SpeedSkyRoads.LineBlocked(muzzle, PlayerChest) && !Between(muzzle); if (shield) end = close; Fx.Zap(muzzle, end, new Color(1f, .4f, .3f), .3f, .07f); Fx.Star(muzzle, 1.4f, Color.white, .1f); Fx.Star(end, 1.1f, Fire, .2f);
            if (hit && !shield) Strike(SnipeDamage, muzzle, Vector3.zero, 0f); else if (shield) SpeedModifierBus.RaiseSfx("warp_deflect", close, .8f);
        }
        /// <summary>VANDAL's own paint does not stop VANDAL's own shot.</summary>
        bool Between(Vector3 muzzle) { return Beside(PlayerChest, long_) < 2.4f; }

        void Golden(float dt)
        {
            extend -= dt; aim = Vector3.Lerp(aim, PlayerChest, dt * 3f); Stand(false); Vector3 feet = PlayerFeet; float beside = Beside(feet + Vector3.up * .4f, long_);
            if (!riding && !shut && PlayerUp && beside < RideReach) { riding = true; stuck = 0f; rideBest = float.PositiveInfinity; if (!rode) { rode = true; Tricks++; } SpeedModifierBus.RaiseSfx("groove_lock", Vector3.zero, 1f); SpeedModifierBus.RaiseSfx("track_surge", Vector3.zero, .8f); }
            if (riding)
            {
                float t = Vector3.Dot(feet - a, way); stuck = ride.Carry(Loop, a + way * Mathf.Clamp(t, 0f, long_) + Vector3.up * .5f, -way, RideSpeed, 7f, dt) < 7f ? stuck + dt : 0f;
                // Pinned behind something: the speed says you are moving, the place says you are not. That ride is over, or VANDAL would wait up there for good.
                if (t < rideBest - 1.5f) { rideBest = t; rideSince = Clock; } else if (Clock - rideSince > 1.4f) { riding = false; shut = true; extend = Mathf.Min(extend, .4f); }
                Loop.Rig.TopUpSkyjackPack(1f); Fx.Glow(feet, 1.6f, Gold_); if (riding && extend < 1f && stuck < .9f) { extend = 1.4f; SpeedSkyRoads.Active?.TurnShow(SpeedSkyRoads.RoadKind.Gold, Gold_, Color.white, 1.8f); } if (beside > RideReach + 6f || stuck > 1.6f || !PlayerUp) { riding = false; extend = Mathf.Max(extend, 1.2f); }
            }
            if (extend > 0f) return; riding = false; Go(Do.Perch); wait = Mathf.Lerp(1.5f, .7f, Hard); if (Random.value < .35f) Leave();
        }

        void Caught_(float seconds)
        {
            lane.Hide(); riding = false; leave = -1f; Go(Do.Caught); SpeedSkyRoads.Active?.TurnShow(SpeedSkyRoads.RoadKind.Gold, Gold_, Color.white, 1.2f); SpeedModifierBus.RaiseSfx("momentum_hit", Chest, 1f); OpenUp(Guest ? seconds - .6f : seconds);
            // You stop right there instead of sailing past.
            Vector3 v = PlayerVelocity; if (v.magnitude > 14f) SpeedModifierBus.RaiseVelocityImpulse(-v.normalized, v.magnitude - 9f);
        }
        protected override bool Cracks(float amount) { if (!SpeedHeat.Warping || Vector3.Distance(PlayerChest, Chest) > 14f || now == Do.Away) return false; Caught_(4f); return true; }
        protected override void Opened_(float dt)
        {
            // Backed up against the edge with nothing but an empty can.
            age += dt; Vector3 d = Flat(PlayerFeet - Feet); if (d.sqrMagnitude > .01f) Yaw = Mathf.MoveTowardsAngle(Yaw, HeadingOf(d), 260f * dt); Crouch = .42f + Mathf.Sin(Clock * 9f) * .03f; Grounded = true; Velocity = Vector3.zero; LeftHand = new Vector3(-.26f, 1.36f + Mathf.Sin(Clock * 13f) * .05f, .42f); RightHand = new Vector3(.40f, .70f, .10f); Aim = Turn * new Vector3(.3f, -1f, .2f);
            for (int i = 0; i < 3; i++) { float k = Clock * 4.6f + i * 2.094f; Fx.Glow(Head + new Vector3(Mathf.Cos(k) * .32f, .26f, Mathf.Sin(k) * .32f), .2f, new Color(1f, .85f, .25f, .95f)); }
        }
        protected override void Closed(bool used) { say = Left == 1 ? "ONE MORE" : ""; Leave(); if (!used) Lift(12f, 14f); }

        void Leave()
        {
            leave = -1f; lane.Hide(); if (!Roost(out awayTo)) awayTo = Feet; Go(Do.Away); SpeedModifierBus.RaiseSfx("glider_open", Feet, .8f); for (int i = 0; i < 6; i++) Fx.Star(Chest + Random.insideUnitSphere * 1.4f, 2.6f, new Color(Ink.r * .7f, Ink.g * .8f, Ink.b, .8f), .5f); a = Feet;
        }
        void Going(float dt)
        {
            // Off the roof on wings, trailing paint: fast, but you can see where.
            float d = Vector3.Distance(a, awayTo), length = Mathf.Clamp(d / 62f, .5f, 1.8f), t = Mathf.Clamp01(age / length), s = t * t * (3f - 2f * t); Vector3 at = Vector3.Lerp(a, awayTo, s) + Vector3.up * Mathf.Sin(t * Mathf.PI) * Mathf.Clamp(d * .22f, 3f, 16f); Velocity = (at - Feet) / Mathf.Max(.001f, dt); Feet = at; Gliding = true; Grounded = false; Diving = false; Crouch = 0f; if (Flat(Velocity).sqrMagnitude > 1f) Yaw = HeadingOf(Flat(Velocity)); LeftHand = new Vector3(-.75f, 1.45f, .05f); RightHand = new Vector3(.75f, 1.45f, .05f); Aim = Turn * Vector3.forward;
            if (t < 1f) return; Gliding = false; Feet = awayTo; aim = PlayerChest; Go(Do.Perch); wait = Mathf.Lerp(1.3f, .6f, Hard); unseen = 0f; Fx.Ring(Feet + Vector3.up * .1f, Vector3.up, 3f, Ink, .35f);
        }
    }
}
#endif
