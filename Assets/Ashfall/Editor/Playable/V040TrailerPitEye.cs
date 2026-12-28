#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    // THE PIT's camera: your own eyes, beside you, close to a foe, between you and it, or on a path through the room.
    public static partial class V030Trailer
    {
        static Vector3 pitFocus, pitLook, aside; static float pitYaw; static object pitFoe; static Vector3 pitFoeAt; static float pitFoeTall; static float pitShakeAt; static int pitMask;

        static void PitEyeBegins()
        {
            if (eye == null) { eye = new GameObject("Trailer camera").AddComponent<Camera>(); eye.enabled = false; }
            eye.CopyFrom(loop.Rig.Head); eye.enabled = false; eye.targetTexture = null; eye.stereoTargetEye = StereoTargetEyeMask.None; eye.rect = new Rect(0, 0, 1, 1); eye.aspect = (float)Width / Height; eye.nearClipPlane = .05f; eye.allowMSAA = true; eye.fieldOfView = pit.fov;
            if (pit.cam != "fp") eye.cullingMask |= 1 << 29; eyeSet = false; pitFoe = null; pitMask = (int)Get(Get(stageRun, "Floor"), "Mask");
        }

        static void PitEye(float dt)
        {
            float u = rolling && pit.seconds > 0f ? Ease(clock / (pit.seconds * pit.slow)) : 0f, keep = eyeSet ? Mathf.Exp(-pit.follow * dt) : 0f, keepTurn = eyeSet ? Mathf.Exp(-pit.turn * dt) : 0f; eye.fieldOfView = pit.fovTo > 0f ? Mathf.Lerp(pit.fov, pit.fovTo, u) : pit.fov;
            var head = loop.Rig.Head.transform; Vector3 at; Quaternion turn;
            if (pit.cam == "fp") { turn = Quaternion.Slerp(head.rotation, eyeTurn, eyeSet ? Mathf.Exp(-pit.follow * 1.6f * dt) : 0f); at = head.position + Vector3.down * LowNow + turn * (pit.eye.Length >= 3 ? Along(pit.eye, u) : Vector3.zero); }
            else if (pit.cam == "room")
            {
                at = PitHome + Along(pit.eye, u); Vector3 goal; if (pit.track == "" || !PitAim(pit.track, out goal)) goal = pit.to.Length >= 3 ? PitHome + Along(pit.to, u) : at + Vector3.forward; else goal += Vector3.up * pit.tilt;
                pitLook = Vector3.Lerp(goal, pitLook, pit.track == "" ? 0f : keep); turn = Quaternion.LookRotation(pitLook - at, Vector3.up);
            }
            else
            {
                Vector3 focus, way; float size = 1f; var foe = PitSticky(); var me = head.position;
                if (pit.cam == "foe" && pitFoeTall > 0f) { focus = pitFoeAt; way = PitFlat(me - focus); size = pit.size ? pitFoeTall : 1f; if (pit.who.EndsWith("!") && foe != null) way = Quaternion.Euler(0, (float)Get(foe, "Yaw"), 0) * Vector3.forward; }
                else if (pit.cam == "duel" && pitFoeTall > 0f) { var there = pitFoeAt + Vector3.up * Mathf.Min(1.5f, pitFoeTall * .55f); focus = (me + Vector3.down * .35f + there) * .5f; way = PitFlat(pitFoeAt - me); size = pit.size ? Mathf.Clamp(PitFlat(pitFoeAt - me).magnitude, 1.4f, 5f) : 1f; }
                else { focus = PitFeet; way = pitFoeTall > 0f && pit.who != "" ? PitFlat(pitFoeAt - me) : PitFlat(head.forward); }
                if (rolling && pitFoe == null && pitFoeTall > 0f && (pit.cam == "duel" || pit.cam == "foe")) { focus = pitFocus; way = Vector3.zero; } /* it is over: the camera holds */ pitFocus = Vector3.Lerp(focus, pitFocus, keep); if (way.sqrMagnitude > .01f) { float y = Mathf.Atan2(way.x, way.z) * Mathf.Rad2Deg; pitYaw = Mathf.LerpAngle(y, pitYaw, keepTurn); }
                var frameOf = Quaternion.Euler(0, pitYaw, 0); at = pitFocus + frameOf * (Along(pit.eye, u) * size); Vector3 goal = pitFocus + frameOf * ((pit.to.Length >= 3 ? Along(pit.to, u) : pit.cam == "foe" ? new Vector3(0, .6f, 0) : pit.cam == "duel" ? Vector3.zero : new Vector3(0, 1.4f, 1f)) * size), aimed;
                if (pit.track != "" && PitAim(pit.track, out aimed)) goal = aimed + Vector3.up * pit.tilt; pitLook = Vector3.Lerp(goal, pitLook, eyeSet && pit.track != "" ? keep : 0f);
                RaycastHit hit; if (pit.solid && Physics.Linecast(goal, at, out hit, pitMask, QueryTriggerInteraction.Ignore)) at = hit.point + (goal - at).normalized * .22f; turn = Quaternion.LookRotation(pitLook - at, Vector3.up);
            }
            eyeTurn = turn; eyeSet = true; float s = pit.shake + (pit.cam == "fp" ? 0f : Mathf.Clamp01((float)Get(stageRun, "Rattle")) * 1.6f); pitShakeAt += dt * (5f + 9f * Mathf.Clamp01(s - pit.shake));
            if (s > 0f) { float t = pitShakeAt; turn *= Quaternion.Euler((Mathf.PerlinNoise(t, 5f) - .5f) * 1.6f * s, (Mathf.PerlinNoise(t, 9f) - .5f) * 1.6f * s, (Mathf.PerlinNoise(t, 3f) - .5f) * s); if (pit.cam != "fp") at += turn * new Vector3(Mathf.PerlinNoise(t, 1f) - .5f, Mathf.PerlinNoise(t, 7f) - .5f, 0f) * s * .05f; }
            eye.transform.SetPositionAndRotation(at, turn * Quaternion.Euler(0f, 0f, pit.roll));
        }

        static Vector3 PitFlat(Vector3 v) { v.y = 0f; return v; }
        static Vector3 PitHome { get { return new Vector3(0, 600, 0); } }
        static Vector3 PitFeet { get { return (Vector3)Get(you, "Feet"); } }
        static IList PitFoes { get { return (IList)Get(stageRun, "Foes"); } }
        static bool PitDead(object foe) { return (bool)Get(foe, "Dead"); }

        /// <summary>"klepto": the nearest of them; "" or "*": the nearest foe. A "!" at the end only belongs to the camera.</summary>
        static object PitNearest(string kind)
        {
            kind = kind.TrimEnd('!'); object best = null; float least = float.PositiveInfinity; var me = PitFeet; foreach (object f in PitFoes) { if (PitDead(f) || kind != "" && kind != "*" && (string)Get(f, "Kind") != kind) continue; float d = ((Vector3)Get(f, "Pos") - me).sqrMagnitude; if (d < least) { least = d; best = f; } } return best;
        }
        /// <summary>The camera stays with one foe until it is gone, and where it was after that.</summary>
        static object PitSticky()
        {
            if (pitFoe != null && !PitFoes.Contains(pitFoe)) pitFoe = null; if (pitFoe == null && !(rolling && pitFoeTall > 0f)) { pitFoe = PitNearest(pit.who); if (pitFoe == null && !eyeSet) pitFoeTall = 0f; }
            if (pitFoe != null) { pitFoeAt = (Vector3)Get(pitFoe, "Pos"); pitFoeTall = (float)Get(pitFoe, "Tall"); } return pitFoe;
        }
        /// <summary>A name to look at: me, mid (between you and the foe), a foe's kind, kind/point (klepto/mouth), friend1, or a place as in PitPlace.</summary>
        static bool PitAim(string what, out Vector3 at)
        {
            at = Vector3.zero; if (what == "me") { at = loop.Rig.Head.transform.position + Vector3.down * .3f; return true; }
            if (what.StartsWith("friend", StringComparison.Ordinal) && what.Length > 6 && char.IsDigit(what[6])) { int n = what[6] - '0', plus = what.IndexOf('+'); if (n >= friends.Count) return false; var f = friends[n]; if (f.Avatar == null) return false; at = f.Avatar.Head.position + (plus > 0 ? Triple(what.Substring(plus + 1)) : Vector3.zero); return true; }
            if (what == "five") { at = fiveAt; return true; }
            if (what == "mid") { var f = PitSticky(); at = loop.Rig.Head.transform.position + Vector3.down * .3f; if (pitFoeTall > 0f) at = (at + pitFoeAt + Vector3.up * pitFoeTall * .55f) * .5f; return true; }
            int cut = what.IndexOf('/'); string kind = cut < 0 ? what : what.Substring(0, cut); object foe = pitFoe != null && (kind == "*" || (string)Get(pitFoe, "Kind") == kind) ? pitFoe : PitNearest(kind); if (foe != null) { at = (Vector3)Get(foe, "Middle"); if (cut > 0) at = (Vector3)Call(Get(foe, "Rig"), "Point", what.Substring(cut + 1)); pitAimed = at; return true; }
            if (kind == "*" || PitFoeKinds.Contains(kind)) { at = pitAimed; return pitAimed != Vector3.zero; } float yaw; at = Spot(what, out yaw); return true;
        }
        static Vector3 pitAimed; static HashSet<string> PitFoeKinds { get { var set = new HashSet<string>(); foreach (object k in ((IDictionary)Get(stageRun, "FoeModels")).Keys) set.Add((string)k); return set; } }

        /// <summary>"x,y,z" on the floor plan; "~right,up,ahead" from where you stand; a mark of this room ("foe1") or of another ("03/foe1"), with "+x,y,z" behind it if wanted.</summary>
        static Vector3 Spot(string where, out float yaw)
        {
            yaw = 180f; if (where[0] == '~') { var d = Triple(where.Substring(1)); var f = PitFlat(loop.Rig.Head.transform.forward).normalized; yaw = Mathf.Atan2(-f.x, -f.z) * Mathf.Rad2Deg; return PitFeet + Quaternion.LookRotation(f) * d; }
            if (where[0] == '-' || char.IsDigit(where[0]) && where.IndexOf(',') > 0 && where.IndexOf('/') < 0) return PitHome + Triple(where);
            Vector3 more = Vector3.zero; int plus = where.IndexOf('+'); if (plus > 0) { more = Triple(where.Substring(plus + 1)); where = where.Substring(0, plus); }
            var floor = Get(stageRun, "Floor"); int room = (int)Get(Get(stageRun, "Script"), "RoomNow"), cut = where.IndexOf('/'); if (cut > 0) { room = (int)Get(Call(floor, "Find", where.Substring(0, cut)), "Index"); where = where.Substring(cut + 1); }
            var marks = (Dictionary<string, Vector4>)Get(((IList)Get(floor, "Rooms"))[room], "Marks"); Vector4 m; if (!marks.TryGetValue(where, out m)) { Note(shot.id + ": no mark " + where + " in room " + room); return PitFeet; } yaw = m.w; return new Vector3(m.x, m.y, m.z) + more;
        }
        static Vector3 Triple(string s) { var p = s.Split(','); return new Vector3(float.Parse(p[0], C), float.Parse(p[1], C), float.Parse(p[2], C)); }
    }
}
#endif
