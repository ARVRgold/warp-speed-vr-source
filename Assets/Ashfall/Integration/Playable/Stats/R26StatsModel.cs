using System;using System.Collections.Generic;using System.Globalization;using System.Text;
namespace Ashfall.Integration.Playable.Stats
{
    // STATS (r24): one versioned per-match document, shared by the host export, the guest copy,
    // Discord and the in-game viewer. Unity-free and C# 5, so the LAN harness can compile it.
    // Schema: Documentation/STATS-SCHEMA-v1.md ("ashfall.match/1").
    public sealed class R26StatsWeapon
    {
        public string Id,Name,Class;public int Shots,Hits,Headshots,Kills,Downs,HeadshotKills;public double Damage;
        public double Accuracy{get{return Shots>0?(double)Hits/Shots:0;}}
        public R26StatsWeapon Clone(){return (R26StatsWeapon)MemberwiseClone();}
        public void Add(R26StatsWeapon o){Shots+=o.Shots;Hits+=o.Hits;Headshots+=o.Headshots;Kills+=o.Kills;Downs+=o.Downs;HeadshotKills+=o.HeadshotKills;Damage+=o.Damage;}
    }
    public sealed class R26StatsPlayer
    {
        public string Actor,Name,Outcome="loss",NemesisActor,NemesisName;public int Team=-1,Placement,Score,Kills,Downs,Deaths,Downed,TeamKills,Suicides,RevivesGiven,RevivesReceived,EnemyRevivesGiven,EnemyRevivesReceived,StolenRevives,Shots,Hits,Headshots,HeadshotKills,GrenadesThrown,BananasPeeled,NemesisKills;
        public bool Host,FirstBlood,Self;public double DamageDealt,DamageTaken,DamageTakenPlayers,FriendlyDamage,SelfDamage,BananaFastest=-1,BananaSlowest=-1,TimeAlive;
        public readonly List<R26StatsWeapon> Weapons=new List<R26StatsWeapon>();
        public double Accuracy{get{return Shots>0?(double)Hits/Shots:0;}}
        public double DamageTakenEnvironment{get{return Math.Max(0,DamageTaken-DamageTakenPlayers-SelfDamage);}}
        public R26StatsWeapon Weapon(string id,string cls)
        {
            foreach(var w in Weapons)if(w.Id==id)return w;
            var row=new R26StatsWeapon{Id=id,Class=cls??R26StatsNames.WeaponClass(id),Name=R26StatsNames.Weapon(id)};Weapons.Add(row);return row;
        }
    }
    public sealed class R26StatsKill
    {
        public double T;public string Killer,Victim,Weapon,Class;public bool Headshot,Down,TeamKill,FirstBlood;
    }
    public sealed class R26StatsRevive
    {
        public double T;public string Reviver,Target;public bool Enemy,Stolen;
    }
    public sealed class R26StatsTeam
    {
        public int Team,Score,Kills;public string Outcome="loss";public double Damage;
    }
    public sealed class R26StatsMatch
    {
        public const string Schema="ashfall.match/1";
        public string MatchId,Version="",Platform="",Source="lan_host",HostActor,HostName,SessionId,SessionName,SessionStartedUtc,Room,MapId,MapName,Mode,ModeName,StartedUtc,EndedUtc,EndCause,WinnerName;
        public int Round=1,Rounds=1,WinnerTeam=-1,Teams,MaxPlayers,TimeLimit,ScoreLimit,PlayerCount;public bool Completed,FriendlyFire,EnemyRevive,Zone;public double Duration,DamageMultiplier=1,HeadshotMultiplier=1;
        public readonly List<R26StatsTeam> TeamRows=new List<R26StatsTeam>();
        public readonly List<R26StatsPlayer> Players=new List<R26StatsPlayer>();
        public readonly List<R26StatsKill> KillFeed=new List<R26StatsKill>();
        public readonly List<R26StatsRevive> ReviveFeed=new List<R26StatsRevive>();
        public R26StatsPlayer Player(string actor){foreach(var p in Players)if(p.Actor==actor)return p;return null;}
        public string NameOf(string actor){var p=actor==null?null:Player(actor);return p==null?actor:p.Name;}
        public DateTime StartedAt{get{return R26StatsJson.ParseUtc(StartedUtc);}}
    }
    // Display names and classes for weapon ids. The Unity runtime installs the game's own
    // display-name lookup (R23HandsWeapons.WeaponDisplayName) through WeaponNameLookup.
    public static class R26StatsNames
    {
        public static Func<string,string> WeaponNameLookup,MapNameLookup;
        public static string GameVersion="",Platform="";
        public static string Map(string id)
        {
            if(String.IsNullOrEmpty(id))return "Unknown map";string name=null;
            if(MapNameLookup!=null){try{name=MapNameLookup(id);}catch(Exception){name=null;}}
            if(!String.IsNullOrEmpty(name))return name;
            string s=id.StartsWith("archive:",StringComparison.Ordinal)?id.Substring(8):id;var b=new StringBuilder();bool up=true;
            foreach(char c in s){if(c=='-'||c=='_'){b.Append(' ');up=true;continue;}b.Append(up?Char.ToUpperInvariant(c):c);up=false;}return b.ToString();
        }
        static readonly Dictionary<string,string> Fixed=new Dictionary<string,string>(StringComparer.Ordinal){
            {"frag","Frag Grenade"},{"zone_grenade","Zone Grenade"},{"tank_cannon","Tank Cannon"},{"mounted_gun","Mounted Gun"},
            {"fist","Fists"},{"blade","Blade"},{"zone","Zone"},{"fall","Fall"},{"environment","Environment"},{"unknown","Unknown"}};
        public static string Weapon(string id)
        {
            if(String.IsNullOrEmpty(id))return "Unknown";string name;if(Fixed.TryGetValue(id,out name))return name;
            if(WeaponNameLookup!=null){try{name=WeaponNameLookup(id);}catch(Exception){name=null;}if(!String.IsNullOrEmpty(name)&&name!=id)return name;}
            return id.ToUpperInvariant();
        }
        public static string WeaponClass(string id)
        {
            switch(id){
                case "frag":case "zone_grenade":return "grenade";
                case "smaw":case "gl40":return "rocket";
                case "tank_cannon":case "mounted_gun":return "vehicle";
                case "fist":return "fist";
                case "knife":case "katana":case "excalibur":case "cyberblade":case "axe":case "blade":return "blade";
                case "zone":case "fall":case "environment":return "environment";
                default:return "firearm";
            }
        }
        public static string ProjectileWeapon(string kind){return kind=="zone"?"zone_grenade":kind=="shell"?"tank_cannon":kind??"unknown";}
        public static string Mode(string mode,int teams){return mode=="waves"?"All-Nighter":mode=="revive"?(teams>0?"Team Revive":"Revive"):mode=="respawn"?(teams>0?"Team Respawn":"Free For All"):mode=="offline"?"Offline":String.IsNullOrEmpty(mode)?"Match":mode;}
        public static string Cause(string cause)
        {
            switch(cause){
                case "time_limit":return "Time limit";case "team_wipe":return "Team wiped";case "last_side":return "Last team standing";case "score_limit":return "Score limit";
                case "host_end_button":return "Ended by host";case "solo_eliminated":return "Eliminated";case "solo_complete":return "Complete";case "waves_defeat":return "Night over";
                default:return String.IsNullOrEmpty(cause)?"Ended":"Stopped ("+cause.Replace('_',' ')+")";
            }
        }
    }
    // Minimal invariant JSON writer/reader for the stats documents (no Unity, no reflection).
    public static class R26StatsJson
    {
        static readonly CultureInfo Inv=CultureInfo.InvariantCulture;
        public static string Utc(DateTime t){return t.ToUniversalTime().ToString("yyyy-MM-dd'T'HH:mm:ss.fff'Z'",Inv);}
        public static DateTime ParseUtc(string s){DateTime t;return s!=null&&DateTime.TryParse(s,Inv,DateTimeStyles.AdjustToUniversal|DateTimeStyles.AssumeUniversal,out t)?t:DateTime.MinValue;}
        // ---------- writer ----------
        sealed class W
        {
            readonly StringBuilder b=new StringBuilder(8192);readonly bool pretty;int depth;readonly List<bool> first=new List<bool>();
            internal W(bool pretty){this.pretty=pretty;}
            void Sep(){if(first.Count>0){if(!first[first.Count-1])b.Append(',');first[first.Count-1]=false;}if(pretty&&depth>0){b.Append('\n').Append(' ',depth*2);}}
            internal W Open(string key,char c){Sep();if(key!=null){Str(key);b.Append(pretty?": ":":");}b.Append(c);depth++;first.Add(true);return this;}
            internal W Close(char c){depth--;bool empty=first[first.Count-1];first.RemoveAt(first.Count-1);if(pretty&&!empty){b.Append('\n').Append(' ',depth*2);}b.Append(c);return this;}
            void Key(string key){Sep();if(key!=null){Str(key);b.Append(pretty?": ":":");}}
            internal W S(string key,string v){Key(key);if(v==null)b.Append("null");else Str(v);return this;}
            internal W I(string key,long v){Key(key);b.Append(v.ToString(Inv));return this;}
            internal W B(string key,bool v){Key(key);b.Append(v?"true":"false");return this;}
            internal W D(string key,double v,int decimals){Key(key);if(Double.IsNaN(v)||Double.IsInfinity(v))b.Append("null");else b.Append(Math.Round(v,decimals).ToString("0.###",Inv));return this;}
            internal W Null(string key){Key(key);b.Append("null");return this;}
            void Str(string v)
            {
                b.Append('"');
                foreach(char c in v){switch(c){case '"':b.Append("\\\"");break;case '\\':b.Append("\\\\");break;case '\n':b.Append("\\n");break;case '\r':b.Append("\\r");break;case '\t':b.Append("\\t");break;default:if(c<32)b.Append("\\u").Append(((int)c).ToString("x4",Inv));else b.Append(c);break;}}
                b.Append('"');
            }
            public override string ToString(){return b.ToString();}
        }
        public static string Write(R26StatsMatch m,bool pretty)
        {
            var w=new W(pretty);w.Open(null,'{');
            w.S("schema",R26StatsMatch.Schema).S("match_id",m.MatchId);
            w.Open("game",'{').S("name","SPEED").S("version",m.Version).S("platform",m.Platform).Close('}');
            w.S("source",m.Source);
            w.Open("host",'{').S("actor",m.HostActor).S("name",m.HostName).Close('}');
            if(m.SessionId==null)w.Null("session");else w.Open("session",'{').S("id",m.SessionId).S("name",m.SessionName).S("started_utc",m.SessionStartedUtc).Close('}');
            w.S("room",m.Room);
            w.Open("map",'{').S("id",m.MapId).S("name",m.MapName).Close('}');
            w.S("mode",m.Mode).S("mode_name",m.ModeName);
            w.Open("rules",'{').I("teams",m.Teams).I("max_players",m.MaxPlayers).I("time_limit_s",m.TimeLimit).I("score_limit",m.ScoreLimit).I("rounds",m.Rounds).B("friendly_fire",m.FriendlyFire).B("enemy_revive",m.EnemyRevive).D("damage_multiplier",m.DamageMultiplier,3).D("headshot_multiplier",m.HeadshotMultiplier,3).B("zone",m.Zone).Close('}');
            w.I("round",m.Round).I("rounds",m.Rounds).I("player_count",Math.Max(m.PlayerCount,m.Players.Count)).S("started_utc",m.StartedUtc).S("ended_utc",m.EndedUtc).D("duration_s",m.Duration,3).S("end_cause",m.EndCause).B("completed",m.Completed);
            w.Open("winner",'{');if(m.WinnerTeam>=0)w.I("team",m.WinnerTeam);else w.Null("team");w.S("name",m.WinnerName).Close('}');
            w.Open("teams",'[');foreach(var t in m.TeamRows)w.Open(null,'{').I("team",t.Team).I("score",t.Score).S("outcome",t.Outcome).I("kills",t.Kills).D("damage",t.Damage,1).Close('}');w.Close(']');
            w.Open("players",'[');
            foreach(var p in m.Players){
                w.Open(null,'{').S("actor",p.Actor).S("name",p.Name).I("team",p.Team).B("host",p.Host).I("placement",p.Placement).S("outcome",p.Outcome).I("score",p.Score)
                 .I("kills",p.Kills).I("downs",p.Downs).I("deaths",p.Deaths).I("downed",p.Downed).I("team_kills",p.TeamKills).I("suicides",p.Suicides)
                 .I("revives_given",p.RevivesGiven).I("revives_received",p.RevivesReceived).I("enemy_revives_given",p.EnemyRevivesGiven).I("enemy_revives_received",p.EnemyRevivesReceived).I("stolen_revives",p.StolenRevives)
                 .D("damage_dealt",p.DamageDealt,1).D("damage_taken",p.DamageTaken,1).D("damage_taken_players",p.DamageTakenPlayers,1).D("damage_taken_environment",p.DamageTakenEnvironment,1).D("friendly_damage",p.FriendlyDamage,1).D("self_damage",p.SelfDamage,1)
                 .I("shots",p.Shots).I("hits",p.Hits).I("headshots",p.Headshots).D("accuracy",p.Accuracy,4).I("headshot_kills",p.HeadshotKills).B("first_blood",p.FirstBlood).I("grenades_thrown",p.GrenadesThrown)
                 .I("bananas_peeled",p.BananasPeeled);
                if(p.BananaFastest>=0)w.D("banana_fastest_s",p.BananaFastest,3).D("banana_slowest_s",p.BananaSlowest,3);else w.Null("banana_fastest_s").Null("banana_slowest_s");
                w.D("time_alive_s",p.TimeAlive,1);
                if(p.NemesisActor==null)w.Null("nemesis");else w.Open("nemesis",'{').S("actor",p.NemesisActor).S("name",p.NemesisName).I("kills",p.NemesisKills).Close('}');
                w.Open("weapons",'[');
                foreach(var x in p.Weapons)w.Open(null,'{').S("id",x.Id).S("name",x.Name).S("class",x.Class).I("shots",x.Shots).I("hits",x.Hits).I("headshots",x.Headshots).D("accuracy",x.Accuracy,4).D("damage",x.Damage,1).I("kills",x.Kills).I("downs",x.Downs).I("headshot_kills",x.HeadshotKills).Close('}');
                w.Close(']').Close('}');
            }
            w.Close(']');
            w.Open("kills",'[');foreach(var k in m.KillFeed)w.Open(null,'{').D("t",k.T,3).S("killer",k.Killer).S("victim",k.Victim).S("weapon",k.Weapon).S("class",k.Class).B("headshot",k.Headshot).B("down",k.Down).B("team_kill",k.TeamKill).B("first_blood",k.FirstBlood).Close('}');w.Close(']');
            w.Open("revives",'[');foreach(var r in m.ReviveFeed)w.Open(null,'{').D("t",r.T,3).S("reviver",r.Reviver).S("target",r.Target).B("enemy",r.Enemy).B("stolen",r.Stolen).Close('}');w.Close(']');
            w.Close('}');return w.ToString();
        }
        // ---------- reader ----------
        // Values: null, bool, double, string, List<object>, Dictionary<string,object>.
        public static object Parse(string text){int i=0;var v=Value(text,ref i);Ws(text,ref i);if(i!=text.Length)throw new FormatException("json-trailing");return v;}
        static void Ws(string s,ref int i){while(i<s.Length&&(s[i]==' '||s[i]=='\n'||s[i]=='\r'||s[i]=='\t'))i++;}
        static object Value(string s,ref int i)
        {
            Ws(s,ref i);if(i>=s.Length)throw new FormatException("json-eof");char c=s[i];
            if(c=='{'){var d=new Dictionary<string,object>(StringComparer.Ordinal);i++;Ws(s,ref i);if(i<s.Length&&s[i]=='}'){i++;return d;}
                while(true){Ws(s,ref i);string k=Str(s,ref i);Ws(s,ref i);if(i>=s.Length||s[i]!=':')throw new FormatException("json-colon");i++;d[k]=Value(s,ref i);Ws(s,ref i);if(i>=s.Length)throw new FormatException("json-eof");if(s[i]==','){i++;continue;}if(s[i]=='}'){i++;return d;}throw new FormatException("json-object");}}
            if(c=='['){var a=new List<object>();i++;Ws(s,ref i);if(i<s.Length&&s[i]==']'){i++;return a;}
                while(true){a.Add(Value(s,ref i));Ws(s,ref i);if(i>=s.Length)throw new FormatException("json-eof");if(s[i]==','){i++;continue;}if(s[i]==']'){i++;return a;}throw new FormatException("json-array");}}
            if(c=='"')return Str(s,ref i);
            if(String.CompareOrdinal(s,i,"true",0,4)==0){i+=4;return true;}
            if(String.CompareOrdinal(s,i,"false",0,5)==0){i+=5;return false;}
            if(String.CompareOrdinal(s,i,"null",0,4)==0){i+=4;return null;}
            int start=i;while(i<s.Length&&("+-.eE".IndexOf(s[i])>=0||s[i]>='0'&&s[i]<='9'))i++;
            double v;if(i==start||!Double.TryParse(s.Substring(start,i-start),NumberStyles.Float,Inv,out v))throw new FormatException("json-number");return v;
        }
        static string Str(string s,ref int i)
        {
            if(i>=s.Length||s[i]!='"')throw new FormatException("json-string");i++;var b=new StringBuilder();
            while(i<s.Length){char c=s[i++];if(c=='"')return b.ToString();if(c!='\\'){b.Append(c);continue;}if(i>=s.Length)break;char e=s[i++];
                switch(e){case 'n':b.Append('\n');break;case 'r':b.Append('\r');break;case 't':b.Append('\t');break;case 'b':b.Append('\b');break;case 'f':b.Append('\f');break;
                    case 'u':if(i+4>s.Length)throw new FormatException("json-escape");b.Append((char)Int32.Parse(s.Substring(i,4),NumberStyles.HexNumber,Inv));i+=4;break;default:b.Append(e);break;}}
            throw new FormatException("json-eof");
        }
        static Dictionary<string,object> O(object v){return v as Dictionary<string,object>;}
        static List<object> A(Dictionary<string,object> d,string k){object v;return d!=null&&d.TryGetValue(k,out v)?v as List<object>??new List<object>():new List<object>();}
        static string S(Dictionary<string,object> d,string k){object v;return d!=null&&d.TryGetValue(k,out v)?v as string:null;}
        static double N(Dictionary<string,object> d,string k,double fallback){object v;return d!=null&&d.TryGetValue(k,out v)&&v is double?(double)v:fallback;}
        static int I(Dictionary<string,object> d,string k){return (int)Math.Round(N(d,k,0));}
        static bool B(Dictionary<string,object> d,string k){object v;return d!=null&&d.TryGetValue(k,out v)&&v is bool&&(bool)v;}
        static Dictionary<string,object> C(Dictionary<string,object> d,string k){object v;return d!=null&&d.TryGetValue(k,out v)?v as Dictionary<string,object>:null;}
        public static R26StatsMatch ReadMatch(string text)
        {
            var d=O(Parse(text));if(d==null||S(d,"schema")!=R26StatsMatch.Schema)throw new FormatException("stats-schema");
            var m=new R26StatsMatch{MatchId=S(d,"match_id"),Source=S(d,"source"),Room=S(d,"room"),Mode=S(d,"mode"),ModeName=S(d,"mode_name"),Round=I(d,"round"),Rounds=I(d,"rounds"),PlayerCount=I(d,"player_count"),StartedUtc=S(d,"started_utc"),EndedUtc=S(d,"ended_utc"),Duration=N(d,"duration_s",0),EndCause=S(d,"end_cause"),Completed=B(d,"completed")};
            if(String.IsNullOrEmpty(m.MatchId))throw new FormatException("stats-id");
            var g=C(d,"game");m.Version=S(g,"version")??"";m.Platform=S(g,"platform")??"";
            var h=C(d,"host");m.HostActor=S(h,"actor");m.HostName=S(h,"name");
            var ss=C(d,"session");if(ss!=null){m.SessionId=S(ss,"id");m.SessionName=S(ss,"name");m.SessionStartedUtc=S(ss,"started_utc");}
            var map=C(d,"map");m.MapId=S(map,"id");m.MapName=S(map,"name");
            var r=C(d,"rules");m.Teams=I(r,"teams");m.MaxPlayers=I(r,"max_players");m.TimeLimit=I(r,"time_limit_s");m.ScoreLimit=I(r,"score_limit");m.FriendlyFire=B(r,"friendly_fire");m.EnemyRevive=B(r,"enemy_revive");m.DamageMultiplier=N(r,"damage_multiplier",1);m.HeadshotMultiplier=N(r,"headshot_multiplier",1);m.Zone=B(r,"zone");
            var win=C(d,"winner");m.WinnerTeam=(int)N(win,"team",-1);m.WinnerName=S(win,"name");
            foreach(var o in A(d,"teams")){var t=O(o);if(t==null)continue;m.TeamRows.Add(new R26StatsTeam{Team=I(t,"team"),Score=I(t,"score"),Outcome=S(t,"outcome")??"loss",Kills=I(t,"kills"),Damage=N(t,"damage",0)});}
            foreach(var o in A(d,"players")){var p=O(o);if(p==null)continue;
                var row=new R26StatsPlayer{Actor=S(p,"actor"),Name=S(p,"name")??S(p,"actor")??"?",Team=(int)N(p,"team",-1),Host=B(p,"host"),Placement=I(p,"placement"),Outcome=S(p,"outcome")??"loss",Score=I(p,"score"),Kills=I(p,"kills"),Downs=I(p,"downs"),Deaths=I(p,"deaths"),Downed=I(p,"downed"),TeamKills=I(p,"team_kills"),Suicides=I(p,"suicides"),
                    RevivesGiven=I(p,"revives_given"),RevivesReceived=I(p,"revives_received"),EnemyRevivesGiven=I(p,"enemy_revives_given"),EnemyRevivesReceived=I(p,"enemy_revives_received"),StolenRevives=I(p,"stolen_revives"),
                    DamageDealt=N(p,"damage_dealt",0),DamageTaken=N(p,"damage_taken",0),DamageTakenPlayers=N(p,"damage_taken_players",0),FriendlyDamage=N(p,"friendly_damage",0),SelfDamage=N(p,"self_damage",0),
                    Shots=I(p,"shots"),Hits=I(p,"hits"),Headshots=I(p,"headshots"),HeadshotKills=I(p,"headshot_kills"),FirstBlood=B(p,"first_blood"),GrenadesThrown=I(p,"grenades_thrown"),BananasPeeled=I(p,"bananas_peeled"),BananaFastest=N(p,"banana_fastest_s",-1),BananaSlowest=N(p,"banana_slowest_s",-1),TimeAlive=N(p,"time_alive_s",0)};
                if(row.Actor==null)continue;var nem=C(p,"nemesis");if(nem!=null){row.NemesisActor=S(nem,"actor");row.NemesisName=S(nem,"name");row.NemesisKills=I(nem,"kills");}
                foreach(var wo in A(p,"weapons")){var x=O(wo);if(x==null||S(x,"id")==null)continue;row.Weapons.Add(new R26StatsWeapon{Id=S(x,"id"),Name=Ashfall.Modules.WeaponHandling.GunNames.Of(S(x,"id"))/* the name of today, not of the day it was written (0.5.6) */??S(x,"name")??S(x,"id"),Class=S(x,"class")??"firearm",Shots=I(x,"shots"),Hits=I(x,"hits"),Headshots=I(x,"headshots"),Damage=N(x,"damage",0),Kills=I(x,"kills"),Downs=I(x,"downs"),HeadshotKills=I(x,"headshot_kills")});}
                m.Players.Add(row);}
            foreach(var o in A(d,"kills")){var k=O(o);if(k==null)continue;m.KillFeed.Add(new R26StatsKill{T=N(k,"t",0),Killer=S(k,"killer"),Victim=S(k,"victim"),Weapon=S(k,"weapon"),Class=S(k,"class"),Headshot=B(k,"headshot"),Down=B(k,"down"),TeamKill=B(k,"team_kill"),FirstBlood=B(k,"first_blood")});}
            foreach(var o in A(d,"revives")){var k=O(o);if(k==null)continue;m.ReviveFeed.Add(new R26StatsRevive{T=N(k,"t",0),Reviver=S(k,"reviver"),Target=S(k,"target"),Enemy=B(k,"enemy"),Stolen=B(k,"stolen")});}
            return m;
        }
    }
    // CSV (RFC 4180, comma, CRLF rows, header first). Columns are documented in STATS-SCHEMA-v1.md.
    public static class R26StatsCsv
    {
        static readonly CultureInfo Inv=CultureInfo.InvariantCulture;
        public const string PlayerHeader="match_id,ended_utc,map_id,map_name,mode,round,duration_s,completed,end_cause,actor,name,team,host,placement,outcome,score,kills,downs,deaths,downed,team_kills,suicides,revives_given,revives_received,enemy_revives_given,enemy_revives_received,stolen_revives,damage_dealt,damage_taken,damage_taken_players,damage_taken_environment,friendly_damage,self_damage,shots,hits,headshots,accuracy,headshot_kills,first_blood,grenades_thrown,bananas_peeled,banana_fastest_s,nemesis_name,nemesis_kills,session_id";
        public const string WeaponHeader="match_id,ended_utc,actor,name,team,weapon_id,weapon_name,class,shots,hits,headshots,accuracy,damage,kills,downs,headshot_kills";
        public const string KillHeader="match_id,ended_utc,t,killer,killer_name,victim,victim_name,weapon_id,class,headshot,down,team_kill,first_blood";
        public static string Field(string v){if(v==null)return "";bool quote=v.IndexOfAny(new[]{',','"','\n','\r'})>=0||v.Length>0&&(v[0]==' '||v[v.Length-1]==' ');return quote?"\""+v.Replace("\"","\"\"")+"\"":v;}
        static string F(double v,int decimals){return Math.Round(v,decimals).ToString("0.###",Inv);}
        static string Bo(bool v){return v?"1":"0";}
        public static IEnumerable<string> PlayerRows(R26StatsMatch m)
        {
            foreach(var p in m.Players)yield return String.Join(",",new[]{Field(m.MatchId),Field(m.EndedUtc),Field(m.MapId),Field(m.MapName),Field(m.Mode),m.Round.ToString(Inv),F(m.Duration,1),Bo(m.Completed),Field(m.EndCause),Field(p.Actor),Field(p.Name),p.Team.ToString(Inv),Bo(p.Host),p.Placement.ToString(Inv),Field(p.Outcome),p.Score.ToString(Inv),
                p.Kills.ToString(Inv),p.Downs.ToString(Inv),p.Deaths.ToString(Inv),p.Downed.ToString(Inv),p.TeamKills.ToString(Inv),p.Suicides.ToString(Inv),p.RevivesGiven.ToString(Inv),p.RevivesReceived.ToString(Inv),p.EnemyRevivesGiven.ToString(Inv),p.EnemyRevivesReceived.ToString(Inv),p.StolenRevives.ToString(Inv),
                F(p.DamageDealt,1),F(p.DamageTaken,1),F(p.DamageTakenPlayers,1),F(p.DamageTakenEnvironment,1),F(p.FriendlyDamage,1),F(p.SelfDamage,1),p.Shots.ToString(Inv),p.Hits.ToString(Inv),p.Headshots.ToString(Inv),F(p.Accuracy,4),p.HeadshotKills.ToString(Inv),Bo(p.FirstBlood),p.GrenadesThrown.ToString(Inv),p.BananasPeeled.ToString(Inv),p.BananaFastest>=0?F(p.BananaFastest,3):"",Field(p.NemesisName),p.NemesisKills.ToString(Inv),Field(m.SessionId)});
        }
        public static IEnumerable<string> WeaponRows(R26StatsMatch m)
        {
            foreach(var p in m.Players)foreach(var x in p.Weapons)yield return String.Join(",",new[]{Field(m.MatchId),Field(m.EndedUtc),Field(p.Actor),Field(p.Name),p.Team.ToString(Inv),Field(x.Id),Field(x.Name),Field(x.Class),x.Shots.ToString(Inv),x.Hits.ToString(Inv),x.Headshots.ToString(Inv),F(x.Accuracy,4),F(x.Damage,1),x.Kills.ToString(Inv),x.Downs.ToString(Inv),x.HeadshotKills.ToString(Inv)});
        }
        public static IEnumerable<string> KillRows(R26StatsMatch m)
        {
            foreach(var k in m.KillFeed)yield return String.Join(",",new[]{Field(m.MatchId),Field(m.EndedUtc),F(k.T,3),Field(k.Killer),Field(m.NameOf(k.Killer)),Field(k.Victim),Field(m.NameOf(k.Victim)),Field(k.Weapon),Field(k.Class),Bo(k.Headshot),Bo(k.Down),Bo(k.TeamKill),Bo(k.FirstBlood)});
        }
        public static string MatchCsv(R26StatsMatch m)
        {
            var b=new StringBuilder();b.Append(PlayerHeader).Append("\r\n");foreach(var row in PlayerRows(m))b.Append(row).Append("\r\n");return b.ToString();
        }
    }
}
