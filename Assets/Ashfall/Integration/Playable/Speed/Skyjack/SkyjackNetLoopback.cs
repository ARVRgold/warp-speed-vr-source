#if UNITY_6000_0_OR_NEWER && UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.Text;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;
using Kind = Ashfall.Integration.Playable.Speed.SkyjackNetEventKind;

namespace Ashfall.Integration.Playable.Speed
{
    // Editor-only ISkyjackNet for the ENCORE online smoke: you are the host (slot 0) of a room with scripted remote
    // pilots. Each pilot flies the line at its own pace, publishes its state at 10 Hz (read back with 50 ms of age),
    // shoots the nearest racer ahead now and then (a claim), judges the rivals' notes fired at it (about half land),
    // accepts or shrugs off your hits, and finishes after three laps. The race closes like the room does: when every
    // human has finished or left, or 45 s after the first human finish.
    internal sealed class SkyjackNetLoopback : ISkyjackNet
    {
        sealed class Pilot
        {
            public byte Slot; public string Name; public float Pace, Progress, Lat, Speed, Shield, NextShot, Finish = -1, Phase;
            public bool Gone; public double DepartAt = double.MaxValue;
            public SkyjackNetRacerState Shown; public bool HasShown; public float PublishClock;
        }

        struct Pending { public double At; public byte Bot, Target; public ushort Id; }

        readonly List<SkyjackNetSlot> roster = new List<SkyjackNetSlot>();
        readonly List<Pilot> pilots = new List<Pilot>();
        readonly Queue<SkyjackNetEvent> inbox = new Queue<SkyjackNetEvent>();
        readonly List<Pending> pending = new List<Pending>();
        readonly SkyjackNetRacerState[] bots = new SkyjackNetRacerState[16];
        readonly System.Random rng = new System.Random(2027);
        int botCount;
        SkyjackNetRacerState own; bool ownSeen;
        double time = -8, firstHumanFinish = double.NaN;
        float ownFinish = -1;
        ushort seq;

        // Counters for the smoke.
        internal readonly int[] FiresAt = new int[16], SentByKind = new int[16], ReceivedByKind = new int[16];
        internal int PilotHitsByRivals, PilotClaims, PilotClaimsAccepted, HostClaimsOnPilots, HostHitsOnPilots, BumpsOnPilots, ChatsToPilots, BotFinishes;
        internal readonly List<string> Reported = new List<string>();
        internal readonly List<(byte slot, float seconds)> Finishes = new List<(byte, float)>();

        internal SkyjackNetLoopback(int remotes, double departSecondAt)
        {
            roster.Add(new SkyjackNetSlot { Slot = 0, Human = true, Actor = "local", Name = "YOU", Look = 0 });
            string[] names = { "ROOK", "MOTH", "WREN", "KITE" };
            float[] paces = { 41, 42, 43, 40 };
            for (int i = 0; i < remotes && i < names.Length; i++)
            {
                byte slot = (byte)(i + 1);
                roster.Add(new SkyjackNetSlot { Slot = slot, Human = true, Actor = "pilot" + slot, Name = names[i], Look = slot });
                pilots.Add(new Pilot
                {
                    Slot = slot, Name = names[i], Pace = paces[i], Progress = -64 - (slot / 2) * 16, Lat = slot % 2 == 0 ? -11 : 11,
                    NextShot = 6 + i, Phase = i * 1.7f, DepartAt = i == 1 ? departSecondAt : double.MaxValue,
                });
            }
            string[] personas = { "TREBLE", "BASS", "ALTO", "TENOR", "REED" };
            int humans = roster.Count;
            for (int b = 0; b < Mathf.Max(0, 6 - humans); b++)
                roster.Add(new SkyjackNetSlot { Slot = (byte)(humans + b), Human = false, Name = personas[b], Look = b });
        }

        public bool IsHost => true;
        public byte OwnSlot => 0;
        public IReadOnlyList<SkyjackNetSlot> Roster => roster;
        public int Seed => 2027;
        public double RaceTime => time;
        public bool Ended { get; private set; }

