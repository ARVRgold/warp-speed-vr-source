#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using UnityEngine;
using Ashfall.Core;
using Ashfall.Modules.HealthStates;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Networking;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.5.5, only for the film: friends who act. The body, its gloves and its guns are what a friend's headset shows you in the game; this only says where head and hands go.
    ///   PitShot.friends: "36 gun:mp5 foe2 0 aim foe": outfit, what it holds, where it stands (4th: -1 = it floats, stays at that height), what it does, where it looks (foe, me, cam, ahead or a place)
    ///     does: aim (a gun, both hands), melee (blows at what is near), idle, cheer, wave, dance, guitar      without the 5th word: the stand-in of the crawl's tests fights, as in the 0.4.0 film
    ///   cues: "r1 friend 1 does cheer", "r1 friend 1 run 3,0,4 5", "r1 friend 1 look me", "r1 friend 1 fire 1", "r1 friend 1 strike side 1", "r1 confetti 0,2,0 60 4"
    /// </summary>
    public static partial class V030Trailer
    {
        sealed class Actor { public string Does = "idle", Look = "foe", How = "down", Id = ""; public Vector3 At, Vel, LookAt, Off; public bool Goes, Floats, Fires, HasOff, Seen, Mate, Bursts; public Vector3 Beside; public float MateYaw, Burst; public Vector3 Goal; public float Speed = 5f, Clock, Strike = -1f, Pace = 1f, Rest, Next, Kick, Lift, Mood = 1f; public int Blows; public string By = "", Point = ""; public float Side, Air = -1f, AirFor = 1f, High, Spin; public bool Flat, Kicks; public Vector3 From, Hang; public Quaternion OffTurn = Quaternion.identity; public Vector3 HeldAt; public Quaternion HeldTurn; }

        static void FilmFriendCue(string[] w)
        {
            int n = int.Parse(w[2]); if (n >= friends.Count) return; var a = friends[n].Act; if (a == null) return; float yaw;
            switch (w[3]) { case "does": a.Does = w[4]; a.Clock = n * .37f; break; case "run": a.Goal = Spot(w[4], out yaw); a.Goes = true; a.Speed = F(w, 5, 5f); break; case "look": a.Look = w[4]; break; case "fire": a.Fires = F(w, 4, 1f) > 0f; a.Next = n * .07f; break; case "strike": a.Strike = 0f; a.How = w.Length > 4 ? w[4] : "down"; a.Pace = F(w, 5, 1f); break; case "place": a.At = Spot(w[4], out yaw); a.Goes = false; a.Vel = Vector3.zero; break;
                // 0.5.5 v2. "friend 0 held sircuddles/grab 90 0,-1.4,.2 up": something has it, at that point of the foe; turned so far against the foe; feet from the point (right, up, ahead of the foe); up or flat; it kicks
                case "held": { int cut = w[4].IndexOf('/'); a.By = w[4].Substring(0, cut); a.Point = w[4].Substring(cut + 1); a.Side = F(w, 5, 0f); a.Hang = w.Length > 6 ? Triple(w[6]) : Vector3.zero; a.Flat = w.Length > 7 && w[7] == "flat"; a.Kicks = true; a.Goes = false; break; }
                // "friend 0 fly 1,0,4 .6 1.2 360": through the air to there, seconds, height of the arc, degrees it turns; "hop" the same, standing up (a dodge)
                case "fly": case "hop": case "toss": a.By = ""; a.Kicks = w[3] != "hop"; /* toss: thrown, arms everywhere, but upright, so that he stays a whole figure */ a.Flat = w[3] == "fly"; a.From = a.At; a.Mate = false; a.Goal = Spot(w[4], out yaw); a.Air = 0f; a.AirFor = F(w, 5, .5f); a.High = F(w, 6, w[3] == "hop" ? .35f : 1f); a.Spin = F(w, 7, 0f); a.Goes = false; break;
                case "lies": a.Flat = F(w, 4, 1f) > 0f; a.Kicks = false; break;
                case "tool": friends[n].Tool = w[4]; a.HasOff = false; break; }
        }
        /// <summary>Is this a piece of a friend? (What hides your own body in a shot must not hide theirs; their body hangs beside the avatar, not under it.)</summary>
        static bool FriendsOwn(Renderer r)
        {
            if (r.GetComponentInParent<R24LanRemoteAvatar>(true) != null) return true; foreach (var f in friends) { var body = f.Avatar == null || f.Avatar.Appearance == null ? null : f.Avatar.Appearance.CurrentVisualRoot; if (body != null && r.transform.IsChildOf(body)) return true; } return false;
        }
        /// <summary>For the game's own high five: these are the ones whose hands count.</summary>
        static System.Collections.Generic.List<R24LanRemoteAvatar> FilmMates() { var all = new System.Collections.Generic.List<R24LanRemoteAvatar>(); foreach (var f in friends) if (f.Avatar != null) all.Add(f.Avatar); return all; }
        static object Bit(string name) { return Enum.Parse(PitType("PitBit"), name); }

        static bool FilmFloor(Vector3 at, out float y) { var nav = Get(Get(stageRun, "Floor"), "Nav"); var with = new object[] { at + Vector3.up * .5f, 0f }; bool ok = (bool)nav.GetType().GetMethod("Floor", Any, null, new[] { typeof(Vector3), typeof(float).MakeByRefType() }, null).Invoke(nav, with); y = ok ? (float)with[1] : at.y; if (!ok) { RaycastHit hit; if (Physics.Raycast(at + Vector3.up * 1.2f, Vector3.down, out hit, 4f, pitMask, QueryTriggerInteraction.Ignore)) { y = hit.point.y; return true; } } return ok; }

        static void GlovePose(int hand, Vector3 at, Quaternion turn, out Vector3 glove, out Quaternion gloveTurn)
        {
            float s = hand == 1 ? 1f : -1f; var fit = turn * Quaternion.FromToRotation(new Vector3(fistShaft.x * s, fistShaft.y, fistShaft.z), Vector3.up); glove = at - fit * new Vector3(fistHole.x * s, fistHole.y, fistHole.z); gloveTurn = fit * Quaternion.Inverse(R23TrackedGripPose.LocalRotation) * R23TrackedGripPose.GloveLocalRotation(hand);
        }
        static void HandPose(int hand, Vector3 glove, Quaternion gloveTurn, out Vector3 at, out Quaternion turn)
        {
            float s = hand == 1 ? 1f : -1f; var fit = gloveTurn * Quaternion.Inverse(Quaternion.Inverse(R23TrackedGripPose.LocalRotation) * R23TrackedGripPose.GloveLocalRotation(hand)); at = glove + fit * new Vector3(fistHole.x * s, fistHole.y, fistHole.z); turn = fit * Quaternion.Inverse(Quaternion.FromToRotation(new Vector3(fistShaft.x * s, fistShaft.y, fistShaft.z), Vector3.up));
        }

        static void FilmFriend(Friend f, int n, float dt)
        {
            var a = f.Act; var body = f.Body; if (!a.Seen) { a.Seen = true; a.At = f.Post; var w = pit.friends[n].Split(' '); a.Floats = F(w, 3, 0f) < 0f; a.Clock = n * .77f; a.LookAt = a.At + Quaternion.Euler(0, f.Yaw, 0) * Vector3.forward * 4f; Set(body, "Pilot", null); a.Id = f.Tool; if (w[2][0] == '~') { a.Mate = true; a.Beside = Triple(w[2].Substring(1)); a.MateYaw = loop.Rig.Head.transform.eulerAngles.y; } if (a.Does == "shoot") { a.Does = "aim"; a.Bursts = true; a.Next = n * .3f; } }
            if (a.Mate) { var hq = PitFlat(loop.Rig.Head.transform.forward); if (hq.sqrMagnitude > .05f) a.MateYaw = Mathf.LerpAngle(Mathf.Atan2(hq.x, hq.z) * Mathf.Rad2Deg, a.MateYaw, Mathf.Exp(-1.4f * dt)); a.Goal = PitFeet + Quaternion.Euler(0, a.MateYaw, 0) * a.Beside; var gap = a.Goal - a.At; if (!a.Floats) gap.y = 0f; if (gap.magnitude > 9f) a.At = a.Goal; if (gap.magnitude > .5f) a.Goes = true; a.Speed = Mathf.Clamp(gap.magnitude * 2.2f, 1.2f, 7f); }
            a.Clock += dt; string tool = f.Tool; bool gun = tool.StartsWith("gun:", StringComparison.Ordinal); string id = gun ? tool.Substring(4) : ""; float t = a.Clock;
            // feet: its own way, or beside you (a place that begins with ~)
            if (a.Goes) { var way = a.Goal - a.At; if (!a.Floats) way.y = 0f; if (way.magnitude < .2f) a.Goes = false; else a.Vel = Vector3.MoveTowards(a.Vel, way.normalized * a.Speed, 22f * dt); } if (!a.Goes) a.Vel = Vector3.MoveTowards(a.Vel, Vector3.zero, 26f * dt); a.At += a.Vel * dt; float y; if (!a.Floats && FilmFloor(a.At, out y)) a.At.y = Mathf.Lerp(y, a.At.y, Mathf.Exp(-14f * dt));
            float roll = 0f; if (a.Air >= 0f) { a.Air += dt / a.AirFor; float k = Mathf.Clamp01(a.Air); a.At = Vector3.Lerp(a.From, a.Goal, k) + Vector3.up * (4f * a.High * k * (1f - k)); a.Vel = Vector3.zero; roll = a.Spin * k; if (a.Air >= 1f) { a.Air = -1f; a.Flat = a.Kicks = false; Call(Get(stageRun, "Fx"), "Dust", a.At, .5f, new Color(1f, 1f, 1f, .8f)); } }
            bool held = false; float heldYaw = 0f; if (a.By != "") { object holder = null; foreach (object x in PitFoes) if ((string)Get(x, "Kind") == a.By) holder = x; if (holder != null) { held = true; heldYaw = (float)Get(holder, "Yaw"); a.At = (Vector3)Call(Get(holder, "Rig"), "Point", a.Point) + Quaternion.Euler(0, heldYaw, 0) * a.Hang + Vector3.up * Mathf.Sin(t * 11f) * .04f; a.Vel = Vector3.zero; } }
            bool runs = PitFlat(a.Vel).magnitude > 1f; bool glad = a.Does == "cheer" || a.Does == "dance"; float hop = a.Does == "cheer" ? Mathf.Abs(Mathf.Sin(t * 5.2f)) * .16f : a.Does == "dance" ? Mathf.Abs(Mathf.Sin(t * Mathf.PI / .75f)) * .05f : 0f; var feet = a.At + Vector3.up * hop; if (a.Floats) feet += Vector3.up * Mathf.Sin(t * 1.3f) * .06f;
            float tall = a.Does == "aim" || a.Does == "melee" ? 1.56f : a.Does == "help" ? 1.28f : 1.65f; if (a.Air >= 0f && !a.Flat) tall -= .30f * Mathf.Sin(Mathf.Clamp01(a.Air) * Mathf.PI); a.Mood = Mathf.Lerp(tall, a.Mood < .5f || a.Mood > 2f ? tall : a.Mood, Mathf.Exp(-9f * dt)); tall = a.Mood; var head = feet + Vector3.up * (tall + (runs ? Mathf.Sin(t * 13f) * .025f : Mathf.Sin(t * 2f) * .008f)); if (a.Flat) head = feet + Vector3.up * .34f;
            // eyes
            object foe = null; float near = 99f; foreach (object x in PitFoes) { if (PitDead(x)) continue; float d2 = PitFlat((Vector3)Get(x, "Pos") - a.At).magnitude; if (d2 < near) { near = d2; foe = x; } } Vector3 goal; if (a.Look == "foe") goal = foe != null ? (Vector3)Get(foe, "Middle") : a.LookAt; else if (a.Look == "me") goal = loop.Rig.Head.transform.position; else if (a.Look == "cam") goal = eye.transform.position; else if (a.Look == "ahead") goal = head + (runs ? PitFlat(a.Vel).normalized : Quaternion.Euler(0, f.Yaw, 0) * Vector3.forward) * 6f; else if (!PitAim(a.Look, out goal)) goal = a.LookAt;
            a.LookAt = Vector3.Lerp(goal, a.LookAt, Mathf.Exp(-9f * dt)); var seen = a.LookAt - head; float wanted = Mathf.Atan2(seen.x, seen.z) * Mathf.Rad2Deg; if (glad) wanted += Mathf.Sin(t * 2.6f) * 14f; if (held || roll != 0f) wanted = heldYaw + a.Side + Mathf.Sin(t * 9f) * 7f + roll; f.Yaw = f.Avatar == null || held || roll != 0f ? wanted : Mathf.LerpAngle(wanted, f.Yaw, Mathf.Exp(-10f * dt)); var q = Quaternion.Euler(0, f.Yaw, 0); Vector3 r = q * Vector3.right, fwd = q * Vector3.forward;
            var hands = new Vector3[2]; var turns = new Quaternion[2]; var grips = new[] { 1f, 1f }; var glove = new Vector3[2]; var gloveTurn = new Quaternion[2]; bool leftDone = false; float b = Mathf.Sin(t * 2.1f) * .012f;
            hands[0] = head - r * .27f + Vector3.down * (.60f + b) + fwd * .12f; turns[0] = Turned(fwd, (Vector3.down + fwd * .35f).normalized); grips[0] = .55f; // at its side
            if (gun)
            {
                a.Kick = Mathf.Max(0f, a.Kick - dt * 7f); bool up = a.Does == "aim"; var shoulder = head + r * .17f + Vector3.down * .23f; var d = up ? (a.LookAt - shoulder).normalized : glad ? (Vector3.up + fwd * .25f + r * .1f).normalized : (fwd - Vector3.up * .75f - r * .35f).normalized; float pitch = R23WeaponGripFit.ForProfile(id).PitchRadians * Mathf.Rad2Deg;
                hands[1] = up ? shoulder + d * (.31f - .05f * a.Kick) - r * .05f : glad ? head + r * .30f + Vector3.up * (.22f + .1f * Mathf.Sin(t * 10.4f)) + fwd * .16f : head + r * .17f + Vector3.down * .47f + fwd * .27f; turns[1] = Quaternion.LookRotation(d, Mathf.Abs(d.y) > .9f ? -fwd : Vector3.up) * Quaternion.AngleAxis(pitch - a.Kick * 5f, Vector3.right); glove[1] = hands[1]; gloveTurn[1] = turns[1] * Quaternion.Inverse(R23TrackedGripPose.LocalRotation) * R23TrackedGripPose.GloveLocalRotation(1);
                if (!glad && a.HasOff && a.Does != "wave") { glove[0] = glove[1] + gloveTurn[1] * a.Off; gloveTurn[0] = gloveTurn[1] * a.OffTurn; leftDone = true; grips[0] = .8f; }
            }
            else
            {
                Vector3 ready, axis; switch (tool) { case "axe": case "axeofaxes": ready = new Vector3(.16f, -.30f, .36f); axis = new Vector3(.45f, .85f, .10f); break; case "shovel": case "gun:katana": ready = new Vector3(.18f, -.32f, .36f); axis = new Vector3(-.25f, .85f, .30f); break; default: ready = new Vector3(.27f, -.16f, .32f); axis = new Vector3(.20f, .92f, .05f); break; }
                Vector3 W(Vector3 v) { return q * v; } hands[1] = head + W(ready + new Vector3(0, b, 0)); turns[1] = Turned(W(axis.normalized), fwd);
                if (tool == "fists") { hands[1] = head + W(new Vector3(.17f, -.17f + b, .34f)); turns[1] = Turned(W(new Vector3(-.5f, 1f, 0).normalized), fwd); }
                if (a.Does == "melee" || a.Does == "aim")
                {
                    grips[0] = 1f; hands[0] = head + W(new Vector3(-.20f, -.20f - b, .36f)); turns[0] = Turned(W(new Vector3(.5f, 1f, 0).normalized), fwd); a.Rest -= dt; float len = Long(tool), reach = tool == "fists" ? .8f : len + .7f; if (a.Strike < 0f && a.Rest <= 0f && foe != null && near - (float)Get(foe, "Radius") < reach) { a.Strike = 0f; a.How = new[] { "down", "side", "back", "up" }[a.Blows % 4]; a.Pace = 1f; }
                    if (a.Strike >= 0f)
                    {
                        float u = a.Strike, before = u; a.Strike += dt * a.Pace; if (before < .4f && a.Strike >= .4f) { a.Blows++; if (foe != null && near - (float)Get(foe, "Radius") < reach + .5f) FilmHurt(foe, tool == "axe" ? 90f : 45f, (Vector3)Get(foe, "Middle"), seen.normalized, body, 7f); } if (a.Strike > .95f) { a.Strike = -1f; a.Rest = .25f + .2f * (n % 3); }
                        var keys = Blow(a.How); Vector3 p0 = hands[1], p1; Quaternion q0 = turns[1], q1; Vector3 K(int i) { return head + W(keys[i].Pos * (i == 1 ? 1.1f : 1f)); } Quaternion KQ(int i) { return Turned(W(keys[i].Axis), W(keys[i].Lead)); } float k; if (u < .26f) { k = Mathf.SmoothStep(0, 1, u / .26f); p1 = K(0); q1 = KQ(0); } else if (u < .40f) { k = (u - .26f) / .14f; k *= k; p0 = K(0); q0 = KQ(0); p1 = K(1); q1 = KQ(1); } else if (u < .52f) { k = (u - .40f) / .12f; p0 = K(1); q0 = KQ(1); p1 = K(2); q1 = KQ(2); } else { k = Mathf.SmoothStep(0, 1, (u - .52f) / .43f); p1 = p0; q1 = q0; p0 = K(2); q0 = KQ(2); }
                        hands[1] = Vector3.Lerp(p0, p1, k); turns[1] = Quaternion.Slerp(q0, q1, k);
                    }
                    if (Both(tool)) { hands[0] = hands[1] - turns[1] * Vector3.up * .24f; turns[0] = turns[1]; }
                }
                else if (a.Does == "cheer") { hands[1] = head + W(new Vector3(.30f, .30f + .11f * Mathf.Sin(t * 10.4f), .10f)); turns[1] = Turned(W(new Vector3(.18f, 1f, -.1f + .2f * Mathf.Sin(t * 10.4f)).normalized), fwd); }
                else if (a.Does == "dance") { float k = Mathf.Sin(t * Mathf.PI * 2f / 1.5f); hands[1] = head + W(new Vector3(.32f, -.10f + .28f * k, .24f)); turns[1] = Turned(W(new Vector3(.3f, 1f, .1f).normalized), fwd); }
                else if (a.Does == "guitar")
                {   // the ax is a guitar: its neck in the left hand, its body on the hip, the right hand on the strings
                    var hip = head + W(new Vector3(.17f, -.66f, .20f)); var neck = head + W(new Vector3(-.40f, -.36f, .34f)); var along = (hip - neck).normalized; hands[0] = neck; turns[0] = Turned(along, fwd); grips[0] = .9f; float strum = Mathf.Sin(t * Mathf.PI * 2f / .375f); a.HeldAt = neck + along * .10f; a.HeldTurn = Turned(along, fwd); hands[1] = hip + W(new Vector3(-.02f, .05f + strum * .07f, .16f)); turns[1] = Turned(W(new Vector3(-.6f, .5f, .5f).normalized), W(new Vector3(-1f, -.3f, .1f).normalized));
                }
            }
            if (a.Does == "cheer") { hands[0] = head + q * new Vector3(-.30f, .28f + .11f * Mathf.Sin(t * 10.4f + 1.4f), .10f); turns[0] = Turned(r, Vector3.up); grips[0] = 1f; leftDone = false; }
            else if (a.Does == "wave") { float k = Mathf.Sin(t * 8.5f); hands[0] = head + q * new Vector3(-.40f + .06f * k, .18f, .22f); turns[0] = Turned(q * Quaternion.Euler(0, 0, -k * 22f) * Vector3.right, q * Quaternion.Euler(0, 0, -k * 22f) * Vector3.up); grips[0] = .05f; leftDone = false; }
            else if (a.Does == "dance") { float k = -Mathf.Sin(t * Mathf.PI * 2f / 1.5f); hands[0] = head + q * new Vector3(-.32f, -.10f + .28f * k, .24f); turns[0] = Turned(q * new Vector3(-.3f, 1f, .1f).normalized, fwd); grips[0] = 1f; leftDone = false; }
            else if (a.Does == "point") { var from = head + q * new Vector3(-.18f, -.18f, 0f); var d = (a.LookAt - from).normalized; hands[0] = from + d * .5f; turns[0] = Turned(Vector3.Cross(d, r).normalized, d); grips[0] = 1f; leftDone = false; }
            if (a.Kicks && !gun) for (int i = 0; i < 2; i++) { float s = i == 0 ? -1f : 1f, k = Mathf.Sin(t * 15f + i * 2.4f); hands[i] = head + q * (a.Flat ? new Vector3(s * (.36f + .06f * k), .10f + .22f * k, .30f) : new Vector3(s * (.40f + .08f * k), .16f + .24f * k, .12f)); turns[i] = Turned(q * new Vector3(s * .5f, 1f, .2f * k).normalized, fwd); grips[i] = .25f; }
            if (a.Does == "five") // a.Clock counts from the word: up, and at .5 s into your palm (fiveAt), back and a fist
            {
                float k = a.Clock; Vector3 low = head + q * new Vector3(.26f, -.42f, .22f), up = head + q * new Vector3(.24f, .20f, .20f), glad2 = head + q * new Vector3(.32f, .26f, .10f), at5 = fiveAt + (head - fiveAt).normalized * .035f; Vector3 p = k < .32f ? Vector3.Lerp(low, up, Mathf.SmoothStep(0, 1, k / .32f)) : k < .5f ? Vector3.Lerp(up, at5, Mathf.Pow((k - .32f) / .18f, 1.7f)) : k < .60f ? at5 : Vector3.Lerp(at5, glad2 + Vector3.up * .06f * Mathf.Sin((k - .6f) * 15f), Mathf.SmoothStep(0, 1, (k - .60f) / .28f));
                hands[1] = p; float lean2 = k < .5f ? 0f : 0f; turns[1] = Turned(-r, (Vector3.up + fwd * (.12f + lean2)).normalized); grips[1] = k < .62f ? .04f : Mathf.Clamp01((k - .62f) * 5f); gun = false; f.Tool = "fists"; id = "";
            }
            else if (a.Does == "help" || a.Does == "reach") // a hand held out to you, or both of them on you
            {
                var mine = loop.Rig.Left.position; var from = head + q * new Vector3(.18f, -.24f, 0f); var d = mine - from; hands[1] = from + Vector3.ClampMagnitude(d, .66f); turns[1] = Turned(Vector3.Cross(d.normalized, Vector3.up).normalized, d.normalized); grips[1] = d.magnitude < .72f ? .8f : .1f; gun = false; f.Tool = "fists"; id = "";
            }
            if (!leftDone) GlovePose(0, hands[0], turns[0], out glove[0], out gloveTurn[0]); if (!gun) GlovePose(1, hands[1], turns[1], out glove[1], out gloveTurn[1]);
            Set(body, "Health", 100f); Set(body, "Down", false); Set(body, "Feet", feet); Set(body, "Head", head); Set(body, "Look", seen.normalized); Set(body, "Velocity", a.Vel);
            var nod = Quaternion.LookRotation(Vector3.Slerp(fwd, seen.normalized, .8f)); if (glad) nod *= Quaternion.Euler(Mathf.Sin(t * 8.4f) * 9f, 0, 0); if (held && a.Look == "cam") nod = Quaternion.LookRotation(seen.normalized); var going = a.Kicks && !a.Flat ? fwd * 4.2f : a.Vel; var pose = new R24LanPose("menu", f.Style, a.Flat ? (byte)23 : a.Air >= 0f ? (byte)7 : (byte)15, T(feet, q), T(head, a.Flat ? Quaternion.LookRotation(Vector3.Slerp(fwd, seen.normalized, .55f)) : nod), T(glove[0], gloveTurn[0]), T(glove[1], gloveTurn[1]), new Float3(going.x, going.y, going.z), grips[0], grips[1]);
            if (f.Avatar == null) { f.Avatar = new GameObject("Trailer friend " + n).AddComponent<R24LanRemoteAvatar>(); f.Avatar.Initialize("trailer-friend-" + n, "", loop.Rig.Head, pose); } else f.Avatar.Receive(pose); if (f.Avatar.Failure != null) { Note("friend " + n + ": " + f.Avatar.Failure); f.Style = 0; }
            if (f.Held != tool) { if (f.Rig != null) Call(f.Rig, "Dispose"); f.Rig = null; f.Held = tool; var model = gun || tool == "fists" || tool == "none" ? null : Call(stageRun, "Prop", tool); if (model != null) f.Rig = PitType("PitRig").GetConstructors(Any)[0].Invoke(new object[] { model, ((Component)stage).transform, "Friend's " + tool, 0 }); }
            Call(f.Avatar, "ReceivePresentation", loop.Gameplay, new R26RemoteEquipment("trailer-friend-" + n, gun ? id : null, 1, !gun, !gun), LifeState.Alive); f.LookAt = a.LookAt;
            if (gun && a.Bursts) { a.Burst -= dt; if (a.Burst <= 0f) { a.Fires = !a.Fires && foe != null && near < 34f; a.Burst = a.Fires ? .45f : .35f + .2f * n; } }
            if (gun && a.Fires && (a.Next -= dt) <= 0f) { a.Next = id == "m1014" || id == "pump12" || id == "lever" ? .75f : id == "px4" || id == "magnum" || id == "1911" ? .375f : .094f; a.Kick = 1f; FilmShot(f, a, foe, id, n); }
        }

        /// <summary>Where the two palms of the high five meet: straight before your eyes, a hand's breadth to the right.</summary>
        static Vector3 fiveAt { get { var h = loop.Rig.Head.transform; var f = PitFlat(h.forward).normalized; return h.position + f * .58f + Vector3.up * .02f + Vector3.Cross(Vector3.up, f) * .03f; } }

        static void FilmHurt(object foe, float damage, Vector3 at, Vector3 way, object by, float push) { try { Call(stageRun, "Strike", foe, 0, damage, at, way, by, push); } catch (Exception e) { Debug.LogException(e); } }
        static void FilmShot(Friend f, Actor a, object foe, string id, int n)
        {
            var with = new object[] { 1, null, null }; if (!(bool)typeof(R24LanRemoteAvatar).GetMethod("TryRemoteMuzzle", Any).Invoke(f.Avatar, with)) return; var from = (Vector3)with[1]; var to = a.LookAt; var way = (to - from).normalized; RaycastHit hit; if (a.Look != "foe" || foe == null) to = Physics.Raycast(from, way, out hit, 60f, pitMask, QueryTriggerInteraction.Ignore) ? hit.point : from + way * 60f;
            var fx = Get(stageRun, "Fx"); var hot = new Color(1f, .86f, .3f); Call(fx, "Pop", Bit("Star"), from + way * .06f, .34f, .10f, .07f, hot); Call(fx, "Pop", Bit("Star"), from + way * .05f, .18f, .06f, .06f, Color.white); Call(fx, "Line", from + way * .4f, to, .016f, .07f, hot); Call(fx, "Hit", to, .32f, hot);
            if (rolling) { var v = eye.transform.InverseTransformPoint(from); heard.Add("fgun " + clock.ToString("0.000") + " " + id + " " + v.magnitude.ToString("0.0") + " " + (v.x / Mathf.Max(.3f, v.magnitude)).ToString("0.00")); } if (a.Look == "foe" && foe != null) FilmHurt(foe, a.Bursts ? 1.5f : id == "m1014" ? 40f : 9f, to, way, f.Body, 1.5f);
        }

        /// <summary>Right before the picture, when the avatars have moved: what they carry goes into the glove that is drawn, the fingers close, and where the game wants the other hand is remembered.</summary>
        static void FilmFriendsLate(float dt)
        {
            if (rolling && frame % 60 == 0) for (int n = 0; n < friends.Count; n++) { var x = friends[n]; if (x.Avatar == null) continue; var v = eye.WorldToViewportPoint(x.Avatar.Head.position); heard.Add("mate " + clock.ToString("0.00") + " " + n + " seen " + x.Avatar.Visible + " at " + v.ToString("F2") + " " + (x.Act == null ? "" : x.Act.At.ToString("F1") + " fires " + x.Act.Fires) + " " + x.Avatar.Failure); }
            foreach (var f in friends)
            {
                var a = f.Act; if (a == null || f.Avatar == null) continue; var hands = new[] { (Transform)Get(f.Avatar, "left"), (Transform)Get(f.Avatar, "right") }; if (hands[0] == null || hands[1] == null) continue; bool gun = f.Tool.StartsWith("gun:", StringComparison.Ordinal);
                if (gun) { var models = (Transform[])Get(f.Avatar, "remoteWeapons"); if (models[1] != null) { var art = R23HandArtFit.Support(f.Tool.Substring(4), models[1], 0); var back = Quaternion.Inverse(hands[1].rotation); a.Off = back * (art.Position - hands[1].position); a.OffTurn = back * art.Rotation; a.HasOff = true; } }
                var gloves = Get(f.Avatar, "gloves"); if (gloves != null) for (int i = 0; i < 2; i++) { if (i == 1 && gun) continue; if (a.Does == "five" || a.Does == "help" || a.Does == "reach" || a.Kicks) { float o = i == 1 ? a.Does == "five" ? a.Clock < .62f ? .04f : Mathf.Clamp01((a.Clock - .62f) * 5f) : a.Kicks ? .25f : .5f : a.Kicks ? .25f : .55f; Call(gloves, "PoseHand", i, "p90", false, false, o, o, .25f); continue; } float g = i == 0 ? a.Does == "wave" ? .05f : a.Does == "idle" && !gun ? .55f : 1f : 1f; Call(gloves, "PoseHand", i, "p90", false, false, g, i == 0 && a.Does == "point" ? 0f : g, .25f); }
                if (f.Rig == null) continue; Vector3 at; Quaternion turn; if (a.Does == "guitar") { Vector3 h; Quaternion ht; HandPose(0, hands[0].position, hands[0].rotation, out h, out ht); turn = ht; at = h + ht * Vector3.up * .10f; } else HandPose(1, hands[1].position, hands[1].rotation, out at, out turn);
                var root = (Transform)Get(f.Rig, "Root"); root.SetPositionAndRotation(at, turn); Set(f.Rig, "Light", Color.Lerp((Color)Call(Get(stageRun, "Floor"), "LightAt", at), Color.white, .25f)); Call(f.Rig, "Step", dt);
            }
        }
    }
}
#endif
