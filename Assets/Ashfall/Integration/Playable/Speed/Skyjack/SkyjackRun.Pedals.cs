#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.UI.Zine;
using UnityEngine;
using UnityEngine.InputSystem;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;
using Cue = Ashfall.Integration.Playable.Speed.SkyjackRacers.Cue;

namespace Ashfall.Integration.Playable.Speed
{
    // Pedals in your free hand (0.3.0 spec 4.2): fly through one, and either trigger stomps it (0.5.5: no gun needs the other one).
    // Point behind you to use it backward. Also everything pedals do to you.
    public sealed partial class SkyjackRun
    {
        // 0.4.1: what you hold is unmistakable. Its own model stands on your palm, a ring in its color sits around the wrist, and for two
        // seconds a slip says its name and one word: what it does.
        const float SlipSeconds = 2.2f;
        SkyjackPedal held; Transform heldShape, heldRing, heldSlip; float heldAge; bool stompHeld = true;
        int fuzzLeft, fuzzTarget; float fuzzClock; bool fuzzBack;
        float muteUntil = -1; bool waveLoop; float waveBuzz;
        internal int PedalsUsed, PedalsTaken, ScreamersBeaten;
        public string HeldPedal => SkyjackPedals.Name(held);

        void HookPedals()
        {
            racers.HumanName = HumanName; racers.HumanInk = HumanInk;
            racers.PedalTaken += Took; racers.Tricked += Tricked; racers.YourNoteLanded += NoteLanded;
            if (SpeedToybox.Pedals && !plan.Trial && !plan.Twisted("bare_hands")) racers.PedalsBuild(plan.Twisted("rush_hour") ? 2 : 1);
        }
        void UnhookPedals() { racers.PedalTaken -= Took; racers.Tricked -= Tricked; racers.YourNoteLanded -= NoteLanded; }

        Transform OffHand => loop.Rig.PrimaryHand == 0 ? loop.Rig.Right : loop.Rig.Left;

        void Took(SkyjackPedal kind)
        {
            held = kind; heldAge = 0; stompHeld = true; PedalsTaken++;
            SpeedModifierBus.RaiseSfx("pedal_grab", Vector3.zero, .9f);
            Buzz(.6f, .08f);
            Undress();
            SkyjackPedals.Shape(Builder, SkyjackPedals.Colour(kind), kind);
            heldShape = Builder.Bake("Pedal in your hand", Vector3.zero);
            heldShape.localScale = Vector3.zero;
            Builder.Ring(Vector3.zero, Quaternion.identity, .72f, .17f, .30f, SkyjackPedals.Colour(kind), 16);
            heldRing = Builder.Bake("Pedal ring", Vector3.zero); heldRing.localScale = Vector3.zero;
            heldSlip = Slip(SkyjackPedals.Name(kind), SkyjackPedals.Word(kind), SkyjackPedals.Ink(kind));
            FlashLabel(SkyjackPedals.Name(kind) + "   " + SkyjackPedals.Word(kind), 2);
            if (Band != null) { Band.SayNow(SkyjackPedals.Name(kind), SkyjackPedals.Ink(kind), SkyjackPedals.Hint(kind)); chatterAt = Seconds; }
        }

        void Drop()
        {
            held = racers.HeldByYou = SkyjackPedal.None;
            Undress();
        }
        void Undress()
        {
            if (heldShape != null) Destroy(heldShape.gameObject); if (heldRing != null) Destroy(heldRing.gameObject); if (heldSlip != null) Destroy(heldSlip.gameObject);
            heldShape = heldRing = heldSlip = null;
        }

        // A strip of black tape with two words, read from about arm's length.
        Transform Slip(string name, string word, Color ink)
        {
            var slip = new GameObject("Pedal slip").transform; slip.SetParent(transform, false);
            var big = ZineText.Create(slip, "Name", name, ZineFont.Anton, 2.2f, ZineTheme.HandDistance, ink, .30f);
            var small = ZineText.Create(slip, "Word", word, ZineFont.BarlowBold, 1.7f, ZineTheme.HandDistance, ZineTheme.PaperShown, .30f);
            float a = ZineTheme.Deg(2.2f, ZineTheme.HandDistance), b = ZineTheme.Deg(1.7f, ZineTheme.HandDistance), high = a + b + .026f, wide = Mathf.Max(big.GetPreferredValues(name).x, small.GetPreferredValues(word).x) + .026f;
            big.transform.localPosition = new Vector3(0, high * .5f - .009f - a * .5f, -.002f); small.transform.localPosition = new Vector3(0, -high * .5f + .009f + b * .5f, -.002f);
            TornMesh.Attach(slip, "Tape", TornMesh.Get(new Vector2(wide, high), 41, ZineEdge.Tape, ZineTheme.Toner), ZineMaterials.World);
            return slip;
        }