        public void PublishOwn(in SkyjackNetRacerState state)
        {
            own = state; ownSeen = true;
            if ((state.Flags & SkyjackNetFlags.Finished) != 0 && ownFinish < 0) HumanFinished(0, state.Finish);
        }

        public void PublishBots(SkyjackNetRacerState[] states, int count)
        {
            botCount = Mathf.Min(count, bots.Length);
            Array.Copy(states, bots, botCount);
        }

        public bool TryReadRacer(byte slot, out SkyjackNetRacerState state, out double age)
        {
            foreach (var p in pilots)
                if (p.Slot == slot && p.HasShown && !p.Gone) { state = p.Shown; age = time - p.Shown.Time + .05; return true; }
            state = default; age = 0;
            return false;
        }

        public bool Departed(byte slot)
        {
            foreach (var p in pilots) if (p.Slot == slot) return p.Gone;
            return false;
        }

        public bool TryReceive(out SkyjackNetEvent e)
        {
            if (inbox.Count > 0) { e = inbox.Dequeue(); ReceivedByKind[(int)e.Kind]++; return true; }
            e = default;
            return false;
        }

        public void ReportResult(byte slot, float finishSeconds) { Reported.Add(slot + "=" + finishSeconds.ToString("0.0")); }

        Pilot PilotBySlot(byte slot) { foreach (var p in pilots) if (p.Slot == slot && !p.Gone) return p; return null; }
        bool IsBot(byte slot) => slot < roster.Count && !roster[slot].Human;

        void Deliver(Kind kind, byte racer, byte target, ushort id, Vector3 at, Vector3 dir, float value) =>
            inbox.Enqueue(new SkyjackNetEvent { Kind = kind, Racer = racer, Target = target, Id = id, Time = time, At = at, Dir = dir, Value = value });

        // Everything the race sends (as host) reaches the scripted pilots here.
        public void Send(in SkyjackNetEvent e)
        {
            SentByKind[(int)e.Kind]++;
            var p = PilotBySlot(e.Target);
            bool accept = e.Dir.y > .5f;
            switch (e.Kind)
            {
                case Kind.Fire:
                    FiresAt[e.Target]++;
                    if (p != null)
                    {
                        float flight = Vector3.Distance(e.At, PilotPosition(p)) / SkyjackRacers.ShotSpeed;
                        pending.Add(new Pending { At = time + e.Value + flight, Bot = e.Racer, Target = e.Target, Id = e.Id });
                    }
                    break;
                case Kind.Hit:
                    if (e.Racer == 0 && p != null)
                    {
                        // Your bullet on a pilot: a claim the pilot accepts unless it is still shielded.
                        HostClaimsOnPilots++;
                        if (!accept && p.Shield <= 0 && p.Finish < 0)
                        {
                            p.Speed *= 1 - e.Value; p.Shield = 2.5f; HostHitsOnPilots++;
                            Deliver(Kind.Hit, 0, p.Slot, e.Id, PilotPosition(p), Vector3.up, e.Value);
                        }
                    }
                    else if (accept)
                    {
                        // The host (you) accepted a pilot's claim on a rival: the pilot gets its boost.
                        var shooter = PilotBySlot(e.Racer);
                        if (shooter != null) { PilotClaimsAccepted++; shooter.Speed += 6; }
                    }
                    break;
                case Kind.Bump:
                    if (p != null) { BumpsOnPilots++; p.Lat += Vector3.Dot(e.Dir, T.Right(p.Progress)) * 2; }
                    break;
                case Kind.Chat:
                    if (p != null) ChatsToPilots++;
                    break;
                case Kind.Finish:
                    if (e.Racer == 0) HumanFinished(0, e.Value);
                    else if (IsBot(e.Racer)) BotFinishes++;
                    break;
            }
        }

