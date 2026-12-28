#if UNITY_6000_0_OR_NEWER
using Ashfall.Modules.HealthStates;

namespace Ashfall.Integration.Playable.BotMove
{
    public sealed partial class R26BotRuntime
    {
        /// <summary>Returns the current tactical life state of the bot at <paramref name="index"/>.</summary>
        public LifeState ReadLife(int index)
        {
            Bot bot = bots[index];
            return !bot.Dead ? LifeState.Alive : bot.Downed ? LifeState.Downed : LifeState.Dead;
        }
    }
}
#endif
