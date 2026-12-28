#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using UnityEngine;
using Ashfall.Integration.Playable.Input;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>0.4.1, editor only: the things of THE PIT in two hands that move as a person's would, without a headset. Pictures from the eye and from the side, and checks of what the hands do. Started by V041WeaponLook, job "hands".</summary>
    internal static class V041HandsLook
    {
        static PitStage stage; static PitSelf me; static PitTool tool; static Camera eye; static Transform[] fists; static List<Texture2D> tiles; const float Dt = 1f / 72f; static readonly Vector3 Head = new Vector3(0, 1.62f, 0); const int W = 900;
        static PitRun Run { get { return stage.Run; } }
        internal static IEnumerator Go(Camera camera, string output, Action<bool, string> need)
        {
            eye = camera; Floors.Yard.OnFloor = ""; Floors.Yard.Room = null; Floors.Yard.Endless = false; Floors.Yard.Kit = new string[0]; Floors.Yard.Who = new[] { "oddsock" }; Floors.Yard.With = new[] { "shirt", "record" };
            stage = PitStage.Create(null, null); stage.StartCoroutine(stage.Prepare(new PitTrip { Slug = "yard", Level = 1 }, false, true)); while (!stage.Ready && stage.Failure == null) yield return null; need(stage.Failure == null, "yard " + stage.Failure); if (stage.Failure != null) yield break; if (Run.Floor.Scene != null) Run.Floor.Scene.SetWorldVisible(true);
            var off = new GameObject("No game"); off.SetActive(false); var loop = off.AddComponent<R23PlayableLoop>(); var rig = off.AddComponent<R23VRRig>(); typeof(R23PlayableLoop).GetField("<Rig>k__BackingField", BindingFlags.Instance | BindingFlags.NonPublic).SetValue(loop, rig);
            me = new PitSelf(loop); Run.Add(me); me.Head = PitStage.Home + Head; me.Feet = PitStage.Home; me.Look = Vector3.forward; fists = new Transform[2]; for (int i = 0; i < 2; i++) fists[i] = Fist(i); Run.Fx.Extra = fx => { if (tool != null) tool.Draw(fx); };

            foreach (int main in new[] { 1, 0 }) foreach (bool two in new[] { false, true })
                {
                    if (main == 0 && two) continue; rig.PrimaryHand = main; Take("axe"); float s = main == 1 ? 1 : -1; Rest(); for (int i = 0; i <= 48; i++)
                    {
                        float a = Mathf.Lerp(-55, 95, Mathf.SmoothStep(0, 1, i / 48f)); var turn = Quaternion.Euler(a, -8 * s, 0); var at = new Vector3(.20f * s, 1.30f, .30f) + Quaternion.Euler(a * .6f, 0, 0) * new Vector3(0, .24f, .12f); Hand(main, at, turn, 1, 0); if (two) Hand(1 - main, at + turn * new Vector3(0, -.22f, 0), turn, 1, 0); else Hand(1 - main, new Vector3(-.3f * s, 1.0f, .2f), Quaternion.Euler(30, 0, 0), 0, 0); Frame(); if (i % 12 == 0 && i < 48) Both(Quaternion.Euler(0, s * 62, 0));
                    }
                    var body = ((PitRig)typeof(PitTool).GetField("Rig", BindingFlags.Instance | BindingFlags.NonPublic).GetValue(tool)).Root; need(Mathf.Abs(Vector3.Dot(body.right, me.Hands[main].Forward)) > .9f, "axe " + (main == 1 ? "right" : "left") + (two ? " two hands" : "") + ": the edge leads (" + Vector3.Dot(body.right, me.Hands[main].Forward).ToString("0.00") + ")"); Save(output, "axe-" + (main == 1 ? "right" : "left") + (two ? "-two" : ""));  yield return null;
                }

            rig.PrimaryHand = 1; Take("shirtgun"); Rest(); { var turn = Quaternion.Euler(2, -4, 0); var at = new Vector3(.17f, 1.30f, .26f); int step = 0; foreach (float pull in new[] { 0f, .05f, .115f, .06f, 0f }) { for (int i = 0; i < 8; i++) { float was = step == 0 ? 0 : new[] { 0f, .05f, .115f, .06f, 0f }[step - 1]; float p = Mathf.Lerp(was, pull, i / 7f); Hand(1, at, turn, 1, step == 0 && i == 4 ? 1 : 0); Hand(0, at + turn * new Vector3(0, .02f, .42f - p), turn * Quaternion.Euler(0, 0, 80), 1, 0); Frame(); } if (step < 4) Both(Quaternion.Euler(0, 70, 0)); step++; } need(tool.Detail.IndexOf("PUMP", StringComparison.Ordinal) < 0, "cannon: ready again after one full stroke (" + tool.Detail + ")"); Save(output, "shirtgun"); }
            yield return null;

            foreach (string what in new[] { "records", "cleaver" }) foreach (bool grip in new[] { false, true })
                {
                    Take(what); Rest(); Run.Shots.Step(Dt); var old = new List<PitShot>(Run.Shots.Live); Func<bool> flies = () => { foreach (var x in Run.Shots.Live) if (!old.Contains(x)) return true; return false; }; bool early = false; for (int i = 0; i < 26; i++)
                    {
                        float f = Mathf.SmoothStep(0, 1, i / 25f); bool squeeze = i > 2 && i < 20; bool disc = what == "records"; var at = disc ? new Vector3(Mathf.Lerp(-.25f, .28f, f), 1.32f, Mathf.Lerp(.22f, .62f, f)) : new Vector3(.2f, Mathf.Lerp(1.75f, 1.25f, f), Mathf.Lerp(.05f, .65f, f)); var turn = disc ? Quaternion.Euler(8, Mathf.Lerp(-75, 20, f), 0) : Quaternion.Euler(Mathf.Lerp(-60, 60, f), 0, 0);
                        Hand(1, at, turn, squeeze && grip ? 1 : 0, squeeze && !grip ? 1 : 0); Hand(0, new Vector3(-.25f, 1.05f, .2f), Quaternion.Euler(30, 0, 0), 0, 0); Frame(); Run.Shots.Step(Dt); if (i == 1 || i == 12 || i == 21 || i == 25) Both(Quaternion.Euler(0, 70, 0)); if (i < 20 && flies()) early = true;
                    }
                    need(!early && flies(), what + " thrown on letting go of the " + (grip ? "grip" : "trigger") + (early ? " (too early)" : "")); if (!grip) Save(output, what); else Clear(); foreach (var shot in new List<PitShot>(Run.Shots.Live)) Run.Shots.End(shot, false); yield return null;
                }

            Run.Spawn("oddsock", PitStage.Home + new Vector3(.3f, 0, 5f), 180, 0, 0); Take("theremin"); Rest(); int k = 0; foreach (float apart in new[] { .55f, .55f, .16f, .9f }) { for (int i = 0; i < 9; i++) { for (int h = 0; h < 2; h++) Hand(h, new Vector3((h == 0 ? -.5f : .5f) * apart, 1.38f, .45f), Quaternion.Euler(12, h == 0 ? 4 : -4, 0), 0, k == 0 ? 0 : 1); Frame(); } Both(Quaternion.Euler(0, 48, 0)); k++; } Save(output, "theremin");
            yield return Wheels(output, need);
            tool.Dispose(); tool = null; UnityEngine.Object.Destroy(stage.gameObject); UnityEngine.Object.Destroy(off); foreach (var f in fists) UnityEngine.Object.Destroy(f.gameObject); yield return null;
        }
        /// <summary>The held-A wheel: with what you carry in THE PIT (rounds, an empty gun, the one in the hand), at rest and pointing somewhere; and the one from upstairs with stars, locks, paddles and backpack.</summary>
        static IEnumerator Wheels(string output, Action<bool, string> need)
        {
            var from = PitStage.Home + new Vector3(0, 60, 0); var head = new GameObject("Head").transform; head.position = from; var wheel = new GameObject("Wheel").AddComponent<R23WeaponWheel>(); wheel.Initialize(head, (id, hand) => true); need(wheel.Ready, "wheel " + wheel.Failure);
            R23WeaponWheelSlot Slot(string id, string label, int rounds = -1, int reserve = -1, bool held = false, int stars = 1, int count = 1) { return new R23WeaponWheelSlot((PitTools.Shoots("gun:" + id) && Array.IndexOf(PitTool.Kinds, id) < 0 || id == "flash" ? "fixture/" : "pit:") + id, label, id, "", true, stars, count, true, rounds, reserve, held); }
            var sets = new[]
            {
                new[] { Slot("px4", "PX4", 11, 63, true), Slot("mp9", "SILENCED MP9", 0, 0), null, Slot("pan", "FRYING PAN"), Slot("axe", "AXE") },
                new[] { Slot("fal", "FAL", 15, 75), Slot("shirtgun", "T-SHIRT CANNON", 6), Slot("bow", "BOW"), Slot("theremin", "THEREMIN", 84), Slot("brolly", "BROLLY", held: true), Slot("potion_tiny", "TINY BREW", 3), null, Slot("potion_feather", "FEATHER BREW", 2) },
                new[] { Slot("mk18", "MK18", 30, 120, true, 3), Slot("spr", "SPR", 0, 24, false, 5), Slot("flash", "FLASHBANG", stars: 0, count: 2), Slot("m60", "M60", 75, 0, false, 2) },
            };
            var points = new[] { new[] { -1, 2, 1, 6 }, new[] { 1, 2, 7, 4 }, new[] { -1, 1, 0, 3 } }; for (int turn = 0; turn < 3; turn++)
            {
                wheel.Utilities = turn == 2; int most = turn == 2 ? 5 : 8, want = 0; foreach (var s in sets[turn]) if (s != null && s.WeaponId != "flash") want++; float began = Time.realtimeSinceStartup; wheel.SetInventorySlots(most, sets[turn]); while (wheel.RealPictures < want && Time.realtimeSinceStartup < began + 40f) { yield return null; wheel.SetInventorySlots(most, sets[turn]); }
                need(wheel.RealPictures >= want, "wheel " + turn + ": " + wheel.RealPictures + " of " + want + " real pictures, " + wheel.DrawnIcons + " icons, " + ((Time.realtimeSinceStartup - began) * 1000).ToString("0") + " ms"); var tiles = new List<Texture2D>();
                foreach (int sector in points[turn])
                {
                    var aim = new Ray(from, Vector3.forward); wheel.Step(.05f, false, true, aim, Vector3.zero); for (int i = 0; i < 40 && !wheel.Active; i++) wheel.Step(.05f, true, true, aim, Vector3.zero); need(wheel.Active, "wheel open"); if (sector >= 0) aim = new Ray(from, (wheel.FixtureSectorPoint(sector, .27f) - from).normalized); for (float t = 0f; t < .4f; t += Time.unscaledDeltaTime) { wheel.Step(.01f, true, true, aim, Vector3.zero); yield return null; }
                    var way = (wheel.Center - from).normalized; tiles.Add(Shot(from, from + way, 56)); need(sector < 0 || wheel.HighlightedSector == sector, "points at " + sector + ": " + wheel.StatusText); if (turn == 0 && sector == 2) { int draws = 0; foreach (var r in GameObject.Find("Source A-held owned weapon wheel").GetComponentsInChildren<MeshRenderer>()) if (r.enabled && r.GetComponent<MeshFilter>().sharedMesh != null && r.GetComponent<MeshFilter>().sharedMesh.vertexCount > 0) draws++; need(draws <= 28, "wheel draws " + draws); } wheel.Cancel();
                }
                Row(tiles, Path.Combine(output, "wheel-" + turn + ".jpg"));
            }
            UnityEngine.Object.Destroy(wheel.gameObject); UnityEngine.Object.Destroy(head.gameObject);
        }
        static void Row(List<Texture2D> tiles, string file) { var sheet = new Texture2D(tiles.Count * W, W, TextureFormat.RGB24, false); for (int i = 0; i < tiles.Count; i++) { sheet.SetPixels32(i * W, 0, W, W, tiles[i].GetPixels32()); UnityEngine.Object.Destroy(tiles[i]); } sheet.Apply(); File.WriteAllBytes(file, sheet.EncodeToJPG(92)); UnityEngine.Object.Destroy(sheet); }
        static void Take(string id) { tool?.Show(false); tool?.Dispose(); tool = PitTool.Make(id); tool.Bind(me.Tools, Run); tool.Show(true); me.Tools.Held = new PitTools.Carried { What = id, Tool = tool }; tiles = new List<Texture2D>(); }
        static void Rest() { for (int i = 0; i < 2; i++) me.Hands[i] = new PitHand { Tracked = true, Turn = Quaternion.identity, At = PitStage.Home + new Vector3(i * .4f - .2f, 1.1f, .3f), Was = PitStage.Home }; }
        static void Hand(int i, Vector3 at, Quaternion turn, float grip, float trigger) { var h = me.Hands[i]; h.Was = h.At; h.GripWas = h.Grip; h.TriggerWas = h.Trigger; h.At = PitStage.Home + at; h.Turn = turn; h.Grip = grip; h.Trigger = trigger; h.V = (h.At - h.Was) / Dt; if (h.V.magnitude > 30) h.V = Vector3.zero; h.Tracked = true; me.Hands[i] = h; fists[i].SetPositionAndRotation(h.At, h.Turn); }
        static void Frame() { tool.Step(Dt); Run.Fx.Step(Dt, eye.transform.position, eye.transform.rotation); }
        static void Both(Quaternion side)
        {
            tiles.Add(Shot(me.Head, me.Head + Vector3.forward * .9f + Vector3.down * .22f, 78)); var way = side * Vector3.forward; tiles.Add(Shot(PitStage.Home + Head + new Vector3(0, .1f, .35f) + way * 1.9f, PitStage.Home + new Vector3(0, 1.35f, .35f), 48));
        }
        static Texture2D Shot(Vector3 from, Vector3 at, float view)
        {
            eye.clearFlags = CameraClearFlags.SolidColor; eye.aspect = 1; eye.fieldOfView = view; eye.farClipPlane = 170; eye.transform.SetPositionAndRotation(from, Quaternion.LookRotation(at - from)); Run.Eye = from; Run.Gaze = eye.transform.rotation; Run.Draw(0f); var rt = RenderTexture.GetTemporary(W, W, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB, 4); eye.targetTexture = rt; eye.Render(); eye.targetTexture = null;
            RenderTexture.active = rt; var t = new Texture2D(W, W, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, W, W), 0, 0); t.Apply(); RenderTexture.active = null; RenderTexture.ReleaseTemporary(rt); return t;
        }
        static void Clear() { foreach (var t in tiles) UnityEngine.Object.Destroy(t); tiles.Clear(); }
        /// <summary>Above: what the eye sees; below: from the side.</summary>
        static void Save(string output, string name)
        {
            int n = tiles.Count / 2; if (n == 0) return; var sheet = new Texture2D(n * W, 2 * W, TextureFormat.RGB24, false); for (int i = 0; i < tiles.Count; i++) sheet.SetPixels32(i / 2 * W, i % 2 == 0 ? W : 0, W, W, tiles[i].GetPixels32()); sheet.Apply(); File.WriteAllBytes(Path.Combine(output, "hands-" + name + ".jpg"), sheet.EncodeToJPG(90)); UnityEngine.Object.Destroy(sheet); Clear();
        }
        /// <summary>A stand-in for the hand: the fist, and a thumb along +Y; the light side is where the knuckles point.</summary>
        static Transform Fist(int hand)
        {
            var root = new GameObject("Fist").transform; Part(root, new Vector3(0, 0, -.012f), new Vector3(.055f, .088f, .060f), new Color(.75f, .52f, .38f)); Part(root, new Vector3(0, 0, .026f), new Vector3(.055f, .084f, .018f), new Color(.95f, .80f, .66f)); Part(root, new Vector3(hand == 1 ? -.018f : .018f, .052f, .004f), new Vector3(.020f, .040f, .022f), new Color(.80f, .30f, .25f)); return root;
        }
        static void Part(Transform root, Vector3 at, Vector3 size, Color color) { var p = GameObject.CreatePrimitive(PrimitiveType.Cube); UnityEngine.Object.DestroyImmediate(p.GetComponent<Collider>()); p.transform.SetParent(root, false); p.transform.localPosition = at; p.transform.localScale = size; var m = new Material(Shader.Find("Universal Render Pipeline/Unlit")); m.SetColor("_BaseColor", color); p.GetComponent<MeshRenderer>().sharedMaterial = m; }
    }
}
#endif
