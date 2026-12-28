using System;using System.Collections.Generic;using System.IO;using Ashfall.Modules.HealthStates;using Ashfall.Modules.Networking;using Ashfall.Modules.Sessions;
namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanLobby
    {
        R26MatchEndResults finalResults;double nextMatchEndSend;
        public R26MatchEndResults MatchEndResults
        {
            get
            {
                if(SelectedMap==null||!SelectedMap.Results||finalResults==null)return null;
                // An unordered clock reply can beat the final reliable Health update.
                // Show a living winner the celebration once that exact revision has arrived.
                var row=finalResults.ForActor(OwnActor);R24LanHealthState health;
                if(!Match.R24ArchiveRoundPolicy.FiveLevels(MapId)&&State==R24LanLobbyState.Connected&&row!=null&&row.Outcome>0&&row.AliveHealthRevision>0&&
                    (!TryReadHealth(OwnActor,out health)||health.Revision<row.AliveHealthRevision))return null;
                return finalResults;
            }
        }
        public bool HostFinishMatchWithCelebration()
        {
            Check();if(State!=R24LanLobbyState.Hosting||SelectedMap==null||!SelectedMap.Active||SelectedMap.Cancelled||roundRules==null)return false;if(roundResults)return true;
            var receipt=CaptureMatchEnd();var result=sessions.Lifecycle(LifecycleContext(),LifecycleAction.EnterResults,null,null,false);if(!result.Accepted)return false;
            LogRoundEnd("host_end_button");
            advanceAfterRoundResults=false;finalResults=receipt;roundResults=true;nextMatchEndSend=0;PublishMapState(true,false);PublishMatchEnd();PublishRoster();Dirty("LAN MATCH RESULTS");return true;
        }
        R26MatchEndResults CaptureMatchEnd(bool nextRound=false)
        {
            var rows=new List<R26MatchEndRow>();var totals=new Dictionary<int,int>();
            foreach(var member in sessions.CaptureMembers()){
                CombatActor c;combat.TryGetValue(member.ActorId,out c);var h=hostHealth==null?null:hostHealth.Read(member.CanonicalActorId);
                int kills=c==null?0:c.Kills,deaths=h==null?0:h.Deaths,score=c==null?0:c.Score;
                rows.Add(new R26MatchEndRow(member.ActorId,member.Name,member.Team,kills,deaths,score,0,0,h!=null&&h.Life==LifeState.Alive?h.Revision:0));
                if(member.Team>=0){int prior;totals.TryGetValue(member.Team,out prior);int value=roundRules.Mode=="revive"?(h!=null&&h.Connected&&h.Life==LifeState.Alive?1:0):score;totals[member.Team]=prior+value;}
            }
            if(roundRules!=null&&roundRules.Mode=="waves"){
                rows.Sort(delegate(R26MatchEndRow a,R26MatchEndRow b){int c=b.Kills.CompareTo(a.Kills);if(c==0)c=a.Deaths.CompareTo(b.Deaths);return c!=0?c:StringComparer.Ordinal.Compare(a.Actor,b.Actor);});
                int wave=Math.Max(1,HostWaveReached);int humanOutcome=HostWavesCleared>=1?1:-1;
                var ranked=new R26MatchEndRow[rows.Count];int rank=1;
                for(int i=0;i<ranked.Length;i++){var p=rows[i];if(i>0&&(p.Kills!=rows[i-1].Kills||p.Deaths!=rows[i-1].Deaths))rank=i+1;int outcome=p.Team==Match.R28WaveRules.HumanTeam?humanOutcome:-1;ranked[i]=new R26MatchEndRow(p.Actor,p.Name,p.Team,p.Kills,p.Deaths,p.Score,rank,outcome,p.AliveHealthRevision,wave);}
                return new R26MatchEndResults(clock.Now+R26MatchEndResults.Duration,true,ranked,-1,wave,false,null);
            }
            return R26MatchEndResults.Rank(clock.Now+R26MatchEndResults.Duration,roundRules.Teams>0,rows,totals,nextRound,Match.R24ArchiveRoundPolicy.FiveLevels(MapId));
        }
        static void WriteMatchEnd(BinaryWriter w,R26MatchEndResults result,string actor)
        {
            if(result==null)throw new InvalidOperationException("Final host results missing");w.Write(result.EndsAt);w.Write(result.Teams);w.Write((byte)(result.WinningTeam+1+(result.NextRound?128:0)+(result.WinnerName!=null?64:0)));w.Write(result.WinningScore);if(result.WinnerName!=null)Write(w,result.WinnerName,64);w.Write((byte)1);
            var row=result.ForActor(actor);if(row==null)row=new R26MatchEndRow(actor,actor,-1,0,0,0,1,0);{Write(w,row.Actor,64);w.Write((sbyte)row.Team);w.Write(row.Kills);w.Write(row.Deaths);w.Write(row.Score);w.Write((byte)row.Rank);w.Write((sbyte)row.Outcome);w.Write(row.AliveHealthRevision);w.Write(row.TeamScore);}
        }
        static R26MatchEndResults ReadMatchEnd(BinaryReader r)
        {
            double ends=r.ReadDouble();byte teams=r.ReadByte();byte winnerFlags=r.ReadByte();int winner=(winnerFlags&63)-1,winningScore=r.ReadInt32();string name=(winnerFlags&64)!=0?Read(r,64):null;byte count=r.ReadByte();if(!Finite(ends)||ends<0||teams>1||winner>=Capacity||winningScore<0||count<1||count>Capacity)throw new InvalidDataException();
            var rows=new R26MatchEndRow[count];var actors=new HashSet<string>(StringComparer.Ordinal);
            for(int i=0;i<count;i++){string actor=Read(r,64);int team=r.ReadSByte(),kills=r.ReadInt32(),deaths=r.ReadInt32(),score=r.ReadInt32(),rank=r.ReadByte(),outcome=r.ReadSByte();long healthRevision=r.ReadInt64();int teamScore=r.ReadInt32();if(teamScore<0||!actors.Add(actor)||team< -1||team>=Capacity||kills<0||deaths<0||score<0||rank<1||rank>Capacity||outcome< -1||outcome>1||healthRevision<0)throw new InvalidDataException();rows[i]=new R26MatchEndRow(actor,actor,team,kills,deaths,score,rank,outcome,healthRevision,teamScore);}
            return new R26MatchEndResults(ends,teams==1,rows,winner,winningScore,(winnerFlags&128)!=0,name);
        }
        // Reuses the clock reply decoder; results additionally travel on reliable Send.
        // Clock and base result take at most 124 bytes with a 64-byte actor.
        // Ping table adds at most 57 bytes and a Five Levels winner name 66.
        byte[] MatchEndClockFrame(double sent,string actor)
        {
            using(var s=new MemoryStream())using(var w=new BinaryWriter(s,Utf8)){w.Write(sent);w.Write(clock.Now);WritePlayerPings(w);if(roundResults&&finalResults!=null&&(finalResults.ForActor(actor)!=null||Match.R24ArchiveRoundPolicy.FiveLevels(MapId)))WriteMatchEnd(w,finalResults,actor);return Packet(PacketKind.Snapshot,ClockFeature,OwnActor,s.ToArray(),0);}
        }
        void PublishMatchEnd(){CommitSeriesResult();if(retainedScoreboard==null)RetainScoreboard(finalResults);if(clock.Now<nextMatchEndSend)return;nextMatchEndSend=clock.Now+.5;foreach(var peer in peers)if(peer.Value.Admitted)Send(peer.Key,MatchEndClockFrame(-1,peer.Value.Actor));}
        void ReadMatchEndClock(Packet packet)
        {
            if(packet.Epoch!=Epoch||packet.Payload.Length<25)return;
            try{using(var s=new MemoryStream(packet.Payload,false))using(var r=new BinaryReader(s,Utf8)){double sent=r.ReadDouble(),host=r.ReadDouble();if(!Finite(sent)||!Finite(host)||host<0)throw new InvalidDataException();ReadPlayerPings(r);R26MatchEndResults receipt=s.Position<s.Length?ReadMatchEnd(r):null;if(s.Position!=s.Length||receipt!=null&&(receipt.Rows.Length!=1||receipt.ForActor(OwnActor)==null))throw new InvalidDataException();if(sent==lastClockQuery){hostClock.Reply(sent,host,clock.Now);ObservePlayerPing(sent);}if(receipt!=null)finalResults=receipt;}}
            catch(InvalidDataException){Reject(serverPeer);}catch(IOException){Reject(serverPeer);}catch(ArgumentException){Reject(serverPeer);}
        }
        // SPAWNS integration seam: only the host advances the room after the celebration.
        bool ReturnMatchEndToWarmup(){return HostReturnAllPlayersToWarmupSpawns();}
    }
}
