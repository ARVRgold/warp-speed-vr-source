using System;using System.Collections.Generic;using Ashfall.Core;using Ashfall.Modules.HealthStates;
namespace Ashfall.Integration.Playable.Networking
{
    // ALL-NIGHTER in a room (0.3.0 spec 5.2): what a night asks of the host's own books. The night decides (how many lives, who
    // shrugs what off, whose guns run faster), the lobby keeps doing the counting. Everything here is neutral until the host's
    // night sets it and goes back to neutral with every new match. No new packets.
    public sealed partial class R24LanLobby
    {
        /// <summary>Lives the room shares after everybody's first; below 0: the plain waves' number.</summary>
        public int NightRespawns=-1;
        /// <summary>The wave is beaten: whoever lies there comes back for the next one without using a life.</summary>
        public bool NightBreak;
        /// <summary>Share of the fallen enemies that leave health behind.</summary>
        public float NightDropShare=1f;
        /// <summary>(attacker, target, amount after the damage rule, head): below 0 an ordinary body; 0 it shrugs; above 0 that much came
        /// off its own pool; infinity: that was the last of it.</summary>
        public Func<string,string,float,bool,float> NightGuard;
        /// <summary>(target): a blow that would finish this player; true: they have an encore left.</summary>
        public Func<string,bool> NightEncore;
        /// <summary>(owner, where, radius, power): somebody's grenade or rocket went off.</summary>
        public Action<string,Float3,float,float> NightBlast;
        readonly Dictionary<string,float> nightRates=new Dictionary<string,float>(StringComparer.Ordinal),nightShields=new Dictionary<string,float>(StringComparer.Ordinal);
        int nightDrops;uint nightDice=2463534242;

        int WaveRespawnLimit{get{return NightRespawns>=0?NightRespawns:Match.R28WaveRules.StartingRespawns;}}
        /// <summary>Host: respawns the room still has.</summary>
        public int WaveRespawnsLeft{get{return Math.Max(0,WaveRespawnLimit-wavesRespawnsGranted);}}

        public void ClearNight(){NightRespawns=-1;NightBreak=false;NightDropShare=1f;NightGuard=null;NightEncore=null;NightBlast=null;nightRates.Clear();nightShields.Clear();}
        /// <summary>DOUBLE TIME: how much faster this player's guns may run.</summary>
        public void SetNightRate(string actor,float rate){if(actor==null)return;if(!(rate>1.001f))nightRates.Remove(actor);else nightRates[actor]=Math.Min(1.6f,rate);}
        double NightRate(string actor){float r;return nightRates.Count>0&&nightRates.TryGetValue(actor,out r)?r:1.0;}
        /// <summary>The armor a bot stands up with next time (0 to 100).</summary>
        public void SetNightShield(string bot,float shield){if(bot!=null)nightShields[bot]=Math.Max(0,Math.Min(HealthService.MaxShield,shield));}
        float StartShield(string actor){float s;return nightShields.Count>0&&nightShields.TryGetValue(actor,out s)?s:HealthService.MaxShield;}

        /// <summary>Host: health and armor for a living member. False when there is nothing to fill.</summary>
        public bool HostGain(string actor,float health,float shield)
        {Check();return State==R24LanLobbyState.Hosting&&InventoryLive&&actor!=null&&health>=0&&shield>=0&&health<=200&&shield<=200&&health+shield>0&&GainHost(actor,health,shield);}

