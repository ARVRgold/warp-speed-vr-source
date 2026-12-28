using System;
using System.Globalization;
using System.Text;

namespace Ashfall.Integration.Playable.Diagnostics
{
    /// <summary>
    /// What the coarser edge of the view (foveation) really costs and brings while somebody plays: one line for every time it changes, with the
    /// second and a half before and after, and one line for every place. It adds numbers up and builds text only when a place or a step ends;
    /// a frame makes no garbage. No Unity in here: the offline tests drive it. FrameLog.cs feeds it on the headset and keeps the lines there.
    /// </summary>
    public sealed class FrameRecord
    {
        public const float Span = 1.5f, Hitch = .12f; const int Ring = 512, Bins = 480; const float BinMs = .25f; const float LeastSeconds = 3f;
        public Action<string> Line; public float Clock { get; private set; }

        // the last second and a half
        readonly float[] ringMs = new float[Ring], ringGpu = new float[Ring]; readonly bool[] ringLate = new bool[Ring]; int head, held;
        // a change that is being looked at
        bool looking; int from, to; float beforeGpu, beforeLate, afterTime, afterGpu; int afterFrames, afterLate, afterTimed;
        // this place
        string place = "", room = ""; int frames, late, timed, stalls, step; double time, gpu; readonly double[] on = new double[FrameGuard.Steps + 1]; readonly int[] bins = new int[Bins]; readonly double[] sums = new double[Bins];
        // the whole session
        double allTime, allOn, allSteps, saved; int pairs;

        public int Step { get { return step; } } public string Place { get { return place; } } public string Room { get { return room; } }
        /// <summary>Seconds that counted, all places together.</summary>
        public double Seconds { get { return allTime; } }
        /// <summary>How much of the time the edge was coarser, 0 to 1.</summary>
        public double On { get { return allTime > 0 ? allOn / allTime : 0; } }
        public int Pairs { get { return pairs; } }
        /// <summary>Milliseconds of drawing one step takes off a frame: the mean over all changes that had a clean before and after, up and down.</summary>
        public double SavedPerStep { get { return pairs > 0 ? saved / pairs : 0; } }
        /// <summary>... times the steps it stood at while it was on.</summary>
        public double Saved { get { return allOn > 0 ? SavedPerStep * allSteps / allOn : 0; } }

        /// <summary>Another place: what there was is written down.</summary>
        public void Enter(string newPlace, string newRoom)
        {
            if (string.Equals(place, newPlace, StringComparison.Ordinal) && string.Equals(room, newRoom, StringComparison.Ordinal)) return; Leave(); place = newPlace ?? ""; room = newRoom ?? "";
        }

        /// <summary>One frame: how long it took, how often the display wants one, how long the drawing took (0: unknown), and the step the edge stands at while it is drawn.</summary>
        public void Frame(float seconds, float hertz, float gpuMs, int newStep)
        {
            if (!(seconds > 0f) || !(hertz > 1f)) return; Clock += seconds; newStep = Math.Max(0, Math.Min(FrameGuard.Steps, newStep)); if (!(gpuMs > 0f) || gpuMs > 200f) gpuMs = 0f;
            if (newStep != step) { Look(false); from = step; to = newStep; step = newStep; Before(); looking = true; afterTime = afterGpu = 0f; afterFrames = afterLate = afterTimed = 0; }
            if (seconds > Hitch) { stalls++; held = 0; looking = false; return; } // loading, or the headset was put down: nothing a view could help
            bool isLate = seconds * hertz > 1.5f; float ms = seconds * 1000f;
            ringMs[head] = ms; ringGpu[head] = gpuMs; ringLate[head] = isLate; head = (head + 1) % Ring; if (held < Ring) held++;
            frames++; time += seconds; allTime += seconds; on[step] += seconds; if (step > 0) { allOn += seconds; allSteps += seconds * step; } if (isLate) late++; if (gpuMs > 0f) { gpu += gpuMs; timed++; } int bin = Math.Min(Bins - 1, (int)(ms / BinMs)); bins[bin]++; sums[bin] += ms;
            if (!looking) return; afterTime += seconds; afterFrames++; if (isLate) afterLate++; if (gpuMs > 0f) { afterGpu += gpuMs; afterTimed++; } if (afterTime >= Span) Look(true);
        }

