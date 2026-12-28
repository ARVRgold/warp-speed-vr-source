#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using System.Text;
using Ashfall.Integration.Playable.Progression;
using UnityEngine;
using TMPro;
using Ashfall.Integration.Playable.UI.Zine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;
using Racer = Ashfall.Integration.Playable.Speed.SkyjackRacers.Racer;
using Cue = Ashfall.Integration.Playable.Speed.SkyjackRacers.Cue;
using Kind = Ashfall.Integration.Playable.Speed.SkyjackNetEventKind;

namespace Ashfall.Integration.Playable.Speed
{
    // ENCORE online (0.2.7), player side. Everything here is idle offline (net == null).
    // - Clock: intro, countdown and green light run from net.RaceTime (green at 0); the world clock (hazards, beat) is
    //   RaceTime + goAt, the reading an offline world has at its green light.
    // - Grid: humans on the front rows in roster order (host first), two abreast; rivals behind. One human keeps the
    //   offline grid.
    // - Other humans: their avatar is the room's presence; here they get a coloured name tag and a short trail that
    //   follow their state, eased toward the latest one (extrapolated by its age).
    // - Hits: you judge everything that hits YOU. Your bullets test rivals and the other humans (1.8 m around them) and
    //   send a claim (Hit with Dir = 0); the target's owner (that human, or the host for a rival) applies the 40% and
    //   answers with an accept (Hit with Dir = up), which gives you the hit boost. Events are de-duplicated by id.
    // - End: your Finish goes to everyone; when the host closes the race (Ended) you see the results board for 10 s and
    //   go home. If it closes before you finish, you are DNF. 0.4.0: beside the board the host finds AGAIN and NEXT TRACK;
    //   when the host is gone the board shows how the race stood.
    public sealed partial class SkyjackRun
    {
        const float HumanHitRadius = 1.58f, PublishSeconds = .1f, ResultsSeconds = 10, NoEndFallback = 75;
        static readonly int[] HumanColours = { 0xffe14d, 0x4dd2ff, 0xff6ad5, 0x9dff4d, 0xfff6db, 0xff9d4d, 0xb6a3ff, 0x4dffc3 };
        /// <summary>The color a person flies in, by the look the room gave them.</summary>
        internal static Color PilotInk(int look) { int c = HumanColours[(look % HumanColours.Length + HumanColours.Length) % HumanColours.Length]; return new Color32((byte)(c >> 16), (byte)(c >> 8), (byte)c, 255); }

#if UNITY_EDITOR
        // Editor loopback (SkyjackOnlineTest): picked up by the next Initialize that is given no net.
        internal static ISkyjackNet EditorNet;
#endif

        sealed class Remote
        {
            public byte Slot; public int Human, Colour; public string Name, Actor; public Color Ink;
            public bool Seen, Gone; public Vector3 Pos, Vel, Raw, Off, OffV, Shown; public float Progress, Finish = -1; public int Place, TagPlace = -1;
            public double StateTime = double.NaN; public float StateProgress; public byte Flags;
            public TextMeshPro Tag; public Mesh TrailMesh; public float RamRest, Wound, WoundAt, Spin; public long LastBullet;
            public readonly Vector3[] Trail = new Vector3[14]; public int TrailCount; public float TrailClock;
        }

        ISkyjackNet net;
        Vector3 gridAt;
        readonly Remote[] remotes = new Remote[8];
        int remoteCount;
        bool dnf;
        float publishClock, endedHold, slowUntil = -1, boardClock;
        ushort shotSeq;
        Transform board;
        Vector3 boardDir;
        TextMeshPro boardText;
        readonly StringBuilder boardBuilder = new StringBuilder(256);
        readonly ulong[] seen = new ulong[256];
        int seenNext;

        // Online counters (smoke test, lead checks).
        internal int ClaimsSent, ClaimsAccepted, HumanHitsTaken, AcceptsSent, NotesLandedOnHumans, BumpsTaken, ChatsHeard, EventsIn;

        bool RemoteRacing(int k) => remotes[k].Seen && !remotes[k].Gone && remotes[k].Finish < 0;

        Remote RemoteBySlot(byte slot)
        {
            for (int k = 0; k < remoteCount; k++) if (remotes[k].Slot == slot) return remotes[k];
            return null;
        }

