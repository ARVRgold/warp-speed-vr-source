#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.UI.Zine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>What every machine does by itself on this floor: awnings that throw you back up, warm air, rings, the hail machine, the black fog, the plug on its cable, the sun, and at the end the lights of the city. The host only says when.</summary>
    internal sealed partial class OnAir
    {
        static readonly Color gold = new Color(1f, .82f, .25f), red = new Color(1f, .22f, .16f), sky = new Color(.45f, .85f, 1f), rose = new Color(1f, .42f, .62f), warm = new Color(1f, .72f, .36f), green = new Color(.45f, 1f, .5f);
        /// <summary>Names of marks, made once: these are asked for in every frame.</summary>
        static readonly string[] Ring = Names("ring", 7), Awning = Names("awning", 3), Land = Names("land", 3), Gap = Names("gap", 3), Updraft = Names("updraft", 4), Up = Names("up", 12), Light = Names("light", 12), Fans = Names("crowd", 6); static string[] Names(string word, int n) { var l = new string[n + 1]; for (int i = 0; i <= n; i++) l[i] = word + i; return l; }
        const float Muzzle = 1.2f, Column = 5f; static readonly PitShotKind softHail = new PitShotKind("hailsoft") { Prop = "hailball", Speed = 11f, Damage = 2f, Radius = .16f, Life = 2.4f, Push = 1.4f, Ink = new Color(.8f, .95f, 1f), Pain = PitPain.Bash, Spin = 400f, Sound = "shot_wall" };
        bool drawing, awnings, updrafts, speaker, playing, fog, ending, sunny; int rings, ringsHad, through, hail, upload, lit; float hailAt, hailTurn, fogY, fogSpeed, fogTold, dimTo = 1f, dimBy = 9f, tick, sun, plugIn = -1f, fire; Vector3? gift, point; bool asked, pushed; int plugState, plugBy = -1; Vector3 plugAt, cableFrom; readonly float[] thrown = new float[8], under = new float[8], pain = new float[8]; readonly float[] litAt = new float[13]; readonly List<PitRig> crowd = new List<PitRig>(); readonly List<GameObject> solids = new List<GameObject>();

        /// <summary>Back to how the room was before anybody came.</summary>
        void Clean()
        {
            awnings = updrafts = speaker = playing = fog = ending = sunny = asked = pushed = plugged = false; for (int i = 0; i < 8; i++) { known[i] = false; below[i] = 0f; } spent = spentTold = 0f; rings = ringsHad = through = hail = upload = lit = 0; gift = point = null; plugState = 0; plugBy = carrier = -1; plugIn = -1f; sun = 0f; dimTo = 1f; dimBy = 9f; fire = 0f; for (int i = 0; i < 8; i++) thrown[i] = under[i] = pain[i] = 0f; for (int i = 0; i < 13; i++) litAt[i] = 0f; foreach (var r in crowd) r.Dispose(); crowd.Clear(); foreach (var g in solids) UnityEngine.Object.Destroy(g); solids.Clear(); NoLesson(); NoLap(); NoEnd(); told_ = false; onHim = false; dryAt = 0f; Astray(null);
            Things2(); if (!drawing) { drawing = true; if (!Run.Quiet) Run.Fx.Extra += Draw; }
        }
        /// <summary>Balloons and the red button can be shot, cut, punched and thrown at like any foe, so they are foes with the body of a prop.</summary>
        void Things2() { PitModel boss; if (Run.FoeModels.TryGetValue("headliner", out boss)) Headliner.Eyes(boss); foreach (string id in new[] { "balloon", "lamp_red", "redbutton", "bottle", "smashbox" }) { var m = Run.Prop(id) ?? Run.Prop(id == "bottle" ? "soda" : id == "smashbox" ? "cap" : id); if (m == null || Run.FoeModels.ContainsKey(id)) continue; if (m.Hits == null || m.Hits.Length == 0) m.Hits = new[] { new PitHit { Bone = 0, Shape = 0, At = m.Unbind[0].MultiplyPoint3x4(new Vector3(0f, m.Height * .5f, 0f)), Size = Vector3.one * Mathf.Max(.36f, m.Height * .55f), Kind = PitHitKind.Body } }; Run.FoeModels[id] = m; } }
        bool Spot(string mark, out Vector3 at, out float yaw) { return Run.Floor.Mark(once ? climbedIn : RoomNow, mark, out at, out yaw); /* once: the test rig on its way back up, maybe from the room before */ }
        Vector3 Place(string mark) { Vector3 at; float yaw; return Run.Floor.Mark(RoomNow, mark, out at, out yaw) ? at : Run.Floor.Rooms[Mathf.Max(0, RoomNow)].Middle; }
        float Yaw(string mark) { Vector3 at; float yaw; Run.Floor.Mark(RoomNow, mark, out at, out yaw); return yaw; }
        protected override void Dim(float to, float seconds) { dimTo = to; dimBy = 1f / Mathf.Max(.1f, seconds); }

        internal override void Perform(string word, int a, int b, Vector3 v, string text)
        {
            if (word == "goal" || word == "slam") text = Keys(text); base.Perform(word, a, b, v, text); if (Run.Quiet && word == "goal") Debug.Log("ONAIR " + Run.Clock.ToString("0") + " s, " + Here + ": " + text); if (Ending(word, a, b, v)) return; switch (word)
            {
                case "try": trying = (Try)a; Array.Clear(askedTry, 0, 8); Array.Clear(triedFor, 0, 8); break;
                case "did": Did(a >= 0 && a < Run.Bodies.Count ? Run.Bodies[a] : null); break;
                case "pipes": pipes = a != 0; break;
                case "pocket": Pocket(text); break;
                case "lap": Lap(a != 0); break;
                case "placed": Placed(a, b / 100f, Mathf.RoundToInt(v.x)); break;
                case "fill": foreach (var who in Run.Bodies) { if (!who.Owned || !who.Standing) continue; if (a != 0) who.Heal(100f, 0f); var bag = who as PitSelf; if (bag != null) { bag.Tools.Ammo(1f); bag.Tools.Ammo(1f); } } break;
                case "awnings": awnings = a != 0; break;
                case "updrafts": updrafts = a != 0; break;
                case "rings": rings = a; ringsHad = 0; if (Run.Host && a > 0) through = 0; break;
                case "ring": ringsHad |= 1 << a; if (!Run.Quiet) { var at = Place(Ring[a]); Run.Sound.Play("weak_ping", at, 1f); Run.Fx.Pop(PitBit.Ring, at, 1.4f, 5f, .4f, gold); Run.Fx.Burst(PitBit.Star, at, 14, 6f, .22f, .7f, gold, 2f); Prop p; if (props.TryGetValue(Ring[a], out p)) p.Rig?.Play("hit"); } break;
                case "gift": gift = a != 0 ? v : (Vector3?)null; asked = false; break;
                case "point": point = a != 0 ? v : (Vector3?)null; break;
                case "course": Astray(a != 0 ? text : null); break;
                case "lift": if (a >= 0 && a < Run.Bodies.Count && Run.Bodies[a].Owned && Run.Bodies[a].Standing) { var body = Run.Bodies[a]; body.Place(Run.OnFloor(v + new Vector3((a % 2) * .7f, .5f, (a / 2) * .7f)), b); if (!Run.Quiet) { Run.Sound.Play("whistle_fall", v, .6f); Run.Fx.Burst(PitBit.Puff, v, 8, 3f, .5f, .5f, Color.white, 0f); } } break;
                case "hail": hail = a; hailAt = 0f; stopped = PitPanels.Stopped; break;
                case "speaker": speaker = a != 0; if (speaker) Solid(Place("speaker"), Yaw("speaker"), new Vector3(1.3f, 1.8f, .9f)); else playing = false; break;
                case "upload": upload = a; playing = b != 0; break;
                case "fog": fog = a != 0; if (a == 1) { fogY = v.y; fogSpeed = b / 100f; fogTold = 0f; if (!Run.Quiet) Run.Sound.Play("silence_in", Run.Eye, 1f); } else if (a == 2) { fogY = v.y; } break;
                case "plug": plugState = a == 0 ? 1 : 2; plugBy = a == 0 ? -1 : b; if (a == 0) { cableFrom = Place("plug"); plugAt = cableFrom + Vector3.up * .2f; pushed = false; } else if (!Run.Quiet) { Run.Sound.Play("pickup_item", plugAt, 1f); Run.Fx.Pop(PitBit.Star, plugAt, .3f, 1.6f, .3f, gold); } break;
                case "plugged": if (plugIn < 0f) { plugIn = 0f; plugState = 3; if (!Run.Quiet) { var at = Place("socket"); Run.Sound.Play("amp_wake", at, 1f); Run.Shake(Run.Eye, 1.5f); Run.Fx.Sparks(at, Vector3.up, 40, gold, 9f); Run.Fx.Pop(PitBit.Star, at, .5f, 5f, .5f, Color.white); PitSelf.Buzz(0, 1f, .4f); PitSelf.Buzz(1, 1f, .4f); } } break;
                case "sunrise": sunny = true; break;
                case "ending": ending = true; if (!Run.Quiet) { Run.Shake(Run.Eye, 1.6f); Run.Fx.Confetti(Run.Eye + Run.Gaze * Vector3.forward * 4f + Vector3.up * 3f, 90, 6f); } break;
                case "light": if (a > 0 && a < litAt.Length) { litAt[a] = Run.Clock; lit |= 1 << a; if (!Run.Quiet) { var at = Place(Light[a]); Run.Sound.Play("lamp_on", at, 1f); Run.Fx.Pop(PitBit.Star, at, 1f, 7f, .5f, warm); } } break;
                case "crowd": Crowd(a); break;
                case "fireworks": fire = .01f; if (!Run.Quiet) Run.Fx.Confetti(Run.Eye + Run.Gaze * Vector3.forward * 5f + Vector3.up * 4f, 120, 7f); break;
                case "sky": { var f = Run.Find(a); var boss = f == null ? null : f.Brain as SkyBoss; boss?.News(b); break; }
            }
        }
        void Solid(Vector3 at, float yaw, Vector3 size, int layer = 0) { var g = new GameObject("On air solid"); g.layer = layer; g.transform.SetParent(Run.Stage, false); g.transform.SetPositionAndRotation(at + Vector3.up * size.y * .5f, Quaternion.Euler(0, yaw, 0)); g.AddComponent<BoxCollider>().size = size; solids.Add(g); }
        /// <summary>Three at the edge of every roof: the crew you met on the way, and people like you.</summary>
        void Crowd(int n)
        {
            if (Run.Quiet || n < 1 || n > 6) return; var kinds = new List<string>(); foreach (string k in new[] { "brollybat", "yesman", "staplegator", "popstar", "cableguy", "klepto", "dish" }) if (Run.FoeModels.ContainsKey(k)) kinds.Add(k); if (kinds.Count == 0) return; var at = Place(Fans[n]); float yaw = Yaw(Fans[n]); var side = Quaternion.Euler(0, yaw, 0) * Vector3.right; Run.Sound.Play("crowd_roar", at, n % 2 == 1 ? 1f : .6f);
            for (int i = 0; i < 3; i++) { string kind = kinds[(n * 3 + i * 2) % kinds.Count]; var p = Run.OnFloor(at + side * (i - 1) * 1.7f + Vector3.up); var r = new PitRig(Run.FoeModels[kind], Run.Stage, "Fan " + n + i, n + i); r.Root.SetPositionAndRotation(p, Quaternion.Euler(0, yaw + (i - 1) * 8f, 0)); r.Light = Run.Floor.LightAt(p + Vector3.up) * 1.2f; r.SetBase("idle"); if (r.Model.Has("taunt")) r.Play("taunt", .8f + .05f * ((n + i) % 5), false, .1f * i); crowd.Add(r); } Run.Fx.Confetti(at + Vector3.up * 2.5f, 24, 5f);
        }
        float cheer; bool onHim;

        internal override void Frame(float dt)
        {
            base.Frame(dt); if (RoomNow < 0) return; if (Run.Floor.Dim != dimTo) Run.Floor.Dim = Mathf.MoveTowards(Run.Floor.Dim, dimTo, dt * dimBy); tick += dt; Soften(); Drive(dt); Trying(dt); Laps(dt); EndFrame(dt); Dry(dt); Spent(dt); if (!fog) Rescue(dt); if (speaker) { bool on = false; var him = Place("speaker"); foreach (var f in Run.Foes) on |= OnHim(f, him); onHim = on; } if (gift.HasValue) Offer(); if (rings > 0) Pass(); if (awnings) Bounce(); if (updrafts) Warm(dt); if (hail > 0) Hail(dt); if (fog) Quiet_(dt); if (plugState > 0) Plug(dt); if (RoomNow >= 0 && Here == "10") OnStage(); if (fire > 0f) Fireworks(dt); foreach (var r in crowd) r.Step(dt); if (crowd.Count > 0 && (cheer -= dt) < 0f) { cheer = .35f; var r = crowd[UnityEngine.Random.Range(0, crowd.Count)]; if (!r.Busy && r.Model.Has("taunt")) r.Play("taunt", 1f); }
            Prop p; if (!Run.Quiet) { if (gift.HasValue && props.TryGetValue("gift", out p) && p.Rig != null) { p.Rig.Root.SetPositionAndRotation(p.At + Vector3.up * (.05f * Mathf.Sin(Run.Clock * 2f)), Quaternion.Euler(0, p.Yaw + Run.Clock * 40f, 0)); p.Rig.Glow = 1.5f; } if (props.TryGetValue("speaker", out p) && p.Rig != null) p.Rig.SetBase(playing ? "play" : "idle"); if (props.TryGetValue("hail", out p) && p.Rig != null) p.Rig.SetBase(hail > 0 ? "spit" : "idle"); }
        }

        // ---------------------------------------------------------------- things one takes, passes, stands on

        /// <summary>The pedestal: a hand on it, or walking into it, is enough (from a chair, too).</summary>
        void Offer() { if (asked) return; var at = gift.Value; foreach (var b in Run.Bodies) if (b.Owned && b.Standing && (b.Reaches(at + Vector3.up * .15f, true) || PitNav.Flat(b.Feet - at).magnitude < 1.05f && Mathf.Abs(b.Feet.y - at.y) < 1.6f)) { asked = true; if (b is PitSelf) { PitSelf.Buzz(0, .7f, .12f); PitSelf.Buzz(1, .7f, .12f); } Request("got", b.Index, at, "", b); return; } }
        void Pass() { for (int i = 1; i <= rings; i++) { if ((ringsHad & 1 << i) != 0) continue; Vector3 at; float yaw; if (!Spot(Ring[i], out at, out yaw)) continue; foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; var d = b.Chest - at; float wide = rings == 1 ? 1.5f : 2.3f; if (d.magnitude > wide) continue; ringsHad |= 1 << i; if (b is PitSelf) { PitSelf.Buzz(0, .5f, .1f); PitSelf.Buzz(1, .5f, .1f); } Request("ring", i, at, "", b); break; } } }
        /// <summary>The cloth under a gap: up again and over to the other side. Nobody falls here for good.</summary>
        void Bounce()
        {
            for (int i = 1; i <= 3; i++) { Vector3 at, to; float yaw; if (!Spot(Awning[i], out at, out yaw) || !Spot(Land[i], out to, out yaw)) continue; foreach (var b in Run.Bodies) { var you = b as PitSelf; if (you == null || !b.Standing || Run.Clock < thrown[b.Index]) continue; var d = PitNav.Flat(b.Feet - at); if (Mathf.Abs(d.x) > 3.3f || Mathf.Abs(d.z) > 7.2f /* the cloth is as wide as the alley */ || b.Feet.y > at.y + .55f || b.Feet.y < at.y - 1.5f) continue; thrown[b.Index] = Run.Clock + .7f; Vector3 back; float turn; if (b.Velocity.x < -1.2f && Spot(Gap[i], out back, out turn)) to = back; /* on the way back: back to where they were going */ float high = Mathf.Max(1.5f, to.y - b.Feet.y + 1.3f), rise = Mathf.Sqrt(2f * 9.81f * high), time = rise / 9.81f * 1.35f; var way = PitNav.Flat(to - b.Feet); var v = Vector3.up * (rise - Mathf.Min(0f, b.Velocity.y)) + way / time - PitNav.Flat(b.Velocity); SpeedModifierBus.RaiseVelocityImpulse(v.normalized, v.magnitude); PitSelf.Buzz(0, .8f, .15f); PitSelf.Buzz(1, .8f, .15f); if (!Run.Quiet) { Run.Sound.Play("brolly_open", at, 1f); Run.Fx.Flat(PitBit.Ring, at, .6f, 4f, .35f, gold); } } }
        }
        /// <summary>The next ring of the flight past here, at last the deck (a little over its boards).</summary>
        bool Ahead(float z, out Vector3 at) { float yaw; for (int k = 1; k <= 7; k++) if (Spot(Ring[k], out at, out yaw) && at.z > z) return true; if (!Spot("deck", out at, out yaw) || at.z <= z) return false; at.y += 2.1f; return true; }
        /// <summary>Warm air over the vents leans towards the next ring and carries whoever is in it, wings or jetpack or neither, as high as that ring and no higher.</summary>
        const float WarmUp = 18f, WarmPull = 100f, WarmTurn = 22f; // up to so fast, and so quickly there; most people need half of it
        void Warm(float dt)
        {
            int had = 0; for (int i = 1; i <= 4; i++)
            {
                Vector3 at, end = Vector3.zero, next; float yaw; if (!Spot(Updraft[i], out at, out yaw) || !Ahead(at.z + 1f, out end)) continue; var lean = PitNav.Flat(end - at); foreach (var b in Run.Bodies)
                {
                    if (!(b is PitSelf) || !b.Standing || (had & 1 << b.Index) != 0 || b.Feet.y < at.y - 6f || !Ahead(b.Feet.z + .3f, out next)) continue; var d = PitNav.Flat(b.Feet - at); if ((d - lean * Mathf.Clamp01(Vector3.Dot(d, lean) / lean.sqrMagnitude)).magnitude > Column) continue; had |= 1 << b.Index; float up = next.y - 1.1f - b.Feet.y; Vector3 way = PitNav.Flat(next - b.Feet), flat = PitNav.Flat(b.Velocity), push = Vector3.zero; float pace = flat.magnitude;
                    if (pace > 6f && way.magnitude > 1.5f && Vector3.Dot(flat, way) > .5f * pace * way.magnitude) push = Vector3.ClampMagnitude(way.normalized * Mathf.Min(pace, 15f) - flat, WarmTurn * dt); /* a bend and a brake for those who fly that way anyhow: wings make speed out of every lift */
                    if (up > .2f) { float want = Mathf.Clamp(up / Mathf.Max(.3f, way.magnitude / Mathf.Clamp(pace, 6f, 15f)), 3f, WarmUp); push.y = Mathf.Clamp(want - b.Velocity.y, 0f, WarmPull * dt); } if (push.sqrMagnitude > 1e-8f) { ((PitSelf)b).Loop.Rig.PitWarm = true; SpeedModifierBus.RaiseVelocityImpulse(push.normalized, push.magnitude); } if (up < .2f) continue; if (tick > .1f) PitSelf.Buzz(i & 1, .15f, .04f); if (!Run.Quiet && Run.Clock - warmed > 1.2f) { Run.Sound.Play("updraft", b.Feet, 1f); warmed = Run.Clock; }
                }
                if (!Run.Quiet && (int)(Run.Clock * 14f) != (int)((Run.Clock - dt) * 14f)) { float a = Run.Fx.R(0f, 6.283f), along = Run.Fx.R(0f, .85f); Run.Fx.Burst(PitBit.Puff, at + lean * along + Vector3.up * (Mathf.Max(0f, end.y - at.y - 6f) * along) + new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * Run.Fx.R(.5f, 3.2f), 1, 10f, .5f, 1.5f, new Color(1f, .8f, .6f, .4f), -1f, Vector3.up, .08f, 2f); }
            } if (tick > .1f) tick = 0f;
        }
        float warmed = -9f; readonly float[] below = new float[8]; readonly Vector3[] safe = new Vector3[8]; readonly bool[] known = new bool[8]; internal int Pulled;
        /// <summary>Whoever drops past the roofs to the bottom of the sky is back where they last stood, two seconds later. It costs nothing but the way.</summary>
        int stopped; // what walls had already caught when this hail began
        void Rescue(float dt)
        {
            float home = Place("start1").y, low = Run.Floor.Bottom(RoomNow); bool room10 = Here == "10", ten = room10 && !OldRule; /* there the houses behind the crowd are nearly as high as the stage: no place to be */ foreach (var b in Run.Bodies) { if (!(b is PitSelf) || !b.Standing) continue; int i = b.Index; if (b.Feet.y > home - (ten ? .6f : 1.6f)) { below[i] = 0f; if (Mathf.Abs(b.Velocity.y) < 1f && Run.Floor.In(RoomNow, b.Feet) && Run.Floor.Nav.Walkable(b.Feet, .4f)) { safe[i] = b.Feet; known[i] = true; } continue; }
                bool lost = b.Feet.y <= home - 2.3f && b.Feet.y > low + 1.8f, under = ten || room10 && b.Feet.y <= home - 2.3f; /* below the stage there is only the roof of the crowd: back up, whatever they try down there, also with the jetpack */ /* on a roof, a cloud or a cable below the room, and there is no way on from there */ if (!under && b.Feet.y > home - 2.3f || lost && !under && (Mathf.Abs(b.Velocity.y) > 1f || Hangs(b) || Run.Floor.Nav.Walkable(b.Feet, .4f))) { below[i] = 0f; continue; } if ((below[i] += under && Mathf.Abs(b.Velocity.y) > 1f ? dt * .5f : dt) < (under ? 4f : lost ? 3f : 2f)) continue; below[i] = 0f; Pulled++; var to = known[i] && Run.Floor.In(RoomNow, safe[i]) ? safe[i] : Place("start1"); if (ten) to = Inward(to); if (!Run.Quiet) Debug.Log("ONAIR BACK UP from " + (b.Feet - PitStage.Home).ToString("0.0") + " to " + (to - PitStage.Home).ToString("0.0")); b.Place(to, Mathf.Atan2(b.Look.x, b.Look.z) * Mathf.Rad2Deg); if (Run.Quiet) continue; Run.Sound.Play("whistle_fall", to, .7f); Run.Fx.Burst(PitBit.Puff, to, 10, 3f, .5f, .6f, Color.white, 0f); }
        }
        /// <summary>Not on the very edge again: three steps towards the middle of the stage, if nobody stands there.</summary>
        Vector3 Inward(Vector3 at) { var mid = new Vector3(PitStage.Home.x, at.y, PitStage.Home.z) - at; for (float far = 4f; far > 1f; far -= 1f) { if (mid.magnitude < far + 3f) continue; var to = Run.OnFloor(at + mid.normalized * far + Vector3.up); bool free = Mathf.Abs(to.y - at.y) < .6f && Run.Floor.Nav.Walkable(to, .6f); foreach (var f in Run.Foes) free &= f.Dead || PitNav.Flat(f.Pos - to).magnitude > (f.Kind == "headliner" ? 6f : 1.5f); if (free) return to; } return at; }
        /// <summary>Only on this machine: as long as the button is down an empty tank stays empty, on the ground too. Who waits like that for a moment is told what to do.</summary>
        void Spent(float dt)
        {
            var you = Me; if (Run.Quiet || you == null || you.Loop == null || !you.Standing || !Has(PitPowers.Jet)) { spent = 0f; return; } var rig = you.Loop.Rig; bool hovers = rig.Jetting && rig.JetpackFuel < .04f && !rig.Supported && rig.MotionVelocity.magnitude < 3f; spent = hovers ? Mathf.Min(1.5f, spent + dt) : Mathf.Max(0f, spent - 3f * dt); if (!hovers || spent < 1.3f || Run.Clock < spentTold) return;
            spent = 0f; spentTold = Run.Clock + 14f; Debug.Log("ONAIR TANK EMPTY at " + (you.Feet - PitStage.Home).ToString("0.0")); you.Loop.UI?.HudBand?.Slam("TANK EMPTY", Keys("LET GO, THEN {jet}"), ZineTheme.Gold, ZineTheme.Toner, 1.8f); PitSelf.Buzz(1 - you.Main, .6f, .15f);
        }
        float spent, spentTold;
        static bool Hangs(PitBody b) { var you = b as PitSelf; return you != null && you.Loop.Climbing != null && (you.Loop.Climbing.LeftAnchored || you.Loop.Climbing.RightAnchored); }
        void Hail(float dt)
        {
            hailAt += dt; if (hailAt < .22f) return; hailAt = 0f; Vector3 at, to; float yaw; if (!Spot("hail", out at, out yaw) || !Spot("wall1", out to, out yaw)) return; hailTurn += 2.4f; at += Vector3.up * Muzzle; float least = 14f; foreach (var b in Run.Bodies) { float far = b.Standing ? PitNav.Flat(b.Feet - at).magnitude : 99f; if (far < least && Run.Floor.Clear(at, b.Chest)) { least = far; to = b.Feet; } } /* whoever is in the open */ to += Vector3.up * (1f + .4f * Mathf.Sin(hailTurn * 1.7f)); var way = (to - at).normalized; at += way * .9f; way = Quaternion.Euler(0, 5.5f * Mathf.Sin(hailTurn), 0) * way; Run.Blame = "hailgun"; Run.Shots.Fire(softHail, at, way * softHail.Speed, null); Run.Blame = null; if (!Run.Quiet) { Run.Fx.Pop(PitBit.Puff, at, .2f, .7f, .2f, new Color(.85f, .95f, 1f, .7f)); Run.Sound.Play("hotair_hail", at, .35f); }
        }
        /// <summary>THE QUIET: a black floor that rises. It hurts a little, and who stays in it is spat out above it.</summary>
        void Quiet_(float dt)
        {
            float low = 999f; foreach (var b in Run.Bodies) if (b.Standing) low = Mathf.Min(low, b.Feet.y); float gap = low > 900f ? 5f : low - fogY; fogY += fogSpeed * dt * Mathf.Lerp(.7f, 3.4f, Mathf.InverseLerp(4f, 11f, gap)); /* it stays on the heels of the last one: two platforms down, always in sight */ if (Run.Host && Run.Net != null && (fogTold += dt) > 3f) { fogTold = 0f; Run.Net.Tell("fog", 2, 0, new Vector3(0, fogY, 0), ""); }
            foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing) continue; int i = b.Index; if (b.Feet.y > fogY - .25f) { under[i] = Mathf.Max(0f, under[i] - dt); continue; } under[i] += dt; if ((pain[i] -= dt) <= 0f) { pain[i] = .8f; Run.Blame = "the quiet"; b.Hurt(5f, b.Feet, PitPain.Noise, Vector3.zero); Run.Blame = null; } if (under[i] < 2.6f && b.Feet.y > fogY - 5f) continue; under[i] = 0f;
                for (int k = 1; k <= 12; k++) { Vector3 at; float yaw; if (!Spot(Up[k], out at, out yaw) || at.y < fogY + 2.2f) continue; b.Place(at, b.Look.sqrMagnitude > .1f ? Mathf.Atan2(b.Look.x, b.Look.z) * Mathf.Rad2Deg : yaw); leg[i] = Mathf.Max(leg[i], k); spots[i] = at; if (!Run.Quiet) { Run.Sound.Play("whistle_fall", at, .7f); Run.Fx.Burst(PitBit.Puff, at, 10, 4f, .6f, .6f, new Color(.1f, .08f, .14f), 0f); } break; }
            }
        }
        /// <summary>The plug hangs in the hand that grips, else on the belt; nobody can lose it. A long cable follows it down to the crate.</summary>
        void Plug(float dt)
        {
            if (plugIn >= 0f) plugIn += dt; Prop p; props.TryGetValue("plug", out p); var socket = Place("socket"); if (plugState == 3) plugAt = Vector3.Lerp(plugAt, socket, 1f - Mathf.Exp(-14f * dt));
            else if (plugState == 1) { foreach (var b in Run.Bodies) if (!asked2 && b.Owned && b.Standing && (b.Reaches(plugAt, false) || Fake(b) && PitNav.Flat(b.Feet - plugAt).magnitude < 1.5f)) { asked2 = true; Request("plug", b.Index, plugAt, "", b); break; } }
            else if (plugBy >= 0 && plugBy < Run.Bodies.Count)
            {
                asked2 = false; var b = Run.Bodies[plugBy]; var you = b as PitSelf; var to = b.Chest + PitNav.Flat(b.Look).normalized * .22f - Vector3.up * .3f; if (you != null) { int main = you.Main; for (int i = 0; i < 2; i++) { int h = i == 0 ? 1 - main : main; if (you.Hands[h].Grip > .5f) { to = you.Hands[h].At + you.Hands[h].Forward * .06f; break; } } } plugAt = Vector3.Lerp(plugAt, to, 1f - Mathf.Exp(-22f * dt));
                if (b.Owned && !pushed && (Vector3.Distance(plugAt, socket) < .62f || Vector3.Distance(b.Chest, socket) < 1.5f)) { pushed = true; Request("push", b.Index, socket, "", b); }
            }
            if (p != null && p.Rig != null) p.Rig.Root.SetPositionAndRotation(plugAt, plugState == 3 ? Quaternion.Euler(0, Yaw("socket") + 180f, 0) : plugState == 2 && plugBy >= 0 && plugBy < Run.Bodies.Count ? Quaternion.LookRotation(PitNav.Flat(Run.Bodies[plugBy].Look).sqrMagnitude > .01f ? PitNav.Flat(Run.Bodies[plugBy].Look) : Vector3.forward) : Quaternion.Euler(0, p.Yaw, 0));
        }
        bool asked2;
        /// <summary>Somebody has climbed on the kneeling stage.</summary>
        void OnStage() { if (asked) return; foreach (var f in Run.Foes) { var h = f.Brain as Headliner; if (h == null || f.Dead || !h.Kneels) continue; var at = f.Rig.Point("stage"); foreach (var b in Run.Bodies) if (b.Owned && b.Standing && PitNav.Flat(b.Feet - at).magnitude < 4f && b.Feet.y > at.y - .7f && b.Feet.y < at.y + 3f) { asked = true; Request("stage", b.Index, b.Feet, "", b); return; } } }
        void Fireworks(float dt) { if (Run.Quiet || (fire -= dt) > 0f) return; fire = Run.Fx.R(.25f, .7f); float a = Run.Fx.R(0f, 6.283f); var at = Place("kit") + new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * Run.Fx.R(18f, 30f) + Vector3.up * Run.Fx.R(9f, 20f); var ink = Color.HSVToRGB(Run.Fx.R(0f, 1f), .55f, 1f); Run.Fx.Pop(PitBit.Star, at, 1f, 9f, .35f, Color.white); Run.Fx.Pop(PitBit.Ring, at, 1.5f, 13f, .7f, ink); Run.Fx.Burst(PitBit.Star, at, 34, 13f, 1.4f, 1.7f, ink, 4f); Run.Sound.Play("shirtgun_burst", at, .8f); }

        // ---------------------------------------------------------------- drawing

        static Color Fade(Color c, float a) { c.a = a; return c; }
        void Flat(PitFx fx, Vector3 at, float wide, PitBit cell, Color ink) { fx.Quad(at + new Vector3(-wide, 0, -wide), at + new Vector3(-wide, 0, wide), at + new Vector3(wide, 0, wide), at + new Vector3(wide, 0, -wide), cell, ink); }
        void Face(PitFx fx, Vector3 at, float wide, PitBit cell, Color ink) { var r = Run.Gaze * Vector3.right * wide; var u = Run.Gaze * Vector3.up * wide; fx.Quad(at - r - u, at - r + u, at + r + u, at + r - u, cell, ink); }
        void Draw(PitFx fx)
        {
            if (RoomNow < 0 || Run.Floor == null || !Run.Floor.Ready) return; float beat = .5f + .5f * Mathf.Sin(Run.Clock * 5f);
            if (gift.HasValue) { var at = gift.Value; Face(fx, at + Vector3.up * .1f, .75f + .12f * beat, PitBit.Star, Fade(gold, .5f)); Flat(fx, at + Vector3.down * .9f, .75f + .1f * beat, PitBit.Ring, gold); for (int i = 0; i < 2; i++) { float w = i == 0 ? .3f : .24f; Flat(fx, at + Vector3.down * (i == 0 ? .12f : .1f), w * 1.3f, PitBit.Disc, i == 0 ? new Color(.12f, .08f, .18f, 1f) : Fade(gold, 1f)); } var side = Run.Gaze * Vector3.right * .16f; fx.Fill(at + Vector3.down * .93f - side, at + Vector3.down * .12f - side * .7f, at + Vector3.down * .12f + side * .7f, at + Vector3.down * .93f + side, new Color(.16f, .11f, .24f, 1f)); }
            if (point.HasValue) { var at = point.Value; for (int i = 0; i < 3; i++) { float k = Mathf.Repeat(Run.Clock * .9f - i * .33f, 1f); var c = at + Vector3.up * (2.6f - 1.7f * k); var r = Run.Gaze * Vector3.right * .55f; var u = Vector3.up * .45f; fx.Quad(c - r + u, c - r - u, c + r - u, c + r + u, PitBit.Chevron, Fade(gold, Mathf.Sin(k * Mathf.PI))); } var eye = Run.Eye + Vector3.down * .35f; var d = at + Vector3.up - eye; float far = d.magnitude; if (far > 3f) for (int i = 0; i < 6; i++) { float k = Mathf.Repeat(Run.Clock * .7f + i / 6f, 1f); Face(fx, eye + d.normalized * Mathf.Lerp(1.6f, Mathf.Min(far, 9f), k), .07f + .03f * k, PitBit.Disc, Fade(gold, .9f * (1f - k))); } }
            if (rings > 0) { int next = 0; for (int i = 1; i <= rings; i++) if ((ringsHad & 1 << i) == 0) { Vector3 at; float yaw; if (!Spot(Ring[i], out at, out yaw)) continue; bool first = next == 0; if (first) next = i; var q = Quaternion.Euler(0, yaw, 0); float w = (rings == 1 ? 1.5f : 2.2f) * (first ? 1f + .06f * beat : 1f); var r = q * Vector3.right * w; var u = Vector3.up * w; fx.Quad(at - r - u, at - r + u, at + r + u, at + r - u, PitBit.Ring, first ? gold : Fade(sky, .55f)); if (first) for (int k = 0; k < 3; k++) { float z = Mathf.Repeat(Run.Clock * .8f + k / 3f, 1f); var c = at + q * Vector3.forward * (z * 2.4f - 1.2f); r = q * Vector3.right * .45f; u = Vector3.up * .45f; fx.Quad(c - r - u, c - r + u, c + r + u, c + r - u, PitBit.Chevron, Fade(gold, Mathf.Sin(z * Mathf.PI))); } } }
            if (awnings) for (int i = 1; i <= 3; i++) { Vector3 at; float yaw; if (Spot(Awning[i], out at, out yaw)) Flat(fx, at + Vector3.up * .12f, 1.6f + .2f * beat, PitBit.Ring, Fade(gold, .5f)); }
            if (speaker) { var at = Place("speaker"); if (upload > 0 || onHim) Flat(fx, at + Vector3.up * .05f, (Keep + .3f) * (onHim ? 1f + .12f * beat : 1f), PitBit.Ring, onHim ? red : green); if (upload > 0) { var top = at + Vector3.up * 2.45f; var r = PitNav.Flat(Run.Gaze * Vector3.right).normalized; var u = Vector3.up * .11f; fx.Fill(top - r * 1.06f - u * 1.4f, top - r * 1.06f + u * 1.4f, top + r * 1.06f + u * 1.4f, top + r * 1.06f - u * 1.4f, new Color(.08f, .05f, .12f, .95f)); var near = (Run.Eye - top).normalized * .03f; float share = Mathf.Clamp01(upload / 50f); fx.Fill(top + near - r - u, top + near - r + u, top + near - r + r * 2f * share + u, top + near - r + r * 2f * share - u, playing ? green : red); if (playing && Mathf.Repeat(Run.Clock, .5f) < .02f) fx.Burst(PitBit.Note, at + Vector3.up * 1.9f, 1, 2f, .3f, 1.3f, gold, -1f, Vector3.up); } }
            if (lap) DrawLap(fx, beat); DrawEnd(fx, beat); if (fog) Fog(fx); if (plugState == 2 || plugState == 3) { var prior = cableFrom; float drop = plugState == 3 ? .4f : .9f; for (int i = 1; i <= 12; i++) { float k = i / 12f; var c = Vector3.Lerp(cableFrom, plugAt, k) + Vector3.down * drop * 4f * k * (1f - k); fx.Cord(prior, c, .035f, new Color(.09f, .07f, .12f, 1f), Run.Eye); if (plugState == 3 && plugIn < 12f) Face(fx, Vector3.Lerp(prior, c, Mathf.Repeat(Run.Clock * 3f, 1f)), .16f, PitBit.Star, gold); prior = c; } if (plugState == 2) { var s = Place("socket"); Face(fx, s, .42f + .1f * beat, PitBit.Ring, gold); } } else if (plugState == 1) Face(fx, plugAt, .5f + .1f * beat, PitBit.Ring, gold);
            if (sunny || Here == "10") { sun = Mathf.MoveTowards(sun, 1f, Time.deltaTime * .16f); if (Here == "09") { Vector3 to = Place("sun") - Place("socket"); to.y = 0f; var c = Run.Eye + to.normalized * 90f + Vector3.up * Mathf.Lerp(-26f, 7f, 1f - (1f - sun) * (1f - sun)); Face(fx, c, 34f, PitBit.Disc, new Color(1f, .5f, .45f, .16f * sun)); Face(fx, c, 20f, PitBit.Disc, new Color(1f, .68f, .4f, .35f * sun)); Face(fx, c, 10f, PitBit.Disc, new Color(1f, .93f, .7f, sun)); } }
            if (lit != 0) for (int i = 1; i <= 12; i++) { if ((lit & 1 << i) == 0) continue; Vector3 at; float yaw; if (!Spot(Light[i], out at, out yaw)) continue; float k = Mathf.Clamp01((Run.Clock - litAt[i]) * 2.5f) * (.88f + .12f * Mathf.Sin(Run.Clock * 3f + i * 2f)); var q = Quaternion.Euler(0, yaw, 0); var r = q * Vector3.right; at += q * Vector3.forward * .12f; for (int w = -1; w <= 1; w++) { var c = at + r * w * .95f; fx.Fill(c - r * .38f - Vector3.up * .6f, c - r * .38f + Vector3.up * .6f, c + r * .38f + Vector3.up * .6f, c + r * .38f - Vector3.up * .6f, Fade(Color.Lerp(warm, Color.white, .35f), k)); } Face(fx, at + q * Vector3.forward * .4f, 2.8f, PitBit.Disc, Fade(warm, .2f * k)); }
        }
        /// <summary>A lid of black over the whole shaft, thick below, ragged on top.</summary>
        void Fog(PitFx fx)
        {
            var mid = Run.Floor.Rooms[RoomNow].Middle; for (int i = 1; i >= 0; i--) { var at = new Vector3(mid.x, fogY - i * .9f + .12f * Mathf.Sin(Run.Clock * 1.3f + i), mid.z); const float w = 17f; fx.Fill(at + new Vector3(-w, 0, -w), at + new Vector3(-w, 0, w), at + new Vector3(w, 0, w), at + new Vector3(w, 0, -w), new Color(.045f, .025f, .09f, i == 0 ? .72f : 1f)); }
            for (int i = 0; i < 18; i++) { float a = i * 2.4f + Run.Clock * (.12f + .02f * (i % 5)), r = 1.5f + i * .6f, s = 1.7f + .5f * Mathf.Sin(Run.Clock * .9f + i * 1.7f); var at = new Vector3(mid.x + Mathf.Sin(a) * r, fogY + .25f * Mathf.Sin(Run.Clock * 1.1f + i), mid.z + Mathf.Cos(a) * r); Face(fx, at, s, PitBit.Puff, new Color(.06f, .035f, .11f, .85f)); if (i % 4 == 0) Face(fx, at + Vector3.up * .2f, s * .7f, PitBit.Swirl, new Color(.5f, .3f, .85f, .35f)); }
            foreach (var b in Run.Bodies) if (b is PitSelf && b.Head.y < fogY + .2f) Face(fx, Run.Eye + Run.Gaze * Vector3.forward * .4f, .8f, PitBit.Disc, new Color(.02f, .01f, .04f, .55f));
        }
    }
}
#endif
