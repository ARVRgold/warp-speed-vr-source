#if UNITY_6000_0_OR_NEWER
using System;using System.Collections.Generic;using System.IO;using System.Threading;using Ashfall.Core;using Ashfall.Modules.HealthStates;using Ashfall.Integration.Playable.Networking;using UnityEngine;using UnityEngine.Networking;
namespace Ashfall.Integration.Playable.Stats
{
    // STATS runtime: one DontDestroyOnLoad object, created without touching the shared loop files.
    //  - LAN: drains R24LanLobby finished documents (host-authoritative; guests get the host's copy).
    //  - Offline: tracks the local match from R23HandsWeapons events and the local Health snapshot.
    //  - Saves every document (R26StatsStore), renders cards and posts to Discord on one worker
    //    thread, and sends the outbox from the main thread with UnityWebRequest (never blocking).
    // Command line (rigs): -ashfallStatsRoot <dir>  -ashfallStatsConfig <discord.json>
    public sealed class R26StatsRuntime:MonoBehaviour
    {
        public static R26StatsRuntime Instance{get;private set;}
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot(){if(Instance!=null)return;var go=new GameObject("R26 Stats");DontDestroyOnLoad(go);go.AddComponent<R26StatsRuntime>();}
        R26StatsStore store;string configPath;R26StatsDiscordConfig config;DateTime configStamp;float nextConfigCheck,nextOutboxScan,nextFind;
        R23PlayableLoop loop;R24LanLobby boundLobby;string appliedSession;
        readonly List<R26StatsMatch> index=new List<R26StatsMatch>();bool indexLoaded;
        readonly object gate=new object();readonly Queue<Action> work=new Queue<Action>();readonly Queue<Action> done=new Queue<Action>();Thread worker;volatile bool quitting;
        byte[] fontBytes;R26StatsFont font;
        UnityWebRequest inflight;R26StatsDiscord.Job inflightJob;int pendingJobs,notifiedRevision=-1;
        public R26StatsStore.Session ActiveSession{get;private set;}
        public string DiscordStatus{get;private set;}public int DiscordPending{get{return pendingJobs+(inflight!=null?1:0);}}public bool DiscordConfigured{get{return config!=null&&config.Usable;}}
        public string LastError{get;private set;}public int Revision{get;private set;}public string LastSessionExport{get;private set;}
        public IList<R26StatsMatch> Index{get{return index.AsReadOnly();}}
        public bool Ready{get{return indexLoaded;}}
        public string Root{get{return store==null?null:store.Root;}}
        void Awake()
        {
            if(Instance!=null&&Instance!=this){Destroy(gameObject);return;}Instance=this;
            string root=R25NetBot.Arg("-ashfallStatsRoot");if(String.IsNullOrEmpty(root))root=Path.Combine(Application.persistentDataPath,"stats");
            store=new R26StatsStore(root);configPath=R25NetBot.Arg("-ashfallStatsConfig");if(String.IsNullOrEmpty(configPath))configPath=store.Path("discord.json");
            R26StatsNames.GameVersion=Application.version;R26StatsNames.Platform=Application.platform.ToString();
            R26StatsNames.WeaponNameLookup=delegate(string id){return HandsWeapons.R23HandsWeapons.WeaponDisplayName(id);};
            R26StatsNames.MapNameLookup=MapName;
            var font=Resources.Load<TextAsset>("R26StatsCardFont");fontBytes=font==null?null:font.bytes;
            worker=new Thread(Work){IsBackground=true,Name="R26 Stats"};worker.Start();
            Post(delegate{
                Directory.CreateDirectory(store.Root);var lines=store.ReadIndex();var session=store.ReadSession();int pending=R26StatsDiscord.Pending(store).Count;
                Main(delegate{index.Clear();index.AddRange(lines);indexLoaded=true;ActiveSession=session;pendingJobs=pending;Revision++;});
            });
            ReadConfig(true);Speed.SpeedModifierBus.OnKillConfirmed+=OnKill;Speed.SpeedModifierBus.OnPlayerDeath+=OnDeath;
            Debug.Log("SPEED STATS root="+store.Root+" discord="+(config==null?"none":config.Usable?"configured":"invalid-or-disabled"));
        }
        static string MapName(string id)
        {
            var loop=Instance==null?null:Instance.loop;if(loop!=null&&loop.Map!=null&&loop.Map.MapId==id&&!String.IsNullOrEmpty(loop.Map.Title))return loop.Map.Title;
            var choice=World.R23MapCatalog.Find(id);return choice==null?null:choice.Label;
        }
        void OnApplicationQuit(){quitting=true;lock(gate)Monitor.PulseAll(gate);}
        void OnDestroy(){Speed.SpeedModifierBus.OnKillConfirmed-=OnKill;Speed.SpeedModifierBus.OnPlayerDeath-=OnDeath;if(Instance==this){quitting=true;lock(gate)Monitor.PulseAll(gate);Instance=null;}if(inflight!=null){inflight.Dispose();inflight=null;}}
        // ---------- worker ----------
        void Post(Action a){lock(gate){work.Enqueue(a);Monitor.Pulse(gate);}}
        void Main(Action a){lock(gate)done.Enqueue(a);}
        void Work()
        {
            while(!quitting){Action a=null;lock(gate){while(work.Count==0&&!quitting)Monitor.Wait(gate);if(quitting)return;a=work.Dequeue();}
                try{a();}catch(Exception e){string message=e.GetType().Name+": "+e.Message;Main(delegate{LastError=message;Debug.LogWarning("SPEED STATS worker: "+message);});}}
        }
        R26StatsFont Font(){if(font==null&&fontBytes!=null)font=R26StatsFont.Load(fontBytes);return font;}
        /// <summary>The copy from the store never posts to Discord: names of other people would leave the headset without them knowing. Read on the main thread, used on both.</summary>
        public static bool StoreCopy{get;private set;}
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]static void WhichCopy(){StoreCopy=Application.identifier=="com.ingoldrecords.warpspeedvr";}
        void ReadConfig(bool force)
        {
            if(StoreCopy){config=null;DiscordStatus=null;return;}
            try{
                if(!File.Exists(configPath)){config=null;DiscordStatus="Discord: not configured";return;}
                var stamp=File.GetLastWriteTimeUtc(configPath);if(!force&&stamp==configStamp)return;configStamp=stamp;config=R26StatsDiscordConfig.Read(configPath);
                DiscordStatus=config==null?"Discord: config unreadable":config.Usable?"Discord: ready":config.Enabled?"Discord: webhook URL invalid":"Discord: disabled";
            }catch(Exception e){config=null;DiscordStatus="Discord: config unreadable ("+e.GetType().Name+")";}
        }
        // ---------- frame ----------
        void Update()
        {
            Action a;while(true){lock(gate){if(done.Count==0)break;a=done.Dequeue();}a();}
            if(loop==null&&Time.unscaledTime>=nextFind){nextFind=Time.unscaledTime+1;loop=FindAnyObjectByType<R23PlayableLoop>();}
            var lobby=loop==null||loop.LanSession==null?null:loop.LanSession.Lobby;
            if(lobby!=null){
                if(lobby!=boundLobby){boundLobby=lobby;appliedSession=null;}
                string session=ActiveSession==null?"":ActiveSession.Id;if(appliedSession!=session){appliedSession=session;if(ActiveSession==null)lobby.SetStatsSession(null,null,null);else lobby.SetStatsSession(ActiveSession.Id,ActiveSession.Name,ActiveSession.StartedUtc);}
                R26StatsMatch m;bool received;while(lobby.TryDequeueStatsMatch(out m,out received))Accept(m,lobby.OwnActor,received);
            }
            TickOffline(lobby);
            if(Time.unscaledTime>=nextConfigCheck){nextConfigCheck=Time.unscaledTime+10;ReadConfig(false);}
            TickOutbox();
            if(loop!=null&&loop.UI!=null&&notifiedRevision!=Revision){notifiedRevision=Revision;loop.UI.RefreshStatsPage();}
        }
        void Accept(R26StatsMatch m,string self,bool received)
        {
            var cfg=config;var f=Font();bool post=!received&&cfg!=null&&cfg.ShouldPost(m);bool cards=post&&cfg.AttachCards&&f!=null;string user=cfg==null?null:cfg.Username;
            Debug.Log("SPEED STATS match="+m.MatchId+" source="+(received?"host-copy":m.Source)+" players="+m.Players.Count+" kills="+m.KillFeed.Count+" completed="+m.Completed+" post="+post);
            Post(delegate{
                var line=store.Save(m,self);if(line==null)return;
                if(post){
                    string id=R26StatsStore.Safe(m.MatchId),json="ashfall-match-"+id+".json",csv="ashfall-match-"+id+".csv",png=cards?"ashfall-match-"+id+".png":null;
                    if(cards)R26StatsStore.WriteAtomic(store.Path("cards",id,png),R26StatsCards.Render(f,R26StatsBoards.Match(m),"WARP SPEED VR "+m.Version+"  |  "+m.MapName+"  |  match "+m.MatchId));
                    var job=new R26StatsDiscord.Job{Kind="match",Label=m.MatchId,Next=DateTime.UtcNow,PayloadJson=R26StatsDiscord.MatchPayload(m,user,json,csv,png)};
                    job.Files.Add(new R26StatsDiscord.Attachment{Name=json,Path="matches/"+id+".json",Type="application/json"});job.Files.Add(new R26StatsDiscord.Attachment{Name=csv,Path="matches/"+id+".csv",Type="text/csv"});
                    if(png!=null)job.Files.Add(new R26StatsDiscord.Attachment{Name=png,Path="cards/"+id+"/"+png,Type="image/png"});
                    R26StatsDiscord.Enqueue(store,job);
                }
                Main(delegate{index.Add(line);Revision++;if(post)pendingJobs++;});
            });
        }
        // ---------- sessions (a tournament night): host-started window, published as cards ----------
        public void StartSession(string name)
        {
            var now=DateTime.UtcNow;var s=new R26StatsStore.Session{Id=now.ToString("yyyyMMdd-HHmmss",System.Globalization.CultureInfo.InvariantCulture),Name=String.IsNullOrEmpty(name)?"Session "+now.ToString("yyyy-MM-dd HH:mm",System.Globalization.CultureInfo.InvariantCulture)+" UTC":name,StartedUtc=R26StatsJson.Utc(now)};
            ActiveSession=s;Revision++;Post(delegate{store.WriteSession(s);});
        }
        public int SessionMatchCount{get{if(ActiveSession==null)return 0;int n=0;foreach(var m in index)if(m.SessionId==ActiveSession.Id)n++;return n;}}
        public void EndSession(bool publish)
        {
            var s=ActiveSession;if(s==null)return;ActiveSession=null;Revision++;var cfg=config;var f=Font();
            Post(delegate{
                store.WriteSession(null);var matches=store.LoadSession(s.Id);if(matches.Count==0){Main(delegate{LastSessionExport="Session ended with no matches";Revision++;});return;}
                var agg=new R26StatsAggregate();foreach(var m in matches)agg.Add(m);string version=matches[matches.Count-1].Version;
                string id=R26StatsStore.Safe(s.Id),json="ashfall-session-"+id+".json",csv="ashfall-session-"+id+"-players.csv";
                R26StatsStore.WriteText(store.Path("sessions",json),R26StatsBoards.SessionJson(agg,s.Id,s.Name,version));
                var rows=new System.Text.StringBuilder(R26StatsCsv.PlayerHeader+"\r\n");foreach(var m in matches)foreach(string row in R26StatsCsv.PlayerRows(m))rows.Append(row).Append("\r\n");R26StatsStore.WriteText(store.Path("sessions",csv),rows.ToString());
                var boards=R26StatsBoards.Session(agg,s.Name);var cards=new List<string>();
                if(f!=null)for(int i=0;i<boards.Count;i++){string png="ashfall-session-"+id+"-"+(i+1).ToString("00")+"-"+boards[i].Id+".png";R26StatsStore.WriteAtomic(store.Path("cards",id,png),R26StatsCards.Render(f,boards[i],"WARP SPEED VR "+version+"  |  "+s.Name+"  |  "+matches.Count+(matches.Count==1?" match":" matches")));cards.Add(png);}
                int posted=0;
                if(publish&&cfg!=null&&cfg.Usable&&cfg.PostSessions){
                    var first=new List<string>{json,csv};int take=Math.Min(cards.Count,R26StatsDiscord.MaxFilesPerMessage-2);for(int i=0;i<take;i++)first.Add(cards[i]);
                    int rest=cards.Count-take,parts=1+(rest+R26StatsDiscord.MaxFilesPerMessage-1)/R26StatsDiscord.MaxFilesPerMessage;var start=DateTime.UtcNow;
                    for(int part=1,at=take;part<=parts;part++){
                        var files=part==1?first:cards.GetRange(at,Math.Min(R26StatsDiscord.MaxFilesPerMessage,cards.Count-at));if(part>1)at+=files.Count;
                        var job=new R26StatsDiscord.Job{Kind="session",Label=s.Id+"-"+part,Next=start.AddSeconds(part-1),PayloadJson=R26StatsDiscord.SessionPayload(agg,s.Name,version,cfg.Username,files,part,parts)};
                        foreach(string name in files)job.Files.Add(new R26StatsDiscord.Attachment{Name=name,Path=name.EndsWith(".png",StringComparison.Ordinal)?"cards/"+id+"/"+name:"sessions/"+name,Type=name.EndsWith(".png",StringComparison.Ordinal)?"image/png":name.EndsWith(".csv",StringComparison.Ordinal)?"text/csv":"application/json"});
                        R26StatsDiscord.Enqueue(store,job);posted++;
                    }
                }
                int jobs=posted;string summary=s.Name+": "+matches.Count+" matches, "+cards.Count+" cards"+(jobs>0?", "+jobs+" Discord post(s) queued":publish?", Discord not configured":"");
                Main(delegate{LastSessionExport=summary;pendingJobs+=jobs;Revision++;});
            });
        }
        public R26StatsMatch LoadMatch(string id){try{return store.Load(id);}catch(Exception e){LastError=e.GetType().Name+": "+e.Message;return null;}}
        // ---------- Discord sender ----------
        void TickOutbox()
        {
            if(inflight!=null){if(!inflight.isDone)return;Complete();return;}
            if(Time.unscaledTime<nextOutboxScan||config==null||!config.Usable)return;nextOutboxScan=Time.unscaledTime+3;
            if(Application.internetReachability==NetworkReachability.NotReachable){DiscordStatus="Discord: waiting for network";return;}
            var cfg=config;Post(delegate{
                var jobs=R26StatsDiscord.Pending(store);R26StatsDiscord.Job due=null;foreach(var j in jobs)if(j.Next<=DateTime.UtcNow){due=j;break;}
                byte[] body=null;string boundary="ashfall"+Guid.NewGuid().ToString("N");if(due!=null)body=R26StatsDiscord.Multipart(store,due,boundary);
                int count=jobs.Count;Main(delegate{pendingJobs=count;if(due!=null&&inflight==null&&config==cfg)Send(cfg,due,body,boundary);});
            });
        }
        void Send(R26StatsDiscordConfig cfg,R26StatsDiscord.Job job,byte[] body,string boundary)
        {
            string url=cfg.WebhookUrl+(cfg.WebhookUrl.IndexOf('?')>=0?"&":"?")+"wait=true";
            var request=new UnityWebRequest(url,"POST");request.uploadHandler=new UploadHandlerRaw(body);request.uploadHandler.contentType="multipart/form-data; boundary="+boundary;request.downloadHandler=new DownloadHandlerBuffer();request.timeout=45;
            inflight=request;inflightJob=job;request.SendWebRequest();DiscordStatus="Discord: sending "+job.Kind;
        }
        void Complete()
        {
            var request=inflight;var job=inflightJob;inflight=null;inflightJob=null;long code=request.responseCode;string text=request.downloadHandler==null?null:request.downloadHandler.text;var result=request.result;request.Dispose();
            bool sent=code>=200&&code<300;bool permanent=!sent&&code>=400&&code<500&&code!=408&&code!=429;double wait=code==429?R26StatsDiscord.RetryAfter(text,30):R26StatsDiscord.Backoff(job.Attempts+1);
            // Never log the URL or the response body: only the status.
            Debug.Log("SPEED STATS discord "+job.Kind+" "+job.Label+" http="+code+" result="+result+(sent?" sent":permanent?" rejected":" retry in "+Math.Round(wait)+"s"));
            DiscordStatus=sent?"Discord: posted "+job.Kind:permanent?"Discord: rejected (HTTP "+code+")":"Discord: retrying (HTTP "+code+")";
            nextOutboxScan=Time.unscaledTime+(sent?1.5f:3);
            Post(delegate{
                if(sent||permanent)R26StatsDiscord.Finish(store,job,sent,"http="+code);
                else{job.Attempts++;job.Next=DateTime.UtcNow.AddSeconds(wait);R26StatsDiscord.Enqueue(store,job);}
                int count=R26StatsDiscord.Pending(store).Count;Main(delegate{pendingJobs=count;Revision++;});
            });
        }
        // ---------- offline matches ----------
        R26StatsTracker offline;long offlineEpoch=-1;int offlineRound=-1;HandsWeapons.R23HandsWeapons hooked;int lastPeels;readonly Dictionary<string,int> takenOutBy=new Dictionary<string,int>(StringComparer.Ordinal);double peelBegan=-1;
        bool OfflineLive(R24LanLobby lobby){return lobby==null&&loop!=null&&loop.Gameplay!=null&&loop.MatchActive&&!loop.LanRoundBound&&loop.ActualMatchRules!=null;}
        double Now{get{return Time.realtimeSinceStartupAsDouble;}}
        void TickOffline(R24LanLobby lobby)
        {
            bool live=OfflineLive(lobby);
            if(offline!=null&&(!live||loop.MatchEpoch!=offlineEpoch||loop.MatchRound!=offlineRound)){FinishOffline();}
            if(!live)return;
            if(hooked!=loop.Gameplay)Hook(loop.Gameplay);
            if(offline==null){
                offlineEpoch=loop.MatchEpoch;offlineRound=loop.MatchRound;offline=new R26StatsTracker("offline:"+offlineEpoch+":"+offlineRound,Now,DateTime.UtcNow);
                offline.Join("player",R26PlayerName.Current,loop.LocalMatchTeam,true);takenOutBy.Clear();lastPeels=0;peelBegan=-1;
            }
            var h=loop.Gameplay.LocalMatchHealth;if(h!=null)offline.LifeChange(Now,"player",h.Life==LifeState.Alive?R26StatsTracker.Alive:h.Life==LifeState.Downed?R26StatsTracker.Downed:h.Life==LifeState.Dead?R26StatsTracker.Dead:R26StatsTracker.Spectator,"environment");
            var food=loop.Consumables;if(food!=null){int peels=food.PeelCount;if(peels>0&&lastPeels==0)peelBegan=Now;if(peelBegan>=0&&food.Phase==Ashfall.Modules.Pickups.Preparation.Consume){offline.Banana("player",Now-peelBegan);peelBegan=-1;}lastPeels=peels;}
        }
        void Hook(HandsWeapons.R23HandsWeapons g)
        {
            if(hooked!=null){hooked.AcceptedBallisticVolley-=OnVolley;hooked.AcceptedRocketLaunch-=OnRocket;hooked.TargetDamaged-=OnTarget;hooked.PlayerPoolLost-=OnLoss;}
            hooked=g;if(g==null)return;g.AcceptedBallisticVolley+=OnVolley;g.AcceptedRocketLaunch+=OnRocket;g.TargetDamaged+=OnTarget;g.PlayerPoolLost+=OnLoss;
        }
        // The offline scorer names every kill once: bots, wave bots and killstreak kills alike.
        void OnKill(string killer,string victim,Vector3 at,bool head)
        {
            if(killer!="player"||victim=="player"||offline==null||!OfflineLive(boundLobbyOrNull()))return;var p=offline.Get("player");if(p==null)return;
            var w=p.Weapon(loop.Gameplay.ActiveWeaponActionId??"unknown",null);p.Kills++;w.Kills++;if(head)p.HeadshotKills++;
        }
        void OnDeath(string who)
        {
            if(who!="player"||offline==null||loop==null||loop.OfflineScores==null)return;string by=loop.OfflineScores.LastKiller;Ashfall.Modules.Modes.ModeActor a;if(String.IsNullOrEmpty(by)||by=="player"||!loop.OfflineScores.TryGet(by,out a)||String.IsNullOrEmpty(a.Name))return;
            int n;takenOutBy.TryGetValue(a.Name,out n);takenOutBy[a.Name]=n+1;
        }
        void OnVolley(string profile,int side,Float3 origin,Float3[] rays){if(offline!=null&&OfflineLive(boundLobbyOrNull()))offline.Shot("player",profile,null);}
        void OnRocket(string profile,int side){if(offline!=null&&OfflineLive(boundLobbyOrNull()))offline.Shot("player","smaw","rocket");}
        void OnTarget(string id,bool head,float shield,float health)
        {
            if(offline==null||!OfflineLive(boundLobbyOrNull()))return;var p=offline.Get("player");if(p==null)return;string weapon=loop.Gameplay.ActiveWeaponActionId??"unknown";
            double amount=Math.Max(0,shield)+Math.Max(0,health);if(!(amount>0))return;var w=p.Weapon(weapon,null);p.DamageDealt+=amount;w.Damage+=amount;p.Hits++;w.Hits++;if(head){p.Headshots++;w.Headshots++;}
        }
        void OnLoss(float health,float shield){if(offline!=null&&OfflineLive(boundLobbyOrNull()))offline.PoolLoss("player",Math.Max(0,health)+Math.Max(0,shield));}
        R24LanLobby boundLobbyOrNull(){return loop==null||loop.LanSession==null?null:loop.LanSession.Lobby;}
        void FinishOffline()
        {
            var t=offline;offline=null;if(t==null||t.Finished)return;var rules=loop==null?null:loop.ActualMatchRules;var h=loop==null||loop.Gameplay==null?null:loop.Gameplay.LocalMatchHealth;
            bool dead=h!=null&&h.Life!=LifeState.Alive;double elapsed=Now-t.StartClock;bool timed=rules!=null&&rules.TimeLimit>0&&elapsed>=rules.TimeLimit-1;
            if(t.Events==0&&elapsed<10)return;
            bool isWaves=rules!=null&&rules.Mode=="waves";
            var m=new R26StatsMatch{Version=R26StatsNames.GameVersion,Platform=R26StatsNames.Platform,Source="offline",HostActor="player",HostName=R26PlayerName.Current,Room="Offline",
                MapId=loop!=null&&loop.Map!=null?loop.Map.MapId:null,Mode=rules==null?"offline":rules.Mode,Teams=isWaves?2:0,MaxPlayers=1,TimeLimit=rules==null?0:rules.TimeLimit,Rounds=rules==null?1:rules.Rounds,Round=isWaves?loop.WaveReached:offlineRound,
                FriendlyFire=rules!=null&&rules.FriendlyFire,DamageMultiplier=rules==null?1:rules.Damage,HeadshotMultiplier=rules==null?1:rules.Headshots,Zone=rules!=null&&rules.ZoneEnabled,
                StartedUtc=R26StatsJson.Utc(t.StartUtc),EndedUtc=R26StatsJson.Utc(DateTime.UtcNow),Duration=elapsed,EndCause=isWaves?(dead?"waves_defeat":"left_match"):dead?"solo_eliminated":timed?"time_limit":"left_match",Completed=dead||timed};
            m.MapName=R26StatsNames.Map(m.MapId);m.ModeName="Offline "+R26StatsNames.Mode(m.Mode,0);if(ActiveSession!=null){m.SessionId=ActiveSession.Id;m.SessionName=ActiveSession.Name;m.SessionStartedUtc=ActiveSession.StartedUtc;}
            // The match as it was scored; without one (left before it could be) staying alive is not a win.
            var end=loop==null?null:loop.LastOfflineEnding;if(end!=null&&(end.Epoch!=offlineEpoch||end.Round!=offlineRound))end=null;
            if(end!=null){m.Completed=end.Finished;if(!isWaves&&end.Finished)m.EndCause=timed?"time_limit":"score_limit";}
            int place=end==null?0:end.Placement,outcome=end==null||!end.Finished?-1:end.Win?1:end.Draw?0:-1;
            var places=new Dictionary<string,KeyValuePair<int,int>>{{"player",new KeyValuePair<int,int>(isWaves?1:place,outcome)}};var match=t.Finish(Now,m,places);if(match==null)return;
            var me=match.Players.Count>0?match.Players[0]:null;if(me!=null){if(end!=null&&end.Kills>me.Kills)me.Kills=end.Kills;foreach(var pair in takenOutBy)if(pair.Value>me.NemesisKills){me.NemesisName=pair.Key;me.NemesisKills=pair.Value;}}
            match.MatchId=t.StartUtc.ToString("yyyyMMdd-HHmmss",System.Globalization.CultureInfo.InvariantCulture)+"-offline";if(end!=null&&end.Finished)match.WinnerName=end.Winner;
            Accept(match,"player",false);
        }
    }
}
#endif
