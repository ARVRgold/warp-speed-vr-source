#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Core;
using Ashfall.Modules.Player;
using Ashfall.Integration.Playable.HandsWeapons;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.5.5, only for the film: what the hands of the player in front of the lens do. PitWalker (the headset made of code) moves the body, aims, shoots and reloads as before; after it,
    /// in the same step, this puts the free hand where a person has it (under the barrel, on the neck of the guitar, up as a guard) and swings with a wind up, a blow and a follow through.
    /// The blows are real: speed and place of the hand decide in the game what they do.
    ///   cues: "r1.2 strike down|side|back|up|jab|hook [1.0]" a blow at that moment (the hit comes .40 s later at pace 1); "r1 fire 1", "r2 fire 0"
    ///   PitShot.hands: "" all this; "game" the walker's own hands; "palms", "low" as before; "point" the free hand points where `look` is; "wave"; "fists" (a guard, also with a thing in the other hand)
    /// </summary>
    public static partial class V030Trailer
    {
        static Action<float> filmBody; static float filmTime, strike = -1f, pace = 1f, restFor; static int blows; static string how = ""; static bool filmFire; static Vector3 boreAxis; static string boreOf = "";
        static readonly float[] curl = { -1f, -1f }; static float pulse;

        /// <summary>Your right hand's high five, in seconds since the word (it lands at .50 s); how far you are down on the floor (m); how far your free hand reaches up to a friend.</summary>
        static float five = -1f, low, lowTo, lowRate = 4f, reach, reachTo; static float keepNext;
        static void FilmBodyOn(bool on) { FilmGloves(on); if (walker == null) return; filmBody = FilmBody; Set(walker, "Instead", on ? filmBody : null); strike = -1f; restFor = .3f; blows = 0; foreHand = -1; filmFire = false; filmTime = keepNext = 0f; five = -1f; low = lowTo = 0f; lowRate = 4f; reach = 0f; curl[0] = curl[1] = -1f; boreOf = ""; }

        static void FilmBody(float dt)
        {
            Set(walker, "Instead", null); try { Call(walker, "Update"); } finally { Set(walker, "Instead", filmBody); }
            if (pit == null || !live || stageRun == null || you == null) return; curl[0] = curl[1] = -1f; if (dt <= 0f) return; filmTime += dt;
            if (pit.prefer != "" && pit.prefer != "none" && filmTime > keepNext) // the thing this shot is about stays in the hand, with enough in it
            {
                keepNext = filmTime + .25f; var bag = Get(you, "Tools"); object mine = null; foreach (object c in (IEnumerable)Get(bag, "Bag")) if ((string)Get(c, "What") == pit.prefer) mine = c; if (mine != null && Get(bag, "Held") != mine) Call(bag, "Hold", mine); if (mine != null && pit.prefer.StartsWith("gun:", StringComparison.Ordinal) && !rolling) Call(bag, "Ammo", 1f);
            }
            try { FilmHands(dt); } catch (Exception e) { Debug.LogException(e); Note(pit.id + " hands: " + e.Message); pit.hands = "game"; }
        }

        /// <summary>The way up from the floor, with a little weight in it.</summary>
        static float LowNow { get { return low <= 0f ? 0f : low; } }
        struct BlowKey { public float At; public Vector3 Pos, Axis, Lead; public BlowKey(float at, Vector3 pos, Vector3 axis, Vector3 lead) { At = at; Pos = pos; Axis = axis.normalized; Lead = lead.normalized; } }
        /// <summary>Seen from the head: right, up, ahead. Wind up, the hit at .40 s, follow through. Axis: where the thing in the fist points; lead: where the knuckles go.</summary>
        static BlowKey[] Blow(string what)
        {
            switch (what)
            {
                case "side": return new[] { new BlowKey(.26f, new Vector3(.46f, -.16f, .24f), new Vector3(.80f, .50f, .05f), new Vector3(-.2f, 0, 1)), new BlowKey(.40f, new Vector3(.08f, -.20f, .56f), new Vector3(.05f, .22f, 1f), new Vector3(-1, 0, 0)), new BlowKey(.52f, new Vector3(-.32f, -.26f, .40f), new Vector3(-.92f, .10f, .30f), new Vector3(-.4f, 0, -1)) };
                case "back": return new[] { new BlowKey(.26f, new Vector3(-.26f, -.12f, .30f), new Vector3(-.70f, .62f, -.05f), new Vector3(.2f, 0, 1)), new BlowKey(.40f, new Vector3(.04f, -.18f, .56f), new Vector3(.0f, .25f, 1f), new Vector3(1, 0, 0)), new BlowKey(.52f, new Vector3(.44f, -.20f, .34f), new Vector3(.88f, .20f, .30f), new Vector3(.4f, 0, -1)) };
                case "up": return new[] { new BlowKey(.26f, new Vector3(.26f, -.62f, .20f), new Vector3(.35f, -.35f, .55f), new Vector3(0, .3f, 1)), new BlowKey(.40f, new Vector3(.10f, -.24f, .56f), new Vector3(-.05f, .45f, .9f), new Vector3(0, 1, -.3f)), new BlowKey(.52f, new Vector3(-.02f, .10f, .44f), new Vector3(-.2f, 1f, -.2f), new Vector3(0, .2f, -1)) };
                default: return new[] { new BlowKey(.26f, new Vector3(.24f, .04f, .26f), new Vector3(.32f, .90f, -.38f), new Vector3(0, .3f, 1)), new BlowKey(.40f, new Vector3(.08f, -.20f, .56f), new Vector3(-.02f, .16f, 1f), new Vector3(0, -1, .1f)), new BlowKey(.52f, new Vector3(-.12f, -.50f, .44f), new Vector3(-.40f, -.40f, .8f), new Vector3(0, -.6f, -1)) };
            }
        }
        static float Long(string what) { switch (what) { case "pan": return .38f; case "gun:katana": return .60f; case "axe": case "axeofaxes": return .66f; case "shovel": return .72f; case "brolly": return .60f; case "cleaver": return .24f; case "micdrop": return .6f; case "tuningfork": return .6f; default: return .06f; } }
        static bool Both(string what) { return what == "axe" || what == "axeofaxes" || what == "shovel"; }

        static void Fist(int i, Vector3 at, Vector3 up, Vector3 forward) { var t = i == 0 ? loop.Rig.Left : loop.Rig.Right; var f = Vector3.ProjectOnPlane(forward, up); if (f.sqrMagnitude < 1e-4f) f = Vector3.ProjectOnPlane(Vector3.up, up); t.SetPositionAndRotation(at, Quaternion.LookRotation(f.normalized, up) * Quaternion.Inverse(R23TrackedGripPose.LocalRotation)); }
        static Quaternion Turned(Vector3 up, Vector3 forward) { var f = Vector3.ProjectOnPlane(forward, up); if (f.sqrMagnitude < 1e-4f) f = Vector3.ProjectOnPlane(Vector3.up, up); return Quaternion.LookRotation(f.normalized, up); }

        static void Strike(string which, float speed) { strike = 0f; how = which; pace = Mathf.Max(.3f, speed); blows++; for (int i = 0; i < 2; i++) { var t = i == 0 ? loop.Rig.Left : loop.Rig.Right; strikeFrom[i] = t.position; strikeTurn[i] = t.rotation * R23TrackedGripPose.LocalRotation; } }
        static readonly Vector3[] strikeFrom = new Vector3[2]; static readonly Quaternion[] strikeTurn = new Quaternion[2];

        static void FilmHands(float dt)
        {
            foreHand = -1; low = Mathf.MoveTowards(low, lowTo, lowRate * dt); reach = Mathf.MoveTowards(reach, reachTo, 3.2f * dt); if (pit.hands == "game") return; string doing = (string)Get(walker, "Doing") ?? ""; if (doing.StartsWith("works", StringComparison.Ordinal) || doing.StartsWith("struggles", StringComparison.Ordinal) || (bool)Get(you, "Down") || Get(you, "Grip") != null) { curl[0] = curl[1] = 1f; return; }
            var rig = loop.Rig; var head = rig.Head.transform; var flat = PitFlat(head.forward).normalized; if (flat.sqrMagnitude < .5f) return; var body = Quaternion.Slerp(Quaternion.LookRotation(flat), head.rotation, .6f); int main = rig.PrimaryHand == 0 ? 0 : 1, off = 1 - main; float s = main == 1 ? 1f : -1f; Vector3 W(Vector3 v) { return body * new Vector3(v.x * s, v.y, v.z); }
            var sample = (HandSample[])Get(walker, "hand"); for (int i = 0; i < 2; i++) sample[i].Tracked = true; var tools = Get(you, "Tools"); var held = Get(tools, "Held"); string what = held == null ? "fists" : (string)Get(held, "What"); bool stands = pit.walker == "stand"; var eyes = head.position + Vector3.down * LowNow;
            Vector3 target = eyes + head.forward * 4f; bool has = false; float near = 99f; if (stands) { Vector3 at; if (pit.look != "" && PitAim(pit.look, out at)) { target = at; has = true; } } else { var aim = Get(walker, "Aim"); if (aim != null && !PitDead(aim)) { target = (Vector3)Get(aim, "Middle"); has = true; near = PitFlat((Vector3)Get(aim, "Pos") - PitFeet).magnitude - (float)Get(aim, "Radius"); } }
            float t = filmTime; Vector3 breath = new Vector3((Mathf.PerlinNoise(t * .9f, 1f) - .5f) * .03f, (Mathf.PerlinNoise(t * 1.1f, 2f) - .5f) * .03f + Mathf.Sin(t * 2.2f) * .006f, 0f);
            bool shield = (bool)Call(tools, "Has", "shield"); bool gun = what.StartsWith("gun:", StringComparison.Ordinal) && what != "gun:katana";

            if (gun)
            {
                var guns = loop.Gameplay; if (!guns.HasWeapon) return; string id = guns.ActiveWeaponId; bool two = id == "uzis" || id == "matadors";
                if (stands)
                {   // aims where it looks, shoots when told
                    for (int i = 0; i < (two ? 2 : 1); i++)
                    {
                        int h = i == 0 ? main : off; float hs = h == 1 ? 1f : -1f; var shoulder = eyes + body * new Vector3(hs * .19f, -.24f, 0f); var d = (target - shoulder).normalized; var mine = shoulder + d * .42f + body * breath; Fist(h, mine, Vector3.Cross(d, body * Vector3.right).normalized, d); var hand = h == 0 ? rig.Left : rig.Right;
                        var bore = new object[] { null, null }; if (i == 0 && (bool)guns.GetType().GetMethod("PitBore", Any).Invoke(guns, bore)) { var seen = Quaternion.Inverse(hand.rotation) * (Vector3)bore[1]; if (boreOf != id) { boreOf = id; boreAxis = seen; } boreAxis = Vector3.Slerp(boreAxis, seen, 1f - Mathf.Exp(-5f * dt)); hand.rotation = Quaternion.FromToRotation(hand.rotation * boreAxis, target - (Vector3)bore[0]) * hand.rotation; }
                        bool pull = filmFire; if (pull && Array.IndexOf((string[])walker.GetType().GetField("Autos", Any).GetValue(null), what) < 0) { if (i == 0) pulse += dt; pull = pulse % .30f < .12f; } sample[h].Trigger = pull ? 1f : 0f;
                    }
                }
                if (two) { sample[off].Grip = 1f; curl[off] = -1f; }
                else if (!doing.StartsWith("reload", StringComparison.Ordinal) && !doing.StartsWith("learns", StringComparison.Ordinal) && pit.hands != "point" && pit.hands != "wave" && !shield)
                {   // the other hand holds the gun, too: the game itself says where
                    var model = ForeGun(); if (model != null && !NoFore(id)) { var art = R23HandArtFit.Support(id, model, off); Fist(off, art.Position, body * Vector3.up, body * Vector3.forward); sample[off].Grip = 1f; curl[off] = .8f; foreHand = off; }
                }
                else if (!doing.StartsWith("reload", StringComparison.Ordinal) && !shield) Free(off, s, body, eyes, target, breath, sample);
            }
            else if (what == "fists" || what == "pan" || what == "brolly" || what == "gun:katana" || what == "shovel" || what == "axe" || what == "axeofaxes" || what == "cleaver" && stands || what == "tuningfork" && stands || what == "micdrop" && stands)
            {
                if (what == "brolly" && doing == "hides") { curl[main] = 1f; if (!shield) Free(off, s, body, eyes, target, breath, sample); }
                else
                {
                    float reach = what == "fists" ? .55f : Long(what) + .45f; restFor -= dt; if (!stands && has && strike < 0f && restFor <= 0f && near < reach && Vector3.Distance(target, eyes) < reach + 1.2f) Strike(what == "fists" ? blows % 3 == 2 ? "hook" : "jab" : new[] { "down", "side", "back" }[blows % 3], what == "fists" ? 1.25f : Both(what) ? .95f : 1.1f);
                    if (what == "fists") Box(main, body, eyes, target, breath, dt, sample);
                    else
                    {
                        Vector3 ready, axis; switch (what) { case "axe": case "axeofaxes": ready = new Vector3(.20f, -.36f, .44f); axis = new Vector3(.42f, .80f, .30f); break; case "shovel": ready = new Vector3(.18f, -.34f, .44f); axis = new Vector3(-.30f, .80f, .45f); break; case "gun:katana": ready = new Vector3(.17f, -.36f, .42f); axis = new Vector3(-.22f, .80f, .50f); break; default: ready = new Vector3(.26f, -.27f, .44f); axis = new Vector3(.10f, .90f, .32f); break; }
                        Vector3 at = eyes + W(ready + breath), up = W(axis.normalized), lead = W(Vector3.forward);
                        if (strike >= 0f)
                        {
                            var keys = Blow(how); float full = .95f, u = strike; strike += dt * pace; if (strike > full) { strike = -1f; restFor = .12f; } float len = Long(what);
                            // The hit lands on the target: the hand goes where the end of the thing meets it, as far as an arm reaches.
                            Vector3 Place(BlowKey k) { var p = eyes + W(k.Pos); if (k.At != .40f || !has) return p; var shoulder = eyes + W(new Vector3(.18f, -.22f, 0f)); var to = target - (target - shoulder).normalized * len; return shoulder + Vector3.ClampMagnitude(to - shoulder, .66f); }
                            Quaternion Way(BlowKey k) { var a = W(k.Axis); if (k.At == .40f && has) a = Vector3.Slerp(a, (target - Place(k)).normalized, .75f); return Turned(a, W(k.Lead)); }
                            var q0 = strikeTurn[main]; var p0 = eyes + (strikeFrom[main] - eyes); Vector3 p; Quaternion q; if (u < keys[0].At) { float k = Mathf.SmoothStep(0f, 1f, u / keys[0].At); p = Vector3.Lerp(eyes + W(ready), Place(keys[0]), k); q = Quaternion.Slerp(Turned(W(axis.normalized), W(Vector3.forward)), Way(keys[0]), k); }
                            else if (u < keys[1].At) { float k = (u - keys[0].At) / (keys[1].At - keys[0].At); k = k * k * (1.6f - .6f * k); var a = Place(keys[0]); var b = Place(keys[1]); var mid = (a + b) * .5f + body * Vector3.forward * .12f; p = Vector3.Lerp(Vector3.Lerp(a, mid, k), Vector3.Lerp(mid, b, k), k); q = Quaternion.Slerp(Way(keys[0]), Way(keys[1]), k); }
                            else if (u < keys[2].At) { float k = (u - keys[1].At) / (keys[2].At - keys[1].At); k = 1f - (1f - k) * (1f - k); p = Vector3.Lerp(Place(keys[1]), Place(keys[2]), k); q = Quaternion.Slerp(Way(keys[1]), Way(keys[2]), k); }
                            else { float k = Mathf.SmoothStep(0f, 1f, (u - keys[2].At) / (full - keys[2].At)); p = Vector3.Lerp(Place(keys[2]), eyes + W(ready), k); q = Quaternion.Slerp(Way(keys[2]), Turned(W(axis.normalized), W(Vector3.forward)), k); }
                            at = p; up = q * Vector3.up; lead = q * Vector3.forward;
                        }
                        Fist(main, at, up, lead); sample[main].Grip = 1f; sample[main].Trigger = 0f; curl[main] = what == "gun:katana" ? -1f : 1f;
                        if (Both(what)) { Fist(off, at - up * .24f, up, lead); sample[off].Grip = 1f; curl[off] = 1f; }
                        else if (what == "gun:katana") { var models = (IList)Get(loop.Gameplay, "weaponModels"); Fist(off, at - up * .13f, up, lead); sample[off].Grip = 1f; bool on = (bool)Get(Get(Get(loop.Gameplay, "round"), "ActiveSnapshot"), "Supported"); curl[off] = on ? -1f : 1f; }
                        else if (!shield) Free(off, s, body, eyes, target, breath, sample);
                    }
                }
            }
            else { curl[main] = 1f; if (Get(held, "Tool") != null && (bool)Get(Get(held, "Tool"), "BothHands") || what == "shirtgun" || what == "bow" || what == "theremin") curl[off] = what == "bow" ? .8f : 1f; else if (!shield) Free(off, s, body, eyes, target, breath, sample); }

            if (five >= 0f)
            {
                float k = five; five += dt; Vector3 rest = eyes + body * new Vector3(.26f, -.30f, .36f), up5 = eyes + body * new Vector3(.27f, .02f, .30f), glad = eyes + body * new Vector3(.24f, .02f + .03f * Mathf.Sin((k - .6f) * 15f), .46f), hit = fiveAt + (eyes - fiveAt).normalized * .035f; Vector3 p = k < .30f ? Vector3.Lerp(rest, up5, Mathf.SmoothStep(0, 1, k / .30f)) : k < .5f ? Vector3.Lerp(up5, hit, Mathf.Pow((k - .30f) / .20f, 1.7f)) : k < .60f ? hit : Vector3.Lerp(hit, glad, Mathf.SmoothStep(0, 1, (k - .60f) / .28f));
                Fist(main, p, body * new Vector3(-s, 0, 0), (Vector3.up + body * Vector3.forward * .10f).normalized); curl[main] = k < .62f ? .05f : Mathf.Clamp01((k - .62f) * 5f); sample[main].Grip = 0f; sample[main].Trigger = 0f; Fist(off, eyes + body * new Vector3(-.27f, -.40f, .30f), body * new Vector3(.45f, 1f, -.1f).normalized, body * new Vector3(.2f, .3f, 1f).normalized); curl[off] = 1f;
            }
            if (reach > 0f)
            {   // the hand that is held up to a friend who helps
                float k = Mathf.SmoothStep(0, 1, reach); var up5 = eyes + body * new Vector3(-.05f, -.02f, .52f); Fist(off, Vector3.Lerp((off == 0 ? rig.Left : rig.Right).position, up5, k), body * new Vector3(.9f, .35f, 0f).normalized, body * new Vector3(.1f, .55f, .85f).normalized); curl[off] = friends.Exists(f => f.Act != null && f.Act.Does == "help") && reach >= 1f ? .75f : .12f;
            }
            for (int i = 0; i < 2; i++) { var p = rig.transform.InverseTransformPoint((i == 0 ? rig.Left : rig.Right).position); sample[i].Position = new Float3(p.x, p.y, p.z); } rig.SmokeTrackedHands(sample[0], sample[1]);
        }

        /// <summary>The hand that holds nothing: up as a guard, back when the other one strikes, or pointing, or waving.</summary>
        static void Free(int off, float s, Quaternion body, Vector3 eyes, Vector3 target, Vector3 breath, HandSample[] sample)
        {
            float back = strike < 0f ? 0f : strike < .40f ? Mathf.SmoothStep(0f, 1f, strike / .40f) : Mathf.SmoothStep(1f, 0f, (strike - .40f) / .5f); Vector3 off_ = Vector3.Lerp(new Vector3(-.21f, -.25f, .42f), new Vector3(-.27f, -.36f, .26f), back) - breath; Vector3 way = new Vector3(.25f, .30f, 1f), up = new Vector3(.45f, 1f, -.1f); curl[off] = 1f;
            if (pit.hands == "point") { var from = eyes + body * new Vector3(-.17f * s, -.20f, .30f); var d = (target - from).normalized; Fist(off, from + d * .18f, Vector3.Cross(d, body * Vector3.right).normalized, d); curl[off] = 2f; sample[off].Grip = 0f; return; }
            if (pit.hands == "wave") { float a = Mathf.Sin(filmTime * 9f) * 22f; off_ = new Vector3(-.24f, .02f, .46f); way = Quaternion.Euler(0, 0, a) * Vector3.up; up = new Vector3(1f, 0, 0); curl[off] = .06f; }
            Vector3 V(Vector3 v) { return body * new Vector3(v.x * s, v.y, v.z); } Fist(off, eyes + V(off_), V(up).normalized, V(way).normalized); sample[off].Grip = 0f; sample[off].Trigger = 0f;
        }

        /// <summary>Bare hands: a boxer's guard; jabs in turn, now and then a hook.</summary>
        static void Box(int main, Quaternion body, Vector3 eyes, Vector3 target, Vector3 breath, float dt, HandSample[] sample)
        {
            int hits = blows % 2 == 0 ? 1 - main : main; float u = strike; if (strike >= 0f) { strike += dt * pace; if (strike > .75f) { strike = -1f; restFor = .05f; } }
            for (int i = 0; i < 2; i++)
            {
                float s = i == 0 ? -1f : 1f; Vector3 guard = eyes + body * (new Vector3(s * .15f, i == main ? -.19f : -.15f, i == main ? .34f : .42f) + (i == 0 ? breath : -breath)), at = guard; var way = (body * new Vector3(-s * .18f, .35f, 1f)).normalized; var up = (body * new Vector3(-s * .75f, 1f, 0f)).normalized;
                if (u >= 0f && i == hits)
                {
                    var from = eyes + body * new Vector3(s * .17f, -.22f, 0f); var hit = from + Vector3.ClampMagnitude(target - from, .72f); var d = (target - from).normalized; Vector3 cocked = eyes + body * (how == "hook" ? new Vector3(s * .44f, -.14f, .22f) : new Vector3(s * .22f, -.20f, .20f)); float k;
                    if (u < .26f) { k = Mathf.SmoothStep(0f, 1f, u / .26f); at = Vector3.Lerp(guard, cocked, k); } else if (u < .40f) { k = (u - .26f) / .14f; k *= k; at = Vector3.Lerp(cocked, hit, k); if (how == "hook") at += body * new Vector3(s * .16f * Mathf.Sin(k * Mathf.PI), 0, 0); way = Vector3.Slerp(way, d, k); up = Vector3.Slerp(up, body * new Vector3(-s, .15f, 0f), k); } else { k = Mathf.SmoothStep(0f, 1f, (u - .44f) / .31f); at = Vector3.Lerp(hit, guard, k); way = Vector3.Slerp(d, way, k); up = Vector3.Slerp(body * new Vector3(-s, .15f, 0f), up, k); }
                }
                Fist(i, at, up, way); sample[i].Grip = 1f; sample[i].Trigger = 1f; curl[i] = 1f;
            }
        }

        /// <summary>Right before the picture: fingers. -1 the game's own; 0 open to 1 a fist; 2 the index finger points.</summary>
        static void FilmFingers()
        {
            var gloves = Get(loop.Gameplay, "visuals"); if (gloves == null) return; for (int i = 0; i < 2; i++) { float c = curl[i]; if (c < 0f) continue; bool points = c >= 2f; c = Mathf.Min(1f, c); Call(gloves, "PoseHand", i, "p90", false, false, c, points ? 0f : c, .25f); }
        }

        // Where the glove itself sits. The game lays it a little behind the controller; on the big screen the fist has to close around the handle: the hole of the closed fist
        // (measured on the glove's own bones) goes onto the hand's point, and the glove turns so that a shaft along +Y runs through it.
        static readonly Vector3 fistHole = new Vector3(-.006f, .003f, .046f), fistShaft = new Vector3(.48f, .87f, .08f); static object gloveBefore; static bool gloveHeld;
        static void FilmGloves(bool on)
        {
            if (loop == null || loop.Gameplay == null) return; if (on && !gloveHeld) { gloveBefore = Get(loop.Gameplay, "externalHandArt"); loop.Gameplay.SetExternalHandArtReader(FilmGlove); gloveHeld = true; } else if (!on && gloveHeld) { loop.Gameplay.SetExternalHandArtReader((R23HandArtReader)gloveBefore); gloveHeld = false; }
        }
        /// <summary>The hand that lies on the fore end of the gun, -1: none; and the gun as it is drawn now, with its kick.</summary>
        static int foreHand = -1; static Transform ForeGun() { var guns = loop.Gameplay; if (!guns.HasWeapon || (bool)Get(guns, "holstered")) return null; var models = (IList)Get(guns, "weaponModels"); int now = (int)Get(guns, "selectedWeapon"); return now >= 0 && now < models.Count ? (Transform)models[now] : null; }
        static bool NoFore(string id) { return id == "uzis" || id == "matadors" || id == "katana" || id == "knife" || id == "m60"; }
        /// <summary>The arena and the race of the 0.3.0 camera: the free hand under the barrel, or both hands closed.</summary>
        static void ArenaHands()
        {
            FilmGloves(true); curl[0] = curl[1] = -1f; foreHand = -1; var guns = loop.Gameplay; bool race = loop.Heist != null, gun = guns.HasWeapon && (!race || shot.weapon == "blade") && !(bool)Get(guns, "holstered"); if (!gun) { curl[0] = curl[1] = 1f; return; }
            if (race) { curl[0] = 1f; return; } if (NoFore(guns.ActiveWeaponId)) return; var model = ForeGun(); if (model == null) return; foreHand = 0; var art = R23HandArtFit.Support(guns.ActiveWeaponId, model, 0); var rig = loop.Rig; rig.Left.SetPositionAndRotation(art.Position, rig.Left.rotation); var hand = rig.LeftInput; hand.Grip = 1f; Set(rig, "LeftInput", hand);
        }
        static bool FilmGlove(int hand, out R23HandArtFrame frame)
        {
            frame = new R23HandArtFrame(); if (!live) return false; if (hand == foreHand) { var gun = ForeGun(); if (gun != null) { frame = R23HandArtFit.Support(loop.Gameplay.ActiveWeaponId, gun, hand); return true; } } if (curl[hand] < 0f) return false; var t = hand == 0 ? loop.Rig.Left : loop.Rig.Right; var turn = t.rotation * R23TrackedGripPose.LocalRotation; float s = hand == 1 ? 1f : -1f;
            var fit = turn * Quaternion.FromToRotation(new Vector3(fistShaft.x * s, fistShaft.y, fistShaft.z), Vector3.up); frame.Profile = "p90"; frame.Melee = false; frame.Position = t.position - fit * new Vector3(fistHole.x * s, fistHole.y, fistHole.z); frame.Rotation = fit * Quaternion.Inverse(R23TrackedGripPose.LocalRotation) * R23TrackedGripPose.GloveLocalRotation(hand); return true;
        }
    }
}
#endif