        void PedalsStep(float dt, Vector3 eye, bool flying)
        {
            // Yours: a stomp box in the palm of your free hand.
            var hand = OffHand;
            if (heldShape != null && hand != null)
            {
                heldAge += dt;
                // It stands upright over the hand and shows you its face, so you see the outline you flew through.
                Vector3 look = hand.position - loop.Rig.Head.transform.position; Quaternion face = look.sqrMagnitude > .001f ? Quaternion.LookRotation(look) : hand.rotation;
                heldShape.position = hand.position + hand.forward * .06f + Vector3.up * .115f;
                heldShape.rotation = face * Quaternion.Euler(0, Mathf.Sin(heldAge * 2.2f) * 16, 0);
                float pop = Mathf.Clamp01(heldAge * 5);
                heldRing.SetPositionAndRotation(hand.position - hand.forward * .055f, hand.rotation); heldRing.localScale = Vector3.one * (.075f * pop);
                if (heldSlip != null)
                {
                    heldSlip.SetPositionAndRotation(heldShape.position + Vector3.up * .15f, face); heldSlip.localScale = Vector3.one * Mathf.Clamp01(Mathf.Min(heldAge * 8, (SlipSeconds - heldAge) * 6));
                    if (heldAge > SlipSeconds) { Destroy(heldSlip.gameObject); heldSlip = null; }
                }
                heldShape.localScale = Vector3.one * (.075f * pop * (1 + .35f * Mathf.Exp(-heldAge * 9) * Mathf.Cos(heldAge * 34)));
            }
            var free = loop.Rig.PrimaryHand == 0 ? loop.Rig.RightInput : loop.Rig.LeftInput; var blade = loop.Rig.PrimaryHand == 0 ? loop.Rig.LeftInput : loop.Rig.RightInput;
            var keys = Keyboard.current;
            bool mine = free.Tracked && free.Trigger > .6f, other = blade.Tracked && blade.Trigger > .6f, squeeze = mine || other, key = keys != null && keys.gKey.wasPressedThisFrame;
            if (flying && held != SkyjackPedal.None && heldAge > .15f && (key || squeeze && !stompHeld) && !SpeedPosters.Open)
            {
                Vector3 v = loop.Rig.MotionVelocity;
                bool left = mine == (loop.Rig.PrimaryHand != 0); // the hand that squeezed points
                Vector3 aim = hand != null && (mine ? free : blade).Tracked ? (left ? loop.Rig.LeftAimRotation : loop.Rig.RightAimRotation) * Vector3.forward : loop.Rig.Head.transform.forward;
                UsePedal(v.sqrMagnitude > 9 && Vector3.Dot(aim, v.normalized) < -.25f);
            }
            stompHeld = squeeze;
            if (fuzzLeft > 0 && (fuzzClock -= dt) <= 0) FuzzNote(eye);

            loop.Rig.RaceWings = airborne; // in a race the wings open by themselves
            // Theirs.
            loop.Rig.JetLocked = (Seconds < muteUntil || spin > 0) && phase == Phase.Race && !Complete;
            float wave = flying ? racers.WaveIn : -1;
            if (wave >= 0)
            {
                if (!waveLoop) { waveLoop = true; SpeedModifierBus.RaiseSfx("loop:pedal_screamer_loop", Vector3.zero, .8f); }
                if ((waveBuzz -= dt) <= 0) { waveBuzz = Mathf.Lerp(.07f, .34f, wave / 3); Buzz(Mathf.Lerp(.9f, .25f, wave / 3), .04f); }
            }
            else StopWave();
        }
        void StopWave() { if (!waveLoop) return; waveLoop = false; SpeedModifierBus.RaiseSfx("stop:pedal_screamer_loop", Vector3.zero, 0); }

