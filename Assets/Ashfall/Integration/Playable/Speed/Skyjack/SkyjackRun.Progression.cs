#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Progression;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>Warp Speed 0.3.0: a race is a progression event (place, rings, gold, rival hits, popped sour notes, clean laps),
    /// and it is booked in the career: stars and times per track, the score against each of the band, cup points.</summary>
    public sealed partial class SkyjackRun
    {
        int cleanLaps, lapHazardMark, newMedals; bool tonightFirst;
        public double TonightPoints { get; private set; }
        bool progressionAwarded;

        /// <summary>Called as each lap closes: a lap with no hazard hit is clean.</summary>
        void CountCleanLap()
        {
            if (HazardHits == lapHazardMark) cleanLaps++;
            lapHazardMark = HazardHits;
        }

        /// <summary>Awards the race once; returns the band line's XP part ("   /   +851 XP   LEVEL 5").</summary>
        string AwardProgression(bool timeout)
        {
            if (progressionAwarded) return "";
            progressionAwarded = true;
            try
            {
                int humans = 0;
                for (int k = 0; k < remoteCount; k++) if (remotes[k].Seen && !remotes[k].Gone) humans++;
                var e = new ProgressionEvent
                {
                    Kind = plan.Trial ? ProgressionEvent.Trial : ProgressionEvent.Race, Mode = plan.Trial ? "trial" : "encore", Place = plan.Course.Place,
                    Seconds = Seconds, ActiveSeconds = Seconds, Finished = !timeout, RaceComplete = !timeout && !plan.Trial, RaceSeconds = timeout || plan.Trial ? 0 : Seconds,
                    Placement = plan.Trial ? 0 : Place, Rings = Passed, GoldRings = Gold, RivalHits = RivalHits, SourNotes = Parries, CleanLaps = cleanLaps, Laps = LapTimes.Count,
                    Online = net != null, OtherHumans = humans, Opponents = RivalCount + humans, EndedLocal = DateTime.Now,
                    NewStars = NewStars, NewMedals = newMedals, TonightFirst = tonightFirst,
                };
                FlightLog.Fill(e); FlightLog.Begin();
                e.Sum("groove_m", RivalGrooveMetres); RivalGrooveMetres = 0;
                if (e.RaceComplete && HazardHits == 0) e.Sum("clean_races", 1);
                if (plan.Trial && !timeout) { var f = SpeedTapes.FriendBest(plan.Course.Id); if (f != null && LapTimes.Count > 0 && f.seconds > LapTimes[LapTimes.Count - 1] && f.seconds - LapTimes[LapTimes.Count - 1] < .5f) e.Sum("photo_finishes", 1); }
                int golds = GoldRecords(); if (golds > 0) e.Max("gold_records", golds);
                var a = ProgressionRuntime.Award(e);
                if (a != null) return "   /   +" + a.Total + " XP" + (a.LeveledUp ? "   LEVEL " + a.LevelAfter : "") + (a.Opened.Count > 0 ? "   " + a.Opened.Count + " NEW" : "");
            }
            catch (Exception ex) { Debug.LogException(ex); }
            return "";
        }

        /// <summary>Records whose three gold times are all yours.</summary>
        static int GoldRecords()
        {
            var p = ProgressionRuntime.Service != null ? ProgressionRuntime.Service.Profile : null; int n = 0;
            if (p != null) for (int r = 1; r <= SkyjackCourses.Records.Length; r++)
            {
                bool all = SkyjackCourses.Complete(r);
                foreach (var c in SkyjackCourses.Of(r)) if ((p.RaceStarBits(c.Id) & ProgressionProfile.StarGold) == 0) all = false;
                if (all) n++;
            }
            return n;
        }

        float endLead, formStep;
        /// <summary>The band remembers how this one went (RaceForm). Twisted races and rooms do not count.</summary>
        void LearnForm(bool timeout)
        {
            float best = float.MinValue; foreach (var r in racers.All) best = Mathf.Max(best, r.Finish >= 0 ? Laps * T.Length + (Seconds - r.Finish) * 55 : r.Progress);
            endLead = best > float.MinValue ? Laps * T.Length - best : 0;
            if (net == null && !timeout && !plan.Trial && plan.Tonight == null && racers.All.Count > 0) formStep = RaceForm.Book(Place, endLead);
        }

        /// <summary>You left before the end: what you flew still counts.</summary>
        void AbandonProgression()
        {
            if (progressionAwarded || Complete || plan.Trial || Seconds < 20 || Passed < 5) return;
            AwardProgression(true);
        }

        static string Score(ProgressionProfile p, string rival) { return p.RivalYou(rival) + " : " + p.RivalThem(rival); }

        static readonly string[] HeadlinerIds = { "conductor", "feedback", "encore" };

        /// <summary>Books the race in the career. Returns the line about it ("   /   NEW STAR").</summary>
        string BookResult(bool timeout, float bestLap)
        {
            var p = ProgressionRuntime.Service != null ? ProgressionRuntime.Service.Profile : null;
            if (p == null || timeout) return "";
            string line = "";
            if (plan.Tonight != null)
            {
                // The twist changes the race, so tonight keeps its own score and leaves stars and the band's scores alone.
                float gold = plan.Course.RaceGold > 0 ? plan.Course.RaceGold : plan.Par * 9f;
                TonightPoints = SpeedTonight.TimeScore(Seconds, gold);
                // In a room the host names the evening; it is booked when it is this headset's evening too.
                tonightFirst = (net == null || plan.Tonight.Day == SpeedTonight.Now.Day) && SpeedTonight.Book(TonightPoints);
                return "   /   " + TonightPoints.ToString("#,0", System.Globalization.CultureInfo.InvariantCulture) + " POINTS";
            }
            if (plan.Duel < 0)
            {
                int bits = p.BookRace(plan.Course.Id, Place, Seconds, bestLap < 1e6f ? bestLap : 0, plan.Course.RaceGold, net == null);
                for (int b = bits; b != 0; b &= b - 1) NewStars++;
                if (NewStars > 0)
                {
                    line += "   /   " + (NewStars == 1 ? "NEW STAR" : NewStars + " NEW STARS");
                    SpeedModifierBus.RaiseSfx("star", Vector3.zero, .9f);
                }
            }
            if (net == null && plan.Headliner >= 0)
            {
                // Ahead of the headliner at the line, whatever your place: their craft is yours.
                var star = racers.All[racers.All.Count - 1]; string who = HeadlinerIds[plan.Headliner];
                if (star.Finish < 0 || star.Finish > Seconds)
                {
                    if (!p.Beaten(who)) { line += "   /   " + star.Name + " IS BEATEN"; firstBeat = true; }
                    p.Beat(who);
                }
            }
            if (net == null)
                foreach (var r in racers.All)
                {
                    bool beat = r.Finish < 0 || r.Finish > Seconds;
                    if (plan.Duel >= 0)
                    {
                        p.BookChallenge(r.Name, beat);
                        line += beat ? "   /   " + r.Name + "'S STICKER IS YOURS" : "   /   " + r.Name + " KEEPS IT";
                    }
                    else if (p.BookRival(r.Name, beat)) line += "   /   " + r.Name + " WANTS YOU ALONE";
                }
            if (plan.Cup != null)
            {
                plan.Cup.Add("YOU", Place);
                foreach (var r in racers.All) plan.Cup.Add(r.Name, r.Place);
                plan.Cup.Heat++;
                if (plan.Cup.Over) p.BookCup("record" + plan.Cup.Record, plan.Cup.PlaceOf("YOU"));
            }
            ProgressionRuntime.Save();
            return line;
        }

        /// <summary>Somebody in the band has something to say about last time.</summary>
        void Greeting()
        {
            PreloadVoices();
            if (net != null || Band == null || racers.All.Count == 0) return;
            var p = ProgressionRuntime.Service != null ? ProgressionRuntime.Service.Profile : null;
            var r = racers.All[UnityEngine.Random.Range(0, racers.All.Count)];
            if (plan.Headliner >= 0) r = racers.All[racers.All.Count - 1];
            int you = p != null ? p.RivalYou(r.Name) : 0, them = p != null ? p.RivalThem(r.Name) : 0;
            string line = plan.Duel >= 0 ? "Just you and me. Keep up." : plan.Headliner >= 0 && you + them == 0 ? "This is my stage. You are the opening act."
                : you + them == 0 ? "New pilot? Welcome to the back of the pack." : you == them ? "You " + you + ", me " + them + ". Today we settle it."
                : you > them ? "You " + you + ", me " + them + ". That ends tonight." : "You " + you + ", me " + them + ". Shall I wait for you?";
            string who = r.Name.ToLowerInvariant();
            string spoken = plan.Headliner >= 0 ? SpeedVoice.Say(who + "_intro") : plan.Duel >= 0 ? SpeedVoice.Say(who + "_challenge") : you + them > 0 ? SpeedVoice.Say(who + "_grudge") : null;
            // The card always says what you hear; the score between you moves up next to the name.
            if (spoken != null) Band.Say(you + them > 0 ? r.Name + "   YOU " + you + " : " + them : r.Name, r.Ink, spoken); else Band.Say(r.Name, r.Ink, line);
        }
    }
}
#endif
