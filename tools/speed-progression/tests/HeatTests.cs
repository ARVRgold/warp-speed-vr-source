using System;
using Ashfall.Integration.Playable.Speed;

/// <summary>HEAT and WARP rules (spec section 3). Run with the progression tests.</summary>
static class HeatTests
{
    static void Close(Action<bool, string> check, float want, float got, string what) { check(Math.Abs(want - got) < .02f, what + " (want " + want + ", got " + got + ")"); }

    public static void Run(Action<bool, string> check)
    {
        var m = new HeatMeter();
        m.Add(HeatEvent.Ring); m.Add(HeatEvent.GoldRing); Close(check, 12, m.Value, "heat: ring 2 and gold ring 10");
        m.Damage(100); Close(check, 30, m.Value, "heat: 100 damage is 18"); check(m.Step == 1, "heat: 25 points is step 1");
        for (int i = 0; i < 29; i++) m.Tick(.1f, 0); Close(check, 30, m.Value, "heat: nothing drains for 3 s");
        for (int i = 0; i < 12; i++) m.Tick(.1f, 0); check(m.Value < 28.6f && m.Value > 27f, "heat: then 2 a second standing still, got " + m.Value);
        float before = m.Value; for (int i = 0; i < 10; i++) m.Tick(.1f, 40); Close(check, before - 1, m.Value, "heat: 1 a second at speed");
        before = m.Value; m.Hit(); Close(check, before - 10, m.Value, "heat: a race hit costs 10");
        check(!m.TryWarp(), "heat: no WARP below full");
        m.Set(100); for (int i = 0; i < 600; i++) m.Tick(.1f, 0); Close(check, 100, m.Value, "heat: a full meter waits for you");
        check(m.TryWarp() && m.Warping && m.Step == 4, "heat: full meter warps"); check(!m.TryWarp(true), "heat: no WARP inside a WARP");
        check(m.Add(50) == 0f, "heat: nothing earned while warping"); m.Hit(); m.Damage(100);
        int ticks = 0; while (!m.Tick(.1f, 60) && ticks < 100) ticks++; check(ticks >= 38 && ticks <= 41, "heat: WARP lasts 4 s, got " + ticks); Close(check, 0, m.Value, "heat: WARP spends the meter");
        m.Set(80); m.Die(); Close(check, 40, m.Value, "heat: dying keeps half");
        m.Reset(); m.Floor = 50; m.Tick(.1f, 0); Close(check, 50, m.Value, "heat: WARP NIGHT floor"); m.Hit(); Close(check, 50, m.Value, "heat: floor holds against hits");
        m.Floor = 0; m.Set(100); m.WarpSeconds = 5; m.TryWarp(); Close(check, 5, m.WarpLeft, "heat: MIC STAND warps 5 s"); m.Extend(20); Close(check, 15, m.WarpLeft, "heat: CHAIN REACTION caps at three times");
        m.Reset(); m.GainScale = 1.2f; m.Add(HeatEvent.Kill); Close(check, 14.4f, m.Value, "heat: AMP STACK earns 20% more"); m.GainScale = 1;
        m.Reset(); m.Flow(HeatFlow.Road, 2); m.Flow(HeatFlow.Skim, 2); Close(check, 16, m.Value, "heat: road 5 a second, skim 3");
        m.Add(float.NaN); m.Damage(float.PositiveInfinity); check(m.Value <= 100f && !float.IsNaN(m.Value), "heat: bad numbers do nothing");
    }
}
