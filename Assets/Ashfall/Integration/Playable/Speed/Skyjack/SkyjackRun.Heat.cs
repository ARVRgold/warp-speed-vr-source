#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using UnityEngine.XR;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;
using Racer = Ashfall.Integration.Playable.Speed.SkyjackRacers.Racer;

namespace Ashfall.Integration.Playable.Speed
{
    // The race side of HEAT and WARP (0.3.0 spec 3): what warms you, what a WARP goes through, and batting notes away
    // with the blade.
    public sealed partial class SkyjackRun
    {
        internal int Smashes, Rams, NearPasses, BladeParries;
        float parryUntil = -1, swingRest, nearAt = -99, bonkAt = -99; int nearSite = -1, nearLap = -1;
        readonly int[] passLap = new int[64];
        Vector3 bladeWas; bool bladeKnown;

        // What a hit costs: `loss` is the standard share of your speed, scaled by the glider. A WARP shrugs it off.
        bool Hurt(float loss)
        {
            if (SpeedHeat.Warping) return false;
            Vector3 v = loop.Rig.MotionVelocity;
            loss = Mathf.Clamp01(loss * (1 - SpeedGliders.Current.HitKeep) / .4f);
            if (v.sqrMagnitude > 9) Kick(-v, v.magnitude * loss);
            SpeedHeat.TakeHit();
            Lift();
            return true;
        }

        void Buzz(float amplitude, float seconds, bool both = true)
        {
            for (int h = 0; h < 2; h++)
            {
                if (!both && h == (loop.Rig.PrimaryHand == 0 ? 1 : 0)) continue;
                var device = InputDevices.GetDeviceAtXRNode(h == 0 ? XRNode.LeftHand : XRNode.RightHand);
                if (device.isValid) device.SendHapticImpulse(0u, Mathf.Clamp01(amplitude), seconds);
            }
        }

        // Before the rivals move: they need to know what you are doing this frame.
        void TricksBefore(float dt, Vector3 eye)
        {
            BladeWatch(dt); SpinStep(dt);
            racers.PlayerWarping = SpeedHeat.Warping;
            racers.PlayerParry = Seconds < parryUntil;
            racers.HeldByYou = held;
            racers.Grooves = grooves;
        }

        void TricksAfter(float dt, Vector3 eye)
        {
            bool flying = phase == Phase.Race && airborne && !Complete;
            PedalsStep(dt, eye, flying);
            GroovesStep(dt, eye, flying);
            if (!flying) return;
            BladeCut(eye);
            if (racers.PlayerDraft > .3f) SpeedHeat.Flow(HeatFlow.Slipstream, dt);
            NearHazards(eye);
            if (SpeedHeat.Warping) WarpHumans(eye);
            Winds(eye, dt);
            SoftWalls(eye, dt);
        }

        // Skimming an obstacle without touching it: once per obstacle and lap, paid when you are through.
        void NearHazards(Vector3 eye)
        {
            if (world.Hazards.Count == 0) return;
            Vector3 chest = Vector3.up * .55f;
            if (world.HazardSweep(last - chest, eye - chest, 3.1f, world.Clock, out _, out int index) && index >= 0 && index < passLap.Length)
            { nearSite = index; nearAt = Seconds; nearLap = Lap; }
            if (nearSite < 0 || Seconds - nearAt < .16f) return;
            int site = nearSite; nearSite = -1;
            if (hazardImmune > 0 || Seconds - bonkAt < 1.2f || passLap[site] == nearLap || SpeedHeat.Warping) return;
            passLap[site] = nearLap;
            NearPasses++;
            SpeedHeat.Earn(HeatEvent.HazardPass);
            FlashLabel("CLOSE ONE!", .9f);
            Buzz(.35f, .05f);
        }

        // A WARP goes through moving obstacles: they burst, you do not notice.
        bool WarpSmash(Vector3 eye)
        {
            Vector3 chest = Vector3.up * .55f;
            if (!world.HazardSweep(last - chest, eye - chest, 1.7f, world.Clock, out _, out int index)) return false;
            Vector3 v = loop.Rig.MotionVelocity;
            world.HazardSmash(index, eye + v * .03f, v);
            Smashes++;
            SpeedModifierBus.RaiseSfx("warp_smash", Vector3.zero, 1);
            SpeedHeat.Active?.Impact(transform.position + eye + v.normalized * 2, v.normalized);
            FlashLabel("SMASH!", 1.2f);
            return true;
        }

