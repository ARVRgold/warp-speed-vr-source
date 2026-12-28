#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Networking;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.World;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// What one sees is what one hits (0.5.5; "it's weird to have invisible walls there", Dec 27). Two things made shots stop in the air:
    /// boxes that a round or open thing fills badly (Floors/slug/shots.bytes, made by tools/speed-pit/shotwalls.py, has the triangles one really sees there),
    /// and solids of rooms that are not drawn at all from where one stands. Only shots care; feet, foes and hooks keep the boxes.
    /// And what lies behind an open door is there before one steps through it (Beyond).
    /// </summary>
    internal sealed partial class PitFloor
    {
        /// <summary>level, room one stands in, "door" (only while the way there is open) or "always", what else is drawn then.</summary>
        static readonly string[] Beyond =
        {
            "block-party 06 07 s07f", "block-party 07 08 s08a s08b s08c s08d1", "block-party 08 always 07 s07f", "block-party 09 always s08a s08b s08c s08d2",
            "home-sweet-home 02 03 s03d1 s03a s03b", "home-sweet-home 04 always s03d2", "home-sweet-home 09 10 s10g1 s10l1 s10l2 s10l3 s10l4 s10l5 s10l6 s10l7 s10l8",
            "dead-on-tour 09 10 t1 t2 t3 t4 st",
        };
        int[][] always, through; int[] way;
        void ReadBeyond()
        {
            always = new int[Rooms.Count][]; through = new int[Rooms.Count][]; way = new int[Rooms.Count]; foreach (string line in Beyond)
            {
                var w = line.Split(' '); int at; if (w[0] != Slug || !roomAt.TryGetValue(w[1], out at)) continue; var list = new List<int>(); for (int i = 3; i < w.Length; i++) { int r; if (roomAt.TryGetValue(w[i], out r)) list.Add(r); else Debug.LogWarning("PIT " + Slug + " has no room " + w[i]); }
                if (w[2] == "always") always[at] = list.ToArray(); else { through[at] = list.ToArray(); roomAt.TryGetValue(w[2], out way[at]); }
            }
        }
        void SeeBeyond(int at, int state, bool[] on) { if (always == null) ReadBeyond(); if (always[at] != null) foreach (int r in always[at]) on[r] = true; if (through[at] != null && Linked(at, way[at], state)) foreach (int r in through[at]) on[r] = true; }

        // ---- solids that let shots pass

        /// <summary>The same solid for shots: who owns it, whether its picture is finer than its box.</summary>
        sealed class Solid { public BoxCollider Box; public int[] Rooms; public bool Loose; public GameObject Fine; }
        readonly List<Solid> solids = new List<Solid>(); internal int FineTriangles;
        IEnumerator ReadShots()
        {
            var boxes = Scene.SolidBoxes; if (boxes == null) yield break; byte[] raw = null;
            using (var request = ContentRequest.Get(PitFiles.Url("Floors/" + Slug + "/shots.bytes"))) { request.timeout = 15; yield return request.SendWebRequest(); if (request.result == UnityWebRequest.Result.Success) raw = request.downloadHandler.data; }
            foreach (var b in boxes)
            {
                if (b == null || b.gameObject.layer != 0) { solids.Add(new Solid()); continue; } var q = b.bounds; q.Expand(.5f); var own = new List<int>();
                for (int i = 0; i < Rooms.Count; i++) { bool on = false; foreach (var r in Rooms[i].Boxes) on |= r.size.y > .5f && r.Intersects(q); if (on) own.Add(i); } solids.Add(new Solid { Box = b, Rooms = own.ToArray() });
            }
            if (raw == null || raw.Length < 8 || BitConverter.ToUInt32(raw, 0) != 0x544F4853) { Debug.LogWarning("PIT " + Slug + ": no shots.bytes, shots stop at the boxes"); yield break; }
            int count = BitConverter.ToInt32(raw, 4), at = 8; float started = Time.realtimeSinceStartup;
            for (int k = 0; k < count; k++)
            {
                if (at + 12 > raw.Length) { Debug.LogWarning("PIT " + Slug + ": shots.bytes ends too early"); yield break; } int box = BitConverter.ToInt32(raw, at), nv = BitConverter.ToInt32(raw, at + 4), ni = BitConverter.ToInt32(raw, at + 8); at += 12; if (box < 0 || box >= solids.Count || nv < 3 || nv > 65535 || ni < 3 || ni % 3 != 0 || at + nv * 12L + ni * 2L > raw.Length) { Debug.LogWarning("PIT " + Slug + ": shots.bytes does not fit this level"); yield break; }
                var v = new Vector3[nv]; for (int i = 0; i < nv; i++) v[i] = new Vector3(BitConverter.ToSingle(raw, at + i * 12), BitConverter.ToSingle(raw, at + i * 12 + 4), BitConverter.ToSingle(raw, at + i * 12 + 8)); at += nv * 12; var t = new int[ni]; for (int i = 0; i < ni; i++) t[i] = BitConverter.ToUInt16(raw, at + i * 2); at += ni * 2; var s = solids[box]; if (s.Box == null) continue;
                var mesh = new Mesh { name = "Pit shots " + box }; mesh.vertices = v; mesh.triangles = t; mesh.RecalculateBounds(); s.Fine = Scene.FineSolid(s.Box, mesh); s.Loose = true; FineTriangles += ni / 3; if (Time.realtimeSinceStartup - started > .006f) { yield return null; started = Time.realtimeSinceStartup; }
            }
            shotFor = null;
        }
        bool[] shotFor;
        /// <summary>Solids of rooms that are not drawn let this player's shots pass; so do boxes with a finer picture.</summary>
        void ShotsSee(bool[] on)
        {
            shotFor = on; if (solids.Count == 0) return; var air = R23ImpactMarkSurface.Air; air.Clear(); foreach (var s in solids) { if (s.Box == null) continue; bool there = s.Rooms.Length == 0 || gone.Contains(s.Box); if (gone.Contains(s.Box)) there = false; else foreach (int r in s.Rooms) if (on[r]) { there = true; break; } if (s.Loose || !there) air.Add(s.Box); if (s.Fine != null && s.Fine.activeSelf != there) s.Fine.SetActive(there); }
        }
        readonly HashSet<Collider> gone = new HashSet<Collider>();
        /// <summary>The picture of this solid has moved away for the moment (Moved): no hook holds there either.</summary>
        internal bool Left(Collider c) { return gone.Contains(c); }
        /// <summary>The picture of these solids has moved away (the landing a lift has left): shots pass until it is back. Names as in map.json, near a place.</summary>
        internal void Moved(string name, Vector3 at, float far, bool away) { bool any = false; foreach (var s in solids) if (s.Box != null && s.Box.name == name && (s.Box.bounds.center - at).sqrMagnitude < far * far) any |= away ? gone.Add(s.Box) : gone.Remove(s.Box); if (any && shotFor != null) ShotsSee(shotFor); }
        /// <summary>What a thrown or shot thing hits between two points: the picture, not the box around it.</summary>
        internal bool Strikes(Vector3 a, Vector3 b, out RaycastHit hit)
        {
            hit = default; var d = b - a; float len = d.magnitude; if (len < 1e-5f) return false; int n = Physics.RaycastNonAlloc(a, d / len, strike, len, Mask | 1 << R23PlayableMap.BallisticOnlyLayer, QueryTriggerInteraction.Ignore); float best = float.PositiveInfinity; var air = R23ImpactMarkSurface.Air;
            for (int i = 0; i < n; i++) if (strike[i].distance < best && !air.Contains(strike[i].collider)) { best = strike[i].distance; hit = strike[i]; } return best < float.PositiveInfinity;
        }
        static readonly RaycastHit[] strike = new RaycastHit[24];
        void ForgetSolids() { solids.Clear(); gone.Clear(); R23ImpactMarkSurface.Air.Clear(); }

        // ---- doors that ride with a landing

        /// <summary>The door goes with the house it belongs to (a lift leaves, the house stays behind). Only the picture: whoever gets there finds the door where it always was.</summary>
        internal void Shift(Door d, Vector3 by) { if (d == null || d.Rig == null || d.Shift == by) return; d.Shift = by; d.Rig.Root.position = d.At + by; bool hide = by.sqrMagnitude > 60f * 60f; if (d.Rig.Renderer.forceRenderingOff != hide) d.Rig.Renderer.forceRenderingOff = hide; }
    }
}
#endif
