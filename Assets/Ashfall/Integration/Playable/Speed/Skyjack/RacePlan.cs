#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>What the player asked to fly: a course, and whether it is a race, a time trial, one heat of a cup or a one on one.</summary>
    public sealed class RacePlan
    {
        public SkyjackCourse Course = SkyjackCourses.Soundhole;
        public bool Trial;
        public RaceCup Cup;
        /// <summary>A challenge flyer: only this member of the band races (0 TREBLE to 4 REED), or -1.</summary>
        public int Duel = -1;
        /// <summary>Set by TONIGHT, a MIXTAPE or a gig: who gets told when the race is over.</summary>
        public System.Action<SkyjackRun> Done;
        /// <summary>TONIGHT's event, or null; its twist changes one thing about this race.</summary>
        public TonightEvent Tonight;
        public bool Twisted(string id) { return Tonight != null && Tonight.TwistId == id; }
        /// <summary>Label over the start ("TONIGHT", "HEAT 2 OF 3"), or null.</summary>
        public string Heading;

        public static RacePlan Race(SkyjackCourse course) { return new RacePlan { Course = course ?? SkyjackCourses.Soundhole }; }
        public static RacePlan TimeTrial(SkyjackCourse course) { return new RacePlan { Course = course ?? SkyjackCourses.Soundhole, Trial = true }; }

        public int Laps { get { return Trial ? 1 : 3; } }
        /// <summary>The third track of each record ends with its headliner on the grid. RECORD 4 has nobody of its own: one of the three comes back, another one every day.</summary>
        public int Headliner { get { return Twisted("gatecrasher") ? Tonight.Seed % 3 : Trial || Duel >= 0 || !SkyjackCourses.Closes(Course) ? -1 : Course.Record <= 3 ? Course.Record - 1 : comeback; } }
        readonly int comeback = System.DateTime.Now.DayOfYear % 3;

        // Spec 4.4: rivals copy 85% of the pace you show on RECORD 1, 60% on RECORD 2 and 35% on RECORD 3. The rest of their
        // pace belongs to the track, so the later records are won by getting faster.
        public float Adapt { get { return Course.Record == 1 ? .85f : Course.Record == 2 ? .60f : .35f; } }
        public float Par { get { return Course.Data != null && Course.Data.par > 20f ? Course.Data.par : Course.Record == 1 ? 38f : Course.Record == 2 ? 41f : 43f; } }
        /// <summary>Rivals use pedals and grooves more cleverly on later records.</summary>
        public float Craft { get { return Course.Record == 1 ? .55f : Course.Record == 2 ? .8f : 1f; } }
    }

    /// <summary>TOUR: the three tracks of a record back to back, for points and a podium.</summary>
    public sealed class RaceCup
    {
        public static readonly int[] Points = { 10, 8, 6, 5, 4, 3, 2, 1 };
        public int Record = 1, Heat;
        public readonly Dictionary<string, int> Score = new Dictionary<string, int>();
        public bool Over { get { return Heat >= 3; } }
        public SkyjackCourse Next { get { return SkyjackCourses.Of(Record)[Mathf.Clamp(Heat, 0, SkyjackCourses.Of(Record).Length - 1)]; } }
        public void Add(string name, int place)
        {
            int had; Score.TryGetValue(name, out had);
            Score[name] = had + Points[Mathf.Clamp(place, 1, Points.Length) - 1];
        }
        public List<KeyValuePair<string, int>> Table()
        {
            var list = new List<KeyValuePair<string, int>>(Score);
            // The player wins ties, so a cup never ends on a coin toss.
            list.Sort((a, b) => b.Value != a.Value ? b.Value.CompareTo(a.Value) : (b.Key == "YOU" ? 1 : 0) - (a.Key == "YOU" ? 1 : 0));
            return list;
        }
        public int PlaceOf(string name) { var t = Table(); for (int i = 0; i < t.Count; i++) if (t[i].Key == name) return i + 1; return t.Count; }
    }
}
#endif
