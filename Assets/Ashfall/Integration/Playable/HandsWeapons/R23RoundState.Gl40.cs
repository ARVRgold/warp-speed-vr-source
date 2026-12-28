using System;using System.Collections.Generic;using Ashfall.Modules.WeaponHandling;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    // gl40 CALLIOPE: every launcher instance carries its own reloads (R24LanLoadout.LauncherReloads), like the SMAW's,
    // instead of drawing from a shared ammo family. The SMAW keeps its own runtime (R23RoundState.Smaw).
    public sealed partial class R23RoundState
    {
        readonly Dictionary<string,IRevisionedAmmoReserve> launcherReserves=new Dictionary<string,IRevisionedAmmoReserve>(StringComparer.Ordinal);
        bool LauncherReserve(string actionId,string profile,out IRevisionedAmmoReserve reserve)
        {
            reserve=null;if(profile=="smaw")return false;int reloads=Ashfall.Integration.Playable.Networking.R24LanLoadout.LauncherReloads(profile);if(reloads<=0)return false;
            reserve=new R23RifleReserve(reloads);launcherReserves[actionId]=reserve;return true;
        }
        /// <summary>True for a gl40-style launcher instance (own reloads, discarded when spent).</summary>
        public bool IsLauncherInstance(string id){return id!=null&&launcherReserves.ContainsKey(id);}
        bool ReconcileLauncherReserve(string id,int value)
        {
            IRevisionedAmmoReserve own;if(!launcherReserves.TryGetValue(id,out own))return false;int now=own.Available;if(now==value)return true;
            return (now<value?own.Refund(value-now):own.Take(now-value))==Math.Abs(now-value);
        }
    }
}
