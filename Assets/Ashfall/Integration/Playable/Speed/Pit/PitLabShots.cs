#if UNITY_6000_0_OR_NEWER && UNITY_EDITOR
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using System.Runtime.CompilerServices;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// How do things look in the air? From the side, flying to the right, the hand on the left (a small red ball), the wall on the right.
    ///   shots only=tuningfork,cleaver     one line each: 0.02, 0.06, 0.15 and 0.3 s after the throw, stuck in the wall, called back, nearly home
    ///   shots                             one picture of everything there is, 0.15 s on its way; the report names the squares line by line
    /// </summary>
    internal sealed partial class PitLab
    {
        IEnumerator Shots(Dictionary<string, string> o)
        {
            foreach (var type in typeof(PitShotKind).Assembly.GetTypes()) foreach (var f in type.GetFields(BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public)) if (f.FieldType == typeof(PitShotKind)) { RuntimeHelpers.RunClassConstructor(type.TypeHandle); break; }
            string only = Get(o, "only", null); var names = only == null ? null : new List<string>(only.Split(',')); var kinds = new List<PitShotKind>(); var props = new List<string>(); foreach (var k in PitShotKind.All) if (!string.IsNullOrEmpty(k.Prop) && (names == null || names.Contains(k.Id))) { kinds.Add(k); if (!props.Contains(k.Prop)) props.Add(k.Prop); }
            Yard("oddsock", string.Join(",", props)); yield return Open("yard", 1, false); var man = Man(0f, 1, null); man.Pilot.Pacifist = true; man.Pilot = null; man.Here = false; var hand = Run.OnFloor(PitStage.Home) + Vector3.up * 1.9f; var way = Vector3.right; float far = 0f;
            for (int i = 0; i < 16; i++) { var w = Quaternion.Euler(0f, i * 22.5f, 0f) * Vector3.forward; RaycastHit hit; if (Physics.Raycast(hand, w, out hit, 30f, Run.Floor.Mask) && hit.distance > 4f && (far == 0f || Mathf.Abs(hit.distance - 6f) < Mathf.Abs(far - 6f))) { far = hit.distance; way = w; } }
            var side = Vector3.Cross(way, Vector3.up); Say("   wall at " + F(far, "0.0") + " m, " + kinds.Count + " kinds");
            if (names != null)
            {
                var ball = GameObject.CreatePrimitive(PrimitiveType.Sphere); Destroy(ball.GetComponent<Collider>()); ball.transform.position = hand; ball.transform.localScale = Vector3.one * .09f; ball.GetComponent<Renderer>().material = new Material(Shader.Find("Universal Render Pipeline/Unlit")) { color = Color.red };
                int cols = 7, w = 520, h = 200; var sheet = new Texture2D(cols * w, kinds.Count * h, TextureFormat.RGB24, false); var mid = hand + way * far * .5f; float back = far * .5f / Mathf.Tan(Mathf.Atan(Mathf.Tan(15f * Mathf.Deg2Rad) * w / h)) * 1.18f;
                for (int r = 0; r < kinds.Count; r++)
                {
                    var s = Run.Shots.Throw(kinds[r], hand, way * 15f, man); int c = 0; float t = 0f; var marks = new[] { .02f, .06f, .15f, .3f }; string say = "";
                    System.Action<string> take = what => { Shoot(sheet, c * w, (kinds.Count - 1 - r) * h, w, h, mid + side * back, mid, 30f); if (s.Rig != null) say += "  " + what + " at " + Vector3.Dot(s.At - hand, way).ToString("0.00") + " grip " + Vector3.Dot(s.Rig.Root.position - hand, way).ToString("0.00") + " up " + (s.Rig.Root.rotation * Vector3.up is Vector3 u ? Vector3.Dot(u, way).ToString("0.00") : ""); c++; };
                    foreach (float m in marks) { while (t < m && !s.Gone) { Run.Shots.Step(Dt); t += Dt; } take(m.ToString("0.00")); }
                    while (!s.Stuck && !s.Gone && t < 4f) { Run.Shots.Step(Dt); t += Dt; } take(s.Stuck ? "stuck" : s.Gone ? "gone" : "flying"); if (s.Gone) { Say("   " + kinds[r].Id + say); Run.Shots.Clear(); continue; }
                    s.Recall(); for (int leg = 0; leg < 2; leg++) { for (int i = 0; i < 400 && Vector3.Distance(s.At, hand) > (leg == 0 ? far * .5f : .6f); i++) { s.Age = 0f; s.V = (hand - s.At).normalized * 14f; Run.Shots.Step(Dt); } take(leg == 0 ? "back" : "home"); }
                    { // and from the wall to a hand behind that wall: it must not get stuck on the way
                        Run.Shots.End(s, false); var other = Run.Shots.Throw(kinds[r], hand, way * 15f, man); for (int i = 0; i < 600 && !other.Stuck && !other.Gone; i++) Run.Shots.Step(Dt); var behind = hand + way * (far + 4f); RaycastHit between; bool walled = Physics.Linecast(hand, behind, out between, Run.Floor.Mask); float took = 0f; other.Recall();
                        while (took < 4f && !other.Gone && Vector3.Distance(other.At, behind) > .5f) { other.Age = 0f; other.V = (behind - other.At).normalized * 14f; Run.Shots.Step(Dt); took += Dt; } bool there = !other.Gone && Vector3.Distance(other.At, behind) <= .5f; say += "  round the corner (wall between " + walled + "): " + (there ? "home after " + F(took, "0.00") + " s" : "NOT HOME");
                    }
                    Say("   " + kinds[r].Id + say); Run.Shots.Clear(); yield return null;
                }
                Destroy(ball); Save(sheet, named + "shots.png"); yield break;
            }
            {
                int cols = 10, size = 220, rows = (kinds.Count + cols - 1) / cols; var sheet = new Texture2D(cols * size, rows * size, TextureFormat.RGB24, false); string line = ""; hand += Vector3.up * 1f;
                for (int i = 0; i < kinds.Count; i++)
                {
                    var k = kinds[i]; var s = Run.Shots.Fire(k, hand, way * Mathf.Max(1f, k.Speed), null); for (float t = 0f; t < .15f; t += Dt) Run.Shots.Step(Dt); float big = .5f; if (s.Rig != null) { var root = s.Rig.Root; big = Mathf.Max(.3f, s.Rig.Model.Size * k.Size); Shoot(sheet, i % cols * size, (rows - 1 - i / cols) * size, size, size, root.position + side * big * 2.4f, root.position, 34f); }
                    line += "  " + k.Id + (s.Rig == null ? " (no model)" : ""); if (i % cols == cols - 1 || i == kinds.Count - 1) { Say("   " + (i / cols + 1) + ":" + line); line = ""; } Run.Shots.Clear(); if (i % 8 == 0) yield return null;
                }
                Save(sheet, named + "shots-all.png");
            }
        }
    }
}
#endif
