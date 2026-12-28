#if UNITY_6000_0_OR_NEWER && (UNITY_EDITOR || UNITY_STANDALONE)
using System;
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Modules.HealthStates;
using Ashfall.Modules.WeaponHandling;
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    /// <summary>
    /// What the scripted players do in a match. "moon" (THE GREEN ROOM): the host rides the moon all the time; the first guest rides too, and while the moon rests in the
    /// east he falls through the trapdoor and takes the three pads; the second guest stands in a gallery and shoots at whoever rides. "guns": three people on the stage, one
    /// after the other throws shirts and records at the next one and hits with the axe; then each lets go of a gun and the next one picks it up.
    /// </summary>
    public sealed partial class R25NetBot
    {
        bool mmPlanFresh = true; float mmFree, mmHop, mmAsk, mmTap, mmTourAt, mmHigh, mmLow, mmSwing = -1, mmPump = -1, mmOffAt = -1, mmDownAt; int mmPoint, mmTour, mmTourPart, mmRides, mmThrown, mmLost, mmBlock = -1, mmFired, mmTourGood; bool mmRode; Vector3 mmGoal, mmRideWas, mmTourFrom; string mmPrey; int mmRideSpawn;
        readonly BotMove.R26BotNav.Ticket mmTicket = new BotMove.R26BotNav.Ticket();
        static readonly Vector3 MmHole = new Vector3(-7.5f, 0f, 0f);
        static readonly Vector3[] MmPads = { new Vector3(16.25f, -4.9f, -4.05f), new Vector3(16.25f, 5.1f, 4.05f), new Vector3(3.75f, .1f, -1.25f) };
        static readonly Vector3[] MmPlaces = { new Vector3(-2.3f, 0f, 3.4f), new Vector3(0f, 0f, -3.4f), new Vector3(2.6f, 0f, 3.4f) };

        /// <summary>Map meters to world.</summary>
        Vector3 MmWorld(Vector3 p) { var t = root.Map.TrackGeometry != null ? root.Map.TrackGeometry : root.Map.transform; return t.TransformPoint(p); }
        Vector3 MmMap(Vector3 p) { var t = root.Map.TrackGeometry != null ? root.Map.TrackGeometry : root.Map.transform; return t.InverseTransformPoint(p); }

        // One frame of a body: filled in by the plan, handed to the rig at the end.
        Vector2 mmMove; Vector3 mmLeft, mmRight; Quaternion mmAim; float mmGrip, mmLeftGrip, mmTrigger;
        Vector3 MmHead { get { return root.Rig.transform.position + Vector3.up * 1.7f; } }
        void MmPlay(float now, float dt, R24LanLobby lobby, bool fight)
        {
            var turn = root.Rig.transform.rotation; mmMove = Vector2.zero; mmLeft = MmHead + turn * new Vector3(-.32f, -.35f, .35f); mmRight = MmHead + turn * new Vector3(.32f, -.35f, .35f); mmAim = turn; mmGrip = mmLeftGrip = mmTrigger = 0f;
            if (mmPlanFresh) { mmPlanFresh = false; mmTour = mmTourPart = 0; mmBlock = -1; mmTicket.Ready = false; mmDone.RemoveWhere(k => k.StartsWith("act", StringComparison.Ordinal)); }
            R24LanHealthState own; bool alive = !fight || lobby.TryReadHealth(lobby.OwnActor, out own) && own.Life == LifeState.Alive;
            if (alive) { if (mmPlan == "guns") { if (fight) MmGuns(now, dt, lobby); } else MmMoon(now, dt, lobby, fight); }
            root.Rig.NetBotSample(mmMove, 1.7f, mmLeft, mmRight, mmAim, mmGrip, mmTrigger, dt, mmLeftGrip);
        }

        // ---- the way there

        /// <summary>Flies along the bots' ways and walks the last bit. True when it stands there.</summary>
        float mmStillAt = -9f, mmDodge = -9f; int mmDodges; Vector3 mmStill;
        bool MmGo(Vector3 goal, float near, float now, float dt)
        {
            Vector3 me = root.Rig.transform.position, to = goal - me; float flat = new Vector2(to.x, to.z).magnitude; bool up = root.Rig.Supported; if (up && flat < near && Mathf.Abs(to.y) < 1f) return true;
            // Over the place: come down. Wedged somewhere: another way for a moment.
            if (!up && flat < near && to.y < .3f && to.y > -1.6f) { MmFly(new Vector3(to.x * 2f, -2.5f, to.z * 2f), now, dt); return false; }
            if (now > mmStillAt + 1.5f) { if (now < mmStillAt + 3f && (me - mmStill).magnitude < .4f) { mmDodge = now + .9f; mmDodges++; mmAsk = 0f; } mmStill = me; mmStillAt = now; }
            if (now < mmDodge) { Vector3 aside = Quaternion.AngleAxis(90f + 90f * (mmDodges % 4), Vector3.up) * new Vector3(to.x, 0f, to.z).normalized * 4f; aside.y = mmDodges % 2 == 0 ? 2.5f : -2.5f; MmFly(aside, now, dt); return false; }
            if (up && Mathf.Abs(to.y) < .5f && flat < 2.5f && ClubOpen(me + Vector3.up, new Vector3(to.x, 0, to.z).normalized, flat) >= flat - .05f) { MmWalk(goal); return false; }
            if ((goal - mmGoal).sqrMagnitude > 1f) { mmGoal = goal; mmTicket.Ready = false; mmAsk = 0f; }
            if (seekNav == null) { var world = new BotMove.R26BotWorldUnity(); world.Bind(root.Map, root.JumpPads); seekNav = BotMove.R26BotRuntime.NewNav(root.Map, world); }
            if (!mmTicket.Pending && now >= mmAsk) { mmAsk = now + 2.5f; seekNav.Ask(mmTicket, BotMove.R26BotWorldUnity.V(me + Vector3.up), BotMove.R26BotWorldUnity.V(goal + Vector3.up * 1.4f), true); mmPoint = 0; } if (mmTicket.Pending) seekNav.Tick(400, 400);
            Vector3 chest = me + Vector3.up, way = goal + Vector3.up * (flat > 1f ? 1.6f : .2f) - chest + Vector3.up;
            if (flat > 1.2f || Mathf.Abs(to.y) > 4f) if (mmTicket.Ready && mmTicket.Count > 0 && ClubOpen(chest, way.normalized, way.magnitude) < way.magnitude - .3f)
                {
                    int last = Mathf.Min(mmTicket.Count - 1, mmPoint + 5); for (int i = last; i > mmPoint; i--) { Vector3 p = BotMove.R26BotWorldUnity.U(mmTicket.Points[i]) - chest; if (ClubOpen(chest, p.normalized, p.magnitude) >= p.magnitude - .05f) { mmPoint = i; break; } }
                    Vector3 next = BotMove.R26BotWorldUnity.U(mmTicket.Points[Mathf.Min(mmPoint, mmTicket.Count - 1)]) - chest; if (next.magnitude < .9f && mmPoint < mmTicket.Count - 1) next = BotMove.R26BotWorldUnity.U(mmTicket.Points[++mmPoint]) - chest; way = next;
                }
            MmFly(MmSteer(now, way, way.normalized * Mathf.Clamp(way.magnitude * 2.6f, 2.5f, 9f)), now, dt); MmFace(way, dt); return false;
        }
        void MmFly(Vector3 want, float now, float dt)
        {
            Vector3 have = root.Rig.MotionVelocity; if (root.Rig.Supported && have.magnitude < 4f && now >= mmHop) { mmHop = now + .5f; SpeedModifierBus.RaiseVelocityImpulse((Vector3.up + want.normalized * .4f).normalized, 6f); have = root.Rig.MotionVelocity; }
            want.y += 9.8f * dt; if ((want - have).sqrMagnitude > .01f) SpeedModifierBus.RaiseVelocityImpulse((want - have).normalized, Mathf.Min((want - have).magnitude, 60f * dt));
        }
        void MmWalk(Vector3 goal) { Vector3 local = root.Rig.transform.InverseTransformDirection(Vector3.ProjectOnPlane(goal - root.Rig.transform.position, Vector3.up)); mmMove = local.magnitude < .06f ? Vector2.zero : Vector2.ClampMagnitude(new Vector2(local.x, local.z) * .8f, .45f); if (mmMove.magnitude > 0 && mmMove.magnitude < .2f) mmMove = mmMove.normalized * .2f; }
        void MmFace(Vector3 way, float dt)
        {
            way.y = 0; if (way.sqrMagnitude < .01f) return; root.Rig.transform.rotation = Quaternion.RotateTowards(root.Rig.transform.rotation, Quaternion.LookRotation(way), 240f * dt);
            var turn = root.Rig.transform.rotation; mmLeft = MmHead + turn * new Vector3(-.32f, -.35f, .35f); mmRight = MmHead + turn * new Vector3(.32f, -.35f, .35f); mmAim = turn;
        }

        /// <summary>ClubSteer takes a wall behind the goal for one in the way (it always looks 14 m ahead): with a clear way to the goal, go there.</summary>
        Vector3 MmSteer(float now, Vector3 to, Vector3 want) { float far = to.magnitude; return ClubOpen(MmHead - Vector3.up * .6f, to.normalized, far) >= far - .5f ? want : ClubSteer(now, MmHead, want); }
        /// <summary>To the north dock of the top floor, from where one sees the moon on its whole way: up the open shaft between two of the legs, then over.</summary>
        bool MmDock(float now, float dt)
        {
            Vector3 dock = new Vector3(-1.1f, 15f, 3.5f), me = MmMap(root.Rig.transform.position); bool up = root.Rig.Supported; float flat = new Vector2(me.x - dock.x, me.z - dock.z).magnitude;
            // A sky road over the dock will do as well as its boards.
            if (up && flat < 1f && me.y > dock.y - .4f && me.y < dock.y + 2.6f) return true;
            if (me.y < -.5f || Mathf.Abs(me.x) > 12f || Mathf.Abs(me.z) > 5.3f) { MmGo(MmWorld(new Vector3(-3.3f, Mathf.Max(1f, me.y), me.y > 14f ? 4.2f : 3.4f)), .3f, now, dt); return false; }
            Vector3 goal; bool shaft = Mathf.Abs(me.x + 3.3f) < .8f && me.z > 2.6f;
            if (me.y > 15.1f) { if (flat < .9f) { MmFly(new Vector3((dock.x - me.x) * 2f, -2.5f, (dock.z - me.z) * 2f), now + 99f, dt); return false; } goal = new Vector3(dock.x, 16.4f, dock.z); }
            else if (shaft) goal = new Vector3(-3.3f, me.y + 4f, 3.5f); else if (Mathf.Abs(me.x + 3.3f) < .8f) goal = new Vector3(-3.3f, me.y, 3.5f); else if (Mathf.Abs(me.z) > 1.8f && (me.x < -4.6f || me.x > -2.2f)) goal = new Vector3(me.x, me.y, 0f); else goal = new Vector3(-3.3f, me.y, me.z);
            Vector3 to = MmWorld(goal) - root.Rig.transform.position; if (to.magnitude < .05f) to = Vector3.up * .05f; MmFly(MmSteer(now, to, to.normalized * Mathf.Clamp(to.magnitude * 2.6f, 1.5f, 8f)), now, dt); MmFace(to, dt); return false;
        }

        // ---- a body that jumps by itself: what is under it, what moved it

        readonly System.Text.StringBuilder mmTrace = new System.Text.StringBuilder(); Vector3 mmFrameWas; float mmJumpAt, mmUnderAt; bool mmFrameKnown;
        void MmJumps(float now)
        {
            if (R23VRRig.NetBotTrace == null) R23VRRig.NetBotTrace = o => { if (mmTrace.Length < 700) mmTrace.Append(o).Append(' '); };
            Vector3 me = root.Rig.transform.position, was = mmFrameWas; bool known = mmFrameKnown; mmFrameKnown = true; mmFrameWas = me; string trace = mmTrace.ToString(); mmTrace.Length = 0; var moon = SpeedMoon.Active;
            if (known && Mathf.Abs(me.y - was.y) > .6f && now > mmJumpAt) { mmJumpAt = now + .3f; Write("m-jump", "clock " + N((float)root.MatchClock) + " from " + N(was) + " to " + N(me) + " | " + root.Rig.NetBotDiagnostics + " | " + trace + " | " + MmThings(me, Mathf.Min(was.y, me.y))); }
            if (moon != null && root.Rig.Supported && !root.Rig.OnMoon && now > mmUnderAt) { Vector3 p = moon.transform.InverseTransformPoint(me); if (Mathf.Abs(p.x) < 3.4f && Mathf.Abs(p.z) < 2.1f && p.y > -2f && p.y < 4f) { mmUnderAt = now + .3f; Write("m-under", "clock " + N((float)root.MatchClock) + " over the deck " + N(p) + " | " + root.Rig.NetBotDiagnostics + " | " + MmThings(me, me.y - 1f)); } }
        }
        static string MmThings(Vector3 me, float low)
        {
            string s = ""; foreach (var h in Physics.RaycastAll(new Vector3(me.x, me.y + 2.2f, me.z), Vector3.down, me.y + 2.7f - low, ~0, QueryTriggerInteraction.Collide)) { var t = h.collider.transform; s += t.name + "<" + (t.parent == null ? "-" : t.parent.name) + " layer " + t.gameObject.layer + (h.collider.isTrigger ? " trigger" : "") + " y " + N(h.point.y) + "; "; } return s.Length == 0 ? "nothing under it" : s;
        }

        // ---- "moon"

        void MmMoon(float now, float dt, R24LanLobby lobby, bool fight)
        {
            var moon = SpeedMoon.Active; if (moon == null) return; float t = fight ? (float)root.MatchClock : -1f; Vector3 deck = moon.Deck;
            if (fight) MmMoonPhotos(t);
            if (mmIndex == 2) { MmGallery(now, dt, lobby, moon); return; }
            if (mmIndex == 1 && fight && t > 81f && mmTour < 4) { MmTour(now, dt); return; }
            float place = mmIndex == 0 ? -1.3f : 1.3f; if (root.Rig.OnMoon) place += .5f * Mathf.Sin(now * .5f); Vector3 stand = MmWorld(new Vector3(deck.x + place, deck.y, 0f)), me = MmMap(root.Rig.transform.position);
            if (root.Rig.OnMoon) { MmFace(Vector3.right * (mmIndex == 0 ? 1f : -1f), dt); if (Mathf.Repeat(now, 9f) < 5f) MmWalk(stand); return; }
            if (now < mmFree) return; // just stepped or fell off: look first where it goes
            // From below: round the hull, not through it.
            if (me.y < deck.y - .4f && Mathf.Abs(me.x - deck.x) < 4.6f) { MmGo(MmWorld(new Vector3(Mathf.Clamp(me.x, -11f, 11f), deck.y + 1.4f, me.z < 0 ? -3.7f : 3.7f)), .3f, now, dt); return; }
            if (new Vector2(me.x - deck.x - place, me.z).magnitude < 1.1f && me.y > deck.y - .1f) { Vector3 v = root.Rig.MotionVelocity; if (!root.Rig.Supported) MmFly(new Vector3((deck.x + place - me.x) * 2f, Mathf.Max(-4f, v.y), -me.z * 2f), now + 99f, dt); return; }
            MmGo(stand, .5f, now, dt);
        }
        /// <summary>Every frame: does it still carry us, and if not, why not.</summary>
        void MmTrackRide(float now, R24LanLobby lobby)
        {
            var moon = SpeedMoon.Active; bool on = moon != null && root.Rig.OnMoon; R24LanHealthState h; lobby.TryReadHealth(lobby.OwnActor, out h); int spawn = h == null ? -1 : h.SpawnRevision;
            if (on) { if (!mmRode) { mmRode = true; mmRides++; Write("m-ride", "on at " + N(moon.Deck) + " clock " + N((float)root.MatchClock)); } mmOffAt = -1; mmRideWas = root.Rig.transform.position; mmRideSpawn = spawn; return; }
            if (!mmRode) return; if (mmOffAt < 0) { mmOffAt = now; return; } if (now - mmOffAt < .25f) return; mmRode = false; mmFree = now + .6f; mmLost++; Vector3 off = root.Rig.transform.position - mmRideWas;
            Write("m-ride", "off clock " + N((float)root.MatchClock) + " life " + (h == null ? "?" : h.Life.ToString()) + " spawn " + mmRideSpawn + ">" + spawn + " stage " + root.LanSession.Room.Stage + " moved " + N(off) + " speed " + N(root.Rig.MotionVelocity) + " moon " + (moon == null ? "-" : N(moon.Deck) + (moon.Riding ? " rides" : " rests")) + " corrected " + lobby.CorrectedRawTracking);
        }
        /// <summary>The pad on the stage (2), through the hole where the moon was, then the two pads in the freight shaft (0, 1).</summary>
        void MmTour(float now, float dt)
        {
            Vector3 me = MmMap(root.Rig.transform.position); if (mmTourPart == 0) { mmTourPart = 1; mmTourAt = now; mmTourFrom = me; Write("m-tour", mmTour + " sets out from " + N(me)); }
            int pad = mmTour == 0 ? 2 : mmTour - 2; bool hole = mmTour == 1; if (now - mmTourAt > 19f) { Write("m-tour", mmTour + " FAIL part " + mmTourPart + " at " + N(me) + " high " + N(mmHigh)); mmTour++; mmTourPart = 0; return; }
            Vector3 aim = hole ? MmHole + Vector3.up * 1.2f : MmPads[pad]; float flat = new Vector2(me.x - aim.x, me.z - aim.z).magnitude;
            if (mmTourPart == 1)
            {
                if (flat < (hole ? .8f : 1.3f) && me.y > aim.y - 1f && me.y < aim.y + 3.2f) { mmTourPart = 2; mmDownAt = now; mmHigh = mmLow = me.y; mmTourFrom = me; return; }
                if (hole) { Vector3 to = MmWorld(aim) - root.Rig.transform.position; if (me.y > -.6f && flat < 9f) MmFly(MmSteer(now, to, to.normalized * Mathf.Clamp(to.magnitude * 2.5f, 2f, 9f)), now, dt); else MmGo(MmWorld(new Vector3(-2.8f, 0f, 0f)), .4f, now, dt); } else MmGo(MmWorld(aim), .1f, now, dt); return;
            }
            // Hands off: gravity or the pad does the rest; the stick only helps onto the pad.
            mmHigh = Mathf.Max(mmHigh, me.y); mmLow = Mathf.Min(mmLow, me.y); if (!hole && mmHigh < mmTourFrom.y + 2.5f && root.Rig.Supported) MmWalk(MmWorld(aim));
            bool done = hole ? me.y < -4f && root.Rig.Supported : mmHigh > aim.y + 5f && root.Rig.Supported; if (!done) return;
            mmTourGood++; Write("m-tour", mmTour + " ok " + (hole ? "through the trapdoor" : "pad " + pad) + " from " + N(mmTourFrom) + " high " + N(mmHigh) + " lands " + N(me) + " after " + N(now - mmDownAt)); mmTour++; mmTourPart = 0; MmPhoto("tour" + mmTour);
        }
        /// <summary>From the dock of the top floor: single shots at whoever stands on the moon, where this machine shows them.</summary>
        void MmGallery(float now, float dt, R24LanLobby lobby, SpeedMoon moon)
        {
            if (!MmDock(now, dt)) return; string best = null; Vector3 chest = Vector3.zero; float far = 99f;
            foreach (var m in lobby.Members)
            {
                R24LanRemoteAvatar view; R24LanHealthState h; if (m.Actor == lobby.OwnActor || !root.LanSession.TryReadRemoteAvatar(m.Actor, out view) || view == null || !view.Visible || !lobby.TryReadHealth(m.Actor, out h) || h.Life != LifeState.Alive || !moon.Under(view.transform.position, .8f)) continue;
                Vector3 c = view.Head.position - Vector3.up * .45f; float d = Vector3.Distance(c, MmHead) + (m.Actor == mmPrey ? -2f : 0f) + (R24LanLobby.IsBotActor(m.Actor) ? 20f : 0f); if (d < far && AiClear(MmHead, c)) { far = d; best = m.Actor; chest = c; }
            }
            mmPrey = best; if (best == null) { MmFace(moon.transform.position - root.Rig.transform.position, dt); return; } MmHold("ump", now); MmFace(chest - MmHead, dt); MmAim(chest, now, .45f, 1.1f, moon.Riding ? "rides" : "rests");
        }
        void MmMoonPhotos(float t)
        {
            string rider = null; foreach (var m in root.LanSession.Lobby.Members) if (m.Actor != root.LanSession.Lobby.OwnActor && !R24LanLobby.IsBotActor(m.Actor) && rider == null) { R24LanRemoteAvatar view; if (root.LanSession.TryReadRemoteAvatar(m.Actor, out view) && view != null && view.Visible && SpeedMoon.Active.Under(view.transform.position, 1.2f)) rider = m.Actor; }
            foreach (int at in new[] { 20, 34, 36, 50, 74, 76, 95, 114, 116, 154 }) if (t > at && t < at + 2.5f && rider != null && Once("act photo" + at)) MmPhoto("at " + at + " rider " + rider, rider);
        }

        // ---- hands

        /// <summary>Takes that gun out of what we own.</summary>
        bool MmHold(string profile, float now)
        {
            if (root.Gameplay.HasWeapon && root.Gameplay.ActiveWeaponId == profile) return true; if (now < mmEquip) return false; mmEquip = now + .4f;
            foreach (string id in root.Gameplay.OwnedWeaponActionIds) if (root.Gameplay.ResolveWeaponProfile(id) == profile) { root.NetBotEquipOwned(id); return false; } return false;
        }
        /// <summary>Points the gun there and taps the trigger every so many seconds, once the gun shows where it should. Pumps and loads by itself.</summary>
        void MmAim(Vector3 at, float now, float every, float within, string note)
        {
            var g = root.Gameplay; if (!g.HasWeapon) return; string kind = g.ActiveWeaponId; Vector3 way = at - mmRight; R23ShotPose shown; bool have = g.TryReadDisplayedShotPose(out shown); Vector3 from = have ? V(shown.Origin) : mmRight;
            if (kind == R33StageRound.Shirt) way = V(R33StageRound.Lob(new Float3(from.x, from.y, from.z), new Float3(at.x, at.y, at.z))); else way = at - from; mmAim = Quaternion.LookRotation(way) * Quaternion.Inverse(R23TrackedGripPose.LocalRotation);
            if (g.ReloadStage == ReloadPhase.NeedsRack) { if (mmPump < 0) mmPump = now; float p = now - mmPump; mmLeft = g.ChargingGripPosition - (p > .25f ? R23TrackedGripPose.Forward(root.Rig.Right) * Mathf.Min(.13f, (p - .25f) * .8f) : Vector3.zero); mmLeftGrip = p > .08f && p < .7f ? .85f : 0f; if (p > .9f) mmPump = -1; return; } mmPump = -1;
            if (g.Ammo == 0 || g.Reloading) { if (now >= nextReload) { nextReload = now + .8f; g.Reload(); } return; }
            if (now < mmTap) { mmTrigger = now > mmTap - every + .12f ? 0f : 1f; return; }
            if (!have || Vector3.Angle(V(shown.Forward), way) > within || !AiClear(from, from + way.normalized * Mathf.Max(.1f, Vector3.Distance(from, at) - .7f))) return; mmTap = now + every; mmTrigger = 1f; mmFired++; Write("m-shot", kind + " at " + (mmPrey ?? "-") + " " + note + " from " + N(from) + " to " + N(at) + " clock " + N((float)root.MatchClock));
        }

        // ---- "guns"

        const float MmFirst = 16f, MmTurn = 13f, MmGive = 13f; static readonly string[] MmOrder = { R33StageRound.Shirt, R33StageRound.Record, "axe" };
        string MmActorOf(R24LanLobby lobby, int index) { foreach (var m in lobby.Members) if (!R24LanLobby.IsBotActor(m.Actor) && (index == 0 ? m.Host : m.Name == "GUEST " + index)) return m.Actor; return null; }
        void MmGuns(float now, float dt, R24LanLobby lobby)
        {
            float t = (float)root.MatchClock; if (mmMatch > 1) { MmStandAt(now, dt); return; } int block = t < MmFirst ? -1 : (int)((t - MmFirst) / MmTurn);
            if (block < 9) { if (block < 0)
                {
                    // Lets go of a starter in the first life: the respawn must bring it back, and it must stay.
                    if (MmStandAt(now, dt) && t > 9f) foreach (string id in root.Gameplay.OwnedWeaponActionIds) if (id == "ump" && Once("act spare")) { Write("m-give", "spare " + id); root.NetBotDrop(id); }
                    return;
                } float into = t - MmFirst - block * MmTurn; MmDuel(now, dt, lobby, block, into); return; }
            float g = t - MmFirst - 9 * MmTurn; int k = (int)(g / MmGive); if (k > 2) { MmStandAt(now, dt); return; } MmHandOver(now, dt, lobby, k, g - k * MmGive);
        }
        bool MmStandAt(float now, float dt) { bool there = MmGo(MmWorld(MmPlaces[Mathf.Min(2, mmIndex)]), .35f, now, dt); if (there) MmFace(MmWorld(Vector3.zero) - root.Rig.transform.position, dt); return there; }
        void MmDuel(float now, float dt, R24LanLobby lobby, int block, float into)
        {
            string gun = MmOrder[block / 3]; int who = block % 3; if (mmBlock != block) { mmBlock = block; mmFired = 0; mmSwing = -1; if (mmIndex == who) Write("m-turn", block + " " + gun + " by " + mmIndex); }
            if (mmIndex != who) { MmStandAt(now, dt); if (into > 3f && into < 3.2f && mmIndex == (who + 2) % 3 && Once("act duel" + block)) MmPhoto("duel " + gun, MmActorOf(lobby, who)); return; }
            string prey = MmActorOf(lobby, (who + 1) % 3); R24LanRemoteAvatar view; mmPrey = prey; bool there = gun == "axe" && into > 1f && into < 10f || MmStandAt(now, dt); if (!MmHold(gun, now) || prey == null || !root.LanSession.TryReadRemoteAvatar(prey, out view) || view == null || !view.Visible) return; Vector3 chest = view.Head.position - Vector3.up * .45f;
            if (gun != "axe") { if (!there && into < 6f || into < 2f || into > MmTurn - 2f) return; MmFace(chest - MmHead, dt); if (mmFired < 3) MmAim(chest, now, gun == R33StageRound.Shirt ? 1.6f : 1.05f, 1.6f, "duel"); else if (Once("act seen" + block)) MmPhoto("after " + gun, prey); return; }
            if (into < 1f || into > 10f) return; Vector3 way = Vector3.ProjectOnPlane(chest - MmHead, Vector3.up); float far = way.magnitude; way /= Mathf.Max(.01f, far); MmFace(way, dt); if (mmSwing < 0 && far > 1.5f) { MmGo(view.transform.position - way * 1.3f, .15f, now, dt); return; } MmWalk(view.transform.position - way * 1.3f); MmChop(now, chest, way, 3);
        }
        /// <summary>One chop from right to left through the chest every .8 s, at three meters a second.</summary>
        void MmChop(float now, Vector3 chest, Vector3 way, int most)
        {
            if (mmSwing < 0) mmSwing = now; float into = now - mmSwing; int k = (int)(into / .8f); float p = into - k * .8f; if (k >= most) return; Vector3 side = Vector3.Cross(Vector3.up, way), middle = chest - way * .86f; const float half = .42f, last = .28f; if (p < last && Once("act chop" + mmBlock + "." + k + "." + mmMatch)) { mmFired++; Write("m-shot", "axe at " + (mmPrey ?? "-") + " chop " + k + " from " + N(MmHead) + " to " + N(chest) + " clock " + N((float)root.MatchClock)); }
            Vector3 blade = p < last ? Quaternion.AngleAxis(Mathf.Lerp(52f, -52f, p / last), Vector3.up) * way : Vector3.up, face = p < last ? Vector3.Cross(blade, Vector3.up) : -side; float at = p < last ? Mathf.Lerp(half, -half, p / last) : Mathf.Lerp(-half, half, Mathf.Clamp01((p - last) / (.72f - last)));
            mmRight = middle + side * at - (p < last ? Vector3.zero : way * .7f); mmAim = Quaternion.LookRotation(face, blade) * Quaternion.Inverse(R23TrackedGripPose.LocalRotation); mmGrip = .8f;
        }
        /// <summary>Number k lets go of a gun; the next one, who made room for it before, walks over and takes it.</summary>
        void MmHandOver(float now, float dt, R24LanLobby lobby, int k, float into)
        {
            string gun = MmOrder[k]; int taker = (k + 1) % 3; var g = root.Gameplay; bool home = false; if (mmIndex != taker || into < 6f) home = MmStandAt(now, dt);
            string mine = null; int count = 0; foreach (string id in g.OwnedWeaponActionIds) if (g.ResolveWeaponProfile(id) == gun) { mine = id; count++; }
            if (mmIndex == k && home && into > 4f && mine != null && Once("act give" + k)) { Write("m-give", gun + " " + mine); root.NetBotDrop(mine); }
            if (mmIndex == taker && home && into > .5f && into < 3f && mine != null && Once("act room" + k)) { Write("m-give", "makes room " + gun + " " + mine); root.NetBotDrop(mine); }
            if (into > 5.6f && into < 5.9f && Once("act look" + k)) { MmPhoto("ground " + gun, MmActorOf(lobby, k)); Write("m-place", gun + " " + MmOnGround()); }
            if (mmIndex != taker || into < 6f) return; if (mine != null) { if (mmDone.Contains("act room" + k) && Once("act took" + k)) { Write("m-took", gun + " " + mine + " after " + N(into - 6f)); mmThrown++; } MmHold(gun, now); MmStandAt(now, dt); return; }
            // The one that lies nearest to whoever let go of it.
            var from = MmWorld(MmPlaces[k]); string take = null; Vector3 center = Vector3.zero; float best = 9f; foreach (string id in g.WorldWeaponActionIds) { string instance; Vector3 c, at; Quaternion turn; if (g.ResolveWeaponProfile(id) == gun && g.TryReadWorldWeapon(id, out instance, out c, out at, out turn) && (c - from).magnitude < best) { best = (c - from).magnitude; take = id; center = c; } }
            if (take == null) return; Vector3 flat = Vector3.ProjectOnPlane(center - root.Rig.transform.position, Vector3.up); if (flat.magnitude > .75f) { MmGo(new Vector3(center.x, root.Rig.transform.position.y, center.z), .7f, now, dt); return; }
            MmFace(flat, dt); if (g.HasWeapon) { g.HolsterCurrent(); return; } mmRight = center - flat.normalized * .1f; mmAim = Quaternion.LookRotation(center - mmRight) * Quaternion.Inverse(R23TrackedGripPose.LocalRotation); mmGrip = Mathf.Repeat(now, 1f) < .6f ? .9f : 0f;
        }

        void MmPlanChecks(List<string> pass, List<string> fail)
        {
            Write("m-sum", "rides " + mmRides + " lost " + mmLost + " tour " + mmTourGood + "/4 fired " + mmFired + " took " + mmThrown);
            if (mmPlan == "moon" && mmIndex < 2) Check(pass, fail, "rode-the-moon", mmRides > 0); if (mmPlan == "moon" && mmIndex == 1 && Arg("-ashfallNetBotLate") != "true") Check(pass, fail, "trapdoor-and-pads", mmTourGood >= 4); if (mmPlan == "guns") Check(pass, fail, "took-a-gun-from-the-ground", mmThrown > 0);
        }
    }
}
#endif
