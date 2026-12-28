#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    // Courses that come as data (track.json beside a forge map folder). The folder's still geometry, light and sky are the
    // map loader's business; here its moving chunks become hazards and scenery on the beat, its rings and gold are placed,
    // and its winds, magnets and moments run. SOUNDHOLE uses only the debris, the smash and the reset.
    internal sealed partial class SkyjackWorld
    {
        readonly List<HazardPart> movers = new List<HazardPart>();
        readonly List<(SkyjackFieldRow row, Transform shape)> fields = new List<(SkyjackFieldRow, Transform)>();
        readonly List<int> cueCycle = new List<int>();
        Transform gateArt, goldArt;
        Vector3 listener;
        internal event Action<SkyjackMoment> MomentPassed;

        static Vector3 V3(float[] a, Vector3 none) => a != null && a.Length == 3 ? new Vector3(a[0], a[1], a[2]) : none;
        static Color Hue(float[] a, Color none) => a != null && a.Length >= 3 ? new Color(a[0], a[1], a[2], 1) : none;

        void DataBuild()
        {
            mat.SetColor("_Mist", Hue(data.mist, new Color(.99f, .84f, .66f)));
            mat.SetColor("_Zenith", Hue(data.skyColour, new Color(.14f, .57f, .86f)));
            mat.SetVector("_Sun", V3(data.sun, new Vector3(.42f, .30f, 1)).normalized);
            mat.SetVector("_MistRange", new Vector4(data.mistNear, Mathf.Max(data.mistNear + 1, data.mistFar), 0, 0));
            gateArt = Take(data.gateChunks, "Gate art", O);
            goldArt = Take(data.goldChunks, "Gold art", O);
            if (gateArt != null) gateArt.gameObject.SetActive(false);
            if (goldArt != null) goldArt.gameObject.SetActive(false);
            if (data.golds != null) foreach (var g in data.golds) GoldAt(T.Wrap(g.s), T.Offset(g.s, g.lat, g.vert), false);
            HazardsBuild();
            if (data.movers != null) foreach (var row in data.movers) { var part = DataPart(row, 0, "Mover"); if (part != null) movers.Add(part); }
            if (data.fields != null) foreach (var row in data.fields) if (row != null && row.at != null && row.at.Length == 3) fields.Add((row, Take(row.chunks, row.name, V3(row.at, O)))); // built around its own middle (0.5.5: it used to lie at the middle of the map)
            for (int i = 0; i < gates.Length; i++) Gate(i);
            GuideBuild();
            pad = Runway();
            Glints();
            burst = Sparks();
        }

        // Lifts chunks out of the still geometry into one object that the race moves.
        Transform Take(int[] chunks, string name, Vector3 at)
        {
            if (chunks == null || chunks.Length == 0 || scene == null) return null;
            var go = new GameObject(name);
            go.transform.SetParent(root, false); go.transform.localPosition = at;
            foreach (int chunk in chunks)
            {
                var t = scene.TrackChunk(chunk);
                if (t == null) { Debug.LogWarning("TRACK " + Course.Id + ": " + name + " wants missing chunk " + chunk); continue; }
                t.SetParent(go.transform, false);
            }
            return go.transform;
        }

        // ---------------------------------------------------------------- moving parts
        HazardPart DataPart(SkyjackPartRow row, int site, string name)
        {
            if (row == null) return null;
            var shapes = new List<HazardShape>();
            if (row.shapes != null) foreach (var s in row.shapes)
            {
                Vector3 a = V3(s.a, O), b = V3(s.b, O);
                shapes.Add(s.kind == "box" ? HazardBox(a, b) : s.kind == "disc" ? new HazardShape { Kind = 2, R = s.r, H = s.h, Hub = s.hub, Gap = s.gap } : HazardCapsule(a, b, s.r));
            }
            float bound = 0;
            foreach (var sh in shapes) bound = Mathf.Max(bound, HazardExtent(sh));
            if (!Enum.TryParse(row.move, true, out HazardMove move)) { Debug.LogWarning("TRACK " + Course.Id + ": unknown move " + row.move); move = HazardMove.Hold; }
            Vector3 pivot = V3(row.pivot, O), axis = V3(row.axis, Z);
            var part = new HazardPart
            {
                Site = site, Pivot = pivot, Move = move, Phase = row.phase, Period = Mathf.Max(.25f, row.period), A0 = row.a0, A1 = row.a1, D0 = row.d0, D1 = row.d1,
                Axis = axis.sqrMagnitude > 1e-6f ? axis.normalized : Z, Slide = V3(row.slide, O), Wobble = X, Shapes = shapes.ToArray(), Bound = bound,
                Base = row.rot != null && row.rot.Length == 4 ? new Quaternion(row.rot[0], row.rot[1], row.rot[2], row.rot[3]) : Quaternion.identity,
            };
            if (row.window != null && row.window.Length == 2) { part.From = row.window[0]; part.To = Mathf.Max(row.window[1], .01f); }
            if (move == HazardMove.Path)
            {
                int n = row.path == null ? 0 : row.path.Length / 3;
                if (n < 3) { Debug.LogWarning("TRACK " + Course.Id + ": path needs three points"); return null; }
                part.Way = new Vector3[n]; part.WayS = new float[n + 1];
                for (int i = 0; i < n; i++) part.Way[i] = new Vector3(row.path[i * 3], row.path[i * 3 + 1], row.path[i * 3 + 2]);
                for (int i = 0; i < n; i++) part.WayS[i + 1] = part.WayS[i] + (part.Way[(i + 1) % n] - part.Way[i]).magnitude;
            }
            part.Shape = Take(row.chunks, name, pivot);
            if (part.Shape == null) { part.Shape = new GameObject(name).transform; part.Shape.SetParent(root, false); }
            return part;
        }

        void DataHazards()
        {
            Hazards.Clear(); hazardParts.Clear(); hazardSites.Clear(); HazardShots.Clear(); cueCycle.Clear();
            if (data.hazards != null) foreach (var row in data.hazards)
            {
                if (row == null || row.parts == null) continue;
                int index = Hazards.Count;
                float s = T.Wrap(row.s);
                var site = new HazardSite { Centre = T.At(s), First = hazardParts.Count, Sound = string.IsNullOrEmpty(row.sound) ? "hz_reel" : row.sound, Period = 4 };
                foreach (var p in row.parts) { var part = DataPart(p, index, row.name); if (part != null) { hazardParts.Add(part); site.Period = part.Period; } }
                site.Count = hazardParts.Count - site.First;
                for (int i = site.First; i < hazardParts.Count; i++)
                {
                    var part = hazardParts[i];
                    if (part.Shapes.Length == 0) continue;
                    // A train on a loop only matters where it crosses the course.
                    if (part.Move == HazardMove.Path) { site.Bound = Mathf.Max(site.Bound, row.reach + 30); continue; }
                    site.Bound = Mathf.Max(site.Bound, (part.Pivot - site.Centre).magnitude + part.Bound + Mathf.Max(Mathf.Abs(part.D0), Mathf.Abs(part.D1)) * part.Slide.magnitude);
                }
                hazardSites.Add(site); cueCycle.Add(int.MinValue);
                var h = new Hazard { S = s, Reach = Mathf.Max(1, row.reach), Name = row.name };
                Hazards.Add(h); HazardShots.Add(h);
            }
            HazardsPose(0, false);
        }

        // Does this part exist at world time t? (Lightning, a gate that is only there on the beat.)
        bool HazardExists(HazardPart p, float t)
        {
            if (p.To <= 0) return true;
            float x = Mathf.Repeat(HazardBeats(t) + p.Phase, p.Period);
            return p.From <= p.To ? x >= p.From && x < p.To : x >= p.From || x < p.To;
        }

        static void WayPose(HazardPart p, float beat, out Vector3 pos, out Quaternion rot)
        {
            float total = p.WayS[p.Way.Length], d = Mathf.Repeat(beat * p.D1, total);
            pos = WayAt(p, d);
            Vector3 f = WayAt(p, Mathf.Repeat(d + .8f, total)) - WayAt(p, Mathf.Repeat(d - .8f, total));
            if (p.D1 < 0) f = -f;
            rot = (f.sqrMagnitude > 1e-6f ? Quaternion.LookRotation(f, Mathf.Abs(f.normalized.y) > .98f ? Z : Y) : Quaternion.identity) * p.Base;
        }
        static Vector3 WayAt(HazardPart p, float d)
        {
            int lo = 0, hi = p.Way.Length;
            while (hi - lo > 1) { int mid = (lo + hi) / 2; if (p.WayS[mid] <= d) lo = mid; else hi = mid; }
            float span = p.WayS[lo + 1] - p.WayS[lo];
            return Vector3.Lerp(p.Way[lo], p.Way[(lo + 1) % p.Way.Length], span > 1e-5f ? (d - p.WayS[lo]) / span : 0);
        }

        // ---------------------------------------------------------------- every frame
        void DataAnimate(float dt, Vector3 eye, float progress, bool racing)
        {
            listener = eye;
            foreach (var part in movers)
            {
                if (part.To > 0) { bool on = HazardExists(part, clock); if (on == part.Hidden) { part.Hidden = !on; part.Shape.gameObject.SetActive(on); } if (!on) continue; }
                HazardPose(part, clock, out Vector3 pos, out Quaternion rot);
                part.Shape.localPosition = pos; part.Shape.localRotation = rot;
            }
            foreach (var (row, shape) in fields)
            {
                bool on = FieldOn(row, clock);
                if (shape != null && shape.gameObject.activeSelf != on) shape.gameObject.SetActive(on);
            }
            // Each site may announce itself once a cycle (a train horn, thunder before the strike).
            for (int i = 0; i < hazardSites.Count && data.hazards != null && i < data.hazards.Length; i++)
            {
                var row = data.hazards[i];
                if (string.IsNullOrEmpty(row.cue)) continue;
                int cycle = Mathf.FloorToInt((HazardBeats(clock) + (row.parts.Length > 0 ? row.parts[0].phase : 0) - row.cueBeat) / hazardSites[i].Period);
                if (cueCycle[i] == cycle) continue;
                bool first = cueCycle[i] == int.MinValue;
                cueCycle[i] = cycle;
                float far = (hazardSites[i].Centre - eye).magnitude;
                if (!first && far < 260) SpeedModifierBus.RaiseSfx(row.cue, root.position + hazardSites[i].Centre, Mathf.Lerp(.9f, .25f, far / 260));
            }
            if (!racing || float.IsNaN(progress)) { lastS = float.NaN; return; }
            float w = T.Wrap(progress), lw = float.IsNaN(lastS) ? w : T.Wrap(lastS);
            lastS = progress;
            if (data.moments != null) foreach (var m in data.moments)
                if (m != null && Crossed(T.Wrap(m.s), lw, w))
                {
                    if (!string.IsNullOrEmpty(m.sound)) SpeedModifierBus.RaiseSfx(m.sound, root.position + (m.at != null && m.at.Length == 3 ? V3(m.at, O) : eye), m.volume);
                    MomentPassed?.Invoke(m);
                }
        }

        bool FieldOn(SkyjackFieldRow row, float t) => row.on >= row.period || Mathf.Repeat(HazardBeats(t) + row.phase, Mathf.Max(.25f, row.period)) < row.on;

        // Wind and magnets: the acceleration (m/s2) on a flyer at p now, and the strongest one's name.
        internal Vector3 FieldAt(Vector3 p, out string name)
        {
            name = null;
            Vector3 sum = O; float strongest = 0;
            foreach (var (row, _) in fields)
            {
                Vector3 at = V3(row.at, O), d = at - p;
                float far = d.magnitude;
                if (far >= row.radius || !FieldOn(row, clock)) continue;
                float fade = Mathf.Clamp01((row.radius - far) / (row.radius * .35f));
                Vector3 a = (V3(row.push, O) + (far > 1 ? d / far * row.pull : O)) * fade;
                sum += a;
                if (a.sqrMagnitude > strongest) { strongest = a.sqrMagnitude; name = row.name; }
            }
            return sum;
        }

        // ---------------------------------------------------------------- soft walls
        SkyjackWallRow WallRow(float s)
        {
            if (data == null || data.walls == null) return null;
            s = T.Wrap(s);
            foreach (var row in data.walls) if (row != null && (row.from <= row.to ? s >= row.from && s <= row.to : s >= row.from || s <= row.to)) return row;
            return null;
        }

        // How far a flyer at p (s = its place on the line) is through a wall or the ground, and the way back inside.
        internal Vector3 WallPush(Vector3 p, float s, float margin, out float depth)
        {
            depth = 0;
            if (data == null) return O;
            Vector3 push = O;
            if (p.y < data.groundY + margin) { depth = data.groundY + margin - p.y; push = Y; }
            var row = WallRow(s);
            if (row == null) return push;
            Vector3 right = T.Right(s), up = T.Up(s), d = p - T.At(s);
            float lat = Vector3.Dot(d, right), vert = Vector3.Dot(d, up);
            if (row.r > 0)
            {
                float rho = Mathf.Sqrt(lat * lat + vert * vert), over = rho - (row.r - margin);
                if (over > depth && rho > .01f) { depth = over; push = -(right * lat + up * vert) / rho; }
                return push;
            }
            if (lat - (row.x1 - margin) > depth) { depth = lat - (row.x1 - margin); push = -right; }
            if (row.x0 + margin - lat > depth) { depth = row.x0 + margin - lat; push = right; }
            if (vert - (row.y1 - margin) > depth) { depth = vert - (row.y1 - margin); push = -up; }
            if (row.y0 + margin - vert > depth) { depth = row.y0 + margin - vert; push = up; }
            return push;
        }

        // The same walls for a rival's place beside the line.
        internal Vector2 InsideWalls(float s, Vector2 lane, float margin)
        {
            var row = WallRow(s);
            if (row == null) return lane;
            if (row.r > 0) return Vector2.ClampMagnitude(lane, Mathf.Max(1, row.r - margin));
            return new Vector2(Mathf.Clamp(lane.x, Mathf.Min(0, row.x0 + margin), Mathf.Max(0, row.x1 - margin)), Mathf.Clamp(lane.y, Mathf.Min(0, row.y0 + margin), Mathf.Max(0, row.y1 - margin)));
        }

        // ---------------------------------------------------------------- rings
        bool DataGate(int i, float s, float r)
        {
            if (data == null) return false;
            Transform t;
            if (gateArt != null)
            {
                t = UnityEngine.Object.Instantiate(gateArt.gameObject, root, false).transform;
                t.name = "Gate " + (i + 1); t.localScale = Vector3.one * (r / 15); t.gameObject.SetActive(true);
            }
            else
            {
                PlainRing(r, SkyjackTrackData.Colour(data.gateColour, 0x16f8ff), SkyjackTrackData.Colour(data.gateDark, 0x142c44), i == 0);
                t = B.Bake("Gate " + (i + 1), O);
            }
            t.localPosition = T.At(s); t.localRotation = T.Frame(s);
            gates[i] = t;
            return true;
        }

        Transform DataGold(Vector3 centre)
        {
            if (data == null) return null;
            if (goldArt == null) { PlainRing(7.2f, SkyjackTrackData.Colour(data.goldColour, Gold), 0x5a3a08, false); return B.Bake("Gold ring", centre); }
            var t = UnityEngine.Object.Instantiate(goldArt.gameObject, root, false).transform;
            t.name = "Gold ring"; t.localPosition = centre; t.gameObject.SetActive(true);
            return t;
        }

        // Three nested bands: a dark carrier, a bright inner tube and eight clamps. Lap line: checkers.
        void PlainRing(float r, int bright, int dark, bool lap)
        {
            const int sides = 48;
            for (int i = 0; i < sides; i++)
            {
                Quaternion q = Quaternion.AngleAxis(360f * i / sides, Z);
                float arc = 2 * r * Mathf.Tan(Mathf.PI / sides) * 1.04f;
                B.Box(q * Y * (r + .62f), V(arc * 1.05f, .5f, .8f), lap && i % 2 == 0 ? White : dark, q);
                B.Box(q * Y * (r + .2f), V(arc, .2f, .3f), bright, q);
                if (i % 6 == 0) B.Box(q * Y * (r + .8f), V(.9f, 1.3f, 1.2f), lap ? Gold : bright, q);
            }
        }

        // ---------------------------------------------------------------- WARP smashes, debris, reset
        const int DebrisCount = 14; const float BrokenSeconds = 16;
        readonly Transform[] debris = new Transform[DebrisCount]; readonly Vector3[] debrisV = new Vector3[DebrisCount], debrisSpin = new Vector3[DebrisCount];
        float debrisLife;

        void HazardShow(int index, bool on)
        {
            var site = hazardSites[index];
            for (int i = site.First; i < site.First + site.Count; i++) { hazardParts[i].Hidden = !on; hazardParts[i].Shape.gameObject.SetActive(on); }
        }

        // WARP goes through anything: the obstacle bursts and stays gone for a while (on this headset).
        internal void HazardSmash(int index, Vector3 at, Vector3 velocity)
        {
            if (index < 0 || index >= hazardSites.Count) return;
            var s = hazardSites[index];
            if (s.Broken > 0) return;
            s.Broken = BrokenSeconds; hazardSites[index] = s;
            HazardShow(index, false);
            Debris(at, velocity);
        }

        internal void Debris(Vector3 at, Vector3 velocity)
        {
            if (debris[0] == null)
                for (int i = 0; i < DebrisCount; i++)
                {
                    int c = i % 4 == 0 ? HazardWhite : i % 4 == 1 ? HazardRed : data != null ? SkyjackTrackData.Colour(i % 4 == 2 ? data.gateColour : data.gateDark, Hull) : i % 4 == 2 ? Hull : Gold;
                    B.Carve = 0;
                    B.Box(O, V(.5f + .22f * (i % 5), .16f + .1f * (i % 3), .9f + .3f * (i % 4)), c, 31 * i);
                    B.Box(V(.3f, .2f, 0), V(.3f, .5f, .3f), c, 77 * i);
                    debris[i] = B.Bake("Debris", O);
                }
            for (int i = 0; i < DebrisCount; i++)
            {
                Vector3 side = UnityEngine.Random.onUnitSphere;
                debris[i].gameObject.SetActive(true);
                debris[i].localPosition = at + velocity * .12f + side * 1.6f;
                debris[i].localRotation = UnityEngine.Random.rotation;
                debrisV[i] = velocity * UnityEngine.Random.Range(.75f, 1.25f) + side * UnityEngine.Random.Range(8f, 22f);
                debrisSpin[i] = UnityEngine.Random.onUnitSphere * UnityEngine.Random.Range(200f, 700f);
            }
            debrisLife = 1.5f;
        }

        void DebrisStep(float dt)
        {
            if (debrisLife <= 0) return;
            debrisLife -= dt;
            for (int i = 0; i < DebrisCount; i++)
            {
                if (debrisLife <= 0) { debris[i].gameObject.SetActive(false); continue; }
                debrisV[i] += Vector3.down * (14 * dt);
                debris[i].localPosition += debrisV[i] * dt;
                debris[i].localRotation *= Quaternion.Euler(debrisSpin[i] * dt);
                debris[i].localScale = Vector3.one * Mathf.Clamp01(debrisLife * 1.6f);
            }
        }

        // The same world, ready for another race: AGAIN does not rebuild anything.
        internal void Restart()
        {
            clock = 0; beatClock = 0; beatStep = -1; lastExternalBeat = int.MinValue; hatTarget = 1; HatOpen = 1; kickPulse = 0;
            lastS = float.NaN; lastFret = lastKey = lastPipe = hornStep = -1; flash = 1; debrisLife = 0; lastEye = O;
            MomentPassed = null;
            if (burst != null) burst.gameObject.SetActive(false);
            foreach (var d in debris) if (d != null) d.gameObject.SetActive(false);
            foreach (var g in Golds) g.Shape.gameObject.SetActive(true);
            for (int i = 0; i < hazardSites.Count; i++) { var s = hazardSites[i]; s.Wobble = 0; if (s.Broken > 0) { s.Broken = 0; HazardShow(i, true); } hazardSites[i] = s; }
            for (int i = 0; i < cueCycle.Count; i++) cueCycle[i] = int.MinValue;
        }
        internal void SetClock(float seconds) { clock = seconds; }
        internal float BarSeconds => 8 * StepSeconds;
        internal float BeatSeconds => 2 * StepSeconds;
    }
}
#endif
