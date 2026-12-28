#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using Racer = Ashfall.Integration.Playable.Speed.SkyjackRacers.Racer;
using Cue = Ashfall.Integration.Playable.Speed.SkyjackRacers.Cue;
using Persona = Ashfall.Integration.Playable.Speed.SkyjackRacers.Persona;

namespace Ashfall.Integration.Playable.Speed
{
    // ENCORE player-side rival rules: what each rival event does to your speed, what you hear, what the HUD says.
    public sealed partial class SkyjackRun
    {
        const float HitBoost = 8, DodgeBoost = 3, ParryBoost = 4, DraftAccel = 6, DraftTopSpeed = 64;

        // Race-feel counters (smoke test and tuning).
        internal int Dodges, Parries, Bumps, MinesTaken, Slingshots, RivalGolds, Taunts, HazardHits;
        float hazardImmune;
        internal float DraftSeconds, PackSeconds, AloneSeconds;
        public int Overtakes => racers.Overtakes;
        public int DodgeCount => Dodges;
        public int ParryCount => Parries;
        public int BumpCount => Bumps;
        public int MinesTakenCount => MinesTaken;
        public float DraftTime => DraftSeconds;
        public float PackTime => PackSeconds;
        public float AloneTime => AloneSeconds;
        public float RivalPace => racers.PlayerPace;
        public int LiveMines => racers.LiveMines;
        public string FeelSummary =>
            "overtakes=" + Overtakes + " shotsAtYou=" + racers.ShotsAtPlayer + " mines=" + racers.MinesDropped + " dodges=" + Dodges + " parries=" + Parries + " bumps=" + Bumps + " minesTaken=" + MinesTaken +
            " slingshots=" + Slingshots + " rivalGolds=" + RivalGolds + " taunts=" + Taunts + " draft=" + DraftSeconds.ToString("0.0") + "s" +
            " pack(<40m)=" + PackSeconds.ToString("0") + "s alone(>150m)=" + AloneSeconds.ToString("0") + "s pace=" + racers.PlayerPace.ToString("0.0") +
            " par=" + racers.Par.ToString("0.0") + " hazardHits=" + HazardHits + " rivalBonks=" + racers.RivalBonks + " whooshes=" + racers.Whooshes + " threatSeconds=" + ThreatSeconds.ToString("0.0") +
            " hitsTaken=" + HitsTaken + " rivalHits=" + RivalHits + " wires=" + WiresHit + "/" + WiresCut + "/" + WiresTripped + " meanLead=" + (leadSum / Mathf.Max(1, leadTime)).ToString("0") + "m mostLead=" + leadMost.ToString("0") + "m endLead=" + endLead.ToString("0") + "m form=" + RaceForm.Value.ToString("0.000");
        internal float ThreatSeconds; float leadSum, leadTime, leadMost = float.MinValue;
        readonly int[] siteHits = new int[64];
        // Per hazard site: name, s, your hits, rival hits (smoke test).
        public string HazardSiteSummary
        {
            get
            {
                var sb = new System.Text.StringBuilder();
                for (int i = 0; i < world.Hazards.Count && i < siteHits.Length; i++)
                    sb.Append(world.Hazards[i].Name).Append('@').Append(world.Hazards[i].S.ToString("0")).Append(" you=").Append(siteHits[i]).Append(" rivals=").Append(racers.SiteBonks[i]).Append(i + 1 < world.Hazards.Count ? " | " : "");
                return sb.ToString();
            }
        }

        float chatterAt = -99, labelUntil = -1, drafting;
        string flashLabel = "";
        readonly Dictionary<Racer, float> spokeAt = new Dictionary<Racer, float>();

#if UNITY_EDITOR
        internal float TestWound(float damage, int bullets, out Vector3 at, out Vector3 way)
        {
            Racer best = null; foreach (var r in racers.All) if (r.Finish < 0 && (best == null || Mathf.Abs(r.Progress - Progress) < Mathf.Abs(best.Progress - Progress))) best = r;
            for (int i = 0; i < bullets; i++) { best.WoundAt = -9; if (racers.Wounded(best, damage)) break; }
            racers.Step(1f / 72, Seconds, Progress, Eye, loop.Rig.MotionVelocity, true, Eye);
            at = At(best); way = best.Forward; return SkyjackRacers.BarLeft(best);
        }
#endif
        void HookRivals()
        {
            racers.World = world;
            racers.Cued += OnCue;
            racers.HatOpen = () => world.HatOpen;
            var spots = new List<(float, Vector3, bool)>();
            foreach (var g in world.Golds) spots.Add((g.S, g.Centre, g.HiHat));
            racers.SetGolds(spots);
            HookPedals();
        }

