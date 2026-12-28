#if UNITY_6000_0_OR_NEWER
using System.Collections;
using UnityEngine;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.UI;

namespace Ashfall.Integration.Playable
{
    public sealed partial class R23PlayableLoop
    {
        public SkyjackRun Heist { get; private set; }
        // The course being flown. It outlives a run, so AGAIN is a countdown (SkyjackStage).
        SkyjackStage raceStage; Coroutine raceLoading; bool raceEntered;
        float previousFar;
        internal bool RaceLoading { get { return raceLoading != null; } }
        // ENCORE online: the room's race adapter while this member flies a room race (null offline).
        ISkyjackNet skyjackNet;
        // A room sets host-authoritative projectiles (no local bullet flights, so no LocalBulletSegment): the race judges
        // its own bullets (SkyjackRun.Bullet / NetBullet), so local flights are on during the race (HARNESS lan-2: 0 bullets).
        bool previousSharedProjectiles;

        /// <summary>The race the home wall has selected.</summary>
        public void StartSkyjack() { StartRace(RacePlan.Race(SkyjackCourses.Soundhole)); }

        public void StartRace(RacePlan plan)
        {
            if (!Ready || switchingMap || plan == null) return;
            // ENCORE online (Networking/R28LanSession.Encore.cs): in a room the host starts the race for everyone and a
            // guest is told the host does; nobody leaves the room. Outside a room the race starts offline as before.
            if (LanSession != null && LanSession.InEncoreRoom) { if (skyjackNet == null) LanSession.RouteEncoreStart(plan.Course, plan.Tonight); return; }
            // Leave network play and clear transient world owners through the normal home boundary.
            ReturnToLobby();
            if (!Lobby.Visible || LanSession?.Lobby != null) return;
            if (raceLoading != null) return;
            if (plan.Course.Folder == null) { BeginSkyjackRun(null, plan, null, false); return; }
            raceLoading = StartCoroutine(LoadRace(plan, null));
        }

        // A course that comes as files: the ordinary loading card while its scenery streams in, then the countdown.
        IEnumerator LoadRace(RacePlan plan, ISkyjackNet net)
        {
            var stage = SkyjackStage.Create(transform); loadingStage = stage;
            Lobby.Hide(); Preview?.Hide(); UI.ClearMenuAnchor();
            UI.BeginLoading(plan.Course.Title);
            stage.Show(false);
            stage.gameObject.SetActive(true);
            var prepare = StartCoroutine(stage.Prepare(plan.Course, Rig.Head));
            while (!stage.Ready && stage.Failure == null) { UI.SetLoadingProgress("PRESSING THE RECORD", stage.Progress); yield return null; }
            raceLoading = null; loadingStage = null;
            if (stage.Failure != null)
            {
                Debug.LogWarning("RACE " + plan.Course.Id + " could not load: " + stage.Failure);
                Destroy(stage.gameObject);
                roundStarted = false;
                ReturnToLobby();
                yield break;
            }
            BeginSkyjackRun(net, plan, stage, false);
        }

        SkyjackStage loadingStage;
        /// <summary>The room called the race off while its course was still loading here.</summary>
        internal void CancelRaceLoading()
        {
            if (raceLoading == null) return; StopCoroutine(raceLoading); raceLoading = null;
            if (loadingStage != null) { Destroy(loadingStage.gameObject); loadingStage = null; }
        }

        // Room race entry (R24LanSession.SyncEncore): from the room lobby, without leaving the room.
        internal bool StartSkyjackOnline(ISkyjackNet net) { return StartSkyjackOnline(net, SkyjackCourses.Soundhole); }
        internal bool StartSkyjackOnline(ISkyjackNet net, SkyjackCourse course, string heading = "", TonightEvent tonight = null)
        {
            if (!Ready || switchingMap || net == null || Lobby == null) return false;
            if (Heist != null) EndSkyjack();
            // Local menu only (the shared-world HOME path): never LeaveForHome, which would leave or reroute the room.
            if (!Lobby.Visible) lanHome.WorldHome(ReturnToLobby);
            if (!Lobby.Visible) return false;
            var plan = RacePlan.Race(course); plan.Tonight = tonight; if (!string.IsNullOrEmpty(heading)) plan.Heading = heading;
            if (course.Folder == null) { BeginSkyjackRun(net, plan, null, false); return true; }
            if (raceLoading != null) return false;
            raceLoading = StartCoroutine(LoadRace(plan, net));
            return true;
        }

