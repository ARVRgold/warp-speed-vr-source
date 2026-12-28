#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Core;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Lobby;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI;

namespace Ashfall.Editor.Playable
{
    // The player: a real body with real flight, steered by the shot list.
    public static partial class V030Trailer
    {
        static float yaw, pitch, yawSpeed, pitchSpeed, along, sinceGo, trigger, postersFor; static bool wantFire, wantGlide, wantJet, pulled; static System.Reflection.MethodInfo topUp; static V030BossHands bossHands; static Vector3 gunAt; static bool gunHas;
        static Vector3 Face { get { return Quaternion.Euler(-pitch, yaw, 0f) * Vector3.forward; } }

        static void BeginBody()
        {
            wantFire = shot.fire; wantGlide = shot.glide; wantJet = shot.jet; along = 0f; sinceGo = 0f; trigger = 0f; yawSpeed = pitchSpeed = 0f; gunHas = false; bossHands = new V030BossHands(); bladeLow = bladeNow = 0f; seen = bladeOut = false;
            if (loop.Lobby.Visible) return; var rig = loop.Rig; yaw = rig.Head.transform.eulerAngles.y; pitch = 0f;
            armed = 0f; if (shot.weapon != "" && loop.Heist == null) Arm(true);
            flying = false; if (shot.body == "path" && shot.path.Length >= 6) { if (clock >= -.9f) FlyIn(); }
            else if (shot.path.Length >= 3) { Vector3 a = Spot(V(shot.path, 0)), b = shot.path.Length >= 6 ? Spot(V(shot.path, 1)) : a + Face; Turn(b - a, 0f); rig.SetSpawn(a, b); }
        }

        /// <summary>A flight begins just before the film, however long the match has warmed up.</summary>
        static bool flying;
        static void FlyIn() { flying = true; along = 0f; Vector3 a = Spot(V(shot.path, 0)), b = Spot(Along(shot.path, .02f)); Turn(b - a, 0f); loop.Rig.SetAirSpawn(a, (b - a).normalized * shot.speed); eyeSet = false; }

        static void Turn(Vector3 way, float smooth)
        {
            if (way.sqrMagnitude < 1e-6f) return; float y = Mathf.Atan2(way.x, way.z) * Mathf.Rad2Deg, p = Mathf.Clamp(Mathf.Atan2(way.y, new Vector2(way.x, way.z).magnitude) * Mathf.Rad2Deg, -80f, 80f);
            if (smooth <= 0f) { yaw = y; pitch = p; yawSpeed = pitchSpeed = 0f; return; }
            yaw = Mathf.SmoothDampAngle(yaw, y, ref yawSpeed, smooth); pitch = Mathf.SmoothDamp(pitch, p, ref pitchSpeed, smooth);
        }

