#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using UnityEngine;

namespace Ashfall.Integration.Playable.BotMove
{
    /// <summary>
    /// AUTO difficulty (0.3.0): bots start easy and take a small step after every match you finish, toward you winning about six
    /// times in ten. EASY to NIGHTMARE stay for people who want to choose.
    /// 0.3.1: it also listens during the match. Two or three kills for every death is where a fight is fun; above that the bots
    /// lean in, below it they back off, and what you did decides how big the step after the match is.
    /// </summary>
    public static class SpeedBotSkill
    {
        const string AutoKey = "speed.bots.auto", Learned = "auto_skill";
        public const float First = .30f, Lowest = .06f, Highest = .96f;
        // Six wins up equal four losses down: the level settles where you win 60%.
        public const float WinStep = .04f, LossStep = .06f;
        public static bool Auto
        {
            get { return PlayerPrefs.GetInt(AutoKey, 1) != 0; }
            set { if (value == Auto) return; PlayerPrefs.SetInt(AutoKey, value ? 1 : 0); PlayerPrefs.Save(); }
        }
        /// <summary>Where AUTO stands for this player, 0 to 1.</summary>
        public static float Level { get { return Mathf.Clamp(First + ProgressionRuntime.Service.Profile.Counter(Learned) / 1000f, Lowest, Highest); } }
        /// <summary>What the bots play at: AUTO's level, or the one that was picked.</summary>
        public static float Now(float picked) { return Auto ? Mathf.Clamp(Level + ThisMatch, Lowest, Highest) : Mathf.Clamp01(picked); }

        // ---- this match
        public const float KillStep = .022f, DeathStep = .055f, LeanIn = .26f, BackOff = -.18f;
        /// <summary>What this match has added to AUTO's level so far.</summary>
        public static float ThisMatch { get; private set; }
        static int kills, deaths;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Listen()
        {
            SpeedModifierBus.OnKillConfirmed -= Kill; SpeedModifierBus.OnKillConfirmed += Kill;
            SpeedModifierBus.OnPlayerDeath -= Death; SpeedModifierBus.OnPlayerDeath += Death;
            SpeedModifierBus.OnMatchReset -= Fresh; SpeedModifierBus.OnMatchReset += Fresh;
        }
        static void Fresh() { ThisMatch = 0f; kills = deaths = 0; }
        static void Kill(string killer, string victim, Vector3 at, bool head)
        {
            if (!SpeedHeat.IsLocal(killer) || SpeedHeat.IsLocal(victim)) return;
            kills++;
            // Nights and gigs are nothing but kills, and have their own way of getting harder.
            if (!ShowPlaying) ThisMatch = Mathf.Min(LeanIn, ThisMatch + KillStep);
        }
        static void Death(string victim)
        {
            if (!string.IsNullOrEmpty(victim) && !SpeedHeat.IsLocal(victim)) return;
            deaths++; if (!ShowPlaying) ThisMatch = Mathf.Max(BackOff, ThisMatch - DeathStep);
        }
        static bool ShowPlaying { get { return Speed.SpeedShow.Current != null; } }

        /// <summary>How big the step after a match is: half as much again for a walkover, three quarters for a close one.</summary>
        public static float Weight(bool won, int kills, int deaths)
        {
            float ratio = kills / (float)Mathf.Max(1, deaths);
            return .75f + .75f * (won ? Mathf.Clamp01((ratio - 1.5f) / 3f) : Mathf.Clamp01((1f - ratio) / .7f));
        }

        public static void Learn(bool won)
        {
            float weight = Weight(won, kills, deaths); Fresh();
            if (!Auto) return;
            float next = Mathf.Clamp(Level + (won ? WinStep : -LossStep) * weight, Lowest, Highest); long delta = Mathf.RoundToInt((next - First) * 1000f) - ProgressionRuntime.Service.Profile.Counter(Learned);
            ProgressionRuntime.Service.Profile.AddCounter(Learned, delta);
        }
        /// <summary>The name progression knows it by.</summary>
        public static string Word(float skill) { return skill > .93f ? "nightmare" : skill > .67f ? "hard" : skill > .35f ? "medium" : "easy"; }
    }
}
#endif
