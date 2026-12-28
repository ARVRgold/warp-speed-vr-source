#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using System.Text;
using UnityEngine;
using Ashfall.Core;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed.Pit;

namespace Ashfall.Editor.Playable
{
    // THE PIT by name (its classes are internal), what happens at which second, your hands when nobody fights, and the friends.
    public static partial class V030Trailer
    {
        static readonly Dictionary<string, Type> pitTypes = new Dictionary<string, Type>();
        static Type PitType(string name) { Type t; if (!pitTypes.TryGetValue(name, out t)) { t = typeof(PitTest).Assembly.GetType("Ashfall.Integration.Playable.Speed.Pit." + name); if (t == null) throw new TypeLoadException(name); pitTypes[name] = t; } return t; }
        /// <summary>Calls a method by name; parameters that are left out get their defaults.</summary>
        static object Call(object of, string name, params object[] with)
        {
            for (var t = of as Type ?? of.GetType(); t != null; t = t.BaseType) foreach (var m in t.GetMethods(Any | BindingFlags.DeclaredOnly))
                {
                    if (m.Name != name) continue; var p = m.GetParameters(); if (p.Length < with.Length) continue; bool fits = true; for (int i = 0; i < p.Length && fits; i++) fits = i < with.Length ? with[i] == null ? !p[i].ParameterType.IsValueType || Nullable.GetUnderlyingType(p[i].ParameterType) != null : p[i].ParameterType.IsInstanceOfType(with[i]) : p[i].HasDefaultValue; if (!fits) continue;
                    var all = new object[p.Length]; for (int i = 0; i < p.Length; i++) all[i] = i < with.Length ? with[i] : p[i].DefaultValue is DBNull || p[i].DefaultValue == null && p[i].ParameterType.IsValueType ? Activator.CreateInstance(p[i].ParameterType) : p[i].DefaultValue; return m.Invoke(of is Type ? null : of, all);
                }
            throw new MissingMethodException((of as Type ?? of.GetType()).Name, name);
        }

        // ---- what the crawl says: every sound with its place, every blow, every fall (for the sound of the cut)
        static readonly List<string> heard = new List<string>(); static int pitAmmo;
        static void PitListen()
        {
            Set(stageRun, "Shown", null); heard.Clear(); Set(Get(stageRun, "Sound"), "Heard", (Action<string, Vector3>)PitHeard); Join("Killed", "PitKilled"); Join("Damaged", "PitDamaged");
        }
        static void Join(string field, string method) { var f = stageRun.GetType().GetField(field, Any); var d = Delegate.CreateDelegate(f.FieldType, typeof(V030Trailer).GetMethod(method, Any)); f.SetValue(stageRun, Delegate.Combine((Delegate)f.GetValue(stageRun), d)); }
        static void PitHeard(string name, Vector3 at) { if (!rolling || told == null) return; if (at == Vector3.zero) { heard.Add("snd " + clock.ToString("0.000") + " " + name + " 0 0"); return; } var v = eye.transform.InverseTransformPoint(at); heard.Add("snd " + clock.ToString("0.000") + " " + name + " " + v.magnitude.ToString("0.0") + " " + (v.magnitude < .3f ? 0f : v.x / v.magnitude).ToString("0.00")); }
        static void PitKilled(object foe, int by) { heard.Add("kill " + clock.ToString("0.000") + " " + Get(foe, "Kind") + " by " + by); }
        static void PitDamaged(object foe, float amount, int by) { heard.Add("hit " + clock.ToString("0.000") + " " + Get(foe, "Kind") + " " + amount.ToString("0") + " by " + by); }
        static void PitTell()
        {
            int ammo = loop.Gameplay.HasWeapon ? loop.Gameplay.Ammo : -1; if (rolling && ammo >= 0 && ammo < pitAmmo) heard.Add("gun " + clock.ToString("0.000") + " " + loop.Gameplay.ActiveWeaponId); pitAmmo = ammo;
            if (rolling && told != null) foreach (string s in heard) told.WriteLine(s); heard.Clear();
        }
        static string PitWho() { var t = new StringBuilder(); t.Append(Get(walker, "Doing")).Append(" at ").Append((PitFeet - PitHome).ToString("0.0")).Append(" room ").Append(Get(Get(stageRun, "Script"), "RoomNow")).Append(" foes"); foreach (object f in PitFoes) t.Append(' ').Append(Get(f, "Kind")).Append(PitDead(f) ? "(dead)" : "").Append(':').Append(Get(Get(f, "Rig"), "Action") ?? Get(Get(f, "Rig"), "Base")).Append(((Vector3)Get(f, "Pos") - PitHome).ToString("0.0")); return t.ToString(); }
        static string PitState()
        {
            var t = new StringBuilder(clock.ToString("0.00")); t.Append(" eye ").Append((eye.transform.position - PitHome).ToString("0.0")).Append(" me ").Append((PitFeet - PitHome).ToString("0.0")).Append(' ').Append(Get(walker, "Doing")); foreach (object f in PitFoes) { var v = eye.WorldToViewportPoint((Vector3)Get(f, "Middle")); t.Append(" | ").Append(Get(f, "Kind")).Append(PitDead(f) ? "+" : "").Append(' ').Append(Get(Get(f, "Rig"), "Action") ?? Get(Get(f, "Rig"), "Base")).Append(' ').Append(v.x.ToString("0.00")).Append(',').Append(v.y.ToString("0.00")).Append(' ').Append(v.z.ToString("0.0")); } return t.ToString();
        }

