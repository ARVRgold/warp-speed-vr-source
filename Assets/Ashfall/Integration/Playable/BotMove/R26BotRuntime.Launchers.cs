#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.Speed.AllNighter;
using UnityEngine;

namespace Ashfall.Integration.Playable.BotMove
{
    // TANK NIGHT: you get a tank, every other bot brings a launcher. It is the player's own CALLIOPE round (slow, arcs, bounces once),
    // so you can see it come and get out of the way. In a room the host's lobby flies it like anybody's; alone it flies here.
    public sealed partial class R26BotRuntime
    {
        const float LauncherReach = 72f, LobsAtOnce = 8;
        sealed class Lob { public Bot Owner; public R27Gl40Round Round; public float Power; public Transform View; public Vector3 Was; }
        readonly List<Lob> lobs = new List<Lob>(); long lobSerial; float nextLob;
        internal int LobsFired { get; private set; }
        internal int LobsOnHull { get; private set; }
        /// <summary>For tests: what a TANK NIGHT came to.</summary>
        public string LoudReport
        {
            get
            {
                int armedSo = 0, tanks = 0; foreach (var b in bots) if (Launches(b)) armedSo++; string near = "none"; float least = float.MaxValue;
                if (loop.Rig.ReadVehicles != null) foreach (var v in loop.Rig.ReadVehicles()) if (v.Kind == "tank") { tanks++; float d = Vector3.Distance(new Vector3(v.Rest.X, v.Rest.Y, v.Rest.Z), loop.Rig.FeetWorld); if (d < least) { least = d; near = d.ToString("0") + " m, health " + v.Health.ToString("0"); } }
                if (LoudRules.On(LoudRules.Kind.Katanas)) return "swings=" + BladeSwings + " hits=" + BladeHits + " lunges=" + BladeLunges + " closest=" + closestBlade.ToString("0.0");
                return "launcherBots=" + armedSo + " fired=" + LobsFired + " onHull=" + LobsOnHull + " tanks=" + tanks + " nearest=" + near + (loop.LanSession == null ? "" : " drops=" + loop.LanSession.TankDropsSeen + " waiting=" + loop.LanSession.TankDropsWaiting + " brought=" + loop.LanSession.TankDropsMade + " noRoom=" + loop.LanSession.TankDropsNoRoom);
            }
        }

        bool Launches(Bot bot) { return LoudRules.On(LoudRules.Kind.TankNight) && bot.Gun == null && bot.Puppet == null && (bot.Index & 1) == 0 && !IsMeleeMode && !R27WeaponArtGate.Hidden(R27Gl40Round.Kind); }

        /// <summary>The way to throw it so that it comes down on the target; flat out when it is too far.</summary>
        static Vector3 LobWay(Vector3 from, Vector3 at)
        {
            Vector3 flat = at - from; float up = flat.y; flat.y = 0f; float far = flat.magnitude; if (far < .5f) return (at - from).normalized;
            float v2 = R27Gl40Round.Speed * R27Gl40Round.Speed, g = R27Gl40Round.Gravity, root = v2 * v2 - g * (g * far * far + 2f * up * v2);
            float tan = root > 0f ? (v2 - Mathf.Sqrt(root)) / (g * far) : 1f; return (flat / far + Vector3.up * tan).normalized;
        }

        /// <summary>One round, then a good while of loading: the danger is where it lands, not how many there are.</summary>
        void LauncherShot(Bot bot, Vector3 muzzle, Vector3 at, float distance, R24LanBallisticProfile gun)
        {
            bot.BurstLeft = 0f; bot.PauseTimer = bot.Random.Range(2.6f, 4.6f) * Mathf.Lerp(1.4f, .75f, Difficulty); if (runTime < nextLob || distance > LauncherReach) { bot.PauseTimer = .4f; return; }
            float miss = Mathf.Lerp(3.2f, 1.1f, Difficulty) * Mathf.Clamp(distance / 30f, .5f, 1.6f); Vector3 aim = at + new Vector3(bot.Random.Signed * miss, -.6f, bot.Random.Signed * miss), way = LobWay(muzzle, aim);
            if (onlineHost) { if (ActiveHostLobby == null || !ActiveHostLobby.SubmitBotShot(bot.Id, R27Gl40Round.Kind, F(muzzle), F(way))) return; }
            else
            {
                if (lobs.Count >= LobsAtOnce) return;
                var lob = new Lob { Owner = bot, Round = new R27Gl40Round("botmove/lob/" + ++lobSerial, F(muzzle), F(way * R27Gl40Round.Speed)), Power = gun.Damage(1, false, 0f) * Mathf.Lerp(.6f, 1f, Difficulty), View = loop.Gameplay.CreateGl40RoundView(transform), Was = muzzle };
                lob.View.position = muzzle; lobs.Add(lob); if (bot.Voice != null) loop.Gameplay.PlayRemoteShot(R27Gl40Round.Kind, bot.Voice, "botmove-" + bot.Index);
            }
            nextLob = runTime + .35f; LobsFired++; ShotsFired++; bot.Shots++; bot.LastShot = runTime;
        }

