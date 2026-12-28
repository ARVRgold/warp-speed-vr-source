#if UNITY_6000_0_OR_NEWER
using Ashfall.Modules.Player;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.UI;
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    public sealed partial class R23VRRig
    {
        R26DualTouchActions dualTouch;
        bool previousDualMode, dualYReady, dualYConsumed, priorY;
        int lastDualGrips;
        // 0.2.0 (author, b3 item 10): the controller-tap hand swap (bring the controllers together) is removed. It fired
        // by accident while the support hand worked the magazine well or charging handle. Hands near each other or
        // touching never switch, swap or holster a weapon on a real rig; only the NetBot evidence harness (Y) remains.
        /// <summary>One-frame swap edge: Y for the NetBot evidence harness only. Always false on a real rig.</summary>
        internal bool DualYPressed {get; private set;}
        internal void SampleDualTouch(ref HandSample left,ref HandSample right,bool focused,bool ySwaps=false)
        {
            bool dualYEnabled=playableOwner!=null&&playableOwner.Gameplay!=null&&playableOwner.Gameplay.DualWieldEnabled;
            if(previousDualMode!=dualYEnabled){dualYReady=false;dualYConsumed=false;previousDualMode=dualYEnabled;}
            if(dualYEnabled){
                if(dualTouch==null)dualTouch=new R26DualTouchActions();
                dualTouch.Read(ref left,ref right);
                int grips=(left.Tracked&&left.Grip>=.65f?1:0)|(right.Tracked&&right.Grip>=.65f?2:0);
                if((grips&~lastDualGrips)!=0)Debug.Log("ASHFALL DUAL grip left="+left.Grip+" right="+right.Grip+" focused="+focused);
                lastDualGrips=grips;
            }
            DualYPressed=false;
            if(ySwaps){
                bool y=left.Secondary;
                if(!focused||!left.Tracked){dualYReady=false;dualYConsumed=false;}
                else if(!y){dualYReady=true;dualYConsumed=false;}
                else if(dualYReady){
                    dualYReady=false;
                    dualYConsumed=dualYEnabled&&playableOwner.DualSwapAvailable();
                    DualYPressed=dualYConsumed;
                }
                priorY=y;
                if(dualYConsumed)left.Secondary=false;
                return;
            }
        }
    }

    public sealed partial class R23PlayableLoop
    {
        internal int ControlWeaponHand {get{return Gameplay.DualWieldEnabled?UI.Settings.DominantHand:Gameplay.PrimaryHand;}}
        void ApplyDualRule()
        {
            // 0.2.0 (b3 item 9): general dual wielding (any two one-hand guns, free second-gun pickup) is removed; the
            // rule always reads off. The dedicated pairs (uzis, matadors: R23RoundState.IsDualProfile) are their own weapons.
            bool enabled=false;
            if(Gameplay.DualWieldEnabled==enabled)return;
            int preferred=UI.Settings.DominantHand;
            Gameplay.SetDualWield(enabled,preferred);
            if(!enabled){
                requestedDominantHand=preferred;
                if(Explosives!=null&&Explosives.HeldId!=null&&Explosives.HeldHand!=preferred+1){
                    if(!Explosives.CanReceivePickup(preferred+1)||!Explosives.TryEquip(Explosives.HeldId,preferred+1,true))Explosives.Stow();
                }
            }
            UI.ShowDualRule(enabled);
            Debug.Log("ASHFALL DUAL lobby rule enabled="+enabled);
        }
        internal bool DualSwapAvailable()
        {
            return Ready&&Gameplay.DualWieldEnabled&&roundStarted&&!switchingMap&&(Gameplay.HasWeapon||Explosives!=null&&Explosives.HeldId!=null)&&!PageBlocksGameplay&&!BackpackOpen
                &&!TacticalMapOpen&&!PaddleHands&&!HandsUnarmed&&!Rig.Riding&&!Rig.CarrierActive&&!Activities.BuildActive
                &&!Climbing.Mantling&&!Climbing.LeftAnchored&&!Climbing.RightAnchored&&MatchLocalInputAllowed&&Gameplay.Health>0
                &&(WeaponWheel==null||!WeaponWheel.Active)&&(TeamMarks==null||!TeamMarks.InputHeld);
        }
        void SampleDualSwap(R23HandsInputFrame input,bool allowed)
        {
            if(!Rig.DualYPressed)return;
            bool swapped=false;
            if(allowed&&DualSwapAvailable()&&input.LeftTracked&&input.RightTracked){
                if(Explosives.HeldId!=null){
                    int dest=3-Explosives.HeldHand;
                    if(!(dest==1?input.LeftHandReserved:input.RightHandReserved)&&input.LeftTrigger<.35f&&input.RightTrigger<.35f)
                        swapped=Explosives.TryEquip(Explosives.HeldId,dest,true);
                }else if(!input.LeftHandReserved&&!input.RightHandReserved){
                    Gameplay.UpdateInputAvailability(input);
                    swapped=Gameplay.SwapWeaponHands();
                }
            }
            if(swapped)for(int h=0;h<2;h++){var device=UnityEngine.XR.InputDevices.GetDeviceAtXRNode(h==0?UnityEngine.XR.XRNode.LeftHand:UnityEngine.XR.XRNode.RightHand);if(device.isValid)device.SendHapticImpulse(0,.45f,.05f);}
            Debug.Log("ASHFALL DUAL swap ok="+swapped+" L="+Gameplay.HeldWeaponIn(0)+" R="+Gameplay.HeldWeaponIn(1)+" grenadeHand="+Explosives.HeldHand+" allowed="+allowed+" weaponReady="+Gameplay.CanSwapWeaponHands+" tracked="+input.LeftTracked+"/"+input.RightTracked+" reserved="+input.LeftHandReserved+"/"+input.RightHandReserved);
        }
        void TraceDualPickup()
        {
            if(Gameplay.DualWieldEnabled)Debug.Log("ASHFALL DUAL pickup reach="+(selectedObjective.Valid?selectedObjective.Hand:-1)+" L="+Gameplay.HeldWeaponIn(0)+" R="+Gameplay.HeldWeaponIn(1)+" grenade="+Explosives.HeldId+" grenadeHand="+Explosives.HeldHand);
        }
        int GrenadeReceiver(int reaching){return Gameplay.DualWieldEnabled?reaching:WorldPickupHand;}
        internal bool KeepDualHands(bool gun,string profile){return gun&&Gameplay.DualSingleActive&&R24LanLoadout.SingleHand(profile);}
        internal int LanPickupReceivingHand(string kind,string local,int reaching){return kind=="weapon"?Gameplay.PickupReceiver(local,reaching):kind=="grenade"?GrenadeReceiver(reaching):WorldPickupHand;}
        internal bool LanPreviewReplacesOnlyHand(string kind,string local){return KeepDualHands(kind=="weapon",Gameplay.ResolveWeaponProfile(local));}
        internal string WeaponSwapVictim(string incoming,int reaching)
        {
            int hand=Gameplay.PickupReceiver(incoming,reaching);
            return Gameplay.HeldWeaponIn(hand)??Gameplay.ActiveWeaponActionId;
        }
        string DualRoomVictim(string incoming)
        {
            if(Gameplay.DualWieldEnabled&&selectedObjective.Valid&&selectedObjective.Id==incoming)
                return WeaponSwapVictim(incoming,selectedObjective.Hand);
            return Gameplay.ActiveWeaponActionId;
        }
        int OwnedMenuHand(string id,int hand)
        {
            if(!Gameplay.DualSingleActive)return hand;
            if(Gameplay.WeaponHeld(id))return Gameplay.DualSecondaryWeapon==id?Gameplay.SupportHand:Gameplay.PrimaryHand;
            return DualMenuHand(Gameplay.ResolveWeaponProfile(id),hand);
        }
        internal int DualMenuHand(string profile,int fallback)
        {
            if(!KeepDualHands(true,profile))return Gameplay.DualSingleActive?UI.Settings.DominantHand:fallback;
            return Gameplay.DualSecondaryWeapon==null?Gameplay.SupportHand:UI.Settings.DominantHand;
        }

    }
}

namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        // 0.2.0: dual wielding is no longer a match rule; this stays false (the settings sheets no longer show it).
        bool dualRuleEnabled;
        internal void ShowDualRule(bool enabled)
        {
            dualRuleEnabled=enabled;
            if(Page==R23UiPage.MatchRules||Page==R23UiPage.Settings&&settingsPage==2)RefreshSettingsRows();
        }
    }
}
#endif
