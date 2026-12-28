using System;using System.Collections.Generic;using System.Globalization;using System.Text;
namespace Ashfall.Integration.Playable.Stats
{
    // STATS: ranked boards for a window of matches (one match, a host session, or lifetime).
    // The same boards feed the Discord image cards, the session JSON and the in-game page.
    // Players are keyed by name (IGN) so a session can span several rooms. Unity-free, C# 5.
    public sealed class R26StatsBoardGroup
    {
        public string Title;public string[] Headers;public int TextColumns=1;public readonly List<string[]> Rows=new List<string[]>();
    }
    public sealed class R26StatsBoard
    {
        public string Id,Title,Emblem,Subtitle;public string[] Lines=new string[0];public readonly List<R26StatsBoardGroup> Groups=new List<R26StatsBoardGroup>();
        public int RowCount{get{int n=0;foreach(var g in Groups)n=Math.Max(n,g.Rows.Count);return n;}}
    }
    public sealed class R26StatsTotals
    {
        public string Name;public int Matches,Wins,Kills,Downs,Deaths,Downed,RevivesGiven,RevivesReceived,EnemyRevives,StolenRevives,FirstBloods,Shots,Hits,Headshots,HeadshotKills,GrenadesThrown,BananasPeeled,TeamKills;
        public double DamageDealt,DamageTaken,BananaFastest=-1,BananaSlowest=-1,TimeAlive;
        public readonly Dictionary<string,R26StatsWeapon> Weapons=new Dictionary<string,R26StatsWeapon>(StringComparer.Ordinal);
        public double Accuracy{get{return Shots>0?(double)Hits/Shots:0;}}
        public double KillDeath{get{return Deaths>0?(double)Kills/Deaths:Kills;}}
        public void Add(R26StatsPlayer p)
        {
            Matches++;if(p.Outcome=="win")Wins++;Kills+=p.Kills;Downs+=p.Downs;Deaths+=p.Deaths;Downed+=p.Downed;RevivesGiven+=p.RevivesGiven;RevivesReceived+=p.RevivesReceived;EnemyRevives+=p.EnemyRevivesGiven;StolenRevives+=p.StolenRevives;
            if(p.FirstBlood)FirstBloods++;Shots+=p.Shots;Hits+=p.Hits;Headshots+=p.Headshots;HeadshotKills+=p.HeadshotKills;GrenadesThrown+=p.GrenadesThrown;BananasPeeled+=p.BananasPeeled;TeamKills+=p.TeamKills;
            DamageDealt+=p.DamageDealt;DamageTaken+=p.DamageTaken;TimeAlive+=p.TimeAlive;
            if(p.BananaFastest>=0&&(BananaFastest<0||p.BananaFastest<BananaFastest))BananaFastest=p.BananaFastest;if(p.BananaSlowest>=0&&p.BananaSlowest>BananaSlowest)BananaSlowest=p.BananaSlowest;
            foreach(var w in p.Weapons){R26StatsWeapon row;if(!Weapons.TryGetValue(w.Id,out row)){row=new R26StatsWeapon{Id=w.Id,Name=w.Name,Class=w.Class};Weapons.Add(w.Id,row);}row.Add(w);}
        }
    }
    public sealed class R26StatsAggregate
    {
        public readonly List<R26StatsMatch> Matches=new List<R26StatsMatch>();
        public readonly Dictionary<string,R26StatsTotals> Players=new Dictionary<string,R26StatsTotals>(StringComparer.Ordinal);
        public readonly Dictionary<string,Dictionary<string,int>> Nemesis=new Dictionary<string,Dictionary<string,int>>(StringComparer.Ordinal); // victim -> killer -> kills
        public DateTime Start=DateTime.MaxValue,End=DateTime.MinValue;
        public static string Key(R26StatsPlayer p){return String.IsNullOrEmpty(p.Name)?p.Actor:p.Name;}
        public void Add(R26StatsMatch m)
        {
            Matches.Add(m);var s=R26StatsJson.ParseUtc(m.StartedUtc);var e=R26StatsJson.ParseUtc(m.EndedUtc);if(s!=DateTime.MinValue&&s<Start)Start=s;if(e>End)End=e;
            foreach(var p in m.Players){R26StatsTotals t;string key=Key(p);if(!Players.TryGetValue(key,out t)){t=new R26StatsTotals{Name=key};Players.Add(key,t);}t.Add(p);}
            foreach(var k in m.KillFeed){if(k.Killer==null||k.TeamKill||k.Killer==k.Victim)continue;string victim=m.NameOf(k.Victim)??k.Victim,killer=m.NameOf(k.Killer)??k.Killer;Dictionary<string,int> row;if(!Nemesis.TryGetValue(victim,out row)){row=new Dictionary<string,int>(StringComparer.Ordinal);Nemesis.Add(victim,row);}int c;row.TryGetValue(killer,out c);row[killer]=c+1;}
        }
        public List<string> WeaponIds(string cls)
        {
            var damage=new Dictionary<string,double>(StringComparer.Ordinal);
            foreach(var t in Players.Values)foreach(var w in t.Weapons.Values)if(cls==null||w.Class==cls){double d;damage.TryGetValue(w.Id,out d);damage[w.Id]=d+w.Damage+w.Shots*.001;}
            var ids=new List<string>(damage.Keys);ids.Sort(delegate(string a,string b){int c=damage[b].CompareTo(damage[a]);return c!=0?c:String.CompareOrdinal(a,b);});return ids;
        }
        public string WeaponName(string id){foreach(var t in Players.Values){R26StatsWeapon w;if(t.Weapons.TryGetValue(id,out w)&&!String.IsNullOrEmpty(w.Name))return w.Name;}return R26StatsNames.Weapon(id);}
    }
    public static class R26StatsBoards
    {
        static readonly CultureInfo Inv=CultureInfo.InvariantCulture;
        public const int MaxRows=24;
        public static string Stamp(DateTime t){return t==DateTime.MinValue||t==DateTime.MaxValue?"-":t.ToUniversalTime().ToString("yyyy/MM/dd HH:mm:ss",Inv)+" UTC";}
        static string N(double v){return Math.Round(v).ToString("0",Inv);}
        static string P(double v){return (v*100).ToString("0.0",Inv);}
        static string Sec(double v){return v.ToString("0.000",Inv);}
        delegate double Metric(R26StatsTotals t);delegate string Format(R26StatsTotals t);delegate bool Filter(R26StatsTotals t);
        static R26StatsBoardGroup Rank(R26StatsAggregate a,string title,string[] headers,Metric order,Filter keep,bool ascending,params Format[] cells)
        {
            var g=new R26StatsBoardGroup{Title=title,Headers=headers};var list=new List<R26StatsTotals>();foreach(var t in a.Players.Values)if(keep==null||keep(t))list.Add(t);
            list.Sort(delegate(R26StatsTotals x,R26StatsTotals y){int c=ascending?order(x).CompareTo(order(y)):order(y).CompareTo(order(x));return c!=0?c:String.Compare(x.Name,y.Name,StringComparison.OrdinalIgnoreCase);});
            foreach(var t in list){if(g.Rows.Count>=MaxRows)break;var row=new string[cells.Length+1];row[0]=t.Name;for(int i=0;i<cells.Length;i++)row[i+1]=cells[i](t);g.Rows.Add(row);}
            return g;
        }
        static R26StatsBoard Board(R26StatsAggregate a,string id,string title,string emblem,string window)
        {
            var b=new R26StatsBoard{Id=id,Title=title,Emblem=emblem,Subtitle=window};
            b.Lines=new[]{"Start: "+Stamp(a.Start),"End: "+Stamp(a.End)};return b;
        }
        static double WeaponMetric(R26StatsTotals t,string cls,bool kills)
        {double v=0;foreach(var w in t.Weapons.Values)if(w.Class==cls||cls=="blade"&&w.Class=="fist")v+=kills?w.Kills:w.Damage;return v;}
        // The session card set, in the order players know from the community stat bot.
        public static List<R26StatsBoard> Session(R26StatsAggregate a,string window)
        {
            var list=new List<R26StatsBoard>();
            var reaper=Board(a,"reaper","Reaper Stats","reaper",window);
            reaper.Groups.Add(Rank(a,"Most Damage",new[]{"IGN","Dmg"},delegate(R26StatsTotals t){return t.DamageDealt;},null,false,delegate(R26StatsTotals t){return N(t.DamageDealt);}));
            reaper.Groups.Add(Rank(a,"Most Kills",new[]{"IGN","Kills"},delegate(R26StatsTotals t){return t.Kills;},null,false,delegate(R26StatsTotals t){return t.Kills.ToString(Inv);}));list.Add(reaper);
            var total=Board(a,"firearms","Total Firearm Stats","firearm",window);
            Metric fdmg=delegate(R26StatsTotals t){return WeaponMetric(t,"firearm",false);};
            Metric fshots=delegate(R26StatsTotals t){int n=0;foreach(var w in t.Weapons.Values)if(w.Class=="firearm")n+=w.Shots;return n;};
            Metric facc=delegate(R26StatsTotals t){int s=0,h=0;foreach(var w in t.Weapons.Values)if(w.Class=="firearm"){s+=w.Shots;h+=w.Hits;}return s>0?(double)h/s:0;};
            total.Groups.Add(Rank(a,null,new[]{"IGN","DMG"},fdmg,delegate(R26StatsTotals t){return fshots(t)>0||fdmg(t)>0;},false,delegate(R26StatsTotals t){return N(fdmg(t));}));
            total.Groups.Add(Rank(a,null,new[]{"IGN","Fired","Acc%"},facc,delegate(R26StatsTotals t){return fshots(t)>0;},false,delegate(R26StatsTotals t){return fshots(t).ToString("0",Inv);},delegate(R26StatsTotals t){return P(facc(t));}));
            if(total.RowCount>0)list.Add(total);
            foreach(string id in a.WeaponIds("firearm")){
                string wid=id;var b=Board(a,"weapon-"+wid,a.WeaponName(wid)+" Weapon Stats","firearm",window);
                Filter used=delegate(R26StatsTotals t){R26StatsWeapon w;return t.Weapons.TryGetValue(wid,out w)&&(w.Shots>0||w.Damage>0);};
                Metric dmg=delegate(R26StatsTotals t){R26StatsWeapon w;return t.Weapons.TryGetValue(wid,out w)?w.Damage:0;};
                Metric acc=delegate(R26StatsTotals t){R26StatsWeapon w;return t.Weapons.TryGetValue(wid,out w)?w.Accuracy:0;};
                b.Groups.Add(Rank(a,null,new[]{"IGN","DMG"},dmg,used,false,delegate(R26StatsTotals t){return N(dmg(t));}));
                b.Groups.Add(Rank(a,null,new[]{"IGN","Fired","Acc%"},acc,used,false,delegate(R26StatsTotals t){R26StatsWeapon w;t.Weapons.TryGetValue(wid,out w);return w==null?"0":w.Shots.ToString(Inv);},delegate(R26StatsTotals t){return P(acc(t));}));
                if(b.RowCount>0)list.Add(b);
            }
            AddPair(list,a,"nades","Nade Stats","grenade",window,"grenade");
            AddPair(list,a,"blades","Blade Stats","blade",window,"blade");
            var banana=Board(a,"banana","Stitch Stats","banana",window);
            banana.Groups.Add(Rank(a,"Fastest Rip",new[]{"IGN","sec"},delegate(R26StatsTotals t){return t.BananaFastest;},delegate(R26StatsTotals t){return t.BananaFastest>=0;},true,delegate(R26StatsTotals t){return Sec(t.BananaFastest);}));
            banana.Groups.Add(Rank(a,"Slowest Rip",new[]{"IGN","sec"},delegate(R26StatsTotals t){return t.BananaSlowest;},delegate(R26StatsTotals t){return t.BananaSlowest>=0;},false,delegate(R26StatsTotals t){return Sec(t.BananaSlowest);}));
            if(banana.RowCount>0)list.Add(banana);
            var nemesis=Board(a,"nemesis","Nemesis Stats","nemesis",window);var ng=new R26StatsBoardGroup{Headers=new[]{"IGN","Nemesis","Kills"},TextColumns=2};
            var rows=new List<KeyValuePair<string,KeyValuePair<string,int>>>();
            foreach(var v in a.Nemesis){string best=null;int most=0;foreach(var k in v.Value)if(k.Value>most||k.Value==most&&best!=null&&String.CompareOrdinal(k.Key,best)<0){best=k.Key;most=k.Value;}if(best!=null)rows.Add(new KeyValuePair<string,KeyValuePair<string,int>>(v.Key,new KeyValuePair<string,int>(best,most)));}
            rows.Sort(delegate(KeyValuePair<string,KeyValuePair<string,int>> x,KeyValuePair<string,KeyValuePair<string,int>> y){int c=y.Value.Value.CompareTo(x.Value.Value);return c!=0?c:String.Compare(x.Key,y.Key,StringComparison.OrdinalIgnoreCase);});
            foreach(var r in rows){if(ng.Rows.Count>=MaxRows)break;ng.Rows.Add(new[]{r.Key,r.Value.Key,r.Value.Value.ToString(Inv)});}
            nemesis.Groups.Add(ng);if(ng.Rows.Count>0)list.Add(nemesis);
            var medic=Board(a,"medic","Medic Stats","medic",window);
            medic.Groups.Add(Rank(a,"Best Medic",new[]{"IGN","Revives"},delegate(R26StatsTotals t){return t.RevivesGiven;},delegate(R26StatsTotals t){return t.RevivesGiven>0;},false,delegate(R26StatsTotals t){return t.RevivesGiven.ToString(Inv);}));
            medic.Groups.Add(Rank(a,"Needs A Medic",new[]{"IGN","Deaths"},delegate(R26StatsTotals t){return t.Deaths;},delegate(R26StatsTotals t){return t.Deaths>0;},false,delegate(R26StatsTotals t){return t.Deaths.ToString(Inv);}));
            if(medic.RowCount>0)list.Add(medic);
            var enemy=Board(a,"enemy-revives","Enemy Revives","revive",window);
            enemy.Groups.Add(Rank(a,"Enemy Revives",new[]{"IGN","Revives"},delegate(R26StatsTotals t){return t.EnemyRevives;},delegate(R26StatsTotals t){return t.EnemyRevives>0;},false,delegate(R26StatsTotals t){return t.EnemyRevives.ToString(Inv);}));
            enemy.Groups.Add(Rank(a,"Stolen Revives",new[]{"IGN","Revives"},delegate(R26StatsTotals t){return t.StolenRevives;},delegate(R26StatsTotals t){return t.StolenRevives>0;},false,delegate(R26StatsTotals t){return t.StolenRevives.ToString(Inv);}));
            if(enemy.RowCount>0)list.Add(enemy);
            var blood=Board(a,"first-blood","First Blood Stats","blood",window);
            blood.Groups.Add(Rank(a,"Meat Shield",new[]{"IGN","Dmg Taken"},delegate(R26StatsTotals t){return t.DamageTaken;},delegate(R26StatsTotals t){return t.DamageTaken>0;},false,delegate(R26StatsTotals t){return N(t.DamageTaken);}));
            blood.Groups.Add(Rank(a,"First Blood",new[]{"IGN","First Kills"},delegate(R26StatsTotals t){return t.FirstBloods;},delegate(R26StatsTotals t){return t.FirstBloods>0;},false,delegate(R26StatsTotals t){return t.FirstBloods.ToString(Inv);}));
            if(blood.RowCount>0)list.Add(blood);
            return list;
        }
        static void AddPair(List<R26StatsBoard> list,R26StatsAggregate a,string id,string title,string emblem,string window,string cls)
        {
            var b=Board(a,id,title,emblem,window);
            b.Groups.Add(Rank(a,"Most Damage",new[]{"IGN","Dmg"},delegate(R26StatsTotals t){return WeaponMetric(t,cls,false);},delegate(R26StatsTotals t){return WeaponMetric(t,cls,false)>0;},false,delegate(R26StatsTotals t){return N(WeaponMetric(t,cls,false));}));
            b.Groups.Add(Rank(a,"Most Kills",new[]{"IGN","Kills"},delegate(R26StatsTotals t){return WeaponMetric(t,cls,true);},delegate(R26StatsTotals t){return WeaponMetric(t,cls,true)>0;},false,delegate(R26StatsTotals t){return N(WeaponMetric(t,cls,true));}));
            if(b.RowCount>0)list.Add(b);
        }
        public static string Clock(double seconds){int s=(int)Math.Max(0,Math.Round(seconds));return (s/60).ToString(Inv)+":"+(s%60).ToString("00",Inv);}
        // The per-match card: final standings with the numbers the scoreboard leaves out.
        public static R26StatsBoard Match(R26StatsMatch m)
        {
            var b=new R26StatsBoard{Id="match",Title=Winner(m),Emblem="match"};
            b.Lines=new[]{m.MapName+"  |  "+m.ModeName+(m.Rounds>1?"  |  Round "+m.Round+"/"+m.Rounds:""),Clock(m.Duration)+"  |  "+R26StatsNames.Cause(m.EndCause)+"  |  "+Stamp(R26StatsJson.ParseUtc(m.EndedUtc))};
            var g=new R26StatsBoardGroup{Headers=new[]{"#","IGN","K","D","Dmg","Acc%","Rev"},TextColumns=2};
            foreach(var p in m.Players){if(g.Rows.Count>=MaxRows)break;g.Rows.Add(new[]{p.Placement.ToString(Inv),(m.Teams>0&&p.Team>=0?"T"+(p.Team+1)+" ":"")+p.Name,p.Kills.ToString(Inv),p.Deaths.ToString(Inv),N(p.DamageDealt),p.Shots>0?P(p.Accuracy):"-",p.RevivesGiven.ToString(Inv)});}
            b.Groups.Add(g);return b;
        }
        public static string Winner(R26StatsMatch m)
        {
            if(!m.Completed)return "Match Stopped";
            if(m.Teams>0){if(m.WinnerTeam>=0)return "Team "+(m.WinnerTeam+1)+" Wins";foreach(var t in m.TeamRows)if(t.Outcome=="draw")return "Draw";return "Match Over";}
            if(!String.IsNullOrEmpty(m.WinnerName))return m.WinnerName+" Wins";return m.Players.Count==1?(m.Players[0].Outcome=="win"?"Survived":"Match Over"):"Match Over";
        }
        // Highlights for the Discord embed and the in-game match detail: label -> text.
        public static List<KeyValuePair<string,string>> Highlights(R26StatsMatch m)
        {
            var h=new List<KeyValuePair<string,string>>();R26StatsPlayer dmg=null,medic=null,sharp=null;
            foreach(var p in m.Players){if(dmg==null||p.DamageDealt>dmg.DamageDealt)dmg=p;if(p.RevivesGiven>0&&(medic==null||p.RevivesGiven>medic.RevivesGiven))medic=p;if(p.Shots>=10&&(sharp==null||p.Accuracy>sharp.Accuracy))sharp=p;}
            foreach(var k in m.KillFeed)if(k.FirstBlood){h.Add(new KeyValuePair<string,string>("First Blood",m.NameOf(k.Killer)+" > "+m.NameOf(k.Victim)+" ("+R26StatsNames.Weapon(k.Weapon)+")"));break;}
            if(dmg!=null&&dmg.DamageDealt>0)h.Add(new KeyValuePair<string,string>("Most Damage",dmg.Name+"  "+N(dmg.DamageDealt)));
            if(sharp!=null)h.Add(new KeyValuePair<string,string>("Sharpshooter",sharp.Name+"  "+P(sharp.Accuracy)+"%"));
            if(medic!=null)h.Add(new KeyValuePair<string,string>("Best Medic",medic.Name+"  "+medic.RevivesGiven+" revive"+(medic.RevivesGiven==1?"":"s")));
            return h;
        }
        // ---------- session document ("ashfall.session/1") ----------
        public static string SessionJson(R26StatsAggregate a,string id,string name,string version)
        {
            var b=new StringBuilder();b.Append("{\n  \"schema\": \"ashfall.session/1\",\n  \"session_id\": ").Append(Q(id)).Append(",\n  \"name\": ").Append(Q(name)).Append(",\n  \"game_version\": ").Append(Q(version));
            b.Append(",\n  \"start_utc\": ").Append(Q(a.Start==DateTime.MaxValue?null:R26StatsJson.Utc(a.Start))).Append(",\n  \"end_utc\": ").Append(Q(a.End==DateTime.MinValue?null:R26StatsJson.Utc(a.End)));
            b.Append(",\n  \"matches\": [");for(int i=0;i<a.Matches.Count;i++)b.Append(i==0?"":",").Append(Q(a.Matches[i].MatchId));b.Append("],\n  \"players\": [");
            var names=new List<string>(a.Players.Keys);names.Sort(StringComparer.OrdinalIgnoreCase);
            for(int i=0;i<names.Count;i++){var t=a.Players[names[i]];b.Append(i==0?"\n":",\n").Append("    {\"name\": ").Append(Q(t.Name));
                b.Append(", \"matches\": ").Append(t.Matches).Append(", \"wins\": ").Append(t.Wins).Append(", \"kills\": ").Append(t.Kills).Append(", \"downs\": ").Append(t.Downs).Append(", \"deaths\": ").Append(t.Deaths).Append(", \"downed\": ").Append(t.Downed);
                b.Append(", \"damage_dealt\": ").Append(N(t.DamageDealt)).Append(", \"damage_taken\": ").Append(N(t.DamageTaken)).Append(", \"shots\": ").Append(t.Shots).Append(", \"hits\": ").Append(t.Hits).Append(", \"headshots\": ").Append(t.Headshots).Append(", \"accuracy\": ").Append(Math.Round(t.Accuracy,4).ToString(Inv));
                b.Append(", \"revives_given\": ").Append(t.RevivesGiven).Append(", \"revives_received\": ").Append(t.RevivesReceived).Append(", \"enemy_revives_given\": ").Append(t.EnemyRevives).Append(", \"stolen_revives\": ").Append(t.StolenRevives).Append(", \"first_bloods\": ").Append(t.FirstBloods);
                b.Append(", \"grenades_thrown\": ").Append(t.GrenadesThrown).Append(", \"bananas_peeled\": ").Append(t.BananasPeeled).Append(", \"banana_fastest_s\": ").Append(t.BananaFastest>=0?Sec(t.BananaFastest):"null").Append(", \"banana_slowest_s\": ").Append(t.BananaSlowest>=0?Sec(t.BananaSlowest):"null");
                string nem=null;int most=0;Dictionary<string,int> row;if(a.Nemesis.TryGetValue(t.Name,out row))foreach(var k in row)if(k.Value>most){most=k.Value;nem=k.Key;}
                b.Append(", \"nemesis\": ").Append(nem==null?"null":"{\"name\": "+Q(nem)+", \"kills\": "+most+"}");
                b.Append(", \"weapons\": [");bool first=true;foreach(var w in t.Weapons.Values){b.Append(first?"":", ").Append("{\"id\": ").Append(Q(w.Id)).Append(", \"name\": ").Append(Q(w.Name)).Append(", \"class\": ").Append(Q(w.Class)).Append(", \"shots\": ").Append(w.Shots).Append(", \"hits\": ").Append(w.Hits).Append(", \"headshots\": ").Append(w.Headshots).Append(", \"damage\": ").Append(N(w.Damage)).Append(", \"kills\": ").Append(w.Kills).Append("}");first=false;}
                b.Append("]}");}
            b.Append("\n  ]\n}\n");return b.ToString();
        }
        static string Q(string s){if(s==null)return "null";var b=new StringBuilder("\"");foreach(char c in s){if(c=='"'||c=='\\')b.Append('\\').Append(c);else if(c<32)b.Append("\\u").Append(((int)c).ToString("x4",Inv));else b.Append(c);}return b.Append('"').ToString();}
    }
}
