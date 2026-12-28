#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed.AllNighter;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// What people in a room do to each other besides shooting. You see who is hot (their hands glow) and who is in WARP (a white
    /// comet with a tail). A WARP that goes through somebody hurts and throws them: whoever flew says so, the host checks it and
    /// takes the health off, and the one who was hit is thrown on their own headset, where their body lives.
    /// </summary>
    public static class SpeedRoomPlay
    {
        const byte AskHit = 1, Shove = 2, AskBlast = 3, Lift = 4;
        const float RamReach = 1.7f, RamAgain = .8f;
        // With riffs in their hands friends hit harder, more often and further away: their road works while they are elsewhere.
        static bool Night { get { return SpeedNight.Active != null; } }
        static float MostHit { get { return Night ? 420f : 90f; } }
        static float MostBlast { get { return Night ? 260f : 160f; } }
        static float BudgetPerSecond { get { return Night ? 900f : 260f; } }
        static float BudgetMost { get { return Night ? 1800f : 520f; } }
        static float HitReach { get { return Night ? 180f : 24f; } }
        const int TailPoints = 6;
        sealed class Other
        {
            internal int Step; internal bool Warp; internal float RammedAt = -10f, Budget = 520f, BudgetAt; internal double ChillUntil;
            internal readonly Vector3[] Tail = new Vector3[TailPoints]; internal int Seen; internal float TailAt;
        }
        static readonly Dictionary<string, Other> others = new Dictionary<string, Other>(StringComparer.Ordinal);
        static bool bound, sweeping; static int said = -1; static float sayAt; static Vector3 from; static R23PlayableLoop loop;
        public static int Rams { get; private set; }
        /// <summary>Guests: when you last flew through one of the host's bots (PINBALL), and how long ago that was for one body.</summary>
        internal static float LastBotRamAt { get; private set; } = -10f;
        internal static bool Rammable(string actor) { Other o; return !others.TryGetValue(actor, out o) || Time.time - o.RammedAt >= RamAgain; }
        internal static void NoteRam(string actor) { Of(actor).RammedAt = Time.time; LastBotRamAt = Time.time; }
        public static int Rammed { get; private set; }

        static void Bind()
        {
            if (bound) return; bound = true;
            SpeedRoom.Heard += Hear; SpeedRoom.Arrived += a => { said = -1; }; SpeedRoom.Left += a => others.Remove(a);
            SpeedRoom.Opened += on => { others.Clear(); said = -1; };
        }
        static Other Of(string actor) { Other o; if (!others.TryGetValue(actor, out o)) others[actor] = o = new Other(); return o; }
        /// <summary>Somebody else in the room is in WARP right now.</summary>
        public static bool Warping(string actor) { Other o; return actor != null && others.TryGetValue(actor, out o) && o.Warp; }
        public static int StepOf(string actor) { Other o; return actor != null && others.TryGetValue(actor, out o) ? o.Step : 0; }

        internal static void Step(R23PlayableLoop owner, float dt, bool match, bool live)
        {
            Bind(); loop = owner; SpeedNight.Follow(owner, match); SpeedRoomStage.Step(owner, dt);
            if (!SpeedRoom.Live) { sweeping = false; return; }
            SayGlow();
            var session = owner.LanSession; if (session == null) return;
            Draw(session, dt);
            if (match && live) Sweep(session); else sweeping = false;
        }

        // ---------------------------------------------------------------- who is hot

        static void SayGlow()
        {
            int now = SpeedHeat.Steps | (SpeedHeat.Warping ? 8 : 0);
            if (now == said || Time.unscaledTime < sayAt || SpeedRoom.Friends == 0) return;
            if (SpeedRoom.Say(RoomWord.Glow, new[] { (byte)now })) { said = now; sayAt = Time.unscaledTime + .12f; }
        }

        static Color Ink(int step) { return step >= 4 ? new Color(1.35f, .62f, .45f, 1f) : step == 3 ? new Color(1.1f, .22f, .10f, 1f) : new Color(1f, .52f, .12f, .8f); }

        static void Draw(R24LanSession session, float dt)
        {
            SpeedNightFx fx = null; int beams = 10;
            foreach (var pair in others)
            {
                var o = pair.Value; R24LanRemoteAvatar view;
                if (o.Step < 2 && !o.Warp && o.Seen == 0 || !session.TryReadRemoteAvatar(pair.Key, out view) || view == null || !view.Visible) { o.Seen = 0; continue; }
                if (fx == null) { fx = SpeedNightFx.Active; if (fx == null) { SpeedNightFx.Need(loop.Rig.Head.transform, loop.transform); fx = SpeedNightFx.Active; if (fx == null) return; } }
                Vector3 chest = view.ChestAt;
                if (o.Warp)
                {
                    float beat = .5f + .5f * Mathf.Sin(Time.unscaledTime * 31f);
                    fx.Glow(chest, 1.5f + .35f * beat, new Color(1.25f, 1.1f, 1.4f, .9f)); fx.Glow(view.HandAt(0), .42f, new Color(1.4f, 1.2f, 1.5f, 1f)); fx.Glow(view.HandAt(1), .42f, new Color(1.4f, 1.2f, 1.5f, 1f));
                    if (o.Seen == 0 || (chest - o.Tail[0]).sqrMagnitude > 900f) { for (int i = 0; i < TailPoints; i++) o.Tail[i] = chest; o.Seen = 1; }
                    if ((o.TailAt -= dt) <= 0f) { o.TailAt = .045f; for (int i = TailPoints - 1; i > 0; i--) o.Tail[i] = o.Tail[i - 1]; o.Tail[0] = chest; if (o.Seen < TailPoints) o.Seen++; }
                    Vector3 a = chest; for (int i = 0; i < o.Seen && beams > 0; i++) { Vector3 b = o.Tail[i]; if ((b - a).sqrMagnitude > .01f) { beams--; float k = 1f - i / (float)TailPoints; fx.Beam(a, b, new Color(1.2f * k, .55f + .5f * k, 1.3f, .75f * k), .34f * k); } a = b; }
                }
                else
                {
                    o.Seen = 0; if (o.Step < 2) continue; float flicker = 1f + .12f * Mathf.Sin(Time.unscaledTime * 17f + pair.Key.Length);
                    fx.Glow(view.HandAt(0), (.12f + .05f * o.Step) * flicker, Ink(o.Step)); fx.Glow(view.HandAt(1), (.12f + .05f * o.Step) * flicker, Ink(o.Step));
                }
            }
        }

        // ---------------------------------------------------------------- your WARP, somebody's ribs

        static void Sweep(R24LanSession session)
        {
            var rig = loop.Rig; if (!SpeedHeat.Warping) { sweeping = false; return; }
            Vector3 now = rig.FeetWorld + Vector3.up; if (!sweeping || (now - from).sqrMagnitude > 400f) { sweeping = true; from = now; return; }
            Vector3 v = rig.MotionVelocity, push = v * .55f + Vector3.up * 7f; var lobby = SpeedRoom.Lobby; bool host = SpeedRoom.Host; int hits = 0;
            int team = TeamOf(lobby, lobby.OwnActor), teams = Teams(lobby);
            for (int i = 0; i < lobby.MemberCount; i++)
            {
                var m = lobby.RosterAt(i); if (m == null || m.Actor == lobby.OwnActor) continue;
                bool bot = R24LanLobby.IsBotActor(m.Actor); if (bot && host) continue; // the host's bots are flown through where they live (R30BotShock)
                if (teams > 0 && m.Team == team) continue;
                R24LanRemoteAvatar view; if (!session.TryReadRemoteAvatar(m.Actor, out view) || view == null || !view.Visible) continue;
                var o = Of(m.Actor); if (Time.time - o.RammedAt < RamAgain) continue;
                Vector3 chest = view.ChestAt; if (Distance(from, now, chest) > RamReach) continue;
                o.RammedAt = Time.time; if (bot) LastBotRamAt = Time.time; hits++; Hit(m.Actor, SpeedHeat.WarpRamDamage, chest, push);
            }
            from = now; if (hits == 0) return; Rams += hits;
            SpeedModifierBus.RaiseSfx("warp_ram", Vector3.zero, 1f); if (SpeedHeat.Active != null) SpeedHeat.Active.Impact(now, v);
        }
        static float Distance(Vector3 a, Vector3 b, Vector3 p) { Vector3 ab = b - a; float l = ab.sqrMagnitude, t = l > 1e-6f ? Mathf.Clamp01(Vector3.Dot(p - a, ab) / l) : 0f; return Vector3.Distance(p, a + ab * t); }
        internal static int TeamOf(R24LanLobby lobby, string actor) { for (int i = 0; i < lobby.MemberCount; i++) { var m = lobby.RosterAt(i); if (m != null && m.Actor == actor) return m.Team; } return -1; }
        internal static int Teams(R24LanLobby lobby) { var map = lobby.SelectedMap; return map != null && map.Rules != null ? map.Rules.Teams : 0; }

        /// <summary>Damage to one body in the room that is not a bullet. Asks the host when that is somebody else.</summary>
        internal static void Hit(string target, float amount, Vector3 at, Vector3 push)
        {
            if (!SpeedRoom.Live) return;
            if (SpeedRoom.Host) { Rule(SpeedRoom.Me, target, amount, at, push); return; }
            SpeedRoom.Say(RoomWord.Blow, w => { w.Write(AskHit); w.Write(target); w.Write(amount); Put(w, at); Put(w, push); });
        }
        /// <summary>The same for everybody hostile within a radius: the host finds out who that is.</summary>
        internal static void Blast(Vector3 at, float radius, float amount, float push)
        {
            if (!SpeedRoom.Live) return;
            if (SpeedRoom.Host) { RuleBlast(SpeedRoom.Me, at, radius, amount, push); return; }
            SpeedRoom.Say(RoomWord.Blow, w => { w.Write(AskBlast); Put(w, at); w.Write(radius); w.Write(amount); w.Write(push); });
        }
        internal static void Put(System.IO.BinaryWriter w, Vector3 v) { w.Write(v.x); w.Write(v.y); w.Write(v.z); }
        internal static Vector3 Get(System.IO.BinaryReader r) { return new Vector3(SpeedRoom.Sane(r.ReadSingle(), 5000f), SpeedRoom.Sane(r.ReadSingle(), 5000f), SpeedRoom.Sane(r.ReadSingle(), 5000f)); }

        static void Hear(RoomWord word, string who, byte[] data)
        {
            if (word == RoomWord.Glow) { if (data.Length > 0) { var o = Of(who); o.Step = Mathf.Min(4, data[0] & 7); o.Warp = (data[0] & 8) != 0; } return; }
            if (word != RoomWord.Blow || loop == null) return;
            byte op = 0; string target = null; float amount = 0, radius = 0, force = 0; Vector3 at = Vector3.zero, push = Vector3.zero;
            if (!SpeedRoom.Read(data, r =>
            {
                op = r.ReadByte();
                if (op == AskHit) { target = r.ReadString(); amount = r.ReadSingle(); at = Get(r); push = Get(r); }
                else if (op == Shove || op == Lift) push = Get(r);
                else if (op == AskBlast) { at = Get(r); radius = r.ReadSingle(); amount = r.ReadSingle(); force = r.ReadSingle(); }
            })) return;
            if (op == Shove || op == Lift) { if (SpeedRoom.Guest && who == HostActor()) { if (op == Lift) Lifted(push); else Thrown(push); } return; }
            if (!SpeedRoom.Host) return;
            if (op == AskHit) Rule(who, target, Mathf.Min(MostHit, SpeedRoom.Sane(amount, MostHit)), at, push);
            else if (op == AskBlast) RuleBlast(who, at, Mathf.Clamp(SpeedRoom.Sane(radius, 14f), 0f, 14f), Mathf.Min(MostBlast, SpeedRoom.Sane(amount, MostBlast)), Mathf.Clamp(SpeedRoom.Sane(force, 30f), 0f, 30f));
        }
        internal static string HostActor() { var l = SpeedRoom.Lobby; for (int i = 0; l != null && i < l.MemberCount; i++) { var m = l.RosterAt(i); if (m != null && m.Host) return m.Actor; } return null; }

        // ---------------------------------------------------------------- the host rules

        /// <summary>A stream of asks cannot do more than a good pilot could.</summary>
        static bool Afford(string who, float amount)
        {
            if (who == SpeedRoom.Me) return true;
            var o = Of(who); o.Budget = Mathf.Min(BudgetMost, o.Budget + (Time.time - o.BudgetAt) * BudgetPerSecond); o.BudgetAt = Time.time;
            if (o.Budget < amount) return false; o.Budget -= amount; return true;
        }
        static bool Where(R24LanLobby lobby, string actor, out Vector3 feet)
        {
            feet = Vector3.zero; R24LanPoseSnapshot s; if (actor == lobby.OwnActor) { feet = loop.Rig.FeetWorld; return true; }
            if (!lobby.TryReadPresence(actor, out s) || s == null || s.Pose == null) return false; var p = s.Pose.Root.Position; feet = new Vector3(p.X, p.Y, p.Z); return true;
        }
        static void Rule(string attacker, string target, float amount, Vector3 at, Vector3 push)
        {
            var lobby = SpeedRoom.Lobby; if (lobby == null || target == null || attacker == target || !(amount > 0f)) return;
            Vector3 mine, theirs; if (!Where(lobby, attacker, out mine) || !Where(lobby, target, out theirs)) return;
            // Two headsets never agree to the centimeter: at 60 m/s a tenth of a second is six meters.
            // A bot of the host's is where the host says; what counts is that the blow was near it.
            if ((mine - theirs).sqrMagnitude > HitReach * HitReach || (at - theirs).sqrMagnitude > 16f * 16f || !Afford(attacker, amount)) return;
            if (Warping(target) || target == lobby.OwnActor && SpeedHeat.Warping) amount *= .5f;
            Land(lobby, attacker, target, amount, theirs + Vector3.up, Vector3.ClampMagnitude(push, 34f));
        }
        static void RuleBlast(string attacker, Vector3 at, float radius, float amount, float push)
        {
            var lobby = SpeedRoom.Lobby; if (lobby == null || !(radius > .1f) || !(amount > 0f)) return;
            Vector3 mine; if (!Where(lobby, attacker, out mine) || (mine - at).sqrMagnitude > (Night ? 180f * 180f : 120f * 120f) || !Afford(attacker, amount)) return;
            int team = TeamOf(lobby, attacker), teams = Teams(lobby);
            for (int i = 0; i < lobby.MemberCount; i++)
            {
                var m = lobby.RosterAt(i); if (m == null || m.Actor == attacker || teams > 0 && m.Team == team) continue;
                Vector3 feet; if (!Where(lobby, m.Actor, out feet)) continue; Vector3 chest = feet + Vector3.up * 1.05f, away = chest - at; float d = away.magnitude; if (d > radius) continue;
                Vector3 dir = d > .2f ? away / d : Vector3.up; Land(lobby, attacker, m.Actor, amount * Mathf.Lerp(1f, .34f, d / radius), chest, (dir + Vector3.up * .45f).normalized * push);
            }
        }
        /// <summary>Host only: one of its bots, or a rule, hits somebody. Push is a change of speed and may be zero.</summary>
        internal static bool Strike(string attacker, string target, float amount, Vector3 at, Vector3 push)
        {
            var lobby = SpeedRoom.Host ? SpeedRoom.Lobby : null; if (lobby == null || target == null || attacker == target) return false;
            if (Warping(target) || target == lobby.OwnActor && SpeedHeat.Warping) amount *= .5f; return Land(lobby, attacker, target, amount, at, Vector3.ClampMagnitude(push, 34f));
        }
        static bool Land(R24LanLobby lobby, string attacker, string target, float amount, Vector3 at, Vector3 push)
        {
            if (!lobby.ApplyClubBlow(attacker, target, amount, new Float3(at.x, at.y, at.z))) return false;
            if (R24LanLobby.IsBotActor(target)) { var bots = R26BotRuntime.Active; if (bots != null) bots.RoomThrow(target, push); }
            else if (push.sqrMagnitude < 1f) return true;
            else if (target == lobby.OwnActor) Thrown(push);
            else SpeedRoom.Say(RoomWord.Blow, w => { w.Write(Shove); Put(w, push); }, target);
            return true;
        }

        /// <summary>Host: a script throws somebody up into the air. It hurts nobody and it comes with fuel for the way.</summary>
        internal static void Toss(string actor, Vector3 push)
        {
            push = Vector3.ClampMagnitude(push, 34f); if (!float.IsFinite(push.sqrMagnitude) || push.sqrMagnitude < 1f) return;
            if (!SpeedRoom.Live || actor == null || actor == SpeedRoom.Me || actor == "player") { Lifted(push); return; }
            if (SpeedRoom.Host) SpeedRoom.Say(RoomWord.Blow, w => { w.Write(Lift); Put(w, push); }, actor);
        }
        static void Lifted(Vector3 push)
        {
            if (loop == null || loop.Rig == null) return; push = Vector3.ClampMagnitude(push, 34f); if (push.sqrMagnitude < 1f) return;
            SpeedModifierBus.RaiseVelocityImpulse(push.normalized, push.magnitude); loop.Rig.TopUpSkyjackPack(.6f);
        }
        /// <summary>Host: where a member stands.</summary>
        internal static bool FeetOf(string actor, out Vector3 feet) { feet = Vector3.zero; var l = SpeedRoom.Lobby; return l != null && loop != null && Where(l, actor, out feet); }

        static void Thrown(Vector3 push)
        {
            Rammed++; push = Vector3.ClampMagnitude(push, 34f); if (push.sqrMagnitude < 1f || loop == null) return;
            if (SpeedHeat.Warping) push *= .3f; // two WARPs meet: both keep going
            SpeedModifierBus.RaiseVelocityImpulse(push.normalized, push.magnitude); SpeedModifierBus.RaiseSfx("warp_ram", Vector3.zero, .9f);
            if (SpeedHeat.Active != null) SpeedHeat.Active.Impact(loop.Rig.FeetWorld + Vector3.up, push);
        }
    }
}
#endif
