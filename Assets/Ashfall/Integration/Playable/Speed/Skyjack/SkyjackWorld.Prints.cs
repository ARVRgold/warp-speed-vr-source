#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using Object = UnityEngine.Object;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    internal sealed partial class SkyjackWorld
    {
        // ---------------------------------------------------------------- SOUNDHOLE's prints: pictures cut out of one sheet and stuck on the instruments
        // Resources/SoundholePrints, drawn by tools/speed-tracks/soundhole_art.py. They lie on what is already there and change nothing you can hit.
        Material printMat;
        readonly List<Vector3> stuckAt = new List<Vector3>(); readonly List<Vector2> stuckUv = new List<Vector2>(); readonly List<int> stuckTri = new List<int>();

        static Vector2 PrintUv(Rect r, float u, float v) => new Vector2((r.x + r.width * u) / PrintSheet, (r.y + r.height * v) / PrintSheet);

        /// <summary>Sticks a picture on a surface: `at` says where the point (u from the left, v from below) of the picture goes.</summary>
        void Stick(string picture, Func<float, float, Vector3> at, int across = 1, int up = 1)
        {
            Rect r = PrintAt[picture]; int n = stuckAt.Count;
            for (int j = 0; j <= up; j++) for (int i = 0; i <= across; i++) { float u = i / (float)across, v = j / (float)up; stuckAt.Add(at(u, v)); stuckUv.Add(PrintUv(r, u, v)); }
            for (int j = 0; j < up; j++) for (int i = 0; i < across; i++)
            {
                int a = n + j * (across + 1) + i, b = a + across + 1; stuckTri.Add(a); stuckTri.Add(b); stuckTri.Add(a + 1); stuckTri.Add(a + 1); stuckTri.Add(b); stuckTri.Add(b + 1);
            }
        }

        void Flat2(string picture, Vector3 centre, Vector3 right, Vector3 up, float wide, float tall) =>
            Stick(picture, (u, v) => centre + right * ((u - .5f) * wide) + up * ((v - .5f) * tall));

        /// <summary>A band around a drum, `times` pictures long: axis * Z is up in the picture, `from` its lower edge.</summary>
        void Around(string picture, Vector3 from, Quaternion axis, float radius, float tall, int times, float turn = 0)
        {
            for (int k = 0; k < times; k++) { int part = k; Stick(picture, (u, v) => from + axis * (Quaternion.AngleAxis((part + u + turn) * 360f / times, Z) * Y * radius + Z * (tall * v)), 24 / times); }
        }

        Transform Stuck(string name, Vector3 at, Transform parent = null)
        {
            if (stuckAt.Count == 0) return null;
            if (printMat == null) printMat = new Material(Resources.Load<Shader>("SkyjackPrint")) { mainTexture = Resources.Load<Texture2D>("SoundholePrints") };
            var m = new Mesh { name = name }; m.SetVertices(stuckAt); m.SetUVs(0, stuckUv); m.SetTriangles(stuckTri, 0); m.RecalculateBounds(); stuckAt.Clear(); stuckUv.Clear(); stuckTri.Clear(); meshes.Add(m);
            var g = new GameObject(name); g.transform.SetParent(parent != null ? parent : root, false); g.transform.localPosition = at; g.AddComponent<MeshFilter>().sharedMesh = m;
            var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = printMat; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false;
            return g.transform;
        }

        void PrintsDispose()
        {
            if (printMat == null) return;
            var sheet = printMat.mainTexture; Object.Destroy(printMat); if (sheet != null) Resources.UnloadAsset(sheet);
        }

        // ---------------------------------------------------------------- the guitar has a face: you dive into its mouth
        static readonly string[] Inlays = { "skull", "bolt", "eye", "star", "bat", "ghost", "moon", "heart" };
        void Inlay(int which, float x, float y, float z, float half) => Flat2("inlay_" + Inlays[which], V(x, y + .1f, z), X, Z, half * 2, half * 2);

        void GuitarPrints()
        {
            float y = GuitarTop + .62f;
            Flat2("soundmouth", V(0, y, HoleZ), X, Z, 102.4f, 102.4f);
            for (int s = -1; s <= 1; s += 2) Flat2(s < 0 ? "eye_a" : "eye_b", V(63f * s, y + .1f, 852), X, Z, 72, 84);
            Flat2("floor", V(0, GuitarBack + .40f, 785), X, Z, 112, 161);
            Stuck("Guitar prints", O);
        }

        // ---------------------------------------------------------------- the kick drum bites from both sides, its shell is on fire
        void KickPrints(Quaternion q)
        {
            for (int e = -1; e <= 1; e += 2) { Vector3 at = q * Z * (17.86f * e), right = q * X * -e; Flat2("drum", at, right, q * Y, 54.4f, 54.4f); }
            Around("flames", q * Z * -15.8f, q, 27.62f, 26f, 3, .15f);
            Stuck("Kick prints", O, kick);
        }

        // ---------------------------------------------------------------- the choir: a face wrapped around an eight-sided pipe
        void Singer(int which, Vector3 centre, float r, float tall, Vector3 toward)
        {
            float a = Mathf.Atan2(toward.x, toward.z) * Mathf.Rad2Deg; const float half = 80;
            Stick("singer_" + which * 5 % 8, (u, v) =>
            {
                float b = a + (.5f - u) * 2 * half, side = Mathf.Repeat(b, 45) - 22.5f, d = r * Mathf.Cos(22.5f * Mathf.Deg2Rad) / Mathf.Cos(side * Mathf.Deg2Rad) + r * .02f + .14f;
                return centre + V(Mathf.Sin(b * Mathf.Deg2Rad) * d, (v - .5f) * tall, Mathf.Cos(b * Mathf.Deg2Rad) * d);
            }, 16);
        }

        // ---------------------------------------------------------------- a night at sea, painted under the piano's lid
        void LidPrint(List<Vector2> outline, Vector2 mid, Vector3 below)
        {
            Rect r = PrintAt["lid"]; Vector2 Uv(Vector2 p) => PrintUv(r, (330 - p.y) / 303, (700 - p.x) / 210);
            for (int i = 0; i < outline.Count; i++)
            {
                Vector2 a = Vector2.Lerp(outline[i], mid, .062f), b = Vector2.Lerp(outline[(i + 1) % outline.Count], mid, .062f);
                foreach (var p in new[] { mid, b, a }) { stuckTri.Add(stuckAt.Count); stuckAt.Add(Lid(p.x, p.y) + below); stuckUv.Add(Uv(p)); }
            }
            // Two eyes over the keyboard, and the keys are suddenly teeth. They stand as far apart as the racing line needs.
            for (int s = -1; s <= 1; s += 2)
            {
                float x = 0; for (float off = 44; off <= 92; off += 4) { x = 595 + off * s; if (ArenaMinTrackDistSq(V(x, -43, 329)) > 27 * 27) break; }
                Flat2(s > 0 ? "eye_a" : "eye_b", V(x, -43, 329), -X, Y, 28, 28);
            }
            Stuck("Piano lid painting", O);
        }

        // ---------------------------------------------------------------- the horn: lips at one end, fangs at the other, lunch in between
        void HornFangs(Vector3 centre, Quaternion q, float r)
        {
            const int n = 18;
            for (int k = 0; k < n; k++)
            {
                float a = 360f * (k + .5f) / n, wide = 2 * Mathf.PI * r / n * .43f, tall = 15f + 7f * ((k * 5) % 3) * .5f; Quaternion turn = q * Quaternion.AngleAxis(a, Z); Vector3 foot = centre + turn * Y * (r - 1.2f) - q * Z * 1.5f;
                B.Paper(foot, turn * Quaternion.Euler(0, 0, 180) * Quaternion.Euler(-9, 0, 0), new[] { new Vector2(-wide, 0), new Vector2(wide, 0), new Vector2(wide * .12f, tall) }, Paper, false, .75f, .35f);
            }
        }

        void HornPrints()
        {
            float front = HornIn - HornCupStart - 3.2f; Quaternion q = T.Frame(front);
            Flat2("lips", T.At(front), q * X, q * Y, 100, 100);
            string[] lunch = { "swallowed_fish", "swallowed_pilot", "swallowed_boot", "swallowed_guitar" }; float bay = (HornOut - HornIn - 12) / Mathf.RoundToInt((HornOut - HornIn) / 24f); int at = 0;
            for (float s = HornIn + 6 + bay * 1.5f; s < HornOut - 16; s += bay * 2, at++)
            {
                float side = at % 2 == 0 ? 90 : -90, mid = s, turn = side; const float r = 14.95f;
                Stick(lunch[at % 4], (u, v) =>
                {
                    float along = mid + (side > 0 ? .5f - u : u - .5f) * 19f, a = turn + (side > 0 ? .5f - v : v - .5f) * 68f;
                    return T.At(along) + T.Frame(along) * (Quaternion.AngleAxis(-a, Z) * Y) * r;
                }, 4, 6);
            }
            Stuck("Horn prints", O);
        }
    }
}
#endif