        void HumanFinished(byte slot, float seconds)
        {
            if (slot == 0) { if (ownFinish >= 0) return; ownFinish = seconds; }
            Finishes.Add((slot, seconds));
            if (double.IsNaN(firstHumanFinish)) firstHumanFinish = time;
        }

        Vector3 PilotPosition(Pilot p) => T.Offset(p.Progress, p.Lat, 1.5f * Mathf.Sin((float)time * .7f + p.Phase));

        internal void Advance(float dt)
        {
            time += dt;
            foreach (var p in pilots)
            {
                if (p.Gone) continue;
                if (time >= p.DepartAt) { p.Gone = true; continue; }
                p.Shield -= dt;
                if (time > 1.5 && p.Finish < 0)
                {
                    p.Speed = Mathf.MoveTowards(p.Speed, p.Pace, dt * (p.Speed < p.Pace ? 6 : 4));
                    p.Progress += p.Speed * dt;
                    p.Lat = Mathf.MoveTowards(p.Lat, 3 * Mathf.Sin((float)time * .4f + p.Phase), dt * 4);
                    if (p.Progress >= SkyjackRun.RaceLaps * T.Length)
                    {
                        p.Finish = (float)time;
                        HumanFinished(p.Slot, p.Finish);
                        Deliver(Kind.Finish, p.Slot, 255, 0, PilotPosition(p), Vector3.zero, p.Finish);
                    }
                    else if (time >= p.NextShot) Shoot(p);
                }
                else if (p.Finish >= 0) p.Speed = Mathf.MoveTowards(p.Speed, 20, dt * 10);
                p.PublishClock -= dt;
                if (p.PublishClock <= 0)
                {
                    p.PublishClock = .1f;
                    float w = T.Wrap(p.Progress);
                    p.Shown = new SkyjackNetRacerState
                    {
                        Slot = p.Slot, Progress = p.Progress, Lat = p.Lat, Vert = 0, Position = PilotPosition(p),
                        Velocity = T.Forward(w) * (time > 1.5 ? p.Speed : 0), Flags = (byte)((p.Finish >= 0 ? SkyjackNetFlags.Finished : 0) | (p.Shield > 0 ? SkyjackNetFlags.Slow : 0)),
                        Finish = p.Finish, Time = time,
                    };
                    p.HasShown = true;
                }
            }
            // Rival notes reach the pilots they were fired at: about half land (the pilot judges and sends the Hit).
            for (int i = pending.Count - 1; i >= 0; i--)
            {
                if (pending[i].At > time) continue;
                var n = pending[i]; pending.RemoveAt(i);
                var p = PilotBySlot(n.Target);
                if (p == null || p.Finish >= 0 || p.Shield > 0 || rng.NextDouble() > .5) continue;
                p.Speed *= .6f; p.Shield = 2.5f; PilotHitsByRivals++;
                Deliver(Kind.Hit, n.Bot, p.Slot, n.Id, PilotPosition(p), Vector3.up, .4f);
            }
            // The room closes the race.
            if (!Ended)
            {
                bool allDone = ownFinish >= 0;
                foreach (var p in pilots) if (!p.Gone && p.Finish < 0) allDone = false;
                if (allDone || (!double.IsNaN(firstHumanFinish) && time > firstHumanFinish + 45)) Ended = true;
            }
        }

