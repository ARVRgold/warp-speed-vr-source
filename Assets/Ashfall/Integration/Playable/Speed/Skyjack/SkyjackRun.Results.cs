#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.UI.Zine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    // After the line: two seconds to enjoy it, then posters. AGAIN is always first, so A or a shot at the nearest poster
    // puts you back on the strip in about four seconds.
    public sealed partial class SkyjackRun
    {
        internal const float PosterDelay = 2.2f, PosterSeconds = 25;
        SpeedPosters posters; bool postersShown, leaving;
        readonly List<System.Action> choices = new List<System.Action>();
        /// <summary>What the player wants next, once Step has returned true: a plan, or null for the home wall.</summary>
        internal RacePlan Next { get; private set; }
        public bool ResultPosters => posters != null && SpeedPosters.Open;
        public int NewStars { get; private set; }

        internal void Leave(RacePlan next) { Next = next; leaving = true; }

        /// <summary>Who came in where, by name (you are not in it).</summary>
        internal void Places(List<KeyValuePair<string, int>> into) { if (racers != null) foreach (var r in racers.All) into.Add(new KeyValuePair<string, int>(r.Name, r.Place)); }

        /// <summary>Takes a results poster (also for tests): 0 is always AGAIN, or the next heat of a cup; -1 is always HOME.</summary>
        public void TakeResult(int index) { if (posters != null) posters.Take(index < 0 ? posters.Count + index : index); }

        bool ResultsStep(float dt, Vector3 eye)
        {
            if (leaving) return true;
            // Glided off the end of the world: stand on a strip and choose from there.
            if (eye.y < world.Floor + 6 || (eye - T.At(Progress)).sqrMagnitude > 90 * 90) RestOnStrip();
            if (!postersShown && finishHold > (plan.Trial ? 1.3f : PosterDelay))
            {
                postersShown = true;
                if (plan.Done != null) { var done = plan.Done; plan.Done = null; done(this); }
                else ShowPosters();
            }
            return leaving || finishHold > PosterSeconds + 12;
        }

        void RestOnStrip()
        {
            float s = Progress;
            Vector3 at = T.At(s) - T.Up(s) * 4.6f;
            padAt = at;
            world.PlacePad(at, T.At(s + 60));
            Physics.SyncTransforms();
            loop.Climbing.ResetMotion();
            loop.Rig.SetSpawn(transform.position + at + Vector3.up * .04f, transform.position + T.At(s + 60));
            loop.Calibration.NotifyRootPoseReset();
            last = Eye;
        }

        SpeedPosters.Card Paper(string title, string body, Color tape, string stamp = null, string kicker = null) =>
            new SpeedPosters.Card { Title = title, Body = body, Tape = tape, Stamp = stamp, Kicker = kicker };

        void ShowPosters()
        {
            var cards = new List<SpeedPosters.Card>();
            choices.Clear();
            var course = plan.Course;
            string title = Ordinal(Place) + "   " + Clock(Seconds);
            if (plan.Trial)
            {
                title = TrialTime(TrialSeconds);
                Add(cards, Paper("AGAIN", "Best " + TrialTime(bestTrial) + "\nTwo seconds and you are flying", ZineTheme.Gold, NewBestStamp()), () => { postersShown = false; TrialRestart(); });
                if (plan.Tonight == null) Add(cards, Paper("RACE IT", course.Title + " against the band", ZineTheme.Pink), () => Leave(RacePlan.Race(course)));
            }
            else if (plan.Cup != null)
            {
                var cup = plan.Cup;
                var table = cup.Table(); var text = new System.Text.StringBuilder();
                for (int i = 0; i < table.Count && i < 6; i++) text.Append(i + 1).Append("  ").Append(table[i].Key).Append("  ").Append(table[i].Value).Append('\n');
                if (cup.Over)
                {
                    int place = cup.PlaceOf("YOU");
                    title = place == 1 ? "YOU WON THE TOUR" : Ordinal(place) + " IN THE TOUR";
                    Add(cards, Paper("TOUR AGAIN", text.ToString(), ZineTheme.Gold, place <= 3 ? "PODIUM" : null), () => Leave(Heat(new RaceCup { Record = cup.Record })));
                }
                else
                {
                    title = "HEAT " + cup.Heat + " OF 3   " + Ordinal(Place);
                    Add(cards, Paper("NEXT HEAT", cup.Next.Title + "\n" + text, ZineTheme.Gold), () => Leave(Heat(cup)));
                }
            }
            else
            {
                var p = ProgressionRuntime.Service != null ? ProgressionRuntime.Service.Profile : null;
                int stars = p != null ? p.RaceStars(course.Id) : 0;
                Add(cards, Paper("AGAIN", "Best lap " + Clock(BestLap()) + "\n" + stars + " of 3 stars" + (stars < 3 ? "\n" + StarHint(p) : course.Platinum > 0 && BestLap() > course.Platinum ? "\nPlatinum lap: " + TrialTime(course.Platinum) : ""), ZineTheme.Gold, NewStars > 0 ? "NEW STAR" : null,
                    formStep > .006f ? "THE BAND STEPS UP" : formStep < -.006f ? "THE BAND EASES OFF" : null),
                    () => Leave(new RacePlan { Course = course, Duel = plan.Duel, Tonight = plan.Tonight, Heading = plan.Heading }));
                var next = RaceCareer.NextOpen(course);
                if (next != null && plan.Duel < 0 && plan.Tonight == null) Add(cards, Paper(next.Title, next.Tagline, ZineTheme.Pink, null, "NEXT TRACK"), () => Leave(RacePlan.Race(next)));
                if (plan.Duel < 0 && plan.Tonight == null && !(ProgressionRuntime.PicksOwed > 0 && net == null)) Add(cards, Paper("TIME TRIAL", "One lap of " + course.Title + " against your own ghost", Color.cyan), () => Leave(RacePlan.TimeTrial(course)));
            }
            if (plan.Tonight != null && TonightPoints > 0) title = "TONIGHT   " + TonightPoints.ToString("#,0", System.Globalization.CultureInfo.InvariantCulture) + " POINTS" + (TonightPoints >= SpeedTonight.Best ? "   YOUR BEST" : "");
            if (ProgressionRuntime.PicksOwed > 0 && net == null) Add(cards, new SpeedPosters.Card { Title = "PICK ONE OF THREE", Body = "A new card for your kit", Tape = ZineTheme.Pink, Kicker = "LEVEL " + ProgressionRuntime.Service.Level }, DealPick);
            Add(cards, Paper("HOME", "Back to the wall", Color.white), () => Leave(null));
            posters = SpeedPosters.Show(loop.Rig, loop.Gameplay, cards, i => { if (i >= 0 && i < choices.Count) choices[i](); }, title, PosterSeconds, cards.Count - 1, "sticker_slap", "again");
        }

        /// <summary>This heat is in the book (a tour or a mixtape): the next one follows, it is not flown again.</summary>
        internal bool NoSecondTake => Complete && (plan.Cup != null || SpeedMixtape.Active != null);

        /// <summary>The line on the pause page.</summary>
        internal string PauseLine => plan.Course.Title + (plan.Trial ? " · TIME TRIAL" : Complete ? dnf ? " · DID NOT FINISH" : " · FINISHED " + Ordinal(Place) : " · LAP " + Lap + " OF " + Laps + " · " + Ordinal(Place));

        // Your pick without leaving the race: three cards drop in, you shoot one, the results come back.
        void DealPick()
        {
            var deal = ProgressionRuntime.Deal(); var cards = new List<SpeedPosters.Card>();
            foreach (var c in deal)
            {
                Rect uv; bool icon; var art = UI.WarpArt.Of(c.Id, out uv, out icon);
                cards.Add(new SpeedPosters.Card { Title = c.Name, Body = c.Line, Kicker = (c.Pick ?? "").ToUpperInvariant(), Tape = ZineTheme.Pink, Art = art, Uv = uv, Cutout = icon, Stamp = ProgressionRuntime.Service.Pinned == c.Id ? "PINNED" : null });
            }
            if (cards.Count == 0) { postersShown = false; return; }
            posters = SpeedPosters.Show(loop.Rig, loop.Gameplay, cards, i =>
            {
                if (i >= 0 && i < deal.Count) { loop.UI?.TryAtHome(ProgressionRuntime.Take(deal[i].Id)); Band?.Say(deal[i].Name, Color.yellow, "Yours. It is in your gear."); }
                postersShown = false;
            }, "PICK ONE. TWO GO BACK.", 0, 0, "pick_slap", "pick_take");
        }
        void Add(List<SpeedPosters.Card> cards, SpeedPosters.Card card, System.Action pick) { cards.Add(card); choices.Add(pick); }

        string NewBestStamp() => Mathf.Abs(TrialSeconds - bestTrial) < .001f ? "NEW BEST" : Medal(plan.Course, TrialSeconds).Length > 0 ? Medal(plan.Course, TrialSeconds) : null;
        float BestLap() { float best = float.MaxValue; foreach (float t in LapTimes) best = Mathf.Min(best, t); return best < 1e6f ? best : 0; }

        // The easiest star still open on this track.
        string StarHint(ProgressionProfile p)
        {
            int bits = p != null ? p.RaceStarBits(plan.Course.Id) : 0;
            if ((bits & ProgressionProfile.StarPodium) == 0) return "Finish in the top 3";
            if ((bits & ProgressionProfile.StarWin) == 0) return "Win the race";
            return "Gold: finish in " + Clock(plan.Course.RaceGold);
        }

        internal static RacePlan Heat(RaceCup cup) => new RacePlan { Course = cup.Next, Cup = cup, Heading = "TOUR   HEAT " + (cup.Heat + 1) + " OF 3" };
    }
}
#endif