        void UnhookRivals() { racers.Cued -= OnCue; }

        Vector3 At(Racer r) => transform.position + r.Position;

        void Kick(Vector3 direction, float delta)
        {
            if (airborne && phase == Phase.Race && direction.sqrMagnitude > 1e-4f) SpeedModifierBus.RaiseVelocityImpulse(direction.normalized, delta);
        }

        void OnCue(Racer r, Cue cue)
        {
            if (phase != Phase.Race || Complete) return;
            Vector3 v = loop.Rig.MotionVelocity;
            switch (cue)
            {
                case Cue.RammedByYou: Rammed(r); Chat(r, Cue.HitByYou, false); break;
                case Cue.Deflected: Batted(r.Name); break;
                case Cue.WarpedYou: RammedBy(r.Name, racers.LastBumpPush, 12); Chat(r, cue, true); break;
                case Cue.Chipped:
                    music.Play(SkyjackVoice.Zap, 72, .22f);
                    break;
                case Cue.HitByYou:
                    RivalHits++;
                    SpeedHeat.Earn(HeatEvent.RivalHit);
                    if (boostCooldown <= 0 && v.sqrMagnitude > 25) { Kick(v, HitBoost); boostCooldown = .6f; }
                    music.Play(SkyjackVoice.Zap, 60, .45f);
                    if (Random.value < .6f) Chat(r, cue, false);
                    break;
                case Cue.HitYou:
                case Cue.MineHitYou:
                    // A real hit: 30% of your speed (25% for a mine), crimson notes in your face, a sour chord. (40 and 35 until
                    // 0.3.0, when hardly anybody was ever near enough to fire.)
                    if (!Hurt(cue == Cue.MineHitYou ? .25f : .3f)) break;
                    HitsTaken++; racers.Mercy = Mathf.Clamp01((HitsTaken - 2 * ShotsDodged - RivalHits - 4) / 12f);
                    if (cue == Cue.MineHitYou) MinesTaken++;
                    racers.ShieldPlayer(2.5f);
                    racers.BurstAt(Eye + loop.Rig.Head.transform.forward * 2.5f, v * .6f);
                    music.Play(SkyjackVoice.Sour, 60, .7f);
                    music.Play(SkyjackVoice.Crash, 60, .45f);
                    racers.PlayRiff(r, 2);
                    FlashLabel("HIT BY " + r.Name, 1.6f);
                    Chat(r, cue, true);
                    break;
                case Cue.Incoming:
                    if (music.Warning()) score.Warn();
                    FlashLabel("INCOMING!", 1.6f);
                    // Say who and what to do, on the radio card, over any banter.
                    if (Band != null) { Band.SayNow(r.Name, r.Ink, Pick("Incoming! Turn hard or swing at it.", "Sour note coming at you! Jink!", "Incoming! Bat it back or dodge it.")); chatterAt = Seconds; }
                    break;
                case Cue.Bonked:
                    if ((r.Position - Eye).sqrMagnitude < 160 * 160) Chat(r, cue, false);
                    break;
                case Cue.Dodged:
                    Dodges++; ShotsDodged++;
                    SpeedHeat.Earn(HeatEvent.Dodge);
                    Kick(v, DodgeBoost);
                    for (int k = 0; k < 3; k++) music.Play(SkyjackVoice.Harp, SkyjackMusic.Penta(8 + k * 2), .3f, k * .05f);
                    FlashLabel("DODGE!", 1);
                    break;
                case Cue.Popped:
                    Parries++;
                    SpeedHeat.Earn(HeatEvent.Parry);
                    Kick(v, ParryBoost);
                    music.Play(SkyjackVoice.Bell, 81, .3f);
                    FlashLabel("PARRY!", 1);
                    break;
                case Cue.Bump:
                    Bumps++;
                    Kick(racers.LastBumpPush, 5);
                    music.PlayAt(SkyjackVoice.Kick, 60, .8f, At(r));
                    music.PlayAt(SkyjackVoice.Snare, 60, .5f, At(r));
                    Chat(r, cue, false);
                    break;
                case Cue.Overtook:
                    if (Random.value < .65f) racers.PlayRiff(r);
                    Chat(r, cue, false);
                    break;
                case Cue.Passed:
                    if (Random.value < .45f) Chat(r, cue, false);
                    break;
                case Cue.Slingshot:
                    Slingshots++;
                    racers.PlayRiff(r);
                    Chat(r, cue, false);
                    break;
                case Cue.Gold:
                    RivalGolds++;
                    foreach (int m in new[] { 69, 76 }) music.PlayAt(SkyjackVoice.Bell, m, .5f, At(r));
                    if ((r.Position - Eye).sqrMagnitude < 150 * 150) Chat(r, cue, false);
                    break;
                case Cue.Clang:
                    music.PlayAt(SkyjackVoice.Hat, 60, .9f, At(r));
                    if ((r.Position - Eye).sqrMagnitude < 150 * 150) Chat(r, cue, false);
                    break;
                case Cue.Jinked:
                    Chat(r, cue, false);
                    break;
            }
        }