        static void MoveBody(float dt)
        {
            if (loop.Lobby.Visible || dt <= 0f) return; var rig = loop.Rig; var run = loop.Heist; Vector3 head = rig.Head.transform.position; float v = rig.MotionVelocity.magnitude; bool glide = wantGlide, jet = wantJet, jump = false; float stick = shot.stick;
            if (shot.heal && (loop.Gameplay.Health < 80f || loop.Gameplay.Shield < 80f)) loop.TryApplyGain(100f, 100f, false);
            if (SpeedNightTest.Posters && !shot.hud) { postersFor += dt; if (postersFor > .9f) { SpeedNightTest.Settle(); SpeedNightTest.Pick(1); postersFor = 0f; } } else postersFor = 0f; // a night waits until you take a riff
            if (shot.body == "pilot" && run != null)
            {
                Vector3 d = run.Goal - head; bool dodging = false; glide = false;
                if (run.Racing) sinceGo += dt; else sinceGo = 0f;
                if (run.Racing && run.Airborne && !run.Complete)
                {
                    d = (SkyjackTest.Warping ? run.Ahead(60f) : run.PilotAim(shot.cruise > 44f ? 46f : 36f, out dodging)) - head; Vector3 g = run.Goal - head; if (g.magnitude < (SkyjackTest.Warping ? 55f : 30f) && !dodging) d = g; glide = true; jet = v < shot.cruise; stick = 0f;
                }
                else { stick = run.Racing && sinceGo > .16f ? 1f : 0f; d.y = 0f; }
                Vector3 flat = new Vector3(d.x, 0f, d.z); d = flat.normalized * Mathf.Max(14f, flat.magnitude) + Vector3.up * (d.y + .04f * Mathf.Max(14f, flat.magnitude)); Turn(d, .11f);
            }
            else if (shot.body == "path" && !flying) { glide = false; if (clock >= -.9f) FlyIn(); }
            else if (shot.body == "path" && shot.path.Length >= 6)
            {
                float length = Length(shot.path); Vector3 at = Spot(Along(shot.path, along / length)); float want = Mathf.Max(6f, shot.speed * shot.lead), gap = (at - head).magnitude; along += Mathf.Max(0f, shot.speed * dt * Mathf.Clamp(1f + (want - gap) / want, 0f, 2.5f)); Vector3 way = at - head;
                Turn(way, .14f); jet = wantJet || v < shot.speed * .95f; if (v < shot.speed && along < length) SpeedGigTest.Push(way.normalized, Mathf.Min(shot.speed - v, 45f * dt));
                // Keeps the line as a player with a jet would: bleeds the sideways drift.
                Vector3 side = rig.MotionVelocity - way.normalized * Vector3.Dot(rig.MotionVelocity, way.normalized); if (side.sqrMagnitude > .01f) SpeedGigTest.Push(-side.normalized, Mathf.Min(side.magnitude, side.magnitude * 3f * dt));
            }
            else if (shot.body == "boss") { bossHands.Step(loop); if (SpeedGigTest.HasBoss) Turn(SpeedGigTest.BossAt + Vector3.up * 1.3f - head, .12f); glide = false; }
            else if (shot.body == "stand") { Vector3 at; if (shot.aim != "way" && Target(shot.aim, head, out at)) Turn(at - head, .16f); else if (shot.path.Length >= 6) Turn(Spot(V(shot.path, 1)) + Vector3.up * 1.6f - head, .16f); }
            else if (shot.body == "fly") { Vector3 at; if (Target(shot.aim, head, out at)) Turn(at - head, .2f); if (v < shot.speed) SpeedGigTest.Push(Face, Mathf.Min(shot.speed - v, 40f * dt)); }
            rig.SmokeBody(yaw, pitch, glide, jet, jump, stick, dt); Hands(dt);
        }