        void Rammed(Racer r)
        {
            Rams++; RivalHits++;
            Vector3 v = loop.Rig.MotionVelocity;
            SpeedModifierBus.RaiseSfx("warp_ram", Vector3.zero, 1);
            SpeedHeat.Active?.Impact(transform.position + r.Position, v.normalized);
            FlashLabel("RAMMED " + r.Name, 1.4f);
            if (net != null && !net.IsHost) { ClaimsSent++; NetSend(SkyjackNetEventKind.Hit, net.OwnSlot, r.Slot, ++shotSeq, r.Position, Vector3.zero, .35f); }
        }

        void WarpHumans(Vector3 eye)
        {
            for (int k = 0; k < remoteCount; k++)
            {
                var m = remotes[k];
                if (!RemoteRacing(k) || Seconds < m.RamRest || (m.Pos - eye).sqrMagnitude > 3.6f * 3.6f) continue;
                m.RamRest = Seconds + 2;
                Vector3 push = Vector3.ProjectOnPlane(m.Pos - eye, T.Forward(Progress));
                push = push.sqrMagnitude < .05f ? T.Right(Progress) : push.normalized;
                NetSend(SkyjackNetEventKind.Warp, net.OwnSlot, m.Slot, ++shotSeq, eye, push, 13);
                Rams++; RivalHits++;
                SpeedModifierBus.RaiseSfx("warp_ram", Vector3.zero, 1);
                SpeedHeat.Active?.Impact(transform.position + m.Pos, loop.Rig.MotionVelocity.normalized);
                racers.BurstAt(m.Pos, m.Vel * .6f);
                FlashLabel("RAMMED " + m.Name, 1.4f);
            }
        }

        // Someone's WARP went through you.
        void RammedBy(string who, Vector3 push, float speed)
        {
            if (phase != Phase.Race || Complete || SpeedHeat.Warping) return;
            Kick(push, Mathf.Clamp(speed, 4, 16));
            Hurt(.3f);
            HitsTaken++;
            racers.ShieldPlayer(2);
            SpeedModifierBus.RaiseSfx("warp_ram", Vector3.zero, .9f);
            Buzz(1, .2f);
            FlashLabel("RAMMED BY " + who, 1.6f);
        }

        // Tunnel walls, floors and ceilings: you slide along them and lose a little speed. Nothing stops dead.
        float scrapeRest; internal int Scrapes { get; private set; }
        void SoftWalls(Vector3 eye, float dt)
        {
            scrapeRest -= dt;
            Vector3 push = world.WallPush(eye, Progress, .9f, out float depth);
            if (depth <= 0) return;
            Vector3 v = loop.Rig.MotionVelocity;
            float outward = -Vector3.Dot(v, push);
            Kick(push, Mathf.Max(0, outward) + Mathf.Min(2 + depth * 5, 24));
            if (outward < 4 || scrapeRest > 0) { scrapeRest = Mathf.Max(scrapeRest, .15f); return; }
            scrapeRest = .5f; Scrapes++;
            if (!SpeedHeat.Warping) Kick(-v, v.magnitude * Mathf.Clamp(outward / 90, .04f, .2f));
            SpeedModifierBus.RaiseSfx("pedal_blocked", Vector3.zero, Mathf.Clamp(outward / 25, .35f, .9f));
            Buzz(Mathf.Clamp01(outward / 22), .1f);
        }

        // Course weather: gusts, magnets, falling water.
        string windName; float windSaid = -99;
        void Winds(Vector3 eye, float dt)
        {
            if (SpeedHeat.Warping) return;
            Vector3 a = world.FieldAt(eye, out string name);
            float strength = a.magnitude;
            if (strength < .5f) { windName = null; return; }
            Kick(a, strength * dt);
            if (strength > 4 && name != windName && Seconds - windSaid > 4) { windName = name; windSaid = Seconds; if (!string.IsNullOrEmpty(name)) FlashLabel(name, 1.4f); Buzz(.4f, .15f); }
        }

