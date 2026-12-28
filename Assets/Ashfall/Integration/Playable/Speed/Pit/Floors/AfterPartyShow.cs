#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>What every machine does by itself at the party: stickers on your own body, one gift out of three, the floor that burns on the beat, the ball, the bubbles, the light. The host only says when.</summary>
    internal sealed partial class AfterParty
    {
        static readonly Color hot = new Color(1f, .18f, .57f), amber = new Color(1f, .67f, .18f), cyan = new Color(.25f, .85f, 1f), violet = new Color(.55f, .3f, 1f);
        bool drawing, hooked, dark, ballOn, bubbleOn; float dimTo = 1f, dimBy = 2f, pulse; int beatWas = -1, spot; readonly string[] first = new string[8]; internal readonly int[] Worn = new int[PitWear.Kinds];

        /// <summary>Somebody starts over in the middle of an evening: the wave they had reached, how many were beaten.</summary>
        internal event Action<int, int> Broken;
        /// <summary>The evening begins (again): empty pockets except what everybody took from the rack, no stickers.</summary>
        protected override void Fresh(int room)
        {
            if (!hooked) { hooked = true; Run.Items.Taken += Took; Run.Killed += Fell; } if (!drawing) { drawing = true; if (!Run.Quiet) Run.Fx.Extra += Draw; }
            if (Fought > 0 && !Over) Broken?.Invoke(Fought, Kills); dark = ballOn = bubbleOn = Over = on = sold = false; dimTo = 1f; dimBy = 9f; spot = 0; Wave = Fought = 0; tileAt = -1f; last = before = -1; lucky = 0; offered.Clear(); armory.Clear(); lately.Clear(); turn.Clear(); killsBefore = 0; killsBefore = Kills; Array.Clear(Worn, 0, Worn.Length);
            Meaner(1); Unpin(); Dress(); foreach (var b in Run.Bodies) { if (!b.Owned) continue; b.Wear = new PitWear(b); var who = b; b.Wear.Got = (kind, n) => Wears(who, kind, n); if (Floor0(room)) first[b.Index % 8] = null; else Strip(b, first[b.Index % 8]); }
        }
        // ---- scenery that belongs to the house, not to the story: every machine puts it up by itself, also one that comes in late
        void Dress()
        {
            housed = true; record = 0; armTurn = armFrom = armTo = 0f; armAt = -99f; if (Run.Quiet) return; int hall = Index("02"); Vector3 at; float yaw; Put("arm|party_arm", Center + Vector3.up * ArmLow, 0); Put("tone|party_tone", Center + Vector3.up * ArmLow, 0); Put("ball|mirrorball", Center + Vector3.up * BallHome, 180);
            if (Run.Floor.Mark(Index("01"), "tonight", out at, out yaw)) Put("bill|party_bill_" + Which, at, Mathf.RoundToInt(yaw)); string[] band = { "drumkit", "bassamp", "amp" }; for (int i = 0; i < band.Length; i++) if (Run.Floor.Mark(hall, "band" + (i + 1), out at, out yaw)) { Put("band" + i + "|" + band[i], at, Mathf.RoundToInt(yaw)); props["band" + i].Rig?.SetBase("play"); }
        }
        bool Floor0(int room) { return Run.Floor.Rooms[room].Id == "01"; }
        /// <summary>Back to the one thing from the rack.</summary>
        void Strip(PitBody b, string what)
        {
            var man = b as PitPuppet; if (man != null) { man.Pilot?.Only(what); return; } var you = b as PitSelf; if (you == null) return; you.Tools.Clear(); you.Tools.Awake = true; if (what != null && !you.Tools.Take(what, null)) you.Tools.Owe(what); you.Save();
        }
        void Wears(PitBody b, int kind, int n)
        {
            if (kind == PitWear.Lucky) Request("lucky", n, b.Feet, "", b); Worn[kind] = n; order.Remove(kind); order.Add(kind); if (Run.Quiet || !(b is PitSelf)) return; Performed?.Invoke("slam", 1, 0, Vector3.zero, PitWear.Titles[kind] + (n > 1 ? " x" + n : "") + "|" + PitWear.Lines[kind]);
            Run.Fx.Pop(PitBit.Star, b.Chest + b.Look * .5f, .1f, .8f, .3f, hot); Run.Fx.Confetti(b.Chest + b.Look * .6f, 14, 2.4f);
        }
        /// <summary>One of the three: the others are gone for whoever took one.</summary>
        void Took(PitItem i, PitBody b)
        {
            if (RoomNow < 0 || i.Falls || i.Used || !AtBar(i.At)) return; if (Floor0(RoomNow)) first[b.Index % 8] = i.What; foreach (var o in Run.Items.All.ToArray()) if (o != i && !o.Gone && !o.Used && !o.Falls && AtBar(o.At)) { o.Had.Add(b.Index); Run.Items.Hide(o); }
        }
        static readonly string[] Stands = { "gift1", "gift2", "gift3", "gift4", "gift5", "rack1", "rack2" };
        internal override bool First(PitItem i) { return RoomNow >= 0 && !i.Falls && !i.Used && AtBar(i.At); }
        bool AtBar(Vector3 at) { foreach (string s in Stands) { Vector3 m; float yaw; if (Run.Floor.Mark(RoomNow, s, out m, out yaw) && PitNav.Flat(m - at).sqrMagnitude < .09f) return true; } return false; }
        void Fell(PitFoe f, int by) { if (by < 0 || by >= Run.Bodies.Count) return; var b = Run.Bodies[by]; if (b.Owned && b.Wear != null && b.Wear.Pleased()) Request("treat", 0, f.Pos, "", b); }

        internal override void Perform(string word, int a, int b, Vector3 v, string text)
        {
            base.Perform(word, a, b, v, text); switch (word)
            {
                case PitCareer.LevelWord: Meaner(Mathf.Max(1, Wave)); break; /* somebody chose another difficulty: as sharp as this wave is */
                case "wave": LastTitle = b < 0 || b >= Recipes.Length ? "headliner" : Recipes[b].Title; Wave = Fought = a; Meaner(a); foreach (var body in Run.Bodies) if (body.Owned) body.Wear?.NewWave(); Down(a); break;
                case "break": Wave = a; Swap(b); if (!Run.Quiet) Run.Sound.Play("crowd_roar", Run.Eye + Vector3.up * 3f, .5f); break;
                case "shut": foreach (var i in Run.Items.All.ToArray()) if (!i.Gone && (AtBar(i.At) || i.Falls && i.Age > 40f || i.Used && i.Age > 90f)) { if (!Run.Quiet) Run.Fx.Burst(PitBit.Puff, Run.Items.Center(i), 3, .8f, .16f, .4f, new Color(.75f, .6f, .85f), .5f); Run.Items.Remove(i); } break;
                case "over": Over = true; if (!Run.Quiet) Performed?.Invoke("slam", 1, 0, Vector3.zero, (sold ? "GOOD NIGHT" : a < Early ? "ALREADY?" : "PARTY IS OVER") + "|WAVE " + a + " · " + b + " BEATEN"); break;
                case "door!": Watch(v); break; case "in": Comes(v, text); break; case "open": Opens(); break;
                case "star": star_ = a != 0; if (a == 0) spot = 0; break;
                case "spot": spot = a; break;
                case "trick": Begin(a, b, v); break;
                case "tiles": tileAt = Run.Clock; tilePattern = a; tileTurn = b; tileLit = false; break;
                case "sold": sold = true; Cheer(); break; case "cheer": Cheer(); break;
            }
        }
        bool star_; void Cheer() { if (Run.Quiet) return; Run.Sound.Play("crowd_roar", Run.Eye + Vector3.up * 4f, 1f); for (int i = 0; i < 5; i++) Run.Fx.Confetti(Center + Quaternion.Euler(0, i * 72f, 0) * Vector3.forward * 5f + Vector3.up * 4f, 26, 6f); }
        protected override void Dim(float to, float seconds) { dimTo = to; dimBy = 1f / Mathf.Max(.1f, seconds); }

        // ---------------------------------------------------------------- the floor plays along

        /// <summary>1 tiles, 2 ball, 3 dark, 4 bubbles. Host: which one tonight's wave gets, never the same twice.</summary>
        int Trick() { int t; do t = new[] { 1, 2, 4 }[Dice.Next(3)]; while (t == ringer); return ringer = t; }
        static readonly string[] TrickNames = { "", "THE FLOOR BURNS ON BEAT", "MIND THE BALL", "THE LIGHTS GO OUT", "BUBBLES LIFT YOU UP" };
        /// <summary>Announced a bar before it starts; it ends with the wave.</summary>
        IEnumerator Tricks(int which)
        {
            if (which == 0) yield break; yield return which == 3 ? .1f : 5f; if (!on || Run.Alive == 0) yield break; Goal(TrickNames[which]); Sting("sting", 1.2f); yield return NextBeat(4); yield return NextBeat(4); Tell("trick", which, Dice.Next(360));
            for (int n = 0; on && Fighting; n++) { if (which == 1) { Tell("tiles", Dice.Next(5), Dice.Next(12)); yield return NextBeat(4); yield return NextBeat(4); yield return NextBeat(4); } else yield return .5f; } Tell("trick", 0);
        }
        bool Fighting { get { return Run.Alive > 0 || sending; } } bool sending;
        void Begin(int kind, int turn_, Vector3 v)
        {
            ballOn = kind == 2; bubbleOn = kind == 4; dark = kind == 3; trickAt = Run.Clock; trickTurn = turn_; if (kind == 0) tileAt = -1f; if (kind == 3) Dim(.38f, 1.2f); else if (!star_) Dim(1f, 1f); if (Run.Quiet) return; if (kind == 3) Run.Sound.Play("lamp_out", Run.Eye + Vector3.up * 2f, 1f);
        }
        float trickAt, tileAt = -1f; int trickTurn, tilePattern, tileTurn; bool tileLit; readonly Dictionary<PitBody, float> struck = new Dictionary<PitBody, float>(); readonly Dictionary<PitFoe, float> bumped = new Dictionary<PitFoe, float>();
        internal const float Ring = 2.5f; Vector3 center; bool found; internal Vector3 Center { get { if (!found && RoomNow >= 0) { Vector3 at; float yaw; int hall = Index("02"); if (Run.Floor.Mark(hall, "center", out at, out yaw)) { center = at; found = true; } } return center; } }
        /// <summary>Does this tile (ring 0 to 2 from the middle, sector 0 to 11) burn in this figure?</summary>
        bool Burns(int ring, int sector)
        {
            int s = (sector + tileTurn) % 12; switch (tilePattern) { case 0: return ring == 2; case 1: return ring == 1; case 2: return s % 3 == 0; case 3: return s < 6; default: return (s + ring) % 2 == 0 && ring > 0; }
        }
        static Vector3 Polar(float r, float degrees) { float a = degrees * Mathf.Deg2Rad; return new Vector3(Mathf.Sin(a) * r, 0f, Mathf.Cos(a) * r); }
        float BeatLong { get { return Run.Score == null ? .45f : Run.Score.BeatSeconds; } }
        void Tiles()
        {
            if (tileAt < 0f) return; float age = Run.Clock - tileAt, bar = BeatLong * 4f; if (!tileLit && age >= bar)
            {
                tileLit = true; var was = Run.Blame; Run.Blame = "the floor"; for (int ring = 0; ring < 3; ring++) for (int s = 0; s < 12; s++) { if (ring == 0 && s % 4 != 1 || !Burns(ring, s)) continue; Run.Hazards.Pool(PitPatchKind.Fire, Center + Polar(ring == 0 ? 1.4f : ring * Ring + 1.25f, s * 30f), ring == 0 ? .8f : 1.05f + .1f * ring, BeatLong * 2.5f, 20f); }
                Run.Blame = was; if (!Run.Quiet) Run.Sound.Play("burner", Center + Vector3.up, .9f);
            }
            if (age > bar + BeatLong * 3f) tileAt = -1f;
        }

        // The ball: hangs from the middle of the ceiling and swings right through, once in four beats, in a plane that turns.
        const float Rope = 8.4f, BallSize = .8f, BallHome = 7.9f, ArmLow = 9.56f; Vector3 ballWas; internal Vector3 BallAt(float clock)
        {
            float t = clock - trickAt, wide = 6.4f * Mathf.Clamp01(t / 3f), k = Mathf.Sin(t * Mathf.PI * 2f / (BeatLong * 8f)); var way = Polar(1f, trickTurn + t * 7f); float x = wide * k; return Center + way * x + Vector3.up * (9.6f - Mathf.Sqrt(Rope * Rope - x * x));
        }
        void Ball(float dt)
        {
            Prop p; props.TryGetValue("ball", out p); if (!ballOn) { if (p != null && p.Rig != null) { var up = Center + Vector3.up * BallHome; p.Rig.Root.position = Vector3.MoveTowards(p.Rig.Root.position, up, dt * 5f); p.Rig.Root.Rotate(0, dt * 25f, 0, Space.World); } ballWas = Vector3.zero; return; }
            var at = BallAt(Run.Clock); var v = ballWas == Vector3.zero ? Vector3.zero : (at - ballWas) / Mathf.Max(.001f, dt); ballWas = at; if (p != null && p.Rig != null) { p.Rig.Root.position = at; p.Rig.Root.Rotate(0, dt * 60f, 0, Space.World); p.Rig.Glow = 1.5f; } if (Run.Clock - trickAt < 1.5f) return; float speed = v.magnitude;
            foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; float t; if (struck.TryGetValue(b, out t) && Run.Clock - t < 1.4f) continue; Vector3 on_; if (b.Miss(at, at, out on_) > BallSize + PitBody.Thick) continue; struck[b] = Run.Clock; var was = Run.Blame; Run.Blame = "the ball"; b.Hurt(14f, at, PitPain.Bash, (PitNav.Flat(v).normalized + Vector3.up * .4f) * Mathf.Min(9f, 3f + speed)); Run.Blame = was; if (!Run.Quiet) { Run.Sound.Play("shot_blocked", at, 1f); Run.Fx.Burst(PitBit.Spark, at, 14, 5f, .14f, .7f, Color.white); } }
            if (!Run.Host) return; foreach (var f in Run.Foes.ToArray()) { if (f.Dead || !f.Targetable) continue; float t; if (bumped.TryGetValue(f, out t) && Run.Clock - t < 1.4f || f.Gap(at, at) > BallSize) continue; bumped[f] = Run.Clock; f.Wound(26f, f.Middle, PitNav.Flat(v).normalized * 8f + Vector3.up * 2f, PitPain.Bash, -1, .8f); }
        }

        // Bubbles: three places where they rise. Step in and they carry you up, high enough for the gallery.
        internal Vector3 Bubble(int i) { return Center + Polar(5.2f, trickTurn + i * 120f); }
        void Bubbles()
        {
            if (!bubbleOn) return; for (int i = 0; i < 3; i++) { var at = Bubble(i); foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing || PitNav.Flat(b.Feet - at).magnitude > .85f || Mathf.Abs(b.Feet.y - at.y) > .5f) continue; float t; if (struck.TryGetValue(b, out t) && Run.Clock - t < 1.6f) continue; struck[b] = Run.Clock; b.SafeFor = Mathf.Max(b.SafeFor, .5f); if (b is PitSelf) { var out_ = PitNav.Flat(b.Look).normalized * 2f + Vector3.up * 9f; SpeedModifierBus.RaiseVelocityImpulse(out_.normalized, out_.magnitude); } if (!Run.Quiet) { Run.Sound.Play("mamahoard_vanspin", at, .5f); Run.Fx.Burst(PitBit.Ring, at + Vector3.up * .5f, 14, 4f, .3f, .9f, cyan, -4f, Vector3.up, .5f); } } }
        }

        // ---------------------------------------------------------------- the arm that changes the record

        float armTurn, armFrom, armTo, armAt = -99f; int record; bool landed = true; const float ArmTakes = 7.2f; static readonly Color[] labels = { new Color(1f, .18f, .57f), new Color(1f, .67f, .18f), new Color(.25f, .85f, 1f), new Color(.72f, 1f, .2f), new Color(.6f, .35f, 1f), new Color(1f, .35f, .15f) };
        void Swap(int color) { record = color; armFrom = armTo; armTo = armFrom + 180f; armAt = Run.Clock; landed = false; Prop p; if (props.TryGetValue("arm", out p)) p.Rig?.Play("swap"); if (props.TryGetValue("tone", out p)) p.Rig?.Play("swap"); if (!Run.Quiet) Run.Sound.Play("conveyor", Center + Vector3.up * 7f, 1f); }
        /// <summary>The turret under the hub: lifts both records, turns half round, lays the next one down where the needle waits.</summary>
        void Arm()
        {
            float t = (Run.Clock - armAt) / ArmTakes; float k = Mathf.Clamp01((t - .22f) / .52f); armTurn = Mathf.Lerp(armFrom, armTo, k * k * (3f - 2f * k)); Prop p; if (props.TryGetValue("arm", out p) && p.Rig != null) p.Rig.Root.rotation = Quaternion.Euler(0, armTurn, 0); if (landed || t < .93f) return; landed = true; if (Run.Quiet) return;
            Run.Sound.Play("record_hit", Center + new Vector3(0, 7f, 5.6f), 1f); Run.Fx.Burst(PitBit.Spark, Center + new Vector3(0, 7.2f, 6f), 18, 5f, .16f, .8f, amber); Run.Fx.Burst(PitBit.Note, Center + new Vector3(0, 6.8f, 5f), 8, 3f, .3f, 1.4f, labels[record % 6], -1f);
        }
        void Down(int wave) { if (!Run.Quiet) { Run.Sound.Play("amp_wake", Center + Vector3.up * 6f, .6f); Run.Fx.Pop(PitBit.Star, Center + Vector3.up * 7f, .5f, 4f, .3f, amber); } }

        /// <summary>What stands in the hall is drawn only while the hall is.</summary>
        void House() { if (Run.Quiet) return; bool seen = Run.Floor.Drawn(Index("02")); if (seen == housed) return; housed = seen; foreach (string n in inHall) { Prop p; if (props.TryGetValue(n, out p) && p.Rig != null) p.Rig.Renderer.enabled = seen; } }
        bool housed = true; static readonly string[] inHall = { "arm", "tone", "ball", "band0", "band1", "band2" };

        // ---------------------------------------------------------------- every frame

        internal override void Frame(float dt)
        {
            base.Frame(dt); if (RoomNow < 0) return; Falls(dt); House(); Run.Floor.Dim = Mathf.MoveTowards(Run.Floor.Dim, dimTo, dt * dimBy); int beat = (int)Math.Floor(DeadBrain.BeatOf(Run)); bool tock = beat != beatWas; beatWas = beat; pulse = tock ? 1f : Mathf.Max(0f, pulse - dt * 3f); Tiles(); Ball(dt); Bubbles(); Arm(); Badges(dt);
        }

        void Draw(PitFx fx)
        {
            if (RoomNow < 0) return; DrawWorn(fx); if (!housed) return; DrawDoor(fx); var mid = Center + Vector3.up * .03f; int beat = beatWas; bool warn = tileAt >= 0f && !tileLit; float age = Run.Clock - tileAt, bar = BeatLong * 4f, blink = .35f + .65f * Mathf.Clamp01(age / bar) * (.5f + .5f * Mathf.Sin(age * 12f));
            for (int ring = 0; ring < 3; ring++) for (int s = 0; s < 12; s++)
            {
                bool burns = tileAt >= 0f && Burns(ring, s); int roll = ((s * 7 + ring * 5 + beat * 11) % 12 + 12) % 12; bool lit = roll < (star_ ? 4 : 3); if (!burns && !lit) continue; float r0 = ring * Ring + .12f, r1 = (ring + 1) * Ring - .1f, half = ring == 0 ? 12.7f : 13.6f, a0 = s * 30f - half, a1 = s * 30f + half; Color ink; if (burns) { ink = Color.Lerp(amber, new Color(1f, .1f, .05f), warn ? blink : 1f); ink.a = warn ? blink : .55f; } else { ink = ring == 0 ? cyan : (s + ring + beat) % 2 == 0 ? hot : violet; ink.a = (.18f + .5f * pulse) * (dark ? .5f : 1f); }
                float am = s * 30f, dull = ink.a; ink.a = dull * .62f; fx.Fill(mid + Polar(r0, a0), mid + Polar(r1, a0), mid + Polar(r1, am), mid + Polar(r0, am), ink); fx.Fill(mid + Polar(r0, am), mid + Polar(r1, am), mid + Polar(r1, a1), mid + Polar(r0, a1), ink);
                float q0 = Mathf.Lerp(r0, r1, ring == 0 ? .34f : .14f), q1 = Mathf.Lerp(r0, r1, .86f), b0 = s * 30f - 10.4f, b1 = s * 30f + 10.4f; ink.a = dull * .5f; var up = Vector3.up * .004f; fx.Fill(mid + up + Polar(q0, b0), mid + up + Polar(q1, b0), mid + up + Polar(q1, am), mid + up + Polar(q0, am), ink); fx.Fill(mid + up + Polar(q0, am), mid + up + Polar(q1, am), mid + up + Polar(q1, b1), mid + up + Polar(q0, b1), ink);
            }
            Prop arm; if (props.TryGetValue("arm", out arm) && arm.Rig != null) for (int i = 0; i < 2; i++)
            { // the label of the record: another color every wave
                Vector3 at; if (!arm.Rig.TryPoint(i == 0 ? "labelA" : "labelB", out at)) continue; var face = arm.Rig.PointTurn(i == 0 ? "labelA" : "labelB"); bool plays = (Mathf.RoundToInt(armTo / 180f) + i) % 2 == 0; Vector3 u = face * Vector3.right * .74f, w2 = face * new Vector3(0f, -.7071f, i == 0 ? .7071f : -.7071f) * .74f; // the records hang at 45 degrees, faces down and inward
                fx.Quad(at - u - w2, at - u + w2, at + u + w2, at + u - w2, PitBit.Disc, labels[(plays ? record : record + 1) % 6]);
            }
            if (!ballOn && props.TryGetValue("ball", out arm) && arm.Rig != null) fx.Cord(Center + Vector3.up * 9.56f, arm.Rig.Root.position + Vector3.up * .5f, .03f, new Color(.7f, .7f, .8f), Run.Eye);
            if (bubbleOn) for (int i = 0; i < 3; i++) { var at = Bubble(i) + Vector3.up * .04f; float w = .85f + .06f * Mathf.Sin(Run.Clock * 5f + i); Lie(fx, at, w, PitBit.Ring, cyan); for (int k = 0; k < 7; k++) { float up = Mathf.Repeat(Run.Clock * .7f + k * .143f + i * .31f, 1f), side = k * 2.4f + Run.Clock; var c = at + new Vector3(Mathf.Sin(side) * .5f, up * 4.2f, Mathf.Cos(side) * .5f); Face(fx, c, .1f + .12f * ((k * 5 + i) % 4) / 3f, PitBit.Ring, new Color(cyan.r, cyan.g, cyan.b, 1f - up * up)); } }
            if (ballOn) { var at = BallAt(Run.Clock); var top = Center + Vector3.up * 9.6f; fx.Cord(top, at + Vector3.up * BallSize, .03f, new Color(.7f, .7f, .8f), Run.Eye); var low = Center + PitNav.Flat(at - Center) + Vector3.up * .05f; Lie(fx, low, .9f, PitBit.Disc, new Color(0f, 0f, 0f, .45f)); for (int i = -4; i <= 4; i++) { float x = i * 1.5f; Lie(fx, Center + Polar(x, trickTurn + (Run.Clock - trickAt + .6f) * 7f) + Vector3.up * .045f, .16f, PitBit.Spark, new Color(1f, .3f, .3f, .8f)); } }
            if (spot > 0) { var f = Run.Find(spot); if (f != null && !f.Dead) Cone(fx, f.Pos, 1.6f + f.Radius, new Color(1f, .86f, .5f, .5f)); } if (dark) for (int i = 0; i < 4; i++) { float t = Run.Clock * (.23f + .05f * i) + i * 1.7f; Cone(fx, Center + new Vector3(Mathf.Sin(t) * 5.5f, 0, Mathf.Cos(t * 1.3f + i) * 5.5f), 1.9f, i % 2 == 0 ? new Color(1f, .5f, .8f, .5f) : new Color(.6f, .9f, 1f, .5f)); }
        }
        void Lie(PitFx fx, Vector3 at, float w, PitBit cell, Color ink) { fx.Quad(at + new Vector3(-w, 0, -w), at + new Vector3(-w, 0, w), at + new Vector3(w, 0, w), at + new Vector3(w, 0, -w), cell, ink); }
        void Face(PitFx fx, Vector3 at, float w, PitBit cell, Color ink) { Vector3 r = Run.Gaze * Vector3.right * w, u = Run.Gaze * Vector3.up * w; fx.Quad(at - r - u, at - r + u, at + r + u, at + r - u, cell, ink); }
        /// <summary>A spot from the ceiling: a round patch of light and two thin edges of the beam.</summary>
        void Cone(PitFx fx, Vector3 at, float w, Color ink)
        {
            var floor = new Vector3(at.x, Center.y + .035f, at.z); Lie(fx, floor, w, PitBit.Disc, ink); var from = Center + (floor - Center) * .35f + Vector3.up * 9.2f; var side = Vector3.Cross(Vector3.up, PitNav.Flat(Run.Eye - floor)).normalized; ink.a *= .3f; fx.Quad(floor - side * w * .92f, from - side * .18f, from + side * .18f, floor + side * w * .92f, PitBit.Disc, ink);
        }
    }
}
#endif