        void BeginSkyjackRun(ISkyjackNet net, RacePlan plan, SkyjackStage stage, bool again)
        {
            if (stage == null) { stage = SkyjackStage.Create(transform); stage.PrepareNow(plan.Course); }
            raceStage = stage;
            if (!raceEntered)
            {
                raceEntered = true;
                Lobby.Hide();
                Preview?.Hide();
                UI.ClearMenuAnchor();
                previousSharedProjectiles = Gameplay.SharedProjectileAuthority;
                previousFar = Rig.Head.farClipPlane;
            }
            Gameplay.ResetRound();
            PitNoKit(); // 0.5.6: grenades, shields and food of the last match stay behind
            ArmRacer();
            SpeedTonight.Playing = plan.Tonight;
            SpeedHeat.ClearMods(); if (plan.Twisted("warp_fest")) SpeedHeat.GainMod = 2f;
            Gameplay.SetGameplayPaused(false);
            Gameplay.SetWeaponPresentationSuppressed(false);
            Gameplay.SetLocalMatchInfiniteAmmo(true);
            Gameplay.SharedProjectileAuthority = false;
            Rig.Head.farClipPlane = stage.FarClip;
            stage.Show(true);
            roundStarted = true;
            Rig.GameplayBlocked = false;
            UI.SetPlaying();
            Heist = new GameObject("Skyjack").AddComponent<SkyjackRun>();
            Heist.transform.SetParent(transform, false);
            skyjackNet = net;
            Heist.Initialize(this, net, plan, stage, again);
        }

        // 0.5.5: no guns in a race (the Dec 27 playtest: "getting rid of the population 1 guns for the race?" "Yeah, that makes sense").
        // Your own blade if your kit has one, else the katana; the pedals do the rest.
        void ArmRacer()
        {
            string blade = SpeedStartingLoadout.RaceBlade;
            if (!Gameplay.ConfigureLocalMatchLoadout(new[] { R23HandsWeapons.WeaponCatalogIndex(blade) }))
            {
                blade = "katana";
                Gameplay.ConfigureLocalMatchLoadout(new[] { R23HandsWeapons.WeaponCatalogIndex(blade) });
            }
            Gameplay.SelectWeapon(blade);
        }

        /// <summary>The same course again: about three seconds to the green light, nothing is rebuilt.</summary>
        public void AgainSkyjack(RacePlan plan = null)
        {
            if (Heist == null || skyjackNet != null || raceStage == null) return;
            plan = plan ?? Heist.Plan;
            var stage = raceStage;
            Heist.Detach(); Destroy(Heist.gameObject); Heist = null;
            stage.World.Restart();
            SpeedModifierBus.RaiseSfx("again", Vector3.zero, .8f); Progression.ProgressionRuntime.Tally("again");
            if (Heat != null) Heat.ResetHeat();
            BeginSkyjackRun(null, plan, stage, true);
        }

        void TickSkyjack()
        {
            if (skyjackNet != null)
            {
                // A room race runs on the shared clock: it keeps stepping while this headset is paused or unfocused (the host
                // also simulates the bots for everyone). When it is done the member returns to the room lobby, not home.
                if (UI.Page == R23UiPage.Loading || UI.Page == R23UiPage.Error) return;
                if (Heist.Step(Time.unscaledDeltaTime)) LanSession?.EncoreRaceDone();
                return;
            }
            if (UI.Page != R23UiPage.Playing || !Diagnostics.R30PerfTour.WithoutHeadset && (!Rig.SessionFocused || !Rig.Tracking || Rig.Paused)) return;
            if (Heist.Step(Time.unscaledDeltaTime)) FinishSkyjack();
        }

        /// <summary>The run is over: fly what the player picked, or go home (also called by the editor smoke).</summary>
        public void FinishSkyjack()
        {
            if (Heist == null) return;
            var next = Heist.Next;
            if (next == null) { ReturnToLobby(); return; }
            if (raceStage != null && next.Course == raceStage.Course) { AgainSkyjack(next); return; }
            StartRace(next);
        }

        void EndSkyjack()
        {
            skyjackNet = null;
            if (raceLoading != null) { StopCoroutine(raceLoading); raceLoading = null; }
            if (Heist == null) return;
            Heist.Detach();
            Destroy(Heist.gameObject);
            Heist = null;
            if (raceStage != null) { raceStage.Show(false); Destroy(raceStage.gameObject); raceStage = null; }
            raceEntered = false; SpeedTonight.Playing = null; SpeedHeat.ClearMods();
            if (Rig != null && Rig.Head != null) Rig.Head.farClipPlane = previousFar;
            if (Gameplay != null) { Gameplay.SetLocalMatchInfiniteAmmo(false); Gameplay.ResetRound(); Gameplay.SharedProjectileAuthority = previousSharedProjectiles; }
        }
    }

    public sealed partial class R23VRRig
    {
        /// <summary>MUTE (a race pedal): no jet while it is on.</summary>
        public bool JetLocked;
        // MIC STAND carries 15% less fuel: every sip and every full tank is that much smaller.
        static float SkyjackTank { get { return Mathf.Clamp(SpeedGliders.Current.Fuel, .5f, 1f); } }
        internal void ChargeSkyjackPack() { jetPack.Fuel = SkyjackTank; }
        internal void TopUpSkyjackPack(float amount) { jetPack.Fuel = Mathf.Min(SkyjackTank, jetPack.Fuel + amount * SkyjackTank); }
    }
}
#endif
