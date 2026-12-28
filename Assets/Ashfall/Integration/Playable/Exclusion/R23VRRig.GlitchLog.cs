#if UNITY_6000_0_OR_NEWER
using System;
using System.Globalization;
using System.IO;
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    // Lightweight persistent locomotion anomaly log saved under
    // <persistentDataPath>/Logs/locomotion-glitches.jsonl so geometry push/recovery
    // incidents survive Android logcat rollover for post-playtest diagnosis.
    public sealed partial class R23VRRig
    {
        const long GlitchLogMaxBytes = 200 * 1024;
        const float GlitchLogMinInterval = 0.25f;
        float nextGlitchLogAt;
        string glitchLogPath;

        void RecordGlitchEvent(string kind, Vector3 delta)
        {
            if (Head == null || string.IsNullOrEmpty(kind)) return;
            float now = Time.realtimeSinceStartup;
            if (now < nextGlitchLogAt) return;
            nextGlitchLogAt = now + GlitchLogMinInterval;
            try
            {
                if (glitchLogPath == null)
                {
                    string dir = Path.Combine(Application.persistentDataPath, "Logs");
                    Directory.CreateDirectory(dir);
                    glitchLogPath = Path.Combine(dir, "locomotion-glitches.jsonl");
                }
                if (File.Exists(glitchLogPath) && new FileInfo(glitchLogPath).Length > GlitchLogMaxBytes)
                {
                    string prev = glitchLogPath + ".prev";
                    if (File.Exists(prev)) File.Delete(prev);
                    File.Move(glitchLogPath, prev);
                }
                var c = CultureInfo.InvariantCulture;
                string map = playableOwner != null && playableOwner.Map != null ? playableOwner.Map.MapId : "";
                Vector3 rootPos = transform.position;
                Vector3 headPos = Head.transform.position;
                Vector3 vel = MotionVelocity;
                bool climb = Climbing != null && (Climbing.LeftAnchored || Climbing.RightAnchored || Climbing.Mantling);
                string line = string.Format(c,
                    "{{\"utc\":\"{0}\",\"t\":{1:F2},\"map\":\"{2}\",\"kind\":\"{3}\",\"d\":[{4:F3},{5:F3},{6:F3}],\"root\":[{7:F3},{8:F3},{9:F3}],\"head\":[{10:F3},{11:F3},{12:F3}],\"stick\":[{13:F2},{14:F2}],\"vel\":[{15:F2},{16:F2},{17:F2}],\"grounded\":{18},\"climb\":{19},\"blocked\":{20}}}\n",
                    DateTime.UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ", c), now, map, kind,
                    delta.x, delta.y, delta.z,
                    rootPos.x, rootPos.y, rootPos.z,
                    headPos.x, headPos.y, headPos.z,
                    LastFrame.MoveX, LastFrame.MoveY,
                    vel.x, vel.y, vel.z,
                    grounded ? "true" : "false",
                    climb ? "true" : "false",
                    HeadClearanceBlocked ? "true" : "false");
                File.AppendAllText(glitchLogPath, line);
            }
            catch (Exception) { }
        }
    }
}
#endif