        // A hard swing of the blade opens a third of a second in which it bats notes back and cuts.
        void BladeWatch(float dt)
        {
            swingRest -= dt;
            var rig = loop.Rig;
            var hand = rig.PrimaryHand == 0 ? rig.Left : rig.Right;
            if (hand == null || !loop.Gameplay.HasWeapon || !Networking.R24LanLoadout.Melee(loop.Gameplay.ActiveWeaponId)) { bladeKnown = false; return; }
            Vector3 at = hand.position - rig.Head.transform.position + hand.forward * .5f;
            if (bladeKnown && dt > 1e-4f && (at - bladeWas).magnitude / dt > 3.2f && swingRest <= 0)
            {
                Swing();
            }
            bladeWas = at; bladeKnown = true;
        }

        // 0.5.5: no guns in a race. The same swing cuts: whoever flies beside you spins out, their mines burst, a cymbal crashes.
        const float BladeReach = 6.5f; bool cutOpen; internal int Swings, Cuts;
        internal void Swing()
        {
            parryUntil = Seconds + .35f; swingRest = .5f; cutOpen = true; Swings++;
            if (phase != Phase.Race || Complete || !airborne) return;
            Vector3 eye = Eye, look = loop.Rig.Head.transform.forward;
            if (world.HitCymbal(eye, eye + look * 8)) CymbalHits++;
        }

        /// <summary>Test pilots: swings when somebody is there to be cut.</summary>
        public bool TrySwing()
        {
            if (swingRest > 0 || phase != Phase.Race || Complete || !airborne) return false;
            bool there = racers.Beside(Eye, BladeReach) != null;
            for (int k = 0; k < remoteCount && !there; k++) there = RemoteRacing(k) && Cuttable(remotes[k]) && (remotes[k].Pos - Eye).sqrMagnitude < BladeReach * BladeReach * .6f;
            if (there) Swing();
            return there;
        }

        void BladeCut(Vector3 eye)
        {
            if (!cutOpen || plan.Trial) return;
            if (Seconds >= parryUntil) { cutOpen = false; return; }
            var r = racers.Slash(eye, BladeReach);
            if (r != null)
            {
                cutOpen = false; Cuts++;
                racers.Cut(r, eye);
                NoteLanded(r);
                CutFelt(r.Position, r.Forward * r.Speed, r.Name);
                return;
            }
            for (int k = 0; k < remoteCount; k++)
            {
                var m = remotes[k];
                if (!RemoteRacing(k) || Seconds < m.RamRest || !Cuttable(m) || (m.Pos - eye).sqrMagnitude > BladeReach * BladeReach * .6f) continue;
                m.RamRest = Seconds + 2.5f; cutOpen = false; Cuts++; RivalHits++;
                Vector3 push = Vector3.ProjectOnPlane(m.Pos - eye, T.Forward(Progress));
                CutHuman(m, push.sqrMagnitude < .05f ? T.Right(Progress) : push.normalized);
                CutFelt(m.Pos, m.Vel, m.Name);
                return;
            }
        }
        void CutFelt(Vector3 at, Vector3 speed, string who)
        {
            SpeedModifierBus.RaiseSfx("pedal_hit", Vector3.zero, 1);
            SpeedHeat.Active?.Impact(transform.position + at, speed.sqrMagnitude > 1 ? speed.normalized : T.Forward(Progress));
            Buzz(1, .12f);
            FlashLabel("CUT " + who + "!", 1.3f);
        }

        void Batted(string who)
        {
            Parries++; BladeParries++;
            SpeedHeat.Earn(HeatEvent.Parry);
            Kick(loop.Rig.MotionVelocity, ParryBoost);
            SpeedModifierBus.RaiseSfx("warp_deflect", Vector3.zero, 1);
            Buzz(1, .09f);
            FlashLabel(SpeedHeat.Warping ? "DEFLECTED!" : "BACK AT " + who + "!", 1.2f);
        }
    }
}
#endif
