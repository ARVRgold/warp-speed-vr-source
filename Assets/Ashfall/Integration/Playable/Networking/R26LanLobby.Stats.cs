using System;using System.Collections.Generic;using System.IO;using System.Text;using Ashfall.Modules.HealthStates;using Ashfall.Modules.Networking;using Ashfall.Modules.Pickups;using Ashfall.Modules.Sessions;using Ashfall.Integration.Playable.Stats;
namespace Ashfall.Integration.Playable.Networking
{
    // STATS (r24): host-authoritative per-round stats. The hooks are partial calls declared in
    // R24LanLobby.Rounds.cs, so the LAN harness (which does not list this file) compiles them out.
    //  - StatsShot/StatsLaunch: every accepted volley, rocket, shell and grenade launch.
    //  - StatsBefore/StatsAfter: around each ApplyCombatDamageAt caller (bullets, blasts, melee).
    //  - TickStats: polls host Health (life transitions, pool losses), revive cues/holds and peels.
    //  - StatsRoundEnd: RecordRoundEnd, the single funnel for every round end and abort.
    // Guests receive their copy of the finished document as reliable ClockFeature pages that
    // start with an 8-byte NaN marker; a genuine clock reply always starts with a finite double.
    public sealed partial class R24LanLobby
    {
        sealed class StatsHealth{internal long Revision,LifeGeneration;internal LifeState Life;internal float Health,Shield;}
        sealed class StatsPeel{internal string Food;internal double Began=-1;}
        static readonly byte[] StatsMarker={0x41,0x53,0x54,0x41,0x54,0x53,0xF8,0x7F};
        const int StatsChunk=480,StatsPagesPerTick=4,StatsMaxPages=400;
        R26StatsTracker statsRound;long statsDoneEpoch=-1,statsHealthSequence=-1,statsSequence;int statsFallDeaths;
        readonly Dictionary<string,StatsHealth> statsHealth=new Dictionary<string,StatsHealth>(StringComparer.Ordinal);
        readonly Dictionary<string,double> statsCues=new Dictionary<string,double>(StringComparer.Ordinal);
        readonly Dictionary<string,string> statsHolds=new Dictionary<string,string>(StringComparer.Ordinal);
        readonly Dictionary<string,StatsPeel> statsPeels=new Dictionary<string,StatsPeel>(StringComparer.Ordinal);
        readonly Dictionary<string,Queue<byte[]>> statsPages=new Dictionary<string,Queue<byte[]>>(StringComparer.Ordinal);
        readonly Queue<R26StatsMatch> statsReady=new Queue<R26StatsMatch>();readonly Queue<bool> statsReadyReceived=new Queue<bool>();
        HealthSnapshot statsBefore;string statsBeforeTarget;readonly List<string> statsRevived=new List<string>(),statsRevivers=new List<string>();
        long statsIncomingKey;byte[][] statsIncoming;int statsIncomingCount;
        string statsSessionId,statsSessionName,statsSessionStarted;
        public int StatsMatchesFinished{get;private set;}public int StatsPagesSent{get;private set;}public int StatsPagesReceived{get;private set;}public string LastStatsFailure{get;private set;}
        // Host session window (a tournament night): stamped into every document until cleared.
        public void SetStatsSession(string id,string name,string startedUtc){Check();statsSessionId=id;statsSessionName=name;statsSessionStarted=startedUtc;}
        public bool TryDequeueStatsMatch(out R26StatsMatch match,out bool received)
        {Check();received=false;match=null;if(statsReady.Count==0)return false;match=statsReady.Dequeue();received=statsReadyReceived.Dequeue();return true;}
        public bool StatsTracking{get{return statsRound!=null&&!statsRound.Finished;}}
        void EnqueueStats(R26StatsMatch match,bool received){while(statsReady.Count>=8){statsReady.Dequeue();statsReadyReceived.Dequeue();}statsReady.Enqueue(match);statsReadyReceived.Enqueue(received);}
        static int StatsLife(LifeState life){return life==LifeState.Alive?R26StatsTracker.Alive:life==LifeState.Downed?R26StatsTracker.Downed:life==LifeState.Dead?R26StatsTracker.Dead:R26StatsTracker.Spectator;}
        // Stats must never disturb the authority: every hook swallows and records its own failure.
        void StatsFault(Exception e){LastStatsFailure=e.GetType().Name+": "+e.Message;StatsFaults++;}
        public int StatsFaults{get;private set;}
        partial void TickStats()
        {
            if(State!=R24LanLobbyState.Hosting){if(statsPages.Count>0)statsPages.Clear();return;}
            try{
                FlushStatsPages();
                if(!CombatLive||hostHealth==null)return;
                if(statsRound==null||statsRound.Finished){if(statsDoneEpoch==Epoch)return;BeginStatsRound();}
                PollStats(false);
            }catch(Exception e){StatsFault(e);}
        }
        void BeginStatsRound()
        {
            double start=roundStartsAt>0?Math.Min(roundStartsAt,clock.Now):clock.Now;
            statsRound=new R26StatsTracker(Epoch+":"+roundNumber,start,DateTime.UtcNow.AddSeconds(-(clock.Now-start)));statsDoneEpoch=Epoch;
            statsHealth.Clear();statsHolds.Clear();statsPeels.Clear();statsCues.Clear();foreach(var cue in rescueCues)statsCues[cue.Key]=cue.Value;
            statsFallDeaths=RemoteFallDeaths;statsHealthSequence=-1;
            foreach(var member in sessions.CaptureMembers())if(member.Life!=SessionLife.Spectator)statsRound.Join(member.ActorId,member.Name,member.Team,member.ActorId==OwnActor);
        }
        void PollStats(bool force)
        {
            var t=statsRound;if(t==null||t.Finished||hostHealth==null)return;double now=clock.Now;
            var revived=statsRevived;revived.Clear();
            if(force||statsHealthSequence!=healthStateSequence){
                statsHealthSequence=healthStateSequence;string environment=RemoteFallDeaths!=statsFallDeaths?"fall":"environment";statsFallDeaths=RemoteFallDeaths;
                foreach(var member in sessions.CaptureMembers()){
                    if(member.Life==SessionLife.Spectator)continue;var h=hostHealth.Read(member.CanonicalActorId);if(h==null)continue;
                    if(t.Get(member.ActorId)==null)t.Join(member.ActorId,member.Name,member.Team,member.ActorId==OwnActor);
                    StatsHealth prior;
                    if(!statsHealth.TryGetValue(member.ActorId,out prior)){statsHealth[member.ActorId]=new StatsHealth{Revision=h.Revision,LifeGeneration=h.LifeGeneration,Life=h.Life,Health=h.Health,Shield=h.Shield};t.LifeChange(now,member.ActorId,StatsLife(h.Life),null);continue;}
                    if(prior.Revision==h.Revision)continue;
                    if(prior.LifeGeneration==h.LifeGeneration)t.PoolLoss(member.ActorId,Math.Max(0,prior.Health-h.Health)+Math.Max(0,prior.Shield-h.Shield));
                    if(prior.Life!=h.Life){t.LifeChange(now,member.ActorId,StatsLife(h.Life),environment);if(prior.Life==LifeState.Downed&&h.Life==LifeState.Alive)revived.Add(member.ActorId);}
                    prior.Revision=h.Revision;prior.LifeGeneration=h.LifeGeneration;prior.Life=h.Life;prior.Health=h.Health;prior.Shield=h.Shield;
                }
            }
            // Revivers: CompleteRescue stamps rescueCues[reviver]=now for paddles and nearby holds alike.
            var revivers=statsRevivers;revivers.Clear();
            foreach(var cue in rescueCues){double seen;if(!statsCues.TryGetValue(cue.Key,out seen)||cue.Value>seen)revivers.Add(cue.Key);statsCues[cue.Key]=cue.Value;}
            foreach(string target in revived){
                string reviver=null;foreach(string r in revivers){string held;if(statsHolds.TryGetValue(r,out held)&&held==target){reviver=r;break;}}
                if(reviver==null&&revivers.Count>0)reviver=revivers[0];if(reviver!=null)revivers.Remove(reviver);
                bool stolen=false;foreach(var hold in statsHolds)if(hold.Value==target&&hold.Key!=reviver){stolen=true;break;}
                var a=reviver==null?null:sessions.Get(reviver);var b=sessions.Get(target);bool enemy=a!=null&&b!=null&&roundRules!=null&&roundRules.Teams>0&&a.Team!=b.Team;
                t.Revive(now,reviver,target,enemy,stolen&&reviver!=null);
            }
            statsHolds.Clear();foreach(var hold in rescueHolds)if(hold.Value!=null&&hold.Value.Target!=null)statsHolds[hold.Key]=hold.Value.Target;
            // Banana peel: from the first accepted peel grab (PeelActive) to the Consume phase.
            foreach(var pair in foodPreparations){
                var prep=pair.Value;R24LanFoodState food;if(prep==null||prep.State==null||!foods.TryGetValue(prep.Id,out food)||food.Kind!="banana")continue;
                StatsPeel peel;if(!statsPeels.TryGetValue(pair.Key,out peel)||peel.Food!=prep.Id){peel=new StatsPeel{Food=prep.Id};statsPeels[pair.Key]=peel;}
                if(peel.Began<0&&(prep.State.PeelActive||prep.State.Peels>0)&&prep.State.Phase!=Preparation.Consume)peel.Began=now;
                if(peel.Began>=0&&prep.State.Phase==Preparation.Consume){t.Banana(pair.Key,now-peel.Began);peel.Began=-2;}
            }
        }
        partial void StatsShot(string actor,string weapon,string mount)
        {try{if(statsRound!=null&&!statsRound.Finished&&CombatLive)statsRound.Shot(actor,mount!=null?"mounted_gun":weapon,mount!=null?"vehicle":null);}catch(Exception e){StatsFault(e);}}
        partial void StatsLaunch(string actor,string kind)
        {
            if(statsRound==null||statsRound.Finished||!CombatLive||kind==null)return;
            try{
                if(HandsWeapons.R33StageRound.Is(kind)){StatsShot(actor,kind,null);return;}
                if(R24LanLoadout.IsExplosiveLauncher(kind)||kind=="shell"){string weapon=R26StatsNames.ProjectileWeapon(kind);statsRound.Shot(actor,weapon,R26StatsNames.WeaponClass(weapon));return;}
                if(kind=="frag"||kind=="zone")statsRound.Thrown(actor,R26StatsNames.ProjectileWeapon(kind));else{var p=statsRound.Get(actor);if(p!=null)p.GrenadesThrown++;}
            }catch(Exception e){StatsFault(e);}
        }
        partial void StatsBefore(string target)
        {statsBeforeTarget=target;statsBefore=null;if(statsRound==null||statsRound.Finished)return;try{var t=target==null||hostHealth==null?null:sessions.Get(target);statsBefore=t==null?null:hostHealth.Read(t.CanonicalActorId);}catch(Exception e){StatsFault(e);}}
        partial void StatsAfter(string attacker,string target,string weapon,long volley,double start,bool hasVolley,int marker,int launchTeam,bool applied)
        {
            var before=statsBefore;statsBefore=null;if(!applied||before==null||statsBeforeTarget!=target||hostHealth==null)return;
            try{var t=sessions.Get(target);var after=t==null?null:hostHealth.Read(t.CanonicalActorId);StatsApplied(attacker,target,weapon,volley,start,hasVolley,marker,launchTeam,before,after);}catch(Exception e){StatsFault(e);}
        }
        partial void StatsMelee(string attacker,string target,string kind,HealthSnapshot before,HealthSnapshot after)
        {try{StatsApplied(attacker,target,kind=="blade"?"blade":"fist",0,0,false,1,int.MinValue,before,after);}catch(Exception e){StatsFault(e);}}
        void StatsApplied(string attacker,string target,string weapon,long volley,double start,bool hasVolley,int marker,int launchTeam,HealthSnapshot before,HealthSnapshot after)
        {
            if(before==null||after==null||statsRound==null||statsRound.Finished||roundRules==null)return;
            var a=sessions.Get(attacker);var t=sessions.Get(target);if(t==null)return;
            bool allied=attacker!=target&&(launchTeam==int.MinValue?Allied(a,t,roundRules.Teams):roundRules.Teams>0&&t.Team==launchTeam);
            if(weapon=="blade"){EquippedWeapon e;weapon=equipment.TryGetValue(attacker,out e)&&e!=null&&!String.IsNullOrEmpty(e.Id)?e.Id:"blade";}
            else if(weapon=="zone"||weapon=="shell")weapon=R26StatsNames.ProjectileWeapon(weapon);
            bool lethal=before.Life==LifeState.Alive&&after.Life!=LifeState.Alive;
            statsRound.Damage(clock.Now,a==null?null:attacker,target,weapon,R26StatsNames.WeaponClass(weapon),volley,start,hasVolley,before.Shield-after.Shield,before.Health-after.Health,marker==2,allied,lethal,after.Life==LifeState.Downed);
        }
        static bool StatsNaturalEnd(string cause){return cause=="time_limit"||cause=="team_wipe"||cause=="last_side"||cause=="score_limit"||cause=="host_end_button"||cause=="waves_defeat";}
        partial void StatsRoundEnd(string cause)
        {
            var t=statsRound;if(State!=R24LanLobbyState.Hosting||t==null||t.Finished||roundRules==null)return;
            try{
                PollStats(true);
                bool completed=StatsNaturalEnd(cause);if(!completed&&t.Events==0){statsRound=null;return;}
                double start=t.StartClock,now=clock.Now;var m=new R26StatsMatch();
                m.Version=R26StatsNames.GameVersion;m.Platform=R26StatsNames.Platform;m.Source="lan_host";m.HostActor=OwnActor;m.HostName=displayName;m.Room=RoomName;
                m.SessionId=statsSessionId;m.SessionName=statsSessionName;m.SessionStartedUtc=statsSessionStarted;
                m.MapId=MapId;m.MapName=R26StatsNames.Map(MapId);m.Mode=roundRules.Mode;m.ModeName=R26StatsNames.Mode(roundRules.Mode,roundRules.Teams);
                m.Teams=roundRules.Teams;m.MaxPlayers=roundRules.MaxPlayers;m.TimeLimit=roundRules.TimeLimit;m.ScoreLimit=roundRules.ScoreLimit;m.Rounds=roundRules.Rounds;m.Round=roundRules.Mode=="waves"?Math.Max(1,HostWaveReached):roundNumber;
                m.FriendlyFire=roundRules.FriendlyFire;m.EnemyRevive=roundRules.EnemyRevive;m.DamageMultiplier=roundRules.Damage;m.HeadshotMultiplier=roundRules.Headshots;m.Zone=roundRules.ZoneEnabled;
                m.StartedUtc=R26StatsJson.Utc(t.StartUtc);m.EndedUtc=R26StatsJson.Utc(DateTime.UtcNow);m.Duration=Math.Max(0,now-start);m.EndCause=cause;m.Completed=completed;
                var placements=new Dictionary<string,KeyValuePair<int,int>>(StringComparer.Ordinal);R26MatchEndResults results=null;
                if(completed&&hostHealth!=null){try{results=CaptureMatchEnd();}catch(InvalidOperationException){results=null;}}
                if(results!=null){foreach(var row in results.Rows){placements[row.Actor]=new KeyValuePair<int,int>(row.Rank,row.Outcome);var p=t.Get(row.Actor);if(p!=null){p.Score=row.Score;if(!String.IsNullOrEmpty(row.Name))p.Name=row.Name;}}
                    if(results.Teams&&results.WinningTeam>=0)m.WinnerTeam=results.WinningTeam;m.WinnerName=results.WinnerName;}
                var match=t.Finish(now,m,placements.Count>0?placements:null);statsRound=null;if(match==null)return;
                if(match.WinnerName==null&&m.Teams==0)foreach(var p in match.Players)if(p.Placement==1&&p.Outcome=="win"){match.WinnerName=p.Name;break;}
                foreach(var row in match.TeamRows){if(results!=null)foreach(var r in results.Rows)if(r.Team==row.Team){row.Score=r.TeamScore;break;}}
                match.MatchId=StatsMatchId(t.StartUtc);
                StatsMatchesFinished++;EnqueueStats(match,false);QueueStatsPages(match);
            }catch(Exception e){StatsFault(e);statsRound=null;}
        }
        string StatsMatchId(DateTime startUtc)
        {
            unchecked{uint h=2166136261;foreach(char c in (SessionId??"")+"/"+Epoch+"/"+roundNumber+"/"+OwnActor+"/"+startUtc.Ticks){h^=c;h*=16777619;}
                return startUtc.ToString("yyyyMMdd-HHmmss",System.Globalization.CultureInfo.InvariantCulture)+"-"+h.ToString("x8");}
        }
        // ---------- guest copies ----------
        void QueueStatsPages(R26StatsMatch match)
        {
            string json=R26StatsJson.Write(match,false);byte[] bytes=Utf8.GetBytes(json);
            if((bytes.Length+StatsChunk-1)/StatsChunk>StatsMaxPages){match.KillFeed.Clear();match.ReviveFeed.Clear();bytes=Utf8.GetBytes(R26StatsJson.Write(match,false));}
            int pages=(bytes.Length+StatsChunk-1)/StatsChunk;if(pages<1||pages>StatsMaxPages){LastStatsFailure="stats-document-too-large";return;}
            long key=0;unchecked{foreach(char c in match.MatchId)key=key*1099511628211L^c;}
            var payloads=new List<byte[]>();
            for(int i=0;i<pages;i++){int count=Math.Min(StatsChunk,bytes.Length-i*StatsChunk);var payload=new byte[20+count];Buffer.BlockCopy(StatsMarker,0,payload,0,8);
                Buffer.BlockCopy(BitConverter.GetBytes(key),0,payload,8,8);payload[16]=(byte)(pages&255);payload[17]=(byte)(pages>>8);payload[18]=(byte)(i&255);payload[19]=(byte)(i>>8);Buffer.BlockCopy(bytes,i*StatsChunk,payload,20,count);payloads.Add(payload);}
            foreach(var peer in peers)if(peer.Value.Admitted&&match.Player(peer.Value.Actor)!=null){Queue<byte[]> q;if(!statsPages.TryGetValue(peer.Key,out q)){q=new Queue<byte[]>();statsPages[peer.Key]=q;}foreach(var p in payloads)q.Enqueue(p);while(q.Count>StatsMaxPages*2)q.Dequeue();}
        }
        // Frames are built at send time with the current epoch, so a page that waits out a map
        // transition is not dropped as a stale-epoch clock frame on the guest.
        void FlushStatsPages()
        {
            if(statsPages.Count==0)return;List<string> done=null;
            foreach(var pair in statsPages){
                Peer peer;if(!peers.TryGetValue(pair.Key,out peer)||!peer.Admitted){if(done==null)done=new List<string>();done.Add(pair.Key);continue;}
                int budget=StatsPagesPerTick;while(pair.Value.Count>0&&budget-->0){if(!Send(pair.Key,Packet(PacketKind.Snapshot,ClockFeature,OwnActor,pair.Value.Peek(),checked(++statsSequence))))break;pair.Value.Dequeue();StatsPagesSent++;}
                if(pair.Value.Count==0){if(done==null)done=new List<string>();done.Add(pair.Key);}
            }
            if(done!=null)foreach(string id in done)statsPages.Remove(id);
        }
        partial void ReadStatsPage(Packet packet,ref bool handled)
        {
            var p=packet.Payload;if(p==null||p.Length<21)return;for(int i=0;i<8;i++)if(p[i]!=StatsMarker[i])return;handled=true;
            if(State!=R24LanLobbyState.Connected)return;
            long key=BitConverter.ToInt64(p,8);int total=p[16]|p[17]<<8,index=p[18]|p[19]<<8;if(total<1||total>StatsMaxPages||index>=total)return;
            if(statsIncoming==null||statsIncomingKey!=key||statsIncoming.Length!=total){statsIncoming=new byte[total][];statsIncomingKey=key;statsIncomingCount=0;}
            if(statsIncoming[index]==null){var chunk=new byte[p.Length-20];Buffer.BlockCopy(p,20,chunk,0,chunk.Length);statsIncoming[index]=chunk;statsIncomingCount++;StatsPagesReceived++;}
            if(statsIncomingCount<total)return;
            var parts=statsIncoming;statsIncoming=null;statsIncomingCount=0;
            try{using(var s=new MemoryStream()){foreach(var part in parts)s.Write(part,0,part.Length);var match=R26StatsJson.ReadMatch(Utf8.GetString(s.ToArray()));EnqueueStats(match,true);}}
            catch(Exception e){StatsFault(e);}
        }
    }
}