        // Called while the rivals are built: the remote humans and your grid slot. Returns where the rival grid starts.
        float OnlineSetup()
        {
            var roster = net.Roster;
            int humans = 0, own = 0;
            for (int n = 0; n < roster.Count; n++)
            {
                if (!roster[n].Human) continue;
                if (roster[n].Slot == net.OwnSlot) own = humans;
                else if (remoteCount < remotes.Length)
                {
                    int colour = HumanColours[(roster[n].Look % HumanColours.Length + HumanColours.Length) % HumanColours.Length];
                    remotes[remoteCount++] = new Remote
                    {
                        Slot = roster[n].Slot, Actor = roster[n].Actor, Human = humans, Colour = colour, Name = string.IsNullOrEmpty(roster[n].Name) ? "PILOT " + (roster[n].Slot + 1) : roster[n].Name.ToUpperInvariant().Replace('<', ' ').Replace('>', ' '),
                        Ink = new Color32((byte)(colour >> 16), (byte)(colour >> 8), (byte)colour, 255),
                    };
                }
                humans++;
            }
            if (humans <= 1) return -42; // gridAt is the ordinary strip
            if (plan.Course != SkyjackCourses.Soundhole)
            {
                int row = own / 2; float s = -64 - row * 16;
                gridAt = T.Offset(s, own % 2 == 0 ? -11 : 11, 0) - Vector3.up * 5.5f;
                return -64 - ((humans + 1) / 2 - 1) * 16 - 18;
            }
            Vector3 fwd = T.At(0); fwd.y = 0;
            fwd = fwd.sqrMagnitude > 1 ? fwd.normalized : Vector3.forward;
            Vector3 right = Vector3.Cross(Vector3.up, fwd);
            gridAt = right * (own % 2 == 0 ? -11 : 11) - fwd * (own / 2) * 16;
            int rows = (humans + 1) / 2;
            return -64 - (rows - 1) * 16 - 18;
        }

        // Name tags and trails for the other humans (after the rivals are built).
        void OnlineDress()
        {
            for (int k = 0; k < remoteCount; k++)
            {
                var m = remotes[k];
                m.Tag = ZineText.Create(transform, "Pilot tag", m.Name, ZineFont.Anton, 2.4f, 10, m.Ink, 9);
                m.Tag.gameObject.SetActive(false);
                var go = new GameObject("Trail " + m.Name);
                go.transform.SetParent(transform, false);
                m.TrailMesh = new Mesh { name = "Trail " + m.Name };
                m.TrailMesh.MarkDynamic();
                go.AddComponent<MeshFilter>().sharedMesh = m.TrailMesh;
                var mr = go.AddComponent<MeshRenderer>(); mr.sharedMaterial = world.Material;
                mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; mr.receiveShadows = false;
            }
        }

        void OnlineDispose()
        {
            for (int k = 0; k < remoteCount; k++) if (remotes[k].TrailMesh != null) Destroy(remotes[k].TrailMesh);
        }

        // ---------------------------------------------------------------- clock
        void OnlineClock()
        {
            double t = net.RaceTime;
            if (net.Ended && racers.ClosedAt == double.MaxValue) racers.ClosedAt = t;
            if (phase == Phase.Intro && t >= -3 * countStep) { phase = Phase.Countdown; count = 4; }
            if (phase == Phase.Countdown)
            {
                if (t >= 0) Green();
                else
                {
                    int c = Mathf.Clamp(Mathf.CeilToInt((float)-t / countStep), 1, 3);
                    if (c < count) { count = c; CountBeep(c); }
                }
            }
            if (phase == Phase.Race) Seconds = Mathf.Max(0, (float)t);
        }

