#if UNITY_6000_0_OR_NEWER
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.Speed.Pit;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.UI.Zine;

namespace Ashfall.Integration.Playable
{
    // THE PIT: the crawl. One floor at a time stands on the stage; everything it needs is made on the way in and gone on the way out.
    public sealed partial class R23PlayableLoop
    {
        internal PitGate Pit { get; private set; } Coroutine pitLoading; PitStage pitWaiting; bool pitShared; float pitFar;
        internal bool PitLoading { get { return pitLoading != null; } }
        /// <summary>THE PIT has a walking pace of its own (PitWalk, 100 % at first), whatever WALK SPEED says upstairs.</summary>
        R23UiSettings PitFeet(R23UiSettings all) { return Pit == null ? all : all.With(walk: PitWalk.Value); }
        internal void PitWalkChanged() { if (Pit != null && UI != null) Rig.ApplySettings(PitFeet(UI.Settings)); }
        float PitPace { get { return Pit == null ? 1f : Pit.Pace; } }

        internal void StartPit(PitTrip trip)
        {
            if (!Ready || switchingMap || trip == null || pitLoading != null) return; if (LanSession != null && LanSession.InEncoreRoom) { LanSession.StartPitForRoom(trip); return; } // the host opens it for everybody
            ReturnToLobby(); if (!Lobby.Visible || LanSession?.Lobby != null) return; pitLoading = StartCoroutine(LoadPit(trip, null));
        }
        /// <summary>With the room (R24LanSession.SyncPit): from the room lobby or from the floor above, without leaving the room.</summary>
        internal bool StartPitOnline(IPitWire wire, PitTrip trip)
        {
            if (!Ready || switchingMap || wire == null || Lobby == null || pitLoading != null || raceLoading != null) return false; if (Heist != null) EndSkyjack(); if (!Lobby.Visible || Pit != null) lanHome.WorldHome(ReturnToLobby); if (!Lobby.Visible) return false; pitLoading = StartCoroutine(LoadPit(trip, wire)); return true;
        }
        /// <summary>The room called it off while the floor was still loading here.</summary>
        internal void CancelPitLoading() { if (pitLoading == null) return; StopCoroutine(pitLoading); pitLoading = null; if (pitWaiting != null) { DropPit(pitWaiting); pitWaiting = null; } }
        IEnumerator LoadPit(PitTrip trip, IPitWire net)
        {
            var stage = PitStage.Create(this, transform); pitWaiting = stage; Lobby.Hide(); Preview?.Hide(); UI.ClearMenuAnchor(); int number = System.Array.IndexOf(PitFloors.All, trip.Slug); UI.BeginLoading(number >= 0 ? PitFloors.Titles[number] : trip.Slug == Speed.Pit.Floors.AfterParty.Name ? "THE AFTERPARTY" : "THE PIT"); stage.StartCoroutine(stage.Prepare(trip, false)); /* on the stage: called off together */
            while (!stage.Ready && stage.Failure == null) { UI.SetLoadingProgress(PitFloors.Underway(trip.Slug), stage.Progress); yield return null; } pitLoading = null; pitWaiting = null;
            if (stage.Failure != null) { Debug.LogWarning("PIT could not load: " + stage.Failure); DropPit(stage); roundStarted = false; if (net != null) { LanSession?.PitFailed(); ReturnToLobbyForLanTransition(); } else ReturnToLobby(); yield break; } BeginPit(stage, net);
        }
        void BeginPit(PitStage stage, IPitWire net)
        {
            pitShared = Gameplay.SharedProjectileAuthority; pitFar = Rig.Head.farClipPlane; Gameplay.ResetRound(); Gameplay.ConfigureLocalMatchLoadout(new int[0]); PitTools.EmptyPockets(Gameplay); PitNoKit(); ZineHudBand.OnFoot = true; SpeedHeat.ClearMods(); Gameplay.SetGameplayPaused(false); Gameplay.SetWeaponPresentationSuppressed(false); Gameplay.SetLocalMatchInfiniteAmmo(false); Gameplay.SharedProjectileAuthority = false; Rig.Head.farClipPlane = 260f; Rig.JetLocked = Rig.GlideLocked = true; PitHands(PitPowers.None); roundStarted = true; Rig.GameplayBlocked = false; UI.SetPlaying();
            Pit = new PitGate { Stage = stage }; Rig.ApplySettings(PitFeet(UI.Settings)); stage.Radio.Shown = stage.Speaks; stage.Enter(net); PitCareer.Open(stage); stage.Go();
        }
        void TickPit()
        {
            var stage = Pit.Stage; bool alone = stage.Run.Net == null, playing = UI.Page == R23UiPage.Playing && !PitTest.Masked && (Diagnostics.R30PerfTour.WithoutHeadset || PitTest.Driving || Rig.SessionFocused && Rig.Tracking && !Rig.Paused); if (alone) stage.Pause(!playing); if (alone && !playing) return; stage.Step(PitTest.Dt > 0f ? PitTest.Dt : Time.unscaledDeltaTime, playing); if (stage.Finished && !stage.Left) { stage.Left = true; PitCleared(); }
        }
        bool StepPitScore(bool on)
        {
            if (Pit == null) return false; var s = UI.Settings; var run = Pit.Stage.Run; float master = flashWorldGain; if (run.Score != null) { run.Score.Volume = on ? s.MusicVolume : 0f; run.Score.Duck = Pit.Stage.Radio.Talking ? .55f : 1f; } run.Sound.Volume = on ? s.SfxVolume * master : 0f; Pit.Stage.Radio.Volume = on ? s.VoiceVolume : 0f; return true;
        }
        /// <summary>The lift: down to the next floor with what you carry, or home with the song.</summary>
        void PitCleared()
        {
            var old = Pit.Stage; string next = PitFloors.Lift(old.Trip.Slug); if (old.Link != null && !old.Link.Host) return; /* the host takes the room along */ if (next == null || PitFloors.Make(next) == null) { ReturnToLobby(); return; }
            StartPit(new PitTrip { Slug = next, Level = old.Trip.Level, Falls = old.Trip.Falls + old.Run.Falls, Seconds = old.Trip.Seconds + old.Run.Script.Seconds });
        }
        void RestartPit() { var stage = Pit.Stage; if (stage.Link != null && !stage.Link.Host) return; UI.SetPlaying(); stage.Run.Script.Restart(); }
        /// <summary>A level is a map with its own sky and light, and Destroy waits for the end of the frame: put its light out now, or it takes the sky of the street with it (0.5.1).</summary>
        static void DropPit(PitStage stage) { if (stage.Run != null && stage.Run.Floor != null && stage.Run.Floor.Scene != null) stage.Run.Floor.Scene.SetWorldVisible(false); Destroy(stage.gameObject); }
        void EndPit()
        {
            CancelPitLoading(); if (Pit == null) return; ZineHudBand.OnFoot = false; var stage = Pit.Stage; PitCareer.Close(stage); stage.Close(); Pit = null; if (UI != null) Rig.ApplySettings(UI.Settings); DropPit(stage); Rig.JetLocked = Rig.GlideLocked = false; Rig.PitSwims = null; Rig.PitFloats = null; Rig.PitHooks = null; PitWater.Off(); PitHands(null); if (Rig.Head != null) Rig.Head.farClipPlane = pitFar;
            if (Gameplay != null) { Gameplay.ResetRound(); Gameplay.SharedProjectileAuthority = pitShared; }
        }

