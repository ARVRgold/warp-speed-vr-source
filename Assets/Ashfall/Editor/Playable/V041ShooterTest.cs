#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.IO;
using System.Reflection;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.4.1, lane C: small checks without the game. tools/unity.sh -executeMethod Ashfall.Editor.Playable.V041ShooterTest.Run -v041Out DIR
    /// </summary>
    public static class V041ShooterTest
    {
        static readonly StringBuilder log = new StringBuilder(); static int failed;
        static void Check(string what, bool ok, string detail) { if (!ok) failed++; log.AppendLine((ok ? "ok   " : "FAIL ") + what + "  " + detail); }
        const BindingFlags Any = BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;

        public static void Run()
        {
            string output = R23PlayableBuild.Argument("-v041Out"); Directory.CreateDirectory(output); log.Length = 0; failed = 0;
            try { Drone(); } catch (Exception e) { failed++; log.AppendLine("FAIL " + e); }
            log.AppendLine(failed == 0 ? "PASS" : "FAIL " + failed); File.WriteAllText(Path.Combine(output, "report.txt"), log.ToString()); Debug.Log(log); EditorApplication.Exit(failed == 0 ? 0 : 1);
        }

        static GameObject Box(Vector3 at, Vector3 size, Vector3 turn = default) { var g = GameObject.CreatePrimitive(PrimitiveType.Cube); g.transform.SetPositionAndRotation(at, Quaternion.Euler(turn)); g.transform.localScale = size; return g; }
        static object NewDrone(Vector3 at, Vector3 way)
        {
            var visuals = Activator.CreateInstance(typeof(SpeedKillstreakManager).Assembly.GetType("Ashfall.Integration.Playable.Speed.SpeedDroneVisuals"), true);
            return Activator.CreateInstance(typeof(SpeedKillstreakManager).Assembly.GetType("Ashfall.Integration.Playable.Speed.SpeedGroundDrone"), Any, null, new[] { visuals, (object)at, Quaternion.LookRotation(way) }, null);
        }
        // Drives to a point for so many seconds; returns how long it took to come within 3 m, or -1.
        static float Drive(object drone, Vector3 goal, float seconds, out Vector3 end, out float farthest)
        {
            var type = drone.GetType(); var go = type.GetMethod("DriveToward", Any); var where = type.GetProperty("Position", Any); const float dt = 1f / 72f; Vector3 start = (Vector3)where.GetValue(drone); farthest = 0f;
            for (float t = 0f; t < seconds; t += dt)
            {
                Vector3 at = (Vector3)where.GetValue(drone); Vector3 d = goal - at; d.y = 0f; farthest = Mathf.Max(farthest, Vector3.Distance(start, at)); if (d.magnitude < 3f) { end = at; return t; }
                go.Invoke(drone, new object[] { goal - at, dt }); Physics.SyncTransforms();
            }
            end = (Vector3)where.GetValue(drone); return -1f;
        }
        static void Drone()
        {
            foreach (float kerb in new[] { .15f, .3f, .5f })
            {
                EditorSceneManager.NewScene(NewSceneSetup.EmptyScene); Box(new Vector3(0, -.5f, 0), new Vector3(80, 1, 80)); Box(new Vector3(0, kerb * .5f, 12), new Vector3(80, kerb, 8)); Physics.SyncTransforms();
                float took = Drive(NewDrone(new Vector3(0, .31f, 0), Vector3.forward), new Vector3(0, 0, 26), 8f, out var end, out _); Check("kerb " + kerb, took > 0f && took < 3.2f, "up and down again in " + took.ToString("0.00") + " s, at " + end);
            }
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene); Box(new Vector3(0, -.5f, 0), new Vector3(80, 1, 80)); Box(new Vector3(0, 1.5f, 12), new Vector3(16, 3, 1)); Physics.SyncTransforms();
            float round = Drive(NewDrone(new Vector3(0, .31f, 0), Vector3.forward), new Vector3(0, 0, 26), 25f, out var stood, out _); Check("a wall 16 m wide", round > 0f, "round it in " + round.ToString("0.00") + " s, at " + stood);
            // The place in the recording: a steep rock beside the arena wall, the target behind the wall.
            foreach (float gap in new[] { .4f, .9f, 1.5f })
            {
                EditorSceneManager.NewScene(NewSceneSetup.EmptyScene); Box(new Vector3(0, -.5f, 0), new Vector3(120, 1, 120)); Box(new Vector3(0, 4, 10), new Vector3(100, 8, 1)); Box(new Vector3(0, 0, 9.5f - gap - 5f), new Vector3(30, 9, 5), new Vector3(28, 0, 0)); Physics.SyncTransforms();
                RaycastHit hit; Physics.Raycast(new Vector3(0, 9, 9.5f - gap - .3f), Vector3.down, out hit, 20f); var drone = NewDrone(hit.point + Vector3.up * .31f, Vector3.right);
                Drive(drone, new Vector3(0, 0, 20), 6f, out var end, out float far); Check("wedged, gap " + gap, far > 2f && end.y < 2f, "from " + hit.point + " got " + far.ToString("0.0") + " m away in 6 s, stands at " + end);
            }
        }
    }
}
#endif