        // ---------------------------------------------------------------- other humans
        void NetHumans(float dt)
        {
            bool racingNow = phase == Phase.Race;
            for (int k = 0; k < remoteCount; k++)
            {
                var m = remotes[k];
                if (m.Gone) continue;
                if (net.Departed(m.Slot))
                {
                    m.Gone = true;
                    m.Tag.gameObject.SetActive(false);
                    m.TrailMesh.Clear();
                    racers.HumanState(m.Human, false, false, m.Progress, m.Pos, Vector3.zero);
                    Band?.Say(m.Name, m.Ink, "Left the race.");
                    continue;
                }
                if (net.TryReadRacer(m.Slot, out SkyjackNetRacerState st, out double age))
                {
                    float lead = Mathf.Clamp((float)age, 0, .4f);
                    float along = Vector3.Dot(st.Velocity, T.Forward(st.Progress));
                    Vector3 predicted = st.Position + st.Velocity * lead;
                    float predictedProgress = st.Progress + along * lead;
                    bool news = st.Time != m.StateTime;
                    if (news)
                    {
                        if (m.Seen && racingNow && st.Time > m.StateTime && st.Velocity.sqrMagnitude > 36)
                        {
                            float span = (float)(st.Time - m.StateTime);
                            if (span < 1.5f) racers.HumanPace(m.Human, (st.Progress - m.StateProgress) / span, span);
                        }
                        m.StateTime = st.Time; m.StateProgress = st.Progress;
                    }
                    if (!m.Seen) { m.Pos = predicted; m.Progress = predictedProgress; m.Shown = st.Velocity; m.Seen = true; }
                    else
                    {
                        float ease = 1 - Mathf.Exp(-dt * 8);
                        // Fresh news moves the prediction by a meter or so. What is shown goes on from where it was and as fast as it was,
                        // and lets go of the difference softly (0.5.2): no jolt with every packet, also when packets are late or lost.
                        if (news) { m.Off = m.Pos + m.Shown * dt - predicted; m.OffV = m.Shown - st.Velocity; }
                        else m.Off = Vector3.SmoothDamp(m.Off, Vector3.zero, ref m.OffV, .16f, Mathf.Infinity, Mathf.Max(.0001f, dt));
                        Vector3 shown = predicted + m.Off;
                        if (dt > .0001f) m.Shown = (shown - m.Pos) / dt;
                        m.Pos = shown;
                        m.Progress += along * dt; m.Progress += (predictedProgress - m.Progress) * ease;
                    }
                    if ((st.Flags & SkyjackNetFlags.Spin) != 0 && (m.Flags & SkyjackNetFlags.Spin) == 0 && m.Spin < 90) m.Spin = SpinTurn; // somebody else cut them
                    m.Vel = st.Velocity; m.Flags = st.Flags; m.Raw = st.Position;
                    if ((st.Flags & SkyjackNetFlags.Finished) != 0 && m.Finish < 0 && st.Finish >= 0 && st.Finish <= racers.ClosedAt) { m.Finish = st.Finish; PhotoFinish(m); }
                }
                // The friend's body rides where the ribbon and the name are: 25 plain positions a second are too few at this speed (0.5.2).
                if (m.Seen && (racingNow || phase == Phase.Countdown)) loop.LanSession?.CarryFriend(m.Actor, transform.position + m.Pos, m.Spin);
                racers.HumanState(m.Human, m.Seen, m.Seen && m.Finish < 0 && racingNow && m.Vel.sqrMagnitude > 36, m.Progress, m.Pos, m.Vel);
                RemoteDress(m, dt);
            }
        }

        // A friend crossed the line right behind you.
        void PhotoFinish(Remote m)
        {
            if (!Complete || dnf || !(m.Finish > Seconds) || m.Finish - Seconds >= .5f || ProgressionRuntime.Service == null) return;
            ProgressionRuntime.Service.Profile.AddCounter("photo_finishes", 1); ProgressionRuntime.Service.SewPatches(); ProgressionRuntime.Save();
            FlashLabel("PHOTO FINISH", 2.2f); SpeedModifierBus.RaiseSfx("star", Vector3.zero, .9f);
        }

        void RemoteDress(Remote m, float dt)
        {
            Vector3 head = Eye;
            Vector3 at = m.Pos + Vector3.up * .9f;
            Vector3 look = at - head;
            float d = look.magnitude;
            bool show = m.Seen && d < 220 && d > 2;
            if (m.Tag.gameObject.activeSelf != show) m.Tag.gameObject.SetActive(show);
            if (show)
            {
                m.Tag.transform.localPosition = at + Vector3.up * (d * .015f);
                m.Tag.transform.localRotation = Quaternion.LookRotation(look);
                m.Tag.transform.localScale = Vector3.one * (Mathf.Clamp(d / 10f, .6f, 9f) * SkyjackRacers.TagSize);
                if (m.TagPlace != m.Place) { m.TagPlace = m.Place; m.Tag.text = m.Place + " " + m.Name; }
                Color ink = (m.Flags & SkyjackNetFlags.Slow) != 0 ? Color.white : m.Ink;
                if (m.Tag.color != ink) m.Tag.color = ink;
            }
            // A short ribbon from the body, white at the root and the pilot's colour behind.
            m.TrailClock += dt;
            if (m.TrailClock >= .05f || m.TrailCount == 0)
            {
                m.TrailClock = 0;
                for (int k = m.Trail.Length - 1; k > 0; k--) m.Trail[k] = m.Trail[k - 1];
                m.TrailCount = Mathf.Min(m.Trail.Length, m.TrailCount + 1);
            }
            m.Trail[0] = m.Pos - Vector3.up * .9f;
            if (!m.Seen || phase != Phase.Race || m.TrailCount < 2 || m.Vel.sqrMagnitude < 25) { m.TrailMesh.Clear(); return; }
            var B = Builder;
            float width = (m.Flags & SkyjackNetFlags.Warp) != 0 ? 1.9f : .8f;
            for (int k = 0; k < m.TrailCount - 1; k++)
            {
                Vector3 a = m.Trail[k], b = m.Trail[k + 1];
                Vector3 side = Vector3.Cross(Vector3.up, b - a);
                if (side.sqrMagnitude < 1e-6f) continue;
                side.Normalize();
                float w0 = width * (1 - k / (float)m.TrailCount), w1 = width * (1 - (k + 1) / (float)m.TrailCount);
                B.Quad(a - side * w0, a + side * w0, b + side * w1, b - side * w1, k < 2 ? 0xfff6db : m.Colour, 1 - .3f * k / m.TrailCount);
            }
            B.Into(m.TrailMesh);
        }