        /// <summary>Stomps the pedal in your hand (also for tests).</summary>
        public void UsePedal(bool backward)
        {
            if (held == SkyjackPedal.None || phase != Phase.Race || Complete) return;
            int me = racers.LocalWho, target = SkyjackRacers.NoOne;
            var kind = held; ProgressionRuntime.Tally("pedal:" + kind.ToString().ToLowerInvariant());
            Vector3 v = loop.Rig.MotionVelocity, eye = Eye;
            switch (kind)
            {
                case SkyjackPedal.Fuzz:
                    fuzzLeft = 5; fuzzClock = 0; fuzzBack = backward;
                    fuzzTarget = racers.Neighbour(me, backward, 150);
                    if (fuzzTarget == SkyjackRacers.NoOne) { fuzzBack = !backward; fuzzTarget = racers.Neighbour(me, !backward, 110); }
                    if (fuzzTarget == SkyjackRacers.NoOne) fuzzBack = backward;
                    racers.Use(me, kind, fuzzTarget);
                    break;
                case SkyjackPedal.Flanger:
                    racers.Use(me, kind, target);
                    loop.SpeedBoosts?.TriggerBoost(SpeedBoostKind.NitroCanister, v.sqrMagnitude > 9 ? v : loop.Rig.Head.transform.forward, 18, 4, 1, 26, 19, .7f, "FLANGER");
                    break;
                case SkyjackPedal.Reverb: racers.Use(me, kind, target); break;
                case SkyjackPedal.Delay: racers.Use(me, kind, target); break;
                case SkyjackPedal.Mute:
                    target = racers.Neighbour(me, backward, 260);
                    if (target == SkyjackRacers.NoOne) target = racers.Neighbour(me, !backward, 120);
                    if (target == SkyjackRacers.NoOne) { Blocked("NOBODY TO MUTE"); return; }
                    racers.Use(me, kind, target);
                    break;
                case SkyjackPedal.Screamer:
                    target = racers.Leader();
                    if (target == me) target = racers.Neighbour(me, true, 400); // you lead: it screams at whoever is next
                    if (target == SkyjackRacers.NoOne) { Blocked("NOBODY TO SCREAM AT"); return; }
                    racers.Use(me, kind, target);
                    break;
            }
            PedalsUsed++;
            SpeedHeat.Earn(HeatEvent.Boost);
            Buzz(.9f, .1f);
            FlashLabel(SkyjackPedals.Name(kind) + (target != SkyjackRacers.NoOne ? "   " + racers.NameOf(target) : "") + "!", 1.2f);
            Drop();
        }

        void Blocked(string why) { SpeedModifierBus.RaiseSfx("pedal_blocked", Vector3.zero, .8f); FlashLabel(why, 1); }

        void FuzzNote(Vector3 eye)
        {
            fuzzLeft--; fuzzClock = .16f;
            Vector3 v = loop.Rig.MotionVelocity, way = v.sqrMagnitude > 9 ? v.normalized : T.Forward(Progress);
            if (fuzzBack) way = -way;
            Vector3 side = Quaternion.AngleAxis((2 - fuzzLeft) * 12, Vector3.up) * way;
            Vector3 at = eye + way * 2.2f - Vector3.up * .4f + Vector3.Cross(Vector3.up, way) * ((2 - fuzzLeft) * .7f);
            if (!racers.FireYours(at, side, fuzzTarget)) return;
            SpeedModifierBus.RaiseSfx("pedal_fuzz_shot", Vector3.zero, .8f);
            if (net != null && fuzzTarget < 0 && fuzzTarget != SkyjackRacers.NoOne)
                NetSend(SkyjackNetEventKind.Fire, net.OwnSlot, racers.SlotOf(fuzzTarget), ++shotSeq, at, side, 10);
        }

        // One of your homing or batted notes reached a rival.
        void NoteLanded(SkyjackRacers.Racer r)
        {
            SpeedHeat.Earn(HeatEvent.RivalHit);
            if (net != null && !net.IsHost)
            {
                ClaimsSent++;
                NetSend(SkyjackNetEventKind.Hit, net.OwnSlot, r.Slot, ++shotSeq, r.Position, Vector3.zero, .35f);
                racers.BurstAt(r.Position, r.Forward * r.Speed);
                return;
            }
            racers.ApplyHit(r, racers.LocalHuman);
            if (net != null) NetSend(SkyjackNetEventKind.Hit, net.OwnSlot, r.Slot, ++shotSeq, r.Position, Vector3.up, .35f);
            OnCue(r, Cue.HitByYou);
        }