        /// <summary>"" now; near:kind:3 one stands so close; act:kind:tell_leap one begins this clip (act:kind:tell any warning); kills:2; alive:3; sec:4.</summary>
        static bool PitReady(string wait)
        {
            if (wait == "") return true; foreach (string one in wait.Split(';')) { var p = one.Split(':'); bool ok = false; switch (p[0]) {
                    case "near": { var f = PitNearest(p[1]); ok = f != null && PitFlat((Vector3)Get(f, "Pos") - PitFeet).magnitude < float.Parse(p[2], C); break; }
                    case "act": foreach (object f in PitFoes) if (!PitDead(f) && (p[1] == "*" || (string)Get(f, "Kind") == p[1]) && ((string)Get(Get(f, "Rig"), "Action") ?? "").StartsWith(p[2], StringComparison.Ordinal) && (float)Get(Get(f, "Rig"), "ActionTime") < .1f) ok = true; break;
                    case "is": foreach (object f in PitFoes) if (!PitDead(f) && (string)Get(f, "Kind") == p[1] && Get(f, "Mood").ToString().Contains(p[2])) ok = true; break;
                    case "alive": ok = (int)Get(stageRun, "Alive") >= int.Parse(p[1]); break;
                    case "room": ok = (int)Get(Get(stageRun, "Script"), "RoomNow") == int.Parse(p[1]); break;
                    case "sec": ok = since > float.Parse(p[1], C); break; } if (!ok) return false; } return true;
        }