        // ---------------------------------------------------------------- events
        void NetSend(Kind kind, byte racer, byte target, ushort id, Vector3 at, Vector3 dir, float value)
        {
            var e = new SkyjackNetEvent { Kind = kind, Racer = racer, Target = target, Id = id, Time = net.RaceTime, At = at, Dir = dir, Value = value };
            net.Send(in e);
        }

        // Presentation events about you (Bonk: id = hazard site; Gold/Clang: id = gold ring).
        void NetSelf(Kind kind, int id)
        {
            if (net == null) return;
            NetSend(kind, net.OwnSlot, 255, (ushort)Mathf.Max(0, id), Eye, Vector3.zero, 0);
        }

        void NetFinished()
        {
            NetSend(Kind.Finish, net.OwnSlot, 255, 0, Eye, Vector3.zero, Seconds);
            net.ReportResult(net.OwnSlot, Seconds);
        }

        // True if this event was already handled (reliable transport should never repeat one; this guards double-apply).
        bool Seen(in SkyjackNetEvent e, bool accept)
        {
            if (e.Kind != Kind.Hit && e.Kind != Kind.MineHit && e.Kind != Kind.Fire && e.Kind != Kind.Mine && e.Kind != Kind.Finish) return false;
            ulong key = (ulong)e.Kind | (ulong)e.Racer << 8 | (ulong)e.Target << 16 | (ulong)e.Id << 24 | (accept ? 1UL : 0UL) << 40;
            if (e.Kind == Kind.Finish) key = (ulong)e.Kind | (ulong)e.Racer << 8;
            for (int i = 0; i < seen.Length; i++) if (seen[i] == key) return true;
            seen[seenNext] = key; seenNext = (seenNext + 1) % seen.Length;
            return false;
        }

        void NetReceive()
        {
            byte own = net.OwnSlot;
            while (net.TryReceive(out SkyjackNetEvent e))
            {
                bool accept = e.Kind == Kind.Hit && e.Dir.y > .5f;
                if (Seen(e, accept)) continue;
                EventsIn++;
                Racer bot = racers.BotBySlot(e.Racer);
                switch (e.Kind)
                {
                    case Kind.Fire: if (!net.IsHost || bot == null) racers.NetFire(e); break;
                    case Kind.Mine: if (!net.IsHost) racers.NetMine(e); break;
                    case Kind.Hit: NetHit(e, accept, bot); break;
                    case Kind.MineHit:
                        racers.KillShot(e.Id, true);
                        break;
                    case Kind.Bonk:
                        if (bot != null) { if (!net.IsHost) racers.NetBonk(bot, e.Id); }
                        else
                        {
                            var m = RemoteBySlot(e.Racer);
                            if (e.Id < world.Hazards.Count) world.HazardStruck(e.Id, m != null ? m.Pos : e.At, false);
                            if (m != null) racers.BurstAt(m.Pos, m.Vel * .5f);
                        }
                        break;
                    case Kind.Gold:
                    case Kind.Clang:
                        if (bot != null) { if (!net.IsHost) racers.NetGold(bot, e.Kind == Kind.Clang); }
                        else if (e.Kind == Kind.Gold) { music.PlayAt(SkyjackVoice.Bell, 69, .45f, transform.position + e.At); music.PlayAt(SkyjackVoice.Bell, 76, .45f, transform.position + e.At); }
                        else music.PlayAt(SkyjackVoice.Hat, 60, .8f, transform.position + e.At);
                        break;
                    case Kind.Finish:
                        if (e.Value > racers.ClosedAt) break; // after the room closed the race: DNF stands
                        if (bot != null) { if (!net.IsHost && bot.Finish < 0) bot.Finish = e.Value; }
                        else { var m = RemoteBySlot(e.Racer); if (m != null && m.Finish < 0) m.Finish = e.Value; }
                        break;
                    case Kind.Chat:
                        if (bot != null && (e.Target == own || e.Target == 255) && phase == Phase.Race && !Complete) { ChatsHeard++; Say(bot, LineText(bot, e.Id), false); }
                        break;
                    case Kind.Pedal:
                        if (bot == null || !net.IsHost) racers.RunPedal(racers.WhoBySlot(e.Racer), (SkyjackPedal)Mathf.Clamp(e.Id, 0, SkyjackPedals.Kinds - 1), racers.WhoBySlot(e.Target), e.At);
                        break;
                    case Kind.Warp:
                        if (e.Target == own) { var m = RemoteBySlot(e.Racer); RammedBy(m != null ? m.Name : bot != null ? bot.Name : "A PILOT", e.Dir, e.Value); }
                        break;
                    case Kind.Cut:
                        if (e.Target == own) { var m = RemoteBySlot(e.Racer); if (m != null) CutBy(m.Name, e.Dir, e.Value); }
                        break;
                    case Kind.Bump:
                        if (bot != null && e.Target == own) { BumpsTaken++; racers.SetBumpPush(e.Dir); OnCue(bot, Cue.Bump); }
                        break;
                }
            }
        }

