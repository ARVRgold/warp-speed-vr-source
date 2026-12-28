namespace Ashfall.Integration.Playable.Diagnostics
{
    /// <summary>
    /// Keeps a heavy view smooth on the headset. While frames arrive on time the picture stays as sharp as it can be. When too many come
    /// late, the edge of the view is drawn more coarsely, a third at a time; after a calm stretch it sharpens again. If the coarse edge
    /// does not help, the headset is waiting for something else, and the guard gives the sharp edge back for a while.
    /// No Unity in here: the offline tests drive it.
    /// </summary>
    public sealed class FrameGuard
    {
        public const int Steps = 3;
        const float Window = 1.5f, Bad = .08f, Good = .02f, Calm = 20f, LongestCalm = 240f, Rest = 90f, Hitch = .12f;
        int frames, late, stuck; float time, calm, wait = Calm, rest, sinceDrop = 999f, first;

        public int Step { get; private set; }
        public int Highest { get; private set; }
        public float Level { get { return Step / (float)Steps; } }

        /// <summary>One frame. True when the level changed. A pause or a loading hitch starts the count again.</summary>
        public bool Tick(float seconds, float hertz)
        {
            if (!(seconds > 0f) || !(hertz > 1f)) return false;
            if (seconds > Hitch) { frames = late = 0; time = 0f; return false; }
            frames++; if (seconds * hertz > 1.5f) late++; time += seconds; if (time < Window) return false;
            float share = late / (float)frames, span = time; frames = late = 0; time = 0f; sinceDrop += span;
            if (rest > 0f) { rest -= span; return false; }
            if (share > Bad)
            {
                calm = 0f;
                if (Step < Steps)
                {
                    if (Step == 0) first = share;
                    if (sinceDrop < 12f && wait < LongestCalm) wait *= 2f;      // sharpened too early: be slower next time
                    stuck = 0; return Set(Step + 1);
                }
                if (share < first * .7f) { stuck = 0; return false; }
                if (++stuck < 3) return false;
                stuck = 0; rest = Rest; return Set(0);
            }
            stuck = 0; if (share >= Good || Step == 0) { if (share >= Good) calm = 0f; return false; }
            calm += span; if (calm < wait) return false;
            calm = 0f; sinceDrop = 0f; return Set(Step - 1);
        }

        /// <summary>A new map starts sharp and with a clean count.</summary>
        public bool Restart() { frames = late = stuck = 0; time = calm = rest = first = 0f; wait = Calm; sinceDrop = 999f; bool changed = Step != 0; Step = Highest = 0; return changed; }

        bool Set(int step) { if (step == Step) return false; Step = step; if (step > Highest) Highest = step; return true; }
    }
}
