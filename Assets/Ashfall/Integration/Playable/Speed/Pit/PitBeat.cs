#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal abstract partial class PitScript { /// <summary>Hits on the beat of the music count half as much again on this floor (PitBeat.cs).</summary>
        internal virtual bool Grooves { get { return false; } } }

    /// <summary>
    /// ON THE BEAT (floor 9): a shot, a throw or a landing within 80 ms of a beat (110 on EASY) rings and hits half as hard again. Off the beat costs nothing.
    /// What one hears comes a little after the clock (headset sound is some 40 ms late, and nobody taps early on purpose), so the window sits that much later.
    /// </summary>
    internal sealed partial class PitRun
    {
        internal const float Louder9 = 1.5f, Late9 = .035f; internal static bool GrooveTest; /// <summary>For tests and the show: hits that landed on a beat, of all; beats in a row that somebody of this machine hit.</summary>
        internal int OnBeats, OffBeats, InStep; long lastStep = -9; internal Action<int> Stepped; internal Action<Vector3> Rang;
        internal bool Groovy { get { return GrooveTest || Script != null && Script.Grooves; } } internal float Window9 { get { return Level.Name == "EASY" ? .22f : .16f; } }
        /// <summary>Seconds from the nearest beat, as a player hears it: below zero, early.</summary>
        internal float FromBeat { get { if (Score == null) return 9f; double b = Score.Beat - Late9 / Score.BeatSeconds; return (float)(b - Math.Round(b)) * Score.BeatSeconds; } }
        internal bool OnBeat { get { return Groovy && Mathf.Abs(FromBeat) <= Window9 * .5f; } }
        /// <summary>0 to 1, bright on the beat, dark before the next: for everything that pulses.</summary>
        internal float Pulse9 { get { if (Score == null) return 0f; float k = (float)(Score.Beat - Math.Floor(Score.Beat)); return Mathf.Exp(-4.5f * k); } }
        /// <summary>What a blow of this body is worth right now. thrown: judged when it left the hand.</summary>
        float Beaten9(PitBody by, PitPain pain, Vector3 at)
        {
            if (by == null || !by.Owned || !Groovy) return 1f; var you = by as PitSelf; bool on = OnBeat || you != null && pain != PitPain.Shot && you.Thrown9(); if (!on) { OffBeats++; return 1f; } OnBeats++; if (you == null) return Louder9; long beat = (long)Math.Round(Score.Beat); if (beat != lastStep) { InStep = beat == lastStep + 1 || beat == lastStep + 2 ? InStep + 1 : 1; lastStep = beat; Stepped?.Invoke(InStep); if (!Quiet) { Sound.Play("beat_hit", at, .8f); PitSelf.Buzz(you.Main, .8f, .05f); } } if (!Quiet && Clock - rang9 > .09f) { rang9 = Clock; Fx.Pop(PitBit.Ring, at, .25f, 1.5f, .32f, new Color(1f, .86f, .3f)); Fx.Pop(PitBit.Star, at, .2f, .8f, .18f, new Color(1f, .4f, .8f)); Rang?.Invoke(at); } return Louder9;
        }
        float rang9;
    }

    internal sealed partial class PitSelf
    {
        float thrown9; int band9; Action<PitFx> bands; bool fell9; float fall9; int stomp9; internal int Stomps; internal Vector3 Stomped;
        internal bool Thrown9() { if (thrown9 <= 0f) return false; thrown9 = 0f; return true; }
        /// <summary>The band on the wrist, throws that leave the hand on the beat, and landings: feet that come down from the hook or from high up push everybody near off their feet, on the beat even more.</summary>
        void Groove(float dt)
        {
            bool on = Run.Groovy; if (on != (bands != null)) { if (Run.Quiet) return; if (on) Run.Fx.Extra += bands = DrawBand; else { Run.Fx.Extra -= bands; bands = null; } } if (!on) return; thrown9 -= dt; var hand = Hands[Main]; if ((hand.TriggerUp || hand.TriggerDown || hand.GripWas > .6f && hand.Grip <= .6f) && Run.OnBeat) thrown9 = 1.4f;
            bool stands = Loop.Rig.Supported, hooked = hook != null && hook.Lands != stomp9; if (hook == null) stomp9 = 0; if (!stands && !hooked) { fell9 = true; fall9 = Mathf.Max(fall9, -Velocity.y); } else if (stands) { if (hooked) stomp9 = hook.Lands; if ((hooked || fell9 && fall9 > 5f) && !Down) Stomp(); fell9 = false; fall9 = 0f; }
            int beat = Run.Score == null ? 0 : (int)Run.Score.Beat; if (beat != band9) { band9 = beat; if (Run.Alive > 0) Buzz(1 - Main, .12f, .02f); }
        }
        void Stomp() { bool on = Run.OnBeat; Stomps++; var at = Stomped = Feet + Vector3.up * .2f; Run.BlastFoes(at, on ? 2.8f : 2.1f, 40f, 6f, this); if (Run.Quiet) return; Run.Fx.Flat(PitBit.Ring, Feet, .4f, on ? 5.6f : 4.2f, .4f, on ? new Color(1f, .86f, .3f, .9f) : new Color(.8f, .75f, 1f, .6f)); if (on) Run.Sound.Play("beat_hit", at, 1f); }
        /// <summary>A small lamp on the wrist of the hand that holds the hook, like the face of a watch: it fills and turns to gold on the beat, white when you were on it.</summary>
        void DrawBand(PitFx fx)
        {
            if (Run.InStep > 0 && Run.OnBeats != seen9) { seen9 = Run.OnBeats; whiteTo9 = Run.Clock + .3f; } var hand = Hands[1 - Main]; if (!hand.Tracked || Down) return; float k = Run.Pulse9; var c = hand.At - hand.Forward * .085f; var eye = (Run.Eye - c).normalized; c += eye * .055f; var ink = Color.Lerp(new Color(.45f, .22f, .8f), Run.Clock < whiteTo9 ? Color.white : new Color(1f, .84f, .16f), k); Lamp9(fx, c, .031f, PitBit.Disc, new Color(.10f, .05f, .18f, 1f)); Lamp9(fx, c + eye * .002f, .010f + .017f * k, PitBit.Disc, ink); Lamp9(fx, c + eye * .003f, .034f + .010f * k, PitBit.Ring, ink);
        }
        void Lamp9(PitFx fx, Vector3 at, float wide, PitBit cell, Color ink) { var r = Run.Gaze * Vector3.right * wide; var u = Run.Gaze * Vector3.up * wide; fx.Quad(at - r - u, at - r + u, at + r + u, at + r - u, cell, ink); }
        int seen9; float whiteTo9;
    }
}
#endif
