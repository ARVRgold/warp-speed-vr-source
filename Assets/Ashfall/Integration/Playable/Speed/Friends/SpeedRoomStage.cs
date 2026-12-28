#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed.AllNighter;
using Ashfall.Integration.Playable.Speed.Boss;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// What everybody in a room has to see of a night (0.3.0 spec 5.2). Bosses, their lamps and warnings live on the host's headset
    /// only; riffs on the headset of whoever holds them. While one of them acts, this listens in (Roll ... Cut), notes every flash,
    /// ring, line, sound and spoken word, and tells the friends a dozen times a second, who play it again where they see that body.
    /// Nothing here hurts, moves or scores anybody: it is light and noise.
    /// </summary>
    public static class SpeedRoomStage
    {
        const byte IsZap = 1, IsStar = 2, IsRing = 3, IsSound = 4, IsVoice = 5, IsBeam = 6, IsGlow = 7, IsBoss = 8, IsProp = 9, IsCone = 10, IsLane = 11;
        const int Mine = -1, MostNow = 48, MostHeld = 14, Letter = 350, BotMost = 12; const float Every = 1f / 12f, Close = 12f, Keep = .28f;

        struct Act { public byte Kind, Flags; public int Bot, N, M; public Vector3 A, B; public Quaternion Q; public Color C; public float X, Y, Z; public string S, T; }
        sealed class Held { public int Frame = -1; public Vector3 Feet; public readonly List<Act> Acts = new List<Act>(8); }
        struct Roll_ { public int Bot; public Vector3 Feet; public bool On; }

        // ---------------------------------------------------------------- listening in

        static readonly Roll_[] rolls = new Roll_[12]; static int depth, hush;
        static readonly List<Act> now = new List<Act>(MostNow); static readonly Dictionary<int, Held> held = new Dictionary<int, Held>();
        static float sayAt; static byte turn; static bool bound; static R23PlayableLoop loop;

        static bool Worth { get { return SpeedRoom.Friends > 0 && SpeedNight.Active != null; } }
        /// <summary>Somebody's act is being noted down right now.</summary>
        public static bool Rolling { get { return depth > 0 && hush == 0 && rolls[Mathf.Min(depth, rolls.Length) - 1].On; } }
        /// <summary>One of the host's bots acts from here to Cut. May be nested: the innermost one is who it belongs to.</summary>
        internal static void Roll(int bot, Vector3 feet) { if (depth < rolls.Length) rolls[depth] = new Roll_ { Bot = bot, Feet = feet, On = bot >= 0 && SpeedRoom.Host && Worth }; depth++; }
        /// <summary>Your own riffs act from here to Cut.</summary>
        internal static void RollMine() { if (depth < rolls.Length) rolls[depth] = new Roll_ { Bot = Mine, On = Worth }; depth++; }
        internal static void Cut() { if (depth > 0) depth--; }
        /// <summary>What happens until Loud everybody makes for themselves (a stack of amps breaks on every headset).</summary>
        internal static void Hush() { hush++; } internal static void Loud() { if (hush > 0) hush--; }

        static Roll_ Top { get { return rolls[Mathf.Min(depth, rolls.Length) - 1]; } }
        static void Note(Act a) { a.Bot = Top.Bot; if (now.Count < MostNow) now.Add(a); }
        static void Hold(Act a)
        {
            var top = Top; if (top.Bot == Mine) return; Held h; if (!held.TryGetValue(top.Bot, out h)) held[top.Bot] = h = new Held();
            if (h.Frame != Time.frameCount) { h.Frame = Time.frameCount; h.Acts.Clear(); } h.Feet = top.Feet; a.Bot = top.Bot; if (h.Acts.Count < MostHeld) h.Acts.Add(a);
        }

        internal static void Zap(Vector3 a, Vector3 b, Color c, float life, float width) { Note(new Act { Kind = IsZap, A = a, B = b, C = c, X = life, Y = width }); }
        internal static void Star(Vector3 at, float size, Color c, float life) { Note(new Act { Kind = IsStar, A = at, C = c, X = life, Y = size }); }
        internal static void Ring(Vector3 at, Vector3 normal, float radius, Color c, float life) { Note(new Act { Kind = IsRing, A = at, B = normal, C = c, X = life, Y = radius }); }
        internal static void Sound(string name, Vector3 at, float volume)
        {
            // Loops belong to whoever hears them start and stop; a sound of yours without a place is only for your own ears.
            if (string.IsNullOrEmpty(name) || name.IndexOf(':') >= 0 || at == Vector3.zero && Top.Bot == Mine) return;
            Note(new Act { Kind = IsSound, S = name, A = at, Flags = (byte)(at == Vector3.zero ? 1 : 0), X = volume });
        }
        internal static void Voice(string key, int importance, float volume, bool from) { if (Top.Bot != Mine && !string.IsNullOrEmpty(key)) Note(new Act { Kind = IsVoice, S = key, N = importance, X = volume, Flags = (byte)(from ? 1 : 0) }); }
        internal static void Beam(Vector3 a, Vector3 b, Color c, float width) { Hold(new Act { Kind = IsBeam, A = a, B = b, C = c, X = width }); }
        internal static void Glow(Vector3 at, float size, Color c) { Hold(new Act { Kind = IsGlow, A = at, C = c, X = size }); }
        internal static void Boss(string id, int openings, int left, float share, bool open, string line) { if (Rolling) Hold(new Act { Kind = IsBoss, S = id, T = line ?? "", N = openings, M = left, X = share, Flags = (byte)(open ? 1 : 0) }); }
        internal static void Prop(string name, Vector3 at, Quaternion turned, float heat) { if (Rolling) Hold(new Act { Kind = IsProp, S = name, A = at, Q = turned, X = heat }); }
        internal static void Cone(Vector3 at, Vector3 way, Vector3 scale, Color c) { if (Rolling) Hold(new Act { Kind = IsCone, A = at, B = way, X = scale.x, Y = scale.z, C = c }); }
        internal static void Lane(Vector3 from, Vector3 way, float length, float half, float power, bool locked, bool air, Color aim) { if (Rolling) Hold(new Act { Kind = IsLane, A = from, B = way, X = length, Y = half, Z = power, C = aim, Flags = (byte)((locked ? 1 : 0) | (air ? 2 : 0)) }); }

        // ---------------------------------------------------------------- the letter

        static void Spot(BinaryWriter w, Vector3 v, Vector3 feet, bool near)
        {
            Vector3 d = near ? (v - feet) * 256f : v * 16f; w.Write(Short(d.x)); w.Write(Short(d.y)); w.Write(Short(d.z));
        }
        static short Short(float f) { return (short)Mathf.Clamp(float.IsFinite(f) ? Mathf.RoundToInt(f) : 0, -32767, 32767); }
        static Vector3 Spot(BinaryReader r, bool near) { float k = near ? 1f / 256f : 1f / 16f; float x = r.ReadInt16() * k, y = r.ReadInt16() * k, z = r.ReadInt16() * k; return new Vector3(x, y, z); }
        static void Byte(BinaryWriter w, float v, float scale) { w.Write((byte)Mathf.Clamp(float.IsFinite(v) ? Mathf.RoundToInt(v * scale) : 0, 0, 255)); }
        static void Ink(BinaryWriter w, Color c) { Byte(w, c.r, 150f); Byte(w, c.g, 150f); Byte(w, c.b, 150f); Byte(w, c.a, 150f); }
        static Color Ink(BinaryReader r) { float a = r.ReadByte() / 150f, b = r.ReadByte() / 150f, c = r.ReadByte() / 150f, d = r.ReadByte() / 150f; return new Color(a, b, c, d); }
        static void Way(BinaryWriter w, Vector3 v) { for (int i = 0; i < 3; i++) w.Write((sbyte)Mathf.Clamp(Mathf.RoundToInt(v[i] * 127f), -127, 127)); }
        static Vector3 Way(BinaryReader r) { float x = r.ReadSByte(), y = r.ReadSByte(), z = r.ReadSByte(); var v = new Vector3(x, y, z) / 127f; return v.sqrMagnitude > .01f ? v.normalized : Vector3.up; }

        static void Put(BinaryWriter w, Act a, Vector3 feet)
        {
            w.Write((byte)(a.Kind | 0)); w.Write((sbyte)a.Bot);
            switch (a.Kind)
            {
                case IsZap: Spot(w, a.A, feet, false); Spot(w, a.B, feet, false); Ink(w, a.C); Byte(w, a.X, 100f); Byte(w, a.Y, 500f); break;
                case IsStar: Spot(w, a.A, feet, false); Ink(w, a.C); Byte(w, a.X, 100f); Byte(w, a.Y, 16f); break;
                case IsRing: Spot(w, a.A, feet, false); Way(w, a.B); Ink(w, a.C); Byte(w, a.X, 100f); Byte(w, a.Y, 8f); break;
                case IsSound: w.Write(a.Flags); if (a.Flags == 0) Spot(w, a.A, feet, false); Byte(w, a.X, 200f); w.Write(a.S); break;
                case IsVoice: w.Write(a.Flags); w.Write((byte)a.N); Byte(w, a.X, 200f); w.Write(a.S); break;
                case IsBoss: w.Write(a.Flags); w.Write((byte)a.N); w.Write((byte)Mathf.Clamp(a.M, 0, 20)); Byte(w, a.X, 250f); w.Write(a.S); w.Write(a.T); break;
                default:
                    bool one = (a.A - feet).sqrMagnitude < Close * Close, two = a.Kind == IsBeam && (a.B - feet).sqrMagnitude < Close * Close;
                    w.Write((byte)(a.Flags | (one ? 16 : 0) | (two ? 32 : 0))); Spot(w, a.A, feet, one);
                    if (a.Kind == IsBeam) { Spot(w, a.B, feet, two); Ink(w, a.C); Byte(w, a.X, 500f); }
                    else if (a.Kind == IsGlow) { Ink(w, a.C); Byte(w, a.X, 40f); }
                    else if (a.Kind == IsProp) { for (int i = 0; i < 4; i++) w.Write(Short(a.Q[i] * 32000f)); Byte(w, a.X, 200f); w.Write(a.S); }
                    else if (a.Kind == IsCone) { Way(w, a.B); Ink(w, a.C); Byte(w, a.X, 60f); Byte(w, a.Y, 12f); }
                    else { Way(w, a.B); Ink(w, a.C); Byte(w, a.X, 2f); Byte(w, a.Y, 40f); Byte(w, a.Z, 200f); }
                    break;
            }
        }
        static Act Get(BinaryReader r)
        {
            var a = new Act { Kind = r.ReadByte(), Bot = r.ReadSByte() };
            switch (a.Kind)
            {
                case IsZap: a.A = Spot(r, false); a.B = Spot(r, false); a.C = Ink(r); a.X = r.ReadByte() / 100f; a.Y = r.ReadByte() / 500f; break;
                case IsStar: a.A = Spot(r, false); a.C = Ink(r); a.X = r.ReadByte() / 100f; a.Y = r.ReadByte() / 16f; break;
                case IsRing: a.A = Spot(r, false); a.B = Way(r); a.C = Ink(r); a.X = r.ReadByte() / 100f; a.Y = r.ReadByte() / 8f; break;
                case IsSound: a.Flags = r.ReadByte(); if (a.Flags == 0) a.A = Spot(r, false); a.X = r.ReadByte() / 200f; a.S = Name(r.ReadString()); break;
                case IsVoice: a.Flags = r.ReadByte(); a.N = Mathf.Clamp(r.ReadByte(), 0, 10); a.X = r.ReadByte() / 200f; a.S = Name(r.ReadString()); break;
                case IsBoss: a.Flags = r.ReadByte(); a.N = Mathf.Clamp(r.ReadByte(), 1, 12); a.M = Mathf.Clamp(r.ReadByte(), 0, a.N); a.X = r.ReadByte() / 250f; a.S = Name(r.ReadString()); a.T = SpeedRoom.Clean(r.ReadString(), 40); break;
                case IsBeam: case IsGlow: case IsProp: case IsCone: case IsLane:
                    a.Flags = r.ReadByte(); a.A = Spot(r, (a.Flags & 16) != 0);
                    if (a.Kind == IsBeam) { a.B = Spot(r, (a.Flags & 32) != 0); a.C = Ink(r); a.X = r.ReadByte() / 500f; }
                    else if (a.Kind == IsGlow) { a.C = Ink(r); a.X = r.ReadByte() / 40f; }
                    else if (a.Kind == IsProp) { var q = new Quaternion(r.ReadInt16() / 32000f, r.ReadInt16() / 32000f, r.ReadInt16() / 32000f, r.ReadInt16() / 32000f); a.Q = Quaternion.Dot(q, q) > .5f ? q.normalized : Quaternion.identity; a.X = r.ReadByte() / 200f; a.S = Name(r.ReadString()); }
                    else if (a.Kind == IsCone) { a.B = Way(r); a.C = Ink(r); a.X = r.ReadByte() / 60f; a.Y = r.ReadByte() / 12f; }
                    else { a.B = Way(r); a.C = Ink(r); a.X = r.ReadByte() / 2f; a.Y = r.ReadByte() / 40f; a.Z = r.ReadByte() / 200f; }
                    break;
                default: throw new InvalidDataException("act " + a.Kind);
            }
            return a;
        }
        static string Name(string s) { if (s.Length == 0 || s.Length > 40) throw new InvalidDataException("name"); foreach (char c in s) if (!(c >= 'a' && c <= 'z' || c >= '0' && c <= '9' || c == '_')) throw new InvalidDataException("name"); return s; }

        static MemoryStream page; static BinaryWriter pen;
        static void Open() { if (page == null) { page = new MemoryStream(1024); pen = new BinaryWriter(page, System.Text.Encoding.UTF8); } page.SetLength(0); page.Position = 0; pen.Write((byte)SpeedNight.Op.Show); pen.Write(turn); }
        static void Post() { pen.Flush(); if (page.Length > 2) SpeedRoom.Say(RoomWord.Night, page.ToArray()); }
        static void Add(Act a, Vector3 feet)
        {
            long before = page.Length; Put(pen, a, feet); pen.Flush(); if (page.Length <= Letter || before <= 2) return;
            // Full: this one starts the next page.
            page.SetLength(before); page.Position = before; Post(); Open(); Put(pen, a, feet); pen.Flush();
        }
        static void Send()
        {
            bool any = now.Count > 0; foreach (var h in held.Values) any |= h.Acts.Count > 0 && h.Frame >= Time.frameCount - 1; if (!any) return;
            turn++; Open(); foreach (var a in now) Add(a, Vector3.zero); now.Clear();
            foreach (var h in held.Values) if (h.Frame >= Time.frameCount - 1) foreach (var a in h.Acts) Add(a, h.Feet);
            Post(); Sent++;
        }

        // ---------------------------------------------------------------- playing it again

        /// <summary>One of the host's bodies as this headset shows it.</summary>
        sealed class Stand
        {
            public byte Turn; public float Heard = -9f, PropAt = -9f, LaneAt = -9f, ConeAt = -9f, SignAt = -9f, SignUp; public bool Fresh; public readonly List<Act> Acts = new List<Act>(8);
            public SpeedProp Prop; public string PropName; public Act PropAct, LaneAct, ConeAct, BossAct; public ChargeLane Lane; public Transform Cone; public MeshRenderer ConeSkin; public BossSign Sign; public string SignId; public Vector3 Last; public bool Placed;
            public void Strike() { if (Prop != null) Prop.Dispose(); Prop = null; if (Lane != null) UnityEngine.Object.Destroy(Lane.gameObject); if (Cone != null) UnityEngine.Object.Destroy(Cone.gameObject); if (Sign != null) UnityEngine.Object.Destroy(Sign.gameObject); Lane = null; Cone = null; Sign = null; Acts.Clear(); }
        }
        static readonly Dictionary<int, Stand> stands = new Dictionary<int, Stand>(); static MaterialPropertyBlock tint; static readonly string[] actors = Actors();
        static string[] Actors() { var a = new string[BotMost]; for (int i = 0; i < a.Length; i++) a[i] = R24LanLobby.BotActorPrefix + i; return a; }
        internal static string BotActor(int i) { return i >= 0 && i < BotMost ? actors[i] : null; }
        /// <summary>Guests: this body is a boss with a ride of its own, not one of the riders.</summary>
        internal static bool OwnRide(int bot) { Stand s; return stands.TryGetValue(bot, out s) && Time.time - Mathf.Max(s.PropAt, s.SignAt) < 1.5f; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Forget() { bound = false; depth = hush = 0; now.Clear(); held.Clear(); stands.Clear(); loop = null; page = null; pen = null; told = false; }

        /// <summary>Once a frame, in a room or not.</summary>
        internal static void Step(R23PlayableLoop owner, float dt)
        {
            loop = owner; if (!bound) { bound = true; SpeedRoom.Heard += Hear; }
            depth = hush = 0; // nobody acts between frames: a script that broke must not leave the tape running
            if (!SpeedRoom.Live || SpeedNight.Active == null) { if (stands.Count > 0) { foreach (var s in stands.Values) s.Strike(); stands.Clear(); } now.Clear(); held.Clear(); told = false; return; }
            if (SpeedRoom.Guest) Play(dt); else TellStacks();
            if (Time.unscaledTime >= sayAt) { sayAt = Time.unscaledTime + Every; if (Worth) Send(); else now.Clear(); }
        }

        static void Hear(RoomWord word, string from, byte[] data)
        {
            if (word != RoomWord.Night || data.Length < 2 || loop == null || SpeedNight.Active == null) return; var op = (SpeedNight.Op)data[0];
            if (op == SpeedNight.Op.Show) TakeShow(from, data);
            else if (op == SpeedNight.Op.Stacks) { if (SpeedRoom.Guest && from == SpeedRoomPlay.HostActor()) TakeStacks(data); }
            else if (op == SpeedNight.Op.Break && SpeedRoom.Host) { var a = AmpStacks.Active; int i = data[1]; if (a != null && i < a.All.Count && a.All[i].Standing) { Vector3 at; if (SpeedRoomPlay.FeetOf(from, out at) && (at - a.All[i].At).sqrMagnitude < 900f) a.Break(a.All[i], a.All[i].At - at, false); } }
        }

        static void TakeShow(string from, byte[] data)
        {
            bool host = SpeedRoom.Guest && from == SpeedRoomPlay.HostActor(); int count = 0; Heard_++;
            SpeedRoom.Read(data, r =>
            {
                r.ReadByte(); byte turn = r.ReadByte();
                while (r.BaseStream.Position < r.BaseStream.Length && count++ < 64)
                {
                    var a = Get(r); if (a.Kind <= IsVoice) { Now(a, host); continue; }
                    if (!host || a.Bot < 0 || a.Bot >= BotMost) continue; Stand s; if (!stands.TryGetValue(a.Bot, out s)) stands[a.Bot] = s = new Stand();
                    if (s.Turn != turn || Time.time - s.Heard > .5f) { s.Turn = turn; s.Acts.Clear(); } s.Heard = Time.time;
                    if (a.Kind == IsBeam || a.Kind == IsGlow) { if (s.Acts.Count < MostHeld) s.Acts.Add(a); }
                    else if (a.Kind == IsProp) { s.PropAct = a; s.PropAt = Time.time; }
                    else if (a.Kind == IsCone) { s.ConeAct = a; s.ConeAt = Time.time; }
                    else if (a.Kind == IsLane) { s.LaneAct = a; s.LaneAt = Time.time; }
                    else { s.BossAct = a; s.SignAt = Time.time; }
                }
            });
        }
        static SpeedNightFx Fx { get { return SpeedNightFx.Need(loop.Rig.Head.transform, loop.transform); } }
        static void Now(Act a, bool host)
        {
            switch (a.Kind)
            {
                case IsZap: Fx.Zap(a.A, a.B, a.C, Mathf.Max(.05f, a.X), a.Y); break;
                case IsStar: Fx.Star(a.A, a.Y, a.C, Mathf.Max(.04f, a.X)); break;
                case IsRing: Fx.Ring(a.A, a.B, a.Y, a.C, Mathf.Max(.05f, a.X)); break;
                case IsSound: if (a.Flags == 0 || host) SpeedModifierBus.RaiseSfx(a.S, a.Flags == 0 ? a.A : Vector3.zero, Mathf.Clamp01(a.X)); break;
                case IsVoice: if (host) { var v = a.Flags == 0 ? null : View(a.Bot); SpeedVoice.Say(a.S, a.N, Mathf.Clamp01(a.X), v == null ? null : v.transform); } break;
            }
        }
        static R24LanRemoteAvatar View(int bot)
        {
            R24LanRemoteAvatar v; string actor = BotActor(bot); return actor != null && loop.LanSession != null && loop.LanSession.TryReadRemoteAvatar(actor, out v) && v != null && v.Visible ? v : null;
        }
        static Vector3 At(Act a, Vector3 v, int bit, Vector3 feet) { return (a.Flags & bit) != 0 ? feet + v : v; }

        static readonly List<int> gone = new List<int>();
        static void Play(float dt)
        {
            var eye = loop.Rig.Head.transform; float t = Time.time;
            foreach (var pair in stands)
            {
                var s = pair.Value; var view = View(pair.Key); if (view != null) { s.Last = view.FeetAt; s.Placed = true; } if (!s.Placed) continue; Vector3 feet = s.Last;
                if (t - s.Heard < Keep) foreach (var a in s.Acts)
                {
                    if (a.Kind == IsGlow) Fx.Glow(At(a, a.A, 16, feet), a.X, a.C); else Fx.Beam(At(a, a.A, 16, feet), At(a, a.B, 32, feet), a.C, a.X);
                }
                // The road it is going to take, and the lamp that shows it.
                if (t - s.LaneAt < Keep) { var a = s.LaneAct; if (s.Lane == null) s.Lane = ChargeLane.Create(loop.transform); s.Lane.Show(At(a, a.A, 16, feet), a.B, Mathf.Clamp(a.X, 1f, 127f), a.Y, a.Z, (a.Flags & 1) != 0, (a.Flags & 2) != 0, a.C, dt); } else if (s.Lane != null) s.Lane.Hide();
                if (t - s.ConeAt < Keep)
                {
                    var a = s.ConeAct; if (s.Cone == null) { var go = new GameObject("Friend's headlight"); s.Cone = go.transform; s.Cone.SetParent(loop.transform, false); s.ConeSkin = SpeedGlowMaterials.Attach(go, SpeedBoss.LightCone(), SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive, false)); }
                    if (!s.Cone.gameObject.activeSelf) s.Cone.gameObject.SetActive(true); s.Cone.SetPositionAndRotation(At(a, a.A, 16, feet), Quaternion.LookRotation(a.B)); s.Cone.localScale = new Vector3(a.X, a.X, Mathf.Max(.1f, a.Y));
                    if (tint == null) tint = new MaterialPropertyBlock(); tint.SetColor("_Color", a.C); s.ConeSkin.SetPropertyBlock(tint);
                }
                else if (s.Cone != null && s.Cone.gameObject.activeSelf) s.Cone.gameObject.SetActive(false);
                PlayProp(s, feet, dt, t); PlaySign(s, view, feet, eye, dt, t);
                if (t - s.Heard > 3f && s.Prop == null && s.Sign == null) gone.Add(pair.Key);
            }
            foreach (int k in gone) { stands[k].Strike(); stands.Remove(k); } gone.Clear();
        }
        static void PlayProp(Stand s, Vector3 feet, float dt, float t)
        {
            float quiet = t - s.PropAt; var a = s.PropAct;
            if (quiet < .5f && a.S != null)
            {
                if (s.Prop == null || s.Prop.Gone || s.PropName != a.S) { if (s.Prop != null) s.Prop.Dispose(); s.PropName = a.S; s.Prop = SpeedProps.Has(a.S) ? SpeedProps.Create(a.S, loop.transform) : null; if (s.Prop == null) return; s.Prop.Root.SetPositionAndRotation(At(a, a.A, 16, feet), a.Q); }
                // Ridden, it goes where its rider goes; thrown away, it lies where the host says.
                bool ridden = (a.Flags & 16) != 0 && a.A.sqrMagnitude < 2.25f; var root = s.Prop.Root; Vector3 want = At(a, a.A, 16, feet); float k = 1f - Mathf.Exp(-(ridden ? 60f : 16f) * dt);
                root.SetPositionAndRotation((root.position - want).sqrMagnitude > 100f ? want : Vector3.Lerp(root.position, want, k), Quaternion.Slerp(root.rotation, a.Q, 1f - Mathf.Exp(-16f * dt))); s.Prop.Glow(Mathf.Clamp01(a.X), 0f, .25f + .25f * Mathf.Sin(t * 23f)); return;
            }
            if (s.Prop == null) return; float left = 1f - (quiet - 2.4f) * 2.5f; if (s.Prop.Gone || left <= .02f) { s.Prop.Dispose(); s.Prop = null; return; } if (left < 1f) s.Prop.Root.localScale = Vector3.one * left;
        }
        static void PlaySign(Stand s, R24LanRemoteAvatar view, Vector3 feet, Transform eye, float dt, float t)
        {
            if (t - s.SignAt > .6f) { if (s.Sign != null) { UnityEngine.Object.Destroy(s.Sign.gameObject); s.Sign = null; } return; }
            var a = s.BossAct; if (s.Sign == null || s.SignId != a.S) { if (s.Sign != null) UnityEngine.Object.Destroy(s.Sign.gameObject); s.SignId = a.S; s.SignUp = 0f; s.Sign = BossSign.Create(loop.transform, NightPlan.GuestName(a.S), a.N, SpeedBoss.InkOf(a.S)); }
            s.SignUp = Mathf.MoveTowards(s.SignUp, 1f, dt * 3f); Vector3 head = view != null && view.Head != null ? view.Head.position : feet + Vector3.up * 1.75f;
            s.Sign.Step(head + Vector3.up * (.35f + (1f - s.SignUp) * 3f), eye, a.M, a.X, (a.Flags & 1) != 0, a.T);
        }

        // ---------------------------------------------------------------- the amps RIOT breaks on

        static bool told; static int stackSign; static float stacksAt;
        static void TellStacks()
        {
            if (SpeedRoom.Friends == 0) { told = false; return; } var all = AmpStacks.Active == null ? null : AmpStacks.Active.All; if (all == null && !told) return;
            int sign = 17; if (all != null) foreach (var s in all) unchecked { sign = sign * 31 + (s.Up ? 1 : 0); sign = sign * 31 + Mathf.RoundToInt(s.At.x * 4f); sign = sign * 31 + Mathf.RoundToInt(s.At.z * 4f); }
            if (told && sign == stackSign && Time.unscaledTime < stacksAt) return; stackSign = sign; stacksAt = Time.unscaledTime + 2f; told = all != null;
            SpeedRoom.Say(RoomWord.Night, w =>
            {
                w.Write((byte)SpeedNight.Op.Stacks); int n = all == null ? 0 : Mathf.Min(all.Count, 24); w.Write((byte)n);
                for (int i = 0; i < n; i++) { Spot(w, all[i].At, Vector3.zero, false); w.Write((byte)Mathf.RoundToInt(Mathf.Repeat(all[i].Turn.eulerAngles.y, 360f) / 360f * 255f)); w.Write(all[i].Up); }
            });
        }
        static void TakeStacks(byte[] data)
        {
            int n = 0; var at = new Vector3[24]; var yaw = new float[24]; var up = new bool[24];
            if (!SpeedRoom.Read(data, r => { r.ReadByte(); n = Mathf.Min(24, (int)r.ReadByte()); for (int i = 0; i < n; i++) { at[i] = Spot(r, false); yaw[i] = r.ReadByte() / 255f * 360f; up[i] = r.ReadBoolean(); } })) return;
            if (n == 0) { if (AmpStacks.Active != null && AmpStacks.Active.Mirror) AmpStacks.Clear(); return; }
            var amps = AmpStacks.Active; if (amps == null || !amps.Mirror) { amps = AmpStacks.Raise(loop); amps.Mirror = true; amps.RestockSeconds = 0f; }
            amps.Follow(at, yaw, up, n);
        }
        /// <summary>A guest flew through a stack in WARP: it is broken here already, the host hears of it.</summary>
        internal static void AskBreak(int index) { SpeedRoom.Say(RoomWord.Night, new[] { (byte)SpeedNight.Op.Break, (byte)index }, SpeedRoomPlay.HostActor()); }

        /// <summary>Guests: where the boss with a sign over its head is.</summary>
        internal static bool BossPlace(out Vector3 at) { foreach (var s in stands.Values) if (s.Sign != null) { at = s.Last; return true; } at = Vector3.zero; return false; }

        // ---- smokes
        public static int Sent { get; private set; } static int Heard_; public static int Heard { get { return Heard_; } }
        public static string Report()
        {
            var b = new System.Text.StringBuilder("stage sent=" + Sent + " heard=" + Heard_); foreach (var p in stands) b.Append(" [" + p.Key + " acts=" + p.Value.Acts.Count + (p.Value.Sign != null ? " sign=" + p.Value.SignId + " left=" + p.Value.BossAct.M : "") + (p.Value.Prop != null ? " prop=" + p.Value.PropName : "") + "]");
            return b.ToString();
        }
    }
}
#endif
