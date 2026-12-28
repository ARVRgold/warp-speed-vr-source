using System;using System.IO;using Ashfall.Modules.Networking;using Ashfall.Modules.Sessions;
using Ashfall.Modules.HealthStates;
namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanLobby
    {
        const string ClockFeature="playable.clock/1";readonly R24LanHostClock hostClock=new R24LanHostClock();double nextClockQuery,lastClockQuery=-1;int shownCountdown=-1;
        public bool ClockSynchronized{get{return State==R24LanLobbyState.Hosting||hostClock.Synchronized;}}
        public double ClockRoundTrip{get{return State==R24LanLobbyState.Hosting?0:hostClock.RoundTrip;}}
        public double EstimatedHostTime{get{return State==R24LanLobbyState.Hosting?clock.Now:hostClock.Now(clock.Now);}}
        public double RoundCountdown{get{return SelectedMap==null||!SelectedMap.Active||SelectedMap.Rules==null?0:Math.Max(0,SelectedMap.StartsAt-EstimatedHostTime);}}
        public double RoundElapsed{get{if(SelectedMap==null||!SelectedMap.Active||SelectedMap.Rules==null)return 0;double value=Math.Max(0,EstimatedHostTime-SelectedMap.StartsAt);return SelectedMap.Rules.TimeLimit>0?Math.Min(SelectedMap.Rules.TimeLimit,value):value;}}
        public bool CanEditRoomTeams{get{return State==R24LanLobbyState.Hosting&&MapStage==SessionStage.Lobby&&(SelectedMap==null||SelectedMap.Home);}}
        // Warm-up rules the host can change live without restarting the room: team count/mode (room lobby only)
        // plus the tunables that shape combat and the clock (any warm-up, lobby or warm-up world). They ride the
        // existing map-state rule payload to guests; a match start still carries the full rule set.
        static readonly string[] WarmupTunables=Match.R24PlayableMatchRules.WarmupLiveKeys;
        public bool CanEditWarmupRules{get{return State==R24LanLobbyState.Hosting&&roundRules==null&&warmupRules!=null&&!roundResults;}}
        public bool HostSetRoomTeamCount(Match.R24PlayableMatchRules rules)
        {
            Check();if(rules==null||!CanEditRoomTeams&&!CanEditWarmupRules)return false;
            bool teamsChanged=CanEditRoomTeams&&(warmupRules.Teams!=rules.Teams||warmupRules.Mode!=rules.Mode),tunedChanged=false;
            if(CanEditWarmupRules)foreach(string key in WarmupTunables)if(!Equals(warmupRules.ReadSourceValue(key),rules.ReadSourceValue(key)))tunedChanged=true;
            if(!teamsChanged&&!tunedChanged)return true;
            var values=new System.Collections.Generic.Dictionary<string,object>();
            foreach(string key in Match.R24PlayableMatchRules.SourceKeys)values[key]=warmupRules.ReadSourceValue(key);
            if(teamsChanged){values["teams"]=rules.Teams;values["mode"]=rules.Mode;}
            if(tunedChanged)foreach(string key in WarmupTunables)values[key]=rules.ReadSourceValue(key);
            var updated=Match.R24PlayableMatchRules.FromSourceValues(values,delegate(string id){return id==MapId;});
            if(teamsChanged&&!sessions.SetLobbyTeams(LifecycleContext(),updated.Teams,null,-1).Accepted)return false;
            bool dualChanged=warmupRules.DualWield!=updated.DualWield;
            if(dualChanged&&!updated.DualWield)foreach(var held in equipment.Values)held.Other=null;
            warmupRules=updated;
            if(teamsChanged)sessionTeams=updated.Teams;
            if(teamsChanged||dualChanged&&SelectedMap==null)PublishRoster();
            if(tunedChanged&&SelectedMap!=null&&SelectedMap.Rules==null)PublishMapState(SelectedMap.Active,SelectedMap.Cancelled);
            return true;
        }
        public bool HostAssignRoomTeam(string actor,int team)
        {
            Check();if(!CanEditRoomTeams||String.IsNullOrEmpty(actor)||!sessions.SetLobbyTeams(LifecycleContext(),warmupRules.Teams,actor,team).Accepted)return false;
            PublishRoster();return true;
        }
        void TickRoundClock()
        {
            if(State==R24LanLobbyState.Connected&&clock.Now>=nextClockQuery){nextClockQuery=clock.Now+1;lastClockQuery=clock.Now;SendPresence(serverPeer,Packet(PacketKind.Delta,ClockFeature,OwnActor,MakeClockRequest(lastClockQuery),0));}
            if(SelectedMap!=null&&SelectedMap.Active&&SelectedMap.Rules!=null){int countdown=(int)Math.Ceiling(RoundCountdown);if(countdown!=shownCountdown){shownCountdown=countdown;Dirty(SelectedMap.Results?"LAN MATCH RESULTS":countdown>0?"LAN ROUND STARTS IN "+countdown:"LAN ROUND "+SelectedMap.Round+" / "+SelectedMap.Rules.Rounds);}}
        }
        void ReadClockRequest(Peer peer,Packet packet)
        {
            if(packet.Payload.Length!=10)return;
            double sent=BitConverter.ToDouble(packet.Payload,0);
            ushort ping=BitConverter.ToUInt16(packet.Payload,8);
            if(!Finite(sent)||sent<0||ping>5000&&ping!=UnknownPing)return;
            var previous=peerPings.ContainsKey(peer.Actor)?ReadPlayerPing(peer.Actor):-1;
            peerPings[peer.Actor]=new PlayerPing{Milliseconds=ping,At=clock.Now};
            if(previous!=ReadPlayerPing(peer.Actor))changed=true;
            peer.ClockReply=MatchEndClockFrame(sent,peer.Actor);
        }
        const ushort UnknownPing=UInt16.MaxValue;
        struct PlayerPing{internal ushort Milliseconds;internal double At;}
        readonly System.Collections.Generic.Dictionary<string,PlayerPing> peerPings=new System.Collections.Generic.Dictionary<string,PlayerPing>(StringComparer.Ordinal);
        ushort measuredPing=UnknownPing;
        double measuredPingAt=-10;
        void ObservePlayerPing(double sent)
        {
            if(sent!=lastClockQuery||sent<0||clock.Now<sent||clock.Now-sent>5)return;
            ushort ms=(ushort)(5*Math.Round((clock.Now-sent)*200));
            if(clock.Now-measuredPingAt>5||measuredPing==UnknownPing)measuredPing=ms;
            else measuredPing=(ushort)(5*Math.Round((measuredPing*.65+ms*.35)/5));
            measuredPingAt=clock.Now;
        }
        byte[] MakeClockRequest(double sent)
        {
            var buffer=new byte[10];Buffer.BlockCopy(BitConverter.GetBytes(sent),0,buffer,0,8);
            ushort ping=clock.Now-measuredPingAt<=5?measuredPing:UnknownPing;
            Buffer.BlockCopy(BitConverter.GetBytes(ping),0,buffer,8,2);return buffer;
        }
        public int ReadPlayerPing(string actor)
        {
            if(actor==hostActor)return 0;
            int botPing=-1;ReadBotPing(actor,ref botPing);if(botPing>=0)return botPing;
            PlayerPing ping;
            return actor!=null&&peerPings.TryGetValue(actor,out ping)&&clock.Now-ping.At<=5&&ping.Milliseconds!=UnknownPing?ping.Milliseconds:-1;
        }
        void WritePlayerPings(BinaryWriter writer)
        {
            writer.Write(revision);writer.Write((byte)members.Length);
            foreach(var member in members){int ping=ReadPlayerPing(member.Actor);writer.Write(ping<0?UnknownPing:(ushort)ping);}
        }
        void ReadPlayerPings(BinaryReader reader)
        {
            long roster=reader.ReadInt64();int count=reader.ReadByte();
            if(roster<0||count>Capacity||reader.BaseStream.Length-reader.BaseStream.Position<count*2)throw new InvalidDataException();
            bool current=roster==committedRevision&&count==members.Length;
            for(int i=0;i<count;i++){
                ushort ping=reader.ReadUInt16();if(ping>5000&&ping!=UnknownPing)throw new InvalidDataException();
                if(!current)continue;
                string actor=members[i].Actor;int prior=ReadPlayerPing(actor);
                peerPings[actor]=new PlayerPing{Milliseconds=ping,At=clock.Now};
                if(prior!=ReadPlayerPing(actor))changed=true;
            }
        }
        void ReadClockReply(Packet packet)
        {bool stats=false;ReadStatsPage(packet,ref stats);if(!stats)ReadMatchEndClock(packet);}
        void TickSharedRounds()
        {
            TickStats();
            if(State!=R24LanLobbyState.Hosting||SelectedMap==null||!SelectedMap.Active||SelectedMap.Cancelled||SelectedMap.Rules==null||clock.Now<roundStartsAt)return;
            if(roundResults){
                PublishMatchEnd();
                if(finalResults!=null&&clock.Now>=finalResults.EndsAt){
                    if(advanceAfterRoundResults)StartNextSharedRound();else ReturnMatchEndToWarmup();
                }
                return;
            }
            string cause=null;
            if(roundRules.TimeLimit>0&&clock.Now>=roundStartsAt+roundRules.TimeLimit)cause="time_limit";
            else cause=TeamReviveEndCause()??WavesEndCause();
            if(cause==null&&ScoreLimitReached())cause="score_limit";
            if(cause==null)return;
            bool next=roundNumber<roundRules.Rounds;
            bool showResults=!next||Match.R24ArchiveRoundPolicy.FiveLevels(MapId);
            if(showResults)finalResults=CaptureMatchEnd(next);
            var result=sessions.Lifecycle(LifecycleContext(),LifecycleAction.EnterResults,null,null,false);
            if(!result.Accepted)throw new InvalidOperationException("Host round results: "+result.Reason);
            LogRoundEnd(cause);
            if(!showResults){StartNextSharedRound();return;}
            advanceAfterRoundResults=next;roundResults=true;nextMatchEndSend=0;PublishMapState(true,false);PublishMatchEnd();PublishRoster();Dirty("LAN MATCH RESULTS");
        }
        void LogReviveRoundDeparture(string actor)
        {
            if(roundRules==null||roundRules.Mode!="revive"||roundResults||hostHealth==null||sessions.Stage!=SessionStage.Match)return;
            var member=sessions.Get(actor);if(member==null)return;
            var health=hostHealth.Read(member.CanonicalActorId);
            RoundEndDiagnostic("ASHFALL ROUND DEPARTURE cause=transport_disconnected map="+MapId+" epoch="+Epoch+" round="+roundNumber+
                " actor="+actor+"/T"+(member.Team+1)+" life="+(health==null?"unplaced":health.Life.ToString()));
        }
        bool advanceAfterRoundResults;
        public string LastRoundEndCause{get;private set;}
        // STATS hooks: bodies in R26LanLobby.Stats.cs (absent from the LAN harness, so these compile out there).
        partial void TickStats();partial void StatsRoundEnd(string cause);partial void ReadStatsPage(Packet packet,ref bool handled);partial void StatsShot(string actor,string weapon,string mount);partial void StatsLaunch(string actor,string kind);
        partial void StatsBefore(string target);partial void StatsAfter(string attacker,string target,string weapon,long volley,double start,bool hasVolley,int marker,int launchTeam,bool applied);partial void StatsMelee(string attacker,string target,string kind,Ashfall.Modules.HealthStates.HealthSnapshot before,Ashfall.Modules.HealthStates.HealthSnapshot after);
        void StartNextSharedRound()
        {
            int seed=roundSeed>Int32.MaxValue-104729?1:roundSeed+104729;
            if(!BeginMapCore(MapId,MapManifestHash,roundRules,seed,roundNumber+1))throw new InvalidOperationException("Host next-round readiness transition refused");
        }
        void LogRoundEnd(string cause){RecordRoundEnd(cause,DescribeRoundEnd(cause));}
        void RecordRoundEnd(string cause,string line){LastRoundEndCause=cause;StatsRoundEnd(cause);if(line!=null)RoundEndDiagnostic(line);}
        string DescribeRoundEnd(string cause)
        {
            if(roundRules==null)return null;
            var counts=new System.Text.StringBuilder();
            if(hostHealth!=null)foreach(var member in sessions.CaptureMembers()){
                var health=hostHealth.Read(member.CanonicalActorId);
                if(health!=null)counts.Append(' ').Append(member.ActorId).Append("/T").Append(member.Team+1).Append('=').Append(health.Life);
            }
            return "ASHFALL ROUND END cause="+cause+" map="+MapId+" mode="+roundRules.Mode+" epoch="+Epoch+" round="+roundNumber+"/"+roundRules.Rounds+
                " elapsed="+(roundStartsAt>0?Math.Max(0,clock.Now-roundStartsAt):0).ToString("F3",System.Globalization.CultureInfo.InvariantCulture)+" cap="+roundRules.TimeLimit+counts;
        }
        void LogRoundAbort(string cause)
        {if(roundRules!=null&&!roundResults&&sessions!=null&&sessions.Stage!=SessionStage.Results&&SelectedMap!=null&&!SelectedMap.Cancelled)LogRoundEnd(cause);}
        static void RoundEndDiagnostic(string line)
        {
#if UNITY_6000_0_OR_NEWER
            UnityEngine.Debug.Log(line);
#else
            Console.WriteLine(line);
#endif
        }
    }
}
