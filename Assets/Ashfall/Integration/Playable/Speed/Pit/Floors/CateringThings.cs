#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    /// <summary>The kitchen's own machinery: what every machine draws and does by itself when the host's story says a word.</summary>
    internal partial class DeathByCatering
    {
        sealed class Table { public int Index; public Vector3 At; public bool Tipped; public BoxCollider Solid; }
        readonly List<Table> tables = new List<Table>(); PitRig clerk, penguin; float clerkAge, penguinAge, blazeFor, crashIn = -1f, soup = -1f, soupTick, bassUp = -1f, plateHeal, spit; Vector3 blazeAt, crashAt; BoxCollider gate; bool burning, belts; int flames = -1; readonly List<PitRig> plates = new List<PitRig>(); readonly List<float> plateGone = new List<float>();
        const float Peak = .36f, Boil = 2.8f, Drain = 8f, Dry = 9.3f;

        // ---------------------------------------------------------------- words

        internal override void Perform(string word, int a, int b, Vector3 v, string text)
        {
            if (word == "room" && a != RoomNow) Clean(); base.Perform(word, a, b, v, text); switch (word)
            {
                case "clerk": clerk = Extra(clerk, "coatcheck", v, a); clerkAge = 0f; break;
                case "strip": foreach (var body in Run.Bodies) if (body.Owned) { for (int i = 0; i < 8 && body.Lose() != null; i++) if (!Run.Quiet && clerk != null) { var to = clerk.Root.position + Vector3.up * 1.5f; Run.Fx.Line(body.Chest, to, .09f, .5f, new Color(1f, .85f, .4f)); Run.Fx.Burst(PitBit.Star, body.Chest, 4, 2f, .2f, .5f, new Color(1f, .9f, .5f), 1f); } } if (clerk != null) { clerk.Play("do_reach"); clerkAge = -1f; } Run.Sound?.Play("coatcheck_do_reach", v, 1f); break;
                case "penguin": if (b == 1) { penguin?.Dispose(); penguin = null; break; } penguin = Extra(penguin, "silverservice", v, a); penguinAge = 0f; break;
                case "tables": if (tables.Count == 0) Tables(); break;
                case "tip": Tip(a, b); break;
                case "crash": crashIn = 1.6f; crashAt = v; props_("act", 100, 1, Vector3.zero, "chandelier|shake"); Run.Hazards.Blast(v + Vector3.up * .4f, 3f, 1.6f, 22f, 6f, new Color(1f, .85f, .4f)); Run.Sound?.Play("whistle_fall", v + Vector3.up * 5f, 1f); break;
                case "shutter": Gate(v, a != 0); break;
                case "blaze": blazeAt = v; blazeFor = 5f; Run.Sound?.Play("burner", v, 1f); break;
                case "burn": if (burning != (a != 0)) { burning = a != 0; flames = -1; } break;
                case "belts": if (belts != (a != 0)) { belts = a != 0; Plates(); } break;
                case "rink": for (int i = 0; i < 5; i++) Run.Hazards.Pool(PitPatchKind.Ice, v + (i == 0 ? Vector3.zero : Quaternion.Euler(0, i * 90f + 45f, 0) * Vector3.forward * 4.6f), i == 0 ? 2.6f : 1.7f, 900f); break;
                case "gentle": Gentle = a; break;
                case "soup": soup = 0f; soupTick = 0f; props_("goal", 0, 0, Vector3.zero, "GET UP HIGH"); Run.Sound?.Play("cordonbleugh_boil", Mark("boss") + Vector3.up * 3f, 1f); break;
                case "chef": if (a == 2) props_("cue", 1, 0, Vector3.zero, "boss2"); else if (a == 3) { props_("cue", 1, 0, Vector3.zero, "boss3"); props_("goal", 0, 0, Vector3.zero, "HIT THE HAT"); props_("slam", 1, 0, Vector3.zero, "THAT IS YOUR BASS|IT WANTS TO GO HOME"); props_("put", Mathf.RoundToInt(MarkYaw("bass")), 0, Mark("bass"), "bass|bass"); bassUp = 0f; } break;
                case "path": if (!Run.Quiet) Run.Fx.Warn(v, 2f, 1.5f, new Color(1f, .25f, .15f)); break;
            }
        }
        /// <summary>A word of the core, here only: every machine is already saying it.</summary>
        void props_(string word, int a, int b, Vector3 v, string text) { base.Perform(word, a, b, v, text); }
        PitRig Extra(PitRig old, string foe, Vector3 at, float yaw) { old?.Dispose(); PitModel m; if (Run.Quiet || !Run.FoeModels.TryGetValue(foe, out m)) return null; var r = new PitRig(m, Run.Stage, "Extra " + foe); r.Root.SetPositionAndRotation(at, Quaternion.Euler(0, yaw, 0)); r.Light = Run.Floor.LightAt(at + Vector3.up); r.SetBase("idle"); r.Step(0f); return r; }
        void Clean()
        {
            clerk?.Dispose(); penguin?.Dispose(); clerk = penguin = null; foreach (var t in tables) { Block(t, false); if (t.Solid != null) UnityEngine.Object.Destroy(t.Solid.gameObject); } tables.Clear(); if (gate != null) { if (gate.enabled) Run.Floor.Nav.Shut(gate.transform.position, gate.transform.eulerAngles.y, 4f, false); UnityEngine.Object.Destroy(gate.gameObject); gate = null; }
            foreach (var p in plates) p?.Dispose(); plates.Clear(); plateGone.Clear(); burning = belts = false; blazeFor = 0f; crashIn = soup = bassUp = -1f; if (Run.Fx != null) Run.Fx.Extra -= DrawSoup;
        }

        // ---------------------------------------------------------------- the dining room

        void Tables() { for (int i = 1; HasMark("table" + i); i++) { var t = new Table { Index = i, At = Mark("table" + i) }; var g = new GameObject("Pit table " + i); g.transform.SetParent(Run.Stage, false); g.layer = 0; g.transform.position = t.At; t.Solid = g.AddComponent<BoxCollider>(); t.Solid.size = new Vector3(1.25f, .84f, 1.25f); t.Solid.center = new Vector3(0, .42f, 0); tables.Add(t); Block(t, true); } }
        void Block(Table t, bool on) { var nav = Run.Floor.Nav; float yaw = t.Solid != null ? t.Solid.transform.eulerAngles.y : 0f; if (t.Tipped) nav.Shut(t.At, yaw, 1.6f, on); else for (int k = -1; k <= 1; k++) nav.Shut(t.At + Vector3.forward * k * .45f, 0f, 1.2f, on); }
        /// <summary>Over it goes: the top is a wall that looks away from whoever tipped it.</summary>
        void Tip(int index, int yaw)
        {
            foreach (var t in tables) { if (t.Index != index || t.Tipped) continue; Block(t, false); t.Tipped = true; t.Solid.transform.rotation = Quaternion.Euler(0, yaw, 0); t.Solid.size = new Vector3(1.7f, 1.45f, .16f); t.Solid.center = new Vector3(0, .72f, 0); Block(t, true); Prop p; if (props.TryGetValue("table" + index, out p) && p.Rig != null) { p.Rig.Root.rotation = Quaternion.Euler(0, yaw, 0); p.Rig.Play("tip", 1f, true); } Run.Sound?.Play("thump", t.At, 1f); if (!Run.Quiet) { Run.Fx.Dust(t.At, 1f, new Color(1f, .95f, .85f, .8f)); Run.Fx.Confetti(t.At + Vector3.up * .8f, 8, 3f); } }
        }
        internal override void Asked(string word, int a, Vector3 v, string text, PitBody from) { if (word != "tip") { base.Asked(word, a, v, text, from); return; } foreach (var t in tables) if (t.Index == a && !t.Tipped) { Tell("tip", a, Mathf.RoundToInt(v.y)); return; } }
        /// <summary>A hand that grips or shoves the edge of a table tips it away from you.</summary>
        void Hands()
        {
            foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing) continue; var you = b as PitSelf; foreach (var t in tables)
                {
                    if (t.Tipped) continue; var d = PitNav.Flat(t.At - b.Feet); if (d.magnitude > 1.9f) continue; bool shove = you == null && d.magnitude < 1.35f; if (you != null) for (int i = 0; i < 2; i++) { var h = you.Hands[i]; if (!h.Tracked || PitNav.Flat(h.At - t.At).magnitude > 1.05f || Mathf.Abs(h.At.y - t.At.y - .85f) > .3f) continue; if (h.Grip > .6f && h.V.magnitude > .5f || h.V.magnitude > 2.2f) shove = true; } if (shove) Request("tip", t.Index, new Vector3(0, Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, 0), "", b);
                }
            }
        }
        void Gate(Vector3 at, bool open)
        {
            float yaw = MarkYaw("shutter"); if (gate == null) { var g = new GameObject("Pit shutter"); g.transform.SetParent(Run.Stage, false); g.layer = 0; g.transform.SetPositionAndRotation(at, Quaternion.Euler(0, yaw, 0)); gate = g.AddComponent<BoxCollider>(); gate.size = new Vector3(4f, 4f, .2f); gate.center = new Vector3(0, 2f, 0); props_("put", Mathf.RoundToInt(yaw), 0, at, "shutter|shutter"); }
            gate.enabled = !open; Run.Floor.Nav.Shut(at, yaw, 4f, !open); props_("act", 100, 1, Vector3.zero, "shutter|" + (open ? "open" : "shut")); Run.Sound?.Play(open ? "door_open" : "door_shut", at + Vector3.up, 1f);
        }

        // ---- somebody who wants to walk and has not moved for a while stands against a counter: a push to a free side
        readonly int[] who = new int[64]; readonly Vector3[] stood = new Vector3[64]; readonly float[] stands = new float[64];
        void Wedged(float dt)
        {
            if (!Run.Host) return; foreach (var f in Run.Foes)
            {
                if (f.Dead || f.Flying || f.Brain.Drives || f.Brain.Rooted || f.Want.sqrMagnitude < .3f) continue; int k = f.Id & 63; if (who[k] != f.Id || (f.Pos - stood[k]).sqrMagnitude > .06f) { who[k] = f.Id; stood[k] = f.Pos; stands[k] = 0f; continue; }
                if ((stands[k] += dt) < 2.5f) continue; stands[k] = 0f; for (int i = 0; i < 6; i++) { var way = Quaternion.Euler(0, f.Yaw + (i % 2 == 0 ? 1f : -1f) * (90f + 40f * (i / 2)), 0) * Vector3.forward; if (Run.Floor.Nav.Node(f.Pos + way * .6f, .4f) < 0 || Run.Floor.Nav.Node(f.Pos + way * 1.1f, .4f) < 0) continue; f.Shoved += way * 6.5f; break; }
            }
        }

        // ---------------------------------------------------------------- every frame, every machine

        internal override void Frame(float dt)
        {
            base.Frame(dt); if (clerk != null) { clerkAge += dt; if (clerkAge > 5f) { clerkAge = 0f; clerk.Play("taunt"); } clerk.Step(dt); } if (penguin != null) { float was = penguinAge; penguinAge += dt; if (was < 2.6f && penguinAge >= 2.6f) penguin.Play("bow"); var body = Run.Bodies.Count > 0 ? Run.Bodies[0] : null; if (body != null) penguin.LookAt = body.Head; penguin.Step(dt); }
            Wedged(dt); if (tables.Count > 0) Hands(); if (burning) Burners(); if (belts) Belts(dt); if (soup >= 0f) Soup(dt); if (blazeFor > 0f) Blaze(dt);
            if (crashIn >= 0f && (crashIn -= dt) < 0f) { props_("put", 0, 0, crashAt, "chandelier|chandelier"); props_("act", 100, 1, Vector3.zero, "chandelier|fall"); if (!Run.Quiet) { Run.Fx.Sparks(crashAt + Vector3.up * .5f, Vector3.up, 40, new Color(1f, .95f, .7f), 9f); Run.Shake(crashAt, 1.2f); } }
#if UNITY_EDITOR
            Diary(dt);
#endif
            Prop bass; if (bassUp >= 0f && props.TryGetValue("bass", out bass) && bass.Rig != null) { bassUp += dt; float k = Mathf.SmoothStep(0f, 1f, bassUp / 5f); bass.Rig.Root.SetPositionAndRotation(bass.At + Vector3.up * (4.6f * k + .15f * Mathf.Sin(bassUp * 1.7f)), Quaternion.Euler(0, bass.Yaw + bassUp * 25f, 0)); }
        }
