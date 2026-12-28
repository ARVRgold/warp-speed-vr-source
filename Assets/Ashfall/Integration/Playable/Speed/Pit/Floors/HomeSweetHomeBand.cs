#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>The band and its guests: five instruments that play their own part when the cable goes in, nine old enemies who come to help, the big chord, and a free band room at the end in which everything can be played.</summary>
    internal sealed partial class HomeSweetHome
    {
        static readonly string[] friend = { "BAGGAGE CLAIM", "COLONEL KERNEL", "SUB WOOFER", "THE HEADLINER", "THE ANGLER", "SUPER NOVA", "THE EARWORM", "HOARD ROCK", "KING CONGA" }, friendSays = { "HE FOUND YOUR SUITCASE", "SALTY, BUT SORRY", "GOOD BOY, LOUD BOY", "SMALLER STAGE TONIGHT", "HE HAS A NEW CONTRACT", "SHE SINGS FOR YOU NOW", "STUCK IN YOUR HEAD AGAIN", "HE SHARES. A LITTLE", "HE BROUGHT THE BEAT" };
        /// <summary>One of the nine at the size of a person (floor10/foes/CLIPS.md has the table).</summary>
        struct Guest { public string Id, Loop, Tell, Do, Say; public float Size, Up, At, Side; public Color Ink; }
        static readonly Guest[] nine =
        {
            new Guest { Id = "baggageclaim", Loop = "idle", Tell = "tell_bite", Do = "do_bite", Say = "do_bite", Size = 1.4f, At = .22f, Ink = orange }, new Guest { Id = "colonelkernel", Loop = "idle", Tell = "tell_whistle", Do = "do_whistle", Say = "do_whistle", Size = 1f, At = .10f, Ink = gold }, new Guest { Id = "subwoofer", Loop = "idle", Tell = "tell_bark", Do = "do_bark", Say = "do_bark", Size = 1.05f, At = .10f, Ink = violet },
            new Guest { Id = "headliner", Loop = "idle", Do = "smash", Say = "boom", Size = .125f, At = .40f, Ink = red }, new Guest { Id = "angler", Loop = "swim", Do = "snap", Say = "do", Size = .16f, Up = 1.1f, At = .50f, Ink = volt }, new Guest { Id = "supernova", Loop = "idle", Do = "sing", Say = "do", Size = .32f, Up = 1.06f, At = 1f, Ink = pink },
            new Guest { Id = "earworm", Loop = "idle", Tell = "tell_strike", Do = "do_strike", Say = "do", Size = .20f, At = .30f, Ink = green }, new Guest { Id = "hoardrock", Loop = "idle", Tell = "tell_bite", Do = "do_bite", Say = "do", Size = .12f, Up = .30f, At = .22f, Side = 25f, Ink = mint }, new Guest { Id = "kingconga", Loop = "sit", Tell = "tellr", Do = "drumr", Say = "do", Size = .05f, Up = .08f, At = .30f, Ink = orange }
        };
        sealed class Friend { public PitRig Rig; public int Kind; public Vector3 Home, From, To; public float Yaw, Age, Leap = -1f, Bow, Here9; public bool Struck, Helper, Leaves, Stays; } readonly Friend[] friends = new Friend[10]; bool bowing;
        const float Fly = .45f, Hits = 4.2f;

        void Friends0() { for (int i = 0; i < friends.Length; i++) { friends[i]?.Rig?.Dispose(); friends[i] = null; } bowing = false; }
        Friend Bring_(int k, Vector3 at, float yaw, float more = 1f)
        {
            if (k < 1 || k > 9) return null; friends[k]?.Rig?.Dispose(); friends[k] = null; var g = nine[k - 1]; PitModel m; if (!Run.FoeModels.TryGetValue(g.Id, out m)) return null; var f = new Friend { Kind = k, Home = at + Vector3.up * (g.Up * more), Yaw = yaw + g.Side }; if (!Run.Quiet) { f.Rig = new PitRig(m, Run.Stage, "Friend " + g.Id); f.Rig.Root.localScale = Vector3.one * (g.Size * more); f.Rig.Root.SetPositionAndRotation(f.Home, Quaternion.Euler(0f, f.Yaw, 0f)); f.Rig.SetBase(g.Loop, 0f); f.Rig.Light = Color.Lerp(Run.Floor.LightAt(f.Home + Vector3.up), Color.white, .45f); } friends[k] = f; return f;
        }
        void Ally(int k, int what, Vector3 v)
        {
            switch (what)
            {
                case 1: { Vector3 at; float yaw; Run.Floor.Mark(RoomNow, "ally" + k, out at, out yaw); if (k > 3) { var old = friends[k - 3]; if (old != null) old.Leaves = true; } var f = Bring_(k, at, yaw); if (f == null || Run.Quiet) break; var ink = nine[k - 1].Ink; Run.Fx.Pop(PitBit.Star, at + Vector3.up * 1.1f, .6f, 3.6f, .25f, Color.white); Run.Fx.Pop(PitBit.Ring, at + Vector3.up * 1.1f, .5f, 5f, .5f, ink); Run.Fx.Burst(PitBit.Confetti, at + Vector3.up, 36, 7f, .14f, 1.5f, ink, 6f); Cheer(k, at); break; }
                case 2: { var f = k >= 1 && k <= 9 ? friends[k] : null; if (f == null || f.Leaves) break; f.From = f.Home; var way = PitNav.Flat(v - f.Home); f.To = v - way.normalized * Mathf.Min(1.5f, way.magnitude * .5f) + Vector3.up * nine[k - 1].Up; f.Leap = 0f; f.Struck = false; f.Yaw = Mathf.Atan2(way.x, way.z) * Mathf.Rad2Deg; var g = nine[k - 1]; if (g.Tell != null) f.Rig?.Play(g.Tell, 1.4f, true); if (!Run.Quiet) Run.Sound.Play("axe_swing", f.Home, .5f); break; }
                case 3: bowing = true; for (int i = 1; i <= 9; i++) { Vector3 at; float yaw; Run.Floor.Mark(RoomNow, "ally" + i, out at, out yaw); if (friends[i] == null || friends[i].Leaves) Bring_(i, at, yaw); var f = friends[i]; if (f == null) continue; f.Bow = i * .16f; f.Leap = -1f; f.Home = at + Vector3.up * nine[i - 1].Up; if (!Run.Quiet) { Run.Fx.Burst(PitBit.Heart, at + Vector3.up * 2.2f, 5, 2f, .22f, 1.6f, nine[i - 1].Ink, -.4f); } } break;
                case 4: Friends0(); break;
                case 5: { var f = Bring_(k, v, 180f, 1.5f); if (f == null) break; f.Helper = f.Stays = true; if (Run.Quiet) break; Run.Fx.Pop(PitBit.Ring, v + Vector3.up * 1.6f, .6f, 7f, .5f, nine[k - 1].Ink); Run.Fx.Burst(PitBit.Star, v + Vector3.up * 1.6f, 22, 7f, .24f, 1.1f, nine[k - 1].Ink, 5f); Cheer(k, v); break; }
                case 6: if (k >= 1 && k <= 9 && friends[k] != null) friends[k].Leaves = true; break;
            }
        }
        void Cheer(int k, Vector3 at) { Run.Sound.Play(nine[k - 1].Id + "_" + nine[k - 1].Say, at, 1f); Run.Sound.Play("axe_swing", at, .7f); }
        /// <summary>For the arrows of the test and the helper's words: who stands here.</summary>
        void Band_(float dt)
        {
            for (int i = 1; i <= 9; i++)
            {
                var f = friends[i]; if (f == null) continue; f.Age += dt; var g = nine[i - 1]; float show = Mathf.SmoothStep(0f, 1f, f.Age / .3f); if (f.Leaves) { f.Here9 += dt; if (f.Here9 > .5f) { if (!Run.Quiet) Run.Fx.Pop(PitBit.Puff, f.Home + Vector3.up, 1f, 3f, .4f, g.Ink); f.Rig?.Dispose(); friends[i] = null; continue; } show *= 1f - f.Here9 / .5f; }
                var at = f.Home; float yaw = f.Yaw; if (f.Leap >= 0f)
                {
                    f.Leap += dt; float act = Mathf.Max(.5f, g.At + .45f); if (f.Leap < Fly) { float k = f.Leap / Fly; at = Vector3.Lerp(f.From, f.To, k) + Vector3.up * (Mathf.Sin(k * Mathf.PI) * 2.6f); } else if (f.Leap < Fly + act) { at = f.To; if (f.Leap - dt < Fly) f.Rig?.Play(g.Do, 1f, false, 0f, .05f); if (!f.Struck && f.Leap >= Fly + Mathf.Min(g.At, .5f)) { f.Struck = true; Strike9(i, f.To - Vector3.up * g.Up); } } else if (f.Leap < Fly * 2f + act) { float k = (f.Leap - Fly - act) / Fly; at = Vector3.Lerp(f.To, f.From, k) + Vector3.up * (Mathf.Sin(k * Mathf.PI) * 2.6f); } else { f.Leap = -1f; Vector3 m; float y; if (Run.Floor.Mark(RoomNow, "ally" + i, out m, out y)) f.Yaw = y + g.Side; }
                }
                else if (bowing || f.Helper) { var to = PitNav.Flat(Run.Eye - at); if (!Run.Quiet && to.sqrMagnitude > .1f) f.Yaw = Mathf.MoveTowardsAngle(f.Yaw, Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg, 140f * dt); yaw = f.Yaw; }
                if (f.Rig == null) continue; float bend = 0f; if (bowing) { f.Bow -= dt; float t = -f.Bow - 1f; if (t > 0f && t < 5.6f) bend = 34f * Mathf.Sin(Mathf.Clamp01((t % 2.8f) / 1.9f) * Mathf.PI); } f.Rig.Root.SetPositionAndRotation(at + (f.Helper ? Vector3.up * (.12f * Mathf.Abs(Mathf.Sin(Run.Clock * 6f))) : Vector3.zero), Quaternion.Euler(0f, yaw, 0f) * Quaternion.Euler(bend, 0f, 0f)); f.Rig.Root.localScale = Vector3.one * (g.Size * (f.Helper ? 1.5f : 1f) * Mathf.Max(.02f, show)); if (Run.Score != null) f.Rig.Beat = (float)Run.Score.Beat; f.Rig.Step(dt);
            }
            Guests_(dt); Plays(dt); Strings(dt);
        }
        /// <summary>What a friend does: the others get it, never you.</summary>
        void Strike9(int k, Vector3 at)
        {
            var ink = nine[k - 1].Ink; if (Run.Host) Run.BlastFoes(at + Vector3.up * .5f, Hits, 95f, 8f, null, PitPain.Bash); if (Run.Quiet) return; Run.Fx.Flat(PitBit.Ring, at + Vector3.up * .1f, .8f, Hits * 1.3f, .4f, ink); Run.Fx.Pop(PitBit.Star, at + Vector3.up, .8f, 4f, .2f, Color.white); Run.Fx.Burst(PitBit.Star, at + Vector3.up * .6f, 16, 8f, .2f, .8f, ink, 6f); Run.Sound.Play(nine[k - 1].Id + "_" + nine[k - 1].Say, at, 1f); Run.Sound.Play("thump", at, .8f);
        }

        // ---------------------------------------------------------------- nine guests outside, and one on the wall

        readonly List<PitRig> guests = new List<PitRig>(); PitRig small9; float guestAge;
        void Guests(bool on)
        {
            foreach (var g in guests) g?.Dispose(); guests.Clear(); small9?.Dispose(); small9 = null; guestAge = 0f; if (!on || Run.Quiet) return; for (int i = 1; i <= 9; i++) { Vector3 at; float yaw; if (!Run.Floor.Mark(RoomNow, "greet" + i, out at, out yaw)) { guests.Add(null); continue; } var g = nine[i - 1]; PitModel m; if (!Run.FoeModels.TryGetValue(g.Id, out m)) { guests.Add(null); continue; } var r = new PitRig(m, Run.Stage, "Guest " + g.Id); r.Root.localScale = Vector3.one * g.Size; r.Root.SetPositionAndRotation(at + Vector3.up * g.Up, Quaternion.Euler(0f, yaw + g.Side, 0f)); r.SetBase(g.Loop, 0f); r.Light = Color.Lerp(Run.Floor.LightAt(at + Vector3.up), new Color(1f, .86f, .7f), .6f); guests.Add(r); }
            PitModel lamp; Vector3 w; float y; if (Run.FoeModels.TryGetValue("offlamp", out lamp) && Run.Floor.Mark(RoomNow, "switch1", out w, out y)) { small9 = new PitRig(lamp, Run.Stage, "Small lamp"); small9.Root.SetPositionAndRotation(w, Quaternion.Euler(0f, y, 0f)); small9.SetBase("hum", 0f); small9.Light = Color.white; }
        }
        void Guests_(float dt)
        {
            if (guests.Count == 0 && small9 == null) return; { var you = Me; if (you != null && you.Standing && you.Tools.Awake) you.Tools.Stow(); } /* both hands free, to play with */ guestAge += dt; float beat = Run.Score == null ? guestAge * 2f : (float)Run.Score.Beat; for (int i = 0; i < guests.Count; i++) { var r = guests[i]; if (r == null) continue; r.Beat = beat; r.Step(dt, 0f, false); r.Sight(Run.Floor); var g = nine[i]; Vector3 at; float yaw; if (Run.Floor.Mark(RoomNow, "greet" + (i + 1), out at, out yaw)) r.Root.position = at + Vector3.up * (g.Up + .14f * Mathf.Abs(Mathf.Sin((beat + (i % 2) * .5f) * Mathf.PI * .5f))); }
            if (small9 != null) { var s = Run.Score; if (s != null && s.Now == "home" && s.InLoop > 176.4f && s.InLoop < 176.4f + dt * 2f) small9.Play("wave"); small9.Beat = beat; small9.Step(dt); }
        }

        // ---------------------------------------------------------------- five parts, one after the other

        int parts_; readonly float[] partFor = new float[6]; static readonly string[] partThing = { "bass", "mike", "guitar", "keys", "drums" }, partClip = { "pluck1", "", "strum", "key1", "play" };
        void Part(int k)
        {
            if (k >= 1 && k <= 5) { parts_ |= 1 << k; partFor[k] = 3f; if (Run.Quiet) return; var rig = Thing(partThing[k - 1] + Here); var at = PartAt(k); var ink = partInk[k - 1]; if (rig != null) { rig.Glow = 1.6f; rig.Hurt(.5f); if (k == 5) { if (rig.Model.Has("rise")) rig.SetBase("play", .2f); } else if (rig.Model.Has("hum")) rig.SetBase("hum"); if (partClip[k - 1] != "") rig.Play(partClip[k - 1]); } for (int i = 0; i < 3; i++) Run.Fx.Pop(PitBit.Ring, at, .3f, 2.2f + 1.2f * i, .5f + .18f * i, ink); Run.Fx.Burst(PitBit.Note, at + Vector3.up * .5f, 14, 3.4f, .16f, 1.6f, ink, -.6f); PitSelf.Buzz(0, .5f + .1f * k, .15f); PitSelf.Buzz(1, .5f + .1f * k, .15f); return; }
            if (k == 6) { flash9 = 1f; if (Run.Quiet) return; var at = At0(44f, 1.2f, 21.6f); Run.Sound.Flat("h_shrink", .8f); for (int i = 0; i < 5; i++) Run.Fx.Pop(PitBit.Ring, at, .5f, 6f + 3f * i, .7f + .22f * i, partInk[i]); Run.Fx.Burst(PitBit.Confetti, at + Vector3.up, 70, 7f, .1f, 2.4f, gold, 3f); PitSelf.Buzz(0, 1f, .9f); PitSelf.Buzz(1, 1f, .9f); return; }
            if (k == 7) { flash9 = 1f; loud9 = 6f; if (Run.Quiet) return; PitSelf.Buzz(0, 1f, 1.2f); PitSelf.Buzz(1, 1f, 1.2f); }
        }
        Vector3 PartAt(int k) { var rig = Thing(partThing[k - 1] + Here); if (rig == null) return Run.Eye + Vector3.forward * 3f; Vector3 at = rig.Root.position; return at + Vector3.up * (k == 5 ? 1.1f : k == 2 ? 1.5f : .9f); }
        float flash9, loud9, ring9; int beats9;
        void Plays(float dt)
        {
            flash9 = Mathf.Max(0f, flash9 - dt * .8f); if (parts_ != 0 && Run.Score != null && !Run.Quiet) { int n = (int)Run.Score.Beat; if (n != beats9) { beats9 = n; for (int k = 1; k <= 5; k++) if ((parts_ & 1 << k) != 0) { var rig = Thing(partThing[k - 1] + Here); if (rig == null) continue; if (k == 1) rig.Play("pluck" + (n % 4 + 1)); else if (k == 3) rig.Play("strum"); else if (k == 4) rig.Play("key" + (n * 2 % 5 + 1)); if ((n + k) % 2 == 0) Run.Fx.Burst(PitBit.Note, PartAt(k) + Vector3.up * .3f, 1, 1.6f, .15f, 1.5f, partInk[k - 1], -.5f); } } }
            if (loud9 > 0f) { loud9 -= dt; if ((ring9 -= dt) <= 0f && !Run.Quiet) { ring9 = .34f; var at = Place("boss2") + Vector3.up * 6f; int i = (int)(loud9 * 3f) % 5; Run.Fx.Pop(PitBit.Ring, at, 3f, 80f, 1.5f, partInk[i]); Run.Fx.Burst(PitBit.Note, at + new Vector3(Run.Fx.R(-14f, 14f), Run.Fx.R(-3f, 8f), 6f), 6, 11f, .9f, 2.4f, partInk[i], -.3f); } }
        }

        // ---------------------------------------------------------------- 11b: play. Whatever you touch fits, for it knows the chord of the moment

        bool free9; readonly bool[] near9 = new bool[2]; readonly int[] on9_ = { -1, -1 }; readonly float[] rest9 = new float[16]; readonly Vector3[] was9 = new Vector3[2]; int effect; internal int Notes9;
        static readonly int[] rootsOf = { 28, 31, 33, 35, 36, 37, 38 }, bassUp = { 0, 7, 12, 19 }, keyNotes = { 64, 67, 69, 71, 74 };
        /// <summary>The chord of the music now: which of the seven roots.</summary>
        int Root9() { var s = Run.Score; if (s == null) return 0; var list = s.At["roots"]; if (list.Count == 0) return 0; int midi = 28; float t = s.InLoop; for (int i = 0; i < list.Count; i++) { if (list[i][0].F() > t + .06f) break; midi = Mathf.RoundToInt(list[i][1].F()); } int best = 0; for (int i = 0; i < rootsOf.Length; i++) if (Mathf.Abs(rootsOf[i] - midi) < Mathf.Abs(rootsOf[best] - midi)) best = i; return best; }
        /// <summary>Hands on strings, keys and pedals. 1 to 4 the bass, 5 the guitar, 6 to 10 the keys, 11 to 13 pedals.</summary>
        void Strings(float dt)
        {
            for (int i = 0; i < rest9.Length; i++) rest9[i] -= dt; var you = Me; if (Here != "11b" || you == null || !you.Standing) return; for (int h = 0; h < 2; h++)
            {
                var hand = you.Hands[h]; if (!hand.Tracked) { on9_[h] = -1; continue; } var now = hand.At + hand.Forward * .07f; var prior = was9[h]; was9[h] = now; float speed = (now - prior).magnitude / Mathf.Max(.001f, dt); if (speed > 30f) continue; int touch = Touch9(now, prior, speed); if (touch == on9_[h]) continue; on9_[h] = touch; if (touch < 0 || rest9[touch] > 0f) continue; rest9[touch] = touch >= 11 ? .5f : .11f; Notes9++; PitSelf.Buzz(h, .5f, .05f); if (touch >= 11) Request("f10pedal", touch - 10, Vector3.zero, "", you); else { int root = Root9(); Sound9(touch, root); Request("f10note", touch | root << 5, Vector3.zero, "", you); }
            }
        }
        int Touch9(Vector3 now, Vector3 prior, float speed)
        {
            var bass = Thing("bass11b"); if (bass != null && speed > .25f) for (int i = 1; i <= 4; i++) { Vector3 p; if (bass.TryPoint("string" + i, out p) && Close9(prior, now, p) < .055f + (speed > 1f ? .02f : 0f) || bass.TryPoint("string" + i, out p) && Cross9(prior, now, p, bass.Root)) return i; } var guitar = Thing("guitar11b"); if (guitar != null && speed > .3f) { Vector3 p; if (guitar.TryPoint("strings", out p) && Close9(prior, now, p) < .15f) return 5; } var keys = Thing("keys11b"); if (keys != null) for (int i = 1; i <= 5; i++) { Vector3 p; if (!keys.TryPoint("key" + i, out p)) continue; var d = keys.Root.InverseTransformPoint(now) - keys.Root.InverseTransformPoint(p); if (Mathf.Abs(d.x) < .1f && Mathf.Abs(d.z) < .16f && d.y < .07f && d.y > -.15f) return 5 + i; } for (int i = 1; i <= 3; i++) { var pedal = Thing("pedal" + i); Vector3 p; if (pedal != null && pedal.TryPoint("top", out p) && PitNav.Flat(now - p).magnitude < .24f && now.y < p.y + .12f && now.y > p.y - .3f) return 10 + i; } return -1;
        }
        static float Close9(Vector3 a, Vector3 b, Vector3 p) { var d = b - a; float t = d.sqrMagnitude < 1e-8f ? 0f : Mathf.Clamp01(Vector3.Dot(p - a, d) / d.sqrMagnitude); return (a + d * t - p).magnitude; }
        /// <summary>Across a string: strings are long, and the hand may cross them a little higher or lower.</summary>
        static bool Cross9(Vector3 a, Vector3 b, Vector3 p, Transform root) { Vector3 x = root.InverseTransformPoint(a) - root.InverseTransformPoint(p), y = root.InverseTransformPoint(b) - root.InverseTransformPoint(p); if (x.x * y.x > 0f || Mathf.Abs(y.x - x.x) < 1e-5f) return false; var on = Vector3.Lerp(x, y, x.x / (x.x - y.x)); return Mathf.Abs(on.y) < .26f && Mathf.Abs(on.z) < .13f; }
        void Sound9(int touch, int root)
        {
            if (Run.Quiet) return; string name, sound; Vector3 at; Color ink; int low = rootsOf[Mathf.Clamp(root, 0, rootsOf.Length - 1)]; float by; /* half tones away from the note that was recorded */ if (touch <= 4) { name = "bass11b"; sound = touch <= 2 ? "h_bass" : "h_high"; by = low + bassUp[touch - 1] - (touch <= 2 ? 36 : 50); ink = partInk[0]; } else if (touch == 5) { name = "guitar11b"; sound = "h_chord"; by = low - 33; ink = partInk[2]; } else { name = "keys11b"; sound = "h_key"; by = keyNotes[(touch - 6) % 5] - 69; ink = partInk[3]; }
            var rig = Thing(name); at = rig == null ? Run.Eye : touch <= 4 ? rig.Point("string" + touch) : touch == 5 ? rig.Point("strings") : rig.Point("key" + (touch - 5)); rig?.Play(touch <= 4 ? "pluck" + touch : touch == 5 ? "strum" : "key" + (touch - 5)); Run.Sound.Play(sound, at, 1f, null, false, Mathf.Pow(2f, by / 12f)); Run.Fx.Pop(PitBit.Ring, at, .05f, .45f, .3f, ink); Run.Fx.Burst(PitBit.Note, at + Vector3.up * .15f, 2, 1.4f, .09f, 1.3f, ink, -.6f); if ((effect & 1) != 0) Run.Fx.Burst(PitBit.Star, at, 8, 3f, .06f, .7f, gold, 3f); if ((effect & 2) != 0) for (int i = 1; i <= 3; i++) Run.Fx.Pop(PitBit.Ring, at + Vector3.up * .22f * i, .05f, .5f + .25f * i, .3f + .16f * i, volt); if ((effect & 4) != 0) Run.Fx.Burst(PitBit.Bolt, at, 5, 3.5f, .16f, .6f, pink, 0f);
        }
        void Pedal9(int k) { if (k < 1 || k > 3) return; effect ^= 1 << (k - 1); bool on = (effect & 1 << (k - 1)) != 0; var rig = Thing("pedal" + k); rig?.SetBase(on ? "hot" : "idle"); rig?.Play(on ? "press" : "off"); if (Run.Quiet || rig == null) return; Run.Sound.Play(on ? "h_pedal" : "lamp_out", rig.Root.position, 1f, null, false, on ? 1f + .19f * (k - 1) : 1f); Run.Fx.Pop(PitBit.Ring, rig.Point("top"), .1f, 1.1f, .4f, k == 1 ? gold : k == 2 ? volt : pink); }

        bool Bands(string word, int a, int b, Vector3 v, string text)
        {
            switch (word)
            {
                case "f10part": Part(a); return true;
                case "f10ally": Ally(a, b, v); return true;
                case "f10guests": Guests(a != 0); effect = 0; return true;
                case "f10note": { var you = Me; if (you == null || b != you.Index) Sound9(a & 31, a >> 5 & 7); return true; }
                case "f10pedal": Pedal9(a); return true;
            }
            return false;
        }
        void DrawBand(PitFx fx, float beat)
        {
            if (parts_ != 0 && Here == "01") { var amp = At0(44.14f, .75f, 22.5f); for (int k = 1; k <= 5; k++) if ((parts_ & 1 << k) != 0) { Vector3 a = PartAt(k), prior = a; for (int i = 1; i <= 8; i++) { float s = i / 8f; var q = Vector3.Lerp(a, amp, s) + new Vector3(Mathf.Sin(s * 9f + Run.Clock * 11f + k), Mathf.Sin(s * 7f - Run.Clock * 9f + k * 2f), 0f) * (.1f * Mathf.Sin(s * Mathf.PI)); fx.Cord(prior, q, .028f, partInk[k - 1], Run.Eye); fx.Cord(prior, q, .011f, Color.white, Run.Eye); prior = q; } } }
            for (int i = 1; i <= 9; i++) { var f = friends[i]; if (f == null || !f.Helper) continue; Arrows(fx, f.Home + Vector3.up * 4f, nine[i - 1].Ink, 1.6f); }
            if (flash9 > .01f) { var c = Run.Eye + Run.Gaze * Vector3.forward * .26f; Vector3 r = Run.Gaze * Vector3.right * .9f, u = Run.Gaze * Vector3.up * .9f; fx.Fill(c - r - u, c - r + u, c + r + u, c + r - u, new Color(1f, .97f, .85f, .55f * Mathf.SmoothStep(0f, 1f, flash9))); }
        }
    }
}
#endif