        static float slash = -1f, bladeLow, bladeNow; static bool slashWaits, slashSlow, bladeOut; static string slashHow = "side"; static System.Reflection.MethodInfo beside;
        /// <summary>The blade hand on its way through a blow; the game itself notices the swing and cuts.</summary>
        static void Slash(Transform head, Quaternion look, Quaternion grip, float dt)
        {
            if (!rolling && clock < -1.5f) slash = -1f;
            if (slashWaits && loop.Heist != null) { var racers = Get(loop.Heist, "racers"); if (beside == null) beside = racers.GetType().GetMethod("Beside", Any); if (beside.Invoke(racers, new object[] { Get(loop.Heist, "Eye"), 5f }) != null) { slashWaits = false; slash = 0f; if (told != null) told.WriteLine(clock.ToString("0.00") + " slash"); } }
            if (slash < 0f) return; float u = slash; slash += slashSlow && u < .26f ? dt * .45f : dt; /* slow: the hand goes back so gently that the game does not take that for the cut; the blow itself cuts */ if (u < .38f && slash >= .38f && loop.Heist != null) { bool cut = loop.Heist.TrySwing(); if (told != null) told.WriteLine(clock.ToString("0.00") + " swing " + (cut ? "meets a rival" : "meets nobody")); } if (slash > .95f) { slash = -1f; return; }
            var keys = Blow(slashHow); Vector3 p0 = loop.Rig.Right.position, p1; Quaternion q0 = loop.Rig.Right.rotation, q1; Vector3 P(int i) { return head.position + look * keys[i].Pos; } Quaternion Q(int i) { return Quaternion.LookRotation(look * keys[i].Axis, look * Vector3.up) * grip; } float k;
            if (u < .26f) { k = Mathf.SmoothStep(0, 1, u / .26f); p1 = P(0); q1 = Q(0); } else if (u < .40f) { k = (u - .26f) / .14f; k *= k; p0 = P(0); q0 = Q(0); p1 = P(1); q1 = Q(1); } else if (u < .52f) { k = (u - .40f) / .12f; p0 = P(1); q0 = Q(1); p1 = P(2); q1 = Q(2); } else { k = Mathf.SmoothStep(0, 1, (u - .52f) / .43f); p1 = p0; q1 = q0; p0 = P(2); q0 = Q(2); }
            loop.Rig.Right.SetPositionAndRotation(Vector3.Lerp(p0, p1, k), Quaternion.Slerp(q0, q1, k));
        }

        /// <summary>Hands where a player holds them, a little alive, and the gun on whoever the shot is about.</summary>
        static void Hands(float dt)
        {
            var rig = loop.Rig; var head = rig.Head.transform; Quaternion look = head.rotation, grip = Quaternion.Inverse(R23TrackedGripPose.LocalRotation); float t = Time.time; Vector3 at;
            Vector3 l = shot.hands.Length >= 6 ? V(shot.hands, 0) : new Vector3(-.24f, -.20f, .42f), r = shot.hands.Length >= 6 ? V(shot.hands, 1) : new Vector3(.19f, -.17f, .44f);
            l += new Vector3(Mathf.PerlinNoise(t * .9f, 1f) - .5f, Mathf.PerlinNoise(t * 1.1f, 2f) - .5f, 0f) * .03f; r += new Vector3(Mathf.PerlinNoise(t * .8f, 3f) - .5f, Mathf.PerlinNoise(t * 1f, 4f) - .5f, 0f) * .02f;
            Vector3 right = head.position + look * r, left = head.position + look * l, aim = look * Vector3.forward; bool have = Target(shot.aim, head.position, out at);
            if (have) { gunAt = gunHas ? Vector3.Lerp(gunAt, at, 1f - Mathf.Exp(-30f * dt)) : at; gunHas = true; Vector3 to = (gunAt - right).normalized; if (Vector3.Dot(to, aim) > .25f) aim = to; } else gunHas = false;
            rig.Right.SetPositionAndRotation(right, Quaternion.LookRotation(aim, look * Vector3.up) * grip); rig.Left.SetPositionAndRotation(left, look * Quaternion.Euler(-6f, 8f, 12f) * grip);
            if (loop.Heist != null && shot.weapon == "blade")
            {   // where the blade waits: tilted out of the way of the eyes, or low at your side, its blade out to the right (0.5.6: one sees that it is a sword)
                bladeNow = Mathf.MoveTowards(bladeNow, bladeLow, dt * 3.2f); float k = Mathf.SmoothStep(0f, 1f, bladeNow); var up = Turned(look * new Vector3(.46f, .82f, .34f).normalized, look * Vector3.forward) * grip; var low_ = Turned(look * (bladeOut ? new Vector3(.93f, -.10f, .26f) : new Vector3(.76f, .33f, .56f)).normalized, look * (bladeOut ? new Vector3(.08f, .82f, .43f) : Vector3.up)) * grip;
                rig.Right.SetPositionAndRotation(head.position + look * Vector3.Lerp(new Vector3(.27f, -.24f, .46f), bladeOut ? r : new Vector3(.23f, -.31f, .50f), k), Quaternion.Slerp(up, low_, k));
            }
            if (loop.Heist == null && shot.weapon == "axe") rig.Right.SetPositionAndRotation(head.position + look * new Vector3(.36f, -.36f, .46f), Turned(look * new Vector3(-.10f, .84f, .52f).normalized, look * Vector3.forward) * grip); // the guitar up and ready, across the lower corner of the picture
            if (loop.Heist == null && have && (shot.weapon == "uzis" || shot.weapon == "matadors")) { Vector3 to = (gunAt - left).normalized; if (Vector3.Dot(to, look * Vector3.forward) > .25f) rig.Left.rotation = Quaternion.LookRotation(to, look * Vector3.up) * grip; }
            Slash(head, look, grip, dt);
            if (shot.weapon == "blade" && loop.Heist != null && (armed += dt) > .3f) { armed = 0f; Blade(); }
            if (shot.weapon != "" && loop.Heist == null && (armed += dt) > .5f) { armed = 0f; if ((bool)Get(loop.Gameplay, "holstered")) Arm(false); }
            bool pull = false; if (wantFire && (shot.aim == "way" || have)) { trigger += dt; if (trigger > shot.burst + shot.rest) trigger = 0f; pull = trigger < shot.burst; }
            if (pull && loop.Heist == null && loop.Gameplay.Ammo <= 1) { if (topUp == null) topUp = loop.Gameplay.GetType().GetMethod("TopUpActiveGun", Any); topUp.Invoke(loop.Gameplay, new object[] { 1f, 60 }); } // what the ROLLING STAGE riff does
            if (pull != pulled && told != null) told.WriteLine(clock.ToString("0.00") + (pull ? " trigger" : " release")); pulled = pull; var hand = rig.RightInput; hand.Trigger = pull ? 1f : 0f; Set(rig, "RightInput", hand); ArenaHands(); Physics.SyncTransforms();
        }

