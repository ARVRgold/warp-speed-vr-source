using System;
using Ashfall.Integration.Playable.Diagnostics;

/// <summary>The headset's frame guard: sharp while frames are on time, coarser edges while they are late, never a flicker between the two.</summary>
static class FrameGuardTests
{
    const float Hz = 72f;

    // Plays seconds of frames; load says how much of a frame's budget each step of the guard leaves (1 = just fits). Returns how often the level changed.
    static int Play(FrameGuard g, float seconds, Func<int, float> load, Random dice)
    {
        int changes = 0; float t = 0f;
        while (t < seconds)
        {
            float need = load(g.Step) * (1f + ((float)dice.NextDouble() - .5f) * .06f), dt = Math.Max(1f, (float)Math.Ceiling(need)) / Hz;
            if (g.Tick(dt, Hz)) changes++; t += dt;
        }
        return changes;
    }

    public static void Run(Action<bool, string> check)
    {
        var dice = new Random(5);
        var g = new FrameGuard(); check(Play(g, 600, s => .9f, dice) == 0 && g.Step == 0, "guard: ten smooth minutes change nothing");
        g = new FrameGuard(); for (int i = 0; i < 5000; i++) check(!g.Tick(i % 40 == 0 ? 2f / Hz : 1f / Hz, Hz), "guard: a late frame now and then changes nothing");
        g = new FrameGuard(); for (int i = 0; i < 100; i++) g.Tick(.5f, Hz); check(g.Step == 0, "guard: loading is not a heavy view");
        g = new FrameGuard(); Play(g, 6, s => 1.2f - .1f * s, dice); check(g.Step == 3, "guard: a heavy view reaches the last step within six seconds, got " + g.Step);
        g = new FrameGuard(); Play(g, 12, s => s == 0 ? 1.15f : .9f, dice); check(g.Step == 1, "guard: it stops at the first step that is enough, got " + g.Step);
        int flips = Play(g, 1200, s => s == 0 ? 1.15f : .9f, dice); check(flips <= 14, "guard: a view that stays heavy is tried again less and less often, changed " + flips + " times in 20 minutes");
        Play(g, 700, s => .8f, dice); check(g.Step == 0, "guard: a light view gets its sharp edge back");
        g = new FrameGuard(); Play(g, 20, s => 1.5f, dice); check(g.Step == 0 && g.Highest == 3, "guard: when coarse edges do not help it gives them back, step " + g.Step);
        Play(g, 60, s => 1.5f, dice); check(g.Step == 0, "guard: and leaves them alone for a while");
        check(!g.Restart() && g.Highest == 0, "guard: restart"); check(!g.Tick(float.NaN, Hz) && !g.Tick(.01f, 0f) && !g.Tick(-1f, Hz), "guard: bad numbers do nothing");
    }
}