#if UNITY_EDITOR
        static readonly float page = float.TryParse(Environment.GetEnvironmentVariable("PIT_DIARY"), out float every) ? every : 0f; float written = 99f;
        /// <summary>For the laboratory (PIT_DIARY=5): what everybody is doing, every so many seconds.</summary>
        void Diary(float dt)
        {
            if (page <= 0f || (written += dt) < page) return; written = 0f; var s = "PIT DIARY " + Here + " " + Run.Clock.ToString("0") + "s"; foreach (var b in Run.Bodies) { var m = b as PitPuppet; var p = b.Feet - PitStage.Home; s += " | hp" + b.Health.ToString("0") + " " + (m?.Pilot?.Doing ?? "?") + " (" + p.x.ToString("0.0") + "," + p.y.ToString("0.0") + "," + p.z.ToString("0.0") + ") down" + (m?.Falls ?? 0); }
            if (Errand.HasValue) s += " errand " + (Errand.Value - PitStage.Home).ToString("0.0"); foreach (var f in Run.Foes) if (!f.Dead) { var p = f.Pos - PitStage.Home; s += " ; " + f.Kind + " " + f.Hp.ToString("0") + " (" + p.x.ToString("0.0") + "," + p.y.ToString("0.0") + "," + p.z.ToString("0.0") + ") " + f.Mood + " " + (f.Rig.Action ?? "-") + (Run.Bodies.Count > 0 ? Run.Floor.Clear(Run.Bodies[0].Chest, f.Middle) ? " seen" : " blocked" : ""); } Debug.Log(s);
        }
