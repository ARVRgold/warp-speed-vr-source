#if UNITY_6000_0_OR_NEWER
namespace Ashfall.Integration.Playable.Consumables
{
    public sealed partial class R23VRConsumables
    {
        bool SourceFoodEnabled(string id,string kind)
        {
            if(Match.R26HostSettings.ItemAllowed(kind))return true;
            RetireUnownedWorldItem(id);
            return false;
        }
        internal bool StoreStarter(string id,string kind)
        {
            var item=InspectItem(id);
            if(item!=null&&item.Owner=="player"&&!item.Removed)return true;
            if(!Ready||!state.CanStore(kind)||item==null&&!Spawn(id,kind,root.position,false))return false;
            if(!state.StoreStarter(id,kind))return false;
            SyncView(items[id]);return true;
        }
    }
}
#endif
