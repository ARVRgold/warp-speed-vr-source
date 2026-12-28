#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed.AllNighter;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Something that runs on top of a match: an ALL-NIGHTER or a gig of THE CIRCUIT. It may bring its own plan of who walks on
    /// (then the match is in waves mode), its own lives, words for the head-up display and the results, and its own ending.
    /// Gigs are for one; an ALL-NIGHTER also runs in a room, one on every headset.
    /// </summary>
    public abstract class SpeedShow : MonoBehaviour
    {
        public static SpeedShow Current { get; private set; }
        /// <summary>Who comes and when; null: an ordinary match with somebody watching.</summary>
        public NightPlan Plan { get; protected set; }
        /// <summary>Lives after the first one.</summary>
        internal abstract int Respawns { get; }
        /// <summary>The match ends now.</summary>
        internal abstract bool Over { get; }
        internal abstract string Mode { get; }
        internal abstract bool Won { get; }

        /// <summary>You come back now. True: the show put you somewhere itself.</summary>
        internal virtual bool Return() { return false; }
        /// <summary>What a bot carries when there is no plan (null: what the match says).</summary>
        internal virtual string BotGun(int index) { return null; }
        internal virtual void WaveStarted(int wave) { }
        internal virtual void WaveCleared(int wave) { }
        /// <summary>Once a frame while the match runs. live: you are alive and playing (not paused, no menu).</summary>
        internal abstract void Step(float dt, bool live);
        internal abstract void Closing(bool finished);
        /// <summary>Fills in what it was worth.</summary>
        internal abstract void Fill(ProgressionEvent e);
        internal abstract string ResultTitle(int cleared);
        internal abstract string ResultLine(int cleared);
        /// <summary>The three stars of a gig with what they are for; null: no stars here.</summary>
        internal struct Star { public bool Won, New; public string For; }
        internal virtual Star[] ResultStars { get { return null; } }
        /// <summary>Pictures for the results poster.</summary>
        internal virtual System.Collections.Generic.IList<Texture2D> ResultPrints { get { return null; } }
        internal abstract string HudLabel(int wave, bool breather);
        internal abstract string HudMain(int left, bool breather, float remaining);
        protected abstract void Shut();

        protected static T Stage<T>(R23PlayableLoop loop, string name) where T : SpeedShow
        {
            End(); var show = new GameObject(name).AddComponent<T>(); show.transform.SetParent(loop.transform, false); Current = show; return show;
        }
        internal static void End() { if (Current == null) { Current = null; return; } var old = Current; Current = null; old.Shut(); Destroy(old.gameObject); }
        void OnDestroy() { if (ReferenceEquals(Current, this)) { Current = null; Shut(); } }
    }
}
#endif
