#if UNITY_6000_0_OR_NEWER && UNITY_EDITOR
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>What editor smokes and captures need from the race (the editor assembly cannot see internals). Never in a build.</summary>
    public static class SkyjackTest
    {
        public static void Toys(bool on) { SpeedToybox.TestAll(on); }
        /// <summary>The band has learned nothing about you yet.</summary>
        public static void FreshForm() { RaceForm.Test(0); }

        public static SkyjackRun Start(R23PlayableLoop loop, string course, bool trial = false)
        {
            var c = SkyjackCourses.Find(course);
            loop.StartRace(trial ? RacePlan.TimeTrial(c) : RacePlan.Race(c));
            return loop.Heist;
        }

        /// <summary>HEAT and the boosts, as the game loop steps them each frame.</summary>
        public static void StepSpeed(R23PlayableLoop loop, float dt)
        {
            SpeedHeat.Racing = true;
            loop.Heat.Step(dt, true, true);
            loop.SpeedBoosts.TestStep(dt);
        }

        public static void ForgetWarps() { WarpPrompt.Forget(); }
        public static bool PostersVisible() { var p = SpeedPosters.Current; if (p == null) return false; foreach (var r in p.GetComponentsInChildren<Renderer>()) if (r.enabled) return true; return false; }
        /// <summary>Hits the nearest rival with a few bullets; returns how much of its bar is left, and where it is.</summary>
        public static float Wound(SkyjackRun run, float damage, int bullets, out Vector3 at, out Vector3 way) { return run.TestWound(damage, bullets, out at, out way); }
        public static bool WarpReady => SpeedHeat.Meter.Ready;
        public static bool Warping => SpeedHeat.Warping;
        public static float Heat => SpeedHeat.Meter.Value;
        public static void FillHeat() => SpeedHeat.Meter.Set(100);
        public static bool Warp(Vector3 dir) => SpeedHeat.Active != null && SpeedHeat.Active.TryWarp(dir);
        public static string Pedal(SkyjackRun run) => run.HeldPedal;
        /// <summary>The pedals hanging in the next row, by name, with their places in the world.</summary>
        public static System.Collections.Generic.List<System.Collections.Generic.KeyValuePair<string, Vector3>> PedalsAhead(SkyjackRun run, Vector3 from, float near, float far)
        {
            var all = new System.Collections.Generic.List<System.Collections.Generic.KeyValuePair<SkyjackPedal, Vector3>>(); run.Racers.PedalsShown(all); var ahead = new System.Collections.Generic.List<System.Collections.Generic.KeyValuePair<string, Vector3>>(); Vector3 eye = from - run.transform.position;
            foreach (var p in all) { Vector3 to = p.Value - eye; if (to.magnitude > near && to.magnitude < far && Vector3.Dot(to, run.Facing) > 0) ahead.Add(new System.Collections.Generic.KeyValuePair<string, Vector3>(SkyjackPedals.Name(p.Key), p.Value + run.transform.position)); }
            return ahead;
        }
        public static void Give(SkyjackRun run, int kind) => run.TestGive((SkyjackPedal)kind);
        /// <summary>What belongs in a picture of the race besides the run itself.</summary>
        public static bool IsStage(Transform t) => t.GetComponentInParent<SkyjackStage>(true) != null || t.GetComponentInParent<SpeedPosters>(true) != null || t.GetComponentInParent<HeatFx>(true) != null;
        public static void DealPosters() { var p = SpeedPosters.Current; if (p != null) for (int i = 0; i < 60; i++) p.Animate(1f / 72); }
        /// <summary>Metres to the next row of pedals.</summary>
        /// <summary>A smoke's own camera sees the track as the headset would from there (small pieces far away are switched off by the eye's place).</summary>
        public static void PresentFor(Vector3 eye) { foreach (var s in Object.FindObjectsByType<SkyjackStage>()) if (s.Scene != null) s.Scene.ForgePresentFor(eye); }
        public static float PedalAhead(SkyjackRun run) => run.Racers.PedalAhead(run.Progress);
        public static bool Trial(SkyjackRun run) => run.Plan.Trial;
        public static bool HasNext(SkyjackRun run) => run.Next != null;
        public static float CourseLength => SkyjackTrack.Length;
        public static string[] InstalledCourses() { var ids = new System.Collections.Generic.List<string>(); foreach (var c in SkyjackCourses.All) if (c.Installed) ids.Add(c.Id); return ids.ToArray(); }
        public static int CourseCount => SkyjackCourses.All.Length;
        /// <summary>For captures without the game's own start-up: every track.json, read on the spot.</summary>
        public static void LoadCourses()
        {
            foreach (var c in SkyjackCourses.All) if (c.Folder != null && c.Data == null) SkyjackCourses.Accept(c, System.Text.Encoding.UTF8.GetString(ContentPacks.ReadNow(Application.streamingAssetsPath + "/PlayableR23/" + c.Folder + "/track.json")));
            SkyjackCourses.Loaded = true; SpeedTonight.Forget();
        }
        /// <summary>A place beside the course in the world (s along the line, metres right and up).</summary>
        public static Vector3 OnLine(float s, float right, float up) => SkyjackStage.Home + SkyjackTrack.Offset(s, right, up);
        public static float RingRadius(float s) => SkyjackTrack.GateRadius(s);
        public static float[] Rings => SkyjackTrack.GateS;
        public static string CourseSummary(SkyjackRun run) => run.CourseSummary;
        /// <summary>For pictures of a room's pages: the lobby this headset stands in (null: none), ticked as the session would.</summary>
        public static void Room(Networking.R24LanLobby lobby) { SpeedRoom.Tick(lobby); if (lobby != null) SpeedRoomRaces.Tick(); }
        public static void RoomRaceChanged(UI.R23VrUI ui) { ui.RoomRaceChanged(); }
        public static void RoomClosed(UI.R23VrUI ui, string host, string board) { ui.ShowRoomClosed(host, board); }
        /// <summary>Presses a control of the menu, whatever hand it was.</summary>
        public static void Tap(GameObject o) { var c = o.GetComponent<UI.Zine.ZineControl>(); typeof(UI.Zine.ZineControl).GetMethod("Fire", System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic).Invoke(c, null); }
        /// <summary>A room word as another headset would send it: the tracks it has.</summary>
        public static bool TellShelf(Networking.R24LanLobby from, params string[] ids) { return from.SendClub((byte)RoomWord.Race, SpeedRoom.Pack(w => { w.Write((byte)1); w.Write((byte)ids.Length); foreach (var id in ids) w.Write(id); })); }
        /// <summary>A place on a course that is not flown now, in course space, and how long a lap is.</summary>
        public static Vector3 PlaceOn(string course, float s, out float lap) { var c = SkyjackCourses.Find(course); SkyjackTrack.Load(c); if (c.Reversed) SkyjackTrack.Reverse(); lap = SkyjackTrack.Length; return SkyjackTrack.At(Mathf.Repeat(s, lap)); }
        public static int Scrapes(SkyjackRun run) => run.Scrapes;
        public static int Cuts(SkyjackRun run) => run.Cuts;
        /// <summary>A friend's sword meets you (0.5.6).</summary>
        public static void CutYou(SkyjackRun run, Vector3 push) => run.CutBy("ODDSOCK", push, 8);
        /// <summary>Puts a soda, a frag, a zone grenade and a shield grenade in the bag, as an arena would leave them there.</summary>
        public static void Pack(R23PlayableLoop loop)
        {
            loop.Consumables.Spawn("race-test-soda", "soda", loop.Rig.Right.position); loop.Consumables.TryPickup("race-test-soda", 2);
            foreach (var kind in new[] { "frag", "zone", "shield" }) { loop.Explosives.Stow(); loop.Explosives.GrantOwned("race-test-" + kind, kind, 2, true); }
        }
        /// <summary>Everything in the bag that is no gun and no blade.</summary>
        public static string Bag(R23PlayableLoop loop)
        {
            var all = new System.Collections.Generic.List<string>(); foreach (var i in loop.Consumables.OwnedItems) all.Add(i.Kind); foreach (var i in loop.Explosives.OwnedItems) all.Add(i.Kind);
            if (loop.Paddles != null && loop.Paddles.State.Active) all.Add("paddles"); return string.Join(",", all);
        }
        /// <summary>Presses what no racer should be able to open or put away, past all checks of buttons and tracking: backpack, paddles, the holster tap.</summary>
        public static void Meddle(R23PlayableLoop loop)
        {
            foreach (var name in new[] { "OpenBackpack", "TogglePaddles", "PingWorld", "ToggleHeldItem" }) typeof(R23PlayableLoop).GetMethod(name, System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public).Invoke(loop, null);
        }
        /// <summary>Poses everything on the course as it is at this race time.</summary>
        public static void Pose(SkyjackRun run, float clock, Vector3 eye) => run.TestPose(clock, eye);
    }

    public sealed partial class SkyjackRun
    {
        internal void TestPose(float clock, Vector3 eye) { world.SetClock(clock); world.Animate(.0001f, eye - transform.position, float.NaN, false, double.NaN); }
        internal string CourseSummary => plan.Course.Title + ": " + SkyjackTrack.Length.ToString("0") + " m, " + SkyjackTrack.GateS.Length + " rings, " + world.Hazards.Count + " hazards, " + world.Golds.Count + " gold";
        internal void TestGive(SkyjackPedal kind) { racers.HeldByYou = kind; Took(kind); }
    }
}
#endif