        // ---- cues: "2.5 spawn oddsock foe1 180 2 1" two and a half seconds after the room was set up; "r1.2 ..." so long after the film began to roll
        static void PitCues() { PitMoving(Time.deltaTime); cueAt = Run(cuesOnce, cueAt, since); if (rolling) cueRolled = Run(cuesRolling, cueRolled, clock); }
        static int Run(List<string> list, int next, float now) { while (next < list.Count && now >= float.Parse(list[next].Split(' ')[0], C)) PitCue(list[next++].Split(' ')); return next; }
        static float F(string[] w, int i, float or) { return i < w.Length ? float.Parse(w[i], C) : or; }
        static void PitCue(string[] w)
        {
            float yaw; switch (w[1])
            {
                case "spawn": { var at = Spot(w[3], out yaw); if (w.Length > 4 && w[4] != "-") yaw = w[4] == "me" ? Mathf.Atan2(PitFeet.x - at.x, PitFeet.z - at.z) * Mathf.Rad2Deg : float.Parse(w[4], C); if (Call(stageRun, "Spawn", w[2], at, yaw, (int)F(w, 5, 0), (int)Get(Get(stageRun, "Script"), "RoomNow"), F(w, 6, 1f), F(w, 7, 1f) > 0f) == null) Note(shot.id + ": no foe " + w[2]); break; }
                case "act": foreach (object f in PitFoes) if ((string)Get(f, "Kind") == w[2]) Call(f, "Act", w[3], F(w, 4, 1f), F(w, 5, 0f) > 0f); break;
                case "still": foreach (object f in PitFoes) if (w.Length < 3 || (string)Get(f, "Kind") == w[2]) Call(f, "Rethink", PitStill()); break;
                case "stun": foreach (object f in PitFoes) if ((string)Get(f, "Kind") == w[2]) Call(f, "Stun", F(w, 3, 2f)); break;
                case "kill": foreach (object f in new ArrayList(PitFoes)) if (w.Length < 3 || (string)Get(f, "Kind") == w[2]) Call(stageRun, "Kill", f, 0, PitFlat((Vector3)Get(f, "Pos") - PitFeet).normalized * 5f + Vector3.up * 2f); break;
                case "health": foreach (object f in PitFoes) if ((string)Get(f, "Kind") == w[2]) Set(f, "Hp", (float)Get(f, "Most") * F(w, 3, 1f)); break;
                case "clear": Call(stageRun, "ClearFoes"); break;
                case "hold": Call(Get(stageRun, "Script"), "Hold"); break;
                case "put": { var at = Spot(w[3], out yaw); Call(Get(stageRun, "Items"), "Put", w[2], at, F(w, 4, yaw), F(w, 5, 0f) > 0f); break; }
                case "place": { var at = Spot(w[2], out yaw); Call(you, "Place", at, F(w, 3, yaw)); break; }
                case "door": Call(Get(stageRun, "Floor"), "SetDoor", Call(Get(stageRun, "Floor"), "FindDoor", w[2]), F(w, 3, 1f) > 0f, stageRun); break;
                case "dim": Set(Get(stageRun, "Floor"), "Dim", F(w, 2, 1f)); break;
                case "tell": Call(Get(stageRun, "Script"), "Tell", w[2], (int)F(w, 3, 0), (int)F(w, 4, 0), w.Length > 5 && w[5] != "-" ? Spot(w[5], out yaw) : Vector3.zero, w.Length > 6 ? w[6] : ""); break;
                case "walk": PitWalks(w[2]); break;
                case "look": pit.look = w[2]; break;
                case "hands": pit.hands = w[2] == "-" ? "" : w[2]; break;
                case "strike": Strike(w.Length > 2 ? w[2] : "down", F(w, 3, 1f)); break;
                case "fire": filmFire = F(w, 2, 1f) > 0f; pulse = 0f; break;
                case "friend": FilmFriendCue(w); break;
                case "confetti": Call(Get(stageRun, "Fx"), "Confetti", Spot(w[2], out yaw), (int)F(w, 3, 40f), F(w, 4, 4f)); break;
                case "five": five = 0f; break; // your half of a high five; it lands .50 s later. The friend's: "friend 0 does five" at the same moment
                case "low": lowTo = F(w, 2, 0f); lowRate = F(w, 3, 0f) > 0f ? Mathf.Abs(lowTo - low) / F(w, 3, 1f) : 99f; if (F(w, 3, 0f) <= 0f) low = lowTo; break; // "low 1.1" on the floor at once, "low 0 .5" up again in half a second
                case "reach": reachTo = F(w, 2, 1f); break;
                case "pop": Call(Get(stageRun, "Fx"), "Pop", Bit(w[2]), FxAt(w[3]), F(w, 4, .1f), F(w, 5, .6f), F(w, 6, .2f), w.Length > 7 && ColorUtility.TryParseHtmlString("#" + w[7], out var ink) ? ink : Color.white); break;
                case "burst": Call(Get(stageRun, "Fx"), "Burst", Bit(w[2]), FxAt(w[3]), (int)F(w, 4, 12f), F(w, 5, 3f), F(w, 6, .2f), F(w, 7, .6f), w.Length > 8 && ColorUtility.TryParseHtmlString("#" + w[8], out var ink2) ? ink2 : Color.white, F(w, 9, 3f)); break;
                case "sound": heard.Add("snd " + clock.ToString("0.000") + " " + w[2] + " " + F(w, 3, 1f).ToString("0.0") + " 0.00"); break;
                case "face": foreach (object f in PitFoes) if ((string)Get(f, "Kind") == w[2]) { var d = PitFlat((w[3] == "me" ? PitFeet : Spot(w[3], out yaw)) - (Vector3)Get(f, "Pos")); Call(f, "FaceNow", Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg); } break;
                case "aimat": foreach (object f in PitFoes) if ((string)Get(f, "Kind") == w[2]) Set(f, "Aim", w[3] == "me" ? PitFeet + Vector3.up * F(w, 4, 1.2f) : Spot(w[3], out yaw) + Vector3.up * F(w, 4, 0f)); break;
                case "move": foreach (object f in PitFoes) if ((string)Get(f, "Kind") == w[2]) { var goal = Spot(w[3], out yaw); pitMoves.RemoveAll(m => m.Foe == f); pitMoves.Add(new PitMove { Foe = f, From = (Vector3)Get(f, "Pos"), To = goal, For = Mathf.Max(.01f, F(w, 4, .01f)), High = F(w, 5, 0f), Ease = F(w, 6, 1f) > 0f }); } break;
                case "hurt": foreach (object f in new ArrayList(PitFoes)) if ((string)Get(f, "Kind") == w[2]) FilmHurt(f, F(w, 3, 40f), w.Length > 4 && w[4] != "-" ? (Vector3)Call(Get(f, "Rig"), "Point", w[4]) : (Vector3)Get(f, "Middle"), loop.Rig.Head.transform.forward, you, F(w, 5, 6f)); break;
                case "prefer": Set(walker, "Prefer", w[2] == "-" ? null : w[2]); break;
                default: Note(shot.id + ": what is " + w[1]); break;
            }
        }
        /// <summary>A place for sparks: any place, "five", or a point of a foe ("bighush/mouth").</summary>
        static Vector3 FxAt(string where) { Vector3 at; float yaw; return where == "five" ? fiveAt : where.IndexOf('/') > 0 && !char.IsDigit(where[0]) && PitAim(where, out at) ? at : Spot(where, out yaw); }
        sealed class PitMove { public object Foe; public Vector3 From, To; public float For, High, Age; public bool Ease; } static readonly List<PitMove> pitMoves = new List<PitMove>();
        /// <summary>Foes that go where the film wants them ("r1 move angler 0,2,4 1.2"): from their place, in so many seconds, over an arc.</summary>
        static void PitMoving(float dt) { for (int i = pitMoves.Count - 1; i >= 0; i--) { var m = pitMoves[i]; m.Age += dt; float k = Mathf.Clamp01(m.Age / m.For), e = m.Ease ? Mathf.SmoothStep(0, 1, k) : k; Set(m.Foe, "Pos", Vector3.Lerp(m.From, m.To, e) + Vector3.up * (4f * m.High * k * (1f - k))); if (k >= 1f) pitMoves.RemoveAt(i); } }
        static IEnumerator PitStill() { while (true) yield return null; }