        /// <summary>A race: the blade the game gave you, drawn.</summary>
        static bool seen;
        static void Blade()
        {
            var g = loop.Gameplay; if (g.HasWeapon && !g.IsHolstered) { if (rolling && !seen) { seen = true; if (shot.cam != "fp") WhoAmI(); var models = (IList)Get(g, "weaponModels"); foreach (Transform m in models) if (m != null && m.gameObject.activeInHierarchy) foreach (var r in m.GetComponentsInChildren<Renderer>()) Note("  " + shot.id + " blade " + r.name + " layer " + r.gameObject.layer + " on " + r.enabled + "/" + r.forceRenderingOff + " seen " + r.isVisible + " at " + loop.Rig.Head.transform.InverseTransformPoint(r.bounds.center).ToString("F2") + " mask " + ((eye.cullingMask >> r.gameObject.layer) & 1)); } return; }
            if (g.OwnedWeaponActionIds.Length == 0) { var arm = typeof(R23PlayableLoop).GetMethod("ArmRacer", Any); if (arm != null) arm.Invoke(loop, null); }
            string id = g.OwnedWeaponActionIds.Length > 0 ? g.OwnedWeaponActionIds[0] : "katana"; bool ok = g.SelectWeapon(id); Note(shot.id + " draws " + id + (ok ? "" : ": refused") + ", held " + g.HasWeapon + " holstered " + g.IsHolstered);
        }

        /// <summary>The names of everything in the picture (path, how many, where the first one is).</summary>
        static void Listing()
        {
            var all = new SortedDictionary<string, string>(); var count = new Dictionary<string, int>(); foreach (var r in UnityEngine.Object.FindObjectsByType<Renderer>())
            {
                if (!r.enabled || r.forceRenderingOff) continue; Vector3 v = eye.WorldToViewportPoint(r.bounds.center); if (v.z < 0f || v.x < -.1f || v.x > 1.1f || v.y < -.1f || v.y > 1.1f) continue;
                string path = System.Text.RegularExpressions.Regex.Replace(r.name, "[0-9]+", "#"); for (var p = r.transform.parent; p != null && path.Length < 160; p = p.parent) path = System.Text.RegularExpressions.Regex.Replace(p.name, "[0-9]+", "#") + "/" + path; int n; count.TryGetValue(path, out n); count[path] = n + 1; if (n == 0) all[path] = v.ToString("F2") + " size " + r.bounds.size.magnitude.ToString("0.0");
            }
            foreach (var k in all) told.WriteLine("list " + count[k.Key] + " x " + k.Key + " " + k.Value);
        }

