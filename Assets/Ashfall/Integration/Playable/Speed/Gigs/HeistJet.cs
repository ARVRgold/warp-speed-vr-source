#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Speed.AllNighter;
using Ashfall.Integration.Playable.Speed.Boss;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// The jet behind you in THE HEIST. It flies the same way out, always a little too close, and closer when you slow down. A red line
    /// says where the next burst goes: be somewhere else. Later it also throws rockets that turn, but not as well as you do. Shoot it
    /// and it drops back for a while.
    /// </summary>
    internal sealed class HeistJet
    {
        const float Tell = .95f, Aimed = .62f, Burst = .42f, Slack = 1.25f, Tough = 900f, RocketReach = 2.3f;
        static readonly Color Red = new Color(1f, .10f, .08f), Fire = new Color(1f, .55f, .18f);
        enum Do { Come, Hunt, Aim, Shoot, Reel, Dive, Gone }

        readonly FlightLine way; readonly R23PlayableLoop loop; readonly SpeedProp art; readonly SphereCollider solid; readonly GameObject body;
        Do now = Do.Come; float age, speed = 34f, wait = 1.6f, health = 1f, tough = Tough, spin, weave, shake, bank, tracer; bool struck; Vector3 at, line, from; Quaternion pose = Quaternion.identity; Vector3 end;
        Vector3 rocket, rocketWay; bool rocketOn; float rocketAge, rocketSpeed; int shots;
        /// <summary>It hit you: damage and from where.</summary>
        internal event Action<float, Vector3> Hit; internal event Action Backed;
        internal float S { get; private set; }
        internal Vector3 At { get { return at; } }
        internal int Shots { get { return shots; } }
        internal bool Aiming { get { return now == Do.Aim; } }
        internal bool Reeling { get { return now == Do.Reel; } }
        internal string Doing { get { return now + (rocketOn ? "+rocket" : ""); } }
        SpeedNightFx Fx { get { return SpeedNightFx.Need(loop.Rig.Head.transform, loop.transform); } }

        internal HeistJet(R23PlayableLoop owner, Transform parent, FlightLine line)
        {
            loop = owner; way = line; body = new GameObject("Heist jet"); body.layer = 0; body.transform.SetParent(parent, false); art = SpeedProps.Create("heist_jet", body.transform); art.Tint(Color.white, Color.white);
            solid = body.AddComponent<SphereCollider>(); solid.radius = 2.3f; SpeedTargets.Add(solid, "jet", Hurt); S = -70f; from = way.At(0f) - way.Way(0f) * 64f + Vector3.up * 58f; at = from; body.transform.position = at; SpeedModifierBus.RaiseSfx("hz_train_horn", at, 1f);
        }
        internal void Close() { SpeedTargets.Remove(solid); SpeedModifierBus.RaiseSfx("stop:jet_loop", Vector3.zero, 0f); art.Dispose(); if (body != null) UnityEngine.Object.Destroy(body); now = Do.Gone; }

        float Hurt(float damage, Vector3 where)
        {
            if (now != Do.Hunt && now != Do.Aim && now != Do.Shoot) return 0f; shake = 1f; float loss = Mathf.Min(damage, health * tough); health -= loss / tough; Fx.Star(where, 1.1f, Fire, .16f); if (health > .001f) return loss;
            Go(Do.Reel); health = 1f; tough *= 1.35f; Fx.Star(at, 6f, Fire, .4f); Fx.Ring(at, way.Way(S), 7f, Fire, .5f); SpeedModifierBus.RaiseSfx("fpv_explode", at, .9f); SpeedModifierBus.RaiseSfx("boss_hurt", at, 1f); Backed?.Invoke(); return loss;
        }
        void Go(Do next) { now = next; age = 0f; struck = false; }
        /// <summary>You start again further on: it lost you for a moment.</summary>
        internal void Behind(float you, float by) { S = you - by; rocketOn = false; speed = 26f; wait = 2.8f; Go(Do.Hunt); }
        /// <summary>You are out. It is too fast to stop, and there is a sea in front of it.</summary>
        internal void Finish() { if (now == Do.Dive || now == Do.Gone) return; rocketOn = false; from = at; Vector3 e = way.At(way.Length), w = way.Way(way.Length); w.y = 0f; end = e + w.normalized * 165f + Vector3.Cross(Vector3.up, w.normalized) * 22f; RaycastHit sea; end.y = Physics.Raycast(end + Vector3.up * 40f, Vector3.down, out sea, 260f, BotPuppet.World, QueryTriggerInteraction.Ignore) ? sea.point.y : e.y - 85f; float pool; if (loop.Map.WaterAt(end, 400f, out pool)) end.y = Mathf.Max(end.y, pool); Go(Do.Dive); SpeedModifierBus.RaiseSfx("boss_rev", at, 1f); }

        /// <summary>you: how far along the way you are, how fast you get on, how far off it you fly. hard: 0 at the start, 1 at the end.</summary>
        internal void Step(float dt, float you, float pace, Vector3 chest, Vector3 velocity, float hard, bool live)
        {
            if (now == Do.Gone) return; age += dt; spin += dt * (now == Do.Shoot ? 2200f : now == Do.Aim ? 700f : 60f); shake = Mathf.MoveTowards(shake, 0f, dt * 3f); weave += dt; float gap = you - S, want = Mathf.Lerp(58f, 34f, hard); Vector3 was = at;
            if (now == Do.Dive) { Dive(dt); return; }
            // Never far enough behind to forget, never so close that it is unfair: only somebody who stops gets run over.
            float go = now == Do.Reel ? Mathf.Lerp(8f, pace, age / 3.2f) : Mathf.Clamp(pace + (gap - want) * .55f, 24f, Mathf.Max(60f, pace + 14f)); speed = Mathf.MoveTowards(speed, go, dt * (now == Do.Reel ? 60f : 34f)); S = Mathf.Min(S + speed * dt, you - 3f); if (now == Do.Reel && age > 3.2f) Go(Do.Hunt);
            // Out in the open it hangs over the line, inside it has to come down to where you are.
            float over = 13f * (1f - Mathf.SmoothStep(0f, 1f, (S - 110f) / 150f)); Vector3 w = way.Way(S), side = Vector3.Cross(Vector3.up, w).normalized, aim = way.At(S) + Vector3.up * (over + Mathf.Sin(weave * 1.3f) * .7f) + side * (Mathf.Sin(weave * .83f) * 1.1f);
            if (now == Do.Come) { float t = Mathf.Clamp01(age / 2.4f); aim = Vector3.Lerp(from, aim, t * t * (3f - 2f * t)); if (t >= 1f) Go(Do.Hunt); }
            at = Vector3.Lerp(at, aim, 1f - Mathf.Exp(-14f * dt)); Vector3 v = (at - was) / Mathf.Max(.001f, dt); float turn = Vector3.SignedAngle(new Vector3(w.x, 0f, w.z), Flat(way.Way(S + 16f)), Vector3.up); bank = Mathf.Lerp(bank, Mathf.Clamp(-turn * 1.7f, -48f, 48f) + (now == Do.Reel ? Mathf.Sin(age * 9f) * 26f * Mathf.Max(0f, 1f - age / 2.5f) : 0f), 1f - Mathf.Exp(-5f * dt));
            Vector3 nose = v.sqrMagnitude > 25f ? v.normalized : w; if (now != Do.Reel && chest != at) nose = Vector3.Slerp(nose, (chest - at).normalized, .55f); pose = Quaternion.Slerp(pose, Quaternion.LookRotation(nose, Vector3.up) * Quaternion.Euler(shake * Mathf.Sin(weave * 50f) * 2.5f, 0f, bank), 1f - Mathf.Exp(-9f * dt));
            Show(gap); if (!live) { if (now == Do.Aim || now == Do.Shoot) Go(Do.Hunt); rocketOn = false; return; }
            float far = Vector3.Distance(at, chest); solid.enabled = far > 7f; Fight(dt, chest, velocity, hard, far); Fly(dt, chest);
            if (now != Do.Come && now != Do.Reel && far < 5.5f) { Vector3 push = (w + Vector3.up * .35f).normalized; Hit?.Invoke(34f, at); SpeedModifierBus.RaiseVelocityImpulse(push, 22f); SpeedModifierBus.RaiseSfx("warp_ram", chest, 1f); Fx.Star(Vector3.Lerp(at, chest, .5f), 5f, Fire, .35f); S -= 30f; speed = 18f; wait = 2.2f; Go(Do.Hunt); }
        }
        static Vector3 Flat(Vector3 v) { v.y = 0f; return v; }
        Vector3 Muzzle { get { return at + pose * new Vector3(shots % 2 == 0 ? 1.24f : -1.24f, -.58f, 3.45f); } }

        void Fight(float dt, Vector3 chest, Vector3 velocity, float hard, float far)
        {
            Vector3 muzzle = Muzzle; bool sees = !Physics.Linecast(muzzle, chest, BotPuppet.World, QueryTriggerInteraction.Ignore);
            if (now == Do.Hunt)
            {
                if ((wait -= dt) > 0f) return; if (!sees || far > 150f) { wait = .22f; return; }
                shots++; if (hard > .36f && shots % 3 == 0 && !rocketOn) { Launch(chest, velocity); wait = Mathf.Lerp(2.7f, 1.9f, hard); return; }
                line = (chest - muzzle).normalized; Go(Do.Aim); SpeedModifierBus.RaiseSfx("jet_lock", chest + (at - chest).normalized * 6f, 1f); return;
            }
            if (now == Do.Aim)
            {
                float share = age / Tell; if (age < Aimed) { Vector3 goal = (chest + velocity * Mathf.Min(.22f, far / 320f) - muzzle).normalized; line = Vector3.Slerp(line, goal, 1f - Mathf.Exp(-(7f + 5f * hard) * dt)).normalized; }
                // While it aims the line shivers; when it stops, the burst goes there.
                bool set = age >= Aimed; Color c = set ? Color.Lerp(Red, Color.white, .55f + .45f * Mathf.Sin(age * 80f)) : Red; c.a = Mathf.Lerp(.30f, 1f, share); Fx.Beam(muzzle, muzzle + line * (far + 60f), c, set ? .10f : Mathf.Lerp(.02f, .05f, share)); Fx.Glow(muzzle, 1.2f + share, c); if (age >= Tell) { Go(Do.Shoot); tracer = 0f; SpeedModifierBus.RaiseSfx("jet_burst", muzzle, 1f); } return;
            }
            if (now != Do.Shoot) return;
            while (tracer <= age && tracer < Burst)
            {
                tracer += .06f; float reach = far + 70f; RaycastHit wall; if (Physics.Raycast(muzzle, line, out wall, reach, BotPuppet.World, QueryTriggerInteraction.Ignore)) { reach = wall.distance; Fx.Star(wall.point, 1.6f, Fire, .18f); }
                Vector3 off = UnityEngine.Random.insideUnitSphere * .5f; Fx.Zap(muzzle, muzzle + line * reach + off, Fire, .12f, .09f); Fx.Star(muzzle, 1.7f, Color.white, .07f); float along = Vector3.Dot(chest - muzzle, line);
                if (struck || along < 0f || along > reach + .5f || Vector3.Distance(chest, muzzle + line * along) > Slack) continue; struck = true; Strike(22f, muzzle, chest);
            }
            if (age >= Burst) { wait = Mathf.Lerp(2.5f, 1.35f, hard); Go(Do.Hunt); }
        }
        void Strike(float damage, Vector3 source, Vector3 chest)
        {
            // Nothing touches you in a WARP.
            if (SpeedHeat.Warping) { SpeedModifierBus.RaiseSfx("warp_deflect", chest, 1f); Fx.Ring(chest, (source - chest).normalized, 2.4f, Color.white, .25f); return; } Fx.Star(chest + (source - chest).normalized * .8f, 1.6f, Fire, .2f); Hit?.Invoke(damage, source);
        }

        void Launch(Vector3 chest, Vector3 velocity) { rocketOn = true; rocketAge = 0f; rocket = Muzzle; rocketWay = (chest - rocket).normalized; rocketSpeed = Mathf.Clamp(velocity.magnitude, 20f, 45f) + 21f; SpeedModifierBus.RaiseSfx("fpv_launch", rocket, 1f); SpeedModifierBus.RaiseSfx("jet_lock", chest + (at - chest).normalized * 6f, .9f); }
        void Fly(float dt, Vector3 chest)
        {
            if (!rocketOn) return; rocketAge += dt; Vector3 to = chest - rocket; float far = to.magnitude;
            // It turns after you until it is close: then it goes straight, and one good swerve is enough.
            if (far > 13f) rocketWay = Vector3.RotateTowards(rocketWay, to / far, 78f * Mathf.Deg2Rad * dt, 0f).normalized; Vector3 step = rocketWay * rocketSpeed * dt; RaycastHit wall; bool hits = Physics.Raycast(rocket, rocketWay, out wall, step.magnitude + .2f, BotPuppet.World, QueryTriggerInteraction.Ignore);
            float t = Mathf.Clamp01(Vector3.Dot(to, step) / Mathf.Max(.0001f, step.sqrMagnitude)); bool near = Vector3.Distance(rocket + step * t, chest) < RocketReach * .62f; Vector3 tail = rocket; rocket += step; Fx.Beam(rocket, tail - rocketWay * 4.5f, Fire, .16f); Fx.Glow(rocket, 1.5f + .4f * Mathf.Sin(rocketAge * 40f), Red); SpeedModifierBus.RaiseSfx("loop:fpv_buzz", rocket, .8f);
            if (!near && !hits && rocketAge < 5f && !(rocketAge > 1.2f && Vector3.Dot(to, rocketWay) < -6f)) return; rocketOn = false; SpeedModifierBus.RaiseSfx("stop:fpv_buzz", Vector3.zero, 0f); Vector3 bang = near ? chest + (rocket - chest).normalized : hits ? wall.point : rocket; Fx.Star(bang, 6f, Fire, .4f); Fx.Star(bang, 3f, Color.white, .2f); Fx.Ring(bang, Vector3.up, 6f, Fire, .45f); SpeedModifierBus.RaiseSfx("fpv_explode", bang, 1f); if (Vector3.Distance(bang, chest) < RocketReach) Strike(30f, tail, chest);
        }

        void Show(float gap)
        {
            float burn = Mathf.Clamp01(speed / 50f); body.transform.SetPositionAndRotation(at, pose); art.Glow(now == Do.Reel ? .9f : .25f + .35f * burn + .3f * (1f - health), now == Do.Aim ? age / Tell * .5f : 0f, burn); art.Turn("GunL", GunL, Quaternion.Euler(0f, 0f, spin)); art.Turn("GunR", GunR, Quaternion.Euler(0f, 0f, -spin)); float tilt = Mathf.Clamp((36f - speed) * 1.6f, 0f, 55f); var nozzle = Quaternion.Euler(-tilt, 0f, 0f); art.Turn("EngineL", EngineL, nozzle); art.Turn("EngineR", EngineR, nozzle); art.Turn("FlameL", EngineL, nozzle); art.Turn("FlameR", EngineR, nozzle);
            Vector3 back = pose * Vector3.back, push = pose * (nozzle * Vector3.back); Fx.Glow(at + pose * Lamp, 2.6f, new Color(1f, .93f, .74f, .9f)); for (int side = 0; side < 2; side++) { Vector3 n = at + pose * (side == 0 ? EngineL : EngineR) + push * 1.1f; Fx.Beam(n, n + push * (2f + 5f * burn), new Color(1f, .5f, .16f, .8f), .5f); } if (now == Do.Reel || health < .5f) Fx.Glow(at - back * UnityEngine.Random.Range(-2f, 1f) + UnityEngine.Random.insideUnitSphere, 2.2f, new Color(1f, .4f, .1f, .6f));
            SpeedModifierBus.RaiseSfx("loop:jet_loop", at, Mathf.Lerp(1f, .55f, Mathf.Clamp01(gap / 90f)));
        }
        internal static readonly Vector3 GunL = new Vector3(-1.24f, -.58f, 2.4f), GunR = new Vector3(1.24f, -.58f, 2.4f), EngineL = new Vector3(-2.45f, .13f, -.15f), EngineR = new Vector3(2.45f, .13f, -.15f), Lamp = new Vector3(0f, -.55f, 3.25f);

        void Dive(float dt)
        {
            const float Fall = 2.3f; float t = age / Fall; Vector3 was = at; if (t < 1f)
            {
                // Over your head, nose down, on fire.
                Vector3 mid = way.At(way.Length) + Vector3.up * 15f; float u = 1f - t; at = from * (u * u) + mid * (2f * u * t) + end * (t * t); Vector3 v = at - was; if (v.sqrMagnitude > .0001f) pose = Quaternion.LookRotation(v.normalized, Vector3.up) * Quaternion.Euler(0f, 0f, age * 210f * t); speed = 60f; Show(20f); Fx.Glow(at + UnityEngine.Random.insideUnitSphere * 1.5f, 3.4f, new Color(1f, .45f, .1f, .8f)); return;
            }
            Fx.Star(end, 26f, Fire, .7f); Fx.Star(end + Vector3.up * 5f, 15f, Color.white, .4f); for (int i = 0; i < 3; i++) Fx.Ring(end + Vector3.up * (1f + i * 5f), Vector3.up, 26f - i * 6f, Fire, .9f + i * .2f); SpeedModifierBus.RaiseSfx("fpv_explode", end, 1f); SpeedModifierBus.RaiseSfx("boss_down", Vector3.zero, .9f); Close();
        }
    }
}
#endif