        void NetHit(in SkyjackNetEvent e, bool accept, Racer bot)
        {
            byte own = net.OwnSlot;
            Racer targetBot = racers.BotBySlot(e.Target);
            Remote targetHuman = targetBot == null ? RemoteBySlot(e.Target) : null;
            if (accept)
            {
                if (bot != null)
                {
                    // A rival's note landed on a human (they judged it): the rival gets its boost, the note goes.
                    if (net.IsHost) racers.BotShotLanded(bot);
                    racers.KillShot(e.Id, false);
                    if (targetHuman != null) racers.BurstAt(targetHuman.Pos, targetHuman.Vel * .6f);
                    NotesLandedOnHumans++;
                }
                else if (e.Racer == own) HitLanded(targetBot, targetHuman);
                else if (targetBot != null) { if (!net.IsHost) racers.ShowHit(targetBot); }
                else if (targetHuman != null) racers.BurstAt(targetHuman.Pos, targetHuman.Vel * .6f);
                return;
            }
            // A claim: the target's owner decides.
            if (e.Target == own) HitByPilot(e);
            else if (targetBot != null && net.IsHost && targetBot.Immune <= 0 && targetBot.Finish < 0)
            {
                racers.ApplyHit(targetBot, racers.HumanBySlot(e.Racer));
                AcceptsSent++;
                NetSend(Kind.Hit, e.Racer, e.Target, e.Id, targetBot.Position, Vector3.up, .35f);
            }
        }

        // Your claim was accepted: the same reward as hitting a rival offline.
        void HitLanded(Racer targetBot, Remote targetHuman)
        {
            ClaimsAccepted++;
            if (phase != Phase.Race || Complete) return;
            RivalHits++;
            Vector3 v = loop.Rig.MotionVelocity;
            if (boostCooldown <= 0 && v.sqrMagnitude > 25) { Kick(v, HitBoost); boostCooldown = .6f; }
            music.Play(SkyjackVoice.Zap, 60, .45f);
            if (targetBot != null) { SpeedHeat.Earn(HeatEvent.RivalHit); /* as OnCue does for whoever plays alone or is the host: until 0.5.4 a guest earned half */ if (Random.value < .6f) Chat(targetBot, Cue.HitByYou, false); }
            else if (targetHuman != null) FlashLabel("HIT " + targetHuman.Name, 1.2f);
        }

        // Another human's bullet hit you (their claim): 40% of your speed, unless you are still shielded from a hit.
        void HitByPilot(in SkyjackNetEvent e)
        {
            if (phase != Phase.Race || Complete || !airborne || racers.PlayerShielded) return;
            var shooter = RemoteBySlot(e.Racer);
            Vector3 v = loop.Rig.MotionVelocity;
            float loss = Mathf.Clamp(e.Value > 0 ? e.Value : .4f, 0, .6f);
            if (!Hurt(loss)) return;
            HitsTaken++; HumanHitsTaken++;
            racers.ShieldPlayer(2.5f);
            racers.BurstAt(Eye + loop.Rig.Head.transform.forward * 2.5f, v * .6f);
            music.Play(SkyjackVoice.Sour, 60, .7f);
            music.Play(SkyjackVoice.Crash, 60, .45f);
            slowUntil = Seconds + 1.5f;
            FlashLabel("HIT BY " + (shooter != null ? shooter.Name : "A PILOT"), 1.6f);
            AcceptsSent++;
            NetSend(Kind.Hit, e.Racer, net.OwnSlot, e.Id, Eye, Vector3.up, loss);
        }

