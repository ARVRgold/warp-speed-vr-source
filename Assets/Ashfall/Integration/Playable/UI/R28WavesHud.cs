#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.0 (PLAN step 2): the Waves badge (+12°) and banner (+3°) are retired. Wave number, bots left and lives sit
    /// in the band's STATUS piece; wave start and wave cleared slam at +9° for 1.2 s. Lives turn enemy red only on the
    /// last of several lives (the old badge was red in every one-life mode). The 3-2-1 countdown beeps stay.
    /// </summary>
    public sealed partial class R23VrUI
    {
        bool wavesShown;
        int lastWaveCountdownBeep = -1;

        public bool WavesHudVisible { get { return HudBandShown && wavesShown; } }
        /// <summary>STATUS piece text while Waves runs ("WAVE 3 · 4 / 8 · lives 2 / 3").</summary>
        public string WavesBadgeCaption { get { return WavesHudVisible ? hudBand.StatusLabel + " · " + hudBand.StatusMain + " · " + hudBand.StatusSub : ""; } }
        /// <summary>The wave slam while it shows.</summary>
        public string WavesBannerCaption { get { return WavesHudVisible ? hudBand.SlamCaption : ""; } }

        void ClearWavesHudReferences()
        {
            lastWaveCountdownBeep = -1;
        }

        /// <summary>An ALL-NIGHTER writes its own words on the band (null: the plain waves).</summary>
        internal void SetNightHud(Speed.SpeedShow night, Speed.AllNighter.NightWave wave, int number, int left, bool breather, float remaining)
        {
            if (hudBand == null) return;
            if (night == null) hudBand.SetNight(null, null, null, null);
            else hudBand.SetNight(night.HudLabel(number, breather), night.HudMain(left, breather, remaining), wave.Title, wave.Line);
        }

        /// <summary>A gig says something: in gold when it is good news.</summary>
        internal void GigSlam(string title, string sub, bool good) { if (hudBand != null && title != null) hudBand.Slam(title, sub, good ? Zine.ZineTheme.Gold : Zine.ZineTheme.PaperShown, good ? Zine.ZineTheme.Toner : Zine.ZineTheme.Enemy, 2.2f); }

        public void SetWavesHud(bool active, int wave, int botsAlive, int botsTotal, int lives, int maxLives,
            bool inBreather, float breatherRemaining, bool announceStart, bool audible, int maxWaveBots = Match.R28WaveRules.MaxWaveBots)
        {
            bool show = active && (wave > 0 || hudBand != null && hudBand.NightOn) && Page == R23UiPage.Playing;
            wavesShown = show;
            if (hudBand != null)
                hudBand.SetWaves(show, wave, botsAlive, Math.Max(1, botsTotal), lives, maxLives, inBreather, breatherRemaining,
                    Match.R28WaveRules.BotCountForWave(wave + 1, maxWaveBots), announceStart);
            if (!show) { lastWaveCountdownBeep = -1; return; }

            int breatherSec = inBreather ? Mathf.Max(0, Mathf.CeilToInt(breatherRemaining)) : 0;
            if (inBreather && breatherSec >= 1 && breatherSec <= 3 && breatherSec != lastWaveCountdownBeep)
            {
                lastWaveCountdownBeep = breatherSec;
                if (audible) PlayRoundWarning(breatherSec);
            }
            else if (!inBreather)
            {
                lastWaveCountdownBeep = -1;
            }
        }
    }
}
#endif
