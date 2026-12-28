#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    // Note bursts: a handful of notes and stars cut from paper that spray out of a rival when it is hit, or out of a sour note
    // the player pops, then shrink away. Close to your own eyes they are small and fly out to the sides, never across the view. Pure feedback, no gameplay. Pooled: no allocation during the race.
    internal sealed partial class SkyjackRacers
    {
        sealed class BurstShard { public Transform T; public Vector3 Pos, Vel, Axis; public float Life, Size, Spin; }

        const int BurstPerRacer = 9, BurstSour = 10;
        const float BurstLife = .85f;
        // One pool per rival (in its colours) plus a crimson pool for popped sour notes (index All.Count).
        readonly List<List<BurstShard>> burstPools = new List<List<BurstShard>>();
        readonly List<BurstShard> burstLive = new List<BurstShard>();

        void BurstBuild()
        {
            for (int i = 0; i <= All.Count; i++)
            {
                bool sour = i == All.Count;
                int head = sour ? 0xd90b2c : All[i].Colour, trim = sour ? 0x160c24 : All[i].Accent;
                var shapes = new Transform[3];
                for (int k = 0; k < 3; k++)
                {
                    if (sour) BurstTorn(k); else BurstNote(k, head, trim);
                    shapes[k] = B.Bake((sour ? "Burst sour " : "Burst " + All[i].Name + " ") + k, Vector3.zero);
                    shapes[k].gameObject.SetActive(false);
                }
                var pool = new List<BurstShard>();
                int n = sour ? BurstSour : BurstPerRacer;
                for (int k = 0; k < n; k++)
                {
                    var t = k < 3 ? shapes[k] : Object.Instantiate(shapes[k % 3].gameObject, root, false).transform;
                    pool.Add(new BurstShard { T = t });
                }
                burstPools.Add(pool);
            }
        }

        static Vector2 P(float x, float y) => new Vector2(x, y);
        static Vector2[] NoteHead(float x, float y, float size)
        {
            var cut = new Vector2[12];
            for (int i = 0; i < 12; i++)
            {
                float a = i * Mathf.PI / 6; Vector2 e = P(Mathf.Cos(a) * .36f, Mathf.Sin(a) * .25f) * size;
                cut[i] = P(x + e.x * .906f - e.y * .423f, y + e.x * .423f + e.y * .906f);
            }
            return cut;
        }
        static readonly Vector2[] NoteFlag = { P(.29f, 1.12f), P(.29f, .74f), P(.47f, .60f), P(.56f, .44f), P(.52f, .22f), P(.70f, .44f), P(.68f, .68f), P(.50f, .88f) };
        static readonly Vector2[] NoteStem = { P(.25f, .06f), P(.34f, .06f), P(.34f, 1.12f), P(.25f, 1.12f) };
        static Vector2[] StarCut(int points, float outer, float inner, float uneven)
        {
            var cut = new Vector2[points * 2];
            for (int i = 0; i < cut.Length; i++)
            {
                float a = (i + .25f) * Mathf.PI / points, r = i % 2 == 0 ? outer * (1 + uneven * Mathf.Sin(i * 2.4f)) : inner;
                cut[i] = P(Mathf.Cos(a) * r, Mathf.Sin(a) * r);
            }
            return cut;
        }

        // A rival loses a quaver, a pair of notes under one beam, and a star, in its own two colors. About a metre tall at size 1.
        void BurstNote(int kind, int head, int trim)
        {
            Vector3 at = new Vector3(-.12f, -.4f, 0); Quaternion q = Quaternion.identity;
            if (kind == 0) { B.Paper(at, q, NoteStem, head); B.Paper(at, q, NoteFlag, head); B.Paper(at, q, NoteHead(0, 0, 1), head); }
            else if (kind == 1)
            {
                at = new Vector3(-.36f, -.4f, 0);
                B.Paper(at, q, new[] { P(.17f, .04f), P(.25f, .04f), P(.25f, .98f), P(.17f, .92f) }, head);
                B.Paper(at, q, new[] { P(.85f, .18f), P(.93f, .18f), P(.93f, 1.16f), P(.85f, 1.10f) }, head);
                B.Paper(at, q, new[] { P(.17f, .70f), P(.93f, .90f), P(.93f, 1.16f), P(.17f, .96f) }, head);
                B.Paper(at, q, NoteHead(0, 0, .74f), head); B.Paper(at, q, NoteHead(.68f, .14f, .74f), head);
            }
            else B.Paper(Vector3.zero, q, StarCut(5, .46f, .21f, 0), trim == 0x142138 || trim == 0x16161c ? 0xffd23a : trim, true);
        }

        // What is left of a sour note: a jagged splash, the X it wore, and a quaver in the wrong color.
        void BurstTorn(int kind)
        {
            Quaternion q = Quaternion.identity;
            if (kind == 0) B.Paper(Vector3.zero, q, StarCut(7, .52f, .24f, .28f), 0xff1a6b, true);
            else if (kind == 1)
                for (int s = -1; s <= 1; s += 2) B.Paper(Vector3.zero, Quaternion.AngleAxis(45 * s, Vector3.forward), new[] { P(-.44f, -.09f), P(.40f, -.07f), P(.47f, .10f), P(-.40f, .08f) }, 0xffd6ea);
            else { Vector3 at = new Vector3(-.12f, -.4f, 0); B.Paper(at, q, NoteStem, 0xd90b2c); B.Paper(at, q, NoteFlag, 0xd90b2c); B.Paper(at, q, NoteHead(0, 0, 1), 0xd90b2c); }
        }

        // Spray a burst at a race-root position, carried along by the velocity of whatever burst.
        void Burst(int pool, Vector3 at, Vector3 carry, int count, float speed)
        {
            if (pool < 0 || pool >= burstPools.Count) return;
            Vector3 eye = Humans[LocalHuman].Eye, way = Humans[LocalHuman].Velocity.sqrMagnitude > 1 ? Humans[LocalHuman].Velocity.normalized : Vector3.forward;
            float away = (at - eye).magnitude; bool close = away < 5;
            foreach (var s in burstPools[pool])
            {
                if (count <= 0) break;
                if (s.Life > 0) continue;
                count--;
                s.Pos = at + Random.insideUnitSphere * .6f;
                Vector3 dir = Random.onUnitSphere;
                if (close) { dir -= way * Vector3.Dot(dir, way) * .85f; dir = dir.sqrMagnitude > .01f ? dir.normalized : Vector3.up; s.Pos = Vector3.Lerp(s.Pos, eye, .5f) + dir * Rand(1.7f, 2.6f); }
                s.Vel = carry * .85f + dir * speed * Rand(.6f, 1.2f);
                s.Axis = Random.onUnitSphere;
                s.Spin = Rand(-720, 720);
                s.Size = Rand(.8f, 1.2f) * Mathf.Lerp(.5f, 1.7f, Mathf.InverseLerp(4, 60, away));     // a far hit still has to be seen
                s.Life = BurstLife * Rand(.8f, 1.15f);
                s.T.localRotation = Random.rotationUniform;
                s.T.gameObject.SetActive(true);
                burstLive.Add(s);
            }
        }

        void BurstStep(float dt)
        {
            for (int i = burstLive.Count - 1; i >= 0; i--)
            {
                var s = burstLive[i];
                s.Life -= dt;
                if (s.Life <= 0)
                {
                    s.T.gameObject.SetActive(false);
                    burstLive.RemoveAt(i);
                    continue;
                }
                s.Vel *= Mathf.Exp(-dt * 2.2f);
                s.Pos += s.Vel * dt;
                float k = Mathf.Clamp01(s.Life / BurstLife);
                // Pop in fast, hold, then shrink to nothing (opaque shader, so no alpha fade).
                float grow = Mathf.Clamp01((BurstLife - s.Life) * 12);
                s.T.localPosition = s.Pos;
                s.T.localScale = Vector3.one * (s.Size * grow * Mathf.Sqrt(k) * Mathf.InverseLerp(.8f, 1.9f, (s.Pos - Humans[LocalHuman].Eye).magnitude) + .01f);
                s.T.localRotation = Quaternion.AngleAxis(s.Spin * dt, s.Axis) * s.T.localRotation;
            }
        }

        // Editor photo tool: freeze a burst mid-spray (pool = rival index, or All.Count for a popped sour note).
        internal void PreviewBurst(int pool, Vector3 at, float seconds)
        {
            Burst(pool, at, Vector3.zero, 99, pool == All.Count ? 9 : 12);
            for (float t = 0; t < seconds; t += 1 / 60f) BurstStep(1 / 60f);
        }

        void BurstClear()
        {
            foreach (var s in burstLive) { s.Life = 0; s.T.gameObject.SetActive(false); }
            burstLive.Clear();
        }
    }
}
#endif
