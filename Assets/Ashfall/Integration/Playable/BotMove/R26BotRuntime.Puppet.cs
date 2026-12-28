#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Speed.Boss;
using UnityEngine;

namespace Ashfall.Integration.Playable.BotMove
{
    /// <summary>0.3.0: bots whose body is moved by a boss's script or a hoverbike instead of their own legs.</summary>
    public sealed partial class R26BotRuntime
    {
        sealed partial class Bot { public BotPuppet Puppet; public string PreyActor; public bool HandsFree; }

        static bool Mounted(Bot bot) { return bot.Puppet != null && bot.Puppet.Riding && !bot.Dead; }

        internal float PuppetHard { get { return Difficulty; } }
        internal bool PuppetsMayHurt { get { return BotAttacksAllowed; } }
        internal float RunClock { get { return runTime; } }

        /// <summary>Hands a body over. It keeps its place.</summary>
        internal void Attach(int index, BotPuppet puppet)
        {
            var bot = bots[index]; LetGo(bot); bot.Puppet = puppet; puppet.Runtime = this; puppet.Loop = loop; puppet.Index = index;
            puppet.Feet = R26BotWorldUnity.U(bot.Body.Feet); puppet.Yaw = bot.Body.Yaw * Mathf.Rad2Deg; bot.ProtectedUntil = 0;
        }
        void LetGo(Bot bot) { var p = bot.Puppet; if (p == null) return; bot.Puppet = null; p.Gone(); }

        /// <summary>Its own legs again, where it is now.</summary>
        internal void Detach(int index)
        {
            if (index < 0 || index >= bots.Count) return; var bot = bots[index]; var p = bot.Puppet; if (p == null) return; Vector3 at = p.Feet; RaycastHit hit; if (BotPuppet.Floor(at, 1.2f, 60f, out hit) && at.y - hit.point.y < 3f) at = hit.point;
            LetGo(bot); if (bot.Dead) return; bot.Pilot.Place(R26BotWorldUnity.V(at) + new R26Vec(0, .3f, 0), p.Yaw * Mathf.Deg2Rad); bot.Body.GripLeft = bot.Body.GripRight = false; bot.Sight = false; bot.NextSeekGoal = 0; bot.Gun = null; Arm(bot);
        }
        /// <summary>Who a puppet goes for. Foe is false when there is nobody hostile (then it is you, to stay near).</summary>
        internal struct Prey { public string Actor; public Vector3 Feet, Head, Velocity; public bool Up, Local, Foe; }
        internal Prey PreyOf(int index)
        {
            var bot = bots[index]; var rig = loop.Rig; bool up = loop.Gameplay != null && loop.Gameplay.Health > 0f; var prey = new Prey { Actor = "player", Feet = rig.FeetWorld, Head = rig.Head.transform.position, Velocity = rig.MotionVelocity, Up = up, Local = true, Foe = !Allied(bot) };
            if (!onlineHost) return prey; prey.Foe = false; Vector3 me = R26BotWorldUnity.U(bot.Body.Feet); int team = Team(bot); float best = float.MaxValue; string wants = bot.PreyActor;
            foreach (var h in humans)
            {
                if (!h.Alive || h.Downed || SameTeam(team, h.Team)) continue; float d = Vector3.Distance(h.Feet, me) * (h.Actor == wants ? .6f : 1f) * (Playable.Speed.AllNighter.SpeedNight.CannotSee(h.Actor, h.IsLocalHost) ? 4f : 1f); if (d >= best) continue; best = d;
                prey = new Prey { Actor = h.Actor, Feet = h.IsLocalHost ? rig.FeetWorld : h.Feet, Head = h.Head, Velocity = h.Velocity, Up = true, Local = h.IsLocalHost, Foe = true };
            }
            bot.PreyActor = prey.Foe ? prey.Actor : null; return prey;
        }
        internal bool Online { get { return onlineHost; } }
        internal bool PuppetFriend(int index) { return index >= 0 && index < bots.Count && Allied(bots[index]); }
        internal bool ReadRunner(int index, out Playable.Speed.SpeedBootleg.Runner runner)
        {
            runner = default(Playable.Speed.SpeedBootleg.Runner); if (index < 0 || index >= bots.Count) return false; var b = bots[index]; Vector3 feet = R26BotWorldUnity.U(b.Body.Feet), go = R26BotWorldUnity.U(b.Body.Velocity); bool rides = Mounted(b); float yaw = b.Body.Yaw * Mathf.Rad2Deg;
            runner.Id = b.Id; runner.Bot = index; runner.Team = Team(b); runner.Feet = feet; runner.Velocity = go; runner.Up = !b.Dead && !b.Downed; runner.Riding = rides; runner.Hand = feet + Quaternion.Euler(0f, yaw, 0f) * (rides ? new Vector3(0f, 1.05f, -.95f) : new Vector3(-.28f, 1.15f, -.18f)); return true;
        }