        // ---- what a room gives back: walls to climb and fling from, jetpack, wings, the builder
        PitPowers? pitHands; bool pitBuilt, pitEndless, pitPieces; System.Func<Collider, bool> pitClimb, pitBuild;
        /// <summary>null: THE PIT is over, everything as it was.</summary>
        internal void PitHands(PitPowers? now)
        {
            if (now == pitHands || Activities == null || Climbing == null) return; if (!pitHands.HasValue) { pitBuilt = Activities.ConstructionEnabled; pitEndless = Activities.InfiniteBuilds; pitPieces = Activities.ExpandedBuilds; pitClimb = Climbing.AdditionalStaticTerrain; pitBuild = Activities.AdditionalStaticTerrain; }
            bool before = pitHands.HasValue && (pitHands.Value & PitPowers.Build) != 0, build = now.HasValue && (now.Value & PitPowers.Build) != 0, first = !pitHands.HasValue; pitHands = now;
            if (!now.HasValue) { Climbing.ResetMotion(); Climbing.AdditionalStaticTerrain = pitClimb; Activities.AdditionalStaticTerrain = pitBuild; Activities.ConfigureMatchConstruction(pitBuilt, pitEndless, pitPieces); return; }
            if (first) { Climbing.AdditionalStaticTerrain = c => pitHands.HasValue && (pitHands.Value & PitPowers.Climb) != 0 && PitSolid(c); Activities.AdditionalStaticTerrain = PitSolid; } if (first || build != before) Activities.ConfigureMatchConstruction(build, true, true); if ((now.Value & PitPowers.Climb) == 0) Climbing.ResetMotion();
        }
        bool PitSolid(Collider c) { return c != null && Pit != null && Pit.Stage != null && Pit.Stage.Run.Floor != null && Pit.Stage.Run.Floor.Owns(c); }