#endif
        /// <summary>Sixteen beats round (5.6 s): odd rows burn for four, everything is dark for four, then even rows. Four beats before, the grating glows twice.</summary>
        const int Round = 16, Burn = 4, Glow = 4; static double Turn(double beat, int i) { return ((beat - i % 2 * (Round / 2)) % Round + Round) % Round; }
        void Burners()
        {
            if (Run.Score == null) return; int beat = (int)Math.Floor(Run.Score.Beat); if (beat == flames) return; flames = beat; float one = Run.Score.BeatSeconds; for (int i = 1; HasMark("burner" + i); i++)
            {
                int turn = (int)Turn(beat, i); var at = Mark("burner" + i); if (!Near(at, 13f)) continue; if (turn == Round - Glow && !Run.Quiet) Run.Fx.Lane(at - Vector3.forward * 2.5f, 0f, 1.2f, 5f, one * Glow, new Color(1f, .5f, .1f)); if (turn == Round - Glow || turn == Round - Glow / 2) { props_("act", 100, 0, Vector3.zero, "burner" + i + "|glow"); }
                if (turn < Burn && !Run.Quiet) for (int k = -2; k <= 2; k++) for (int c = 0; c < 2; c++) Run.Fx.Burst(PitBit.Drop, at + Vector3.forward * (k + Run.Fx.R(-.3f, .3f)) + Vector3.up * .05f, c == 0 ? 4 : 2, .7f, c == 0 ? .6f : .36f, .58f, c == 0 ? new Color(1f, .45f, .08f) : new Color(1f, .8f, .15f), -3f, Vector3.up * 1.1f, 1f, .6f); /* burns to be seen as long as it hurts */
                if (turn != 0) continue; Run.Sound?.Play("burner", at, .8f); for (int k = -2; k <= 2; k++) { var p = at + Vector3.forward * k; Run.Hazards.Pool(PitPatchKind.Fire, p, .62f, one * Burn, 10f); if (!Run.Quiet) Run.Fx.Burst(PitBit.Drop, p + Vector3.up * .1f, 7, 1.2f, .5f, .6f, new Color(1f, .55f, .12f), -4f, Vector3.up * 5f, 1f, .3f); }
            }
        }
        bool Hot(int i, float ahead) { return Turn(Run.Score.Beat + ahead / Run.Score.BeatSeconds, i) < Burn + .2; }
        void Blaze(float dt) { blazeFor -= dt; if (Run.Quiet || (spit += dt) < .03f) return; spit = 0f; for (int i = 0; i < 2; i++) { var p = blazeAt + new Vector3(Run.Fx.R(-.8f, .8f), .05f, Run.Fx.R(-1.7f, 1.7f)); Run.Fx.Burst(PitBit.Drop, p, 1, .6f, Run.Fx.R(.3f, .7f), .7f, Run.Fx.R(0f, 1f) < .5f ? new Color(1f, .45f, .08f) : new Color(1f, .8f, .15f), -4f, Vector3.up * 2.4f, 1f, .25f); } }

        // ---- plates on the belts: a clean cut is worth a bite
        void Plates() { foreach (var p in plates) p?.Dispose(); plates.Clear(); plateGone.Clear(); var m = belts && !Run.Quiet ? Run.Prop("plate") : null; if (m == null) return; for (int i = 0; i < 14; i++) { plates.Add(new PitRig(m, Run.Stage, "Plate " + i)); plateGone.Add(0f); } }
        void Belts(float dt)
        {
            float clock = Run.Clock * .55f; for (int i = 0; i < plates.Count; i++)
            {
                if (plateGone[i] > 0f) { plateGone[i] -= dt; if (plateGone[i] <= 0f) plates[i].Root.gameObject.SetActive(true); continue; } bool left = i % 2 == 0; Vector3 a = Mark(left ? "beltL1" : "beltR1"), b = Mark(left ? "beltL2" : "beltR2"); float length = Vector3.Distance(a, b), at = Mathf.Repeat(clock + i * length / plates.Count, length); var p = Vector3.MoveTowards(a, b, at); plates[i].Root.position = p; plates[i].Light = Run.Floor.LightAt(p + Vector3.up * .3f); plates[i].Step(dt);
                foreach (var body in Run.Bodies) { var you = body as PitSelf; if (you == null || !you.Standing || (p - you.Chest).sqrMagnitude > 5f) continue; for (int h = 0; h < 2; h++) { var hand = you.Hands[h]; if (!hand.Tracked || hand.V.magnitude < 2.4f) continue; Vector3 tip = hand.At + hand.Forward * .8f, on = hand.At + Vector3.ClampMagnitude(Vector3.Project(p - hand.At, tip - hand.At), .8f); if ((on - p).magnitude > .24f) continue; plateGone[i] = 14f; plates[i].Root.gameObject.SetActive(false); you.Heal(3f, 0f); Run.Sound.Play("cleaver_stick", p, .7f); Run.Fx.Burst(PitBit.Confetti, p + Vector3.up * .1f, 12, 3f, .1f, .8f, new Color(1f, .55f, .45f), 6f); Run.Fx.Pop(PitBit.Heart, p + Vector3.up * .3f, .1f, .35f, .6f, new Color(1f, .4f, .5f)); break; } }
            }
        }

        // ---------------------------------------------------------------- the soup

        float Level { get { return soup < Boil ? 0f : soup < Boil + .9f ? Peak * (soup - Boil) / .9f : soup < Drain ? Peak : soup < Dry ? Peak * (1f - (soup - Drain) / (Dry - Drain)) : 0f; } }
        float ground;
        void Soup(float dt)
        {
            if (soup == 0f && !Run.Quiet) { Run.Fx.Extra -= DrawSoup; Run.Fx.Extra += DrawSoup; } ground = Mark("arm1").y; float before = soup; soup += dt; if (before < Boil && soup >= Boil) { Run.Sound?.Play("water_step", Mark("boss"), 1f); Run.Shake(Mark("boss"), 1f); } float level = Level; if (soup > Dry) { soup = -1f; if (Run.Fx != null) Run.Fx.Extra -= DrawSoup; props_("goal", 0, 0, Vector3.zero, "CUT THE ARMS"); return; }
            if (level < .08f || (soupTick -= dt) > 0f) return; soupTick = .6f; var was = Run.Blame; Run.Blame = "soup"; foreach (var b in Run.Bodies) if (b.Owned && b.Standing && b.Feet.y < ground + level - .04f) { b.Hurt(3f, b.Feet, PitPain.Fire, Vector3.zero); b.Slow(.7f, .7f); } Run.Blame = was;
        }
        void DrawSoup(PitFx fx)
        {
            float level = Level; if (level <= 0f) return; var middle = Mark("boss"); middle.y = ground + level; var ink = new Color32(255, 128, 38, 255); var pale = new Color32(255, 176, 84, 255); for (int ring = 0; ring < 4; ring++) { float r = 5f + ring * 2.9f; int n = 10 + ring * 5; for (int i = 0; i < n; i++) { float a = (i + ring * .5f) * 6.2832f / n; var c = middle + new Vector3(Mathf.Sin(a) * r, .012f * Mathf.Sin(soup * 2f + i * 1.7f), Mathf.Cos(a) * r); Vector3 x = Vector3.right * 2.3f, z = Vector3.forward * 2.3f; fx.Quad(c - x - z, c - x + z, c + x + z, c + x - z, PitBit.Disc, ink); } }
            for (int i = 0; i < 16; i++) { float a = i * 2.4f + soup * .12f, r = 5.5f + (i * 7 % 10) * .95f; var c = middle + new Vector3(Mathf.Sin(a) * r, .03f, Mathf.Cos(a) * r); float s = .35f + .3f * Mathf.Repeat(soup * .8f + i * .37f, 1f); fx.Quad(c + new Vector3(-s, 0, -s), c + new Vector3(-s, 0, s), c + new Vector3(s, 0, s), c + new Vector3(s, 0, -s), PitBit.Ring, pale); }
        }

        // ---------------------------------------------------------------- help for test players (they see fire and circles, but not a rising soup)

        internal override Vector3? PilotGoal(PitBody b)
        {
            if (burning && Errand.HasValue) for (int i = 1; HasMark("burner" + i); i++) { var at = Mark("burner" + i); float gap = b.Feet.x - at.x; if (gap > .55f && gap < 1.5f && (Hot(i, .15f) || Hot(i, .7f))) return b.Feet; } return base.PilotGoal(b);
        }
        /// <summary>For the test pilot: a toaster in a hatch is on no floor it knows; the place to be is right before it.</summary>
        Vector3? AtHatch(PitBody b)
        {
            Vector3? best = null; float least = 1e9f; foreach (var f in Run.Foes)
            {
                if (f.Dead || f.Kind != "popper" || f.Variant != 1) continue; for (int i = 0; i < 8; i++) { var p = f.Pos + Quaternion.Euler(0, i * 45f, 0) * Vector3.forward * 1.25f; p.y = b.Feet.y; float d = (p - b.Feet).sqrMagnitude; if (d < least && Run.Floor.Nav.Walkable(p, .3f)) { least = d; best = p; } }
            }
            return least > 80f ? null : best;
        }
        /// <summary>For the test pilot: something on a pedestal is taken before anybody is woken.</summary>
        Vector3? OnStand(PitBody b)
        {
            foreach (var f in Run.Foes) if (!f.Dead && !f.Is(PitMood.Safe)) return null; foreach (var i in Run.Items.All) if (i.Stand && !i.Gone && !i.Had.Contains(b.Index) && Run.Floor.RoomAt(i.At + Vector3.up * .3f) == RoomNow && (i.At - b.Feet).sqrMagnitude < 400f) return i.At; return null;
        }
        /// <summary>For the test pilot: with nothing left to shoot, a box of ammunition is worth a run, as for anybody.</summary>
        Vector3? Reload(PitBody b, PitPilot pilot)
        {
            Vector3? best = null; float least = 400f; foreach (var i in Run.Items.All) { if (i.Gone || i.What != "ammo" || i.Had.Contains(b.Index) || Run.Floor.RoomAt(i.At + Vector3.up * .3f) != RoomNow) continue; float d = (i.At - b.Feet).sqrMagnitude; if (d < least) { least = d; best = i.At; } } if (best == null) return null;
            bool gun = false, inside = false; foreach (char c in pilot.Bag) { if (c == '(') gun = inside = true; else if (c == ')') inside = false; else if (inside && c >= '1' && c <= '9') return null; } return gun ? best : null;
        }
        /// <summary>For the test pilot: when the soup comes, up on the nearest counter, sooner or later as its wits allow.</summary>
        internal override Vector3? PilotMust(PitBody b)
        {
            var man = b as PitPuppet; if (b.Grip != null) return null; if (man == null || man.Pilot == null) return soup < 1.4f || soup > Drain ? (Vector3?)null : High(b); /* the walker of the real game reads GET UP HIGH like anybody */ if (soup < 0f || soup > Drain) return OnStand(b) ?? Reload(b, man.Pilot) ?? AtHatch(b); if (soup < .5f + (1f - man.Pilot.Skill) * 2.2f) return null;
            return High(b);
        }
        Vector3? High(PitBody b)
        {
            Vector3? best = null; float least = 90f; for (int i = 1; HasMark("high" + i); i++) { var at = Mark("high" + i); float d = PitNav.Flat(at - b.Feet).magnitude; if (d < least) { least = d; best = at; } } return best;
        }
    }

