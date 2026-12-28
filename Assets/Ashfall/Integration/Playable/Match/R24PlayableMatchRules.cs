using System;
using System.Collections.Generic;
using System.Globalization;
using Ashfall.Modules.HealthStates;

namespace Ashfall.Integration.Playable.Match
{
    // Frozen R6 net_rules1000.gd; personal VR settings are deliberately separate.
    // No network/host ownership is implied by this local immutable value.
    public sealed class R24PlayableMatchRules
    {
        public readonly string MapId;
        public readonly string Mode;
        public readonly int MaxPlayers;
        public readonly int Teams;
        public readonly bool FriendlyFire,EnemyRevive;
        public readonly float Damage;
        public readonly float NpcDamage;
        public readonly float BuildDamage;
        public readonly float Headshots;
        public readonly float Walk;
        public readonly float Run;
        public readonly float Flight;
        public readonly float Fling;
        public readonly float Stamina;
        // Retain the legacy serialized keys and LAN field order. These values now apply to rescues.
        public const string ReviveHealthKey="starting_health", ReviveShieldKey="starting_shield";
        public readonly int ReviveHealth;
        public readonly int ReviveShield;
        public readonly int StartingBuilds;
        public readonly bool BuildPieces;
        public readonly bool Builds;
        public readonly bool InfiniteBuilds;
        public readonly bool InfiniteAmmo;
        public readonly bool Loot;
        public readonly bool Catalog,DualWield,Catch,Wake,Chorus,Props;
        public readonly float RespawnDelay;
        public readonly float Protection;
        public readonly bool RetainInventory;
        public readonly float DownedSeconds;
        public readonly int TimeLimit;
        public readonly int ScoreLimit;
        public readonly int Rounds;
        public readonly bool LateJoin;
        public readonly bool Spectators;
        public readonly bool Locked;
        public readonly string Loadout;
        public readonly bool ZoneEnabled;
        // flashsmoke kill switches (default ON): when OFF the kind is not looted,
        // granted by the catalogue, registered or thrown.
        public readonly bool Flashbangs;
        public readonly bool SmokeGrenades;
        public readonly bool Vehicles;
        public readonly bool Tanks,Helicopters;
        public readonly bool Jetpack,GrappleGun,Fists,Parry;
        public bool WebSlingers {get{return GrappleGun;}} // source compatibility only
        // True when the match clock can end a round (TDM and FFA). Team Revive and Waves have no time cap.
        public bool HasTimeCap {get{return Mode!="revive"&&Mode!="waves";}}
        public bool Waves {get{return Mode=="waves";}}
        // Underlying session/health mode (Session and ModeRules accept "revive" or "respawn").
        public string SessionMode {get{return Mode=="waves"?"respawn":Mode;}}
        // The one place the HEADSHOTS rule is applied: a head contact's own damage times the rule; body unchanged.
        public float ScaleHeadshotDamage(float amount,bool headshot){return headshot?amount*Headshots:amount;}
        // The one place the BUILD DAMAGE rule is applied to damage that lands on a build piece.
        public float ScaleBuildDamage(float amount){return amount*BuildDamage;}
        public readonly bool GrapplePull;
        public readonly bool GrapplePullFriends;
        public bool TeamRespawn {get{return Mode=="respawn"&&Teams>0;}}
        public readonly float ZoneDamage;
        public readonly float ZoneSpeed;
        public readonly float ZoneWait;
        // HOSTSET (r23 host settings layer). Read these through R26HostSettings in game code.
        public readonly bool TacticalMap;
        public readonly float HealthRegen,ShieldRegen; // HP per second after RegenDelay seconds without damage; 0 = off
        public readonly int StartingBackpacks;          // extra inventory slots at spawn (base 3, max 6)
        public readonly string StartItems;              // "ump+px4+knife": the CUSTOM loadout, distinct holdable items, limited by capacity
        public readonly string ItemsOff;                // lowercase hex bit mask over HostItemBits; "0" = every item on
        public const float RegenDelay=5f;
        public int StartingCapacity{get{return Math.Min(6,3+StartingBackpacks);}}
        public readonly string LoudText;                // LOUD RULES (0.3.0): "none" or "glass+low_gravity" (Speed.LoudRules)
        public readonly Speed.LoudRules.Kind Loud;
        public readonly bool Bootleg;                   // BOOTLEG (0.3.0): one tape scores, kills do not
        readonly ulong itemsOffMask;
        readonly Dictionary<string,object> values;
        R24PlayableMatchRules(Dictionary<string,object> validated)
        {
            values=new Dictionary<string,object>(validated,StringComparer.Ordinal);
            // Retain the legacy wire slot while upgrading saved rules that disabled the map.
            values["tactical_map"]=true;
            // 0.2.0 (author, b3 item 9): the general two-gun dual wield rule is gone; only the dedicated pairs (uzis,
            // matadors) remain. The key stays in the rule set (wire order, saved rules, map files, lobby key unchanged)
            // and always reads false, so old saves and maps that stored true load cleanly with the rule off.
            values["dual_wield"]=false;
            MapId=(string)values["map"];
            Mode=(string)values["mode"];
            Bootleg=Mode=="respawn"&&(bool)values["bootleg"];values["bootleg"]=Bootleg;
            MaxPlayers=(int)values["max_players"];
            Teams=(int)values["teams"];
            FriendlyFire=(bool)values["friendly_fire"];EnemyRevive=(bool)values["enemy_revive"];
            LoudText=(string)values["loud"];Loud=Speed.LoudRules.Parse(LoudText);bool glass=(Loud&Speed.LoudRules.Kind.Glass)!=0,blades=(Loud&Speed.LoudRules.Kind.Katanas)!=0,tankNight=(Loud&Speed.LoudRules.Kind.TankNight)!=0;
            Damage=glass?1000f:(float)values["damage"];
            NpcDamage=(float)values["npc_damage"];
            BuildDamage=(float)values["build_damage"];
            Headshots=(float)values["headshots"];
            Walk=(float)values["walk"];
            Run=(float)values["run"];
            Flight=(float)values["flight"];
            Fling=(float)values["fling"];
            Stamina=(float)values["stamina"];
            ReviveHealth=(int)values[ReviveHealthKey];
            ReviveShield=(int)values[ReviveShieldKey];
            StartingBuilds=(int)values["starting_builds"];
            BuildPieces=(bool)values["build_pieces"];
            Builds=(bool)values["builds"];
            InfiniteBuilds=(bool)values["infinite_builds"];
            InfiniteAmmo=(bool)values["infinite_ammo"];
            Loot=(bool)values["loot"]&&!blades;
            Catalog=(bool)values["catalog"];DualWield=(bool)values["dual_wield"];Catch=(bool)values["catch"];Wake=(bool)values["wake"];Chorus=(bool)values["chorus"];Props=(bool)values["props"];
            RespawnDelay=(float)values["respawn_delay"];
            Protection=(float)values["protection"];
            RetainInventory=(bool)values["retain_inventory"];
            DownedSeconds=(float)values["downed_seconds"];
            // Team Revive and Waves have no clock: the stored value is kept (and synced) so
            // switching back to a timed mode restores the cap.
            TimeLimit=Mode=="revive"||Mode=="waves"?0:(int)values["time_limit"];
            ScoreLimit=(int)values["score_limit"];
            Rounds=(int)values["rounds"];
            LateJoin=(bool)values["late_join"];
            Spectators=(bool)values["spectators"];
            Locked=(bool)values["locked"];
            Loadout=blades||tankNight?"custom":(string)values["loadout"];
            ZoneEnabled=Mode=="revive"&&(bool)values["zone_enabled"];
            values["zone_enabled"]=ZoneEnabled;
            ZoneDamage=(float)values["zone_damage"];
            ZoneSpeed=(float)values["zone_speed"];
            ZoneWait=(float)values["zone_wait"];
            Flashbangs=(bool)values["flashbangs"];
            SmokeGrenades=(bool)values["smoke_grenades"];
            GrapplePullFriends=(bool)values["grapple_pull_friends"];GrapplePull=(bool)values["grapple_pull"];
            Tanks=(bool)values["tanks"]||tankNight;Helicopters=(bool)values["helicopters"];
            Vehicles=(bool)values["vehicles"];Fists=(bool)values["fists"];Parry=(bool)values["parry"];Jetpack=(bool)values["jetpack"];GrappleGun=(bool)values["grapple_gun"];
            TacticalMap=(bool)values["tactical_map"];HealthRegen=(float)values["health_regen"];ShieldRegen=(float)values["shield_regen"];StartingBackpacks=(int)values["start_backpacks"];
            StartItems=String.Join("+",StartItemIdsWithinCapacity((string)values["start_items"],StartingCapacity));values["start_items"]=StartItems;ItemsOff=(string)values["items_off"];itemsOffMask=ParseMask(ItemsOff);
            // The saved kit stays as it was; the twist only holds while it is on.
            if(blades)StartItems="katana";else if(tankNight)StartItems="smaw+gl40+ump";
        }
        static readonly Dictionary<string,object> Defaults=new Dictionary<string,object>(StringComparer.Ordinal)
        {
            {"map",World.R23MapCatalog.DefaultId},
            {"mode","revive"},
            {"max_players",24},
            {"teams",2},
            {"friendly_fire",false},{"enemy_revive",false},{"dual_wield",false},{"catch",false},{"wake",false},{"chorus",false},{"props",false},
            {"damage",3.0f},
            {"npc_damage",2.5f},
            {"build_damage",2.5f},
            {"headshots",1.0f},
            {"walk",2.0f},
            {"run",1.0f},
            {"flight",1.0f},
            {"fling",2.5f},
            {"stamina",1.0f},
            {ReviveHealthKey,HealthService.DefaultReviveHealth},
            {ReviveShieldKey,HealthService.DefaultReviveShield},
            {"starting_builds",999},
            {"build_pieces",true},
            {"builds",true},
            {"infinite_builds",false},
            {"infinite_ammo",false},
            {"loot",true},
            {"catalog",false},
            {"respawn_delay",3.0f},
            {"protection",3.0f},
            {"retain_inventory",false},
            {"downed_seconds",60.0f},
            {"time_limit",600},
            {"score_limit",25},
            {"rounds",1},
            {"late_join",true},
            {"spectators",true},
            {"locked",false},
            {"loadout","ump"},
            {"zone_enabled",true},
            {"zone_damage",5.0f},
            {"zone_speed",2.0f},
            {"zone_wait",30.0f},
            {"flashbangs",true},
            {"smoke_grenades",true},
            {"tanks",true},{"helicopters",true},{"vehicles",true},{"fists",true},{"parry",true},{"jetpack",true},{"grapple_gun",true},{"grapple_pull",true},{"grapple_pull_friends",true},
            {"tactical_map",true},{"health_regen",1.5f},{"shield_regen",3f},{"start_backpacks",3},{"start_items","ump"},{"items_off","0"},{"loud",Speed.LoudRules.None},{"bootleg",false},
        };
        static readonly Dictionary<string,double[]> Limits=new Dictionary<string,double[]>(StringComparer.Ordinal)
        {
            {"max_players",new double[]{2,24}},
            {"teams",new double[]{2,8}},
            {"damage",new double[]{0.0,6.0}},
            {"npc_damage",new double[]{0.0,3.0}},
            {"build_damage",new double[]{0.0,3.0}},
            {"headshots",new double[]{0.0,3.0}},
            {"walk",new double[]{0.25,5.0}},
            {"run",new double[]{0.25,3.0}},
            {"flight",new double[]{0.25,3.0}},
            {"fling",new double[]{0.0,3.0}},
            {"stamina",new double[]{0.25,3.0}},
            {ReviveHealthKey,new double[]{1,HealthService.MaxHealth}},
            {ReviveShieldKey,new double[]{0,HealthService.MaxShield}},
            {"starting_builds",new double[]{0,100000}},
            {"respawn_delay",new double[]{1.0,30.0}},
            {"protection",new double[]{0.0,10.0}},
            {"downed_seconds",new double[]{10.0,180.0}},
            {"time_limit",new double[]{0,3600}},
            {"score_limit",new double[]{0,500}},
            {"rounds",new double[]{1,10}},
            {"zone_damage",new double[]{0.0,50.0}},
            {"zone_speed",new double[]{0.1,20.0}},
            {"zone_wait",new double[]{0.0,300.0}},
            {"health_regen",new double[]{0.0,20.0}},
            {"shield_regen",new double[]{0.0,20.0}},
            {"start_backpacks",new double[]{0,3}},
        };
        static readonly Dictionary<string,string[]> SourceChoices=new Dictionary<string,string[]>(StringComparer.Ordinal)
        {
            {"mode",new string[]{"revive","respawn","waves"}},
            {"loadout",new string[]{"ump","standard","pistols","swords","custom"}},
        };
        public static R24PlayableMatchRules FromSourceValues(IDictionary<string,object> input,Func<string,bool> playableMap=null)
        {
            var result=new Dictionary<string,object>(Defaults,StringComparer.Ordinal);
            // SPEED start kit (default ON): fresh rules start everyone with the player's 3-item kit through the
            // existing CUSTOM loadout. Explicit loadout/start_items values (host wire, saved rules) still win below.
            if(Speed.SpeedStartingLoadout.Enabled){var kit=CanonicalStartItems(Speed.SpeedStartingLoadout.StartItems);if(kit!=null){result["loadout"]="custom";result["start_items"]=kit;}}
            object legacy;if(input!=null&&!input.ContainsKey("grapple_gun")&&input.TryGetValue("web_slingers",out legacy)&&legacy is bool)result["grapple_gun"]=legacy;
            if(input!=null)foreach(var row in Defaults)
            {
                object v;if(!input.TryGetValue(row.Key,out v))continue;
                string[] options;
                if(row.Key=="start_items"){var s=CanonicalStartItems(v as string);if(s!=null)result[row.Key]=s;}
                else if(row.Key=="items_off"){var s=CanonicalMask(v as string);if(s!=null)result[row.Key]=s;}
                else if(row.Key=="loud"){var s=Speed.LoudRules.Canonical(v as string);if(s!=null)result[row.Key]=s;}
                else if(row.Key=="map")
                {
                    if(v is string id&&World.R27ForgeCatalog.IsForge(id)&&playableMap!=null&&playableMap(id))result[row.Key]=id;
                }
                else if(SourceChoices.TryGetValue(row.Key,out options))
                {
                    if(v is string choice&&Array.IndexOf(options,choice)>=0)result[row.Key]=choice;
                }
                else if(row.Value is bool){if(v is bool)result[row.Key]=v;}
                else
                {
                    double n;if(!Number(v,out n))continue;double[] bounds=Limits[row.Key];
                    // Zero is the serialized team count for the FFA preset.
                    if(row.Key!="teams"||n!=0)n=Math.Max(bounds[0],Math.Min(bounds[1],n));
                    // Assign separately: a conditional int/float expression would box every int as float.
                    if(row.Value is int)result[row.Key]=(int)n;else result[row.Key]=(float)n;
                }
            }
            if((string)result["mode"]=="revive"&&(int)result["teams"]==0)result["teams"]=Defaults["teams"];
            if((string)result["mode"]=="waves")result["teams"]=2;
            return new R24PlayableMatchRules(result);
        }
        static bool Number(object value,out double number)
        {
            number=0;
            if(!(value is int||value is long||value is float||value is double))return false;
            number=Convert.ToDouble(value,CultureInfo.InvariantCulture);return !double.IsNaN(number)&&!double.IsInfinity(number);
        }
        public static R24PlayableMatchRules ForPreset(string id,string mapId=World.R23MapCatalog.DefaultId)
        {
            var patch=new Dictionary<string,object>();
            switch(id)
            {
                case "team_revive":break;
                case "team_respawn":patch["mode"]="respawn";break;
                case "free_for_all":patch["mode"]="respawn";patch["teams"]=0;break;
                case "bootleg":patch["mode"]="respawn";patch["bootleg"]=true;patch["score_limit"]=100;patch["time_limit"]=300;break;
                case "waves":patch["mode"]="waves";patch["teams"]=2;patch["rounds"]=1;break;
                default:throw new ArgumentException("Unknown source match preset","id");
            }
            return FromSourceValues(patch).WithMap(mapId);
        }
        // The UI/Root map catalog owns installed/archive membership. This method receives
        // its selected ID, never resolves or loads geometry and never installs community maps.
        public R24PlayableMatchRules WithMap(string selectedCatalogMapId)
        {
            if(String.IsNullOrEmpty(selectedCatalogMapId)||selectedCatalogMapId.Length>180||selectedCatalogMapId.IndexOfAny(new[]{'\r','\n','\0'})>=0)
                throw new ArgumentException("A selected installed map ID is required","selectedCatalogMapId");
            var next=new Dictionary<string,object>(values,StringComparer.Ordinal);next["map"]=selectedCatalogMapId;
            if(R24ArchiveRoundPolicy.FiveLevels(selectedCatalogMapId)){next["rounds"]=5;if(MapId!=selectedCatalogMapId)next["time_limit"]=300;}
            return new R24PlayableMatchRules(next);
        }
        public R24PlayableMatchRules WithGameMode(string preset)
        {
            var target=ForPreset(preset,MapId);
            var changed=With("mode",target.Mode);
            var next=new Dictionary<string,object>(changed.values,StringComparer.Ordinal);
            next["teams"]=target.Teams==0?0:target.Mode=="waves"?2:(Teams>0?Teams:target.Teams);
            if(target.Mode=="waves")next["rounds"]=1;
            if(target.Bootleg!=Bootleg){next["bootleg"]=target.Bootleg;next["score_limit"]=target.ScoreLimit;next["time_limit"]=target.TimeLimit>0?target.TimeLimit:Defaults["time_limit"];}
            return new R24PlayableMatchRules(next);
        }
        /// <summary>BOOTLEG with crews, or everybody for themselves.</summary>
        public R24PlayableMatchRules WithCrews(bool crews){if(!Bootleg)return this;var next=new Dictionary<string,object>(values,StringComparer.Ordinal);next["teams"]=crews?2:0;return new R24PlayableMatchRules(next);}
        public R24PlayableMatchRules With(string sourceKey,object value)
        {
            if(sourceKey=="web_slingers")sourceKey="grapple_gun";
            if(sourceKey==null||!Defaults.ContainsKey(sourceKey))throw new ArgumentException("Unknown source rule","sourceKey");
            if(sourceKey=="map")throw new ArgumentException("Use WithMap with an installed catalog selection","sourceKey");
            var next=new Dictionary<string,object>(values,StringComparer.Ordinal);next[sourceKey]=value;
            double count;if(sourceKey=="teams"&&Number(value,out count)&&count<2)next[sourceKey]=2;
            if(sourceKey=="mode"&&Mode!="revive"&&Equals(value,"revive"))next["zone_enabled"]=Defaults["zone_enabled"];
            return FromSourceValues(next,delegate(string id){return id==MapId;});
        }
        public object ReadSourceValue(string key)
        {object value;if(!values.TryGetValue(key,out value))throw new ArgumentException("Unknown source rule","key");return value;}
        public static string[] SourceKeys{get{var keys=new string[Defaults.Count];Defaults.Keys.CopyTo(keys,0);Array.Sort(keys,StringComparer.Ordinal);return keys;}}
        public static bool TryGetRange(string key,out float min,out float max)
        {double[] v;if(Limits.TryGetValue(key,out v)){min=(float)v[0];max=(float)v[1];return true;}min=max=0;return false;}
        public static string[] Choices(string key)
        {string[] choices;return SourceChoices.TryGetValue(key,out choices)?(string[])choices.Clone():new string[0];}
        public string PresetId
        {
            get
            {
                if(Mode=="revive")return "team_revive";
                if(Mode=="waves")return "waves";if(Bootleg)return "bootleg";
                return Teams==0?"free_for_all":"team_respawn";
            }
        }
        public bool MagnumMap{get{return MapId=="archive:legacy-map-066"||MapId=="archive:legacy-map-065";}}
        public int[] StartingCatalog
        {
            get
            {
                if(MagnumMap)return new[]{7};
                if(Loadout=="custom"){var kit=new List<int>();foreach(string id in StartItemIds)if(Array.IndexOf(StartWeaponIds,id)>=0)kit.Add(ItemCatalog(id));return kit.ToArray();}
                return Loadout=="pistols"?new[]{2,7,19}:Loadout=="swords"?new[]{14,15,16}:Loadout=="ump"?new[]{6}:new[]{0,2,9};
            }
        }
        public static bool Editable(string stage,string key)
        {
            if(!Defaults.ContainsKey(key))return false;
            if(stage=="lobby"||stage=="countdown")return true;
            if(stage!="match")return false;
            return Array.IndexOf(new[]{"walk","run","flight","fling","stamina","damage","npc_damage","build_damage","headshots","zone_damage","time_limit","score_limit"},key)>=0;
        }
        // ---------- HOSTSET item list ----------
        // Every game item the host can switch off. Four have their own legacy rule key; the rest are a bit
        // in items_off (bit = index in HostItemBits). HostItemBits is append-only: never reorder it.
        static readonly string[] HostItemBits={"cx4","dt11","px4","mk18","awp","ump","magnum","m60","m1014","p90","uzis","matadors","spr","katana","excalibur","cyberblade","mp5","mp9","1911","tec9","akm","rfb","fal","s85","frag","smaw","zone","knife","banana","soda","shaker","backpack","mg338","wand","shield","drum45","vec","hand50","amr50","hyper2","pump12","drum12","xbow","lever","gl40","scorch","axe","shirtgun","records"};
        static readonly string[] HostItemOrder={"grapple","jetpack","cx4","mk18","akm","rfb","fal","hyper2","lever","scorch","m60","ump","p90","mp5","mp9","drum45","vec","uzis","px4","1911","tec9","magnum","hand50","dt11","m1014","pump12","drum12","matadors","awp","spr","s85","amr50","xbow","smaw","gl40","katana","excalibur","cyberblade","knife","frag","zone","flash","smoke","banana","soda","shaker","backpack","mg338","wand","shield","axe","shirtgun","records"};
        // Weapon profiles a CUSTOM starting loadout may hold (the LAN/offline loadout owners accept these).
        static readonly string[] StartWeaponIds={"cx4","mk18","akm","rfb","fal","m60","ump","p90","mp5","mp9","uzis","px4","1911","tec9","magnum","dt11","m1014","matadors","awp","spr","s85","smaw","katana","excalibur","cyberblade","knife","grapple","mg338","wand","drum45","vec","hand50","amr50","hyper2","pump12","drum12","xbow","lever","gl40","scorch","axe","shirtgun","records"};
        // 0.2.0: new guns whose art is not accepted yet (HandsWeapons.R27WeaponArtGate) are left out of every menu and the bot cycle.
        public static string[] HostItemIds{get{return (string[])HandsWeapons.R27WeaponArtGate.Visible((string[])HostItemOrder.Clone());}}
        public static string[] StartWeapons{get{return (string[])HandsWeapons.R27WeaponArtGate.Visible((string[])StartWeaponIds.Clone());}}
        public static bool IsHostItem(string id){return id!=null&&Array.IndexOf(HostItemOrder,id)>=0;}
        static string LegacyItemKey(string id){return id=="grapple"?"grapple_gun":id=="jetpack"?"jetpack":id=="flash"?"flashbangs":id=="smoke"?"smoke_grenades":null;}
        // Unknown ids (supplies, ammo, utilities) are not host items and are always allowed.
        public bool ItemEnabled(string id)
        {
            if(id==null)return true;if(!Speed.LoudRules.Allows(Loud,id)&&IsHostItem(id))return false;string legacy=LegacyItemKey(id);if(legacy!=null)return (bool)values[legacy];
            int bit=Array.IndexOf(HostItemBits,id);return bit<0||(itemsOffMask&(1UL<<bit))==0;
        }
        public R24PlayableMatchRules WithItem(string id,bool enabled)
        {
            if(!IsHostItem(id))throw new ArgumentException("Unknown host item","id");string legacy=LegacyItemKey(id);if(legacy!=null)return With(legacy,enabled);
            ulong bit=1UL<<Array.IndexOf(HostItemBits,id);return With("items_off",FormatMask(enabled?itemsOffMask&~bit:itemsOffMask|bit));
        }
        public R24PlayableMatchRules WithAllItems(bool enabled)
        {var next=With("items_off",FormatMask(enabled?0UL:(1UL<<HostItemBits.Length)-1));foreach(string id in new[]{"grapple","jetpack","flash","smoke"})next=next.With(LegacyItemKey(id),enabled);return next;}
        // Loot draws use the source catalog index (R23WeaponPickupRules.CatalogIndex). Unknown indices are allowed.
        public bool CatalogEnabled(int catalog){string id=CatalogItem(catalog);return id==null||ItemEnabled(id);}
        static readonly string[] CatalogIds={"cx4","dt11","px4","mk18",null,"awp","ump","magnum","m60","m1014","p90","uzis","matadors","spr","katana","excalibur","cyberblade","mp5","mp9","1911","tec9","akm",null,"rfb","fal","s85","frag","smaw","zone","knife",null,null,"grapple","mg338","wand","shield","drum45","vec","hand50","amr50","hyper2","pump12","drum12","xbow","lever","gl40","scorch","axe","shirtgun","records"};
        public static string CatalogItem(int catalog){return catalog>=0&&catalog<CatalogIds.Length?CatalogIds[catalog]:null;}
        static int ItemCatalog(string id){if(id==null)return -1;return Array.IndexOf(CatalogIds,id);}
        static readonly string[] StartExtras={"frag","zone","flash","smoke","banana","soda","shaker","shield"};
        public static string[] StartOptions{get{var ids=new List<string>(StartWeapons);ids.AddRange(StartExtras);return ids.ToArray();}}
        public string[] StartingExtras{get{return !MagnumMap&&Loadout=="custom"?Array.FindAll(StartItemIds,id=>Array.IndexOf(StartExtras,id)>=0):new string[0];}}
        static string[] StartItemIdsWithinCapacity(string value,int capacity)
        {var ids=value.Split('+');if(ids.Length>capacity)Array.Resize(ref ids,capacity);return ids;}
        public string[] StartItemIds{get{return StartItems.Split('+');}}
        static string CanonicalStartItems(string value)
        {
            if(value==null||value.Length==0||value.Length>64)return null;var parts=value.Split('+');if(parts.Length>6)return null;
            for(int i=0;i<parts.Length;i++){if(Array.IndexOf(StartWeaponIds,parts[i])<0&&Array.IndexOf(StartExtras,parts[i])<0)return null;for(int j=0;j<i;j++)if(parts[i]==parts[j])return null;}
            return String.Join("+",parts);
        }
        static ulong ParseMask(string hex){ulong mask;return hex!=null&&ulong.TryParse(hex,NumberStyles.AllowHexSpecifier,CultureInfo.InvariantCulture,out mask)?mask:0UL;}
        static string FormatMask(ulong mask){return mask.ToString("x",CultureInfo.InvariantCulture);}
        static string CanonicalMask(string hex)
        {
            ulong mask;if(hex==null||hex.Length==0||hex.Length>16||!ulong.TryParse(hex,NumberStyles.AllowHexSpecifier,CultureInfo.InvariantCulture,out mask))return null;
            return FormatMask(mask&((1UL<<HostItemBits.Length)-1));
        }
        // Rules a room host may change in warm-up without restarting the room (R24LanLobby.Rounds WarmupTunables).
        // Everything else applies from the next match start. Nothing applies mid-match: the match keeps the rules it began with.
        static readonly string[] WarmupLive={"dual_wield","headshots","build_damage","time_limit","grapple_pull_friends","health_regen","shield_regen","items_off","grapple_gun","jetpack","flashbangs","smoke_grenades","catch","wake","chorus","props"};
        public static string[] WarmupLiveKeys{get{return (string[])WarmupLive.Clone();}}
        public string Pretty(string key)
        {

            object value=ReadSourceValue(key);if(value is bool)return (bool)value?"ON":"OFF";
            if(Array.IndexOf(new[]{"damage","npc_damage","build_damage","headshots","walk","run","flight","fling","stamina"},key)>=0)
                return Math.Floor(Convert.ToDouble(value,CultureInfo.InvariantCulture)*100+.5).ToString(CultureInfo.InvariantCulture)+"%";
            if(key=="loud")return Speed.LoudRules.Names(Loud);
            if(key=="mode")return Mode=="waves"?"ALL-NIGHTER":Bootleg?"BOOTLEG":Mode=="respawn"?"DEATHMATCH":"TEAM REVIVE";
            if(key=="teams"&&Teams==0)return "FREE-FOR-ALL";
            if(key=="time_limit"&&(Mode=="revive"||Mode=="waves"))return "NO CAP";
            if(key=="time_limit")return TimeLimit==0?"UNLIMITED":Math.Floor(TimeLimit/60d+.5).ToString(CultureInfo.InvariantCulture)+" MIN";
            if(key=="score_limit"&&ScoreLimit==0)return "UNLIMITED";
            if(key=="health_regen"||key=="shield_regen"){float rate=key=="health_regen"?HealthRegen:ShieldRegen;return rate<=0?"OFF":rate.ToString("F1",CultureInfo.InvariantCulture)+" HP / s";}
            if(key=="start_backpacks")return StartingBackpacks==0?"NONE":"+"+StartingBackpacks.ToString(CultureInfo.InvariantCulture)+" SLOT"+(StartingBackpacks==1?"":"S");
            if(key=="start_items")return String.Join(" + ",Array.ConvertAll(StartItems.Split('+'),Input.R23InventoryPresentation.Name));
            if(key=="items_off"){int off=0;foreach(string id in HostItemIds)if(!ItemEnabled(id))off++;return off==0?"ALL ON":off.ToString(CultureInfo.InvariantCulture)+" OFF";}
            if(key=="zone_damage")return ZoneDamage.ToString("F1",CultureInfo.InvariantCulture)+" HP / s";
            if(key=="zone_speed")return ZoneSpeed.ToString("F1",CultureInfo.InvariantCulture)+" m / s";
            if(key=="zone_wait")return ZoneWait.ToString("F0",CultureInfo.InvariantCulture)+" s";
            if(key=="respawn_delay"||key=="protection"||key=="downed_seconds")return Convert.ToSingle(value,CultureInfo.InvariantCulture).ToString("F1",CultureInfo.InvariantCulture)+" s";
            return Convert.ToString(value,CultureInfo.InvariantCulture).Replace('_',' ').ToUpperInvariant();
        }
    }
}