        /// <summary>Host: fills what a member holds and adds rounds to the pocket.</summary>
        public bool HostFillGun(string actor,int pocket)
        {
            Check();CombatActor owner;EquippedWeapon held;if(State!=R24LanLobbyState.Hosting||!InventoryLive||actor==null||!combat.TryGetValue(actor,out owner)||!equipment.TryGetValue(actor,out held))return false;
            bool any=false;
            for(int k=0;k<2;k++){
                string id=k==0?held.Id:held.Other;CombatWeapon gun;if(id==null||!owner.Weapons.TryGetValue(id,out gun)||gun.Capacity<=0||R24LanLoadout.IsExplosiveLauncher(gun.Profile)||gun.Profile=="wand")continue;
                if(gun.Hands!=null){int right=gun.Capacity/2,left=(gun.Capacity+1)/2;any|=gun.Hands[0]<left||gun.Hands[1]<right;gun.Hands[0]=Math.Max(gun.Hands[0],left);gun.Hands[1]=Math.Max(gun.Hands[1],right);gun.Ammo=gun.Hands[0]+gun.Hands[1];}
                else{any|=gun.Ammo<gun.Capacity;gun.Ammo=Math.Max(gun.Ammo,gun.Capacity);}
                if(k==0&&pocket>0&&gun.Family!=null){int have;owner.Reserves.TryGetValue(gun.Family,out have);if(have<999){owner.Reserves[gun.Family]=Math.Min(999,have+pocket);any=true;}}
            }
            return any;
        }

        /// <summary>Host: health on the ground for whoever gets there first (TOLL BOOTH, CASH OUT).</summary>
        public bool HostNightDrop(Float3 at)
        {
            Check();if(State!=R24LanLobbyState.Hosting||!InventoryLive||!at.IsFinite||healthDrops.Count>=24||foods.Count>=4000)return false;
            Float3 landed;if(supplyDropWorld!=null&&supplyDropWorld.TryPlace("backpack",at,out landed))at=landed;
            string id="night"+Speed.SpeedHealthDrops.IdTag+Epoch.ToString(System.Globalization.CultureInfo.InvariantCulture)+"-"+(++nightDrops).ToString(System.Globalization.CultureInfo.InvariantCulture);
            if(!RegisterSharedFood(id,Speed.SpeedHealthDrops.Kind,at))return false;
            double expiry=clock.Now+R26DeathLootLayout.Lifetime;healthDrops.Add(id);deathDrops[id]=expiry;nextDeathExpiry=Math.Min(nextDeathExpiry,expiry);return true;
        }

        /// <summary>Host: a bot whose pool ran dry by its own script (a boss at the end of an opening) falls now, and the kill is somebody's.</summary>
        public bool HostNightFinish(string bot,string killer,Float3 at)
        {
            Check();if(State!=R24LanLobbyState.Hosting||!CombatLive||!IsBotActor(bot)||killer==null||!HasMember(killer))return false;
            nightSure=true;try{return ApplyCombatDamageAt(killer,bot,5000,false,int.MinValue,1,at,null,at,scaleDamage:false);}finally{nightSure=false;}
        }
        bool nightSure;

        bool NightDrops(string actor)
        {
            if(NightDropShare>=1f||!IsBotActor(actor))return true;if(!(NightDropShare>0f))return false;
            nightDice^=nightDice<<13;nightDice^=nightDice>>17;nightDice^=nightDice<<5;return nightDice%1000<NightDropShare*1000;
        }

        // The night's word on one blow, after the damage rule. True: it is settled (done says how), the ordinary books stay out of it.
        bool NightRules(string attacker,string target,ref float amount,bool head,HealthSnapshot health,Float3? bladeContact,Float3? firearmAnchor,R26FirearmHit? firearm,out bool done)
        {
            done=false;
            if(IsBotActor(target)){
                if(NightGuard==null||nightSure||attacker==null)return false;float take=NightGuard(attacker,target,amount,head);
                if(take<0)return false;if(Single.IsPositiveInfinity(take)){amount=5000;return false;}
                if(!(take>0))return true;
                CombatDamageEvents++;ConfirmHit(attacker,target,0,take,head,false,bladeContact,firearmAnchor,firearm);done=true;return true;
            }
            if(NightEncore==null||amount<health.Health+health.Shield||!NightEncore(target))return false;
            GainHost(target,70,60);return true;
        }
    }
}