        /// <summary>fight: it fights; stand: it stands and looks at `look`; go:place walks there; story: it plays the room like a player.</summary>
        static void PitWalks(string how) { float yaw; bool stands = how == "stand"; Set(walker, "Frozen", stands); Set(walker, "Fights", how == "fight" || how == "story"); Set(walker, "Heartless", true); Set(walker, "Go", how.StartsWith("go:") ? (object)Spot(how.Substring(3), out yaw) : how == "fight" ? (object)PitFeet : null); pit.walker = how; }

        static float handTime;
        static void PitHands()
        {
            if (pit.clad) foreach (object tin in PitFoes) { float lead = (float)Get(tin, "Lead"); if (lead > 0f) { Set(tin, "Clad", true); Set(tin, "lead", lead * (float)Get(tin, "Most") * 11f); } } // bulletproof all the time
            if (pit.hide.Contains("wristband")) { var fx = Get(stageRun, "Fx"); var band = Get(you, "bands") as Delegate; if (band != null) Set(fx, "Extra", Delegate.Remove((Delegate)Get(fx, "Extra"), band)); } // the beat band at your wrist (PitBeat.cs)
            if (pit.heal) { loop.Gameplay.ApplyPlayerGain(100f, 0f); Set(you, "InkFor", Mathf.Min((float)Get(you, "InkFor"), 0f)); } handTime += Time.deltaTime;
            var rig = loop.Rig; var head = rig.Head.transform; if (pit.walker != "stand") return; Vector3 at; if (pit.look != "" && PitAim(pit.look, out at)) { var d = at - head.position; if (d.sqrMagnitude > .04f) Set(walker, "look", Vector3.Slerp((Vector3)Get(walker, "look"), d.normalized, 1f - Mathf.Exp(-7f * Time.deltaTime))); }
            var f = PitFlat(head.forward).normalized; if (f.sqrMagnitude < .5f) return; var q = Quaternion.LookRotation(f); float b = Mathf.Sin(handTime * 2.1f) * .012f;
            for (int i = 0; i < 2; i++)
            {
                float s = i == 0 ? -1f : 1f; Vector3 off, up, way; switch (pit.hands) // off: from the head, in the frame of the body
                {
                    case "palms": off = new Vector3(s * .16f, -.13f + b, .44f); way = new Vector3(-s * .18f, .32f, 1f); up = new Vector3(s * .25f, 1f, -.35f); break; // two empty hands, held up to the light
                    case "guard": off = new Vector3(s * .16f, -.2f + b * s, .4f); way = new Vector3(-s * .25f, .35f, 1f); up = new Vector3(-s * .5f, 1f, 0f); break;
                    case "low": off = new Vector3(s * .28f, -.72f, .12f); way = new Vector3(0f, -.6f, 1f); up = new Vector3(0f, 1f, .6f); break;
                    default: off = new Vector3(s * .24f, -.44f + b, .34f); way = new Vector3(-s * .12f, .05f, 1f); up = Vector3.up; break;
                }
                var t = i == 0 ? rig.Left : rig.Right; way = q * way.normalized; up = q * up.normalized; t.SetPositionAndRotation(head.position + q * off, Quaternion.LookRotation(Vector3.ProjectOnPlane(way, up).normalized, up) * Quaternion.Inverse(R23TrackedGripPose.LocalRotation));
            }
        }