        /// <summary>What there is of your own body, by name, for a camera that looks at you from outside.</summary>
        static void WhoAmI()
        {
            var head = loop.Rig.Head.transform; foreach (var r in UnityEngine.Object.FindObjectsByType<Renderer>())
            {
                if (!r.enabled || (r.bounds.center - head.position).magnitude > 1.6f || r.bounds.size.magnitude > 4f) continue; string path = r.name; for (var p = r.transform.parent; p != null && path.Length < 200; p = p.parent) path = p.name + "/" + path;
                Note("  me " + path + " layer " + r.gameObject.layer + " off " + r.forceRenderingOff + " seen " + r.isVisible + " at " + head.InverseTransformPoint(r.bounds.center).ToString("F2") + " size " + r.bounds.size.magnitude.ToString("0.00") + " shader " + (r.sharedMaterial != null ? r.sharedMaterial.shader.name : "-"));
                var skin = r as SkinnedMeshRenderer; if (skin != null) { string all = ""; foreach (var b in skin.bones) if (b != null && all.Length < 700) all += " " + b.name + head.InverseTransformPoint(b.position).ToString("F2"); Note("    bones" + all); }
            }
        }

        /// <summary>The gun of the shot in your hand; if you do not own it here, the one you have.</summary>
        static float armed;
        static void Arm(bool tell)
        {
            var guns = loop.Gameplay; string want = Array.IndexOf(guns.OwnedWeaponActionIds, shot.weapon) >= 0 ? shot.weapon : guns.ActiveWeaponActionId; bool ok = guns.SelectWeapon(want);
            if (tell && (!ok || want != shot.weapon)) Note(shot.id + " wants " + shot.weapon + ", owns " + string.Join(" ", guns.OwnedWeaponActionIds) + ", takes " + want + (ok ? "" : ": refused"));
        }

        static bool Target(string what, Vector3 from, out Vector3 at)
        {
            at = from; if (string.IsNullOrEmpty(what) || what == "way") return false;
            if (what == "boss") { if (!SpeedGigTest.HasBoss) return false; at = SpeedGigTest.BossAt + Vector3.up * 1.3f; return true; }
            if (what == "player") { at = loop.Rig.Head.transform.position; return true; }
            if (what == "enemy") { if (!SpeedGigTest.Enemy(from, out at)) return false; at += Vector3.up * 1.2f; return true; }
            if (what == "rival" && loop.Heist != null)
            {
                float best = 140f; bool any = false; for (int i = 0; i < loop.Heist.RivalCount; i++) { Vector3 p = loop.Heist.RivalPosition(i); float d = (p - from).magnitude; if (d < 3f || d > best || Vector3.Dot((p - from) / d, Face) < .5f) continue; best = d; at = p; any = true; } return any;
            }
            if (what.StartsWith("bot")) { int i; if (!int.TryParse(what.Substring(3), out i)) i = picked; var b = R26BotRuntime.Active; var a = b == null || i < 0 ? null : b.ReadBotAvatar(i); if (a == null || a.Head == null) return false; at = a.Head.position + Vector3.down * .32f; return true; }
            if (what.StartsWith("racer") && loop.Heist != null) { int i = int.Parse(what.Substring(5)); if (i >= loop.Heist.RivalCount) return false; at = loop.Heist.RivalPosition(i); return true; }
            Vector3 way; bool road;
            if (what == "courier") { if (!SpeedBootlegTest.Courier(out at, out way)) return false; at += Vector3.up * 1.2f; return true; }
            if (what == "chaser") { if (!SpeedBootlegTest.Chaser(out at, out road)) return false; at += Vector3.up * 1.2f; return true; }
            if (what == "thief") { if (!SpeedGigTest.FirstThief(out at, out way)) return false; at += Vector3.up * 1.2f; return true; }
            if (what == "tape") { if (!SpeedBootlegTest.On) return false; at = SpeedBootlegTest.At; return true; }
            if (what == "tank") { if (loop.Rig.ReadVehicles == null) return false; float best = 1e9f; foreach (var v in loop.Rig.ReadVehicles()) if (v.Kind == "tank") { var p = new Vector3(v.Rest.X, v.Rest.Y, v.Rest.Z); float d = (p - from).magnitude; if (d < best) { best = d; at = p + Vector3.up * 1.5f; } } return best < 1e8f; }
            var n = what.Split(' '); if (n.Length == 3) { at = Spot(new Vector3(float.Parse(n[0], C), float.Parse(n[1], C), float.Parse(n[2], C))); return true; }
            return false;
        }

