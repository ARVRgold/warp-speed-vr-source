#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Match;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    // HOSTSET: the ITEMS and LOADOUT tabs of the host board (MATCH RULES page), the mid-match lock,
    // and help copy for the host-settings keys. The rules ride the existing replicated rule set.
    public sealed partial class R23VrUI
    {
        // Nothing on this board changes a running match: it keeps the rules it started with
        // (ActualMatchRules / the room's round rules). So every control is locked while it runs.
        public bool MatchRulesLocked{get{return pauseRoundActive;}}
        const string LockedHelp="LOCKED DURING THE MATCH.\nThe match keeps the rules it started with. Change this in warm-up or the lobby.";
        static string HostItemLabel(string id)
        {
            switch(id){
                case "grapple":return "GRAPPLE GUN";case "jetpack":return "JET PACK";case "frag":return "FRAG GRENADE";case "zone":return "ZONE GRENADE";
                case "shield":return "SHIELD GRENADE";case "flash":return "FLASHBANG";case "smoke":return "SMOKE GRENADE";case "cyberblade":return "CYBER BLADE";default:return Ashfall.Modules.WeaponHandling.GunNames.Any(id);
            }
        }
        static string HostRuleHelp(string key)
        {
            switch(key){
                case "health_regen":return "Health regained per second after "+R24PlayableMatchRules.RegenDelay.ToString("F0")+" s without damage.\nOFF: health only comes back from stations and food.";
                case "shield_regen":return "Shield regained per second after "+R24PlayableMatchRules.RegenDelay.ToString("F0")+" s without damage.\nOFF: shield only comes back from stations and war paint.";
                case "start_backpacks":return "Extra inventory slots every player spawns with (3 slots + this, up to 6).";
                case "grapple_pull_friends":return "ON: the grapple gun can hook and pull teammates.\nEnemies can always be grappled.";
                case "loadout":return "Items every player spawns with.\nCUSTOM uses the inventory slots below; pick any slot to switch to CUSTOM.";
                default:return null;
            }
        }
        string MatchRuleHelp(string key,bool available)
        {
            if(MatchRulesLocked&&!LanMapHostOnly)return LockedHelp;
            return HostRuleHelp(key)??R24SettingsHelpCopy.Match(key,available);
        }
        bool PublishHostRules(R24PlayableMatchRules next)
        {
            Require();if(LanMapHostOnly||MatchRulesLocked||next==null)return false;
            PublishMatchRules(next.WithMap(MatchMapId()));if(Page==R23UiPage.MatchRules||Page==R23UiPage.Ready)Build();return true;
        }
        // ---------- ITEMS ----------
        public bool SetHostItem(string id,bool enabled){return R24PlayableMatchRules.IsHostItem(id)&&PublishHostRules(DisplayMatchRules.WithItem(id,enabled));}
        public bool SetAllHostItems(bool enabled){return PublishHostRules(DisplayMatchRules.WithAllItems(enabled));}
        // ---------- LOADOUT ----------
        string[] HostStartItems(R24PlayableMatchRules rules)
        {
            if(rules.Loadout=="custom"&&!rules.MagnumMap)return rules.StartItemIds;
            var kit=rules.StartingCatalog;var ids=new List<string>();foreach(int catalog in kit){string id=R24PlayableMatchRules.CatalogItem(catalog);if(id!=null&&!ids.Contains(id))ids.Add(id);}
            return ids.Count==0?new[]{"ump"}:ids.ToArray();
        }
        public bool CycleStartSlot(int slot,int direction)
        {
            if(DisplayMatchRules.MagnumMap||slot<0||slot>=DisplayMatchRules.StartingCapacity||direction==0)return false;var rules=DisplayMatchRules;var items=new List<string>(HostStartItems(rules));
            var options=new List<string>(R24PlayableMatchRules.StartOptions);if(slot>0)options.Insert(0,null); // extra slots may be empty
            string current=slot<items.Count?items[slot]:null;int at=options.IndexOf(current);if(at<0)at=0;
            for(int step=0;step<options.Count;step++)
            {
                at=(at+(direction>0?1:-1)+options.Count)%options.Count;string pick=options[at];
                if(pick!=null&&items.IndexOf(pick)>=0&&items.IndexOf(pick)!=slot)continue; // already in another slot
                var next=new List<string>(items);if(slot<next.Count){if(pick==null)next.RemoveAt(slot);else next[slot]=pick;}else if(pick!=null)next.Add(pick);else return false;
                if(next.Count==0)return false;
                return PublishHostRules(rules.With("start_items",String.Join("+",next.ToArray())).With("loadout","custom"));
            }
            return false;
        }
    }
}
#endif