        // ---- the wheel (hold A) shows what you carry
        void PitOptions(List<R23LoadoutOption> options)
        {
            if (Pit == null) return; var tools = Pit.Stage.You == null ? null : Pit.Stage.You.Tools; if (tools == null) return; int hand = ControlWeaponHand; var hooker = Pit.Stage.You; if (hooker.HasHook) options.Add(KeepRow(PitId("grapple"), "HOOK", hooker.HookAway ? "TAKE IT OUT" : "PUT IT AWAY", 1, !hooker.HookAway, 1 - hand, "grapple")); /* 0.5.5 */ foreach (var c in tools.Bag) if (c.What == "shield") options.Add(KeepRow(PitId(c.What), c.Tool.Label, tools.Slung ? "PUT IT ON" : "PUT IT AWAY", 1, !tools.Slung, 1 - hand, c.What)); /* 0.5.3 */ else if (c.Tool != null) options.Add(KeepRow(PitId(c.What), c.Tool.Label, c.Tool.Detail, 1, tools.Held == c, hand, c.What));
        }
        static readonly Dictionary<string, string> pitIds = new Dictionary<string, string>(); static string PitId(string what) { string id; if (!pitIds.TryGetValue(what, out id)) pitIds[what] = id = "pit:" + what; return id; }
        internal void PitWheel(List<R23LoadoutOption> options) { PitOptions(options); }
        /// <summary>Nothing of the kit from upstairs comes along: grenades and shields of the last match would lie on the wheel, and no hand could take them (0.5.0: FLASHBANG, NERVE JAR).</summary>
        void PitNoKit()
        {
            StowPaddles(); Consumables.CancelGestures(); Consumables.ClearCarriedForRespawn(); if (Explosives == null) return; Explosives.Stow(); foreach (var item in Explosives.OwnedItems) Explosives.ReconcileNetworkItem(item.Id, false, true);
        }
        /// <summary>The builder works with the gun hand, and only while nothing is in it (0.5.1): a gun in the hand shoots.</summary>
        bool PitEmptyHand { get { return Pit == null || Pit.Stage == null || Pit.Stage.You == null || Pit.Stage.You.Tools.Held == null; } }
        // Every thing keeps its seat on the wheel as long as you carry it: guns to the right, things to swing to the left, worn ones at the top and at the bottom. The hand finds them without looking.
        static readonly int[] gunSeats = { 0, 1, 6, 2, 7, 5, 3, 4 }, swingSeats = { 4, 3, 5, 7, 2, 6, 1, 0 }, wornSeats = { 2, 7, 5, 6, 3, 1, 4, 0 }; readonly string[] pitSeats = new string[Input.R23WeaponWheelRules.MaximumSlots]; readonly R23LoadoutOption[] pitSeated = new R23LoadoutOption[Input.R23WeaponWheelRules.MaximumSlots];
        R23LoadoutOption[] PitSeats(List<R23LoadoutOption> options)
        {
            var seats = pitSeated; for (int i = 0; i < pitSeats.Length; i++) { var id = pitSeats[i]; seats[i] = null; if (id == null) continue; foreach (var o in options) if (o.Id == id) { seats[i] = o; break; } if (seats[i] == null) pitSeats[i] = null; }
            foreach (var o in options)
            {
                if (System.Array.IndexOf(seats, o) >= 0) continue; string what = o.Id.StartsWith("pit:", System.StringComparison.Ordinal) ? o.Id.Substring(4) : "gun:" + o.ProfileId; foreach (int s in PitTools.Worn(what) || what == "grapple" ? wornSeats : PitTools.Shoots(what) ? gunSeats : swingSeats) if (seats[s] == null) { seats[s] = o; pitSeats[s] = o.Id; break; }
                if (System.Array.IndexOf(seats, o) < 0 && what != "shield") for (int s = 0; s < seats.Length; s++) if (seats[s] != null && seats[s].Id == "pit:shield") { seats[s] = o; pitSeats[s] = o.Id; break; } /* nine things, eight seats: the shield can do without */
            }
            return seats;
        }
        /// <summary>What the wheel writes under a picture: rounds in it (-1: it has none to count) and in the pocket.</summary>
        int WheelRounds(string id, string profile, out int reserve)
        {
            reserve = -1; if (id.StartsWith("pit:", System.StringComparison.Ordinal)) { var tools = Pit == null || Pit.Stage.You == null ? null : Pit.Stage.You.Tools; if (tools != null) foreach (var c in tools.Bag) if (PitId(c.What) == id) return c.Tool == null ? -1 : c.Tool.Count; return -1; }
            if (!Gameplay.OwnsWeapon(id) || HandsWeapons.R23HandsWeapons.WeaponCapacity(profile) <= 0) return -1; reserve = Gameplay.ReadReserve(id); return Gameplay.ReadWeaponState(id).Loaded;
        }
        bool PitEquip(string id, int hand) { return Pit.Stage.You != null && Pit.Stage.You.Tools.Awake && Pit.Stage.You.Tools.Pick(id); }
        /// <summary>One of our things has just left the hand: the guns hear of it now, not one frame later.</summary>
        internal void PitHandsFree() { Gameplay.UpdateInputAvailability(AvailabilityFrame()); }
        internal void PitLoadoutChanged() { RefreshLoadout(); }
        R23HudSnapshot PitHud(R23HudSnapshot s)
        {
            if (Pit == null || Pit.Stage.You == null) return s; var t = Pit.Stage.You.Tools.Tool; if (t == null) return s; return new R23HudSnapshot(s.Health, s.MaxHealth, Mathf.Max(0, t.Count), 0, t.Count >= 0, false, t.Label, s.Hits, s.Shield, s.MaxShield, s.Stamina, s.MaxStamina, s.BuildCharges, s.Movement, "");
        }
    }