        // Something another racer did, to you or near you.
        void Tricked(int who, Cue cue)
        {
            if (phase != Phase.Race || Complete) return;
            var r = who >= 0 && who < racers.All.Count ? racers.All[who] : null;
            string name = racers.NameOf(who); Color ink = racers.InkOf(who);
            Vector3 v = loop.Rig.MotionVelocity;
            void Tell(string line) { if (Band != null) { Band.SayNow(name, ink, line); chatterAt = Seconds; } }
            switch (cue)
            {
                case Cue.Incoming: // another player's homing note
                    if (music.Warning()) score.Warn();
                    FlashLabel("INCOMING!", 1.6f);
                    break;
                case Cue.HitYou:
                    if (!Hurt(.4f)) break;
                    HitsTaken++; if (r == null) HumanHitsTaken++;
                    racers.ShieldPlayer(2.5f);
                    racers.BurstAt(Eye + loop.Rig.Head.transform.forward * 2.5f, v * .6f);
                    music.Play(SkyjackVoice.Sour, 60, .7f); music.Play(SkyjackVoice.Crash, 60, .45f);
                    slowUntil = Seconds + 1.5f;
                    FlashLabel("HIT BY " + name, 1.6f);
                    if (net != null && r == null) { AcceptsSent++; NetSend(SkyjackNetEventKind.Hit, racers.SlotOf(who), net.OwnSlot, racers.LastNoteId, Eye, Vector3.up, .4f); }
                    break;
                case Cue.Dodged:
                    Dodges++; ShotsDodged++;
                    Kick(v, DodgeBoost); SpeedHeat.Earn(HeatEvent.Dodge);
                    FlashLabel("DODGE!", 1);
                    break;
                case Cue.Deflected: Batted(name); break;
                case Cue.Fuzz: Tell(r != null ? LineOr(r, cue, "Three notes, coming your way.") : "FUZZ! Homing notes in the air."); break;
                case Cue.Flange: if (r != null) Chat(r, cue, false); break;
                case Cue.Warped:
                    FlashLabel(name + " WARPS!", 1.6f);
                    if (r != null) Chat(r, cue, true); else Tell("WARP! Get off the line.");
                    break;
                case Cue.Echo: Tell(r != null ? LineOr(r, cue, "Which one is me?") : "DELAY! Only one of them is real."); break;
                case Cue.EchoPopped: FlashLabel("ECHO!", .9f); break;
                case Cue.Tempo:
                    SpeedModifierBus.RaiseSfx("sting_conductor", Vector3.zero, .8f);
                    FlashLabel("TEMPO UP!", 1.6f);
                    if (r != null) Chat(r, cue, true);
                    break;
                case Cue.Shoved:
                    Kick(racers.LastBumpPush, 10);
                    Hurt(.12f);
                    Buzz(1, .15f);
                    SpeedModifierBus.RaiseSfx("pedal_hit", Vector3.zero, .9f);
                    FlashLabel("SHOVED BY " + name, 1.4f);
                    break;
                case Cue.MutedYou:
                    muteUntil = Seconds + SkyjackRacers.MuteSeconds;
                    SpeedHeat.Muffle(SkyjackRacers.MuteSeconds);
                    Buzz(.7f, .3f);
                    FlashLabel("MUTED BY " + name, 2);
                    Tell(r != null ? LineOr(r, cue, "Shh.") : "Shh. No jet for two seconds.");
                    break;
                case Cue.Screamer:
                    if (music.Warning()) score.Warn();
                    FlashLabel("SCREAMER!", 2);
                    Tell("SCREAMER on your tail! " + (SpeedHeat.Meter.Ready ? "WARP" : held == SkyjackPedal.Reverb ? "Stomp REVERB" : "Swing your blade") + " as it lands.");
                    break;
                case Cue.ScreamerHitYou:
                    StopWave();
                    if (!Hurt(.5f)) break;
                    HitsTaken++;
                    racers.ShieldPlayer(2.5f);
                    racers.BurstAt(Eye + loop.Rig.Head.transform.forward * 2.5f, v * .6f);
                    SpeedModifierBus.RaiseSfx("pedal_hit", Vector3.zero, 1);
                    music.Play(SkyjackVoice.Crash, 60, .6f);
                    Buzz(1, .3f);
                    FlashLabel("SCREAMED AT BY " + name, 1.8f);
                    break;
                case Cue.ScreamerBeaten:
                    StopWave();
                    ScreamersBeaten++; Parries++;
                    SpeedHeat.Earn(HeatEvent.Parry);
                    Kick(v, 8);
                    SpeedModifierBus.RaiseSfx("warp_deflect", Vector3.zero, 1);
                    SpeedHeat.Active?.Shock(transform.position + Eye + v.normalized * 3, v.normalized, SkyjackPedals.Ink(SkyjackPedal.Screamer), 7);
                    Buzz(1, .15f);
                    FlashLabel("SCREAMER BEATEN!", 1.8f);
                    break;
            }
        }

        // The run is over: hands, jet, loops and ride speed go back to normal.
        void TricksEnd()
        {
            StopWave();
            loop.Rig.JetLocked = loop.Rig.RaceWings = false; if (loop.Gliders != null) loop.Gliders.LocalSpin = 0;
            SpeedBoostSystem.RideThrust = SpeedBoostSystem.RideTop = 0;
            if (racers != null) UnhookPedals();
        }
    }
}
#endif