        // Your bullet (race-root segment): a rival it hit (racers.Shoot already judged it), else the nearest other human.
        void NetBullet(Vector3 a, Vector3 b, Racer hit, float damage)
        {
            if (hit != null)
            {
                // Host: already applied (it owns the rivals), so this is the accept others show. Guest: a claim.
                if (net.IsHost) NetSend(Kind.Hit, net.OwnSlot, hit.Slot, ++shotSeq, hit.Position, Vector3.up, .35f);
                else { ClaimsSent++; NetSend(Kind.Hit, net.OwnSlot, hit.Slot, ++shotSeq, hit.Position, Vector3.zero, .35f); }
                return;
            }
            // Each other human is tested along the stretch from their last received position to where they are shown now
            // (extrapolated), so latency between the two never hides them; their presence avatar sits somewhere on it.
            int best = -1; float bestD = HumanHitRadius;
            for (int k = 0; k < remoteCount; k++)
            {
                if (!RemoteRacing(k)) continue;
                var m = remotes[k];
                for (int j = 0; j <= 3; j++)
                {
                    float d = SkyjackRacers.SegmentDistance(a, b, Vector3.Lerp(m.Raw, m.Pos, j / 3f) - Vector3.up * .4f);
                    if (d < bestD) { bestD = d; best = k; }
                }
            }
            if (best < 0) return;
            var target = remotes[best];
            // Your own gun: they are slowed once they have taken as much as one plain CX4 hit (SkyjackRacers.PlainHit).
            if (damage >= 0)
            {
                long id = loop.Gameplay.LocalSegmentId;
                if (id != 0 && target.LastBullet == id) return;
                target.LastBullet = id;
                if (Seconds - target.WoundAt > 2) target.Wound = 0;
                target.WoundAt = Seconds; target.Wound += damage;
                if (target.Wound < SkyjackRacers.PlainHit) { racers.BurstAt(target.Pos, target.Vel); return; }
                target.Wound = 0;
            }
            ClaimsSent++;
            racers.BurstAt(target.Pos, target.Vel * .6f);
            NetSend(Kind.Hit, net.OwnSlot, target.Slot, ++shotSeq, target.Pos, Vector3.zero, .4f);
        }

        // ~10 Hz: your state (and, on the host, every rival's).
        void NetPublish(float dt)
        {
            publishClock -= dt;
            if (publishClock > 0) return;
            publishClock = PublishSeconds;
            Vector3 e = Eye;
            float w = T.Wrap(Progress);
            Vector3 local = e - T.At(w);
            byte flags = 0;
            if (Seconds < slowUntil || racers.PlayerShielded || phase == Phase.Race && !airborne) flags |= SkyjackNetFlags.Slow; // a white name: a sword cannot hurt you now (0.5.6: every shield counts)
            if (boostCooldown > 0) flags |= SkyjackNetFlags.Boost;
            if (Complete && !dnf) flags |= SkyjackNetFlags.Finished;
            if (drafting > 0) flags |= SkyjackNetFlags.Draft;
            if (loop.Rig.Jetting) flags |= SkyjackNetFlags.Jet;
            if (SpeedHeat.Warping) flags |= SkyjackNetFlags.Warp;
            if (spin > 0) flags |= SkyjackNetFlags.Spin;
            var st = new SkyjackNetRacerState
            {
                Slot = net.OwnSlot, Progress = Progress, Lat = Vector3.Dot(local, T.Right(w)), Vert = Vector3.Dot(local, T.Up(w)),
                Position = e, Velocity = loop.Rig.MotionVelocity, Flags = flags, Finish = Complete && !dnf ? Seconds : -1, Time = net.RaceTime,
            };
            net.PublishOwn(in st);
            racers.PublishBots(net.RaceTime);
        }

        // ---------------------------------------------------------------- end
        // The host closed the race before you finished.
        void FinishDnf()
        {
            AbandonProgression(); // what you flew still counts
            Complete = true; dnf = true;
            phase = Phase.Done;
            result = "DNF";
            Band?.ClearCampaign();
            Band?.SetRaceClock(hostLeft != null ? Ordinal(Place) : "DNF", "RACE OVER", plan.Course.Title);
            if (hostLeft == null) Band?.Slam("RACE OVER", "the field has finished", Color.yellow, Color.black, 3);
        }

        string hostLeft, stood, stoodRich; // the board of that moment: the band flies on, the result does not
        /// <summary>The host's headset is gone, and with it the room: the race stops as it stands and everybody keeps what they have.</summary>
        internal void HostLeft(string name)
        {
            if (hostLeft != null) return;
            hostLeft = name; Standings(); bool flying = !Complete;
            if (flying) FinishDnf();
            stood = Results(false); stoodRich = Results(true);
            endedHold = Seconds > 0 ? 0 : ResultsSeconds - 3; boardClock = 0;
            Band?.Slam(name + " LEFT", flying ? "the room is closed, and this is how the race stood" : "the room is closed, your result counts", Color.yellow, Color.black, 2.5f);
        }

        bool OnlineDone(float dt, Vector3 eye)
        {
            if (eye.y < world.Floor + 3) RestOnStrip(); // finished and fell: stand on the last pad and watch
            if (net.Ended && !postersShown && net.IsHost && hostLeft == null) Rematch();
            Board(dt, eye);
            if (net.Ended)
            {
                endedHold += dt;
                if (leaving) return true;
                return endedHold > ResultsSeconds;
            }
            return finishHold > NoEndFallback;
        }