    /// <summary>What the rest of the game may ask about the crawl.</summary>
    /// <summary>How fast one walks in THE PIT: 1.00 is a brisk walk (4.5 m/s with a gun in the hand, 5.5 without; PitStage.Stride). Kept on this headset.</summary>
    public static class PitWalk
    {
        const string Key = "speed.pit.walk"; public const float Least = .5f, Most = 2.5f; static float now = -1f;
        public static float Value { get { if (now < 0f) now = Mathf.Clamp(PlayerPrefs.GetFloat(Key, 1f), Least, Most); return now; } set { now = Mathf.Clamp(value, Least, Most); PlayerPrefs.SetFloat(Key, now); PlayerPrefs.Save(); var loop = Object.FindAnyObjectByType<R23PlayableLoop>(); if (loop != null) loop.PitWalkChanged(); } }
    }

    internal sealed class PitGate
    {
        internal PitStage Stage; internal bool HandBusy(int hand) { return Stage != null && Stage.You != null && Stage.You.Tools.InHand(hand); }
        internal float Pace { get { var you = Stage == null ? null : Stage.You; return you == null ? 1f : you.Down ? .22f : you.Pace * Stage.Stride; } }
    }

    public sealed partial class R23VRRig { /// <summary>THE PIT: no wings down there.</summary>
        public bool GlideLocked; /// <summary>THE PIT: the free hand builds while the other one keeps its gun.</summary>
        internal bool PitWarm; internal void PitRefuel(float dt) { jetPack.Fuel = Mathf.Min(1f, jetPack.Fuel + dt * (Jetting ? .18f : .36f)); } }
}
#endif
