#if UNITY_6000_0_OR_NEWER
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Racer = Ashfall.Integration.Playable.Speed.SkyjackRacers.Racer;
using Cue = Ashfall.Integration.Playable.Speed.SkyjackRacers.Cue;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Who really talks in a race (0.3.0): a headliner has a line for most of what happens between you; the band only opens its mouth
    /// when there is history (a grudge, a challenge, the finish). Everything else stays written on the radio card. What is spoken is
    /// what the card says.
    /// </summary>
    public sealed partial class SkyjackRun
    {
        const float VoiceGap = 14f, AnyVoiceGap = 5f;
        readonly Dictionary<Racer, float> voicedAt = new Dictionary<Racer, float>();
        float anyVoiceAt = -99;
        bool firstBeat;

        static bool IsHeadliner(string voice) { return voice == "conductor" || voice == "feedback" || voice == "encore"; }
        static bool IsBand(string voice) { return voice == "treble" || voice == "bass" || voice == "alto" || voice == "tenor" || voice == "reed"; }

        /// <summary>The recorded line for this moment, or null when this racer has none for it.</summary>
        static string VoiceKey(Racer r, Cue cue)
        {
            string who = r.Name.ToLowerInvariant();
            if (IsHeadliner(who))
                switch (cue)
                {
                    case Cue.Overtook: case Cue.Slingshot: return who + "_overtake";
                    case Cue.Passed: return who + "_passed";
                    case Cue.HitYou: case Cue.MineHitYou: case Cue.WarpedYou: return who + "_hit_you";
                    case Cue.HitByYou: return who + "_hit_by_you";
                    case Cue.Warped: case Cue.Tempo: return who + "_warp";
                    default: return null;
                }
            if (!IsBand(who) || r.Grudge <= 0) return null;
            switch (cue)
            {
                case Cue.Overtook: case Cue.HitYou: case Cue.MineHitYou: case Cue.WarpedYou: return who + "_revenge";
                case Cue.HitByYou: return who + "_grudge";
                default: return null;
            }
        }

        /// <summary>Speaks the moment when it has a voice and the racer has been quiet long enough; returns the words, or null.</summary>
        string Voiced(Racer r, Cue cue)
        {
            string key = VoiceKey(r, cue);
            if (key == null || Seconds - anyVoiceAt < AnyVoiceGap) return null;
            if (voicedAt.TryGetValue(r, out float last) && Seconds - last < VoiceGap) return null;
            string words = SpeedVoice.Say(key);
            if (words != null) { voicedAt[r] = Seconds; anyVoiceAt = Seconds; }
            return words;
        }

        /// <summary>Loads what this field can say while the countdown runs.</summary>
        void PreloadVoices()
        {
            foreach (var r in racers.All)
            {
                string who = r.Name.ToLowerInvariant();
                if (IsHeadliner(who)) SpeedVoice.Preload(who + "_intro", who + "_overtake", who + "_passed", who + "_hit_you", who + "_hit_by_you", who + "_warp", who + "_win", who + "_lose", who + "_unlock");
                else if (IsBand(who)) SpeedVoice.Preload(who + "_grudge", who + "_revenge", who + "_respect", plan.Duel >= 0 ? who + "_challenge" : null);
            }
            if (Laps > 1) SpeedVoice.Preload("mc_final_lap");
        }

        /// <summary>The last word after the flag, once the fanfare has had its moment.</summary>
        void LastWord(bool timeout)
        {
            if (net != null || plan.Trial || racers.All.Count == 0) return;
            Racer speaker = null; string line = null;
            if (plan.Headliner >= 0)
            {
                speaker = racers.All[racers.All.Count - 1];
                bool beaten = !timeout && (speaker.Finish < 0 || speaker.Finish > Seconds);
                line = beaten ? (firstBeat ? "_unlock" : "_lose") : "_win";
            }
            else if (plan.Duel >= 0) { speaker = racers.All[0]; line = !timeout && (speaker.Finish < 0 || speaker.Finish > Seconds) ? "_respect" : "_revenge"; }
            else
            {
                // Whoever finished next to you: the one you just beat, or the one who just beat you.
                foreach (var r in racers.All) if (r.Place == Place + 1 && !timeout) { speaker = r; line = "_respect"; }
                foreach (var r in racers.All) if (r.Place == Place - 1 && (speaker == null || r.Grudge > 0)) { speaker = r; line = "_revenge"; }
            }
            if (speaker == null) return;
            string who = speaker.Name.ToLowerInvariant();
            if (IsHeadliner(who) || IsBand(who)) StartCoroutine(SayAfter(3.2f, speaker, who + line));
        }

        IEnumerator SayAfter(float seconds, Racer r, string key)
        {
            yield return new WaitForSeconds(seconds);
            string words = SpeedVoice.Say(key);
            if (words != null && Band != null) Band.Say(r.Name, r.Ink, words);
        }
    }
}
#endif
