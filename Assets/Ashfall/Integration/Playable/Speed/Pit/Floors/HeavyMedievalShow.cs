#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>What every machine does by itself on this floor: ladders that stand and fall, the quiet carpet, the string between his teeth, who comes to listen, light. The host only says when.</summary>
    internal sealed partial class HeavyMedieval
    {
        static readonly Color gold = new Color(1f, .82f, .25f), green = new Color(.35f, 1f, .45f), red = new Color(1f, .22f, .3f), pink = new Color(1f, .35f, .7f);
        bool drawing; Vector3? point; float dimTo = 1f, dimBy = 9f, veil, veilTo, veilBy = 1f, gazeFor, party, fire; bool white; Vector3 gazeAt; readonly List<GameObject> solids = new List<GameObject>(); string tune = ""; float tuneAt;

        void Clean() { veil = veilTo = 0f; Tidy(); }
        /// <summary>Nothing of the last room lives on.</summary>
        void Tidy()
        {
            point = null; dimTo = 1f; dimBy = 9f; grab = 0; share = 0f; gazeFor = 0f; party = 0f; NoCart(); Saddle(0, 0); foreach (var l in lads) l.Rig?.Dispose(); lads.Clear(); foreach (var r in listeners) r.Dispose(); listeners.Clear(); passes?.Dispose(); passes = null; foreach (var g in solids) Gone_(g); solids.Clear(); carpet = false; loose = 0f; stringOn = false; Run.Archery.Clear(); Run.Archery.Hooked = null; for (int i = 0; i < 4; i++) { pilotAt[i] = -1; clinked[i] = 0f; }
            TollTroll.Asks = false; SirRender.Reached = 0; ElfEsteem.Down = false; Catapult.Burned = 0; FuseAmp.Live = 0; HoardRock.Asleep = false; AxeOfAxesLoud(false); if (!drawing) { drawing = true; if (!Run.Quiet) Run.Fx.Extra += Draw; }
        }
        bool laned; /// <summary>Unseen walls that stand across a way (the door 06 to 07, both ends of the bridge in 04) end beside it here. Every machine, once.</summary>
        void Lanes()
        {
            RaycastHit hit; if (Physics.Raycast(PitStage.Home + new Vector3(4.35f, -3f, 143.55f), Vector3.down, out hit, 3f, 1, QueryTriggerInteraction.Ignore) && hit.collider is BoxCollider bridge) Lane(bridge.transform.TransformPoint(bridge.center), bridge.transform.rotation, bridge.size.x * .5f, bridge.size.z * .5f + .6f);
            foreach (var d in Run.Floor.Doors) Lane(d.At, Quaternion.Euler(0f, d.Yaw, 0f), d.Wide * .5f, 1.2f);
        }
        static void Lane(Vector3 mid, Quaternion turn, float half, float reach)
        {
            Vector3 way = turn * Vector3.forward, side = turn * Vector3.right; foreach (var c in Physics.OverlapBox(mid + Vector3.up * 1.2f, new Vector3(half - .05f, .5f, reach), turn, 1 << World.R23PlayableMap.PlayerOnlyLayer, QueryTriggerInteraction.Ignore))
            {
                var w = c as BoxCollider; if (w == null || Mathf.Min(w.size.x, w.size.z) > .7f) continue; int along = w.size.x > w.size.z ? 0 : 2; var axis = along == 0 ? w.transform.right : w.transform.forward; float k = Vector3.Dot(axis, side); if (Mathf.Abs(Vector3.Dot(axis, way)) > .95f || Mathf.Abs(k) < .05f) continue; /* a railing goes along */
                float off = Vector3.Dot(w.transform.TransformPoint(w.center) - mid, side), end = w.size[along] * .5f, a = (-half - off) / k, b = (half - off) / k, low = Mathf.Min(a, b), high = Mathf.Max(a, b); if (low <= -end && high >= end) { w.enabled = false; continue; } if (low >= end || high <= -end) continue;
                Vector3 at = w.center, size = w.size; bool used = false; for (int i = 0; i < 2; i++) { float from = i == 0 ? -end : high, to = i == 0 ? low : end; if (to - from < .1f) continue; var part = used ? w.gameObject.AddComponent<BoxCollider>() : w; used = true; var p = at; p[along] += (from + to) * .5f; var s = size; s[along] = to - from; part.center = p; part.size = s; }
                if (!used) w.enabled = false; if (Quiet_) Debug.Log("REALM8 unseen wall cut at " + (mid - PitStage.Home).ToString("0.0") + ": " + (end * 2f).ToString("0.0") + " m, open from " + low.ToString("0.0") + " to " + high.ToString("0.0"));
            }
        }
        static bool Quiet_ { get { return Application.isBatchMode; } }
        static void AxeOfAxesLoud(bool on) { Tools.AxeOfAxes.Loud = on; }
        bool Spot(string mark, out Vector3 at, out float yaw) { return Run.Floor.Mark(RoomNow, mark, out at, out yaw); }
        Vector3 Place(string mark) { Vector3 at; float yaw; return Run.Floor.Mark(RoomNow, mark, out at, out yaw) ? at : Run.Floor.Rooms[Mathf.Max(0, RoomNow)].Middle; }
        float Yaw(string mark) { Vector3 at; float yaw; Run.Floor.Mark(RoomNow, mark, out at, out yaw); return yaw; }
        protected override void Dim(float to, float seconds) { dimTo = to; dimBy = 1f / Mathf.Max(.1f, seconds); }
        static void Gone_(GameObject g) { if (g == null) return; g.SetActive(false); UnityEngine.Object.Destroy(g); }
        GameObject Box(Vector3 middle, float yaw, Vector3 size) { var g = new GameObject("Realm solid"); g.layer = 0; g.transform.SetParent(Run.Stage, false); g.transform.SetPositionAndRotation(middle, Quaternion.Euler(0, yaw, 0)); g.AddComponent<BoxCollider>().size = size; solids.Add(g); return g; }
        PitFoe Named(int id) { foreach (var f in Run.Foes) if (f.Id == id) return f; return null; } HoardRock Him { get { foreach (var f in Run.Foes) if (!f.Dead && f.Brain is HoardRock h) return h; return null; } }

        internal override void Perform(string word, int a, int b, Vector3 v, string text)
        {
            if (word == "room" && a != RoomNow) Tidy(); if (word == "goal" || word == "slam") { text = Keys(text); if (Run.Quiet) Debug.Log("REALM8 " + (RoomNow < 0 ? "" : Here) + " " + BeatSeconds.ToString("0") + " s: " + word + " " + text + " | alive " + Run.Alive); } if (word == "cue") { tune = text; tuneAt = Run.Clock; } base.Perform(word, a, b, v, text); if (dragon != null && dragon.Hears(word, a, b, v, text)) return; switch (word)
            {
                case "point": point = a != 0 ? v : (Vector3?)null; break;
                case "lift": if (a >= 0 && a < Run.Bodies.Count && Run.Bodies[a].Owned && Run.Bodies[a].Standing) Run.Bodies[a].Place(v + new Vector3((a % 2) * .7f, .1f, (a / 2) * .7f), b); break;
                case "grab": Grab(a, b, v, text); break;
                case "pulled": share = a / 1000f; Tug(b); break;
                case "base": { int cut = text.IndexOf('|'); Prop p; if (props.TryGetValue(text.Substring(0, cut), out p) && p.Rig != null) { p.Rig.SetBase(text.Substring(cut + 1), .5f); p.Rig.Release(.4f); } break; }
                case "look": gazeAt = v; gazeFor = a / 10f; break;
                case "fireworks": party = 9f; break;
                case "veil": veilTo = a / 100f; white = b != 0; veilBy = 1f / Mathf.Max(.05f, v.x); break;
                case "zip": if (a < 0) { Run.Archery.Lines.Clear(); break; } foreach (var h in Run.Archery.Hooks) if (h.Index == a) h.Done = true; Run.Archery.Span(Place("deck" + a) + Vector3.up * 1.8f + Ahead_("deck" + a, "hook" + a) * .5f, Place("hook" + a) + Vector3.down * 1f); break;
                case "f8hook": Run.Archery.Hooks.Clear(); if (a > 0) { Run.Archery.Hooks.Add(new PitArchery.Hook { Index = a, At = Place("hook" + a), From = Place("deck" + a) + Vector3.up * 1.8f }); } break;
                case "f8lad": if (a >= 0 && a < lads.Count) Ladder(lads[a], b, v.x); break;
                case "f8lads": MakeLadders(a); break;
                case "f8cart": if (a == 0) NoCart(); else if (a == 1) MakeCart(b); else if (a == 2 && cart != null) { cart.Rolls = true; if (Run.Host) cart.Speed = .5f; } break;
                case "f8ride": if (cart != null && !Run.Host) { cart.Rolls = v.y > 0f; cart.Speed = a / 100f; cart.GapTo = b / 100f; cart.Dist = Mathf.Abs(v.x - cart.Dist) > 5f ? v.x : Mathf.Lerp(cart.Dist, v.x, .3f); } break;
                case "f8jolt": Joltet(a); break;
                case "f8seat": Saddle(a, b); break;
                case "f8feed": foreach (var body in Run.Bodies) { if (!body.Owned || !body.Standing) continue; bool took = body.Take("ammo", null); if (body.Health < 72f) took |= body.Take("soda", null); if (took) { Run.Sound.Play("pickup_ammo", body.Chest, 1f); if (!Run.Quiet) Run.Fx.Burst(PitBit.Star, body.Chest + PitNav.Flat(body.Look).normalized * .7f + Vector3.down * .3f, 8, 2f, .1f, .5f, new Color(1f, .85f, .2f)); } } break;
                case "f8live": FuseAmp.Live = a; break;
                case "f8act": { var f = Named(a); if (f != null && f.Brain is HoardRock h) h.Become(b); break; }
                case "f8blob": { var f = Named(a); if (f != null && !f.Dead && f.Brain is HoardRock h) h.Blob(v); break; }
                case "f8coin": Him?.Coin(v, a / 100f, b == 1); break;
                case "f8carpet": carpet = a != 0; break;
                case "f8clink": Clinked(a, v); break;
                case "f8pass": Pass_(v, a); break;
                case "f8string": stringOn = a > 0; if (a == 2) loose = .01f; break;
                case "f8crowd": Listen(a); break;
                case "f8axe": AxeOfAxesLoud(a != 0); break;
                case "f8chord": Chorded(v); break;
            }
        }
        internal override void Asked(string word, int a, Vector3 v, string text, PitBody from)
        {
            base.Asked(word, a, v, text, from); switch (word)
            {
                case "pull": if (grab > 0 && share < 1f) { share = Mathf.Min(1f, share + a / 1000f); Tell("pulled", Mathf.RoundToInt(share * 1000f), from == null ? -1 : from.Index); } break;
                case "f8push": { int i = Mathf.RoundToInt(v.x); if (i < 0 || i >= lads.Count || lads[i].State != 2) break; var l = lads[i]; l.Push = Mathf.Min(1f, l.Push + a / 1000f); l.Since = 0f; if (l.Push >= 1f) { if (from != null) toppled++; Tell("f8lad", i, 3, new Vector3(1f, 0f, 0f)); } else Tell("f8lad", i, 2, new Vector3(l.Push, 0f, 0f)); break; }
                case "f8rein": dragon?.Heard(v, from); break;
                case "f8chord": chords++; Tell("f8chord", from == null ? 0 : from.Index, 0, v); break;
            }
        }
        int toppled, chords; Vector3 Ahead_(string from, string to) { return PitNav.Flat(Place(to) - Place(from)).normalized; }

        internal override void Frame(float dt)
        {
            base.Frame(dt); if (RoomNow < 0) return; if (!laned) { laned = true; Lanes(); } if (Run.Floor.Dim != dimTo) Run.Floor.Dim = Mathf.MoveTowards(Run.Floor.Dim, dimTo, dt * dimBy); veil = Mathf.MoveTowards(veil, veilTo, dt * veilBy); if (gazeFor > 0f) gazeFor -= dt; if (grab > 0) Hands_(dt); PushLadders(dt); Ladders(dt); Carting(dt); Flying(dt); Passing(dt); Listening(dt); Breathing(dt); Struck(dt); if (loose > 0f) loose += dt; if (Here == "03") foreach (string m in new[] { "fire1", "fire2", "fire3" }) Flame(m); else if (Here == "01") foreach (string m in new[] { "fire1", "fire2", "fire3" }) Flame(m); else if (Here == "04") foreach (string m in new[] { "fire1", "fire2" }) Flame(m); if (party > 0f) { party -= dt; Fireworks(dt); }
        }
        void Flame(string mark) { Vector3 at; float yaw; if (!Spot(mark, out at, out yaw)) return; foreach (var f in Run.Archery.Flames) if ((f - at).sqrMagnitude < .01f) return; Run.Archery.Flames.Add(at); }

        // ---------------------------------------------------------------- ladders

        /// <summary>One ladder at the wall: 0 not there, 1 comes up, 2 stands, 3 falls.</summary>
        sealed class Lad { public Vector3 At, Foot, Stone; public float Yaw, Push, Age, Since, Shown; public int State; public PitRig Rig; internal Vector3 Way { get { return Quaternion.Euler(0f, Yaw, 0f) * Vector3.forward; } } }
        readonly List<Lad> lads = new List<Lad>();
        void MakeLadders(int n) { foreach (var l in lads) l.Rig?.Dispose(); lads.Clear(); for (int i = 1; i <= n; i++) lads.Add(new Lad { At = Place("ladder" + i), Foot = Place("land" + i), Stone = Place("stone" + i), Yaw = Yaw("ladder" + i) }); }
        void Ladder(Lad l, int state, float push)
        {
            l.Push = push; if (state == l.State) return; l.State = state; l.Age = 0f; if (Run.Quiet) return; if (l.Rig == null) { var m = Run.Prop("ladder"); if (m == null) return; l.Rig = new PitRig(m, Run.Stage, "Ladder"); l.Rig.Root.SetPositionAndRotation(l.At, Quaternion.Euler(0f, l.Yaw, 0f)); l.Rig.Light = Run.Floor.LightAt(l.At + l.Way * 1.5f + Vector3.up); } l.Rig.Root.gameObject.SetActive(state != 0);
            if (state == 1) { l.Rig.Play("raise", 1f, true); Run.Sound.Play("board_rip", l.At, .7f); } else if (state == 2) { l.Rig.SetBase("shake"); l.Rig.Release(.2f); Run.Sound.Play("board_knock", l.At, 1f); } else if (state == 3) { l.Rig.Play("fall", 1f, true); Run.Sound.Play("board_rip", l.At, 1f); }
        }
        void Ladders(float dt)
        {
            for (int i = 0; i < lads.Count; i++)
            {
                var l = lads[i]; l.Age += dt; l.Since += dt; if (Run.Host && l.State == 2 && l.Push > 0f && l.Since > 2.6f) l.Push = Mathf.Max(0f, l.Push - dt * .12f); if (l.State == 3 && l.Age > 1.7f && l.Age - dt <= 1.7f && !Run.Quiet) { Run.Sound.Play("boom", l.Foot, .8f); Run.Fx.Dust(l.Foot + Vector3.up, 2.5f, new Color(1f, .85f, .6f, .8f)); Run.Shake(l.At, .5f); } if (l.State == 3 && l.Age > 3f) Ladder(l, 0, 0f); if (l.Rig == null || l.State == 0) continue;
                l.Shown = Mathf.MoveTowards(l.Shown, l.State == 2 ? l.Push : 0f, dt * 2.5f); if (l.State == 2) { if (l.Shown > .02f) l.Rig.Play("push", 0f, true, l.Shown * 1.2f, .05f); else if (l.Rig.Action == "push") l.Rig.Release(.2f); } l.Rig.Step(dt);
            }
        }
        /// <summary>Where this hand takes hold of a ladder.</summary>
        Vector3 Rung(Lad l, int hand) { Vector3 at; if (l.Rig != null && l.Rig.TryPoint(hand == 0 ? "handle1" : "handle2", out at)) return at; var side = Vector3.Cross(Vector3.up, l.Way) * (hand == 0 ? .34f : -.34f); return l.At + side + Vector3.up * .55f; }

        // ---------------------------------------------------------------- the quiet way

        /// <summary>When he breathes out nobody hears you. Seconds of the piece "snore" (32 s) in which he holds his breath.</summary>
        static readonly float[] hush = { 3.25f, 4f, 7.25f, 8f, 11.5f, 12f, 14f, 16f, 19.25f, 20f, 23.25f, 24f }; bool carpet; readonly float[] clinked = new float[4];
        float SnoreAt { get { return Run.Score != null && tune == "snore" && Run.Clock - tuneAt > .4f ? Mathf.Repeat(Run.Score.InLoop, 32f) : Mathf.Repeat(Run.Clock - tuneAt, 32f); } }
        /// <summary>Red now? left: until it changes.</summary>
        bool Hush(out float left) { float t = SnoreAt; for (int i = 0; i < hush.Length; i += 2) { float a = hush[i] - (hush[i + 1] - hush[i] < 1.4f ? .75f : 0f), b = hush[i + 1]; if (t >= a && t < b) { left = b - t; return true; } if (t < a) { left = a - t; return false; } } left = 32f - t + hush[0]; return false; }
        bool AtRest(Vector3 feet) { int n = Run.Floor.Marks(RoomNow, "rest"); for (int i = 1; i <= n; i++) if (PitNav.Flat(Place("rest" + i) - feet).magnitude < 1.4f) return true; return false; }
        void Clinked(int who, Vector3 at) { if (Run.Quiet) return; Run.Sound.Play("counter_bell", at, .8f); Run.Fx.Burst(PitBit.Star, at + Vector3.up * .15f, 12, 3.2f, .13f, .8f, gold, 7f); if (Me != null && who == Me.Index) { PitSelf.Buzz(0, .8f, .12f); PitSelf.Buzz(1, .8f, .12f); } }
        void DrawCarpet(PitFx fx)
        {
            float left; bool still = Hush(out left); float warn = !still && left < .7f ? .5f + .5f * Mathf.Sin(Run.Clock * 26f) : 0f; var ink = Color.Lerp(still ? red : green, gold, warn); int n = Run.Floor.Marks(RoomNow, "path"); for (int i = 1; i < n; i++)
            {
                Vector3 a = Run.OnFloor(Place("path" + i)) + Vector3.up * .035f, b = Run.OnFloor(Place("path" + (i + 1))) + Vector3.up * .035f; var way = b - a; float far = way.magnitude; way /= Mathf.Max(.01f, far); var s = Vector3.Cross(Vector3.up, way).normalized; int k = Mathf.Max(1, Mathf.RoundToInt(far / 1.2f)); for (int j = 0; j < k; j++) { float run = still ? .5f : Mathf.Repeat(Run.Clock * 1.4f, 1f); var c = Vector3.Lerp(a, b, (j + run) / k); if (still) { fx.Quad(c - s * .55f - way * .13f, c - s * .55f + way * .13f, c + s * .55f + way * .13f, c + s * .55f - way * .13f, PitBit.Streak, Fade(ink, .85f)); } else fx.Quad(c - s * .5f - way * .4f, c - s * .5f + way * .4f, c + s * .5f + way * .4f, c + s * .5f - way * .4f, PitBit.Chevron, Fade(ink, .85f * Mathf.Sin(run * Mathf.PI))); }
            }
            int rests = Run.Floor.Marks(RoomNow, "rest"); for (int i = 1; i <= rests; i++) { var at = Run.OnFloor(Place("rest" + i)) + Vector3.up * .05f; Flat(fx, at, 1.15f, PitBit.Ring, Fade(green, .9f)); }
            /* and once before the eyes: a lamp that is red or green, over the head of the sleeper */ { var at = Place("head") + Vector3.up * 2.4f; Face(fx, at, still ? .75f : .6f + .1f * Mathf.Sin(Run.Clock * 6f), PitBit.Disc, ink); Face(fx, at, 1f, PitBit.Ring, Fade(ink, .5f)); }
        }

        // ---------------------------------------------------------------- ASHLEY passes by, those who listen, the last string

        PitRig passes; Vector3 passAt, passTo; float passFor;
        /// <summary>She flies past, along the inside of the wall or over the bridge.</summary>
        void Pass_(Vector3 from, int yaw) { passes?.Dispose(); passes = null; passAt = from; passFor = 0f; passTo = from + Quaternion.Euler(0f, yaw, 0f) * Vector3.forward * 90f; if (Run.Quiet) return; var m = Run.Prop("ashley"); if (m == null) return; passes = new PitRig(m, Run.Stage, "ASHLEY passes"); passes.Root.SetPositionAndRotation(from, Quaternion.Euler(0f, yaw, 0f)); passes.SetBase("glide"); Run.Sound.Play("ashley_hic", from, 1f); }
        void Passing(float dt) { if (passes == null) return; passFor += dt; float k = passFor / 7f; if (k >= 1f) { passes.Dispose(); passes = null; return; } passes.Root.position = Vector3.Lerp(passAt, passTo, k) + Vector3.down * (Mathf.Sin(k * Mathf.PI) * 4f); passes.Light = Color.white; if ((int)(passFor / 1.4f) != (int)((passFor - dt) / 1.4f)) passes.Play(passes.Action == "fly" ? "glide" : "fly", 1f, true); passes.Step(dt); }

        readonly List<PitRig> listeners = new List<PitRig>(); static readonly string[] fans = { "sirrender", "elfesteem", "shortfuse", "treasurejest", "tolltroll", "sirrender", "spellingbee", "elfesteem", "shortfuse", "sirrender", "tolltroll", "treasurejest" };
        /// <summary>Everybody one has beaten tonight stands there and listens. 1: they come and stand; 2: they dance.</summary>
        void Listen(int how)
        {
            if (Run.Quiet) return; if (how == 0) { foreach (var r in listeners) r.Dispose(); listeners.Clear(); return; } if (listeners.Count == 0) { int marks = Run.Floor.Marks(RoomNow, "crowd"); for (int i = 0; i < marks * 2; i++) { PitModel m; if (!Run.FoeModels.TryGetValue(fans[i % fans.Length], out m)) continue; Vector3 at; float yaw; Spot("crowd" + (i / 2 + 1), out at, out yaw); at += Quaternion.Euler(0f, yaw, 0f) * new Vector3(i % 2 == 0 ? -1.1f : 1.1f, 0f, i % 2 * -.8f); var r = new PitRig(m, Run.Stage, "Listens " + i, i % 3 == 0 ? 0 : 0); r.Root.SetPositionAndRotation(at, Quaternion.Euler(0f, yaw, 0f)); r.Light = Run.Floor.LightAt(at + Vector3.up); listeners.Add(r); } } dances = how == 2;
        }
        bool dances; void Listening(float dt) { if (listeners.Count == 0) return; float beat = Run.Score == null || Run.Score.BeatSeconds < .1f ? .6f : Run.Score.BeatSeconds; for (int i = 0; i < listeners.Count; i++) { var r = listeners[i]; if (dances) { var p = r.Root.position; float hop = Mathf.Abs(Mathf.Sin((Run.Clock / beat + i % 2) * Mathf.PI * .5f)); p.y = Place("crowd1").y + hop * .28f; r.Root.position = p; if (!r.Busy && (int)(Run.Clock / (beat * 4f) + i * .37f) != (int)((Run.Clock - dt) / (beat * 4f) + i * .37f) && r.Model.Has("taunt")) r.Play("taunt", 1f, false); } r.Step(dt); } }

        bool stringOn; float loose; /// <summary>The last string: from the great harp to his teeth and on to the grip in your hands. Let go of, it jumps back and sings.</summary>
        void DrawString(PitFx fx)
        {
            Prop harp, grip; if (!props.TryGetValue("harp", out harp) || harp.Rig == null) return; Vector3 peg = harp.Rig.Point("peg"), foot = harp.Rig.Point("foot"); if (loose > 0f) { float swing = Mathf.Exp(-loose * 1.1f) * .9f; const int n = 14; var side = Vector3.Cross(peg - foot, Vector3.up).normalized; if (side.sqrMagnitude < .1f) side = Vector3.right; for (int s = 0; s < 2; s++) { var p = peg; for (int i = 1; i <= n; i++) { float k = i / (float)n; var q = Vector3.Lerp(peg, foot, k) + side * (Mathf.Sin(k * Mathf.PI) * swing * Mathf.Sin(Run.Clock * 46f) * (s == 0 ? 1f : -1f)); fx.Cord(p, q, .035f, Fade(gold, s == 0 ? 1f : .5f), Run.Eye); p = q; } } return; }
            var him = Him; if (him == null) return; var mouth = him.Me.Rig.Point("teeth"); Cord_(fx, peg, mouth, .5f); if (props.TryGetValue("grip", out grip) && grip.Rig != null) Cord_(fx, mouth, grip.Rig.Point("string"), .05f + .25f * (1f - share));
        }
        void Cord_(PitFx fx, Vector3 a, Vector3 b, float sag) { const int n = 10; var p = a; float hum = .02f * Mathf.Sin(Run.Clock * 60f); for (int i = 1; i <= n; i++) { float k = i / (float)n; var q = Vector3.Lerp(a, b, k) + Vector3.down * (Mathf.Sin(k * Mathf.PI) * sag) + Vector3.right * (hum * Mathf.Sin(k * Mathf.PI)); fx.Cord(p, q, .035f, gold, Run.Eye); p = q; } }

        // ---------------------------------------------------------------- the chord

        int strums; float chordAt = -9f; /// <summary>On his own machine: did somebody strum the AXE OF AXES?</summary>
        void Struck(float dt) { if (Here != "11" && flight != 3) { strums = 0; return; } var you = Me; var axe = you == null ? null : you.Tools.Tool as Tools.AxeOfAxes; if (axe == null) return; if (axe.Chords > strums && strums >= 0) Request("f8chord", 1, you.Chest + you.Look, "", you); strums = axe.Chords; }
        void Chorded(Vector3 at) { chordAt = Run.Clock; if (Run.Quiet) return; Run.Rattle = Mathf.Max(Run.Rattle, 1f); for (int i = 0; i < 4; i++) Run.Fx.Pop(PitBit.Ring, at, .5f + i * .6f, 9f + i * 5f, .8f + i * .15f, i % 2 == 0 ? pink : gold); Run.Fx.Burst(PitBit.Note, at + Vector3.up, 26, 8f, .35f, 1.8f, gold, -.3f); PitSelf.Buzz(0, 1f, .4f); PitSelf.Buzz(1, 1f, .4f); }

        // ---------------------------------------------------------------- drawing

        void Fireworks(float dt) { if (Run.Quiet || (fire -= dt) > 0f) return; fire = Run.Fx.R(.25f, .7f); var at = Run.Eye + new Vector3(Run.Fx.R(-22f, 22f), Run.Fx.R(8f, 18f), Run.Fx.R(24f, 40f)); var ink = Color.HSVToRGB(Run.Fx.R(0f, 1f), .55f, 1f); Run.Fx.Pop(PitBit.Star, at, 1f, 9f, .35f, Color.white); Run.Fx.Pop(PitBit.Ring, at, 1.5f, 13f, .7f, ink); Run.Fx.Burst(PitBit.Star, at, 34, 13f, 1.4f, 1.7f, ink, 4f); Run.Sound.Play("shirtgun_burst", at, .8f); }
        static Color Fade(Color c, float a) { c.a = a; return c; }
        void Flat(PitFx fx, Vector3 at, float wide, PitBit cell, Color ink) { fx.Quad(at + new Vector3(-wide, 0, -wide), at + new Vector3(-wide, 0, wide), at + new Vector3(wide, 0, wide), at + new Vector3(wide, 0, -wide), cell, ink); }
        void Face(PitFx fx, Vector3 at, float wide, PitBit cell, Color ink) { var r = Run.Gaze * Vector3.right * wide; var u = Run.Gaze * Vector3.up * wide; fx.Quad(at - r - u, at - r + u, at + r + u, at + r - u, cell, ink); }
        void Draw(PitFx fx)
        {
            if (RoomNow < 0 || Run.Floor == null || !Run.Floor.Ready) return; float beat = .5f + .5f * Mathf.Sin(Run.Clock * 5f);
            if (point.HasValue) { var at = point.Value; for (int i = 0; i < 3; i++) { float k = Mathf.Repeat(Run.Clock * .9f - i * .33f, 1f); var c = at + Vector3.up * (2.6f - 1.7f * k); var r = Run.Gaze * Vector3.right * .55f; var u = Vector3.up * .45f; fx.Quad(c - r + u, c - r - u, c + r - u, c + r + u, PitBit.Chevron, Fade(gold, Mathf.Sin(k * Mathf.PI))); } }
            foreach (var l in lads) { if (l.State != 1 && l.State != 2 || (l.At - Run.Eye).sqrMagnitude > 2500f) continue; bool near = PitNav.Flat(l.Stone - Run.Eye).magnitude < 3.2f; if (near) { for (int h = 0; h < 2; h++) { var at = Rung(l, h); Face(fx, at + (Run.Eye - at).normalized * .1f, .15f + .03f * beat, PitBit.Ring, gold); } var m = l.At + l.Way * .6f + Vector3.up * 1.05f; for (int i = 0; i < 3; i++) { float k = Mathf.Repeat(Run.Clock * 1.1f + i / 3f, 1f); var c = m + l.Way * (k * 1.2f); var s = Vector3.Cross(Vector3.up, l.Way) * .2f; fx.Quad(c - s - l.Way * .16f, c - s + l.Way * .16f, c + s + l.Way * .16f, c + s - l.Way * .16f, PitBit.Chevron, Fade(gold, Mathf.Sin(k * Mathf.PI))); } Bar(fx, l.At + Vector3.up * 1.5f + l.Way * .3f, l.Push); } else { var c = l.At + Vector3.up * (2.6f + .25f * beat); Face(fx, c, .5f, PitBit.Chevron, l.State == 1 ? Fade(gold, .7f) : red); } }
            if (carpet) DrawCarpet(fx); if (stringOn) DrawString(fx); if (grab > 0) DrawGrab(fx, beat);
            if (veil > .003f) { var c = Run.Eye + Run.Gaze * Vector3.forward * .24f; Vector3 r = Run.Gaze * Vector3.right * .9f, u = Run.Gaze * Vector3.up * .9f; fx.Fill(c - r - u, c - r + u, c + r + u, c + r - u, white ? new Color(1f, .98f, .92f, veil) : new Color(0f, 0f, 0f, veil)); }
        }
        /// <summary>A bar that fills, turned to the eye.</summary>
        void Bar(PitFx fx, Vector3 m, float full) { if (full <= 0f) return; var x = PitNav.Flat(Run.Gaze * Vector3.right).normalized; var near = (Run.Eye - m).normalized * .02f; fx.Fill(m - x * .42f - Vector3.up * .06f, m - x * .42f + Vector3.up * .06f, m + x * .42f + Vector3.up * .06f, m + x * .42f - Vector3.up * .06f, new Color(.08f, .05f, .12f, .95f)); fx.Fill(m + near - x * .4f - Vector3.up * .04f, m + near - x * .4f + Vector3.up * .04f, m + near + x * (.8f * full - .4f) + Vector3.up * .04f, m + near + x * (.8f * full - .4f) - Vector3.up * .04f, gold); }
    }
}
#endif
