using System;using System.Collections.Generic;
namespace Ashfall.Integration.Playable.Stats
{
    // STATS: one round's accumulator. The LAN host feeds it from its authority points
    // (R26LanLobby.Stats.cs); offline play feeds it from local gameplay events (R26StatsRuntime).
    // Times are seconds on the caller's clock. Unity-free and C# 5.
    public sealed class R26StatsTracker
    {
        public const int Alive=0,Downed=1,Dead=2,Spectator=3;
        sealed class Shooter{internal readonly long[] Volleys=new long[32];internal readonly double[] Starts=new double[32];internal readonly bool[] Heads=new bool[32];internal int Next;}
        sealed class Life{internal int State=-1;internal double AliveSince=-1;internal string PendingWeapon;internal double PendingAt=-1;}
        public readonly string Key;public readonly double StartClock;public readonly DateTime StartUtc;
        readonly Dictionary<string,R26StatsPlayer> players=new Dictionary<string,R26StatsPlayer>(StringComparer.Ordinal);
        readonly List<string> order=new List<string>();
        readonly Dictionary<string,Shooter> shooters=new Dictionary<string,Shooter>(StringComparer.Ordinal);
        readonly Dictionary<string,Life> lives=new Dictionary<string,Life>(StringComparer.Ordinal);
        readonly List<R26StatsKill> kills=new List<R26StatsKill>();readonly List<R26StatsRevive> revives=new List<R26StatsRevive>();
        bool firstBlood;
        public bool Finished{get;private set;}
        public int Events{get;private set;}
        public R26StatsTracker(string key,double startClock,DateTime startUtc){Key=key;StartClock=startClock;StartUtc=startUtc;}
        double T(double now){return Math.Max(0,now-StartClock);}
        public R26StatsPlayer Join(string actor,string name,int team,bool host)
        {
            R26StatsPlayer p;if(!players.TryGetValue(actor,out p)){p=new R26StatsPlayer{Actor=actor};players.Add(actor,p);order.Add(actor);}
            if(!String.IsNullOrEmpty(name))p.Name=name;else if(p.Name==null)p.Name=actor;
            if(team>=-1)p.Team=team;p.Host|=host;return p;
        }
        public R26StatsPlayer Get(string actor){R26StatsPlayer p;return actor!=null&&players.TryGetValue(actor,out p)?p:null;}
        R26StatsPlayer Need(string actor){var p=Get(actor);return p??Join(actor,null,-2,false);}
        Life LifeOf(string actor){Life l;if(!lives.TryGetValue(actor,out l)){l=new Life();lives.Add(actor,l);}return l;}
        // One trigger pull, volley or rocket. Blocked shots count: the round was spent.
        public void Shot(string actor,string weapon,string cls)
        {
            if(Finished||actor==null)return;var p=Need(actor);p.Shots++;p.Weapon(weapon,cls).Shots++;Events++;
        }
        public void Thrown(string actor,string weapon)
        {
            if(Finished||actor==null)return;var p=Need(actor);p.GrenadesThrown++;p.Weapon(weapon,"grenade").Shots++;Events++;
        }
        // An applied loss. volley identifies the shot (id + launch time) so a shotgun volley or a
        // rocket that touches several targets or steps counts one hit. lethal: the target left Alive.
        public void Damage(double now,string attacker,string target,string weapon,string cls,long volley,double volleyStart,bool hasVolley,double shieldLoss,double healthLoss,bool head,bool allied,bool lethal,bool downed)
        {
            if(Finished||target==null)return;double amount=Math.Max(0,shieldLoss)+Math.Max(0,healthLoss);if(!(amount>0)&&!lethal)return;Events++;
            var victim=Need(target);
            if(weapon==null)weapon="unknown";if(cls==null)cls=R26StatsNames.WeaponClass(weapon);
            if(lethal){var life=LifeOf(target);life.PendingWeapon=weapon;life.PendingAt=now;}
            if(attacker==null)return;
            var a=Need(attacker);
            if(attacker==target){a.SelfDamage+=amount;if(lethal){a.Suicides++;kills.Add(new R26StatsKill{T=T(now),Killer=attacker,Victim=target,Weapon=weapon,Class=cls,Down=downed});}return;}
            victim.DamageTakenPlayers+=amount;
            if(allied){a.FriendlyDamage+=amount;if(lethal){a.TeamKills++;kills.Add(new R26StatsKill{T=T(now),Killer=attacker,Victim=target,Weapon=weapon,Class=cls,Down=downed,TeamKill=true});}return;}
            var w=a.Weapon(weapon,cls);a.DamageDealt+=amount;w.Damage+=amount;
            bool newHit=true,newHead=head;
            if(hasVolley){Shooter s;if(!shooters.TryGetValue(attacker,out s)){s=new Shooter();shooters.Add(attacker,s);}
                for(int i=0;i<s.Volleys.Length;i++)if(s.Volleys[i]==volley&&s.Starts[i]==volleyStart&&(s.Volleys[i]!=0||s.Starts[i]!=0)){newHit=false;newHead=head&&!s.Heads[i];s.Heads[i]|=head;break;}
                if(newHit){s.Volleys[s.Next]=volley;s.Starts[s.Next]=volleyStart;s.Heads[s.Next]=head;s.Next=(s.Next+1)%s.Volleys.Length;}}
            if(newHit){a.Hits++;w.Hits++;}if(newHead){a.Headshots++;w.Headshots++;}
            if(!lethal)return;
            a.Kills++;w.Kills++;if(downed){a.Downs++;w.Downs++;}if(head){a.HeadshotKills++;w.HeadshotKills++;}
            var k=new R26StatsKill{T=T(now),Killer=attacker,Victim=target,Weapon=weapon,Class=cls,Headshot=head,Down=downed};
            if(!firstBlood){firstBlood=true;k.FirstBlood=true;a.FirstBlood=true;}kills.Add(k);
        }
        // Accepted pool loss from any source, observed as a Health/Shield decrease within one life.
        public void PoolLoss(string actor,double amount){if(Finished||actor==null||!(amount>0))return;Need(actor).DamageTaken+=amount;}
        // Life transitions as observed from the authority. A loss to zero that no damage event
        // explained (zone, fall, map hazards) is recorded as an environment death.
        public void LifeChange(double now,string actor,int state,string environmentCause)
        {
            if(Finished||actor==null)return;var p=Need(actor);var life=LifeOf(actor);int before=life.State;if(before==state)return;life.State=state;
            if(before==Alive&&life.AliveSince>=0){p.TimeAlive+=Math.Max(0,now-life.AliveSince);life.AliveSince=-1;}
            if(state==Alive)life.AliveSince=now;
            if(before==Alive&&(state==Downed||state==Dead)){
                p.Deaths++;if(state==Downed)p.Downed++;Events++;
                bool explained=life.PendingWeapon!=null&&now-life.PendingAt<=1.0;
                if(!explained)kills.Add(new R26StatsKill{T=T(now),Killer=null,Victim=actor,Weapon=environmentCause??"environment",Class="environment",Down=state==Downed});
            }
            life.PendingWeapon=null;life.PendingAt=-1;
        }
        public int StateOf(string actor){Life l;return actor!=null&&lives.TryGetValue(actor,out l)?l.State:-1;}
        public void Revive(double now,string reviver,string target,bool enemy,bool stolen)
        {
            if(Finished||target==null)return;Events++;var t=Need(target);t.RevivesReceived++;if(enemy)t.EnemyRevivesReceived++;
            if(reviver!=null){var r=Need(reviver);r.RevivesGiven++;if(enemy)r.EnemyRevivesGiven++;if(stolen)r.StolenRevives++;}
            revives.Add(new R26StatsRevive{T=T(now),Reviver=reviver,Target=target,Enemy=enemy,Stolen=stolen});
        }
        public void Banana(string actor,double seconds)
        {
            if(Finished||actor==null||!(seconds>0)||seconds>120)return;var p=Need(actor);p.BananasPeeled++;Events++;
            if(p.BananaFastest<0||seconds<p.BananaFastest)p.BananaFastest=seconds;if(p.BananaSlowest<0||seconds>p.BananaSlowest)p.BananaSlowest=seconds;
        }
        public void SetScore(string actor,int score){var p=Get(actor);if(p!=null)p.Score=score;}
        // Closes the round. placements maps actor -> (rank, outcome 1/0/-1); null leaves ranks to kills/deaths.
        public R26StatsMatch Finish(double now,R26StatsMatch header,IDictionary<string,KeyValuePair<int,int>> placements)
        {
            var m=header;if(Finished)return null;Finished=true;
            foreach(var pair in lives){var l=pair.Value;var p=Get(pair.Key);if(p!=null&&l.State==Alive&&l.AliveSince>=0)p.TimeAlive+=Math.Max(0,now-l.AliveSince);}
            foreach(string actor in order)m.Players.Add(players[actor]);
            m.KillFeed.AddRange(kills);m.ReviveFeed.AddRange(revives);
            // Nemesis: the opponent who took this player out most often (credited kills only).
            foreach(var p in m.Players){
                var count=new Dictionary<string,int>(StringComparer.Ordinal);string best=null;int most=0;
                foreach(var k in kills)if(k.Victim==p.Actor&&k.Killer!=null&&k.Killer!=p.Actor&&!k.TeamKill){int c;count.TryGetValue(k.Killer,out c);count[k.Killer]=++c;if(c>most||c==most&&best!=null&&String.CompareOrdinal(k.Killer,best)<0){most=c;best=k.Killer;}}
                if(best!=null){p.NemesisActor=best;p.NemesisName=m.NameOf(best);p.NemesisKills=most;}
            }
            if(placements!=null)foreach(var p in m.Players){KeyValuePair<int,int> place;if(placements.TryGetValue(p.Actor,out place)){p.Placement=place.Key;p.Outcome=place.Value>0?"win":place.Value==0?"draw":"loss";}}
            if(placements==null||placements.Count==0){
                var ranked=new List<R26StatsPlayer>(m.Players);ranked.Sort(delegate(R26StatsPlayer a,R26StatsPlayer b){int c=b.Kills.CompareTo(a.Kills);if(c==0)c=a.Deaths.CompareTo(b.Deaths);if(c==0)c=b.DamageDealt.CompareTo(a.DamageDealt);return c!=0?c:String.CompareOrdinal(a.Actor,b.Actor);});
                for(int i=0;i<ranked.Count;i++){ranked[i].Placement=i+1;ranked[i].Outcome=i==0?"win":"loss";}
            }
            // Team rows.
            var teams=new SortedDictionary<int,R26StatsTeam>();
            foreach(var p in m.Players){if(p.Team<0)continue;R26StatsTeam t;if(!teams.TryGetValue(p.Team,out t)){t=new R26StatsTeam{Team=p.Team};teams.Add(p.Team,t);}t.Kills+=p.Kills;t.Damage+=p.DamageDealt;if(p.Outcome=="win")t.Outcome="win";else if(p.Outcome=="draw"&&t.Outcome!="win")t.Outcome="draw";}
            if(m.Teams>0)foreach(var t in teams.Values)m.TeamRows.Add(t);
            m.Players.Sort(delegate(R26StatsPlayer a,R26StatsPlayer b){int c=a.Placement.CompareTo(b.Placement);if(c==0)c=b.Kills.CompareTo(a.Kills);if(c==0)c=b.DamageDealt.CompareTo(a.DamageDealt);return c!=0?c:String.CompareOrdinal(a.Name??"",b.Name??"");});
            foreach(var p in m.Players)p.Weapons.Sort(delegate(R26StatsWeapon a,R26StatsWeapon b){int c=b.Damage.CompareTo(a.Damage);if(c==0)c=b.Shots.CompareTo(a.Shots);return c!=0?c:String.CompareOrdinal(a.Id,b.Id);});
            return m;
        }
    }
}
