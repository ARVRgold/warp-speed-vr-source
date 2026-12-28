using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Stats;
using Ashfall.Integration.Playable.World;
using UnityEngine;

namespace Ashfall.Integration.Playable.Match
{
    // Resolve on the host. Guests receive the resulting ordinary match rules.
    public sealed class R27MapHostPreset
    {
        public readonly string Name;
        readonly R24PlayableMatchRules defaults;
        readonly bool modeScoped;
        static Dictionary<string,R27MapHostPreset> builtIns;

        R27MapHostPreset(string name,R24PlayableMatchRules rules,bool namesMode)
        {
            Name=name;
            defaults=rules;
            modeScoped=namesMode;
        }

        public R24PlayableMatchRules RulesFor(string map,int members)
        {
            var rules=defaults.WithMap(map);
            return members>rules.MaxPlayers ? rules.With("max_players",members) : rules;
        }

        // 0.1.0: movement items (jetpack, grapple) that a preset naming a mode turns off belong to that mode only.
        // Another mode gets its own default (Waves on SPILLWAY has the jetpack; GRAVITY RUN, a team respawn
        // preset, does not), and returning to the preset's mode turns them off again. A preset without a mode
        // (BLADES ONLY) keeps its bans in every mode. Team deathmatch and free-for-all are both respawn, so they
        // share the ban. Call after a mode change; the host can still toggle the item afterwards.
        static readonly string[] MovementItems={"jetpack","grapple"};
        public R24PlayableMatchRules ModeMovementRules(R24PlayableMatchRules rules)
        {
            if(rules==null||!modeScoped)return rules;
            foreach(string id in MovementItems)
            {
                if(defaults.ItemEnabled(id))continue;
                bool on=rules.Mode!=defaults.Mode&&R24PlayableMatchRules.ForPreset(rules.PresetId,rules.MapId).ItemEnabled(id);
                if(rules.ItemEnabled(id)!=on)rules=rules.WithItem(id,on);
            }
            return rules;
        }

        // 1.0.5: a mode preset (FFA / TDM / revive) picked on a map whose preset restricts weapons (e.g. BLADES ONLY)
        // keeps the map's loadout and disabled items, so the loot and the bots stay as the map intends.
        public R24PlayableMatchRules KeepWeaponRules(R24PlayableMatchRules modeRules)
        {
            if(modeRules==null)return null;
            var rules=modeRules;
            try
            {
                if(defaults.Loadout!=rules.Loadout)rules=rules.With("loadout",defaults.Loadout);
                foreach(string id in R24PlayableMatchRules.HostItemIds)if(!defaults.ItemEnabled(id)&&rules.ItemEnabled(id))rules=rules.WithItem(id,false);
                return ModeMovementRules(rules);
            }
            catch(Exception error) when(error is ArgumentException||error is FormatException)
            {
                Debug.LogWarning("Map preset weapons not kept: "+error.Message);
                return modeRules;
            }
        }

        public static R27MapHostPreset Find(string map)
        {
            if(string.IsNullOrEmpty(map))return null;
            if(R27ForgeCatalog.IsForge(map))return R27ForgeCatalog.Gameplay(map)?.HostPreset;
            if(builtIns==null)
            {
                builtIns=new Dictionary<string,R27MapHostPreset>(StringComparer.Ordinal);
                var asset=Resources.Load<TextAsset>("R27MapHostPresets");
                if(asset!=null)
                {
                    try
                    {
                        var table=R26StatsJson.Parse(asset.text) as Dictionary<string,object>;
                        if(table==null)throw new FormatException("Expected map table");
                        foreach(var row in table)builtIns[row.Key]=Read(row.Value,row.Key);
                    }
                    catch(FormatException error){Debug.LogWarning("Map preset table: "+error.Message);}
                }
            }
            R27MapHostPreset preset;
            return builtIns.TryGetValue(map,out preset)?preset:null;
        }

        internal static R27MapHostPreset Read(object raw,string map)
        {
            try
            {
                var block=raw as Dictionary<string,object>;
                object label,settings;
                if(block==null||!block.TryGetValue("name",out label)||!block.TryGetValue("overrides",out settings))
                    throw new FormatException("Expected name and overrides");
                var name=(label as string)?.Trim();
                var patch=settings as Dictionary<string,object>;
                if(string.IsNullOrEmpty(name)||name.Length>24||Array.Exists(name.ToCharArray(),char.IsControl)||
                    name.Contains("<")||name.Contains(">")||patch==null||patch.Count==0||patch.ContainsKey("map"))
                    throw new FormatException("Invalid preset name or overrides");

                // Validate the combined patch in one pass so mode/teams and loadout/capacity are order-independent.
                var rules=R24PlayableMatchRules.FromSourceValues(patch);
                foreach(var entry in patch)
                {
                    if(entry.Key=="items_off")
                    {
                        var items=entry.Value as List<object>;
                        if(items==null)throw new FormatException("items_off requires a list of item IDs");
                        foreach(var item in items)rules=rules.WithItem(item as string,false);
                        continue;
                    }
                    // 0.2.0 b3: general dual wielding is removed and dual_wield always reads false; an old preset that
                    // still names it (SODIUM KNOT) keeps the rest of its overrides instead of being rejected.
                    if(entry.Key=="dual_wield")continue;
                    var actual=rules.ReadSourceValue(entry.Key);
                    var number=entry.Value as double?;
                    bool matches=number.HasValue && actual is float ? (float)number.Value==(float)actual :
                        number.HasValue && actual is int ? number.Value==(int)actual : Equals(entry.Value,actual);
                    if(!matches)throw new FormatException("Invalid value for "+entry.Key);
                }
                return new R27MapHostPreset(name,rules,patch.ContainsKey("mode"));
            }
            catch(Exception error) when(error is ArgumentException||error is FormatException)
            {
                Debug.LogWarning("Ignoring host preset for "+map+": "+error.Message);
                return null;
            }
        }
    }
}
