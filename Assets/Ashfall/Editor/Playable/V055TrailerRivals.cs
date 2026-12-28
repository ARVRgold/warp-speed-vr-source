#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using UnityEngine;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.5.5, only for the film: the one you fight. A real opponent of the arena (its outfit, its gun, its bullets, its fall) and a real rival of the race, whose way the shot list decides, seen from you:
    ///   arena   "-3 foe 25 vec 12 -3 1"       from now on one opponent: outfit, gun, so many metres ahead of your eyes, to the right, up; the others are not there
    ///           "0.5 foego 9 4 1.5 .8"        it goes to there in so many seconds (it always weaves a little and looks at you)          "1 foefire 1 2.5": it shoots at you, so many degrees wide
    ///           "2.2 foedown"                 your next bullet is one too many: it falls as anybody falls there       "foeland 1": it stands on the ground     "foeglide 1": wings out
    ///           "-4 mate 1" and "-4 foeat 1"  number 0 is one of your own team and shoots at opponent number 1
    ///   race    "0 by 0 6 2 .3 .8"            racer 0 is 6 m ahead of you, 2 m to the right, .3 m up, within .8 s, and stays there          "2 let 0": it flies by itself again
    /// </summary>
    public static partial class V030Trailer
    {
        sealed class Guided { public int N; public Vector3 From, To, Now, Was; public float Age, For = .01f; public bool Fresh = true; public int Style; public string Gun = ""; public bool Fires, Lands, Glides, Fled; public float Wide = 2f, Next, Burst, Clock, Jump = -1f, JumpFor = .6f, High; public int At = -1; }
        static readonly List<Guided> foes = new List<Guided>(), beside_ = new List<Guided>(); static bool foesCounted; static Vector3 ground; static float groundYaw;
        static MethodInfo puppetShoot, puppetLose, puppetGun;

        static bool held; static float glancing; static Vector2 glance, glanceGoes;
        /// <summary>The turn of your head on top of the way you fly.</summary>
        static Quaternion Glance(Vector3 at, Quaternion turn, float dt)
        {
            var want = Vector2.zero; if (glancing > 0f && loop.Heist != null && dt > 0f) { var body = Get(((IList)Get(Get(loop.Heist, "racers"), "All"))[0], "Body") as Transform; if (body != null) { var to = Quaternion.Inverse(turn) * (body.position - at); want = new Vector2(Mathf.Clamp(Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg, -80f, 80f), Mathf.Clamp(-Mathf.Atan2(to.y, new Vector2(to.x, to.z).magnitude) * Mathf.Rad2Deg, -25f, 25f)) * glancing; } }
            if (dt > 0f) glance = Vector2.SmoothDamp(glance, want, ref glanceGoes, .13f, 260f, dt); return turn * Quaternion.Euler(glance.y, glance.x, 0f);
        }
        static void GuideBegin() { held = false; glancing = 0f; glance = glanceGoes = Vector2.zero; foes.Clear(); foesCounted = false; beside_.Clear(); }

        /// <summary>True when the word was one of these. "foe", "foego" ... speak of the first opponent, "foe2", "foego2" ... of the second.</summary>
        static bool GuideCue(Cue c)
        {
            string what = c.Do; int n = 0; if (what.StartsWith("foe", StringComparison.Ordinal) && char.IsDigit(what[what.Length - 1])) { n = what[what.Length - 1] - '1'; what = what.Substring(0, what.Length - 1); } var foe = foes.Find(x => x.N == n);
            switch (what)
            {
                case "foe": foes.RemoveAll(x => x.N == n); foes.Add(foe = new Guided { N = n, From = new Vector3(N(c, 3), N(c, 4), N(c, 2)), To = new Vector3(N(c, 3), N(c, 4), N(c, 2)), Age = 1f, Style = (int)N(c, 0), Gun = c.With[1], Clock = n * 1.7f }); Alone(); return true;
                case "foego": if (foe != null) { foe.From = foe.Now; foe.To = new Vector3(N(c, 1), N(c, 2), N(c, 0)); foe.Age = 0f; foe.For = Mathf.Max(.01f, N(c, 3, .6f)); } return true;
                case "foefire": if (foe != null) { foe.Fires = N(c, 0, 1f) > 0f; foe.Wide = N(c, 1, 2f); foe.Burst = 0f; } return true;
                case "foeland": if (foe != null) { foe.Lands = N(c, 0, 1f) > 0f; ground = loop.Rig.Head.transform.position; groundYaw = shot.path.Length >= 6 ? Mathf.Atan2(shot.path[3] - shot.path[0], shot.path[5] - shot.path[2]) * Mathf.Rad2Deg : yaw; } return true;
                case "foeat": if (foe != null) foe.At = (int)N(c, 0); return true; // it looks at opponent number so much (from 0) and shoots at that one: a friend, who fights beside you
                case "mate": return true; // see Alone: opponent number 0 is a real one of your own team
                case "foejump": if (foe != null) { foe.Jump = 0f; foe.High = N(c, 0, 1f); foe.JumpFor = N(c, 1, .6f); } return true; // so many metres high, for so long
                case "foeglide": if (foe != null) foe.Glides = N(c, 0, 1f) > 0f; return true;
                case "foedown": // your next bullet is one too many; "foedown 1 6 14": and it flies that way (right, up, ahead of you, m/s), as somebody flies whom a fast kill throws
                    if (foe != null) { var run = R26BotRuntime.Active; if (c.With.Length >= 3) { var bot = ((IList)Get(run, "bots"))[foe.N]; Set(bot, "Fling", Quaternion.Euler(0f, foe.Lands ? groundYaw : yaw, 0f) * new Vector3(N(c, 0), N(c, 1) - 3f, N(c, 2)) / 1.3f); Set(bot, "FlingUntil", (float)Get(run, "runTime") + 1f); } if (puppetLose == null) puppetLose = typeof(R26BotRuntime).GetMethod("PuppetLose", Any); puppetLose.Invoke(run, new object[] { foe.N, 9999f }); if (told != null) told.WriteLine(clock.ToString("0.00") + " foe falls"); foes.Remove(foe); } return true;
                case "rooms": // the game's own page OPEN ROOMS; the four rooms on it are made up, and nothing asks the real list
                {
                    var ui = loop.UI; Set(ui, "friendsOpen", true); Set(ui, "friendsBrowse", true); Set(ui, "friendsKeypad", false); Set(ui, "friendsOther", false); Set(ui, "publicRoomPage", 0); Set(ui, "nextPublicRoomRefresh", Time.unscaledTime + 9999f);
                    ui.SetPublicRooms(new[] { new Ashfall.Integration.Playable.Online.PublicRoom("1", "THE LOUD NEIGHBORS", "", "pit:" + PitFloor(2), 3, 4, true), new Ashfall.Integration.Playable.Online.PublicRoom("2", "ONLY BASS PLAYERS", "", "pit:" + PitFloor(7), 2, 4, false), new Ashfall.Integration.Playable.Online.PublicRoom("3", "WHO BIT MY SHOE", "", "pit:" + PitFloor(6), 3, 4, true), new Ashfall.Integration.Playable.Online.PublicRoom("4", "GRANDMA PLAYS DRUMS", "", "pit:" + PitFloor(1), 1, 4, false) }, Ashfall.Integration.Playable.Online.RoomListState.Ready, "");
                    ui.GetType().GetMethod("SetPage", Any, null, new[] { typeof(R23UiPage) }, null).Invoke(ui, new object[] { R23UiPage.Ready }); ui.GetType().GetMethod("Build", Any, null, Type.EmptyTypes, null).Invoke(ui, null); return true;
                }
                case "aim": shot.aim = c.With[0]; return true;
                case "glance": glancing = N(c, 0, 1f); return true; // your head turns after rival 0 (so much of the way), as anybody looks after somebody he has hit; 0: ahead again
                case "hold": held = N(c, 0, 1f) > 0f; return true; // he stays beside you even while he spins
                case "cut": // "cut 0": should the game's own blow have missed rival 0 in this take, the same cut lands now
                {
                    var run = loop.Heist; if (run == null) return true; var racers = Get(run, "racers"); var r = ((IList)Get(racers, "All"))[(int)N(c, 0)]; float spin = (float)Get(r, "Spin"); told.WriteLine(clock.ToString("0.00") + " cut: spin " + spin.ToString("0")); if (spin > 300f) return true;
                    racers.GetType().GetMethod("Cut", Any).Invoke(racers, new object[] { r, Get(run, "Eye") }); run.GetType().GetMethod("CutFelt", Any).Invoke(run, new object[] { Get(r, "Position"), (Vector3)Get(r, "Forward") * (float)Get(r, "Speed"), "" }); Note(shot.id + " the rig cuts"); return true;
                }
                case "cruise": shot.cruise = N(c, 0, 52f); return true; // from now on you fly so fast
                case "list": Listing(); return true; // the names of everything in the picture, into the log
                case "blade": bladeLow = Mathf.Min(1f, N(c, 0, 1f)); bladeOut = N(c, 0, 1f) > 1f; return true; // 1: the blade hangs low at your side, 0: up, 2: the arm stretched out, for a camera behind you
                case "by": { int r = (int)N(c, 0); var g = beside_.Find(x => x.N == r); if (g == null) beside_.Add(g = new Guided { N = r }); g.From = g.Fresh ? new Vector3(N(c, 2), N(c, 3), N(c, 1)) : g.Now; g.To = new Vector3(N(c, 2), N(c, 3), N(c, 1)); g.Age = 0f; g.For = Mathf.Max(.01f, N(c, 4, .6f)); return true; }
                case "let": beside_.RemoveAll(x => x.N == (int)N(c, 0)); return true;
            }
            return false;
        }

        /// <summary>Only these: the match keeps as many as the first team slot of the enemy says (its memory is not touched, so other runs keep theirs).</summary>
        static void Alone()
        {
            if (foesCounted) return; foesCounted = true; int all = 1; foreach (string line in shot.events.Split(';')) { var w = line.Trim().Split(' '); if (w.Length > 1 && w[1].Length == 4 && w[1].StartsWith("foe", StringComparison.Ordinal) && char.IsDigit(w[1][3])) all = Mathf.Max(all, w[1][3] - '0'); }
            var run = R26BotRuntime.Active; if (run == null) return; var counts = (int[])Get(run, "teamCounts"); for (int i = 0; i < counts.Length; i++) counts[i] = i == 1 ? all : 0; if (shot.events.Contains(" mate ")) { counts[0] = 1; counts[1] = all - 1; } Set(run, "localCount", all);
        }

        static void Guide(float dt)
        {
            if (dt <= 0f) return; if (loop.Heist != null) { foreach (var g in beside_) Escort(g, dt); return; }
            var run = R26BotRuntime.Active; if (run == null) return; var bots = (IList)Get(run, "bots"); foreach (var foe in foes) if (foe.N < bots.Count) Guide(run, bots[foe.N], foe, dt);
        }
        static string PitFloor(int level) { return new[] { "on-air", "lost-and-found", "death-by-catering", "dead-air", "deep-cuts", "space-bar", "dead-on-tour", "heavy-medieval", "block-party" }[level]; }
        static IList BotsOf(R26BotRuntime run) { return (IList)Get(run, "bots"); }
        static void Guide(R26BotRuntime run, object bot, Guided foe, float dt)
        {
            if ((bool)Get(bot, "Dead")) return;
            foe.Clock += dt; foe.Age += dt; float k = foe.Lands ? Mathf.Clamp01(foe.Age / foe.For) : Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(foe.Age / foe.For)); foe.Now = Vector3.Lerp(foe.From, foe.To, k); var weave = foe.Lands ? Vector3.zero : new Vector3(Mathf.Sin(foe.Clock * 1.9f) * .7f, Mathf.Sin(foe.Clock * 2.7f) * .35f, Mathf.Sin(foe.Clock * 1.3f) * .5f);
            var head = loop.Rig.Head.transform; var q = Quaternion.Euler(0f, foe.Lands ? groundYaw : yaw, 0f); var feet = (foe.Lands ? ground : head.position) + q * (foe.Now + weave) + Vector3.down * 1.1f; RaycastHit hit; if (foe.Lands && Physics.Raycast(feet + Vector3.up * 3f, Vector3.down, out hit, 14f, 1 | 1 << 8, QueryTriggerInteraction.Ignore)) feet = hit.point;
            bool stands = foe.Lands; if (foe.Jump >= 0f) { foe.Jump += dt / foe.JumpFor; if (foe.Jump >= 1f) foe.Jump = -1f; else { feet += Vector3.up * (4f * foe.High * foe.Jump * (1f - foe.Jump)); stands = false; } }
            var speed = foe.Fresh ? Vector3.zero : Vector3.ClampMagnitude((feet - foe.Was) / dt, 90f); foe.Was = feet; foe.Fresh = false; var body = (R26BotBody)Get(bot, "Body"); body.Feet = R26BotWorldUnity.V(feet); body.Velocity = R26BotWorldUnity.V(speed); var goal = head.position; if (foe.At >= 0 && foe.At < BotsOf(run).Count) goal = R26BotWorldUnity.U(((R26BotBody)Get(BotsOf(run)[foe.At], "Body")).Feet) + Vector3.up * 1.6f; var to = goal - feet; body.Yaw = Mathf.Atan2(to.x, to.z); body.Grounded = stands; body.Mode = stands ? R26BotMode.Ground : foe.Glides ? R26BotMode.Glide : R26BotMode.Air; body.Crouch = 0f; body.GripLeft = body.GripRight = false;
            body.HandRight = new R26Vec(.17f, 1.34f, .36f); body.HandLeft = new R26Vec(-.06f, 1.32f, .50f); Set(bot, "FrozenUntil", 1e9f); Set(bot, "Style", foe.Style); Set(bot, "Health", 100f); var pilot = Get(bot, "Pilot"); Set(pilot, "FaceTarget", true); Set(bot, "ProtectedUntil", 0.0);
            if (foe.Gun != "") { if (puppetGun == null) puppetGun = typeof(R26BotRuntime).GetMethod("PuppetGun", Any); puppetGun.Invoke(run, new object[] { foe.N, foe.Gun }); }
            if (!foe.Fires) return; foe.Burst += dt; if (foe.Burst % .8f > .5f || (foe.Next -= dt) > 0f) return; foe.Next = .1f; Vector3 from; var with = new object[] { foe.N, null }; if (!(bool)typeof(R26BotRuntime).GetMethod("TryMuzzle", Any).Invoke(run, with)) return; from = (Vector3)with[1];
            if (puppetShoot == null) puppetShoot = typeof(R26BotRuntime).GetMethod("PuppetShoot", Any); puppetShoot.Invoke(run, new object[] { foe.N, goal + Vector3.down * .25f + head.right * Mathf.Sin(foe.Clock * 5f) * .5f - from, foe.Wide }); if (told != null && rolling) told.WriteLine(clock.ToString("0.00") + " foe shoots");
        }

        /// <summary>A rival stays beside you: its place on the line is yours plus so much.</summary>
        static void Escort(Guided g, float dt)
        {
            var run = loop.Heist; var racers = (IList)Get(Get(run, "racers"), "All"); if (g.N >= racers.Count) return; var r = racers[g.N]; g.Age += dt; float k = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(g.Age / g.For)); g.Now = Vector3.Lerp(g.From, g.To, k); float s = run.Progress; var mid = SkyjackTest.OnLine(s, 0f, 0f); var me = loop.Rig.Head.transform.position - mid; float right = Vector3.Dot(me, SkyjackTest.OnLine(s, 1f, 0f) - mid), up = Vector3.Dot(me, SkyjackTest.OnLine(s, 0f, 1f) - mid);
            if ((float)Get(r, "Spin") > 0f && !g.Fresh && !held) return; /* cut: it tumbles away as the game wants */ g.Fresh = false; Set(r, "Progress", s + g.Now.z); Set(r, "Lat", right + g.Now.x); Set(r, "LatTarget", right + g.Now.x); Set(r, "Vert", up + g.Now.y); Set(r, "VertTarget", up + g.Now.y); Set(r, "Speed", loop.Rig.MotionVelocity.magnitude); Set(r, "Slow", 0f); Set(r, "Hold", 1f); Set(r, "BumpCooldown", 5f); Set(r, "HazardImmune", 1f);
        }
    }
}
#endif