        // Slipstream push, pack bookkeeping and the draft cue. Runs every race frame while you fly.
        void RivalFeel(float dt)
        {
            Vector3 v = loop.Rig.MotionVelocity;
            float draft = racers.PlayerDraft;
            if (draft > .05f && v.magnitude < DraftTopSpeed) Kick(v, DraftAccel * draft * SpeedGliders.Current.Pull * dt);
            if (draft > .3f)
            {
                DraftSeconds += dt;
                if (drafting <= 0)
                {
                    music.Play(SkyjackVoice.Harp, SkyjackMusic.Penta(6), .22f);
                    music.Play(SkyjackVoice.Harp, SkyjackMusic.Penta(9), .22f, .08f);
                }
                drafting = .6f;
            }
            else drafting -= dt;
            float nearest = float.MaxValue, first = float.MinValue;
            foreach (var r in racers.All) if (r.Finish < 0) { nearest = Mathf.Min(nearest, Mathf.Abs(r.Progress - Progress)); first = Mathf.Max(first, r.Progress); }
            if (first > float.MinValue) { float lead = Progress - first; leadSum += lead * dt; leadTime += dt; leadMost = Mathf.Max(leadMost, lead); }
            for (int k = 0; k < remoteCount; k++) if (RemoteRacing(k)) nearest = Mathf.Min(nearest, Mathf.Abs(remotes[k].Progress - Progress));
            if (nearest < 40) PackSeconds += dt;
            else if (nearest > 150) AloneSeconds += dt;
        }

        // Moving hazards: most of your momentum goes into the obstacle, and a small bounce carries you clear.
        void PlayerHazards(Vector3 eye, float dt)
        {
            hazardImmune -= dt;
            if (racers.ThreatShowing) ThreatSeconds += dt;
            if (phase != Phase.Race || world.Hazards.Count == 0) return;
            if (SpeedHeat.Warping) { WarpSmash(eye); return; }
            if (hazardImmune > 0) return;
            Vector3 chest = Vector3.up * .55f;
            if (!world.HazardSweep(last - chest, eye - chest, .65f, world.Clock, out Vector3 push, out int index)) return;
            hazardImmune = 1; bonkAt = Seconds;
            HazardHits++;
            SpeedHeat.TakeHit(); Lift();
            if (index < siteHits.Length) siteHits[index]++;
            Vector3 v = loop.Rig.MotionVelocity;
            if (v.sqrMagnitude > 1) SpeedModifierBus.RaiseVelocityImpulse(-v, v.magnitude * Mathf.Clamp01(.7f * (1 - SpeedGliders.Current.HitKeep) / .4f));
            if (push.sqrMagnitude > .01f) SpeedModifierBus.RaiseVelocityImpulse(push, 5);
            world.HazardStruck(index, eye, true);
            NetSelf(SkyjackNetEventKind.Bonk, index);
            racers.BurstAt(eye + loop.Rig.Head.transform.forward * 2.5f, push * 4);
            music.Play(SkyjackVoice.Crash, 60, .6f);
            music.Play(SkyjackVoice.Sour, 48, .5f);
            string name = world.Hazards[index].Name;
            FlashLabel("BONK!", 1.4f);
            if (Band != null) { Band.SayNow("BONK", Color.red, "You hit the " + (string.IsNullOrEmpty(name) ? "obstacle" : name.ToLowerInvariant()) + ". Fly its gap on the beat."); chatterAt = Seconds; }
        }

        void FlashLabel(string text, float seconds) { flashLabel = text; labelUntil = Seconds + seconds; nextClock = 0; }

