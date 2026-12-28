#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    // ENCORE online (0.2.7), rival side. Offline there is one human (you) and nothing here sends anything.
    // Host: the rivals race against every human in the room. Each rival has a mark (round-robin over the humans) whose
    //   shown pace and gap drive its par and rubber band, so every player has rivals around them; shots, mines and bumps
    //   go for the nearest flying human in range. The host sends Fire/Mine/Bonk/Gold/Clang/Bump/Chat/Finish/MineHit and
    //   publishes rival states at ~10 Hz.
    // Guest: rivals are puppets moved along the line from the host's states (Progress/Lat/Vert, eased, never snapped);
    //   their notes, mines and bonks come from events. Notes aimed at you are judged here (you send the Hit).
    internal sealed partial class SkyjackRacers
    {
        internal struct Human
        {
            public byte Slot;
            public bool Active, Flying, OnLine;
            public float Progress, Lat, Vert, Pace, LastProgress, FireCooldown, Immune;
            public Vector3 Eye, Velocity;
        }

        // Humans in roster order (offline: just you). Remote entries are filled by SkyjackRun from their latest states.
        internal readonly Human[] Humans = new Human[8];
        internal int HumanCount = 1, LocalHuman;
        ISkyjackNet net;
        internal bool Puppets { get; private set; }
        // Online: race seconds at which the room closed the race; nobody finishes after it (results are final).
        internal double ClosedAt = double.MaxValue;
        readonly int[] botBySlot = new int[256], humanBySlot = new int[256];
        ushort shotSeq;
        SkyjackNetRacerState[] botStates;

        // Online counters (smoke test and the lead's checks).
        internal readonly int[] FiredAtHuman = new int[8];
        internal int BumpsSent, ChatsSent, BotFinishesSent;

        Human NewHuman(byte slot) =>
            new Human { Slot = slot, Pace = racePace, LastProgress = float.NaN, FireCooldown = 6 };

        void NetSetup(ISkyjackNet net)
        {
            this.net = net;
            Puppets = net != null && !net.IsHost;
            for (int i = 0; i < botBySlot.Length; i++) { botBySlot[i] = -1; humanBySlot[i] = -1; }
            HumanCount = 0; LocalHuman = 0;
            if (net != null)
            {
                var roster = net.Roster;
                for (int n = 0; n < roster.Count && HumanCount < Humans.Length; n++)
                {
                    if (!roster[n].Human) continue;
                    if (roster[n].Slot == net.OwnSlot) LocalHuman = HumanCount;
                    humanBySlot[roster[n].Slot] = HumanCount;
                    Humans[HumanCount++] = NewHuman(roster[n].Slot);
                }
            }
            if (HumanCount == 0) { Humans[0] = NewHuman(net != null ? net.OwnSlot : (byte)0); HumanCount = 1; }
        }

        internal Racer BotBySlot(byte slot) => botBySlot[slot] >= 0 ? All[botBySlot[slot]] : null;
        internal int HumanBySlot(byte slot) => humanBySlot[slot];

        // A remote human's latest (predicted) state, before Step. Flying = moving and still racing.
        internal void HumanState(int k, bool active, bool flying, float progress, Vector3 eye, Vector3 velocity)
        {
            if (k < 0 || k >= HumanCount || k == LocalHuman) return;
            ref Human h = ref Humans[k];
            h.Active = active; h.Flying = flying; h.Progress = progress; h.Eye = eye; h.Velocity = velocity;
        }

        // A remote human's shown pace, measured between two of their states (host).
        internal void HumanPace(int k, float rate, float dt)
        {
            if (k >= 0 && k < HumanCount && k != LocalHuman) ShownPace(ref Humans[k], rate, dt);
        }

        // Its grudge over, a rival goes back to its own mark; if its human left, it follows the next one still racing.
        void Remark(Racer r)
        {
            if (HumanCount <= 1) return;
            if (r.Grudge <= 0 && r.Mark != r.BaseMark && Humans[r.BaseMark].Active) r.Mark = r.BaseMark;
            if (Humans[r.Mark].Active) return;
            for (int k = 1; k < HumanCount; k++)
            {
                int m = (r.Mark + k) % HumanCount;
                if (Humans[m].Active) { r.Mark = m; return; }
            }
        }

        // ---------------------------------------------------------------- host: events out
        void Send(SkyjackNetEventKind kind, byte racer, byte target, ushort id, Vector3 at, Vector3 dir, float value)
        {
            if (net == null) return;
            var e = new SkyjackNetEvent { Kind = kind, Racer = racer, Target = target, Id = id, Time = net.RaceTime, At = at, Dir = dir, Value = value };
            net.Send(in e);
        }

        // Presentation events about a rival (Bonk: id = hazard site; Gold/Clang: id = gold ring).
        void NetSay(SkyjackNetEventKind kind, Racer r, int id)
        {
            if (net == null || Puppets) return;
            Send(kind, r.Slot, 255, (ushort)Mathf.Max(0, id), r.Position, Vector3.zero, 0);
        }

        void NetFired(Shot s)
        {
            if (net == null || Puppets) return;
            var r = All[s.From];
            if (s.Mine) { Send(SkyjackNetEventKind.Mine, r.Slot, 255, s.Id, s.Pos, s.Vel, 0); return; }
            byte target = s.Target >= 0 ? All[s.Target].Slot : Humans[s.Human].Slot;
            if (s.Target < 0) FiredAtHuman[s.Human]++;
            Send(SkyjackNetEventKind.Fire, r.Slot, target, s.Id, s.Pos, s.Rear ? -r.Forward : r.Forward, (s.Target < 0 ? ChargeAtPlayer : ChargeAtRival) + (s.Home > 0 ? 10 : 0));
        }

        // A rival's note hit you: you are the judge, so this is final (an accepted Hit). The host gives the rival its boost.
        void NetShotHitYou(Shot s, Racer from)
        {
            if (net == null) return;
            ref Human me = ref Humans[LocalHuman];
            Send(SkyjackNetEventKind.Hit, from.Slot, me.Slot, s.Id, me.Eye, Vector3.up, .4f);
        }

        // A mine is gone: value .35 = someone ran into it, 0 = popped by a bullet. Everyone removes it.
        void NetMineGone(Shot s, byte target, float value)
        {
            if (net == null) return;
            Send(SkyjackNetEventKind.MineHit, All[s.From].Slot, target, s.Id, s.Pos, Vector3.zero, value);
        }

        void BotFinished(Racer r)
        {
            if (net == null || Puppets) return;
            BotFinishesSent++;
            Send(SkyjackNetEventKind.Finish, r.Slot, 255, 0, r.Position, Vector3.zero, r.Finish);
            net.ReportResult(r.Slot, r.Finish);
        }

        // A rival slingshots out of a remote human's slipstream: tell them on the radio.
        void SlingshotPast(Racer r, int k)
        {
            if (net == null || Puppets) return;
            int line = SkyjackRun.LineIndex(r, Cue.Slingshot);
            if (line < 0) return;
            ChatsSent++;
            Send(SkyjackNetEventKind.Chat, r.Slot, Humans[k].Slot, (ushort)line, r.Position, Vector3.zero, 0);
        }

        // Host: a rival touches a remote human (their latest state). Their member applies the push.
        void BumpRemote(Racer r, int k)
        {
            if (net == null || Puppets || r.BumpCooldown > 0) return;
            ref Human h = ref Humans[k];
            Vector3 d = h.Eye - Vector3.up * .7f - r.Position;
            if (d.sqrMagnitude > RacerRadius * RacerRadius) return;
            r.BumpCooldown = 3.5f;
            float w = T.Wrap(r.Progress);
            Vector3 push = Vector3.ProjectOnPlane(d, T.Forward(w));
            if (push.sqrMagnitude < 1e-3f) push = T.Right(w);
            push.Normalize();
            r.Lat -= Vector3.Dot(push, T.Right(w)) * 3; r.Vert -= Vector3.Dot(push, T.Up(w)) * 3;
            r.LatTarget = r.Lat; r.VertTarget = r.Vert; r.Hold = .8f;
            r.Spin += 140;
            if (Vector3.Dot(h.Velocity, r.Forward) > r.Speed) r.Speed *= .9f;
            BumpsSent++;
            Send(SkyjackNetEventKind.Bump, r.Slot, h.Slot, 0, r.Position, push, 5);
        }

        // ~10 Hz from SkyjackRun (host): every rival's state.
        internal void PublishBots(double raceTime)
        {
            if (net == null || Puppets || All.Count == 0) return;
            if (botStates == null || botStates.Length < All.Count) botStates = new SkyjackNetRacerState[All.Count];
            for (int i = 0; i < All.Count; i++)
            {
                var r = All[i];
                byte flags = 0;
                if (r.Slow > 0) flags |= SkyjackNetFlags.Slow;
                if (r.Boost > 0) flags |= SkyjackNetFlags.Boost;
                if (Mathf.Abs(r.Spin) > 1) flags |= SkyjackNetFlags.Spin;
                if (r.Finish >= 0) flags |= SkyjackNetFlags.Finished;
                if (r.Draft > .3f) flags |= SkyjackNetFlags.Draft;
                if (r.Surge > 0 || r.Flange > 0) flags |= SkyjackNetFlags.Surge;
                if (r.Warp > 0) flags |= SkyjackNetFlags.Warp;
                botStates[i] = new SkyjackNetRacerState
                {
                    Slot = r.Slot, Progress = r.Progress, Lat = r.Lat, Vert = r.Vert, Position = r.Position,
                    Velocity = r.Forward * (racing ? r.Speed : 0), Flags = flags, Finish = r.Finish, Time = raceTime,
                };
            }
            net.PublishBots(botStates, All.Count);
        }

        // ---------------------------------------------------------------- guest: puppets
        // Eases the rival toward where the host's latest state says it is now (progress extrapolated by its speed for the
        // state's age). The correction is rate-limited, so a late packet bends the puppet's pace instead of teleporting it.
        void PuppetDrive(Racer r, float dt)
        {
            ref Human you = ref Humans[LocalHuman];
            Overtake(r, r.Progress - you.Progress, you.OnLine);
            r.Slow -= dt; r.Boost -= dt; r.Surge -= dt; r.Immune -= dt; r.RiffCooldown -= dt; r.Alert -= dt;
            if (net.TryReadRacer(r.Slot, out SkyjackNetRacerState st, out double age))
            {
                float speed = st.Velocity.magnitude;
                float target = st.Progress + speed * Mathf.Clamp((float)age, 0, .5f);
                float fix = Mathf.Clamp((target - r.Progress) * 2.5f, -60, 60);
                r.Speed = speed;
                r.Progress += (speed + fix) * dt;
                float k = 1 - Mathf.Exp(-dt * 5);
                r.Lat += (st.Lat - r.Lat) * k;
                r.Vert += (st.Vert - r.Vert) * k;
                byte f = st.Flags;
                if ((f & SkyjackNetFlags.Spin) != 0 && (r.NetFlags & SkyjackNetFlags.Spin) == 0 && Mathf.Abs(r.Spin) < 90) r.Spin = 540;
                if ((f & SkyjackNetFlags.Slow) != 0) r.Slow = Mathf.Max(r.Slow, .25f);
                if ((f & SkyjackNetFlags.Boost) != 0) r.Boost = Mathf.Max(r.Boost, .25f);
                if ((f & SkyjackNetFlags.Surge) != 0) r.Surge = Mathf.Max(r.Surge, .25f);
                r.Warp = (f & SkyjackNetFlags.Warp) != 0 ? .25f : r.Warp - dt;
                r.Draft = Mathf.MoveTowards(r.Draft, (f & SkyjackNetFlags.Draft) != 0 ? .6f : 0, dt * 2);
                if ((f & SkyjackNetFlags.Finished) != 0 && r.Finish < 0 && st.Finish <= ClosedAt) r.Finish = st.Finish;
                r.NetFlags = f;
            }
            else if (racing) r.Progress += r.Speed * dt;
        }

        // ---------------------------------------------------------------- events in (SkyjackRun dispatches)
        internal void NetFire(in SkyjackNetEvent e)
        {
            int from = botBySlot[e.Racer];
            if (from < 0) { NetHumanFire(e); return; }
            int tb = botBySlot[e.Target], th = tb >= 0 ? -1 : humanBySlot[e.Target];
            if (tb < 0 && th < 0) return;
            var s = FreeShot();
            if (s == null) return;
            var r = All[from];
            s.Live = true; s.Mine = false; s.Judged = false; s.Closest = float.MaxValue; s.Whooshed = false;
            s.Rear = Vector3.Dot(e.Dir, r.Forward) < 0;
            s.From = from; s.Target = tb; s.Human = th; s.Id = e.Id; s.Life = ShotLife; s.Vel = Vector3.zero;
            float charge = e.Value >= 10 ? e.Value - 10 : e.Value; if (e.Value >= 10) s.Home = .95f; // a FUZZ note
            s.Charge = charge > 0 ? charge : tb >= 0 ? ChargeAtRival : ChargeAtPlayer;
            s.Pos = r.Position; s.T.gameObject.SetActive(true);
            bool atYou = th == LocalHuman;
            music?.PlayAt(SkyjackVoice.Charge, 60, atYou ? .75f : .45f, root.position + s.Pos);
            if (atYou) { ShotsAtPlayer++; Cued?.Invoke(r, Cue.Incoming); }
        }

        internal void NetMine(in SkyjackNetEvent e)
        {
            int from = botBySlot[e.Racer];
            if (from < 0) return;
            var s = FreeShot();
            if (s == null) return;
            s.Live = true; s.Mine = true; s.Judged = false; s.Closest = float.MaxValue;
            s.From = from; s.Target = -1; s.Human = -1; s.Charge = 0; s.Life = MineLife; s.Id = e.Id;
            s.Pos = e.At; s.Vel = e.Dir;
            s.T.gameObject.SetActive(true);
            s.T.localPosition = s.Pos; s.T.localScale = Vector3.one * .05f;
            music?.PlayAt(SkyjackVoice.Sour, 48, .5f, root.position + s.Pos);
            MinesDropped++;
        }

        // Removes a rival's note or mine by id (it hit someone, or was popped, elsewhere). True if it was live here.
        internal bool KillShot(ushort id, bool burst)
        {
            foreach (var s in shots)
            {
                if (!s.Live || s.Id != id) continue;
                if (burst) Burst(All.Count, s.Pos, Vector3.zero, 6, 9);
                Kill(s);
                return true;
            }
            return false;
        }

        // Guest: a rival hit a hazard on the host.
        internal void NetBonk(Racer r, int site)
        {
            r.Spin = 540; r.Slow = Mathf.Max(r.Slow, 1.2f);
            r.Bonks++; RivalBonks++;
            if (site >= 0 && site < SiteBonks.Length) SiteBonks[site]++;
            Burst(r.Index, r.Position, r.Forward * r.Speed, 6, 8);
            if (World != null && site >= 0 && site < World.Hazards.Count) World.HazardStruck(site, r.Position, false);
            Cued?.Invoke(r, Cue.Bonked);
        }

        // Guest: a rival took a gold ring or clanged the hi-hat on the host.
        internal void NetGold(Racer r, bool clang)
        {
            if (clang) { r.Spin = 360; Cued?.Invoke(r, Cue.Clang); }
            else { r.Boost = Mathf.Max(r.Boost, 2.4f); Cued?.Invoke(r, Cue.Gold); }
        }

        // Host: a rival's note landed on a remote human (they judged it): the rival gets its boost.
        internal void BotShotLanded(Racer from) { from.Boost = 2.4f; }

        // A hit someone else judged: show the rival's burst (guests; the host already applied and burst it).
        internal void ShowHit(Racer r) { Burst(r.Index, r.Position, r.Forward * r.Speed, BurstPerRacer, 12); }

        internal void SetBumpPush(Vector3 push) { LastBumpPush = push.sqrMagnitude > 1e-4f ? push.normalized : LastBumpPush; }

        internal int DistinctMarks
        {
            get
            {
                int mask = 0;
                foreach (var r in All) mask |= 1 << r.BaseMark;
                int n = 0;
                for (; mask != 0; mask &= mask - 1) n++;
                return n;
            }
        }
    }
}
#endif
