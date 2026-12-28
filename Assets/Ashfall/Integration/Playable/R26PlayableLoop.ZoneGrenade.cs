#if UNITY_6000_0_OR_NEWER
using Ashfall.Core;
using Ashfall.Integration.Playable.Explosives;
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    public sealed partial class R23PlayableLoop : IR26ZoneGrenadeEffects, IShieldPulseEffects
    {
        int IShieldPulseEffects.RestoreNearbyShields(R23GrenadeBlast pulse,Float3 playerHead)
        {
            if(!roundStarted||Gameplay==null)return 0;
            float gain=Mathf.Min(Gameplay.MaxShield-Gameplay.Shield,pulse.ShieldAt(playerHead));
            int restored=Gameplay.Health>0&&gain>0&&Gameplay.ApplyPlayerGain(0,gain)?1:0;
            var bots=BotMove.R26BotRuntime.Active;
            return restored+(bots==null?0:bots.RestoreAlliedShields(pulse));
        }
        bool IR26ZoneGrenadeEffects.ApplyZoneGrenadeDamage(float amount,Float3 origin)
        {
            if(!roundStarted||Gameplay==null||!origin.IsFinite)return false;
            if(!Gameplay.ApplyZoneGrenadeDamage(amount))return false;
            Gameplay.NotifyIncomingDamageSource(new Vector3(origin.X,origin.Y,origin.Z));
            return true;
        }
    }
}
#endif
