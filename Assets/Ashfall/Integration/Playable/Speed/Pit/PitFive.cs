#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.Networking;

namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanRemoteAvatar
    {
        /// <summary>Where this friend's glove is as you see it, if there is no gun in it.</summary>
        internal bool Palm(int hand, out Vector3 at) { var glove = hand == 0 ? left : right; at = glove == null ? Vector3.zero : glove.position; return glove != null && visible && handsReady && !Away && !RemoteHolding(hand); }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// 0.5.5: a high five, or two fists. A free hand of yours meets a free hand of a friend with some speed: a clap, a star, confetti, both hands feel it. Nothing else comes of it.
    /// Every headset looks for itself at what it shows (your own hand now, the friend's as it is drawn), so it claps when you see it touch. The others see theirs too.
    /// </summary>
    internal sealed partial class PitStage
    {
        internal const float FiveNear = .21f, FiveFast = .9f, FiveApart = .42f; internal int Fives; internal Func<List<R24LanRemoteAvatar>> FiveWith;
        /// <summary>How fast a point moves: the way of the last frames through their time. Frame by frame it would jump with every uneven frame.</summary>
        struct Pace { Vector3 was, way; float time; bool on; public Vector3 V; public void Step(Vector3 at, float dt) { if (on) { way = way * .7f + (at - was); time = time * .7f + dt; V = Vector3.ClampMagnitude(way / Mathf.Max(.001f, time), 12f); } was = at; on = true; } }
        sealed class Five { public readonly Pace[] Hand = new Pace[2]; public float Rest; public bool Off = true; }
        readonly Dictionary<R24LanRemoteAvatar, Five> fives = new Dictionary<R24LanRemoteAvatar, Five>(); readonly List<R24LanRemoteAvatar> fiveMates = new List<R24LanRemoteAvatar>(); float fiveLook; readonly Pace[] fiveMine = new Pace[2];
        void HighFives(float dt)
        {
            if (Run.Quiet || dt <= 0f) return;
            if ((fiveLook -= dt) <= 0f) { fiveLook = 1f; fiveMates.Clear(); if (FiveWith != null) fiveMates.AddRange(FiveWith()); else if (Run.Players > 1 && Loop.LanSession != null) Loop.LanSession.GetComponentsInChildren(true, fiveMates); if (fives.Count > 8) fives.Clear(); }
            if (fiveMates.Count == 0) return; for (int i = 0; i < 2; i++) fiveMine[i].Step(You.Hands[i].At, dt); // both hands measured alike: riding side by side is no speed
            foreach (var mate in fiveMates)
            {
                if (mate == null) continue; Five f; if (!fives.TryGetValue(mate, out f)) fives[mate] = f = new Five(); f.Rest -= dt; float least = 9f;
                for (int h = 0; h < 2; h++)
                {
                    Vector3 at; if (!mate.Palm(h, out at)) { f.Hand[h] = default; continue; } f.Hand[h].Step(at, dt);
                    for (int i = 0; i < 2; i++)
                    {
                        if (You.Down || !You.Hands[i].Tracked || i == You.Main && You.Tools.Held != null) continue; var gap = You.Hands[i].At - at; float far = gap.magnitude; least = Mathf.Min(least, far); var v = f.Hand[h].V - fiveMine[i].V;
                        if (far > FiveNear || !f.Off || f.Rest > 0f) continue; if (v.magnitude < FiveFast || Vector3.Dot(v, gap) <= 0f) { if (far < .08f) f.Off = false; continue; } // a slow touch, or hands on their way apart: nothing, until they have been apart
                        f.Off = false; f.Rest = .5f; Fives++; var spot = (at + You.Hands[i].At) * .5f; Run.Sound.Play("highfive", spot, 1f); Run.Fx.Hit(spot, .55f, new Color(1f, .86f, .2f)); Run.Fx.Confetti(spot, 26, 2.6f); PitSelf.Buzz(i, .85f, .09f);
                    }
                }
                if (least > FiveApart) f.Off = true;
            }
        }
    }

#if UNITY_EDITOR
    internal sealed partial class PitSmoke
    {
        /// <summary>"five" for tools/speed-pit/play.sh: a friend stands in front of you and brings a hand to yours, fast, slowly, past it, twice in a row, and with a tool in your hand.</summary>
        IEnumerator FiveTest(Dictionary<string, string> o)
        {
            Floors.Yard.OnFloor = ""; Floors.Yard.Room = null; Floors.Yard.Endless = false; Floors.Yard.Who = new[] { "oddsock" }; Floors.Yard.With = new string[0]; Floors.Yard.Kit = new string[0]; yield return Down(new PitTrip { Slug = "yard" }); if (Stage == null) yield break; var stage = Stage; var you = stage.You; bPoint = null; man.Instead = BagFrame; float pace = PitTest.Dt; PitTest.Dt = Time.captureDeltaTime = 0f; /* the friend's hands are smoothed in real time */ you.Place(PitStage.Home + new Vector3(0, 0, -6f), 0f); yield return Real_(.6f); Vector3 off = new Vector3(.6f, 1.2f, .9f); float side = 0f; R24LanRemoteAvatar friend = null;
            Vector3 Mine() { return you.Hands[1 - you.Main].At; }
            void Frame() { var feet = you.Feet + Vector3.forward * .95f; R24LanTransform T(Vector3 p, Quaternion q) { return new R24LanTransform(new Ashfall.Core.Float3(p.x, p.y, p.z), new R24LanRotation(q.x, q.y, q.z, q.w)); } var q0 = Quaternion.Euler(0, 180f, 0); var hand = Mine() + off + Vector3.right * side;
                var pose = new R24LanPose("menu", 0, 15, T(feet, q0), T(feet + Vector3.up * 1.65f, q0), T(feet + new Vector3(.4f, .9f, 0f), q0), T(hand, q0), new Ashfall.Core.Float3(), 0f, 0f); if (friend == null) { friend = new GameObject("Friend for a high five").AddComponent<R24LanRemoteAvatar>(); friend.Initialize("five", "FRIEND", loop.Rig.Head, pose); } else friend.Receive(pose); }
            stage.FiveWith = () => friend == null ? new List<R24LanRemoteAvatar>() : new List<R24LanRemoteAvatar> { friend }; float until = Time.realtimeSinceStartup + 40f; while (Vector3.Distance(Mine(), you.Feet) > 3f && Time.realtimeSinceStartup < until) yield return null; while ((friend == null || !friend.Ready) && Time.realtimeSinceStartup < until) { Frame(); yield return null; } Check("the friend has hands", friend != null && friend.Ready); for (float t = 0; t < 1.2f; t += Time.unscaledDeltaTime) { Frame(); yield return null; }
            IEnumerator Go(Vector3 from, Vector3 to, float seconds) { for (float t = 0; t < seconds; t += Time.unscaledDeltaTime) { off = Vector3.Lerp(from, to, t / seconds); Frame(); yield return null; } off = to; Frame(); yield return null; }
            var away = new Vector3(0f, .25f, .75f); int n = stage.Fives; yield return Go(away, Vector3.zero, .2f); yield return Go(Vector3.zero, Vector3.zero, .12f); Snap("five"); Check("the friend's glove is where yours is", friend.Palm(1, out var palm) && Vector3.Distance(palm, Mine()) < .2f, F(Vector3.Distance(palm, Mine())) + " m"); Check("fast: a clap", stage.Fives == n + 1, (stage.Fives - n).ToString()); yield return Go(Vector3.zero, Vector3.zero, .8f); Check("resting on each other: no second one", stage.Fives == n + 1, (stage.Fives - n).ToString());
            yield return Go(Vector3.zero, away, .3f); yield return Go(away, Vector3.zero, .2f); yield return Go(Vector3.zero, Vector3.zero, .2f); Check("again: again", stage.Fives == n + 2, (stage.Fives - n).ToString()); yield return Go(Vector3.zero, away, .3f); yield return Go(away, away, .6f); n = stage.Fives; yield return Go(away, Vector3.zero, 2.2f); Check("slowly: nothing", stage.Fives == n, (stage.Fives - n).ToString());
            yield return Go(Vector3.zero, away, .3f); yield return Go(away, away, .3f); Check("quickly away again: nothing", stage.Fives == n, (stage.Fives - n).ToString()); side = you.Main == 1 ? -.5f : .5f; /* away from the other hand */ yield return Go(away, away, .4f); yield return Go(away, Vector3.zero, .2f); yield return Go(Vector3.zero, Vector3.zero, .3f); Check("half a meter beside it: nothing", stage.Fives == n, (stage.Fives - n).ToString()); stage.FiveWith = null; man.Instead = null; PitTest.Dt = Time.captureDeltaTime = pace;
            // Something holds a friend: one is told what helps, at most twice.
            var run = stage.Run; var foe = run.Spawn("oddsock", you.Feet + new Vector3(2f, 0, 3f), 180f); foe.Hp = foe.Most = 500f; foe.Brain.Rooted = true; foe.Stun(60f); var other = new PitPuppet { Owned = false }; run.Add(other); other.Place(you.Feet + new Vector3(1.2f, 0, 2.4f), 180f); Words_.Clear(); int Told_() { int k = 0; foreach (var w in Words_) if (w.StartsWith("A FRIEND IS CAUGHT", StringComparison.Ordinal)) k++; return k; }
            you.SafeFor = 99f; yield return Wait(.5f); Check("nobody is held: no word", Told_() == 0); for (int k = 1; k < 4; k++) { other.Grip = new PitGrip { By = foe, Strength = 999f, Most = 99f }; yield return Wait(.7f); if (k == 1) Snap("caught"); Check("held for the " + k + ". time: " + Mathf.Min(k, 2) + " word" + (k > 1 ? "s" : ""), Told_() == Mathf.Min(k, 2), Told_().ToString()); other.Grip = null; yield return Wait(.4f); } Destroy(friend.gameObject);
        }
    }
#endif
}
#endif