        // ---- friends: a stand-in of the crawl's own tests fights (PitPuppet with PitPilot: real rules, real blows), and the body a friend's headset would show follows it
        sealed class Friend { public object Body, Pilot, Rig; public string Held = "", Tool = ""; public int Style, Side; public R24LanRemoteAvatar Avatar; public Vector3 Post, LookAt; public float Tether, Swing = -1f, Next, Yaw, Beat; public bool Came; public Actor Act; }
        static readonly List<Friend> friends = new List<Friend>();
        static void PitFriendsGone()
        {
            foreach (var f in friends) { if (f.Avatar != null) UnityEngine.Object.DestroyImmediate(f.Avatar.gameObject); if (f.Rig != null) Call(f.Rig, "Dispose"); if (stageRun != null) ((IList)Get(stageRun, "Bodies")).Remove(f.Body); } friends.Clear();
        }
        /// <summary>"36 axe foe2 1.5": outfit number, what it carries, where it stands, how far it may leave that place (0: anywhere).</summary>
        static void PitFriendsCome(string[] list)
        {
            foreach (string row in list)
            {
                var w = row.Split(' '); var f = new Friend { Style = int.Parse(w[0]), Tool = w[1], Beat = friends.Count * 1.7f }; f.Body = Activator.CreateInstance(PitType("PitPuppet"), true); Call(stageRun, "Add", f.Body); f.Pilot = PitType("PitPilot").GetConstructors(Any)[0].Invoke(new object[] { f.Body, .85f, 40 + friends.Count * 7 }); if (f.Tool != "fists") Call(f.Pilot, "Take", f.Tool); Call(f.Pilot, "Save"); friends.Add(f);
            }
        }
        static void PitFriends(float dt)
        {
            if (friends.Count == 0) return; for (int n = 0; n < friends.Count; n++)
            {
                var f = friends[n]; var body = f.Body; if (!f.Came) { f.Came = true; var w = pit.friends[n].Split(' '); if (w.Length > 2) { float yaw; f.Post = Spot(w[2], out yaw); f.Tether = F(w, 3, 0f); Call(body, "Place", f.Post, yaw); } else f.Post = (Vector3)Get(body, "Feet"); if (w.Length > 4) f.Act = new Actor { Does = w[4], Look = w.Length > 5 ? w[5] : "foe" }; }
                if (f.Act != null) { FilmFriend(f, n, dt); continue; }
                Set(body, "Health", 100f); Set(body, "Down", false); var feet = (Vector3)Get(body, "Feet"); if (f.Tether > 0f) { var away = PitFlat(feet - f.Post); if (away.magnitude > f.Tether) { feet = new Vector3(f.Post.x, feet.y, f.Post.z) + away.normalized * f.Tether; Set(body, "Head", (Vector3)Get(body, "Head") + feet - (Vector3)Get(body, "Feet")); Set(body, "Feet", feet); } }
                var head = (Vector3)Get(body, "Head"); var look = (Vector3)Get(body, "Look"); float goal = Mathf.Atan2(look.x, look.z) * Mathf.Rad2Deg; f.Yaw = f.Avatar == null ? goal : Mathf.LerpAngle(goal, f.Yaw, Mathf.Exp(-9f * dt)); var q = Quaternion.Euler(0, f.Yaw, 0); f.Beat += dt; string held = (string)Get(f.Pilot, "Held");
                // Its hands: up when it waits, forward when it strikes (the pilot's own clock says when).
                float next = (float)Get(f.Pilot, "next"); var target = Get(f.Pilot, "target"); if (next > f.Next + .05f && f.Next <= .05f) { f.Swing = 0f; f.Side = 1 - f.Side; } f.Next = next; if (f.Swing >= 0f && (f.Swing += dt) > .5f) f.Swing = -1f; if (target != null) f.LookAt = (Vector3)Get(target, "Middle"); else f.LookAt = head + look * 2f;
                Vector3 r = q * Vector3.right, fwd = q * Vector3.forward; var hands = new Vector3[2]; var turns = new Quaternion[2]; for (int i = 0; i < 2; i++) { float s = i == 0 ? -1f : 1f; hands[i] = head + r * (s * .2f) + fwd * .34f + Vector3.down * (.34f + .015f * Mathf.Sin(f.Beat * 5f + i)); turns[i] = Quaternion.LookRotation((fwd + Vector3.up * .5f).normalized, Vector3.up); }
                bool song = held == "hotsauce" || held == "theremin"; var from = head + Vector3.down * .24f + r * .19f; var d = (f.LookAt - from).normalized; if (held == "") { if (f.Swing >= 0f) { int i = f.Side; var way = (f.LookAt - hands[i]).normalized; float k = f.Swing < .09f ? f.Swing / .09f : Mathf.Max(0f, 1f - (f.Swing - .09f) / .25f); hands[i] += way * .5f * k; turns[i] = Quaternion.LookRotation(way, Vector3.up); } }
                else if (song) { hands[1] = from + d * .45f; turns[1] = Quaternion.LookRotation(Vector3.ProjectOnPlane(d, Vector3.up).sqrMagnitude > .01f ? d : fwd, Vector3.up); if (held == "theremin") { hands[0] = head + Vector3.down * .24f - r * .12f + d * .5f; turns[0] = turns[1]; } }
                else { float s = f.Swing < 0f ? 0f : f.Swing, k = f.Swing < 0f ? 0f : s < .06f ? 0f : s < .2f ? Mathf.SmoothStep(0f, 1f, (s - .06f) / .14f) : Mathf.Max(0f, 1f - (s - .2f) / .3f); Vector3 upAt = from + r * .16f + Vector3.up * .14f + fwd * .16f, upTo = (Vector3.up * .9f - fwd * .3f + r * .3f).normalized, downAt = from + d * .5f - r * .12f, downTo = (d - Vector3.up * .22f - r * .25f).normalized; hands[1] = Vector3.Lerp(upAt, downAt, k); var up = Vector3.Slerp(upTo, downTo, k); turns[1] = Quaternion.LookRotation(Vector3.Cross(r, up), up); if (held == "axe") { hands[0] = hands[1] - up * .24f; turns[0] = turns[1]; } }
                // The thing it carries (guns stay with the game's own presentation: friends in this film carry the crawl's things).
                if (held != f.Held) { if (f.Rig != null) Call(f.Rig, "Dispose"); f.Rig = null; f.Held = held; var model = held == "" || held.StartsWith("gun:") ? null : Call(stageRun, "Prop", held); if (model != null) f.Rig = PitType("PitRig").GetConstructors(Any)[0].Invoke(new object[] { model, ((Component)stage).transform, "Friend's " + held, 0 }); }
                if (f.Rig != null) { var root = (Transform)Get(f.Rig, "Root"); root.SetPositionAndRotation(hands[1], turns[1]); Set(f.Rig, "Light", Color.Lerp((Color)Call(Get(stageRun, "Floor"), "LightAt", hands[1]), Color.white, .25f)); Call(f.Rig, "Step", dt); if (song && f.Swing >= 0f) Call(PitType("PitTool"), "FriendUses", stageRun, body, held, hands[1], turns[1]); }
                var way2 = Quaternion.LookRotation(look.sqrMagnitude > .01f ? look : fwd); var back = Quaternion.Inverse(R23TrackedGripPose.LocalRotation); var speed = (Vector3)Get(body, "Velocity"); if (speed.magnitude > 9f) speed = Vector3.zero;
                var pose = new R24LanPose("menu", f.Style, 15, T(feet, q), T(head, way2), T(hands[0], turns[0] * back * R23TrackedGripPose.GloveLocalRotation(0)), T(hands[1], turns[1] * back * R23TrackedGripPose.GloveLocalRotation(1)), new Float3(speed.x, speed.y, speed.z), 1f, 1f);
                if (f.Avatar == null) { f.Avatar = new GameObject("Trailer friend " + n).AddComponent<R24LanRemoteAvatar>(); f.Avatar.Initialize("trailer-friend-" + n, "", loop.Rig.Head, pose); } else f.Avatar.Receive(pose); if (f.Avatar.Failure != null) { Note("friend " + n + ": " + f.Avatar.Failure); f.Style = 0; }
            }
        }
        static R24LanTransform T(Vector3 p, Quaternion q) { q.Normalize(); return new R24LanTransform(new Float3(p.x, p.y, p.z), new R24LanRotation(q.x, q.y, q.z, q.w)); }
    }
}
#endif
