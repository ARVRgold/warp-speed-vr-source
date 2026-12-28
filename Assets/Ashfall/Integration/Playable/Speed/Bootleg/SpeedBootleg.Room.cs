#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed.AllNighter;
using Ashfall.Modules.HealthStates;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// BOOTLEG with friends. The host has the tape: it says who holds it, what counts and what the bots do. A guest sees the same
    /// thing from the host's word (State), flies the loose tape itself in between, and asks when it touched, stole or threw it:
    /// what your own hand does is decided where the hand is, the host only checks that it can be true.
    /// </summary>
    public sealed partial class SpeedBootleg
    {
        enum Why : byte { Sync = 0, Taken = 1, Dropped = 2, Thrown = 3, Knocked = 4, Home = 5 }
        const byte StateWord = 1, AskWord = 2, TouchWord = 3, StealWord = 4, ThrowWord = 5;
        const float FarOff = 14f, StealFar = 22f;
        bool room, known = true; float syncAt, askAt, touchAt, ramRest; float thrownAt = -9f; string passTo;

        /// <summary>A guest: somebody else decides.</summary>
        bool Mirror { get { return room && SpeedRoom.Guest; } }
        internal bool InRoom { get { return room; } }
        /// <summary>A person has it, not a bot.</summary>
        internal bool HumanHolds { get { return holder != null && holderBot < 0; } }

        static bool RoomOpen()
        {
            var l = SpeedRoom.Lobby; var map = l == null ? null : l.SelectedMap;
            return map != null && map.Active && !map.Cancelled && !map.Results && map.Rules != null && l.RoundCountdown <= 0;
        }
        void OpenRoom() { room = loop.LanRoundBound; if (!room) return; SpeedRoom.Heard += Hear; SpeedRoom.Arrived += Came; known = !SpeedRoom.Guest; }
        void CloseRoom() { if (!room) return; SpeedRoom.Heard -= Hear; SpeedRoom.Arrived -= Came; }
        void Came(string actor) { if (!Mirror) Share(Why.Sync, null, actor); }

        // Your own id is "player" in here and your actor id on the wire.
        static string Wire(string id) { return id == null ? "" : id == You ? SpeedRoom.Me ?? "" : id; }
        static string Here(string id) { return string.IsNullOrEmpty(id) ? null : id == SpeedRoom.Me ? You : id.Length > 40 ? null : id; }
        static string NameOf(string id)
        {
            if (id == null) return "SOMEBODY"; if (id == You) return "YOU"; int bot = SpeedRoomRoads.BotIndex(id);
            return (SpeedRoom.Live ? SpeedRoom.NameOf(id) : bot >= 0 ? R26BotName(bot) : "SOMEBODY").ToUpperInvariant();
        }
        static string R26BotName(int bot) { return BotMove.R26BotRuntime.BandName(bot); }
        /// <summary>Whose road it is, as SpeedSkyRoads counts them (-1: nobody's).</summary>
        static int RoadOf(string id, int bot) { return bot >= 0 ? bot : SpeedRoom.Live ? SpeedRoomRoads.Emitter(id) - 1 : -1; }

        /// <summary>The people, and for a guest the host's bots, from where this headset sees them.</summary>
        void GatherRoom()
        {
            var lobby = SpeedRoom.Lobby; var session = loop.LanSession; if (lobby == null || session == null) return; bool guest = Mirror;
            for (int i = 0; i < lobby.MemberCount; i++)
            {
                var m = lobby.RosterAt(i); if (m == null || m.Actor == lobby.OwnActor) continue; int bot = SpeedRoomRoads.BotIndex(m.Actor); if (R24LanLobby.IsBotActor(m.Actor) && (!guest || bot < 0)) continue;
                R24LanRemoteAvatar view; if (!session.TryReadRemoteAvatar(m.Actor, out view) || view == null) continue; var pose = view.Heard; if (pose == null) continue; R24LanHealthState h; bool up = view.Visible && (!lobby.TryReadHealth(m.Actor, out h) || h.Life == LifeState.Alive);
                Vector3 feet = view.FeetAt; runners.Add(new Runner { Id = m.Actor, Bot = bot, Team = rules.Teams > 0 ? m.Team : -1, Feet = feet, Velocity = new Vector3(pose.Velocity.X, pose.Velocity.Y, pose.Velocity.Z), Up = up, Riding = pose.Riding, Hand = pose.Riding ? feet + view.transform.rotation * new Vector3(0f, 1.05f, -.95f) : view.HandAt(view.FreeHand) });
            }
        }

        // ---- the host says

        void Share(Why why, string other = null, string to = null, string from = null, int fromTeam = -1)
        {
            if (!room || SpeedRoom.Guest) return; syncAt = clock + (holder == null && !home ? 1.2f : 4f);
            SpeedRoom.Say(RoomWord.Boot, w =>
            {
                w.Write(StateWord); w.Write((byte)why); w.Write(Wire(holder)); w.Write((sbyte)holderTeam); SpeedRoomPlay.Put(w, at); SpeedRoomPlay.Put(w, velocity); w.Write(home); w.Write(blockedFor > 0f ? Wire(blocked) : ""); w.Write(Mathf.Clamp(blockedFor, 0f, 5f)); w.Write(Wire(from)); w.Write((sbyte)fromTeam); w.Write(Wire(other));
            }, to);
        }

        void StepRoom(float dt, bool live)
        {
            ramRest -= dt;
            if (!Mirror)
            {
                if (spots.Count == 0) Homes(); // the host left and it is ours now
                if (clock >= syncAt) Share(Why.Sync); return;
            }
            if (!known && clock >= askAt) { askAt = clock + 1.5f; SpeedRoom.Say(RoomWord.Boot, new[] { AskWord }, SpeedRoomPlay.HostActor()); }
        }

        void Hear(RoomWord word, string who, byte[] data)
        {
            if (word != RoomWord.Boot || !ReferenceEquals(Active, this)) return; byte op = 0; Why why = 0; string h = null, shut = null, from = null, other = null; int team = -1, fromTeam = -1; Vector3 p = Vector3.zero, v = Vector3.zero; bool atHome = false; float shutFor = 0f;
            if (!SpeedRoom.Read(data, r =>
            {
                op = r.ReadByte();
                if (op == StateWord) { why = (Why)r.ReadByte(); h = Here(r.ReadString()); team = r.ReadSByte(); p = SpeedRoomPlay.Get(r); v = SpeedRoomPlay.Get(r); atHome = r.ReadBoolean(); shut = Here(r.ReadString()); shutFor = Mathf.Clamp(SpeedRoom.Sane(r.ReadSingle(), 5f), 0f, 5f); from = Here(r.ReadString()); fromTeam = r.ReadSByte(); other = Here(r.ReadString()); }
                else if (op == TouchWord) p = SpeedRoomPlay.Get(r); else if (op == ThrowWord) { p = SpeedRoomPlay.Get(r); v = SpeedRoomPlay.Get(r); }
            })) return;
            if (op == StateWord) { if (Mirror && who == SpeedRoomPlay.HostActor()) Heed(why, h, team, p, v, atHome, shut, shutFor, from, fromTeam, other); return; }
            if (Mirror) return; Runner asks;
            if (op == AskWord) Share(Why.Sync, null, who);
            else if (op == TouchWord) { if (holder == null && Find(who, out asks) && asks.Up && !(blocked == who && blockedFor > 0f) && (p - at).sqrMagnitude < FarOff * FarOff) Take(asks); else Share(Why.Sync, null, who); }
            else if (op == StealWord) { if (!RoomSteal(who)) Share(Why.Sync, null, who); }
            else if (op == ThrowWord && holder == who) { if ((p - at).sqrMagnitude < FarOff * FarOff) at = p; Throws++; Lose(v, who, .55f, Why.Thrown); }
        }

        /// <summary>A guest hears what became of the tape and shows it.</summary>
        void Heed(Why why, string h, int team, Vector3 p, Vector3 v, bool atHome, string shut, float shutFor, string from, int fromTeam, string other)
        {
            bool first = !known; known = true; bool mine = clock - thrownAt < .9f; // my throw left my hand before the host heard of it
            if (h != null)
            {
                if (h == holder) return; if (mine && h == You) return; Runner r; if (!Find(h, out r)) r = new Runner { Id = h, Bot = SpeedRoomRoads.BotIndex(h), Feet = p + Vector3.down, Hand = p, Velocity = v, Up = true }; r.Team = team;
                if (why == Why.Taken) { last = from; lastTeam = fromTeam; } at = p; Take(r); blocked = shut; blockedFor = shutFor; return;
            }
            string was = holder; bool loose = holder == null; blocked = shut; blockedFor = shutFor;
            if (why == Why.Home || atHome) { bool moved = !home || (at - p).sqrMagnitude > 1f; holder = null; holderBot = holderTeam = -1; home = true; at = p; velocity = Vector3.zero; idle = 0f; aiming = false; if (!moved) return; Cut(); if (!first && why == Why.Home) { Say("THE TAPE IS BACK", "SOMEWHERE ELSE", true); Fx.Ring(at, Vector3.up, 6f, Gold, .6f); } return; }
            if (mine && loose && why == Why.Thrown) return;
            if (loose) { home = false; if ((at - p).sqrMagnitude > 1.4f) at = p; velocity = v; }
            else { holder = null; holderBot = holderTeam = -1; home = false; at = p; velocity = v; idle = 0f; aiming = false; Cut(); }
            if (why == Why.Knocked) KnockShow(was, team, Vector3.zero);
            else if (why == Why.Thrown) { SpeedModifierBus.RaiseSfx("glider_open", at, .8f); Fx.Star(at, 2f, Gold, .2f); if (other == You) Say("CATCH", NameOf(was) + " THROWS IT TO YOU", true, true); }
            else if (why == Why.Dropped) Tell("mc_tape_loose");
        }

        // ---- a hand on it

        /// <summary>You ran into whoever has it. With friends this is the same for people and for bots on bikes.</summary>
        void Ram(bool live)
        {
            if (!live || ramRest > 0f || holder == null || holder == You) return; if (!room && (holderBot < 0 || wide)) return; // offline the courier on its bike watches out itself
            Runner you, r; if (!Find(You, out you) || !you.Up || blocked == You && blockedFor > 0f || !Find(holder, out r) || !Foes(You, you.Team, r.Id, r.Team)) return;
            if ((r.Feet - you.Feet).magnitude > (r.Riding ? 3f : 2.3f) * (SpeedHeat.Warping ? 1.9f : 1f)) return; if (you.Velocity.magnitude < (wide ? 13f : 8f) && (you.Velocity - r.Velocity).magnitude < 9f) return;
            ramRest = .6f; if (!room) { Steal(holderBot); return; } if (!Mirror) { RoomSteal(You); return; }
            Fx.Star(at, 3f, Color.white, .2f); SpeedRoom.Say(RoomWord.Boot, new[] { StealWord }, SpeedRoomPlay.HostActor());
        }

        /// <summary>Host: it changes hands and whoever had it is thrown.</summary>
        bool RoomSteal(string thief)
        {
            Runner t, h; if (holder == null || holder == thief || !Find(thief, out t) || !t.Up || !Find(holder, out h) || !Foes(t.Id, t.Team, h.Id, h.Team) || blocked == thief && blockedFor > 0f) return false;
            if (thief != You && (t.Feet - h.Feet).sqrMagnitude > StealFar * StealFar) return false; string was = holder; Vector3 push = Vector3.ClampMagnitude(t.Velocity, 40f) * .5f + Vector3.up * 6f; bool bot = h.Bot >= 0;
            Take(t, was, 1.1f); SpeedRoomPlay.Strike(Wire(thief), Wire(was), bot ? 55f : 12f, h.Feet + Vector3.up, push); return true;
        }

        /// <summary>A guest's own hand on a loose tape.</summary>
        void Touch() { if (clock < touchAt) return; touchAt = clock + .3f; SpeedRoom.Say(RoomWord.Boot, w => { w.Write(TouchWord); SpeedRoomPlay.Put(w, at); }, SpeedRoomPlay.HostActor()); }
        void SayThrow(Vector3 from, Vector3 with) { thrownAt = clock; SpeedRoom.Say(RoomWord.Boot, w => { w.Write(ThrowWord); SpeedRoomPlay.Put(w, from); SpeedRoomPlay.Put(w, with); }, SpeedRoomPlay.HostActor()); }
    }
}
#endif