        // The nearest racer 12-90 m ahead (you, a rival or another pilot): a claim, landing about 55% of the time.
        void Shoot(Pilot p)
        {
            p.NextShot = (float)time + 2.5f + (float)rng.NextDouble() * 1.5f;
            if (time < 6) return;
            byte best = 255; float bestGap = 90; Vector3 at = Vector3.zero;
            if (ownSeen && own.Finish < 0) { float g = own.Progress - p.Progress; if (g > 12 && g < bestGap) { bestGap = g; best = 0; at = own.Position; } }
            for (int i = 0; i < botCount; i++) { float g = bots[i].Progress - p.Progress; if (bots[i].Finish < 0 && g > 12 && g < bestGap) { bestGap = g; best = bots[i].Slot; at = bots[i].Position; } }
            foreach (var o in pilots) { if (o == p || o.Gone || o.Finish >= 0) continue; float g = o.Progress - p.Progress; if (g > 12 && g < bestGap) { bestGap = g; best = o.Slot; at = PilotPosition(o); } }
            if (best == 255 || rng.NextDouble() > .55) return;
            PilotClaims++;
            ushort id = ++seq;
            var target = PilotBySlot(best);
            if (target != null)
            {
                // Pilot on pilot: the target pilot accepts; you see the accept (a burst on it).
                if (target.Shield > 0) return;
                target.Speed *= .6f; target.Shield = 2.5f;
                p.Speed += 6; PilotClaimsAccepted++;
                Deliver(Kind.Hit, p.Slot, best, id, at, Vector3.up, .4f);
                return;
            }
            Deliver(Kind.Hit, p.Slot, best, id, at, Vector3.zero, IsBot(best) ? .35f : .4f);
        }

        internal string Summary
        {
            get
            {
                var sb = new StringBuilder();
                sb.Append("t=").Append(time.ToString("0.0")).Append(" ended=").Append(Ended).Append(" firedAtSlots=");
                for (int s = 0; s < roster.Count; s++) if (roster[s].Human) sb.Append(s > 0 ? "," : "").Append(roster[s].Name).Append(':').Append(FiresAt[s]);
                sb.Append(" pilotHitsByRivals=").Append(PilotHitsByRivals).Append(" pilotClaims=").Append(PilotClaims).Append(" pilotClaimsAccepted=").Append(PilotClaimsAccepted)
                  .Append(" yourClaimsOnPilots=").Append(HostClaimsOnPilots).Append(" yourHitsOnPilots=").Append(HostHitsOnPilots)
                  .Append(" bumpsOnPilots=").Append(BumpsOnPilots).Append(" chatsToPilots=").Append(ChatsToPilots).Append(" botFinishes=").Append(BotFinishes)
                  .Append(" sent[fire,mine,hit,minehit,bonk,gold,clang,finish,chat,bump]=");
                for (int k = 1; k <= 10; k++) sb.Append(k > 1 ? "," : "").Append(SentByKind[k]);
                sb.Append(" humanFinishes=");
                foreach (var (slot, seconds) in Finishes) sb.Append(roster[slot].Name).Append('@').Append(seconds.ToString("0.0")).Append(' ');
                return sb.ToString().TrimEnd();
            }
        }

        internal int HumansFiredAt { get { int n = 0; for (int s = 0; s < roster.Count; s++) if (roster[s].Human && FiresAt[s] > 0) n++; return n; } }
    }

    // Editor-only guest room: you are slot 1; slot 0 is a scripted host pilot that also "simulates" four rivals as
    // simple pace models. Their states arrive at 10 Hz with 30-200 ms of age and one in ten dropped, so the race sees
    // puppets the way a guest does. The host fires sour notes at you from rivals behind you, drops mines ahead of you,
    // bonks rivals, talks on the radio, accepts or refuses your hits, and closes the race at closeAt (you DNF).
    internal sealed class SkyjackNetGuestLoopback : ISkyjackNet
    {
        sealed class Sim
        {
            public byte Slot; public bool Human; public float Pace, Progress, Lat, Vert, Speed, Spin, Immune, Boost, Finish = -1, Phase;
            public SkyjackNetRacerState Shown; public bool HasShown; public double ShownAge;
        }

        readonly List<SkyjackNetSlot> roster = new List<SkyjackNetSlot>();
        readonly List<Sim> sims = new List<Sim>();
        readonly Queue<SkyjackNetEvent> inbox = new Queue<SkyjackNetEvent>();
        readonly System.Random rng = new System.Random(2028);
        readonly double closeAt;
        SkyjackNetRacerState own; bool ownSeen;
        double time = -8;
        float publishClock, nextFire = 8, nextMine = 14, nextChat = 10, nextBonk = 20, nextShot = 9;
        ushort seq;
        internal int FiresAtYou, MinesAtYou, NotesLandedOnYou, MinesHitYou, YourClaims, YourClaimsAccepted, HostHitsOnYou, Dropped, YourFinishes;