        void StepLobs(float dt)
        {
            if (lobs.Count == 0) return; var fx = SpeedNightFx.Need(loop.Rig.Head.transform, transform);
            for (int i = lobs.Count - 1; i >= 0; i--)
            {
                var lob = lobs[i]; float left = dt; lobTarget = lob.Owner;
                while (left > 1e-5f && !lob.Round.Ended)
                {
                    float step = Mathf.Min(R27Gl40Round.Step, left); left -= step; if (lob.Round.Advance(step, SweepLob) == R27Gl40Event.Bounce) loop.Gameplay.PlayGl40At("bounce", U3(lob.Round.Position), .9f, 40f);
                }
                Vector3 now = U3(lob.Round.Position);
                if (lob.View != null) { lob.View.position = now; var v = U3(lob.Round.Velocity); if (v.sqrMagnitude > .01f) lob.View.rotation = Quaternion.LookRotation(v) * Quaternion.Euler(90f, 0f, 0f); }
                var hot = Allied(lob.Owner) ? new Color(.35f, .8f, 1f, .9f) : new Color(1f, .45f, .12f, .95f); lob.Was = Vector3.Lerp(lob.Was, now, 1f - Mathf.Exp(-dt * 9f)); fx.Glow(now, .55f, hot); if ((now - lob.Was).sqrMagnitude > .04f) fx.Beam(now, lob.Was, hot, .09f);
                if (!lob.Round.Ended) continue; lobs.RemoveAt(i); if (lob.View != null) Destroy(lob.View.gameObject); BurstLob(lob, now);
            }
        }
        static Vector3 U3(Ashfall.Core.Float3 p) { return new Vector3(p.X, p.Y, p.Z); }

        Bot lobTarget;
        R27Gl40Contact SweepLob(Ashfall.Core.Float3 a, Ashfall.Core.Float3 b, out float distance, out Ashfall.Core.Float3 normal)
        {
            Vector3 from = U3(a), step = U3(b) - from; float length = step.magnitude; distance = length; normal = new Ashfall.Core.Float3(0f, 1f, 0f); if (length < 1e-6f) return R27Gl40Contact.None;
            Vector3 way = step / length; var touched = R27Gl40Contact.None; RaycastHit hit;
            if (Physics.SphereCast(from, R27Gl40Round.CollisionRadius, way, out hit, length, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore)) { distance = hit.distance; normal = F(hit.normal); touched = R27Gl40Contact.World; }
            float road; Vector3 roadUp; if (Speed.SkyRoads.SpeedSkyRoads.RaycastRoads(from, way, distance, out road, out roadUp) && road < distance) { distance = road; normal = F(roadUp); touched = R27Gl40Contact.World; }
            // People and the hull they sit in stop it dead.
            if (loop.Gameplay.Health > 0f && !Allied(lobTarget)) { Vector3 head = loop.Rig.Head.transform.position; bool rides = loop.Rig.Riding; if (Touch(from, way, rides ? loop.Rig.transform.position + Vector3.up * .7f : head + Vector3.down * .55f, rides ? 1.7f : .5f, ref distance) || Touch(from, way, head, .2f, ref distance)) touched = R27Gl40Contact.Body; }
            foreach (var other in bots) if (other != lobTarget && !other.Dead && !SameSide(lobTarget, other) && Touch(from, way, R26BotWorldUnity.U(other.Body.Feet) + Vector3.up * .95f, .5f, ref distance)) touched = R27Gl40Contact.Body;
            return touched;
        }
        static bool Touch(Vector3 from, Vector3 way, Vector3 centre, float radius, ref float limit)
        {
            float t = R26RemoteAimVolumes.SphereEntry(from.x, from.y, from.z, way.x, way.y, way.z, centre.x, centre.y, centre.z, radius); if (!(t <= limit)) return false; limit = Mathf.Max(0f, t); return true;
        }

        void BurstLob(Lob lob, Vector3 at)
        {
            var g = loop.Gameplay; if (loop.Explosives != null) loop.Explosives.PlaySourceVisual("smaw", at); g.PlayGl40At("burst", at, 1f, 160f); if (!BotAttacksAllowed) return;
            Vector3 head = loop.Rig.Head.transform.position, chest = head + Vector3.down * .5f; bool mine = Allied(lob.Owner), rides = loop.Rig.Riding;
            if (!mine || loop.ActualMatchRules.FriendlyFire)
            {
                float d = Vector3.Distance(at, chest) - .35f; bool walled = Physics.Linecast(at + Vector3.up * .1f, chest, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore);
                float hurt = R27Gl40Round.DamageAt(lob.Power, Mathf.Max(0f, d)) * (rides ? .2f : walled ? .35f : 1f); if (hurt > 0f && g.Health > 0f) HitPlayer(lob.Owner, hurt, at);
                else if (d < 9f && loop.Rig.MotionVelocity.magnitude > 15f) SpeedHeat.NearMiss();
                if (loop.LanSession != null) LobsOnHull += loop.LanSession.HurtLocalHulls(at, lob.Power * Vehicles.R25VehicleKinds.HullBite);
            }
            foreach (var other in bots)
            {
                if (other.Dead || other == lob.Owner || SameSide(lob.Owner, other) && !loop.ActualMatchRules.FriendlyFire) continue;
                float hurt = R27Gl40Round.DamageAt(lob.Power, Mathf.Max(0f, Vector3.Distance(at, R26BotWorldUnity.U(other.Body.Feet) + Vector3.up * .95f) - .35f)); if (hurt > 0f) Damage(other, hurt, lob.Owner.Id);
            }
        }

        void DropLobs() { foreach (var lob in lobs) if (lob.View != null) Destroy(lob.View.gameObject); lobs.Clear(); }
    }
}
#endif