        // The small label over the place: a live callout, your slipstream, or the rival you are chasing.
        string RaceLabel()
        {
            if (Complete || phase != Phase.Race) return plan.Course.Title;
            if (racers.WaveIn >= 0) return "SCREAMER IN " + racers.WaveIn.ToString("0.0");
            if (Seconds < labelUntil) return flashLabel;
            if (SpeedHeat.Warping) return "WARP";
            if (rideOwner >= 0) return GrooveLabel;
            if (drafting > 0) return "SLIPSTREAM";
            // Rivals and (online) the other humans still racing.
            string aheadName = null; float aheadGap = float.MaxValue, behindGap = float.MinValue;
            bool anyBehind = false;
            for (int n = 0; n < racers.All.Count + remoteCount; n++)
            {
                float p; string name;
                if (n < racers.All.Count) { var r = racers.All[n]; if (r.Finish >= 0) continue; p = r.Progress; name = r.Name; }
                else { int k = n - racers.All.Count; if (!RemoteRacing(k)) continue; p = remotes[k].Progress; name = remotes[k].Name; }
                float gap = p - Progress;
                if (gap > 0 && gap < aheadGap) { aheadGap = gap; aheadName = name; }
                if (gap <= 0 && gap > behindGap) { behindGap = gap; anyBehind = true; }
            }
            if (aheadName != null) return aheadName + " " + Mathf.CeilToInt(aheadGap) + " M";
            if (anyBehind) return "LEAD " + Mathf.FloorToInt(-behindGap) + " M";
            return plan.Course.Title;
        }

        // Rival chatter on the radio card: hits always speak; banter waits its turn so the card stays readable.
        void Chat(Racer r, Cue cue, bool priority)
        {
            if (Band == null || !MaySpeak(r, priority)) return;
            Card(r, Voiced(r, cue) ?? Line(r, cue));
        }

        void Say(Racer r, string line, bool priority) { if (Band != null && MaySpeak(r, priority)) Card(r, line); }

        // Hits on you always explain themselves (after a short beat); banter needs 4 s of quiet and 9 s per rival.
        bool MaySpeak(Racer r, bool priority)
        {
            if (Seconds - chatterAt < (priority ? 1.5f : 4)) return false;
            return priority || !spokeAt.TryGetValue(r, out float last) || Seconds - last >= 9;
        }

        void Card(Racer r, string line)
        {
            if (line == null) return;
            chatterAt = Seconds; spokeAt[r] = Seconds; Taunts++;
            Band.SayNow(r.Name, r.Ink, line);
        }

        /// <summary>One of this rival's own lines for the moment, or a plain one when it has none.</summary>
        static string LineOr(Racer r, Cue cue, string plain) => Line(r, cue) ?? plain;

        static string Pick(params string[] lines) => lines[Random.Range(0, lines.Length)];

