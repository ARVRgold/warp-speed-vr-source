using Ashfall.Integration.DesktopPlaytest.Combat;
using Ashfall.Modules.WeaponHandling;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    public sealed partial class R23RoundState
    {
        internal void AdvanceOneHandMode(float seconds)
        {
            now+=seconds;
            AdvanceLegacyPracticeTargets(seconds);
        }

        static HandlingInput OneHandSample(int hand,bool fire=false,bool reload=false)
        {
            return new HandlingInput{Enabled=true,PrimaryTracked=true,SupportTracked=reload,SupportReserved=!reload,
                Desktop=reload,LeftHanded=hand==0,Trigger=fire};
        }

        internal bool StepOneHand(string id,int hand,float seconds,bool fire)
        {
            var input=OneHandSample(hand,fire);
            LocalRifleSandbox rifle;
            R23MagnumRuntime magnum;
            if(rifles.TryGetValue(id,out rifle))return rifle.StepSource(seconds,input,HandlingAction.Sample,false);
            return magnums.TryGetValue(id,out magnum)&&magnum.Step(seconds,new R23MagnumInput(input));
        }

        internal bool CanOneHandReload(string id)
        {
            var state=ReadWeapon(id);
            R23WeaponInstanceInfo info;
            return TryReadWeaponInstance(id,out info)&&(state.Phase!=ReloadPhase.Ready||state.Loaded<info.Capacity);
        }

        internal bool ReloadOneHand(string id,int hand)
        {
            var initial=ReadWeapon(id);
            var input=OneHandSample(hand,reload:true);
            LocalRifleSandbox rifle;
            R23MagnumRuntime magnum;
            if(rifles.TryGetValue(id,out rifle)){
                for(int step=0;step<3;step++){
                    rifle.StepSource(0,input,HandlingAction.ReloadStep,false);
                    if(rifle.Snapshot.Phase==ReloadPhase.Ready)break;
                }
            }else if(magnums.TryGetValue(id,out magnum)){
                for(int step=0;step<3;step++){
                    magnum.Step(0,new R23MagnumInput(input));
                    magnum.Step(0,new R23MagnumInput(input,desktopReload:true));
                    if(magnum.Snapshot.Phase==ReloadPhase.Ready)break;
                }
            }
            var after=ReadWeapon(id);
            int committed=initial.Phase==ReloadPhase.NeedsRack?initial.Seated:initial.Loaded;
            return after.Loaded>committed;
        }
    }
}
