using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text.RegularExpressions;
using Ashfall.Integration.Playable.Diagnostics;

/// <summary>The record of what the coarser edge of the view costs and brings: averages, late frames, the slowest hundredth, before and after a change.</summary>
static class FrameRecordTests
{
    const float Hz = 72f, One = 1f / Hz;
    static double Num(string line, string key) { var m = Regex.Match(line, "\"" + key + "\":(-?[0-9.]+)"); return m.Success ? double.Parse(m.Groups[1].Value, CultureInfo.InvariantCulture) : double.NaN; }
    static bool Near(double a, double b, double by) { return Math.Abs(a - b) <= by; }

    public static void Run(Action<bool, string> check)
    {
        var lines = new List<string>(); var r = new FrameRecord { Line = lines.Add };
        r.Enter("pit:dead-air", "13"); for (int i = 0; i < 7200; i++) r.Frame(i % 50 == 0 ? One * 2f : One, Hz, 10f, 0); r.Leave(); // a hundred seconds, every fiftieth frame late
        check(lines.Count == 1 && lines[0].Contains("\"what\":\"place\"") && lines[0].Contains("\"place\":\"pit:dead-air\"") && lines[0].Contains("\"room\":\"13\""), "record: one line for a room");
        check(Num(lines[0], "frames") == 7200 && Near(Num(lines[0], "seconds"), 102, .1), "record: frames and seconds");
        check(Near(Num(lines[0], "fps"), 7200 / 102.0, .1) && Near(Num(lines[0], "late"), 2, .001), "record: average and late share, got " + Num(lines[0], "fps") + ", " + Num(lines[0], "late"));
        check(Near(Num(lines[0], "low"), 36, .2) && Near(Num(lines[0], "gpu"), 10, .001) && Num(lines[0], "step0") == 100, "record: the slowest hundredth, got " + Num(lines[0], "low"));

        // a change that takes 1.6 ms off
        lines.Clear(); r = new FrameRecord { Line = lines.Add }; r.Enter("map:forge", ""); for (int i = 0; i < 400; i++) r.Frame(i % 4 == 0 ? One * 2f : One, Hz, 13.6f, 0); for (int i = 0; i < 400; i++) r.Frame(One, Hz, 12f, 1);
        check(lines.Count == 1 && Num(lines[0], "from") == 0 && Num(lines[0], "to") == 1, "record: one line for a change");
        check(Near(Num(lines[0], "gpu_before"), 13.6, .01) && Near(Num(lines[0], "gpu_after"), 12, .01) && Near(Num(lines[0], "late_before"), 25, 1.5) && Num(lines[0], "late_after") == 0, "record: before and after a change: " + lines[0]);
        check(r.Pairs == 1 && Near(r.SavedPerStep, 1.6, .01) && Near(r.Saved, 1.6, .01), "record: what it saved, got " + r.Saved);
        // back again: the same 1.6 ms the other way round
        for (int i = 0; i < 400; i++) r.Frame(One, Hz, 13.6f, 0); check(r.Pairs == 2 && Near(r.SavedPerStep, 1.6, .02), "record: a change back counts the same way, got " + r.SavedPerStep);
        check(Near(r.On, 400.0 / (400 * 1.25 + 800), .01), "record: share of the time it was on, got " + r.On);
        r.Total("auto"); string total = lines[lines.Count - 1]; check(total.Contains("\"mode\":\"auto\"") && Num(total, "changes") == 2 && Near(Num(total, "saved"), 1.6, .02), "record: the session line");

        // two steps at once count per step, but the words say what a frame gained
        r = new FrameRecord(); r.Enter("x", ""); for (int i = 0; i < 200; i++) r.Frame(One, Hz, 14f, 0); for (int i = 0; i < 200; i++) r.Frame(One, Hz, 11f, 3); check(Near(r.SavedPerStep, 1, .01) && Near(r.Saved, 3, .03), "record: three steps at once, got " + r.SavedPerStep + " and " + r.Saved);
        // the next change comes right after the window
        lines.Clear(); r = new FrameRecord { Line = lines.Add }; r.Enter("x", ""); for (int i = 0; i < 200; i++) r.Frame(One, Hz, 14f, 0); for (int i = 0; i < 107; i++) r.Frame(One, Hz, 13f, 1); for (int i = 0; i < 200; i++) r.Frame(One, Hz, 12f, 2); check(lines.Count == 2 && Num(lines[1], "from") == 1 && Num(lines[1], "gpu_after") == 12, "record: two changes in a row are two lines, got " + lines.Count);
        // no clock for the drawing: still lines, no savings made up
        r = new FrameRecord(); r.Enter("x", ""); for (int i = 0; i < 200; i++) r.Frame(One, Hz, 0f, 0); for (int i = 0; i < 200; i++) r.Frame(One, Hz, 0f, 1); check(r.Pairs == 0 && r.Saved == 0, "record: without a clock nothing is claimed");
        // loading is not play
        lines.Clear(); r = new FrameRecord { Line = lines.Add }; r.Enter("a", ""); for (int i = 0; i < 300; i++) r.Frame(One, Hz, 9f, 0); r.Frame(4f, Hz, 9f, 0); for (int i = 0; i < 300; i++) r.Frame(One, Hz, 9f, 0); r.Enter("b", ""); check(lines.Count == 1 && Num(lines[0], "stalls") == 1 && Num(lines[0], "late") == 0 && Near(Num(lines[0], "fps"), 72, .1), "record: a loading pause is counted apart");
        for (int i = 0; i < 100; i++) r.Frame(One, Hz, 9f, 0); r.Enter("c", ""); check(lines.Count == 1, "record: a glimpse of a place is not worth a line");
        r.Enter("quo\"te\\", "\n"); for (int i = 0; i < 300; i++) r.Frame(One, Hz, 9f, 0); r.Leave(); check(lines.Count == 2 && lines[1].Contains("\"place\":\"quote\""), "record: names cannot break a line");

        // a frame makes no garbage
        r = new FrameRecord(); r.Enter("x", ""); for (int i = 0; i < 1000; i++) r.Frame(One, Hz, 9f, i / 200 % 2); long had = GC.GetAllocatedBytesForCurrentThread(); for (int i = 0; i < 100000; i++) r.Frame(One, Hz, 9f, 1); check(GC.GetAllocatedBytesForCurrentThread() - had < 2000, "record: no garbage while playing, got " + (GC.GetAllocatedBytesForCurrentThread() - had));

        check(FrameRecord.Words(40, .5, 1, 2, "auto") == null, "record: a minute at least before it says anything");
        check(FrameRecord.Words(4000, .04, 1.62, 5, "auto") == "LAST SESSION: ON 4 % OF THE TIME, 1.6 MS A FRAME SAVED.", "record: words, got " + FrameRecord.Words(4000, .04, 1.62, 5, "auto"));
        check(FrameRecord.Words(4000, 0, 0, 0, "auto") == "LAST SESSION: NOT NEEDED ONCE." && FrameRecord.Words(4000, .2, -.3, 4, "auto").EndsWith("BUT IT SAVED NOTHING.") && FrameRecord.Words(4000, 1, 0, 0, "on") == "LAST SESSION: ON 100 % OF THE TIME." && FrameRecord.Words(4000, .001, .5, 1, "auto").Contains("UNDER 1 %"), "record: words for the other cases");
    }
}