#if UNITY_EDITOR
    /// <summary>The same story in plain boxes, from floors/death-by-catering-plan.json: for tests before the real rooms are built.</summary>
    internal sealed class CateringGray : DeathByCatering
    {
        const string Plan = "/home/you/ashfall/campaign/speed/pit/floors/death-by-catering-plan.json"; internal override string Slug { get { return "dbc-gray"; } } internal override string Floor { get { return ""; } } internal override string Tunes { get { return "death-by-catering"; } } bool built;
        protected override Beat[] Write() { if (!built) { built = true; Build(); } return base.Write(); }
        void Build()
        {
            const System.Reflection.BindingFlags any = System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance; var floor = Run.Floor; var plain = Run.Stage.Find("Plain yard"); if (plain != null) { plain.gameObject.SetActive(false); UnityEngine.Object.Destroy(plain.gameObject); } floor.Rooms.Clear(); floor.Doors.Clear(); ((Dictionary<string, int>)typeof(PitFloor).GetField("roomAt", any).GetValue(floor)).Clear();
            var data = PitNode.Parse(System.IO.File.ReadAllText(Plan)); typeof(PitFloor).GetMethod("Read", any).Invoke(floor, new object[] { data }); var root = new GameObject("Gray boxes").transform; root.SetParent(Run.Stage, false); var paint = new Material(Shader.Find("Universal Render Pipeline/Unlit") ?? Shader.Find("Unlit/Color"));
            void Box(Vector3 low, Vector3 high, Color ink) { var size = high - low; if (size.x < .01f || size.y < .01f || size.z < .01f) return; var g = GameObject.CreatePrimitive(PrimitiveType.Cube); g.transform.SetParent(root, false); g.transform.position = (low + high) * .5f; g.transform.localScale = size; g.layer = 0; var m = new Material(paint); m.color = ink; if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", ink); g.GetComponent<Renderer>().sharedMaterial = m; }
            foreach (var r in floor.Rooms) foreach (var b in r.Boxes)
            {
                var wall = Color.Lerp(r.Light, new Color(.35f, .35f, .4f), .6f); Vector3 a = b.min, c = b.max; const float t = .24f; Box(new Vector3(a.x - t, a.y - .5f, a.z - t), new Vector3(c.x + t, a.y, c.z + t), wall * .8f); for (int side = 0; side < 4; side++)
                {
                    bool alongX = side < 2; float at = side == 0 ? a.z - t : side == 1 ? c.z : side == 2 ? a.x - t : c.x, from = alongX ? a.x - t : a.z - t, to = alongX ? c.x + t : c.z + t; var cuts = new List<Vector3>(); foreach (var d in floor.Doors) { if (Mathf.Abs((alongX ? d.At.z : d.At.x) - (at + t * .5f)) > .5f) continue; float mid = alongX ? d.At.x : d.At.z; if (mid < from || mid > to) continue; cuts.Add(new Vector3(mid - d.Wide * .5f, mid + d.Wide * .5f, d.High)); } cuts.Sort((p, q) => p.x.CompareTo(q.x)); float x = from;
                    void Piece(float u, float v, float y0, float y1) { if (alongX) Box(new Vector3(u, y0, at), new Vector3(v, y1, at + t), wall); else Box(new Vector3(at, y0, u), new Vector3(at + t, y1, v), wall); }
                    foreach (var k in cuts) { Piece(x, k.x, a.y, c.y); Piece(k.x, k.y, a.y + k.z, c.y); x = k.y; } Piece(x, to, a.y, c.y);
                }
            }
            foreach (var d in floor.Doors) { var side = Quaternion.Euler(0, d.Yaw, 0) * Vector3.right * (d.Wide * .5f); var deep = Quaternion.Euler(0, d.Yaw, 0) * Vector3.forward * .5f; Vector3 p = d.At - side - deep, q = d.At + side + deep; Box(new Vector3(Mathf.Min(p.x, q.x), d.At.y - .5f, Mathf.Min(p.z, q.z)), new Vector3(Mathf.Max(p.x, q.x), d.At.y - .001f, Mathf.Max(p.z, q.z)), Color.gray); }
            foreach (var s in data["solids"].Rows) { var b = s["box"]; Box(floor.World(new Vector3(b[0].F(), b[1].F(), b[2].F())), floor.World(new Vector3(b[3].F(), b[4].F(), b[5].F())), new Color(.75f, .55f, .35f)); }
            Physics.SyncTransforms(); var all = floor.Rooms[0].Boxes[0]; var boxes = new List<Bounds[]>(); foreach (var r in floor.Rooms) { boxes.Add(r.Boxes); foreach (var b in r.Boxes) all.Encapsulate(b); } floor.Nav = new PitNav(all, floor.Mask); var build = floor.Nav.Build(boxes, 99f); while (build.MoveNext()) { } var dress = typeof(PitFloor).GetMethod("Dress", any); foreach (var d in floor.Doors) { dress.Invoke(floor, new object[] { d, Run }); floor.Nav.Shut(d.At, d.Yaw, d.Wide, true); } Debug.Log("PIT gray boxes: " + floor.Rooms.Count + " rooms, " + floor.Nav.Nodes + " places to stand");
        }
    }
#endif
}
#endif