        // One tap for the host, right where the results are: the same track again or the next one, for the whole room. The board
        // moves to the left of the posters. Everybody else reads who picks. A MIXTAPE goes on by itself.
        void Rematch()
        {
            postersShown = true; var session = loop.LanSession; var race = session != null && session.Lobby != null ? session.Lobby.Encore : null;
            if (race == null || race.Aborted || SpeedRoomTape.On) return;
            var cards = new List<SpeedPosters.Card>(); choices.Clear();
            Add(cards, Paper("AGAIN", plan.Course.Title + "\nEverybody, once more", ZineTheme.Gold, null, plan.Tonight != null ? "TONIGHT" : null), () => { if (!SpeedRoomRaces.Again(session, race)) Leave(null); });
            var next = SpeedRoomRaces.After(plan.Course); string lack = next == null ? null : SpeedRoomRaces.LackLine(next);
            if (next != null) Add(cards, Paper(next.Title, lack ?? next.Tagline, ZineTheme.Pink, null, "NEXT TRACK"), () => { if (!SpeedRoomRaces.Next(session, race)) Leave(null); });
            Add(cards, Paper("ROOM", "Back to the wall with everybody", Color.white), () => Leave(null));
            float left = Mathf.Max(3, ResultsSeconds - endedHold - .3f);
            posters = SpeedPosters.Show(loop.Rig, loop.Gameplay, cards, i => { if (i >= 0 && i < choices.Count) choices[i](); }, null, left, cards.Count - 1, "sticker_slap", "again");
            if (board == null) Board(0, Eye);
            const float Beside = .56f; board.SetParent(posters.Aside(2.7f * Beside, 2.05f * Beside), false); board.localPosition = Vector3.zero; board.localRotation = Quaternion.identity; board.localScale = Vector3.one * Beside; boardAside = true;
        }
        bool boardAside;

        // A results card held 3.4 m in front of you (locked to your eye so it stays readable at race speed; only the
        // direction it sits in eases after your head), refreshed twice a second.
        void Board(float dt, Vector3 eye)
        {
            Vector3 fwd = loop.Rig.Head.transform.forward; fwd.y = 0;
            fwd = fwd.sqrMagnitude > 1e-3f ? fwd.normalized : T.Forward(Progress);
            bool first = board == null;
            if (first)
            {
                var B = Builder;
                B.Carve = 0;
                B.Box(new Vector3(0, -.05f, .06f), new Vector3(2.7f, 2.05f, .05f), 0x142138);
                B.Box(new Vector3(0, .86f, .03f), new Vector3(2.7f, .24f, .04f), 0xffc229);
                board = B.Bake("Results board", Vector3.zero);
                boardText = ZineText.Create(board, "Results", "", ZineFont.BarlowBold, 1.9f, 3.4f, ZineTheme.Toner, 2.45f,
                    TextAlignmentOptions.TopLeft, false, 1.92f);
                boardText.richText = true; // column stops and your row's colour; names are sanitised at setup
                boardText.transform.localPosition = new Vector3(0, -.06f, 0);
                boardText.color = Color.white;
                boardClock = 0;
                boardDir = fwd;
            }
            if (!boardAside)
            {
                boardDir = Vector3.Slerp(boardDir, fwd, 1 - Mathf.Exp(-dt * 3));
                board.localPosition = eye + boardDir * 3.4f + Vector3.up * .1f;
                board.localRotation = Quaternion.LookRotation(board.localPosition - eye);
            }
            boardClock -= dt;
            if (boardClock <= 0)
            {
                boardClock = .5f;
                string text = Results(true);
                if (boardText.text != text) boardText.text = text;
            }
        }

        // One line per racer in place order: place, name, time (or DNF once the race is closed, "racing" before).
        public string ResultsText => Results(false);

