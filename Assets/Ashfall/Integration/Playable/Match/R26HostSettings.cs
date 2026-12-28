#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Networking;
using UnityEngine;

namespace Ashfall.Integration.Playable.Match
{
    // HOSTSET: the one read API for the host settings layer (documented in campaign/requests/HOSTSET-API.md).
    // Every option is a key of R24PlayableMatchRules, so it rides the existing rule replication
    // (R24LanRoundCodec, map state) to every peer; no new datagram. Values here are the EFFECTIVE rules:
    //   room peer (host or guest): the room's replicated rules (match rules in a match, warm-up rules otherwise);
    //   offline: the running match rules, else the rules selected on the host board, else the defaults.
    // Main thread only. Never null. Changed fires once per frame at most, only when a value changed.
    public static class R26HostSettings
    {
        static readonly R24PlayableMatchRules defaults=R24PlayableMatchRules.ForPreset("team_revive");
        static R24PlayableMatchRules current;
        public static R24PlayableMatchRules Rules{get{return current??defaults;}}
        public static int Revision{get;private set;}
        public static event Action Changed;
        // TACMAP (VOICE): the tactical map board may open. Default on.
        public static bool TacticalMap{get{return Rules.TacticalMap;}}
        // GRAPPLE-PLAYERS (GRAPPLE): teammates may be grappled and pulled. Default on. Legacy key grapple_pull_friends.
        public static bool GrappleTeammates{get{return Rules.GrapplePullFriends;}}
        public static bool GrappleGun{get{return Rules.GrappleGun;}}
        public static bool GrapplePull{get{return Rules.GrapplePull;}}
        // HP per second once RegenDelay seconds pass without damage; 0 = off. Applied by HOSTSET (host authority in rooms).
        public static float HealthRegen{get{return Rules.HealthRegen;}}
        public static float ShieldRegen{get{return Rules.ShieldRegen;}}
        public static float RegenDelay{get{return R24PlayableMatchRules.RegenDelay;}}
        // Extra backpack slots at spawn (0..3) and the resulting inventory capacity (3..6).
        public static int StartingBackpacks{get{return Rules.StartingBackpacks;}}
        public static int StartingCapacity{get{return Rules.StartingCapacity;}}
        // Weapon projection of the starting loadout. Food and grenade custody use StartingExtras.
        public static int[] StartingCatalog{get{return Rules.StartingCatalog;}}
        public static string[] StartingExtras{get{return Rules.StartingExtras;}}
        // Item switches. Ids are R24PlayableMatchRules.HostItemIds (weapon profiles, grenades frag/zone/flash/smoke,
        // foods banana/soda/shaker, backpack, grapple, jetpack). Unknown ids are not host items and return true.
        public static bool ItemAllowed(string id){return Rules.ItemEnabled(id);}
        public static bool CatalogAllowed(int catalogIndex){return Rules.CatalogEnabled(catalogIndex);}
        public static float ZoneDamage{get{return Rules.ZoneDamage;}}
        public static R24PlayableMatchRules Resolve(R23PlayableLoop loop)
        {
            if(loop==null||loop.UI==null)return defaults;
            var lobby=loop.LanSession==null?null:loop.LanSession.Lobby;
            if(lobby!=null&&(lobby.State==R24LanLobbyState.Hosting||lobby.State==R24LanLobbyState.Connected))
            {
                var map=lobby.SelectedMap;if(map!=null&&map.SourceRules!=null)return map.SourceRules;
                return lobby.State==R24LanLobbyState.Hosting?loop.UI.SelectedMatchRules??defaults:current??defaults;
            }
            return loop.ActualMatchRules??loop.UI.SelectedMatchRules??defaults;
        }
        internal static void Publish(R24PlayableMatchRules rules)
        {
            if(rules==null)rules=defaults;if(ReferenceEquals(rules,current))return;
            bool same=current!=null;if(same)foreach(string key in R24PlayableMatchRules.SourceKeys)if(key!="map"&&!Equals(current.ReadSourceValue(key),rules.ReadSourceValue(key))){same=false;break;}
            current=rules;if(same)return;Revision++;
            var handler=Changed;if(handler==null)return;
            foreach(Action one in handler.GetInvocationList()){try{one();}catch(Exception error){Debug.LogException(error);}}
        }
        public static string Describe()
        {
            var r=Rules;return "rev="+Revision+" map="+(r.TacticalMap?"on":"off")+" grappleTeam="+(r.GrapplePullFriends?"on":"off")+" hpRegen="+r.HealthRegen+" shieldRegen="+r.ShieldRegen+" backpacks="+r.StartingBackpacks+" loadout="+r.Loadout+(r.Loadout=="custom"?"("+r.StartItems+")":"")+" itemsOff="+r.ItemsOff;
        }
    }

    // Keeps R26HostSettings current and runs the HOSTSET per-frame owners (regen, starting backpacks,
    // live renames). Self-installed like R26GuestMotionTrace, so no hot shared file needs a hook.
    public sealed class R26HostSettingsDriver:MonoBehaviour
    {
        R23PlayableLoop loop;float nextFind;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Install()
        {
            var go=new GameObject("R26 host settings");DontDestroyOnLoad(go);go.AddComponent<R26HostSettingsDriver>();
        }
        void OnEnable(){R26PlayerName.Changed+=Renamed;}
        void OnDisable(){R26PlayerName.Changed-=Renamed;}
        void Renamed(string name){if(loop!=null)loop.ApplyHostSettingsRename(name);}
        void Update()
        {
            if(loop==null){if(Time.unscaledTime<nextFind)return;nextFind=Time.unscaledTime+1;loop=FindAnyObjectByType<R23PlayableLoop>();if(loop==null)return;}
            if(!loop.Ready)return;
            R26HostSettings.Publish(R26HostSettings.Resolve(loop));
            loop.TickHostSettings(Time.unscaledDeltaTime);
        }
    }
}
#endif