        internal SkyjackNetGuestLoopback(double closeAt)
        {
            this.closeAt = closeAt;
            roster.Add(new SkyjackNetSlot { Slot = 0, Human = true, Actor = "host", Name = "HOST", Look = 3 });
            roster.Add(new SkyjackNetSlot { Slot = 1, Human = true, Actor = "local", Name = "YOU", Look = 1 });
            string[] personas = { "TREBLE", "BASS", "ALTO", "TENOR" };
            sims.Add(new Sim { Slot = 0, Human = true, Pace = 43, Progress = -64, Lat = -11, Phase = .3f });
            for (int b = 0; b < personas.Length; b++)
            {
                roster.Add(new SkyjackNetSlot { Slot = (byte)(2 + b), Human = false, Name = personas[b], Look = b });
                // Same grid as SkyjackRun.OnlineSetup gives two humans: rivals from -82 m back, 10 m apart.
                sims.Add(new Sim { Slot = (byte)(2 + b), Pace = 39 + 2 * b, Progress = -82 - b * 10, Lat = b % 2 == 0 ? -6 : 6, Phase = b * 1.3f });
            }
        }

        public bool IsHost => false;
        public byte OwnSlot => 1;
        public IReadOnlyList<SkyjackNetSlot> Roster => roster;
        public int Seed => 2028;
        public double RaceTime => time;
        public bool Ended { get; private set; }
        public void PublishOwn(in SkyjackNetRacerState state) { own = state; ownSeen = true; }
        public void PublishBots(SkyjackNetRacerState[] bots, int count) => throw new InvalidOperationException("A guest published rivals");
        public bool Departed(byte slot) => false;
        public void ReportResult(byte slot, float finishSeconds) { }

        public bool TryReadRacer(byte slot, out SkyjackNetRacerState state, out double age)
        {
            foreach (var m in sims)
                if (m.Slot == slot && m.HasShown) { state = m.Shown; age = time - m.Shown.Time + m.ShownAge; return true; }
            state = default; age = 0;
            return false;
        }

        public bool TryReceive(out SkyjackNetEvent e)
        {
            if (inbox.Count > 0) { e = inbox.Dequeue(); return true; }
            e = default;
            return false;
        }

        Sim SimBySlot(byte slot) { foreach (var m in sims) if (m.Slot == slot) return m; return null; }
        Vector3 Pos(Sim m) => T.Offset(m.Progress, m.Lat, m.Vert);

        void Deliver(Kind kind, byte racer, byte target, ushort id, Vector3 at, Vector3 dir, float value) =>
            inbox.Enqueue(new SkyjackNetEvent { Kind = kind, Racer = racer, Target = target, Id = id, Time = time, At = at, Dir = dir, Value = value });

        public void Send(in SkyjackNetEvent e)
        {
            bool accept = e.Dir.y > .5f;
            var m = SimBySlot(e.Target);
            switch (e.Kind)
            {
                case Kind.Hit:
                    if (accept && e.Target == 1 && e.Racer == 0) HostHitsOnYou++;
                    else if (accept && e.Target == 1) { NotesLandedOnYou++; var shooter = SimBySlot(e.Racer); if (shooter != null) shooter.Boost = 2.4f; }
                    else if (!accept && e.Racer == 1 && m != null)
                    {
                        // The host judges your claim on a rival (or on itself): refused while that racer is still shielded.
                        YourClaims++;
                        if (m.Immune > 0 || m.Finish >= 0 || (m.Human && rng.NextDouble() < .4)) break;
                        m.Speed *= m.Human ? .6f : .65f; m.Spin = 1.2f; m.Immune = 1.2f;
                        YourClaimsAccepted++;
                        Deliver(Kind.Hit, 1, m.Slot, e.Id, Pos(m), Vector3.up, e.Value);
                    }
                    break;
                case Kind.MineHit: if (e.Target == 1 && e.Value > 0) MinesHitYou++; break;
                case Kind.Finish: if (e.Racer == 1) YourFinishes++; break;
                case Kind.Fire: case Kind.Mine: case Kind.Chat: case Kind.Bump:
                    throw new InvalidOperationException("A guest sent a host-only event " + e.Kind);
            }
        }

