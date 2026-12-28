#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Networking;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    /// <summary>Doors for the editor's smoke tests of the stage weapons (R23ArsenalPickupSmoke.Stage). Not in any build.</summary>
    public static class R33StageTest
    {
        public static bool Ready(R23HandsWeapons h){return h.StageKit.Ready;}
        /// <summary>Loading already, without this question starting it; and how often a plain ball had to stand in for a picture.</summary>
        public static bool Warm(R23HandsWeapons h){return h.StageWarm;}public static int Plain(R23HandsWeapons h){return h.StageKit.Plain;}
        public static int Sounds(R23HandsWeapons h){return h.StageKit.Loaded;}
        public static int Bits(R23HandsWeapons h){return h.StageKit.Fx==null?-1:h.StageKit.Bits;}
        public static int Heads(R23HandsWeapons h){return h.StageKit.Heads;}public static int Stuck(R23HandsWeapons h){return h.StageKit.Stuck;}public static bool Blind(R23HandsWeapons h){return h.StageKit.Blind;}public static int Swipes(R23HandsWeapons h){return h.StageKit.Swipes;}public static int Pictures(R23HandsWeapons h){return h.StageKit.Pictures;}
        public static void Shirt(R23HandsWeapons h,UnityEngine.Vector3 push){h.WearShirt(push,true);}public static void Dress(R23HandsWeapons h,string key,UnityEngine.Transform head){h.StageKit.Dress(key,head,R33StageRound.WearSeconds);}
        public static UnityEngine.Vector3 StuckAt(R23HandsWeapons h){return h.StageKit.StuckAt;}public static bool Bats(R23HandsWeapons h,UnityEngine.Vector3 a,UnityEngine.Vector3 b){return h.StageKit.Bats(a,b);}
        public static string LastSound(R23HandsWeapons h){return h.StageKit.LastSound;}
        public static bool Picture(string id){return Input.R23WeaponWheelIcons.Read(id)!=null;}
        public static void ArmBots(BotMove.R26BotRuntime bots,string gun){bots.StageMode(gun);}public static int Thrown(BotMove.R26BotRuntime bots){return bots.StageThrown;}public static int OnPlayer(BotMove.R26BotRuntime bots){return bots.StageOnPlayer;}public static int BlindBots(BotMove.R26BotRuntime bots){return bots.BlindBots;}
        public static void Show(R24LanRemoteAvatar avatar,R23HandsWeapons h,R26RemoteEquipment row){avatar.ReceivePresentation(h,row,Ashfall.Modules.HealthStates.LifeState.Alive);}
    }
}
#endif
