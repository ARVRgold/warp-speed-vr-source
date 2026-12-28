#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Text;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>How the bytes travel: the room (Networking/R33LanSession.Pit.cs), or a test's paper cups and string.</summary>
    internal interface IPitWire
    {
        bool Host { get; } int Own { get; } bool Live { get; } /// <summary>Is somebody in this slot (host)?</summary>
        bool Taken(int slot); string Name(int slot); void Send(int slot, byte[] words); bool Receive(out int slot, out byte[] words); void SendState(int slot, byte[] state); bool ReceiveState(out int slot, out byte[] state);
    }

    /// <summary>A friend, as this machine sees them. Only their own machine decides what hits them.</summary>
    internal sealed class PitMirror : PitBody
    {
        internal Vector3 NetFeet, NetV, NetTool; internal float NetTall = 1.65f, NetYaw, NetPitch, Age = 9f; internal Quaternion NetToolTurn = Quaternion.identity; internal string Held = ""; internal bool Using; string shown = ""; bool used; PitRig tool, glove, shield; internal bool Shielded; internal float Pushed = 9f; /* floor 8 */ float tall = 1.65f, tick; internal bool Seen;
        internal PitMirror() { Owned = false; Here = false; }
        internal override float Hurt(float damage, Vector3 from, PitPain pain, Vector3 push) { return 0f; }
        internal override void Place(Vector3 feet, float yaw) { } internal override void Rise(float health) { } internal override bool Take(string what, PitItem item) { return false; } internal override bool Reaches(Vector3 at, bool wide) { return false; }
        internal override void Step(float dt)
        {
            base.Step(dt); Age += dt; Velocity = NetV; if (!Seen) { Feet = NetFeet; tall = NetTall; Seen = Age < 1f; } var goal = NetFeet + NetV * Mathf.Min(Age, .2f); if ((goal - Feet).sqrMagnitude > 9f) Feet = goal; else Feet = Vector3.Lerp(Feet, goal, 1f - Mathf.Exp(-16f * dt)); tall = Mathf.Lerp(tall, NetTall, 1f - Mathf.Exp(-12f * dt)); Head = Feet + Vector3.up * tall; Look = Vector3.Slerp(Look, Quaternion.Euler(NetPitch, NetYaw, 0f) * Vector3.forward, 1f - Mathf.Exp(-14f * dt)); if (!Run.Quiet) Tool(dt);
        }
        /// <summary>The odd thing in a friend's hand (real guns come with the friend's figure).</summary>
        void Tool(float dt)
        {
            Tools.Shield.Friend(this, ref shield, Shielded && Here && !Down, Pushed += dt, dt);
            bool on = Here && !Down && Held.Length > 0 && !Held.StartsWith("gun:", StringComparison.Ordinal); if (shown != (on ? Held : "")) { tool?.Dispose(); tool = null; shown = on ? Held : ""; used = false; var model = on ? Run.Prop(Held) : null; if (model != null) { tool = new PitRig(model, Run.Stage, "Friend's " + Held) { Stiff = true }; tool.Root.SetPositionAndRotation(NetTool, NetToolTurn); } } if (Held == "bow") Tools.Bow.Friend(this, tool, ref glove, on, dt); else Tools.Theremin.Friend(this, tool, ref glove, on && Held == "theremin", dt); if (!on) return;
            var at = NetTool + NetV * Mathf.Min(Age, .2f); if (tool != null) { float k = 1f - Mathf.Exp(-22f * dt); tool.Root.SetPositionAndRotation((tool.Root.position - at).sqrMagnitude > 4f ? at : Vector3.Lerp(tool.Root.position, at, k), Quaternion.Slerp(tool.Root.rotation, NetToolTurn, k)); tool.Light = Color.Lerp(Run.Floor.LightAt(at), Color.white, .25f); tool.Step(dt); }
            if (used != Using) { used = Using; if (Held == "brolly") { tool?.Play(Using ? "open" : "shut", 1f, true); Run.Sound.Play(Using ? "brolly_open" : "brolly_shut", at, .6f); } else if (Held == "hotsauce") { tool?.Play(Using ? "squeeze" : "ease", 1f, true); if (Using) Run.Sound.Play("hotsauce_fire", at, .6f); } else if (Held == "theremin" && Using) Run.Sound.Play("theremin_zap", at, .6f); }
            if (Using && (tick += dt) > .1f) { tick = 0f; PitTool.FriendUses(Run, this, Held, at, NetToolTurn); }
        }
        internal void Gone() { tool?.Dispose(); tool = null; glove?.Dispose(); glove = null; shield?.Dispose(); shield = null; shown = Held = ""; Seen = false; }
    }

    /// <summary>
    /// THE PIT with friends. The host's machine thinks: it moves the foes, tells the story, takes the damage friends report. Every machine flies
    /// all shots, plays all clips and judges the blows against its own player. Clear words travel in order; where everybody stands goes fourteen
    /// times a second and may get lost.
    /// </summary>
    internal sealed class PitLink : IPitNet
    {
        const byte WAct = 1, WSpawn = 2, WDied = 3, WWord = 4, WShot = 5, WShotEnd = 6, WTell = 7, WAsk = 8, WClaim = 9, WLoaded = 10, WHere = 12, WHeld = 13, WGone = 14, WRise = 15, SWorld = 1, SFoes = 2, SVolley = 3; internal const int Slots = 4, Most = 480;
        internal readonly PitRun Run; readonly IPitWire wire; internal readonly PitBody You; readonly bool[] loaded = new bool[Slots], inside = new bool[Slots]; readonly PitPen[] pens = new PitPen[Slots]; readonly PitPen state = new PitPen(); float next, clock; string held = ""; bool told; readonly float[] seen = { 99f, 99f, 99f, 99f };
        internal Func<PitTool> Tool; internal Func<string> Holding; internal Action<int, string, int, Vector3, Vector3[]> Volleyed; internal Action<int> Came, Left; internal Action<int, int, Vector3, string> Build; internal int Bad, WordsIn, WordsOut; internal long BytesOut;

        /// <summary>Places travel as centimeters in 16 bits: 327 m to either side. A floor that is longer (DEEP CUTS: 566 m) counts from its own middle, which every machine works out alike; the others count from the stage, as ever.</summary>
        Vector3 Zero { get { return Run.Stage.position + middle; } } Vector3 middle;
        void Center()
        {
            if (Run.Floor == null || Run.Floor.Rooms == null) return; Vector3 lo = Vector3.zero, hi = Vector3.zero; foreach (var r in Run.Floor.Rooms) foreach (var b in r.Boxes) { lo = Vector3.Min(lo, b.min - Run.Stage.position); hi = Vector3.Max(hi, b.max - Run.Stage.position); }
            for (int i = 0; i < 3; i++) { middle[i] = lo[i] > -300f && hi[i] < 300f ? 0f : Mathf.Round((lo[i] + hi[i]) * .5f); if (hi[i] - lo[i] > 640f) Debug.LogError("PIT NET the floor is " + (hi[i] - lo[i]).ToString("0") + " m long: places at its ends do not reach friends"); }
        }

        internal PitLink(PitRun run, IPitWire wire, PitBody you)
        {
            Run = run; Center(); this.wire = wire; You = you; run.Net = this; for (int i = 0; i < Slots; i++) { pens[i] = new PitPen(); if (i == wire.Own) run.Add(you); else run.Add(new PitMirror()); } You.Here = wire.Host; if (wire.Host) inside[0] = loaded[0] = true; Wake();
        }
        // Kinds of shot are made the first time their owner is looked at; a friend's record may arrive before anybody here held one.
        static void Wake() { foreach (string kind in PitTool.Kinds) for (var t = PitTool.Make(kind)?.GetType(); t != null && t != typeof(object); t = t.BaseType) System.Runtime.CompilerServices.RuntimeHelpers.RunClassConstructor(t.TypeHandle); }
        internal static void Wake(IEnumerable<string> cast) { foreach (string kind in cast) for (var t = PitBrains.Make(kind)?.GetType(); t != null && t != typeof(object); t = t.BaseType) System.Runtime.CompilerServices.RuntimeHelpers.RunClassConstructor(t.TypeHandle); }

        public bool Host { get { return wire.Host; } } public int Own { get { return wire.Own; } }
        internal bool Live { get { return wire.Live; } }
        /// <summary>Host: has everybody who came along loaded the floor?</summary>
        internal bool AllLoaded { get { for (int i = 1; i < Slots; i++) if (wire.Taken(i) && !loaded[i]) return false; return true; } }
        internal int Loading { get { int n = 0; for (int i = 1; i < Slots; i++) if (wire.Taken(i) && !loaded[i]) n++; return n; } }
        internal string NameOf(int slot) { return wire.Name(slot) ?? "PLAYER " + (slot + 1); }
        internal string HeldBy(int slot) { var m = slot >= 0 && slot < Run.Bodies.Count ? Run.Bodies[slot] as PitMirror : null; if (m == null) return ""; int cut = m.Held.IndexOf('~'); return cut < 0 ? m.Held : m.Held.Substring(0, cut); }
        /// <summary>"gun:px4~0": in the left hand.</summary>
        internal int HandOf(int slot) { var m = slot >= 0 && slot < Run.Bodies.Count ? Run.Bodies[slot] as PitMirror : null; return m != null && m.Held.EndsWith("~0", StringComparison.Ordinal) ? 0 : 1; }

        // ---------------------------------------------------------------- a friend's side

        /// <summary>The floor stands here: let me in.</summary>
        internal void Loaded() { if (Host) return; var p = Word(0, WLoaded); p.Text("1"); }

        // ---------------------------------------------------------------- in

        public void Pump(float dt)
        {
            clock += dt; if (Host) Doorman(); int slot; byte[] bytes; while (wire.Receive(out slot, out bytes)) { var e = new PitEye(bytes, Zero); while (e.More) { byte op = e.B(); try { Read(op, slot, e); } catch (Exception x) { Bad++; Debug.LogWarning("PIT NET word " + op + ": " + x.Message); break; } if (e.Bad) { Bad++; break; } WordsIn++; } }
            while (wire.ReceiveState(out slot, out bytes)) { var e = new PitEye(bytes, Zero); byte kind = e.B(); if (kind == SWorld) World(slot, e); else if (kind == SFoes && !Host) Foes(e); else if (kind == SVolley) Volley(slot, e, bytes); if (e.Bad) Bad++; }
            for (int i = 0; i < Slots; i++) seen[i] += dt;
        }
        void Doorman()
        {
            for (int i = 1; i < Slots; i++) if (!wire.Taken(i) && (loaded[i] || inside[i] || Run.Bodies[i].Here)) { loaded[i] = inside[i] = false; pens[i].Clear(); Run.Bodies[i].Here = false; Run.Bodies[i].Grip = null; (Run.Bodies[i] as PitMirror)?.Gone(); Here(); Left?.Invoke(i); }
        }
        /// <summary>Host: who has loaded by now may come in (only at a door, when the room behind is still empty).</summary>
        bool LetIn()
        {
            bool any = false; for (int i = 1; i < Slots; i++) if (wire.Taken(i) && loaded[i] && !inside[i]) { inside[i] = true; any = true; Run.Bodies[i].Name = NameOf(i); Run.Bodies[i].Here = true; Run.Bodies[i].Down = false; Came?.Invoke(i); } if (any) Here(); return any;
        }
        readonly bool[] fresh = new bool[Slots];
        void Here() { byte mask = 0; for (int i = 0; i < Slots; i++) if (Run.Bodies[i].Here) mask |= (byte)(1 << i); for (int i = 1; i < Slots; i++) if (inside[i]) { var p = Word(i, WHere); p.B(mask); } }

        void Read(byte op, int slot, PitEye e)
        {
            var from = Run.Bodies[Host ? slot : 0]; switch (op)
            {
                case WAct: { var f = Run.Find(e.S()); int clip = e.B(); float rate = e.B() / 50f; bool hold = e.B() != 0; var at = e.P(); float yaw = e.Yaw(); var aim = e.P(); int target = e.B(), mood = e.B(), shots = e.S(); if (f == null || f.Dead || Host || e.Bad) break; f.NetPos = at; f.NetYaw = yaw; f.NetAge = 0f; f.Mood = (PitMood)mood; f.ShotCount = shots; f.Perform(clip, rate, hold, aim, target == 255 ? -1 : target); break; }
                case WSpawn: { int id = e.S(); string kind = e.Text(); var at = e.P(); float yaw = e.Yaw(); int variant = e.B(), room = e.B(); float most = e.F(); if (Host || e.Bad) break; PitModel model; if (!Run.FoeModels.TryGetValue(kind, out model)) { Bad++; break; } Run.Make(id, kind, at, yaw, variant, room == 255 ? -1 : room, most / Mathf.Max(1f, model.Hp)); break; }
                case WDied: { var f = Run.Find(e.S()); int by = e.B(); var push = e.V(); int how = e.B(); if (Host || f == null || e.Bad) break; f.Hp = 0f; f.LastPain = (PitPain)(how & 127); f.LastAir = how > 127; Run.Kill(f, by == 255 ? -1 : by, push); break; }
                case WWord: { var f = Run.Find(e.S()); int word = e.B(); if (Host && f != null && !f.Dead && !e.Bad) { if (word == PitRun.WordStopped) f.Brain.Stopped(from); else if (word == PitRun.WordTink) f.Brain.Taken(0f, PitPain.Bash, slot, f.Middle); else if (word == PitRun.WordHooked) f.Brain.HookedBy(from); else f.Brain.Heard(word, from); } break; }
                case WClaim: { var f = Run.Find(e.S()); float amount = e.F(); var at = e.P(); var push = e.V(); int pain = e.B(); float stagger = e.F(); if (!Host || f == null || f.Dead || e.Bad || !(amount > 0f) || amount > 900f || !(stagger >= 0f) || stagger > 9f) break; f.Struck(amount, at); f.Wound(amount, at, push, (PitPain)pain, slot, stagger); break; }
                case WShot: { int id = e.I(); string kind = e.Text(); var at = e.P(); var v = e.V(); int by = e.B(); float power = e.F(); if (e.Bad || by >= Slots || by == Own || Host && by != slot || !(power >= 0f) || power > 9f) break; Fly(id, kind, at, v, Run.Bodies[by], power); if (Host) for (int i = 1; i < Slots; i++) if (i != slot && inside[i]) Shot(i, id, kind, at, v, by, power); break; }
                case WShotEnd: { int id = e.I(); if (e.Bad) break; var s = Run.Shots.Find(id); if (s != null) Run.Shots.End(s, true); if (Host) for (int i = 1; i < Slots; i++) if (i != slot && inside[i]) Word(i, WShotEnd).I(id); break; }
                case WTell: { string word = e.Text(); int a = e.I(), b = e.I(); var v = e.Raw(); string text = e.Text(); if (Host || e.Bad) break; told = true; Run.Script.Perform(word, a, b, v, text); break; }
                case WAsk: { string word = e.Text(); int a = e.I(); var v = e.Raw(); string text = e.Text(); if (Host && !e.Bad && inside[slot]) Asked(slot, word, a, v, text); break; }
                case WLoaded: e.Text(); if (Host) loaded[slot] = true; break;
                case WHere: { int mask = e.B(); if (Host || e.Bad) break; for (int i = 0; i < Slots; i++) { bool on = (mask & 1 << i) != 0; var b = Run.Bodies[i]; if (b.Here == on) continue; b.Here = on; if (i != Own) { b.Name = NameOf(i); if (on) Came?.Invoke(i); else { (b as PitMirror)?.Gone(); Left?.Invoke(i); } } } break; }
                case WHeld: { int who = e.B(); string what = e.Text(); if (e.Bad || who >= Slots || who == Own || Host && who != slot) break; var m = Run.Bodies[who] as PitMirror; if (m != null) m.Held = what; if (Host) for (int i = 1; i < Slots; i++) if (i != slot && inside[i]) { var p = Word(i, WHeld); p.B(who); p.Text(what); } break; }
                case WGone: { int id = e.I(); if (!Host && !e.Bad) foreach (var i in Run.Items.All) if (i.Id == id && !i.Gone) { Run.Items.Remove(i); break; } break; }
                case WRise: { float health = e.F(); if (!Host && !e.Bad && You.Down) { You.Rise(Mathf.Clamp(health, 1f, 100f)); Run.Sound?.Play("revive", You.Chest, 1f); } break; }
                default: e.Bad = true; break;
            }
        }
        void Fly(int id, string kind, Vector3 at, Vector3 v, PitBody by, float power)
        {
            var s = Run.Shots.Find(id); if (s == null || s.Kind.Id != kind) { s = null; float least = 3f; if (id < 0x1000000 || id >= 0x40000000) foreach (var o in Run.Shots.Live) { if (o.Friendly || o.Gone || o.Kind.Id != kind) continue; float d = Vector3.Distance(o.At, at); if (d < least) { least = d; s = o; } } }
            if (s != null) { s.At = at; Run.Shots.Return(s, by, v, power, false); return; } PitShotKind k = null; foreach (var o in PitShotKind.All) if (o.Id == kind) k = o; if (k != null) Run.Shots.Throw(k, at, v, by, power, id);
        }
        void Asked(int slot, string word, int a, Vector3 v, string text)
        {
            switch (word)
            {
                case "had": Run.Script?.Had(text, slot); break;
                case "picked": foreach (var i in Run.Items.All) if (i.Id == a && (slot == Own || !i.Gone)) { if (slot != Own) { Run.Script?.Found(text); Run.Items.Remove(i); } for (int k = 1; k < Slots; k++) if (k != slot && inside[k]) Word(k, WGone).I(a); break; } break;
                case "rise": if (a == Own) { if (You.Down) { You.Rise(50f); Run.Sound?.Play("revive", You.Chest, 1f); } } else if (a > 0 && a < Slots && inside[a]) Word(a, WRise).F(50f); break;
                case "build": Build?.Invoke(slot, a, v, text); break;
                default: Run.Script?.Asked(word, a, v, text, Run.Bodies[slot]); break;
            }
        }

        // ---------------------------------------------------------------- where everybody stands

        void World(int slot, PitEye e)
        {
            float heat = e.B() / 200f; int n = e.B(); if (!Host && Run.Score != null) Run.Score.Heat = heat; for (int i = 0; i < n && !e.Bad; i++)
            {
                int who = e.B(), flags = e.B(); var feet = e.P(); float tall = e.B() * .01f, yaw = e.Yaw(), pitch = (sbyte)e.B(); var v = new Vector3((sbyte)e.B(), (sbyte)e.B(), (sbyte)e.B()) * .1f; int health = e.B(), armor = e.B(), grip = e.S(); bool tool = (flags & 4) != 0; Vector3 at = feet; var turn = Quaternion.identity; if (tool) { at = e.P(); turn = e.Turn(); }
                if (e.Bad || who >= Slots || who == Own || Host && who != slot) continue; var m = Run.Bodies[who] as PitMirror; if (m == null) continue; seen[who] = 0f; m.NetFeet = feet; m.NetTall = Mathf.Clamp(tall, .5f, 2.4f); m.NetYaw = yaw; m.NetPitch = pitch; m.NetV = v; m.Age = 0f; m.Health = health; m.Armor = armor; m.Down = (flags & 1) != 0; m.Using = (flags & 2) != 0; if (tool) { m.NetTool = at; m.NetToolTurn = turn; }
                var by = grip == 0 ? null : Run.Find(grip); if (by == null) m.Grip = null; else if (m.Grip == null || m.Grip.By != by) m.Grip = new PitGrip { By = by, Strength = 999f, Most = 99f };
            }
        }
        void Foes(PitEye e)
        {
            int n = e.B(); for (int i = 0; i < n && !e.Bad; i++)
            {
                int id = e.S(); var at = e.P(); float yaw = e.Yaw(), share = e.B() / 250f; int fire = e.B(), mood = e.B(), target = e.B(); var v = new Vector3((sbyte)e.B(), (sbyte)e.B(), (sbyte)e.B()) * .12f; if (e.Bad) return; var f = Run.Find(id); if (f == null || f.Dead) continue;
                f.NetPos = at; f.NetVel = v; f.NetYaw = yaw; f.NetAge = 0f; f.Mood = (PitMood)mood; f.Target = target == 255 ? -1 : target; f.Fire = (fire & 1) != 0 ? .5f : 0f; f.Clad = (fire & 2) != 0; float hp = share * f.Most; if (hp < f.Hp - f.Most * .012f && f.SinceHurt > .35f) f.Struck(f.Hp - hp, f.Middle); f.Hp = Mathf.Max(hp, .01f);
            }
        }
        void Body(PitPen p, PitBody b, int slot)
        {
            var m = b as PitMirror; var t = m == null && Tool != null ? Tool() : null; Vector3 at = Vector3.zero; var turn = Quaternion.identity; bool tool = m != null ? m.Held.Length > 0 && !m.Held.StartsWith("gun:", StringComparison.Ordinal) : t != null && t.Where(out at, out turn); if (m != null) { at = m.NetTool; turn = m.NetToolTurn; }
            p.B(slot); p.B((b.Down ? 1 : 0) | ((m != null ? m.Using : t != null && t.Using) ? 2 : 0) | (tool ? 4 : 0)); p.P(b.Feet, Zero); p.B(Mathf.RoundToInt(Mathf.Clamp(b.Head.y - b.Feet.y, 0f, 2.5f) * 100f)); var look = b.Look; p.Yaw(Mathf.Atan2(look.x, look.z) * Mathf.Rad2Deg); p.B((byte)(sbyte)Mathf.Clamp(-Mathf.Asin(Mathf.Clamp(look.normalized.y, -1f, 1f)) * Mathf.Rad2Deg, -89f, 89f));
            for (int i = 0; i < 3; i++) p.B((byte)(sbyte)Mathf.RoundToInt(Mathf.Clamp(b.Velocity[i] * 10f, -127f, 127f))); p.B(Mathf.CeilToInt(Mathf.Clamp(b.Health, 0f, 200f))); p.B(Mathf.CeilToInt(Mathf.Clamp(b.Armor, 0f, 200f))); p.S(b.Grip != null && b.Grip.By != null ? b.Grip.By.Id : 0); if (tool) { p.P(at, Zero); p.Turn(turn); }
        }

        // ---------------------------------------------------------------- out

        PitPen Word(int slot, byte op) { WordsOut++; var p = pens[slot]; if (p.Length > Most - 170) Ship(slot); p.B(op); return p; }
        void Ship(int slot) { var p = pens[slot]; if (p.Length == 0) return; var bytes = p.Take(); BytesOut += bytes.Length; wire.Send(slot, bytes); }
        void Cast(byte[] bytes, int but = -1) { for (int i = 1; i < Slots; i++) if (inside[i] && i != but) { BytesOut += bytes.Length; wire.SendState(i, bytes); } }
        public void Flush(float dt)
        {
            if (Holding != null && (You.Here || Host)) { string now = You.Down ? "" : Holding() ?? ""; if (now != held) { held = now; for (int i = Host ? 1 : 0; i < (Host ? Slots : 1); i++) if (!Host || inside[i]) { var p = Word(i, WHeld); p.B(Own); p.Text(held); } } }
            for (int i = 0; i < Slots; i++) if (Host ? inside[i] && i > 0 : i == 0) Ship(i); if ((next -= dt) > 0f) return; next = Mathf.Max(0f, next + 1f / 14f);
            if (!Host) { if (!You.Here) return; state.B(SWorld); state.B(0); state.B(1); Body(state, You, Own); var bytes = state.Take(); BytesOut += bytes.Length; wire.SendState(0, bytes); return; }
            bool any = false; for (int i = 1; i < Slots; i++) any |= inside[i]; if (!any) return; int n = 0; foreach (var b in Run.Bodies) if (b.Here) n++; state.B(SWorld); state.B(Mathf.RoundToInt(Mathf.Clamp01(Run.Score != null ? Run.Score.Heat : 0f) * 200f)); state.B(n); foreach (var b in Run.Bodies) if (b.Here) Body(state, b, b.Index); Cast(state.Take());
            int at = 0; while (at < Run.Foes.Count) { int count = 0, end = at; while (end < Run.Foes.Count && count < 28) { if (!Run.Foes[end].Dead) count++; end++; } if (count > 0) { state.B(SFoes); state.B(count); for (int k = at; k < end; k++) if (!Run.Foes[k].Dead) Foe(state, Run.Foes[k]); Cast(state.Take()); } at = end; }
        }
        void Foe(PitPen p, PitFoe f) { p.S(f.Id); p.P(f.Pos, Zero); p.Yaw(f.Yaw); p.B(Mathf.CeilToInt(f.Share * 250f)); p.B((f.Fire > 0f ? 1 : 0) | (f.Clad ? 2 : 0)); p.B((byte)f.Mood); p.B(f.Target < 0 ? 255 : f.Target); for (int i = 0; i < 3; i++) p.B((byte)(sbyte)Mathf.RoundToInt(Mathf.Clamp(f.Vel[i] / .12f, -127f, 127f))); }

        public void Act(PitFoe f, int clip, float rate, bool hold) { if (!Host) return; for (int i = 1; i < Slots; i++) if (inside[i]) { var p = Word(i, WAct); p.S(f.Id); p.B(clip); p.B(Mathf.Clamp(Mathf.RoundToInt(rate * 50f), 1, 255)); p.B(hold ? 1 : 0); p.P(f.Pos, Zero); p.Yaw(f.Yaw); p.P(f.Aim, Zero); p.B(f.Target < 0 ? 255 : f.Target); p.B((byte)f.Mood); p.S(f.ShotCount); } }
        public void Spawned(PitFoe f, bool enter) { if (!Host) return; for (int i = 1; i < Slots; i++) if (inside[i]) Spawn(i, f); }
        void Spawn(int slot, PitFoe f) { var p = Word(slot, WSpawn); p.S(f.Id); p.Text(f.Kind); p.P(f.Pos, Zero); p.Yaw(f.Yaw); p.B(f.Variant); p.B(f.Room < 0 ? 255 : f.Room); p.F(f.Most); }
        public void Died(PitFoe f, int by, Vector3 push) { if (!Host) return; for (int i = 1; i < Slots; i++) if (inside[i]) { var p = Word(i, WDied); p.S(f.Id); p.B(by < 0 ? 255 : by); p.V(push); p.B((int)f.LastPain | (f.LastAir ? 128 : 0)); } }
        public void Claim(PitFoe f, float amount, Vector3 at, Vector3 push, PitPain pain, float stagger) { if (Host) return; var p = Word(0, WClaim); p.S(f.Id); p.F(amount); p.P(at, Zero); p.V(push); p.B((byte)pain); p.F(stagger); }
        public void Word(PitFoe f, int word) { if (Host) { if (!f.Dead) f.Brain.Heard(word, You); return; } var p = Word(0, WWord); p.S(f.Id); p.B(word); }
        void Shot(int slot, int id, string kind, Vector3 at, Vector3 v, int by, float power) { var p = Word(slot, WShot); p.I(id); p.Text(kind); p.P(at, Zero); p.V(v); p.B(by); p.F(power); }
        public void ShotReturned(PitShot s) { if (s == null || s.Thrower == null || !s.Thrower.Owned) return; for (int i = Host ? 1 : 0; i < (Host ? Slots : 1); i++) if (!Host || inside[i]) Shot(i, s.Id, s.Kind.Id, s.At, s.V, Own, s.Power); }
        public void ShotEnded(PitShot s) { for (int i = Host ? 1 : 0; i < (Host ? Slots : 1); i++) if (!Host || inside[i]) Word(i, WShotEnd).I(s.Id); }
        void Tell(int slot, string word, int a, int b, Vector3 v, string text) { if (text != null && text.Length > 120) text = text.Substring(0, 120); var p = Word(slot, WTell); p.Text(word); p.I(a); p.I(b); p.Raw(v); p.Text(text ?? ""); }
        public void Tell(string word, int a, int b, Vector3 v, string text)
        {
            if (!Host) return; if (word == "back" || word == "check")
            {
                // A door has just shut: whoever waited outside is in from here on.
                for (int i = 1; i < Slots; i++) fresh[i] = wire.Taken(i) && loaded[i] && !inside[i]; bool let = LetIn(); if (let && word == "check") for (int i = 1; i < Slots; i++) if (fresh[i]) { Tell(i, "back", a, 0, Vector3.zero, ""); Tell(i, "room", Run.Script.RoomNow, 0, Vector3.zero, ""); string cue = Run.Score == null ? "" : Run.Score.Now; if (!string.IsNullOrEmpty(cue)) Tell(i, "cue", 1, 0, Vector3.zero, cue); if (Run.Score != null && Run.Score.SongPlays) Tell(i, "song", Run.Score.SongParts, (int)Run.Score.SongBar, Vector3.zero, ""); foreach (var f in Run.Foes) if (!f.Dead) Spawn(i, f); foreach (var item in Run.Items.All) if (!item.Gone) Tell(i, "item", item.Id, item.Stand ? 1 : 0, item.At, item.What + "|" + item.Yaw.ToString("0", System.Globalization.CultureInfo.InvariantCulture)); }
                if (let) for (int i = 1; i < Slots; i++) if (fresh[i]) for (int k = 0; k < Slots; k++) if (k != i) { string has = k == Own ? held : ((PitMirror)Run.Bodies[k]).Held; if (!string.IsNullOrEmpty(has)) { var p = Word(i, WHeld); p.B(k); p.Text(has); } }
            }
            for (int i = 1; i < Slots; i++) if (inside[i]) Tell(i, word, a, b, v, text);
        }
        public void Ask(string word, int a, Vector3 v, string text) { if (Host) { Asked(Own, word, a, v, text); return; } var p = Word(0, WAsk); p.Text(word); p.I(a); p.Raw(v); p.Text(text ?? ""); }
        /// <summary>A real gun went off in your hand: friends see and hear it.</summary>
        internal void Fired(string gun, int hand, Vector3 origin, Vector3[] ways)
        {
            if (!You.Here || ways == null || ways.Length == 0) return; int n = Mathf.Min(ways.Length, 9); state.B(SVolley); state.B(Own); state.Text(gun); state.B(hand); state.P(origin, Zero); state.B(n); for (int i = 0; i < n; i++) for (int k = 0; k < 3; k++) state.B((byte)(sbyte)Mathf.RoundToInt(Mathf.Clamp(ways[i][k] * 127f, -127f, 127f))); var bytes = state.Take(); if (Host) Cast(bytes); else { BytesOut += bytes.Length; wire.SendState(0, bytes); }
        }
        void Volley(int slot, PitEye e, byte[] bytes)
        {
            int who = e.B(); string gun = e.Text(); int hand = e.B(); var at = e.P(); int n = e.B(); if (n > 9) { e.Bad = true; return; } var ways = new Vector3[n]; for (int i = 0; i < n; i++) ways[i] = new Vector3((sbyte)e.B(), (sbyte)e.B(), (sbyte)e.B()).normalized; if (e.Bad || who >= Slots || who == Own || Host && who != slot || hand > 1) return; Volleyed?.Invoke(who, gun, hand, at, ways); if (Host) Cast(bytes, slot);
        }
        /// <summary>A friend's machine has heard the story begin.</summary>
        internal bool Told { get { return told; } }
        internal float Silence(int slot) { return slot >= 0 && slot < Slots ? seen[slot] : 99f; }
    }

    // ---------------------------------------------------------------- bytes

    internal sealed class PitPen
    {
        readonly byte[] b = new byte[2048]; int n; internal int Length { get { return n; } } internal void Clear() { n = 0; } internal byte[] Take() { var r = new byte[n]; Buffer.BlockCopy(b, 0, r, 0, n); n = 0; return r; }
        internal void B(int v) { b[n++] = (byte)v; } internal void S(int v) { b[n++] = (byte)v; b[n++] = (byte)(v >> 8); } internal void I(int v) { S(v); S(v >> 16); } internal void F(float v) { I(BitConverter.SingleToInt32Bits(v)); }
        static int Cm(float v) { return Mathf.RoundToInt(Mathf.Clamp(v * 100f, -32767f, 32767f)); }
        /// <summary>A place on the floor, to the centimeter.</summary>
        internal void P(Vector3 v, Vector3 home) { v -= home; S(Cm(v.x)); S(Cm(v.y)); S(Cm(v.z)); } internal void V(Vector3 v) { S(Cm(v.x)); S(Cm(v.y)); S(Cm(v.z)); } internal void Raw(Vector3 v) { F(v.x); F(v.y); F(v.z); }
        internal void Yaw(float degrees) { S(Mathf.RoundToInt(Mathf.Repeat(degrees, 360f) * 182f) & 0xffff); } internal void Turn(Quaternion q) { q.Normalize(); for (int i = 0; i < 4; i++) B((byte)(sbyte)Mathf.RoundToInt(q[i] * 127f)); }
        internal void Text(string s) { int count = Encoding.UTF8.GetByteCount(s); if (count > 250) { s = s.Substring(0, 60); count = Encoding.UTF8.GetByteCount(s); } b[n++] = (byte)count; Encoding.UTF8.GetBytes(s, 0, s.Length, b, n); n += count; }
    }
    internal sealed class PitEye
    {
        readonly byte[] b; int n; readonly Vector3 home; internal bool Bad; internal PitEye(byte[] bytes, Vector3 home) { b = bytes; this.home = home; } internal bool More { get { return !Bad && n < b.Length; } }
        internal int I() { return S() | S() << 16; } internal int S() { return B() | B() << 8; } internal byte B() { if (n >= b.Length) { Bad = true; return 0; } return b[n++]; } internal float F() { float v = BitConverter.Int32BitsToSingle(I()); if (float.IsNaN(v) || float.IsInfinity(v)) { Bad = true; return 0f; } return v; }
        internal Vector3 V() { return new Vector3((short)S(), (short)S(), (short)S()) * .01f; } internal Vector3 P() { return V() + home; } internal Vector3 Raw() { return new Vector3(F(), F(), F()); } internal float Yaw() { return S() / 182f; }
        internal Quaternion Turn() { var q = new Quaternion((sbyte)B(), (sbyte)B(), (sbyte)B(), (sbyte)B()); return q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w < 100f ? Quaternion.identity : q.normalized; }
        internal string Text() { int count = B(); if (n + count > b.Length) { Bad = true; return ""; } string s = Encoding.UTF8.GetString(b, n, count); n += count; return s; }
    }
}
#endif