        internal void Advance(float dt)
        {
            time += dt;
            foreach (var m in sims)
            {
                m.Spin -= dt; m.Immune -= dt; m.Boost -= dt;
                if (time > (m.Human ? 1.5 : 0) && m.Finish < 0)
                {
                    float pace = m.Pace + 3 * Mathf.Sin((float)time * .2f + m.Phase) + (m.Boost > 0 ? 9 : 0);
                    m.Speed = Mathf.MoveTowards(m.Speed, m.Spin > 0 ? pace * .62f : pace, dt * (m.Speed < pace ? 9 : 16));
                    m.Progress += m.Speed * dt;
                    m.Lat = Mathf.MoveTowards(m.Lat, 5 * Mathf.Sin((float)time * .3f + m.Phase), dt * 3);
                    m.Vert = 1.5f * Mathf.Sin((float)time * .45f + m.Phase);
                    if (m.Progress >= SkyjackRun.RaceLaps * T.Length) { m.Finish = (float)time; Deliver(Kind.Finish, m.Slot, 255, 0, Pos(m), Vector3.zero, m.Finish); }
                }
            }
            publishClock -= dt;
            if (publishClock <= 0)
            {
                publishClock = .1f;
                foreach (var m in sims)
                {
                    if (rng.NextDouble() < .1) { Dropped++; continue; }
                    byte flags = (byte)((m.Spin > 0 ? SkyjackNetFlags.Spin | SkyjackNetFlags.Slow : 0) | (m.Boost > 0 ? SkyjackNetFlags.Boost : 0) | (m.Finish >= 0 ? SkyjackNetFlags.Finished : 0));
                    m.Shown = new SkyjackNetRacerState
                    {
                        Slot = m.Slot, Progress = m.Progress, Lat = m.Lat, Vert = m.Vert, Position = Pos(m), Velocity = T.Forward(m.Progress) * m.Speed,
                        Flags = flags, Finish = m.Finish, Time = time,
                    };
                    m.ShownAge = .03 + rng.NextDouble() * .17;
                    m.HasShown = true;
                }
            }
            if (time >= 0 && ownSeen && own.Finish < 0) Attack();
            if (!Ended && (time >= closeAt || (own.Finish >= 0 && sims[0].Finish >= 0))) Ended = true;
        }

        void Attack()
        {
            Vector3 eye = own.Position;
            if (time >= nextFire)
            {
                nextFire = (float)time + 6 + (float)rng.NextDouble() * 2;
                foreach (var m in sims)
                {
                    if (m.Human || m.Finish >= 0) continue;
                    Vector3 p = Pos(m); float d = (eye - p).magnitude;
                    if (m.Progress < own.Progress && d > 15 && d < 140)
                    {
                        FiresAtYou++;
                        Deliver(Kind.Fire, m.Slot, 1, ++seq, p, T.Forward(m.Progress), SkyjackRacers.ChargeAtPlayer);
                        break;
                    }
                }
            }
            if (time >= nextMine)
            {
                nextMine = (float)time + 15;
                foreach (var m in sims)
                {
                    float gap = m.Progress - own.Progress;
                    if (m.Human || gap < 8 || gap > 90) continue;
                    MinesAtYou++;
                    Vector3 f = T.Forward(m.Progress);
                    Deliver(Kind.Mine, m.Slot, 255, ++seq, Pos(m) - f * 3, f * 4, 0);
                    break;
                }
            }
            if (time >= nextChat) { nextChat = (float)time + 20; Deliver(Kind.Chat, sims[1].Slot, 1, 0, Pos(sims[1]), Vector3.zero, 0); }
            if (time >= nextBonk) { nextBonk = (float)time + 25; var m = sims[2]; m.Spin = 1.2f; Deliver(Kind.Bonk, m.Slot, 255, 0, Pos(m), Vector3.zero, 0); }
            // The host pilot shoots you when you are 12-90 m ahead of it (a claim you judge).
            if (time >= nextShot)
            {
                nextShot = (float)time + 4;
                float gap = own.Progress - sims[0].Progress;
                if (gap > 12 && gap < 90 && rng.NextDouble() < .6) Deliver(Kind.Hit, 0, 1, ++seq, eye, Vector3.zero, .4f);
            }
        }