        /// <summary>True when somebody else moved this one.</summary>
        bool DrivePuppet(Bot bot, float dt)
        {
            var p = bot.Puppet; if (p == null || bot.Dead) return false;
            if (p.Spent) { LetGo(bot); bot.Gun = null; Arm(bot); return false; }
            // One script that breaks gives the body back; it must not take every other bot with it.
            // Riders are drawn by every headset itself (SpeedRoomRoads); a boss is shown as the host sees it.
            Playable.Speed.SpeedRoomStage.Roll(p is SpeedBoss ? bot.Index : -1, p.Feet);
            try { p.Step(dt); } catch (System.Exception e) { Debug.LogException(e); if (bot.Puppet == p) LetGo(bot); return false; } finally { Playable.Speed.SpeedRoomStage.Cut(); }
            if (bot.Puppet != p || bot.Dead) return true;
            var body = bot.Body;
            if (float.IsFinite(p.Feet.sqrMagnitude)) body.Feet = R26BotWorldUnity.V(p.Feet);
            body.Velocity = R26BotWorldUnity.V(Vector3.ClampMagnitude(p.Velocity, 200f)); body.Yaw = p.Yaw * Mathf.Deg2Rad; body.Crouch = p.Crouch;
            body.Grounded = p.Grounded; body.Mode = p.Gliding ? R26BotMode.Glide : p.Diving ? R26BotMode.Dive : p.Grounded ? R26BotMode.Ground : R26BotMode.Air;
            body.HandLeft = R26BotWorldUnity.V(p.LeftHand); body.HandRight = R26BotWorldUnity.V(p.RightHand); body.GripLeft = body.GripRight = p.Riding;
            return true;
        }

        /// <summary>A boss lands a hit on the player.</summary>
        internal void PuppetHit(int index, float amount, Vector3 origin)
        {
            if (index < 0 || index >= bots.Count) return;
            if (onlineHost) { var l = ActiveHostLobby; if (l != null) Playable.Speed.SpeedRoomPlay.Strike(bots[index].Id, l.OwnActor, amount, origin, Vector3.zero); return; }
            HitPlayer(bots[index], amount, origin);
        }
        internal void PuppetHealth(int index, float health) { var b = bots[index]; b.Health = health; b.Shield = 0f; PublishBot(b); }
        internal float ReadHealth(int index) { return index >= 0 && index < bots.Count && !bots[index].Dead ? bots[index].Health : 0f; }
        /// <summary>Takes what is left of an opening, past every guard. The kill is yours.</summary>
        internal void PuppetLose(int index, float amount) { var b = bots[index]; if (b.Dead || !(amount > 0f)) return; if (onlineHost) { LoseOnline(b, amount); return; } var p = b.Puppet; b.Puppet = null; try { Damage(b, amount, "player", true); } finally { b.Puppet = p; } if (b.Dead) p?.Fell(); }
        internal void PuppetGun(int index, string gun) { if (index >= 0 && index < bots.Count && bots[index].Gun != gun) { bots[index].Gun = gun; Arm(bots[index]); } }
        /// <summary>Hands free: for the handlebars, or to hold something else.</summary>
        internal void PuppetHandsFree(int index) { if (index >= 0 && index < bots.Count) { bots[index].Equipment = null; bots[index].HandsFree = true; } }
        /// <summary>A flat roof well above the player, or false.</summary>
        internal bool RoofSite(out Vector3 at) { R26Vec p; bool ok = HighSite(roofRandom ?? (roofRandom = new R26BotRandom(UnityEngine.Random.Range(1, 1 << 30))), out p); at = ok ? R26BotWorldUnity.U(p) : Vector3.zero; return ok; }
        R26BotRandom roofRandom;
        internal BotPuppet PuppetOf(int index) { return index >= 0 && index < bots.Count ? bots[index].Puppet : null; }
        internal bool TryMuzzle(int index, out Vector3 muzzle)
        {
            muzzle = Vector3.zero; if (index < 0 || index >= bots.Count) return false; Quaternion bore; var b = bots[index];
            var view = ReadBotAvatar(index); if (view != null && view.TryRemoteMuzzle(1, out muzzle, out bore)) return true;
            muzzle = R26BotWorldUnity.U(b.Body.HandWorld(1)); return true;
        }
        /// <summary>A round out of a puppet's gun, flying and hitting like everybody else's.</summary>
        internal bool PuppetShoot(int index, Vector3 direction, float spread)
        {
            if (index < 0 || index >= bots.Count || !BotAttacksAllowed) return false; var bot = bots[index]; Networking.R24LanBallisticProfile gun; string id = GunOf(bot); Vector3 muzzle;
            if (bot.Dead || !Networking.R24LanBallisticProfile.TryRead(id, out gun) || !TryMuzzle(index, out muzzle)) return false;
            direction = (Quaternion.Euler(bot.Random.Signed * spread, bot.Random.Signed * spread, 0) * direction.normalized).normalized;
            if (onlineHost)
            {
                var l = ActiveHostLobby; if (l == null || !l.SubmitBotShot(bot.Id, id, F(muzzle), F(direction))) return false; ShotsFired++; bot.Shots++; bot.LastShot = runTime; return true;
            }
            long visual; int slot = loop.Gameplay.ShowBotFlight(muzzle, direction, gun, out visual, !Allied(bot));
            bullets.Add(new Bullet { Owner = bot, Origin = muzzle, Direction = direction, Gun = gun, Slot = slot, Visual = visual }); ShotsFired++; bot.Shots++; bot.LastShot = runTime;
            if (bot.Voice != null) loop.Gameplay.PlayRemoteShot(id, bot.Voice, "botmove-" + bot.Index);
            return true;
        }
    }
}
#endif
