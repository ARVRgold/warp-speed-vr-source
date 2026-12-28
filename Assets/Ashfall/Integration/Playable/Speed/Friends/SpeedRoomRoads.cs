#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed.AllNighter;
using Ashfall.Integration.Playable.Speed.SkyRoads;
using Ashfall.Modules.HealthStates;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Friends leave roads too (0.3.0 spec 6.3). Roads are not sent between headsets: each one lays everybody's road from where it
    /// sees them, in the color and pattern of their card, gold while they carry the tape or are in WARP. The same samples open the
    /// wing over their heads. For a guest this also draws the host's hoverbikes, which reach us only as bots that sit.
    /// </summary>
    public static class SpeedRoomRoads
    {
        const int BotRings = 12, People = 1 + BotRings * 8;
        sealed class Bike { internal SpeedProp Art; internal float Seen, Heading, Lean, Clock; internal Vector3 At, Go; internal Color Ink; }
        static readonly Dictionary<string, Bike> bikes = new Dictionary<string, Bike>(StringComparer.Ordinal);
        static readonly List<string> gone = new List<string>();
        static R23PlayableLoop loop; static readonly float[] mounted = new float[BotRings];
        /// <summary>The host's bots on bikes are night riders (a guest cannot know): they all paint a road.</summary>
        internal static bool Riders;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() { bikes.Clear(); Riders = false; loop = null; }

        static readonly Color[] RiderInks = { new Color(1f, .30f, .16f), new Color(.70f, .95f, .14f), new Color(.98f, .72f, .12f), new Color(.72f, .36f, 1f) };
        internal static int BotIndex(string actor) { int n; return actor != null && R24LanLobby.IsBotActor(actor) && int.TryParse(actor.Substring(R24LanLobby.BotActorPrefix.Length), out n) && n >= 0 && n < BotRings ? n : -1; }
        /// <summary>Whose road is whose, in SpeedSkyRoads' numbers: bots from the front of the rings, people from the back.</summary>
        internal static int Emitter(string actor)
        {
            int bot = BotIndex(actor); if (bot >= 0) return bot + 1;
            for (int i = 0; i < SpeedRoom.Friends; i++) if (SpeedRoom.FriendAt(i) == actor) return People + BotRings - 1 - i % BotRings;
            return -1;
        }
        static Vector3 V(Float3 f) { return new Vector3(f.X, f.Y, f.Z); }
        static bool Alive(R24LanLobby lobby, string actor) { R24LanHealthState h; return !lobby.TryReadHealth(actor, out h) || h.Life == LifeState.Alive; }

        /// <summary>Adds everybody in the room this headset does not move itself. Called by the roads and by the wings.</summary>
        internal static void Collect(List<SpeedTrailSample> into, bool roads = false)
        {
            var lobby = SpeedRoom.Lobby; var session = loop == null ? null : loop.LanSession; if (lobby == null || session == null) return;
            bool host = SpeedRoom.Host; int teams = SpeedRoomPlay.Teams(lobby);
            for (int i = 0; i < lobby.MemberCount; i++)
            {
                var m = lobby.RosterAt(i); if (m == null || m.Actor == lobby.OwnActor) continue; int bot = BotIndex(m.Actor); if (bot >= 0 && host) continue;
                R24LanRemoteAvatar view; if (!session.TryReadRemoteAvatar(m.Actor, out view) || view == null || !view.Visible) continue; var pose = view.Heard; if (pose == null || !Alive(lobby, m.Actor)) continue;
                int emitter = Emitter(m.Actor); if (emitter < 0) continue; Vector3 go = V(pose.Velocity), back = roads ? view.Behind : Vector3.zero, feet = view.FeetAt + back, left = view.HandAt(0) + back, right = view.HandAt(1) + back; float speed = go.magnitude; int team = teams > 0 ? m.Team : -1;
                bool tape = SpeedBootleg.HeldBy(m.Actor), warp = SpeedRoomPlay.Warping(m.Actor); var s = new SpeedTrailSample { EmitterId = emitter, Team = team, Velocity = go, Flying = true, Kind = tape || warp ? (int)SpeedSkyRoads.RoadKind.Gold : bot >= 0 ? 0 : AllNighter.SpeedNight.RoadOf(m.Actor), Glow = tape || warp ? 1f : SpeedRoomPlay.StepOf(m.Actor) * .2f, Stretch = bot >= 0 ? 1f : 1.5f };
                if (pose.Riding)
                {
                    if (bot < 0 || !(tape || Riders) || speed < 7f || SpeedRoomStage.OwnRide(bot)) continue; // somebody's own vehicle leaves no road
                    Vector3 way = go / speed, across = Vector3.Cross(Vector3.up, way); across = across.sqrMagnitude > .01f ? across.normalized : Vector3.right; Vector3 tail = feet - way * 1.3f, high = tail + Vector3.up;
                    s.Feet = tail; s.LeftHand = high - across * 1.35f; s.RightHand = high + across * 1.35f; s.PatternId = bot; s.PrimaryColor = tape ? SpeedBootleg.Gold : RiderInks[bot % RiderInks.Length]; s.AccentColor = new Color(.07f, .06f, .08f); s.Stretch = 1.6f; s.NoWing = true; into.Add(s); continue;
                }
                float span = Vector3.Distance(left, right);
                if (pose.Supported || !(pose.Gliding || pose.Jetting || pose.Diving && speed > 7.5f || speed > (bot >= 0 ? 7.5f : 9f) && (bot >= 0 || span > .9f))) continue;
                if (span < .36f) { Vector3 way = speed > .5f ? go / speed : Vector3.forward, side = Vector3.Cross(Vector3.up, way); side = side.sqrMagnitude > .01f ? side.normalized : Vector3.right; Vector3 mid = feet + Vector3.up * 1.15f; left = mid - side * .65f; right = mid + side * .65f; }
                var card = SpeedRoom.CardOf(m.Actor); var style = bot >= 0 ? SpeedTrailStyles.ResolveBot(bot, team, bot) : SpeedTrailStyles.Resolve(team, card == null ? 0 : card.TrailColor, card == null ? 0 : card.TrailPattern);
                s.Feet = feet; s.LeftHand = left; s.RightHand = right; s.PrimaryColor = style.Primary; s.AccentColor = style.Accent; s.PatternId = style.PatternId; s.NoWing = !pose.Gliding && bot < 0; s.Glider = card == null || card.Glider.Length == 0 ? null : card.Glider; s.Stickers = card == null ? 0 : card.Stickers; s.Spin = view.Spin; into.Add(s);
            }
        }

        /// <summary>LIGHTS OUT: everybody in the room carries a light too, the hotter the brighter. (The host's bots light up on the host's own headset.)</summary>
        internal static void Lanterns(AllNighter.SpeedNightFx fx)
        {
            var lobby = SpeedRoom.Lobby; var session = loop == null ? null : loop.LanSession; if (lobby == null || session == null || fx == null) return;
            bool host = SpeedRoom.Host; int teams = SpeedRoomPlay.Teams(lobby), own = -1; for (int i = 0; i < lobby.MemberCount; i++) { var m = lobby.RosterAt(i); if (m != null && m.Actor == lobby.OwnActor) own = m.Team; }
            for (int i = 0; i < lobby.MemberCount; i++)
            {
                var m = lobby.RosterAt(i); if (m == null || m.Actor == lobby.OwnActor || host && BotIndex(m.Actor) >= 0) continue;
                R24LanRemoteAvatar view; if (!session.TryReadRemoteAvatar(m.Actor, out view) || view == null || !view.Visible || view.Heard == null || !Alive(lobby, m.Actor)) continue;
                bool warp = SpeedRoomPlay.Warping(m.Actor), friend = teams > 0 && own >= 0 && m.Team == own; float hot = warp ? 1f : Mathf.Max(SpeedRoomPlay.StepOf(m.Actor) / 3f, Mathf.Clamp01((V(view.Heard.Velocity).magnitude - 4f) / 30f));
                var color = friend ? new Color(.35f, .75f, 1f) : Color.Lerp(new Color(1f, .25f, .10f), new Color(1f, .8f, .3f), hot); color.a = .16f + .5f * hot; fx.Glow(view.FeetAt + Vector3.up * 1.1f, .55f + (warp ? 1.1f : .75f) * hot, color);
            }
        }

        /// <summary>Once a frame. Guests: a bike under everybody who rides one of the host's.</summary>
        internal static void Step(R23PlayableLoop owner, float dt)
        {
            loop = owner; foreach (var b in bikes.Values) b.Seen += dt;
            var lobby = SpeedRoom.Guest ? SpeedRoom.Lobby : null; var session = owner.LanSession;
            if (lobby != null && session != null) for (int i = 0; i < lobby.MemberCount; i++)
            {
                var m = lobby.RosterAt(i); if (m == null) continue; int bot = BotIndex(m.Actor); if (bot < 0) continue; R24LanRemoteAvatar view; if (!session.TryReadRemoteAvatar(m.Actor, out view) || view == null || !view.Visible) continue;
                var pose = view.Heard; if (pose == null || !pose.Riding || !Alive(lobby, m.Actor) || SpeedRoomStage.OwnRide(bot)) { mounted[bot] = 0f; continue; }
                // A boss brings a bike of its own, and the host says so a moment later.
                if (Riders && (mounted[bot] += dt) < .3f) continue; Color ink = SpeedBootleg.HeldBy(m.Actor) ? SpeedBootleg.Gold : SpeedBootleg.Active != null ? SpeedBootleg.Foe : RiderInks[bot % RiderInks.Length];
                Bike b; if (!bikes.TryGetValue(m.Actor, out b)) { bikes[m.Actor] = b = new Bike { Art = SpeedProps.Create("thief_bike", owner.transform), Heading = view.transform.eulerAngles.y }; SpeedModifierBus.RaiseSfx("boss_rev", view.FeetAt, .6f); }
                if (b.Art == null || b.Art.Gone) continue; b.Seen = 0f; b.Clock += dt; if (b.Ink != ink) { b.Ink = ink; b.Art.Tint(ink, Color.white); }
                Vector3 go = V(pose.Velocity); float speed = go.magnitude, yaw = view.transform.eulerAngles.y, turn = Mathf.DeltaAngle(b.Heading, yaw) / Mathf.Max(.005f, dt); b.Heading = yaw; b.Lean = Mathf.Lerp(b.Lean, Mathf.Clamp(-turn * .22f, -38f, 38f), 1f - Mathf.Exp(-7f * dt)); float climb = speed > 3f ? Mathf.Asin(Mathf.Clamp(go.y / speed, -1f, 1f)) * Mathf.Rad2Deg : 0f;
                b.At = view.FeetAt; b.Go = go; Boss.BikeVoice.Hear(b.At, speed); b.Art.Root.SetPositionAndRotation(b.At, Quaternion.Euler(-climb * .8f, yaw, b.Lean)); b.Art.Glow(Mathf.Clamp01(speed / 34f) * .7f + .15f, 0f, .2f + .2f * Mathf.Sin(b.Clock * 21f));
                SpeedNightFx.Need(owner.Rig.Head.transform, owner.transform).Glow(b.At - b.Art.Root.forward * .8f + Vector3.up * .1f, 1.1f, new Color(ink.r, ink.g, ink.b, .55f));
            }
            gone.Clear(); foreach (var pair in bikes) if (pair.Value.Seen > .35f) gone.Add(pair.Key);
            foreach (var id in gone) { var b = bikes[id]; bikes.Remove(id); if (b.Art != null && !b.Art.Gone) { var fx = SpeedNightFx.Active; if (fx != null) { fx.Star(b.At + Vector3.up * .8f, 3f, b.Ink, .3f); } SpeedModifierBus.RaiseSfx("warp_smash", b.At, .5f); if (b.Seen < 1f) { var wreck = b.Art.Root.gameObject.AddComponent<Boss.BikeWreck>(); wreck.Prop = b.Art; wreck.Speed = b.Go * .8f + Vector3.up * 5f; } else b.Art.Dispose(); } }
        }

        // ---- editor tests
        public static int Bikes { get { return bikes.Count; } }
    }
}
#endif