        internal string Summary =>
            "t=" + time.ToString("0.0") + " ended=" + Ended + " firesAtYou=" + FiresAtYou + " notesLandedOnYou=" + NotesLandedOnYou + " minesAtYou=" + MinesAtYou +
            " minesHitYou=" + MinesHitYou + " yourClaims=" + YourClaims + " yourClaimsAccepted=" + YourClaimsAccepted + " hostHitsOnYou=" + HostHitsOnYou +
            " droppedStates=" + Dropped + " rivalsAt=" + RivalProgress();

        string RivalProgress()
        {
            var sb = new StringBuilder();
            foreach (var m in sims) sb.Append(sb.Length > 0 ? "," : "").Append(roster[m.Slot].Name).Append(':').Append(m.Progress.ToString("0"));
            return sb.ToString();
        }
    }

    // Public face of the loopback for the editor smoke (the editor assembly cannot see internals).
    public static class SkyjackOnlineTest
    {
        static SkyjackNetLoopback live;
        static SkyjackNetGuestLoopback guest;

        // Arms a loopback host room with `remotes` scripted pilots; the next ENCORE start (home.StartNew) races online.
        // The second pilot leaves the room at departSecondAt race seconds (double.MaxValue: never).
        public static void ArmHost(int remotes, double departSecondAt)
        {
            live = new SkyjackNetLoopback(remotes, departSecondAt);
            SkyjackRun.EditorNet = live;
        }

        // Arms a loopback guest seat (you are slot 1 of a scripted host's room); the host closes the race at closeAt.
        public static void ArmGuest(double closeAt)
        {
            live = null;
            guest = new SkyjackNetGuestLoopback(closeAt);
            SkyjackRun.EditorNet = guest;
        }

        public static void Disarm() { live = null; guest = null; SkyjackRun.EditorNet = null; }
        public static void Advance(float dt) { live?.Advance(dt); guest?.Advance(dt); }
        public static double RaceTime => live != null ? live.RaceTime : guest != null ? guest.RaceTime : 0;
        public static bool Ended => live != null ? live.Ended : guest != null && guest.Ended;
        public static string Summary => live?.Summary ?? guest?.Summary ?? "";
        public static int FiresAtYou => guest?.FiresAtYou ?? 0;
        public static int NotesLandedOnYou => guest?.NotesLandedOnYou ?? 0;
        public static int GuestClaimsAccepted => guest?.YourClaimsAccepted ?? 0;
        public static int HumansFiredAt => live != null ? live.HumansFiredAt : 0;
        public static int PilotHitsByRivals => live?.PilotHitsByRivals ?? 0;
        public static int PilotClaimsAccepted => live?.PilotClaimsAccepted ?? 0;
        public static int YourHitsOnPilots => live?.HostHitsOnPilots ?? 0;
        public static int BotFinishes => live?.BotFinishes ?? 0;
        public static int HumanFinishes => live?.Finishes.Count ?? 0;
        public static string Reported => live != null ? string.Join(" ", live.Reported) : "";
    }
}
#endif