        // Every rival line, per persona, in a fixed order so the host can name one by index (the Chat event).
        // Grudge: 1 only while the rival holds a grudge, 0 only while it does not, -1 either way.
        static readonly (Cue cue, sbyte grudge, string text)[][] Lines =
        {
            new (Cue, sbyte, string)[] // Ace
            {
                (Cue.Overtook, -1, "Keep up, soloist."), (Cue.Overtook, -1, "Tempo, darling."), (Cue.Overtook, -1, "First chair is mine."),
                (Cue.Passed, -1, "Enjoy the view."), (Cue.Passed, -1, "Don't get comfortable."),
                (Cue.HitYou, -1, "Perfect pitch."), (Cue.HitYou, -1, "Right on the beat."),
                (Cue.MineHitYou, -1, "Mind the rest."),
                (Cue.HitByYou, -1, "How rude."), (Cue.HitByYou, -1, "That was flat."),
                (Cue.Gold, -1, "Gold, as usual."), (Cue.Clang, -1, "Ugh. Off the beat."), (Cue.Bonked, -1, "Who tuned THAT?"),
                (Cue.Warped, -1, "Watch how it's done."), (Cue.WarpedYou, -1, "Do move over."), (Cue.Fuzz, -1, "Three notes. In tune."), (Cue.Echo, -1, "A trio, all me."),
                (Cue.MutedYou, -1, "A little silence, please."), (Cue.Screamer, -1, "Mind the high note."), (Cue.Flange, -1, "Presto."),
            },
            new (Cue, sbyte, string)[] // Bruiser
            {
                (Cue.Overtook, -1, "Make room!"), (Cue.Overtook, -1, "Low end coming through!"),
                (Cue.Passed, -1, "Hey! Watch it!"),
                (Cue.HitYou, -1, "Feel that bass?"), (Cue.HitYou, -1, "BOOM."),
                (Cue.MineHitYou, -1, "Drop the beat!"),
                (Cue.HitByYou, -1, "Oh, it's ON."), (Cue.HitByYou, -1, "You'll regret that."),
                (Cue.Bump, -1, "Outta my lane!"), (Cue.Bump, -1, "Bump and grind!"),
                (Cue.Gold, -1, "Mine now!"), (Cue.Clang, -1, "Ow! My hat!"),
                (Cue.Bonked, -1, "Didn't even feel it!"), (Cue.Bonked, -1, "Ow. Okay. Ow."),
                (Cue.Warped, -1, "FULL VOLUME!"), (Cue.WarpedYou, -1, "Coming THROUGH!"), (Cue.Fuzz, -1, "Fuzz! Fuzz! FUZZ!"), (Cue.Flange, -1, "Wheeeee!"),
                (Cue.MutedYou, -1, "Too loud, little one."), (Cue.Screamer, -1, "RAAAAH!"), (Cue.Shoved, -1, "Boom! Personal space!"),
            },
            new (Cue, sbyte, string)[] // Trickster
            {
                (Cue.Overtook, -1, "Too slow, too slow!"), (Cue.Overtook, -1, "Catch me if you can!"),
                (Cue.Passed, -1, "I let you pass."),
                (Cue.HitYou, -1, "Ha! Off-key!"), (Cue.MineHitYou, -1, "Surprise!"), (Cue.HitByYou, -1, "Lucky shot!"),
                (Cue.Jinked, -1, "Missed me!"), (Cue.Jinked, -1, "Nope!"), (Cue.Jinked, -1, "Too slow!"),
                (Cue.Bump, -1, "Hands off the sax!"), (Cue.Gold, -1, "Shortcut!"), (Cue.Clang, -1, "Worth a try!"), (Cue.Bonked, -1, "That one moved!"),
                (Cue.Warped, -1, "Bye!"), (Cue.WarpedYou, -1, "Tag! You're it!"), (Cue.Fuzz, -1, "These ones follow you!"), (Cue.Echo, -1, "Pick a sax, any sax!"),
                (Cue.MutedYou, -1, "Can't hear you!"), (Cue.Screamer, -1, "Look behind you!"), (Cue.Flange, -1, "Zoom!"),
            },
            new (Cue, sbyte, string)[] // Grudge
            {
                (Cue.Overtook, 1, "Payback!"), (Cue.Overtook, 0, "Slide on by."),
                (Cue.Passed, -1, "Not for long."),
                (Cue.HitYou, 1, "We're even."), (Cue.HitYou, 0, "Told you."),
                (Cue.MineHitYou, -1, "Remember me?"),
                (Cue.HitByYou, -1, "I won't forget that."), (Cue.HitByYou, -1, "Now it's personal."),
                (Cue.Bump, -1, "Back off."), (Cue.Gold, -1, "Brass gets the gold."), (Cue.Bonked, -1, "Not a word."),
                (Cue.Warped, -1, "Found you."), (Cue.WarpedYou, -1, "That was for last time."), (Cue.Fuzz, 1, "I saved these for you."), (Cue.Fuzz, 0, "Here. Catch."),
                (Cue.MutedYou, -1, "Quiet now."), (Cue.Screamer, -1, "This one has your name on it."),
            },
            new (Cue, sbyte, string)[] // Drafter
            {
                (Cue.Overtook, -1, "Squeak squeak!"),
                (Cue.Slingshot, -1, "Thanks for the tow!"), (Cue.Slingshot, -1, "Slipstreamed ya!"),
                (Cue.Passed, -1, "I'll just tuck in here."),
                (Cue.HitYou, -1, "Reed it and weep."), (Cue.MineHitYou, -1, "Oops, was that yours?"), (Cue.HitByYou, -1, "Hey, I was drafting!"),
                (Cue.Gold, -1, "Ooh, shiny."), (Cue.Bonked, -1, "Squeak! My reed!"),
                (Cue.Warped, -1, "My turn to lead!"), (Cue.WarpedYou, -1, "'Scuse me!"), (Cue.Fuzz, -1, "Three little friends for you!"), (Cue.Echo, -1, "Draft one of these!"),
                (Cue.MutedYou, -1, "Shh, I'm drafting."), (Cue.Screamer, -1, "Squeeeeak!"),
            },
            new (Cue, sbyte, string)[] // Conductor
            {
                (Cue.Overtook, -1, "You are behind the beat."), (Cue.Overtook, -1, "From the top. Without you."), (Cue.Passed, -1, "Rubato. How brave."),
                (Cue.HitYou, -1, "Wrong note. Yours."), (Cue.MineHitYou, -1, "A rest. Observe it."), (Cue.HitByYou, -1, "You struck the CONDUCTOR?"), (Cue.HitByYou, -1, "Noted."),
                (Cue.Bump, -1, "Do not touch the podium."), (Cue.Gold, -1, "Naturally."), (Cue.Bonked, -1, "Who placed that there?"),
                (Cue.Tempo, -1, "Faster! All of you!"), (Cue.Tempo, -1, "Presto. Presto!"), (Cue.Tempo, -1, "Tempo!"),
                (Cue.Warped, -1, "Crescendo!"), (Cue.WarpedYou, -1, "Exit, stage left."), (Cue.Fuzz, -1, "Strings. Attack."), (Cue.Echo, -1, "Da capo."), (Cue.MutedYou, -1, "Silence."), (Cue.Screamer, -1, "Fortissimo!"),
            },
            new (Cue, sbyte, string)[] // Feedback
            {
                (Cue.Overtook, -1, "LOUDER THAN YOU!"), (Cue.Overtook, -1, "Can you hear me NOW?"), (Cue.Passed, -1, "I'll just turn up."),
                (Cue.HitYou, -1, "Feel that in your teeth?"), (Cue.MineHitYou, -1, "Mind the monitors!"), (Cue.HitByYou, -1, "Ha! Do it again!"), (Cue.HitByYou, -1, "You blew a tube!"),
                (Cue.Bump, -1, "Get off my stack!"), (Cue.Shoved, -1, "WALL! OF! SOUND!"), (Cue.Gold, -1, "This one goes to gold!"), (Cue.Bonked, -1, "Ground loop!"),
                (Cue.Warped, -1, "ELEVEN!"), (Cue.WarpedYou, -1, "TURN! IT! UP!"), (Cue.Fuzz, -1, "FUZZ! MY FAVORITE!"), (Cue.Echo, -1, "echo... Echo... ECHO!"), (Cue.MutedYou, -1, "Your turn to be quiet!"), (Cue.Screamer, -1, "EEEEEEEE!"),
            },
            new (Cue, sbyte, string)[] // Frontman (ENCORE)
            {
                (Cue.Overtook, -1, "They came to see me."), (Cue.Overtook, -1, "Thank you, goodnight."), (Cue.Passed, -1, "Enjoy your solo."), (Cue.Passed, -1, "Careful. It's cold up there."),
                (Cue.HitYou, -1, "This one's for you."), (Cue.MineHitYou, -1, "Roses. With thorns."), (Cue.HitByYou, -1, "Not the jacket!"), (Cue.HitByYou, -1, "They'll love that in the papers."),
                (Cue.Bump, -1, "No autographs."), (Cue.Gold, -1, "Another gold record."), (Cue.Bonked, -1, "Lights! Who does the lights?"),
                (Cue.Warped, -1, "ONE MORE SONG!"), (Cue.WarpedYou, -1, "Stage dive!"), (Cue.Fuzz, -1, "Sing along!"), (Cue.Echo, -1, "You want more of me?"), (Cue.MutedYou, -1, "Hush. I'm singing."), (Cue.Screamer, -1, "Hold that note!"),
            },
        };

        static bool LineFits((Cue cue, sbyte grudge, string text) l, Racer r, Cue cue) =>
            l.cue == cue && (l.grudge < 0 || (l.grudge == 1) == (r.Grudge > 0));

        // A random fitting line for this rival and cue, as an index into its persona's lines, or -1.
        internal static int LineIndex(Racer r, Cue cue)
        {
            var table = Lines[(int)r.Persona];
            int fits = 0;
            for (int i = 0; i < table.Length; i++) if (LineFits(table[i], r, cue)) fits++;
            if (fits == 0) return -1;
            int pick = Random.Range(0, fits);
            for (int i = 0; i < table.Length; i++) if (LineFits(table[i], r, cue) && pick-- == 0) return i;
            return -1;
        }

        static string LineText(Racer r, int index)
        {
            var table = Lines[(int)r.Persona];
            return index >= 0 && index < table.Length ? table[index].text : null;
        }

        static string Line(Racer r, Cue cue) => LineText(r, LineIndex(r, cue));
    }
}
#endif
