#if UNITY_6000_0_OR_NEWER
namespace Ashfall.Integration.Playable.HandsWeapons
{
    public sealed partial class R23HandsWeapons
    {
        public void PlayDirectDamageCue()
        {if(audioCues!=null&&R24PlayerHurtCueRules.ShouldPlay(Ready,true,hadFocus,isActiveAndEnabled))audioCues.Play(ActiveWeaponId,"hurt",false);}
        public bool ApplyZoneGrenadeDamage(float amount)
        {
            if(!Ready||round==null)return false;
            float beforeHealth=round.Health,beforeShield=round.Shield;
            if(!round.LocalMatchHealthConfigured){ApplyPlayerDamage(amount);return round.Health<beforeHealth||round.Shield<beforeShield;}
            if(!round.ApplyLocalMatchDamage(amount,false,"zone_grenade"))return false;
            PublishPlayerPoolLoss(beforeHealth,beforeShield);
            PlayDirectDamageCue();
            return true;
        }
        public bool ApplyDirectPlayerDamage(float amount)
        {
            if(!Ready||round==null)return false;
            float beforeHealth=round.Health,beforeShield=round.Shield;bool applied=round.ApplyDirectPlayerDamage(amount);
            if(applied)PublishPlayerPoolLoss(beforeHealth,beforeShield);
            if(applied)PlayDirectDamageCue();
            return applied;
        }
    }
}
#endif
