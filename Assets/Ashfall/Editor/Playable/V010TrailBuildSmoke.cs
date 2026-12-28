#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.IO;
using System.Reflection;
using System.Text;
using Ashfall.Core;
using Ashfall.Modules.Construction;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Activities;
using Ashfall.Integration.Playable.Speed.SkyRoads;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    // Warp Speed 0.1.0 item 11: start a build on your own flight trail, extend it, let the trail
    // dissolve, and check the build stays and is solid. Real SpeedSkyRoads (flown through the rig's
    // flight state) and real R23VRActivities/R23ConstructionSession; empty scene, ground 20 m below.
    // Run: tools/unity.sh -executeMethod Ashfall.Editor.Playable.V010TrailBuildSmoke.Run -v010TrailReport <path> -logFile <log>
    [InitializeOnLoad]
    public static class V010TrailBuildSmoke
    {
        const string Key = "WarpSpeed.V010TrailBuildSmoke";
        const BindingFlags Any = BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;
        static readonly StringBuilder report = new StringBuilder();
        static long tick;

        static V010TrailBuildSmoke() { EditorApplication.playModeStateChanged += Changed; }

        public static void Run()
        {
            SessionState.SetString(Key, R23PlayableBuild.Argument("-v010TrailReport", ""));
            SessionState.SetBool(Key + "Armed", true); // only an explicit Run() arms the hook
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            EditorApplication.isPlaying = true;
        }

        static void Changed(PlayModeStateChange state)
        {
            // SessionState.GetString returns "" (not null) when unset, so the old null check hijacked every play session.
            if (!SessionState.GetBool(Key + "Armed", false)) return;
            string path = SessionState.GetString(Key, "");
            if (state == PlayModeStateChange.EnteredPlayMode)
                EditorApplication.delayCall += () =>
                {
                    bool ok = false;
                    try { Execute(); ok = true; Note("TRAILBUILD PASS"); }
                    catch (Exception e) { Note("TRAILBUILD FAIL " + e); Debug.LogException(e); }
                    SessionState.SetBool(Key + "Success", ok);
                    try { if (path.Length > 0) File.WriteAllText(path, report.ToString()); } catch (Exception e) { Debug.LogException(e); }
                    EditorApplication.isPlaying = false;
                };
            if (state == PlayModeStateChange.EnteredEditMode)
            {
                bool ok = SessionState.GetBool(Key + "Success", false);
                SessionState.EraseString(Key); SessionState.EraseBool(Key + "Success"); SessionState.EraseBool(Key + "Armed");
                EditorApplication.Exit(ok ? 0 : 2);
            }
        }

        static void Note(string line) { report.AppendLine(line); Debug.Log("TRAILBUILD " + line); }
        static void Need(bool condition, string what) { Note((condition ? "ok   " : "FAIL ") + what); if (!condition) throw new InvalidOperationException(what); }
        static Float3 F(Vector3 v) => new Float3(v.x, v.y, v.z);
        static Vector3 U(Float3 v) => new Vector3(v.X, v.Y, v.Z);
        static void SetProperty(object target, string name, object value) => target.GetType().GetProperty(name, Any).SetValue(target, value);
        static object Field(object target, string name) => target.GetType().GetField(name, Any).GetValue(target);
        static string Describe(Panel p) => p.Kind + (p.Kind == "wall" ? "/" + p.Variant : "") + " at " + U(p.Center).ToString("F3") + (p.TrailFoundation ? " [trail root]" : "");

        static BuilderState Aim(Vector3 hand, Vector3 target, Vector3 head) =>
            new BuilderState(F(hand), F((target - hand).normalized), F(head), true, true, 0, true, 0);

        static RuleResult Build(R23ConstructionSession session, BuilderState pose, bool commit, out PlacedPanel[] plan)
        {
            var before = session.Snapshot();
            var result = session.Evaluate(pose, ++tick, commit, out var rows, out int cost);
            var added = new System.Collections.Generic.List<PlacedPanel>();
            foreach (var row in rows) { bool old = false; foreach (var b in before) if (b.Id == row.Id) old = true; if (!old) added.Add(row); }
            plan = added.ToArray();
            string pieces = ""; foreach (var p in plan) pieces += " {" + Describe(p.Shape) + "}";
            Note("  build " + (commit ? "commit" : "preview") + " accepted=" + result.Accepted + " reason=" + result.Reason + " cost=" + cost + pieces);
            return result;
        }

        static void Execute()
        {
            Note("Warp Speed 0.1.0 item 11 trail-build smoke, " + DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss"));
            float side = Geometry.Side;

            // Map: a ground slab 20 m below the trail, so nothing up there has map contact.
            var map = new GameObject("Trail smoke map").transform;
            var ground = GameObject.CreatePrimitive(PrimitiveType.Cube);
            ground.transform.SetParent(map, false); ground.transform.position = new Vector3(15, -.5f, 0); ground.transform.localScale = new Vector3(120, 1, 120);

            // Construction owner (body kept away from the build site).
            var player = new GameObject("Trail smoke player"); player.transform.position = new Vector3(-40, 1, -40);
            var body = player.AddComponent<CharacterController>();
            Transform Child(string n) { var t = new GameObject(n).transform; t.SetParent(player.transform, false); return t; }
            var activities = new GameObject("Trail smoke activities").AddComponent<R23VRActivities>();
            activities.Initialize(player.transform, Child("head"), Child("left"), Child("right"), body, map);
            var session = (R23ConstructionSession)Field(activities, "construction");
            var trails = (ITrailConstructionWorld)activities;
            void Present() { activities.GetType().GetMethod("ReconcileStructure", Any).Invoke(activities, null); Physics.SyncTransforms(); }

            // Real sky roads on a rig whose flight state is driven directly (rig Update disabled).
            var rigObject = new GameObject("Trail smoke rig");
            var rig = rigObject.AddComponent<R23VRRig>(); rig.enabled = false;
            var roads = new GameObject("Trail smoke roads").AddComponent<SpeedSkyRoads>();
            roads.Initialize(rig);
            Need(SpeedSkyRoads.Active == roads, "sky roads active");

            Vector3 trailPoint = new Vector3(9.87f, 20f, .7f);
            Vector3 hand = new Vector3(9.87f, 22f, -2.5f), head = new Vector3(9.87f, 22.5f, -2.8f);

            // Control: the same aim with no trail is unsupported (mid-air).
            Need(!Build(session, Aim(hand, trailPoint, head), false, out _).Accepted, "control: no trail, mid-air floor refused");

            // 1. Fly a straight trail along +X at deck height 20 m (feet 20.12, road 0.12 below), z 0..1.4.
            rigObject.transform.rotation = Quaternion.LookRotation(Vector3.right);
            SetProperty(rig, "LastFrame", new InputFrame { Tracked = true });
            SetProperty(rig, "IsGliding", true);
            for (int i = 0; i <= 64; i++) { rigObject.transform.position = new Vector3(i * .5f, 20.12f, .7f); roads.Step(.05f); }
            SetProperty(rig, "IsGliding", false);
            for (int i = 0; i < 20; i++) roads.Step(.05f);
            int alive = (int)Field(roads, "aliveCount");
            bool roadHit = SpeedSkyRoads.RaycastRoads(new Vector3(10, 25, .7f), Vector3.down, 10, out float roadDistance, out _);
            Note("trail laid: segments=" + alive + " ray deck y=" + (25 - roadDistance).ToString("F3"));
            Need(alive > 10 && roadHit && Mathf.Abs(25 - roadDistance - 20f) < .02f, "player trail exists with deck top at 20.00 m");

            // Bots don't seed builds: same ray, bot actor id.
            var aim = Aim(hand, trailPoint, head);
            Need(trails.TryTrailAnchor("player", aim.Origin, aim.Direction, 6, out var surface, out _) && Mathf.Abs(surface.Y - 20f) < .02f, "trail anchor for the player hits the deck top (y=" + surface.Y.ToString("F3") + ")");
            Need(!trails.TryTrailAnchor("botmove/0", aim.Origin, aim.Direction, 6, out _, out _), "trail anchor refused for a bot actor");

            // 2. Seed: a direct hit on the trail snaps a floor to the deck.
            Need(Build(session, aim, true, out var seed).Accepted && seed.Length == 1, "aim at own trail places one piece");
            var root = seed[0];
            Need(root.Shape.Kind == "floor" && root.Shape.TrailFoundation, "seed is a trail-root floor");
            Need(Mathf.Abs(root.Shape.Center.Y - 20.04f) < .005f, "seed floor sits on the deck (centre y=" + root.Shape.Center.Y.ToString("F3") + ")");
            Need(Mathf.Abs(root.Shape.Center.X - 3.5f * side) < .001f && Mathf.Abs(root.Shape.Center.Z - .5f * side) < .001f, "seed floor snapped to the world X/Z build grid");
            int roadOverlaps = 0;
            foreach (var c in Physics.OverlapBox(U(root.Shape.Center), U(Geometry.HalfSize(root.Shape)), Quaternion.identity, ~0, QueryTriggerInteraction.Ignore))
                if (c.gameObject.layer == 22 && c.enabled) roadOverlaps++;
            Need(roadOverlaps > 0, "seed floor box touches " + roadOverlaps + " hardened trail colliders (why clearance must exempt sky roads)");
            Present();

            // 3. Extend off the trail: adjacent floor at the trail's height (not the ground grid).
            Need(Build(session, Aim(new Vector3(9.87f, 22.3f, -4.8f), new Vector3(9.87f, 20.04f, -.5f * side), new Vector3(9.87f, 22.8f, -5.1f)), true, out var floor2).Accepted && floor2.Length == 1, "adjacent floor accepted");
            Need(floor2[0].Shape.Kind == "floor" && !floor2[0].Shape.TrailFoundation && Mathf.Abs(floor2[0].Shape.Center.Y - root.Shape.Center.Y) < .005f && Mathf.Abs(floor2[0].Shape.Center.Z + .5f * side) < .001f, "adjacent floor uses the trail elevation");

            // 4. Wall on the seed floor's +X edge: stands on the floor (bottom = floor height).
            var wallHand = new Vector3(9.87f, 22.3f, .5f * side);
            Need(Build(session, Aim(wallHand, wallHand + new Vector3(1, -.2f, 0), new Vector3(9.2f, 22.8f, .5f * side)), true, out var wall).Accepted && wall.Length == 1, "edge wall accepted");
            float wallBottom = wall[0].Shape.Center.Y - side / 2;
            Need(wall[0].Shape.Kind == "wall" && Mathf.Abs(wallBottom - root.Shape.Center.Y) < .005f && Mathf.Abs(wall[0].Shape.Center.X - 4 * side) < .001f, "wall stands on the trail floor (bottom y=" + wallBottom.ToString("F3") + ")");
            Present();
            Need(activities.PanelCount == 3, "three solid pieces presented");

            // 5. Let the trail dissolve (lifetime 28 s) while the structure simulation runs.
            for (int i = 0; i < 320; i++) { roads.Step(.1f); activities.TickStructure(.1f, false); }
            Physics.SyncTransforms();
            alive = (int)Field(roads, "aliveCount");
            Need(alive == 0 && !SpeedSkyRoads.RaycastRoads(new Vector3(20, 25, .7f), Vector3.down, 10, out _, out _), "trail fully dissolved after 32 s (segments=" + alive + ")");
            Need(!trails.TryTrailAnchor("player", aim.Origin, aim.Direction, 6, out _, out _), "no trail anchor left");
            var after = activities.PanelSnapshot;
            Need(after.Length == 3 && activities.PanelCount == 3, "all three pieces remain after the trail is gone");
            foreach (var row in after) if (row.Id == root.Id) Need(row.Shape.TrailFoundation && row.Health == root.Health, "seed keeps its trail root and full health");

            // Solid: physics hits on the built colliders, and a character controller stands on the seed floor.
            bool Solid(Vector3 from, Vector3 dir, out RaycastHit hit) =>
                Physics.Raycast(from, dir, out hit, 10, ~0, QueryTriggerInteraction.Ignore) && hit.collider.enabled && !hit.collider.isTrigger &&
                hit.collider.transform.IsChildOf(activities.StructureRoot) && activities.TryReadPanel(hit.collider, out _);
            Need(Solid(new Vector3(9.87f, 25, .5f * side), Vector3.down, out var h1) && Mathf.Abs(h1.point.y - 20.08f) < .01f, "seed floor is solid (hit y=" + h1.point.y.ToString("F3") + ")");
            Need(Solid(new Vector3(9.87f, 25, -.5f * side), Vector3.down, out var h2) && Mathf.Abs(h2.point.y - 20.08f) < .01f, "adjacent floor is solid");
            Need(Solid(new Vector3(9.0f, 21.4f, .5f * side), Vector3.right, out var h3) && Mathf.Abs(h3.point.x - (4 * side - .04f)) < .01f, "wall is solid");
            var walker = new GameObject("Trail smoke walker").AddComponent<CharacterController>();
            walker.height = 1.8f; walker.radius = .3f; walker.center = new Vector3(0, .9f, 0);
            walker.transform.position = new Vector3(9.4f, 21f, 1.6f); Physics.SyncTransforms();
            var flags = walker.Move(Vector3.down * 3f);
            Need((flags & CollisionFlags.Below) != 0 && Mathf.Abs(walker.transform.position.y - 20.08f) < .1f, "character controller lands on the seed floor (feet y=" + walker.transform.position.y.ToString("F3") + ")");
            UnityEngine.Object.Destroy(walker.gameObject);

            // Control after dissolve: the old trail line no longer seeds anything.
            var far = new Vector3(20f, 20f, .7f);
            Need(!Build(session, Aim(new Vector3(20f, 22f, -2.5f), far, new Vector3(20f, 22.5f, -2.8f)), false, out _).Accepted, "after dissolve, aiming where the trail was is refused");

            // 6. Bot trail does not seed builds (bot ring, same physics deck).
            var handSpanType = typeof(SpeedSkyRoads).GetNestedType("HandSpan", Any);
            var span = Activator.CreateInstance(handSpanType, Any, null, new object[] { new Vector3(0, 0, -1.4f), 1.4f }, null);
            var step = typeof(SpeedSkyRoads).GetMethod("StepEmitter", Any);
            var style = new SpeedTrailStyle(Color.red, Color.white, 0);
            for (int i = 0; i <= 64; i++) step.Invoke(roads, new object[] { 1, true, new Vector3(i * .5f, 30f, .7f), span, Vector3.zero, Vector3.right, Vector3.back, .05f, style });
            roads.Step(.05f);
            Need(SpeedSkyRoads.RaycastRoads(new Vector3(10, 35, .7f), Vector3.down, 10, out _, out _), "bot trail exists (stops bullets)");
            Need(!Build(session, Aim(new Vector3(9.87f, 32f, -2.5f), new Vector3(9.87f, 30f, .7f), new Vector3(9.87f, 32.5f, -2.8f)), false, out _).Accepted, "aiming at a bot trail does not seed a build");

            // 7. Normal damage/support rules: damage the root, then destroy it; the rest collapses.
            // (The activity's damage path uses its own input tick; align it with the build ticks above.)
            activities.GetType().GetField("tick", Any).SetValue(activities, ++tick);
            Need(activities.TryDamagePanel(root.Id, 20) && Array.Find(activities.PanelSnapshot, r => r.Id == root.Id).Health < root.Health, "seed takes damage like any piece");
            Need(activities.TryDamagePanel(root.Id, 100000), "seed destroyed");
            for (int i = 0; i < 30; i++) activities.TickStructure(.1f, false);
            Need(activities.PanelSnapshot.Length == 0, "pieces held only by the destroyed trail root collapse (left=" + activities.PanelSnapshot.Length + ")");
            // Dispose roads before play mode exits (avoids an unrelated teardown-order log from the ribbon).
            UnityEngine.Object.DestroyImmediate(roads.gameObject);
        }
    }
}
#endif
