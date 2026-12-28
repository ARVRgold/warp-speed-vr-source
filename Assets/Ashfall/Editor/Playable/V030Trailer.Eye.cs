#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.Appearance;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Editor.Playable
{
    // The camera: your own eyes, behind somebody, or on a path of its own.
    public static partial class V030Trailer
    {
        static Quaternion frameTurn, eyeTurn; static Vector3 lookAt, lookGoes; static float bank, yawWas; static bool eyeSet; static int picked;
        static readonly List<Vector3> botWas = new List<Vector3>(), botGoes = new List<Vector3>();

        static void BeginEye()
        {
            if (eye == null) { eye = new GameObject("Trailer camera").AddComponent<Camera>(); eye.enabled = false; }
            eye.CopyFrom(loop.Rig.Head); eye.enabled = false; eye.targetTexture = null; eye.stereoTargetEye = StereoTargetEyeMask.None; eye.rect = new Rect(0, 0, 1, 1); eye.aspect = (float)Width / Height; eye.nearClipPlane = shot.cam == "fp" ? .05f : .1f; eye.allowMSAA = true; eye.fieldOfView = shot.fov;
            if (shot.cam != "fp") eye.cullingMask |= 1 << 29; bank = 0f; eyeSet = false; picked = shot.who; botWas.Clear(); botGoes.Clear(); onHas = false; onGoes = Vector3.zero;
        }

        static float Ease(float u)
        {
            u = Mathf.Clamp01(u); switch (shot.ease) { case "linear": return u; case "in": return u * u; case "out": return 1f - (1f - u) * (1f - u); default: return u * u * (3f - 2f * u); }
        }

        static void MoveEye(float dt)
        {
            Follow(dt); float u = shot.seconds > 0f ? Ease(clock / shot.seconds) : 0f; eye.fieldOfView = shot.fovTo > 0f ? Mathf.Lerp(shot.fov, shot.fovTo, u) : shot.fov; Vector3 at; Quaternion turn; float keep = Mathf.Exp(-shot.follow * dt);
            if (shot.cam == "fp")
            {
                var head = loop.Rig.Head.transform; Quaternion want = head.rotation; turn = eyeSet ? Quaternion.Slerp(eyeTurn, want, 1f - Mathf.Exp(-shot.follow * 2f * dt)) : want; at = head.position;
            }
            else if (shot.cam == "path")
            {
                at = Spot(Along(shot.eye, u)); Vector3 goal; if (shot.track == "" || !Target(shot.track, at, out goal)) goal = shot.to.Length >= 3 ? Spot(Along(shot.to, u)) : at + Vector3.forward; else goal += Vector3.up * shot.tilt;
                lookAt = eyeSet && shot.track != "" ? goal + (lookAt + lookGoes * dt - goal) * keep : goal; if (shot.track != "") { Vector3 went = dt > 0f && eyeSet ? (goal - lookGoesFrom) / dt : Vector3.zero; lookGoes = Vector3.Lerp(lookGoes, went, 1f - Mathf.Exp(-6f * dt)); lookGoesFrom = goal; }
                turn = Quaternion.LookRotation(lookAt - at, Vector3.up);
            }
            else
            {
                Vector3 body, way; if (!Subject(out body, out way)) { body = loop.Rig.Head.transform.position; way = loop.Rig.Head.transform.forward; }
                if (way.sqrMagnitude < .01f) way = eyeSet ? frameTurn * Vector3.forward : Vector3.forward; var want = Quaternion.LookRotation(way.normalized, Mathf.Abs(way.normalized.y) > .97f ? (eyeSet ? frameTurn * Vector3.up : Vector3.forward) : Vector3.up); frameTurn = eyeSet ? Quaternion.Slerp(want, frameTurn, keep) : want;
                Vector3 off = shot.eye.Length >= 3 ? Along(shot.eye, u) : new Vector3(.9f, 1f, -4.2f); Quaternion turning = shot.space == "fixed" ? Quaternion.identity : shot.space == "level" ? Quaternion.Euler(0f, frameTurn.eulerAngles.y, 0f) : frameTurn; at = body + turning * off; RaycastHit hit;
                if (loop.Heist == null && Physics.Linecast(body, at, out hit, 1 | 1 << 8, QueryTriggerInteraction.Ignore)) at = hit.point + (body - at).normalized * .3f;
                turn = Quaternion.LookRotation(body + turning * new Vector3(0f, shot.tilt, shot.ahead) - at, Vector3.up);
            }
            float y = turn.eulerAngles.y, rate = eyeSet && dt > 0f ? Mathf.DeltaAngle(yawWas, y) / dt : 0f; yawWas = y; bank = Mathf.Lerp(bank, Mathf.Clamp(-rate * .22f, -22f, 22f) * (shot.cam == "path" ? 0f : shot.roll), 1f - Mathf.Exp(-4f * dt)); eyeTurn = turn; eyeSet = true;
            if (shot.shake > 0f) { float t = Time.time * 7f; turn *= Quaternion.Euler((Mathf.PerlinNoise(t, 5f) - .5f) * shot.shake, (Mathf.PerlinNoise(t, 9f) - .5f) * shot.shake, 0f); at += new Vector3(Mathf.PerlinNoise(t, 1f) - .5f, Mathf.PerlinNoise(t, 3f) - .5f, 0f) * shot.shake * .03f; }
            if (shot.cam == "fp") turn = Glance(at, turn, dt);
            eye.transform.SetPositionAndRotation(at, turn * Quaternion.Euler(0f, 0f, bank + (shot.cam == "path" ? shot.roll == 1f ? 0f : shot.roll : 0f)));
        }
        static Vector3 lookGoesFrom;

        /// <summary>Who the camera rides behind, and where they are going.</summary>
        static bool Subject(out Vector3 at, out Vector3 way)
        {
            at = loop.Rig.Head.transform.position; way = loop.Rig.MotionVelocity.sqrMagnitude > 9f ? loop.Rig.MotionVelocity : loop.Rig.Head.transform.forward;
            if (shot.cam == "chase") return true;
            if (shot.cam == "over") { Vector3 goal; if (!Target(shot.track, at, out goal)) return false; way = goal - at; return true; } // over your shoulder at whatever `track` names
            if (shot.cam == "boss") { at = SpeedGigTest.BossAt + Vector3.up * 1.4f; way = SpeedGigTest.BossWay; return SpeedGigTest.HasBoss; }
            if (shot.cam == "rival" && loop.Heist != null) { int i = Mathf.Clamp(shot.who, 0, loop.Heist.RivalCount - 1); at = loop.Heist.RivalPosition(i); var racer = ((IList)Get(Get(loop.Heist, "racers"), "All"))[i]; way = (Vector3)Get(racer, "Forward"); return true; }
            if (shot.cam == "on") { if (!Target(shot.track, at, out at)) return false; way = onGoes; return true; } // behind whatever `track` names
            if (shot.cam == "bot")
            {
                var bots = R26BotRuntime.Active; if (bots == null) return false; if (picked < 0 && clock > -.7f) { picked = Busy(bots); eyeSet = false; Note(shot.id + " follows bot " + picked); } if (picked < 0 || picked >= botWas.Count) return false;
                var a = bots.ReadBotAvatar(picked); if (a == null || a.Head == null) return false; at = a.Head.position; way = botGoes[picked].sqrMagnitude > 4f ? botGoes[picked] : a.Head.forward; return true;
            }
            return false;
        }
        static Vector3 onWas, onGoes; static bool onHas;
        static void Follow(float dt)
        {
            Vector3 on; if (shot.cam == "on" && dt > 0f) { if (Target(shot.track, loop.Rig.Head.transform.position, out on)) { Vector3 v = onHas ? (on - onWas) / dt : Vector3.zero; if (v.magnitude < 120f) onGoes = Vector3.Lerp(onGoes, v, 1f - Mathf.Exp(-7f * dt)); onWas = on; onHas = true; } else onHas = false; }
            var bots = R26BotRuntime.Active; if (bots == null || dt <= 0f) return; for (int i = 0; i < bots.Count; i++)
            {
                var a = bots.ReadBotAvatar(i); Vector3 p = a == null || a.Head == null ? Vector3.zero : a.Head.position; if (botWas.Count <= i) { botWas.Add(p); botGoes.Add(Vector3.zero); continue; }
                Vector3 v = (p - botWas[i]) / dt; if (v.magnitude > 120f) v = Vector3.zero; botGoes[i] = Vector3.Lerp(botGoes[i], v, 1f - Mathf.Exp(-9f * dt)); botWas[i] = p;
            }
        }
        /// <summary>The bot with the most going on: fast, in the open, somebody in front of it.</summary>
        static int Busy(R26BotRuntime bots)
        {
            int best = -1; float most = -1f; for (int i = 0; i < botWas.Count; i++)
            {
                var a = bots.ReadBotAvatar(i); if (a == null || a.Head == null || !a.Visible) continue; float score = Mathf.Min(45f, botGoes[i].magnitude); Vector3 way = botGoes[i].normalized;
                for (int k = 0; k < botWas.Count; k++) if (k != i) { Vector3 to = botWas[k] - botWas[i]; float d = to.magnitude; if (d > 4f && d < 60f) score += (Vector3.Dot(to / d, way) > .4f ? 16f : 4f) * (1f - d / 70f); } if (score > most) { most = score; best = i; }
            }
            return best;
        }

        // ---- places: in the world, on the course (metres along, right, up) or on the street at home
        static Vector3 Spot(Vector3 p)
        {
            if (shot.space == "line") return SkyjackTest.OnLine(p.x, p.y, p.z); if (shot.space == "home") return loop.Lobby.Street != null ? loop.Lobby.Street.transform.TransformPoint(p) : p; return p;
        }
        static Vector3 Along(float[] a, float u)
        {
            int n = a.Length / 3; if (n == 0) return Vector3.zero; if (n == 1) return V(a, 0); float f = Mathf.Clamp01(u) * (n - 1); int i = Mathf.Min(n - 2, (int)f); f -= i;
            Vector3 p1 = V(a, i), p2 = V(a, i + 1), p0 = i > 0 ? V(a, i - 1) : p1 * 2f - p2, p3 = i + 2 < n ? V(a, i + 2) : p2 * 2f - p1;
            return .5f * (2f * p1 + (p2 - p0) * f + (2f * p0 - 5f * p1 + 4f * p2 - p3) * f * f + (3f * p1 - p0 - 3f * p2 + p3) * f * f * f);
        }
        static float Length(float[] a) { float sum = 0f; Vector3 last = Spot(Along(a, 0f)); for (int i = 1; i <= 60; i++) { Vector3 p = Spot(Along(a, i / 60f)); sum += (p - last).magnitude; last = p; } return Mathf.Max(1f, sum); }

        static string State()
        {
            var t = new System.Text.StringBuilder(clock.ToString("0.00")); Vector3 p = eye.transform.position, r = eye.transform.eulerAngles, me = loop.Rig.Head.transform.position; t.Append(" eye ").Append(p.ToString("F1")).Append(" yaw ").Append(r.y.ToString("0")).Append(" pitch ").Append(Mathf.DeltaAngle(0f, r.x).ToString("0")).Append(" me ").Append(me.ToString("F1")).Append(" v ").Append(loop.Rig.MotionVelocity.magnitude.ToString("0.0"));
            if (loop.Heist != null) { t.Append(" s ").Append(loop.Heist.Progress.ToString("0")).Append(" ring ").Append(loop.Heist.Passed).Append(" place ").Append(loop.Heist.Place).Append(" tries ").Append(loop.Heist.Retries); for (int i = 0; i < loop.Heist.RivalCount; i++) t.Append(' ').Append((loop.Heist.RivalProgress(i) - loop.Heist.Progress).ToString("+0;-0")); }
            var bots = R26BotRuntime.Active; if (bots != null) t.Append(" bots ").Append(bots.Count).Append(" shots ").Append(bots.ShotsFired).Append(" deaths ").Append(bots.BotDeaths); if (SpeedGigTest.HasBoss) t.Append(" boss ").Append(SpeedGigTest.BossId).Append(' ').Append(SpeedGigTest.Doing).Append(' ').Append(SpeedGigTest.BossAt.ToString("F0")); if (SpeedNightTest.Wave > 0) t.Append(" wave ").Append(SpeedNightTest.Wave).Append(' ').Append(SpeedNightTest.Theme).Append(" left ").Append(SpeedNightTest.Left);
            return t.ToString();
        }
    }
}
#endif