        // ---- the course: any place on it, flying, with the band where the shot wants it
        static void JumpAlong(Shot next)
        {
            var run = loop.Heist; if (run == null) return; float length = SkyjackTest.CourseLength; var rings = SkyjackTest.Rings; int gate = rings.Length; for (int i = 0; i < rings.Length; i++) if (rings[i] > next.s + 14f) { gate = i; break; }
            Set(run, "Passed", gate); Set(run, "Progress", next.s); Set(run, "phase", Enum.Parse(run.GetType().GetNestedType("Phase", Any), "Race")); var stage = Get(run, "world"); stage.GetType().GetMethod("ShowGates", Any).Invoke(stage, new object[] { gate % rings.Length });
            run.GetType().GetMethod("FlyIn", Any).Invoke(run, new object[] { next.s, next.cruise }); sinceGo = 1f; Vector3 to = SkyjackTest.OnLine(next.s + 40f, 0f, 0f) - SkyjackTest.OnLine(next.s, 0f, 0f); Turn(to, 0f);
            var racers = (IList)Get(Get(run, "racers"), "All"); for (int i = 0; i * 3 + 2 < next.rivals.Length && i < racers.Count; i++) { var r = racers[i]; Set(r, "Progress", next.s + next.rivals[i * 3]); Set(r, "Lat", next.rivals[i * 3 + 1]); Set(r, "LatTarget", next.rivals[i * 3 + 1]); Set(r, "Vert", next.rivals[i * 3 + 2]); Set(r, "VertTarget", next.rivals[i * 3 + 2]); Set(r, "Speed", next.cruise); Set(r, "Slow", 0f); Set(r, "Spin", 0f); }
            Note(next.id + " on the line at " + next.s + " of " + length.ToString("0") + " m, ring " + gate);
        }
        static float RaceClock() { var run = loop.Heist; return run == null ? 0f : Convert.ToSingle(Get(Get(run, "world"), "Clock")) - (float)Get(run, "goAt"); }

