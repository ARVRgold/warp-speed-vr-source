#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Speed.AllNighter;
using Ashfall.Integration.Playable.Speed.Boss;
using Ashfall.Integration.Playable.Speed.SkyRoads;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// BOOTLEG (0.3.0 spec 5.3): one master tape. It scores for whoever holds it and moves fast; their road turns gold and carries
    /// everybody else after them. Hold it in the hand without the gun, throw it, catch it, knock it out of somebody's hands.
    /// This owns the tape (with friends the host's does, SpeedBootleg.Room.cs). The match's own score sheet keeps the points.
    /// </summary>
    public sealed partial class SpeedBootleg : MonoBehaviour
    {
        internal struct Runner { public string Id; public int Team, Bot; public Vector3 Feet, Velocity, Hand; public bool Up, Riding; }
        struct Dot { public Vector3 At; public float Born; }
        struct Order_ { public bool On, Urgent; public Vector3 At; public float Arrive; }

        const string You = "player";
        const float Beat = .5f, Gravity = 15f, Reach = 2.5f, Catch = 3.4f, HomeAfter = 16f, Spacing = 1.6f, TrailLife = 11f, HoldToAim = .16f; const int MaxTrail = 260;
        internal static readonly Color Gold = new Color(1f, .73f, .13f), Foe = new Color(1f, .22f, .20f), Friend = new Color(.16f, .90f, .78f);

        public static SpeedBootleg Active { get; private set; }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() { Active = null; }
        /// <summary>The tape is in your hand.</summary>
        public static bool Yours { get { return Active != null && Active.holder == You; } }
        /// <summary>This hand is busy with it.</summary>
        public static bool InHand(int hand) { return Yours && Active.offHand == hand; }
        internal static bool HeldBy(string id) { return Active != null && id != null && Active.holder == id; }

        R23PlayableLoop loop; R24PlayableMatchRules rules; SpeedProp tape; Transform paper; TextMeshPro tagText; string tagSaid; SpeedMark markLoose, markFoe, markFriend;
        readonly List<Runner> runners = new List<Runner>(); readonly List<Dot> trail = new List<Dot>(); int trailBase; readonly List<Vector3> spots = new List<Vector3>(); readonly Order_[] orders = new Order_[R26BotRuntime.MaximumBots];
        string holder, last, blocked; int holderTeam = -1, holderBot = -1, lastBot = -1, offHand; float blockedFor, beat, held, slow, idle, clock, spin, orderAt, chaserAt, saidAt = -99f, voiceAt = -99f, aimFor, emptyFor, taught; bool home, wide, aiming, wasDown; int points;
        Vector3 at, velocity, handAt, handSpeed; float need = 20f; readonly RoadHitch hitch = new RoadHitch();

        internal bool Loose { get { return holder == null; } }
        internal bool AtHome { get { return holder == null && home; } }
        internal Vector3 At { get { return at; } }
        internal Vector3 HolderVelocity { get { return velocity; } }
        internal string Holder { get { return holder; } }
        internal float Need { get { return need; } }
        internal bool Wide { get { return wide; } }
        internal int Carried { get { return points; } }
        internal bool OnTheirRoad { get { return hitch.On; } }
        SpeedNightFx Fx { get { return SpeedNightFx.Need(loop.Rig.Head.transform, loop.transform); } }

        /// <summary>You took another gun from the rack: the same match, not a new one.</summary>
        internal static void KitChanged(R24PlayableMatchRules old, R24PlayableMatchRules next) { if (Active != null && ReferenceEquals(Active.rules, old)) Active.rules = next; }
        internal static void Step(R23PlayableLoop loop, float dt, bool playing, bool live, int offHand)
        {
            var rules = playing ? loop.ActualMatchRules : null; bool on = rules != null && rules.Bootleg && (loop.LanRoundBound ? RoomOpen() : loop.OfflineScores != null && !loop.OfflineScores.Finished); if (rules != null && !rules.Bootleg) LastCarried = -1;
            if (Active != null && (!on || !ReferenceEquals(Active.rules, rules))) { var old = Active; Active = null; old.Close(); }
            if (!on) return; if (Active == null) { Active = new GameObject("BOOTLEG").AddComponent<SpeedBootleg>(); Active.transform.SetParent(loop.transform, false); Active.Open(loop, rules); }
            Active.offHand = offHand; Active.Tick(dt, live);
        }

        void Open(R23PlayableLoop owner, R24PlayableMatchRules with)
        {
            loop = owner; rules = with; OpenRoom(); LastCarried = 0; if (loop.OfflineScores != null) loop.OfflineScores.TapeOnly = true; var forge = loop.Map.ForgeGameplay; wide = forge == null || !forge.Close; need = wide ? 20f : 12f;
            tape = SpeedProps.Create("bootleg_tape", transform); tape.Tint(new Color32(0xB8, 0x0F, 0x2A, 0xFF), new Color32(0xFF, 0xB2, 0x3E, 0xFF)); BuildTag();
            markLoose = SpeedMark.Create(transform, "TAPE", Gold); markFoe = SpeedMark.Create(transform, "GET IT", Foe); markFriend = SpeedMark.Create(transform, "OURS", Friend);
            SpeedVoice.Preload("mc_tape_loose", "mc_tape_taken"); if (!Mirror) { Homes(); Home(true); } chaserAt = 5f; Say("BOOTLEG", "ONE TAPE. HOLD IT AND FLY.", true, true); Debug.Log("BOOTLEG open on " + loop.Map.MapId + " homes=" + spots.Count + " need=" + need);
        }
        void Close()
        {
            CloseRoom();             if (loop != null && loop.OfflineScores != null) loop.OfflineScores.TapeOnly = false; hitch.Drop(); if (loop != null) SpeedModifierBus.RaiseSfx("stop:groove_ride", Vector3.zero, 0f);
            var bots = R26BotRuntime.Active; if (bots != null) for (int i = 0; i < bots.BodyCount; i++) if (bots.PuppetOf(i) is Courier || bots.PuppetOf(i) is Chaser) bots.Detach(i); Destroy(gameObject);
        }
        void OnDestroy() { CloseRoom(); tape?.Dispose(); if (ReferenceEquals(Active, this)) Active = null; }

        // ---- who is here

        void Gather()
        {
            runners.Clear(); var g = loop.Gameplay; var hand = offHand == 0 ? loop.Rig.LeftHandWorld : loop.Rig.RightHandWorld;
            runners.Add(new Runner { Id = You, Team = rules.Teams > 0 ? loop.LocalMatchTeam : -1, Bot = -1, Feet = loop.Rig.FeetWorld, Velocity = loop.Rig.MotionVelocity, Hand = hand, Up = g.Health > 0f });
            if (room) GatherRoom(); var bots = Mirror ? null : R26BotRuntime.Active; if (bots == null) return; for (int i = 0; i < bots.BodyCount; i++) { Runner r; if (bots.ReadRunner(i, out r)) runners.Add(r); }
        }
        bool Find(string id, out Runner found) { foreach (var r in runners) if (r.Id == id) { found = r; return true; } found = default(Runner); return false; }
        bool Foes(string a, int teamA, string b, int teamB) { return rules.Teams > 0 ? teamA != teamB : a != b; }
        internal bool FoeHolds(int bot) { Runner r; return holder != null && Find("botmove/" + bot, out r) && Foes(r.Id, r.Team, holder, holderTeam); }
        bool YourSide { get { return holder == You || holder != null && rules.Teams > 0 && holderTeam == loop.LocalMatchTeam; } }

        // ---- where it waits

        /// <summary>Good places near the middle: floor, headroom and a view.</summary>
        void Homes()
        {
            Gather(); Vector3 mid = Vector3.zero; foreach (var r in runners) mid += r.Feet; mid /= Mathf.Max(1, runners.Count); var b = loop.Map.Bounds; Vector3 centre = b.center; centre.y = mid.y; spots.Clear(); Vector3 round = Vector3.Lerp(mid, centre, .45f);
            for (int i = 0; i < 26 && spots.Count < 7; i++)
            {
                float far = Mathf.Min(wide ? 70f : 26f, Mathf.Min(b.extents.x, b.extents.z) * .55f); Vector3 p; if (!BotPuppet.Spot(loop, round, i < 3 ? 0f : far * .25f, i < 3 ? far * .35f : far, i * 67f, out p, wide ? 5f : 2.3f)) continue;
                bool near = false; foreach (var s in spots) if ((s - p).sqrMagnitude < (wide ? 144f : 36f)) near = true; if (!near) spots.Add(p);
            }
            if (spots.Count == 0) spots.Add(mid);
        }
        void Home(bool first)
        {
            Vector3 best = spots[0]; float score = float.NegativeInfinity; foreach (var s in spots) { float n = Random.Range(0f, 14f); if (!first) n += Mathf.Min(50f, Vector3.Distance(s, at)) * .5f; else n -= Spread(s); if (n > score) { score = n; best = s; } }
            holder = null; holderBot = -1; holderTeam = -1; home = true; at = best + Vector3.up * 1.25f; velocity = Vector3.zero; idle = 0f; blocked = null; Cut(); Share(Why.Home); if (!first) { Say("THE TAPE IS BACK", "SOMEWHERE ELSE", true); Fx.Ring(at, Vector3.up, 6f, Gold, .6f); }
        }
        /// <summary>How much nearer it is to one side than to the other.</summary>
        float Spread(Vector3 s) { float a = 999f, b = 999f; foreach (var r in runners) { float d = Vector3.Distance(r.Feet, s); if (r.Team == loop.LocalMatchTeam || r.Id == You) a = Mathf.Min(a, d); else b = Mathf.Min(b, d); } return Mathf.Abs(a - b); }

        // ---- the round

        void Tick(float dt, bool live)
        {
            if (!(dt > 0f)) return; clock += dt; blockedFor -= dt; Gather(); Hand(dt); if (room) StepRoom(dt, live); if (!known) { tape.Root.gameObject.SetActive(false); return; }
            if (!tape.Root.gameObject.activeSelf) tape.Root.gameObject.SetActive(true); if (holder != null) Hold(dt, live); else Fly(dt, live);
            if (!Mirror) Rally(dt); Ram(live); Show(dt, live); Carry(dt, live); if (live) Aim(dt); else { aiming = false; wasDown = true; }
        }

        void Hand(float dt)
        {
            Vector3 now = loop.transform.InverseTransformPoint(offHand == 0 ? loop.Rig.LeftHandWorld : loop.Rig.RightHandWorld) - loop.transform.InverseTransformPoint(loop.Rig.FeetWorld);
            Vector3 raw = loop.transform.TransformVector(now - handAt) / dt; handAt = now; handSpeed = Vector3.Lerp(handSpeed, raw.sqrMagnitude < 900f ? raw : Vector3.zero, 1f - Mathf.Exp(-22f * dt));
        }

        void Hold(float dt, bool live)
        {
            Runner r; if (!Find(holder, out r) || !r.Up) { if (Mirror) return; Lose(velocity * .45f + Vector3.up * 5.5f, null); Tell("mc_tape_loose"); return; }
            held += dt; at = r.Hand; velocity = r.Velocity; float speed = velocity.magnitude, want = r.Bot >= 0 && !r.Riding && !wide ? 4f : need; if (trail.Count == 0 || (trail[trail.Count - 1].At - r.Feet).sqrMagnitude > Spacing * Spacing) trail.Add(new Dot { At = r.Feet, Born = clock });
            while (trail.Count > MaxTrail || trail.Count > 0 && clock - trail[0].Born > TrailLife) { trail.RemoveAt(0); trailBase++; }
            if (speed >= want && (live || r.Id != You)) { slow = 0f; beat += dt; while (beat >= Beat) { beat -= Beat; Score(r); } } else { slow += dt; beat = Mathf.Min(beat, Beat * .5f); }
        }
        void Score(Runner r)
        {
            int n = SpeedRush.On ? 2 : 1; if (loop.OfflineScores != null) loop.OfflineScores.Award(r.Id, n, loop.MatchClock); else if (room && !Mirror) SpeedRoom.Lobby.AwardClub(Wire(r.Id), n); if (r.Id != You) return; points += n; LastCarried = points;
            SpeedModifierBus.RaiseSfx("heat_step", Vector3.zero, .26f); Buzz(offHand, .22f, .04f);
        }

        void Fly(float dt, bool live)
        {
            idle += dt; Vector3 before = at;
            if (!home)
            {
                float left = dt; velocity += Vector3.down * Gravity * dt;
                for (int k = 0; k < 3 && left > 0f; k++)
                {
                    Vector3 go = velocity * left; float l = go.magnitude; RaycastHit hit; if (l < .0005f) break;
                    if (!Physics.SphereCast(at, .24f, go / l, out hit, l, BotPuppet.World, QueryTriggerInteraction.Ignore) || hit.distance <= 0f && Vector3.Dot(go, hit.normal) >= 0f) { at += go; break; }
                    at += go / l * Mathf.Max(0f, hit.distance - .01f); left *= 1f - Mathf.Clamp01(hit.distance / l); float hard = -Vector3.Dot(velocity, hit.normal); velocity = Vector3.Reflect(velocity, hit.normal); velocity -= hit.normal * Vector3.Dot(velocity, hit.normal) * .5f; velocity *= hit.normal.y > .5f ? .72f : .8f;
                    if (hard > 3f) SpeedModifierBus.RaiseSfx("sticker_slap", at, Mathf.Clamp01(hard / 14f)); if (hit.normal.y > .5f && hard < 1.6f) { velocity = Vector3.zero; break; }
                }
                float pool; if (loop.Map.IsBelowFallFailsafe(at.y) || loop.Map.WaterAt(at, .5f, out pool) && idle > 3f || idle > HomeAfter) { if (Mirror) { velocity = Vector3.zero; return; } Home(false); return; }
            }
            // Whoever touches it has it. A throw comes a little further into the hands of a friend.
            float best = float.MaxValue; Runner who = default(Runner);
            foreach (var r in runners)
            {
                if (room && r.Id != You && (Mirror || r.Bot < 0)) continue; // friends say so themselves
                if (!r.Up || r.Id == You && !live || r.Id == blocked && blockedFor > 0f) continue; Vector3 chest = r.Feet + Vector3.up * 1.05f, d = at - before; float t = d.sqrMagnitude < .0001f ? 1f : Mathf.Clamp01(Vector3.Dot(chest - before, d) / d.sqrMagnitude), far = Vector3.Distance(before + d * t, chest);
                bool pass = last != null && r.Id != last && !home && velocity.sqrMagnitude > 36f; if (r.Id == You) far = Mathf.Min(far, Mathf.Min(Vector3.Distance(at, loop.Rig.LeftHandWorld), Vector3.Distance(at, loop.Rig.RightHandWorld)) + .6f); if (far < (pass ? Catch : Reach) && far < best) { best = far; who = r; }
            }
            if (best < float.MaxValue) { if (Mirror) Touch(); else Take(who); }
        }

        void Take(Runner r, string shut = null, float shutFor = 0f)
        {
            string from = last; int fromTeam = lastTeam; bool steal = from != null && Foes(from, fromTeam, r.Id, r.Team), caught = from != null && from != r.Id && !steal && !home && idle < 4f; holder = r.Id; holderTeam = r.Team; holderBot = r.Bot; home = false; held = beat = slow = idle = 0f; blocked = shut; blockedFor = shutFor; aiming = false; Cut();
            if (r.Id != You) lastBot = RoadOf(r.Id, r.Bot); last = r.Id; lastTeam = r.Team; at = r.Hand; velocity = r.Velocity; chaserAt = clock + (wide ? 3.6f : 2f); Fx.Star(at, 3.2f, Gold, .3f); Fx.Ring(at, Vector3.up, 3.4f, Gold, .4f);
            if (r.Id == You) { if (steal && room) { Steals++; SpeedHeat.Earn(HeatEvent.SpeedKill); loop.Rig.TopUpSkyjackPack(.7f); SpeedModifierBus.RaiseSfx("momentum_hit", Vector3.zero, 1f); } points_ = points; SpeedModifierBus.RaiseSfx("groove_lock", Vector3.zero, 1f); Buzz(offHand, .8f, .12f); if (caught) Say("GOOD HANDS", "NOW FLY", true, true); else if (taught < 2f) { taught++; Say("YOU HAVE IT", wide ? "20 M/S OR MORE SCORES" : "KEEP MOVING TO SCORE", true, true); } else Say(steal ? "STOLEN" : "YOU HAVE IT", null, true, true); }
            else if (YourSide) { SpeedModifierBus.RaiseSfx("groove_lock", at, .7f); Say(NameOf(r.Id) + " HAS IT", "KEEP THEM OFF", true); }
            else { SpeedModifierBus.RaiseSfx("boss_rev", at, .8f); if (from == You && steal) Say("STOLEN", NameOf(r.Id) + " HAS IT. GET IT BACK", false, true); else Say(NameOf(r.Id) + " HAS THE TAPE", "RIDE THE GOLD ROAD", false); if (steal || taught < 1f) Tell("mc_tape_taken"); }
            var bots = R26BotRuntime.Active; if (r.Bot >= 0 && bots != null && wide && !Mirror) Courier.Take(bots, r.Bot); Share(Why.Taken, null, null, from, fromTeam); Debug.Log("BOOTLEG taken by " + r.Id + (steal ? " (stolen)" : caught ? " (caught)" : ""));
        }
        int lastTeam = -1, points_; float passAt;

        /// <summary>Out of the hands, with this speed. shut: who may not have it back right away.</summary>
        void Lose(Vector3 with, string shut, float seconds = .8f, Why why = Why.Dropped)
        {
            string was = holder; holder = null; holderTeam = -1; holderBot = -1; home = false; idle = 0f; velocity = Vector3.ClampMagnitude(with, 60f); blocked = shut; blockedFor = seconds; aiming = false; Cut(); Vector3 up = at + Vector3.up * .15f; if (!Physics.CheckSphere(up, .24f, BotPuppet.World, QueryTriggerInteraction.Ignore)) at = up;
            else { Runner r; if (was != null && Find(was, out r)) at = r.Feet + Vector3.up * 1.1f; }
            Share(why, passTo); passTo = null; Debug.Log("BOOTLEG loose from " + was + " v=" + velocity.magnitude.ToString("0"));
        }
        void Cut() { trailBase += trail.Count + 1; trail.Clear(); }

        /// <summary>A chaser reached whoever has it.</summary>
        internal void Knock(int bot, Vector3 way)
        {
            if (holder == null) return; string was = holder; int team = holderTeam; Vector3 side = Vector3.Cross(Vector3.up, way).normalized * (Random.value < .5f ? -1f : 1f), out_ = velocity * .55f + Vector3.up * 9f + side * 5f, from = at;
            Lose(out_, was, 1.1f, Why.Knocked); var bots = R26BotRuntime.Active; if (was == You) bots.PuppetHit(bot, 14f, from - way * 2f); else if (SpeedRoomRoads.BotIndex(was) < 0) SpeedRoomPlay.Strike("botmove/" + bot, was, 14f, from, (way * .5f + Vector3.up).normalized * 8f); KnockShow(was, team, way);
        }
        void KnockShow(string was, int team, Vector3 way)
        {
            Fx.Star(at, 4f, Foe, .3f); Fx.Ring(at, Vector3.up, 5f, Gold, .5f); SpeedModifierBus.RaiseSfx("momentum_hit", at, 1f); Tell("mc_tape_loose");
            if (was == You) { if (loop.Gameplay.Health > 0f) { if (way != Vector3.zero) SpeedModifierBus.RaiseVelocityImpulse((way * .5f + Vector3.up).normalized, 8f); loop.Rig.TopUpSkyjackPack(.6f); } Say("KNOCKED LOOSE", "GET IT BACK", false, true); }
            else if (rules.Teams > 0 && team == loop.LocalMatchTeam) Say("THEY DROPPED IT", "GO", false); else Say("IT IS LOOSE", "GO", true);
        }

        /// <summary>You ran into the courier at speed: it is yours.</summary>
        internal void Steal(int bot)
        {
            Runner you; if (holderBot != bot || !Find(You, out you) || !you.Up || blocked == You && blockedFor > 0f) return; SpeedModifierBus.RaiseSfx("momentum_hit", at, 1f); SpeedHeat.Earn(HeatEvent.SpeedKill); Fx.Star(at, 5f, Color.white, .25f); var bots = R26BotRuntime.Active; Steals++; Take(you);
            loop.Rig.TopUpSkyjackPack(.7f); bots.PuppetLose(bot, 55f);
        }
        internal static int Steals, Throws, Knocks;
        /// <summary>What you carried in for the match that just ended (the results stub), or -1 when it was not a BOOTLEG.</summary>
        internal static int LastCarried = -1;

        // ---- your throw

        void Aim(float dt)
        {
            float trigger = (offHand == 0 ? loop.Rig.LeftInput : loop.Rig.RightInput).Trigger; bool down = trigger > (aiming ? .35f : .6f);
            if (holder != You) { aiming = false; aimFor = 0f; wasDown = down; return; }
            // The gun hand has no free hand to reload with: an empty gun loads itself, slowly.
            emptyFor = loop.Gameplay.HasWeapon && loop.Gameplay.Ammo <= 0 ? emptyFor + dt : 0f; if (emptyFor > 1.3f) { emptyFor = 0f; if (loop.Gameplay.TopUpActiveGun(1f, 0)) SpeedModifierBus.RaiseSfx("pick_take", Vector3.zero, .6f); }
            if (down && !wasDown) { aiming = true; aimFor = 0f; } wasDown = down; if (!aiming) return; aimFor += dt; if (down) { if (aimFor > HoldToAim) Arc(Launch()); return; }
            aiming = false; if (aimFor < HoldToAim) return; Throw(Launch());
        }
        internal void Throw(Vector3 with) { Throws++; Fx.Star(at, 2f, Gold, .2f); SpeedModifierBus.RaiseSfx("tape_throw", at, .8f); SpeedModifierBus.RaiseSfx("glider_open", at, .5f); Buzz(offHand, .6f, .08f); if (Mirror) SayThrow(at, with); Lose(with, You, .55f, Why.Thrown); }
        Vector3 Launch()
        {
            Transform hand = offHand == 0 ? loop.Rig.Left : loop.Rig.Right; Vector3 way = R23TrackedGripPose.Forward(hand), own = loop.Rig.MotionVelocity; float swing = handSpeed.magnitude;
            // A real throw goes where the arm goes; a still hand throws where it points.
            Vector3 with = swing > 2.4f ? handSpeed / swing * Mathf.Clamp(swing * 5f, 13f, 30f) : way * 19f; float best = Mathf.Cos(17f * Mathf.Deg2Rad); Vector3 dir = with.normalized; Vector3 lead = Vector3.zero; bool found = false;
            if (rules.Teams > 0) foreach (var r in runners) { if (r.Id == You || !r.Up || r.Team != loop.LocalMatchTeam) continue; Vector3 to = r.Feet + Vector3.up * 1.2f - at; float far = to.magnitude; if (far < 3f || far > 75f) continue; float c = Vector3.Dot(to / far, dir); if (c < best) continue; best = c; float t = Mathf.Clamp(far / 27f, .25f, 2.6f); lead = (to + r.Velocity * t) / t + Vector3.up * (.5f * Gravity * t); found = true; }
            return found ? lead : with + own * .85f + Vector3.up * 2.2f;
        }
        void Arc(Vector3 v)
        {
            Vector3 p = at; var fx = Fx; for (int i = 0; i < 9; i++) { Vector3 q = p + v * .11f; v += Vector3.down * Gravity * .11f; RaycastHit hit; if (Physics.Linecast(p, q, out hit, BotPuppet.World, QueryTriggerInteraction.Ignore)) { fx.Beam(p, hit.point, Gold, .03f); fx.Glow(hit.point, .5f, Gold); break; } fx.Beam(p, q, Color.Lerp(Color.white, Gold, i / 5f), .03f * (1f - i * .06f)); p = q; }
        }

        // ---- their throw

        /// <summary>A courier in trouble gives it to a friend who can see them.</summary>
        internal bool Pass(int bot)
        {
            Runner me; if (holderBot != bot || rules.Teams == 0 || clock < passAt || !Find(holder, out me)) return false; float best = 999f; Vector3 with = Vector3.zero; bool you = false; string to_ = null;
            foreach (var r in runners) { if (r.Id == me.Id || !r.Up || r.Team != me.Team) continue; Vector3 to = r.Feet + Vector3.up * 1.2f - at; float far = to.magnitude; if (far < 6f || far > 46f || !BotPuppet.Clear(at + Vector3.up * .5f, r.Feet + Vector3.up * 1.4f)) continue; float n = far * (r.Bot < 0 ? .5f : 1f); if (n >= best) continue; best = n; float t = Mathf.Clamp(far / 24f, .35f, 2f); with = (to + r.Velocity * t) / t + Vector3.up * (.5f * Gravity * t); you = r.Id == You; to_ = r.Id; }
            if (best > 900f) return false; passAt = clock + 14f; string was = holder; passTo = to_; Lose(with, was, 1.4f, Why.Thrown); SpeedModifierBus.RaiseSfx("glider_open", at, .8f); if (you) Say("CATCH", NameOf(was) + " THROWS IT TO YOU", true, true); return true;
        }

        // ---- what the bots do about it

        void Rally(float dt)
        {
            var bots = R26BotRuntime.Active; if (bots == null) return;
            if (clock >= orderAt)
            {
                orderAt = clock + .3f; for (int i = 0; i < orders.Length; i++) orders[i].On = false; Vector3 there = Loose && !home ? at + velocity * .5f : at; Runner h = default(Runner); bool carried = holder != null && Find(holder, out h);
                foreach (var r in runners)
                {
                    if (r.Bot < 0 || r.Bot >= orders.Length || !r.Up || bots.PuppetOf(r.Bot) != null) continue; var o = new Order_ { On = true, At = there, Arrive = 6f };
                    if (Loose) { int nearer = 0; float mine = Vector3.Distance(r.Feet, there); foreach (var q in runners) if (q.Bot >= 0 && q.Bot != r.Bot && q.Up && (rules.Teams == 0 || q.Team == r.Team) && Vector3.Distance(q.Feet, there) < mine) nearer++; o.Urgent = nearer < (rules.Teams == 0 ? 4 : 2); o.Arrive = o.Urgent ? .5f : 9f; }
                    else if (r.Id == holder) { o.Urgent = true; o.Arrive = 2f; o.At = Away(r); }
                    else if (carried) { bool foe = Foes(r.Id, r.Team, h.Id, h.Team); o.At = h.Feet + Vector3.ClampMagnitude(h.Velocity, 40f) * (foe ? 1.6f : .6f); o.Arrive = foe ? 5f : 8f; }
                    orders[r.Bot] = o;
                }
            }
            if (!wide || holder == null || clock < chaserAt) return; chaserAt = clock + 1.1f; int on = 0, want = rules.Teams == 0 ? 2 : holderBot < 0 ? 2 : 1; for (int i = 0; i < bots.BodyCount; i++) if (bots.PuppetOf(i) is Chaser && FoeHolds(i)) on++; if (on >= want) return;
            int best = -1; float near = 130f; foreach (var r in runners) { if (r.Bot < 0 || !r.Up || bots.PuppetOf(r.Bot) != null || !Foes(r.Id, r.Team, holder, holderTeam)) continue; float d = Vector3.Distance(r.Feet, at); if (d < 9f || d >= near || !BikeRider.Fits(r.Feet)) continue; near = d; best = r.Bot; }
            if (best >= 0) Chaser.Take(bots, best);
        }
        Vector3 Away(Runner r)
        {
            Vector3 best = r.Feet; float score = float.NegativeInfinity; foreach (var s in spots) { float n = Mathf.Min(40f, Vector3.Distance(s, r.Feet)) * .4f; foreach (var q in runners) if (q.Up && Foes(q.Id, q.Team, r.Id, r.Team)) n += Mathf.Min(30f, Vector3.Distance(s, q.Feet)) / Mathf.Max(1, runners.Count / 2); if (n > score && (s - r.Feet).sqrMagnitude > 16f) { score = n; best = s; } } return best;
        }
        internal static bool Order(int bot, out Vector3 goal, out float arrive, out bool urgent)
        {
            goal = Vector3.zero; arrive = 6f; urgent = false; if (Active == null || bot < 0 || bot >= Active.orders.Length || !Active.orders[bot].On) return false; var o = Active.orders[bot]; goal = o.At; arrive = o.Arrive; urgent = o.Urgent; return true;
        }

        // ---- the gold road

        /// <summary>The point of the carrier's road nearest to here that is at least so far behind them. Returns its number or -1.</summary>
        internal int TrailNear(Vector3 from, float within, float behind)
        {
            int best = -1; float near = within; float back = 0f; for (int i = trail.Count - 1; i > 0; i--) { back += Vector3.Distance(trail[i].At, trail[i - 1].At); if (back < behind) continue; float d = Vector3.Distance(trail[i - 1].At, from); if (d < near) { near = d; best = trailBase + i - 1; } } return best;
        }
        /// <summary>A point on it, s counted in dots; false when it has faded or is not there yet.</summary>
        internal bool TrailAt(float s, out Vector3 point, out Vector3 way)
        {
            point = way = Vector3.zero; float i = s - trailBase; if (trail.Count < 2 || i < 0f || i >= trail.Count - 1) return false; int a = (int)i; Vector3 p = trail[a].At, q = trail[a + 1].At; point = Vector3.Lerp(p, q, i - a); way = (q - p).normalized; return true;
        }

        void Carry(float dt, bool live)
        {
            float speed = hitch.Step(loop, dt, live && holder != You, 2.7f, 3.2f, lastBot, Pace); if (speed < 0f) return; if (hitch.Fresh && taught < 9f) { taught = 9f; Say("GOLD ROAD", "IT TAKES YOU TO THEM", true, true); }
        }
        float Pace(int bot, Vector3 feet) { var c = R26BotRuntime.Active != null ? R26BotRuntime.Active.PuppetOf(bot) as Courier : null; if (c == null && (!room || holder == null || lastBot != bot)) return 38f; return Mathf.Min(47f, (c != null ? c.Pace : Mathf.Max(21f, velocity.magnitude)) + 9f + Vector3.Distance(at, feet) * .5f); }

        // ---- what you see

        void BuildTag()
        {
            paper = new GameObject("Tape tag").transform; paper.SetParent(transform, false); const float d = .5f; var sheet = TornMesh.Attach(paper, "Paper", TornMesh.Get(new Vector2(.115f, .036f), 23, ZineEdge.Tape, ZineTheme.Gold), ZineMaterials.HudTape, 0f, 1); sheet.name = "Paper";
            tagText = ZineText.Create(paper, "Word", "", ZineFont.Anton, 1.5f, d, ZineTheme.Toner, .11f, TextAlignmentOptions.Center, false, 0f, true); tagText.transform.localPosition = new Vector3(0f, 0f, -.001f); tagText.renderer.sortingOrder = 2; paper.gameObject.SetActive(false);
        }
        const float InHandSize = .46f; static readonly Vector3 StrapTop = new Vector3(-.02f, .362f, .045f); Vector3 hang = Vector3.down, hangGo, wind;
        /// <summary>It hangs from the fist by its strap: it swings when you turn and streams behind you when you are fast.</summary>
        void Swing(Transform hand, float dt)
        {
            Vector3 v = loop.Rig.MotionVelocity, pull = (v - wind) / Mathf.Max(.005f, dt); wind = v; Vector3 goal = (Vector3.down * 9.8f - v * .24f - Vector3.ClampMagnitude(pull, 30f) * .3f - handSpeed * .8f).normalized; dt = Mathf.Min(dt, .04f);
            hangGo += ((goal - hang) * 70f - hangGo * 7.5f) * dt; hang += hangGo * dt; if (hang.sqrMagnitude < .05f) hang = goal; hang.Normalize();
        }
        void Show(float dt, bool live)
        {
            spin += dt; var root = tape.Root; Transform eye = loop.Rig.Head.transform; bool yours = holder == You, scoring = holder != null && slow <= 0f; float pulse = .5f + .5f * Mathf.Sin(clock * (scoring ? 18f : 5f));
            if (yours)
            {
                Transform hand = offHand == 0 ? loop.Rig.Left : loop.Rig.Right; Swing(hand, dt); Vector3 up_ = -hang, along = Vector3.ProjectOnPlane(R23TrackedGripPose.Forward(hand), up_); if (along.sqrMagnitude < .02f) along = Vector3.ProjectOnPlane(eye.forward, up_);
                Quaternion turn = Quaternion.LookRotation(Vector3.Cross(along.normalized, up_), up_); root.SetPositionAndRotation(hand.position - turn * (StrapTop * InHandSize), turn); root.localScale = Vector3.one * InHandSize;
                if (scoring) Fx.Glow(root.position, .22f + .08f * pulse, new Color(1f, .73f, .13f, .5f));
            }
            else
            {
                Runner r; bool carried = holder != null && Find(holder, out r); float size = carried ? 1.5f : 2.1f; Vector3 p = at + (home ? Vector3.up * (.12f * Mathf.Sin(clock * 2.1f)) : Vector3.zero); root.SetPositionAndRotation(p, Quaternion.Euler(carried ? 0f : 12f, clock * (carried ? 90f : 75f), velocity.magnitude * (carried || home ? 0f : 24f) * clock % 360f)); root.localScale = Vector3.one * size;
                Fx.Glow(p, (carried ? 1.5f : 2.2f) + .4f * pulse, new Color(1f, .73f, .13f, .55f)); if (!carried) { Fx.Beam(p + Vector3.up * .5f, p + Vector3.up * (wide ? 60f : 2.2f), new Color(1f, .73f, .13f, .5f), wide ? .5f : .12f); if (Random.value < dt * 5f) Fx.Zap(p, p + Random.onUnitSphere * 1.3f, Gold, .16f, .03f); }
            }
            tape.Turn("Reel", new Vector3(0f, .022f, 0f), Quaternion.identity); tape.Glow(scoring ? .6f + .4f * pulse : .25f, scoring ? .25f * pulse : 0f, scoring ? pulse : 0f);
            paper.gameObject.SetActive(yours); if (yours)
            {
                Vector3 up = (offHand == 0 ? loop.Rig.Left : loop.Rig.Right).position + eye.up * .12f; paper.SetPositionAndRotation(up, Quaternion.LookRotation(up - eye.position, eye.up)); float speed = velocity.magnitude; string say = aiming && aimFor > HoldToAim ? "LET GO" : scoring && points > points_ ? "+" + (points - points_) : Mathf.FloorToInt(speed) + " OF " + Mathf.RoundToInt(need) + " M/S"; if (say != tagSaid) { tagSaid = say; ZineText.Set(tagText, say); }
            }
            bool ours = YourSide; markLoose.gameObject.SetActive(holder == null); markFoe.gameObject.SetActive(holder != null && !ours); markFriend.gameObject.SetActive(holder != null && ours && !yours);
            var mark = holder == null ? markLoose : ours ? markFriend : markFoe; if (!yours) { if (holder != null) mark.Say(ours ? NameOf(holder) : "GET IT"); mark.Step(at + Vector3.up * (holder == null ? 1.1f : 1.7f), eye, 7f); }
        }

        static void Buzz(int hand, float amplitude, float seconds)
        {
            var device = UnityEngine.XR.InputDevices.GetDeviceAtXRNode(hand == 0 ? UnityEngine.XR.XRNode.LeftHand : UnityEngine.XR.XRNode.RightHand); if (device.isValid) device.SendHapticImpulse(0u, amplitude, seconds);
        }
        void Say(string title, string sub, bool good, bool now = false) { if (loop.UI == null || !now && clock - saidAt < 4.5f) return; saidAt = clock; loop.UI.GigSlam(title, sub, good); }
        void Tell(string voice) { if (clock - voiceAt < 9f) return; voiceAt = clock; SpeedVoice.Say(voice, SpeedVoice.Call); }

        // ---- editor tests
        internal string State { get { return (holder ?? (home ? "home" : "loose")) + " at " + at.ToString("F0") + " v=" + velocity.magnitude.ToString("0") + " trail=" + trail.Count + " you=" + points; } }
        internal Vector3 FirstSpot { get { return spots[0]; } }
        internal void Give(int bot) { Runner r; if (Find(bot < 0 ? You : "botmove/" + bot, out r) && r.Up) { if (holder != null) Lose(Vector3.zero, null); Take(r); } }
    }
}
#endif