        string Results(bool rich)
        {
            if (stoodRich != null) return rich ? stoodRich : stood;
            var sb = boardBuilder;
            sb.Length = 0;
            sb.Append(hostLeft != null ? plan.Course.Title + "   AS IT STOOD" : net != null && net.Ended ? plan.Course.Title + " RESULTS" : plan.Course.Title + "   WAITING FOR THE FIELD");
            int n = 0;
            for (int place = 1; place <= orderCount + 1; place++)
            {
                bool you = place == Place;
                if (!you && n >= orderCount) break;
                sb.Append('\n');
                if (rich && you) sb.Append("<color=#ffc229>");
                sb.Append(place).Append(rich ? "<pos=11%>" : "   ");
                if (you) sb.Append("YOU").Append(rich ? "<pos=64%>" : "   ").Append(dnf ? hostLeft != null ? LapOf(Progress) : "DNF" : Complete ? Clock(Seconds) : "racing");
                else
                {
                    var o = order[n++];
                    sb.Append(o.Bot != null ? o.Bot.Name : remotes[o.Remote].Name).Append(rich ? "<pos=64%>" : "   ");
                    sb.Append(o.Finish >= 0 ? Clock(o.Finish) : hostLeft != null ? LapOf(o.Progress) : net != null && net.Ended ? "DNF" : "racing");
                }
                if (rich && you) sb.Append("</color>");
            }
            if (rich && hostLeft != null) sb.Append("\n<color=#ff7fa8>").Append(hostLeft).Append(" LEFT. THE ROOM IS CLOSED</color>");
            else if (rich && net != null && net.Ended && !net.IsHost && !SpeedRoomTape.On) sb.Append("\n<color=#ff7fa8>").Append(net.Roster.Count > 0 ? SpeedRoom.Clean(net.Roster[0].Name, 14).ToUpperInvariant() : "THE HOST").Append(" PICKS THE NEXT RACE</color>");
            return sb.ToString();
        }

        string LapOf(float progress) => "LAP " + Mathf.Clamp(1 + Mathf.FloorToInt(Mathf.Max(0, progress) / T.Length), 1, Laps);

        // ---------------------------------------------------------------- test surface (editor smoke)
        public bool Online => net != null;
        public bool ResultsShowing => board != null && board.gameObject.activeInHierarchy;
        public Vector3 ResultsBoardPosition => board != null ? board.position : Vector3.zero;
        public int RemoteCount => remoteCount;
        public string RemoteName(int k) => remotes[k].Name;
        public float RemoteFinish(int k) => remotes[k].Finish;
        public Vector3 RemotePosition(int k) => transform.position + remotes[k].Pos;
        public bool RemoteInRace(int k) => RemoteRacing(k);
        public bool RemoteGone(int k) => remotes[k].Gone;
        public int RemotePlace(int k) => remotes[k].Place;
        public int OnlineDistinctMarks => racers.DistinctMarks;
        public int OnlineHumansFiredAt { get { int n = 0; for (int k = 0; k < racers.HumanCount; k++) if (racers.FiredAtHuman[k] > 0) n++; return n; } }
        public int OnlineClaimsAccepted => ClaimsAccepted;
        public int OnlineHumanHitsTaken => HumanHitsTaken;
        public int ShotsAtYou => racers.ShotsAtPlayer;
        public bool Dnf => dnf;
        // Results in place order: "name=seconds" (seconds -1 = DNF/racing), you as YOU.
        public string[] ResultEntries
        {
            get
            {
                var list = new string[orderCount + 1];
                int n = 0, i = 0;
                for (int place = 1; place <= orderCount + 1; place++)
                {
                    if (place == Place) { list[i++] = "YOU=" + (dnf || !Complete ? -1 : Seconds).ToString("0.0"); continue; }
                    if (n >= orderCount) break;
                    var o = order[n++];
                    list[i++] = (o.Bot != null ? o.Bot.Name : remotes[o.Remote].Name) + "=" + o.Finish.ToString("0.0");
                }
                return list;
            }
        }
        public string OnlineSummary
        {
            get
            {
                var sb = new StringBuilder();
                sb.Append("humans=").Append(racers.HumanCount).Append(" rivals=").Append(racers.All.Count).Append(" marks=");
                for (int i = 0; i < racers.All.Count; i++) sb.Append(i > 0 ? "," : "").Append(racers.All[i].Name).Append('>').Append(racers.All[i].BaseMark);
                sb.Append(" firedAt=");
                for (int k = 0; k < racers.HumanCount; k++) sb.Append(k > 0 ? "," : "").Append(racers.FiredAtHuman[k]);
                sb.Append(" claimsSent=").Append(ClaimsSent).Append(" claimsAccepted=").Append(ClaimsAccepted).Append(" acceptsSent=").Append(AcceptsSent)
                  .Append(" hitByHumans=").Append(HumanHitsTaken).Append(" cuts=").Append(Cuts).Append(" spunOut=").Append(SpinOuts).Append(" notesOnHumans=").Append(NotesLandedOnHumans)
                  .Append(" bumpsSent=").Append(racers.BumpsSent).Append(" bumpsTaken=").Append(BumpsTaken).Append(" chatsSent=").Append(racers.ChatsSent)
                  .Append(" chatsHeard=").Append(ChatsHeard).Append(" botFinishes=").Append(racers.BotFinishesSent).Append(" eventsIn=").Append(EventsIn);
                return sb.ToString();
            }
        }
    }
}
#endif