        // ---- things that happen at a time: "1.2 warp; 2 pedal 3"
        struct Cue { public float At; public string Do; public string[] With; }
        static readonly List<Cue> cues = new List<Cue>();
        static void ReadEvents()
        {
            cues.Clear(); foreach (string line in shot.events.Split(';')) { var w = line.Trim().Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries); if (w.Length < 2) continue; var with = new string[w.Length - 2]; Array.Copy(w, 2, with, 0, with.Length); cues.Add(new Cue { At = float.Parse(w[0], C), Do = w[1], With = with }); }
            cues.Sort((a, b) => a.At.CompareTo(b.At));
        }
        static float N(Cue c, int i, float or = 0f) { return i < c.With.Length ? float.Parse(c.With[i], C) : or; }
        static void RunEvents()
        {
            while (cues.Count > 0 && cues[0].At <= clock + 1e-4f)
            {
                var c = cues[0]; cues.RemoveAt(0); var rig = loop.Rig; Vector3 at, look; if (told != null) told.WriteLine(clock.ToString("0.00") + " " + c.Do + " " + string.Join(" ", c.With));
                switch (c.Do)
                {
                    case "warp": SkyjackTest.FillHeat(); if (!SkyjackTest.Warp(c.With.Length >= 3 ? new Vector3(N(c, 0), N(c, 1), N(c, 2)) : Face)) Note(shot.id + " warp refused"); break;
                    case "heat": SpeedGigTest.SetHeat(N(c, 0, 100f)); break;
                    case "pedal": SkyjackTest.Give(loop.Heist, (int)N(c, 0, 1f)); break;
                    case "usepedal": loop.Heist.UsePedal(false); break;
                    case "push": SpeedGigTest.Push(new Vector3(N(c, 0), N(c, 1), N(c, 2)).normalized, N(c, 3, 20f)); break;
                    case "slash": slashHow = c.With.Length > 0 ? c.With[0] : "side"; slashSlow = c.With.Length > 1 && c.With[1] == "slow"; slashWaits = c.With.Length > 1 && !slashSlow; if (!slashWaits) slash = 0f; break; // a cut with the blade; a second word: as soon as somebody flies beside you
                    case "fuel": rig.GetType().GetMethod("ChargeSkyjackPack", Any).Invoke(rig, null); break;
                    case "forward": SpeedGigTest.Push(Face, N(c, 0, 20f)); break;
                    case "glide": wantGlide = N(c, 0, 1f) > 0f; break;
                    case "jet": wantJet = N(c, 0, 1f) > 0f; break;
                    case "fire": wantFire = N(c, 0, 1f) > 0f; trigger = 0f; break;
                    case "weapon": loop.Gameplay.SelectWeapon(c.With[0]); break;
                    case "place": at = Spot(new Vector3(N(c, 0), N(c, 1), N(c, 2))); look = Spot(new Vector3(N(c, 3), N(c, 4), N(c, 5))); Turn(look - at, 0f); rig.SetSpawn(at, look); break;
                    case "near": if (Target(c.With[0], rig.FeetWorld, out at)) { Vector3 off = new Vector3(N(c, 1), N(c, 2), N(c, 3)); Turn(-off, 0f); rig.SetSpawn(at + off, at); } break;
                    case "meet": Meet(N(c, 0, 14f)); break;
                    case "givebot": SpeedBootlegTest.GiveBot(false); break;
                    case "giveyou": SpeedBootlegTest.GiveYou(); break;
                    case "behind": // onto the road of whoever carries the tape (or of a thief), so many metres back, already moving
                        if (c.With[0] == "thief" ? SpeedGigTest.ThiefRoad(N(c, 1, 14f), out at, out look) : SpeedBootlegTest.RoadBehind(N(c, 1, 14f), out at, out look)) { Turn(look, 0f); rig.SetSpawn(at + Vector3.up * .4f, at + look * 10f); SpeedGigTest.Push(look.normalized, N(c, 2, 18f)); } else Note(shot.id + " no road behind " + c.With[0]); break;
                    case "lay": SpeedRoadTest.Lay(Spot(new Vector3(N(c, 0), N(c, 1), N(c, 2))), Spot(new Vector3(N(c, 3), N(c, 4), N(c, 5)))); break;
                    case "kill": SpeedNightTest.KillOne(loop, N(c, 0) > 0f); break;
                    case "slay": SpeedGigTest.Slay(); break;
                    case "shoot": SpeedGigTest.Shoot(N(c, 0, 20f)); break;
                    case "deal": SpeedNightTest.Settle(); break;
                    case "pick": SpeedNightTest.Pick((int)N(c, 0)); break;
                    case "dawn": SpeedNightTest.Sunrise(loop); break;
                    case "post": Post((int)N(c, 0), c.With.Length > 1 ? c.With[1] : "gig"); break;
                    case "page": typeof(R23VrUI).GetMethod("SetPage", Any, null, new[] { typeof(R23UiPage) }, null).Invoke(loop.UI, new[] { Enum.Parse(typeof(R23UiPage), c.With[0]) }); break;
                    case "glider": SpeedGliders.TestEquip((int)N(c, 0)); break;
                    case "style": worn = c.With[0]; loop.Appearance.SelectStyle(worn); break;
                    default: if (!GuideCue(c)) Note("unknown event " + c.Do); break;
                }
            }
        }
        /// <summary>Puts you where most of the enemies are in plain sight, so many metres from one of them.</summary>
        static void Meet(float far)
        {
            var all = new List<Vector3>(); Vector3 feet, chest, at = Vector3.zero, look = Vector3.zero; for (int i = 0; SpeedNightTest.Enemy(i, out feet, out chest); i++) all.Add(chest);
            const int solid = 1 | 1 << 8; float best = -1f; RaycastHit hit;
            foreach (var e in all) for (int k = 0; k < 48; k++)
            {
                Vector3 away = Quaternion.Euler(0f, k * 15f, 0f) * Vector3.forward, p = e + away * (k < 24 ? far : far * .7f) + Vector3.up * .8f; if (Physics.Linecast(e, p, solid, QueryTriggerInteraction.Ignore) || !Physics.Raycast(p, Vector3.down, out hit, 7f, solid, QueryTriggerInteraction.Ignore)) continue;
                Vector3 eyes = hit.point + Vector3.up * 1.65f; if (Physics.CheckSphere(eyes, .7f, solid, QueryTriggerInteraction.Ignore)) continue; float score = 0f;
                foreach (var o in all) { Vector3 to = o - eyes; float d = to.magnitude; if (d < 50f && d > 3f && Vector3.Dot(to / d, -away) > .6f && !Physics.Linecast(eyes, o, solid, QueryTriggerInteraction.Ignore)) score += 2f - d / 50f; }
                if (score > best) { best = score; at = hit.point; look = e; }
            }
            Note(shot.id + " meets " + all.Count + ", in sight " + best.ToString("0.0")); if (best < 0f) return; Turn(look - at - Vector3.up * 1.65f, 0f); loop.Rig.SetSpawn(at + Vector3.up * .05f, look);
        }
        /// <summary>A gig is won or a track finished, so its poster goes up on the street.</summary>
        static void Post(int number, string kind)
        {
            var profile = ProgressionRuntime.Service.Profile; string id = "";
            if (kind == "gig") { if (number < Posters.Length) id = Posters[number]; if (id != "") profile.BookGig(id, true, 100); }
            else { var courses = SkyjackTest.InstalledCourses(); if (number < courses.Length) { id = courses[number]; Book(profile, id); } }
            if (id == "") return; if (loop.Lobby.Street != null) loop.Lobby.Street.PostUp(); if (told != null) told.WriteLine("posted " + id);
        }
        static readonly string[] Posters = { "riot", "vandal", "the_headliner", "splitlip", "noise_complaint", "runaways", "stage_dive", "bootleggers", "gravity_run", "lightning_rod", "the_heist" };
        static void Book(ProgressionProfile profile, string id)
        {
            var book = typeof(ProgressionProfile).GetMethod("BookRace", Any); var want = book.GetParameters(); var give = new object[want.Length]; for (int i = 0; i < give.Length; i++) give[i] = want[i].ParameterType == typeof(string) ? id : want[i].HasDefaultValue ? want[i].DefaultValue : Convert.ChangeType(1, want[i].ParameterType); book.Invoke(profile, give);
        }
    }
}
#endif
