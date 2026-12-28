#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    /// <summary>09: how Big Walter goes home. The east wall has a place that is shut by stones cut to look exactly like the rest of it (build_floor5_sea.py, breach); each is a chunk of the floor with its own collider.
    /// He runs up, the first blow opens cracks with light in them, the second one bursts the wall, and he goes out through the hole into the open sea. The hole and the stones stay.
    /// The host only says "leave"; every machine plays the same clock from there.</summary>
    internal sealed partial class DeepCuts
    {
        sealed class Stone { public Transform Body; public Collider Solid; public Vector3 Home, Mid, At, Speed, Axis; public Quaternion HomeTurn, Turn; public float Spin, Scale; public bool Lies, Out; }
        readonly List<Stone> stones = new List<Stone>(); GameObject holeLight; bool wallRead; int blows; float burst = -1f; Vector3 hole;
        const float Draws = 1.5f, FirstBlow = 3.3f, Recoils = 5.0f, SecondBlow = 6.4f, GoneBy = 14.6f, Reach_ = 14.8f;

        /// <summary>The stones find their chunks by the middle of their boxes: the floor file names both.</summary>
        void ReadWall()
        {
            if (wallRead || Run.Floor.Scene == null) return; var r = Run.Floor.Find("09"); if (r == null) return; wallRead = true; Vector3 at; float yaw; var mids = new List<Vector3>(); while (Run.Floor.Mark(r.Index, "stone" + (mids.Count + 1), out at, out yaw)) mids.Add(at); if (mids.Count == 0) return;
            Vector3 lit; bool light = Run.Floor.Mark(r.Index, "holelight", out lit, out yaw); foreach (int c in r.Chunks)
            {
                var t = Run.Floor.Scene.TrackChunk(c); var mesh = t == null ? null : t.GetComponent<MeshFilter>(); if (mesh == null || mesh.sharedMesh == null) continue; var mid = t.TransformPoint(mesh.sharedMesh.bounds.center); if (light && (mid - lit).sqrMagnitude < .01f) { holeLight = t.gameObject; continue; }
                foreach (var m in mids) if ((mid - m).sqrMagnitude < .01f) { stones.Add(new Stone { Body = t, Solid = t.GetComponent<Collider>(), Home = t.position, HomeTurn = t.rotation, Mid = mid, At = mid, Turn = Quaternion.identity, Scale = 1f }); break; }
            }
            foreach (var s in stones) hole += s.Mid / stones.Count; if (stones.Count != mids.Count || holeLight == null) Debug.LogWarning("DEEP wall: " + stones.Count + " of " + mids.Count + " stones found" + (holeLight == null ? ", no light" : ""));
        }
        void WholeWall() { ReadWall(); blows = 0; burst = -1f; if (holeLight != null) holeLight.SetActive(false); foreach (var s in stones) { s.At = s.Mid; s.Turn = Quaternion.identity; s.Scale = 1f; s.Speed = Vector3.zero; s.Lies = s.Out = false; if (s.Solid != null) s.Solid.enabled = true; Lay(s); } PitDeep.Stamp++; }
        static void Lay(Stone s) { if (s.Body == null) return; s.Body.SetPositionAndRotation(s.At - s.Turn * ((s.Mid - s.Home) * s.Scale), s.Turn * s.HomeTurn); s.Body.localScale = Vector3.one * s.Scale; }

        /// <summary>Is somebody between him and the wall? He waits for a moment, he is polite.</summary>
        bool InHisWay(PitBody b) { var d = b.Chest - Place("whale"); return d.x > 4f && d.x < 40f && Mathf.Abs(d.z) < 7f && d.y > -4f && d.y < 9f; }

        /// <summary>How far along he is after t seconds, how much higher, and how small the distance makes him: out there the sea is painted, so he shrinks instead of leaving it.</summary>
        static float Along(float t, out float up, out float small)
        {
            float a; if (t < Draws) a = -3f * Smooth(t / Draws); else if (t < FirstBlow) { float k = (t - Draws) / (FirstBlow - Draws); a = Mathf.Lerp(-3f, Reach_, k * k); } else if (t < Recoils) { float k = (t - FirstBlow) / (Recoils - FirstBlow); a = Reach_ - 6.5f * (1f - (1f - k) * (1f - k)); } else if (t < SecondBlow) { float k = (t - Recoils) / (SecondBlow - Recoils); a = Mathf.Lerp(Reach_ - 6.5f, Reach_ + 1f, k * k); } else { float s = t - SecondBlow; a = Reach_ + 1f + 6.4f * s + 1.6f * (1f - Mathf.Exp(-2f * s)); }
            up = 4.4f * Smooth(t / FirstBlow) + 3f * Smooth((t - SecondBlow - 2.5f) / 6f); small = Mathf.Lerp(1f, .26f, Mathf.Pow(Mathf.Clamp01((a - 40f) / 28f), .8f)); return a;
        }
        static float Smooth(float k) { k = Mathf.Clamp01(k); return k * k * (3f - 2f * k); }

        void Leaving(float dt)
        {
            float was = leaveAt; leaveAt += dt; Prop p; if (was < Draws && leaveAt >= Draws && !Run.Quiet) Run.Sound.Play("whale_low", Place("whale"), 1f); if (was < FirstBlow && leaveAt >= FirstBlow) Blow(1); if (was < SecondBlow && leaveAt >= SecondBlow) Blow(2); if (was < SecondBlow + 3.4f && leaveAt >= SecondBlow + 3.4f && !Run.Quiet) Run.Sound.Play("whale_sing", hole, 1f);
            if (!props.TryGetValue("whale", out p) || p.Rig == null) return; if (leaveAt > GoneBy) { p.Rig.Root.gameObject.SetActive(false); return; }
            float up, small, a = Along(leaveAt, out up, out small), a2 = Along(leaveAt + .08f, out float up2, out _); var front = Quaternion.Euler(0f, p.Yaw, 0f) * Vector3.forward; float pitch = a2 > a ? Mathf.Clamp(Mathf.Atan2(up2 - up, a2 - a) * Mathf.Rad2Deg * .7f, -12f, 12f) : 0f; if (leaveAt > FirstBlow && leaveAt < Recoils) pitch += 9f * Mathf.Sin((leaveAt - FirstBlow) / (Recoils - FirstBlow) * Mathf.PI);
            p.Rig.Root.SetPositionAndRotation(p.At + front * a + Vector3.up * up, Quaternion.Euler(-pitch, p.Yaw, 4f * Mathf.Sin(leaveAt * 1.3f))); p.Rig.Root.localScale = Vector3.one * small; p.Rig.Light = Color.Lerp(Run.Floor.LightAt(p.At + front * Mathf.Min(a, 18f)), new Color(.9f, .98f, 1f), Mathf.Clamp01((a - 22f) / 40f));
        }

        void Blow(int n)
        {
            ReadWall(); blows = n; if (stones.Count == 0) return; var rnd = new System.Random(7 + n); float R(float a, float b) { return a + (b - a) * (float)rnd.NextDouble(); }
            var hit = hole + Vector3.left * 1.6f; if (n == 1) { foreach (var s in stones) { float near = 1f - Mathf.Clamp01((s.Mid - hole).magnitude / 11f); s.Scale = .975f - .02f * near; s.At = s.Mid + Vector3.right * R(.05f, .15f + .45f * near); s.Turn = Quaternion.Euler(R(-3f, 3f) * (.4f + near), R(-3f, 3f) * (.4f + near), R(-2f, 2f)); Lay(s); } }
            else { burst = 0f; if (holeLight != null) holeLight.SetActive(true); PitDeep.Stamp++; foreach (var s in stones) { var away = s.Mid - hole; away.x = 0f; float far = away.magnitude; away = far < .1f ? Vector3.up : away / far; s.Out = R(0f, 1f) < .62f && far < 7.5f; s.Speed = (s.Out ? Vector3.right * R(7f, 12f) : Vector3.left * R(2.4f, 5.2f)) + away * R(2f, 4.6f) + Vector3.up * R(.4f, 1.8f); s.Axis = new Vector3(R(-1f, 1f), R(-1f, 1f), R(-1f, 1f)).normalized; s.Spin = R(35f, 95f); s.Scale = .94f; if (s.Solid != null) s.Solid.enabled = false; } }
            if (Run.Quiet) return; Run.Sound.Play(n == 1 ? "wall_crack" : "wall_burst", hit, 1f); float hard = n == 1 ? .55f : 1f; PitSelf.Buzz(0, hard, .15f + .3f * hard); PitSelf.Buzz(1, hard, .15f + .3f * hard); var dust = new Color(.62f, .74f, .84f, .5f); var chip = new Color(.42f, .62f, .84f);
            if (n == 1) { foreach (var s in stones) { var at = s.Mid + Vector3.left * 1.4f; Run.Fx.Burst(PitBit.Puff, at, 2, 1.6f, .8f, 1.5f, dust, -.1f, Vector3.left * .6f); Run.Fx.Burst(PitBit.Confetti, at, 3, 2.6f, .16f, 1.8f, chip, 1.6f, Vector3.left * .8f); } Run.Fx.Pop(PitBit.Ring, hit, 2f, 12f, .5f, foam); return; }
            for (int i = 0; i < 26; i++) { float t = i * 2.399f, k = Mathf.Sqrt((i + .5f) / 26f); var at = hole + new Vector3(-1.5f, Mathf.Sin(t) * 7f * k, Mathf.Cos(t) * 9.6f * k); Run.Fx.Burst(PitBit.Puff, at, 2, 3.4f, Run.Fx.R(1.4f, 2.8f), Run.Fx.R(2.2f, 4.4f), dust, -.12f, Vector3.left * Run.Fx.R(.6f, 1.6f)); Run.Fx.Burst(PitBit.Confetti, at, 3, 6f, Run.Fx.R(.14f, .42f), Run.Fx.R(1.8f, 3.2f), Color.Lerp(chip, Color.white, Run.Fx.R(0f, .4f)), 2.2f, Vector3.left * .7f); Run.Fx.Burst(PitBit.Ring, at, 2, 5f, .16f, 2.2f, foam, -2.4f, Vector3.left * .5f); }
            Run.Fx.Pop(PitBit.Star, hit, 2f, 17f, .35f, Color.white); Run.Fx.Pop(PitBit.Ring, hit, 3f, 30f, 1.1f, foam);
        }

        /// <summary>Stones in water: a push, a lot of drag, a slow fall. What falls inside lies on the sand below the hole, what flies out lies outside.</summary>
        void Flying(float dt)
        {
            burst += dt; if (burst > 20f) return; float bed = Place("whale").y - 17.6f, drag = Mathf.Exp(-.75f * dt); foreach (var s in stones)
            {
                if (s.Lies) continue; s.Speed = s.Speed * drag + Vector3.down * (3.1f * dt); s.At += s.Speed * dt; s.Turn = Quaternion.AngleAxis(s.Spin * dt, s.Axis) * s.Turn; s.Spin *= Mathf.Exp(-.25f * dt); float low = bed + (s.Out ? 11.2f : .9f); RaycastHit hit; if (!s.Out && s.At.y < bed + 5f && Physics.Raycast(s.At + Vector3.up * 2f, Vector3.down, out hit, 9f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) low = hit.point.y + .55f; if (s.Out && s.At.x < hole.x + 2.6f && s.Speed.x < 2f) s.Speed.x = 2f; if (!s.Out && s.At.x > hole.x - 3f && s.Speed.x > -1.6f) s.Speed.x = -1.6f;
                if (s.At.y <= low && s.Speed.y < 0f) { s.At.y = low; s.Lies = true; if (!Run.Quiet && !s.Out) { Run.Sound.Play("stone_land", s.At, .8f); Run.Fx.Burst(PitBit.Puff, s.At, 7, 2f, .9f, 2f, new Color(.86f, .8f, .64f, .5f), -.1f, Vector3.up * .4f); } } Lay(s);
            }
            if (!Run.Quiet && burst < 5f && Run.Fx.R(0f, 1f) < dt * 10f) Run.Fx.Burst(PitBit.Puff, hole + new Vector3(Run.Fx.R(-4f, 1f), Run.Fx.R(-6f, 6f), Run.Fx.R(-9f, 9f)), 1, .8f, Run.Fx.R(1.2f, 2.2f), 2.6f, new Color(.7f, .84f, .92f, .3f), -.08f);
        }
    }
}
#endif