        void Before()
        {
            float back = 0f, sum = 0f; int n = 0, bad = 0, clocked = 0; for (int i = 1; i <= held && back < Span * 1000f; i++) { int k = (head - i + Ring) % Ring; back += ringMs[k]; n++; if (ringLate[k]) bad++; if (ringGpu[k] > 0f) { sum += ringGpu[k]; clocked++; } }
            beforeGpu = clocked > 0 ? sum / clocked : 0f; beforeLate = n > 0 ? bad / (float)n : 0f; if (back < Span * 500f) beforeGpu = 0f; // too short to say anything
        }
        /// <summary>The second and a half after a change is over (or cut short by the next one).</summary>
        void Look(bool whole)
        {
            if (!looking) return; looking = false; if (!whole && afterTime < Span * .6f) return; float after = afterTimed > 0 ? afterGpu / afterTimed : 0f;
            if (beforeGpu > 0f && after > 0f) { saved += (beforeGpu - after) / (to - from); pairs++; }
            var s = Begin("step"); Add(s, "from", from); Add(s, "to", to); Add(s, "gpu_before", beforeGpu, "0.00"); Add(s, "gpu_after", after, "0.00"); Add(s, "late_before", beforeLate * 100f, "0.0"); Add(s, "late_after", afterFrames > 0 ? 100f * afterLate / afterFrames : 0f, "0.0"); End(s);
        }

        /// <summary>Frames per second over the slowest hundredth of the frames.</summary>
        double Low() { int want = Math.Max(1, frames / 100), left = want; double sum = 0; for (int i = Bins - 1; i >= 0 && left > 0; i--) { if (bins[i] == 0) continue; int take = Math.Min(left, bins[i]); sum += sums[i] / bins[i] * take; left -= take; } return sum > 0 ? 1000.0 * (want - left) / sum : 0; }

        /// <summary>Writes down what this place was like. Playing on in the same place begins a new line.</summary>
        public void Leave()
        {
            Look(false); if (time >= LeastSeconds)
            {
                var s = Begin("place"); Add(s, "seconds", time, "0.0"); Add(s, "frames", frames); Add(s, "fps", frames / time, "0.0"); Add(s, "late", 100.0 * late / frames, "0.00"); Add(s, "low", Low(), "0.0"); Add(s, "gpu", timed > 0 ? gpu / timed : 0, "0.00"); Add(s, "stalls", stalls);
                for (int i = 0; i < on.Length; i++) Add(s, "step" + i, 100.0 * on[i] / time, "0.0"); End(s);
            }
            frames = late = timed = stalls = 0; time = gpu = 0; Array.Clear(on, 0, on.Length); Array.Clear(bins, 0, Bins); Array.Clear(sums, 0, Bins); held = 0;
        }

        /// <summary>One line for the whole session so far.</summary>
        public void Total(string mode)
        {
            var s = Begin("session"); Text(s, "mode", mode); Add(s, "seconds", allTime, "0"); Add(s, "on", On * 100.0, "0.0"); Add(s, "saved", Saved, "0.00"); Add(s, "changes", pairs); End(s);
        }

        StringBuilder Begin(string what) { var s = new StringBuilder(240); s.Append("{\"what\":\"").Append(what).Append('"'); Add(s, "at", Clock, "0.0"); Text(s, "place", place); if (room.Length > 0) Text(s, "room", room); return s; }
        static void Text(StringBuilder s, string key, string value) { s.Append(",\"").Append(key).Append("\":\""); foreach (char c in value ?? "") if (c >= ' ' && c != '"' && c != '\\') s.Append(c); s.Append('"'); }
        static void Add(StringBuilder s, string key, double value, string form = "0") { s.Append(",\"").Append(key).Append("\":").Append(value.ToString(form, CultureInfo.InvariantCulture)); }
        void End(StringBuilder s) { if (Line != null) Line(s.Append('}').ToString()); }

        /// <summary>What the setting says about the session before this one; null when there is nothing to say yet.</summary>
        public static string Words(double seconds, double on, double saved, int changes, string mode)
        {
            if (!(seconds >= 60)) return null; string share = on > 0 && on < .005 ? "UNDER 1 %" : (on * 100.0).ToString("0", CultureInfo.InvariantCulture) + " %";
            if (mode == "off") return "LAST SESSION: OFF ALL THE TIME."; if (on <= 0) return "LAST SESSION: NOT NEEDED ONCE.";
            string head = "LAST SESSION: ON " + share + " OF THE TIME"; if (changes < 1) return head + "."; return saved >= .05 ? head + ", " + saved.ToString("0.0", CultureInfo.InvariantCulture) + " MS A FRAME SAVED." : head + ", BUT IT SAVED NOTHING.";
        }
    }
}
