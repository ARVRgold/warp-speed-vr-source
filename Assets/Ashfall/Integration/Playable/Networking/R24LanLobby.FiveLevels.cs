using System;
using System.IO;
using Ashfall.Modules.Networking;
using System.Collections.Generic;
using Ashfall.Modules.Sessions;
using Ashfall.Modules.HealthStates;
using Ashfall.Integration.Playable.Match;
namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanLobby
    {
        // Presentation only: results intentionally revoke live spawn/Health capabilities.
        // Keep the current epoch's committed life visible without granting either capability.
        public bool TryReadSurvivalLife(string actor,out string life)
        {
            Check();life=null;R24LanHealthState health;R24LanSpawn spawn;
            if(actor==null||!healthStates.TryGetValue(actor,out health)||health.Epoch!=Epoch||health.MapHash!=MapManifestHash||!health.Connected||!spawnStates.TryGetValue(actor,out spawn)||spawn.Epoch!=Epoch||spawn.MapHash!=MapManifestHash||spawn.Revision!=health.SpawnRevision)return false;
            bool member=false;foreach(var row in members)if(row.Actor==actor){member=true;break;}if(!member)return false;
            life=health.Life==LifeState.Alive?"alive":health.Life==LifeState.Downed?"downed":health.Life==LifeState.Spectator?"spectator":"eliminated";return true;
        }
        public sealed class SeriesRow
        {
            public readonly string Id,Name;
            public readonly int Points;
            internal SeriesRow(string id,string name,int points){Id=id;Name=name;Points=points;}
        }
        const byte SeriesLayout=12;
        const int SeriesPageSize=2;
        readonly Dictionary<string,SeriesRow> seriesTotals=new Dictionary<string,SeriesRow>(StringComparer.Ordinal);
        public IReadOnlyList<SeriesRow> SeriesStandings{get;private set;}
        public int CompletedLevels{get;private set;}
        long seriesCommitEpoch=-1,seriesPageEpoch=-1,seriesPageSequence=-1;
        SeriesRow[] pendingSeries;
        void ResetSeries()
        {
            seriesTotals.Clear();SeriesStandings=null;CompletedLevels=0;seriesCommitEpoch=-1;
            pendingSeries=null;seriesPageEpoch=seriesPageSequence=-1;
        }
        public static string SeriesId(bool teams,int team,string actor)
        {return teams?"team-"+team.ToString(System.Globalization.CultureInfo.InvariantCulture):actor;}
        void CommitSeriesResult()
        {
            if(!R24ArchiveRoundPolicy.FiveLevels(MapId)||finalResults==null||seriesCommitEpoch==Epoch)return;
            var seen=new HashSet<string>(StringComparer.Ordinal);
            foreach(var row in finalResults.Rows){
                if(finalResults.Teams&&row.Team<0)continue;
                string id=SeriesId(finalResults.Teams,row.Team,row.Actor);
                if(!seen.Add(id))continue;
                string name=finalResults.Teams?"TEAM "+(row.Team+1):row.Name;
                SeriesRow previous;
                int points=seriesTotals.TryGetValue(id,out previous)?previous.Points:0;
                seriesTotals[id]=new SeriesRow(id,name,checked(points+(finalResults.Teams?row.TeamScore:row.Score)));
            }
            var rows=new List<SeriesRow>(seriesTotals.Values);
            rows.Sort(delegate(SeriesRow a,SeriesRow b){
                int c=b.Points.CompareTo(a.Points);if(c==0)c=StringComparer.Ordinal.Compare(a.Name,b.Name);
                return c==0?StringComparer.Ordinal.Compare(a.Id,b.Id):c;
            });
            SeriesStandings=rows.AsReadOnly();CompletedLevels=roundNumber;seriesCommitEpoch=Epoch;scoreDirty=true;
        }
        void AppendSeriesPages(List<byte[]> frames,long sequence)
        {
            if(SeriesStandings==null||roundRules==null||!R24ArchiveRoundPolicy.FiveLevels(MapId))return;
            int total=SeriesStandings.Count;
            for(int offset=0;offset<Math.Max(1,total);offset+=SeriesPageSize){
                using(var stream=new MemoryStream())using(var writer=new BinaryWriter(stream,Utf8)){
                    writer.Write(SeriesLayout);writer.Write((byte)CompletedLevels);writer.Write((byte)total);writer.Write((byte)offset);
                    for(int i=offset;i<Math.Min(offset+SeriesPageSize,total);i++){
                        var row=SeriesStandings[i];Write(writer,row.Id,64);Write(writer,row.Name,96);writer.Write(row.Points);
                    }
                    frames.Add(Packet(PacketKind.Snapshot,ScoreFeature,OwnActor,stream.ToArray(),sequence));
                }
            }
        }
        void ReadSeriesPage(Packet packet)
        {
            if(packet.Epoch!=Epoch||SelectedMap==null||SelectedMap.Rules==null||!R24ArchiveRoundPolicy.FiveLevels(MapId))return;
            if(seriesPageEpoch==Epoch&&packet.Sequence<seriesPageSequence)return;
            try{
                using(var stream=new MemoryStream(packet.Payload,false))using(var reader=new BinaryReader(stream,Utf8)){
                    reader.ReadByte();int level=reader.ReadByte(),total=reader.ReadByte(),offset=reader.ReadByte();
                    if(level<1||level>5||level<SelectedMap.Round-1||level>SelectedMap.Round||total>Capacity*level||
                       offset>=Math.Max(1,total)||offset%SeriesPageSize!=0||packet.Sequence<1||packet.BaseSequence!=-1)throw new InvalidDataException();
                    if(seriesPageEpoch!=Epoch||packet.Sequence>seriesPageSequence){
                        pendingSeries=new SeriesRow[total];seriesPageEpoch=Epoch;seriesPageSequence=packet.Sequence;
                    }
                    if(pendingSeries==null)return;
                    if(total!=pendingSeries.Length)throw new InvalidDataException();
                    for(int i=offset;i<Math.Min(offset+SeriesPageSize,total);i++){
                        string id=Read(reader,64),name=Read(reader,96);int points=reader.ReadInt32();
                        if(points<0)throw new InvalidDataException();pendingSeries[i]=new SeriesRow(id,name,points);
                    }
                    if(stream.Position!=stream.Length)throw new InvalidDataException();
                    foreach(var row in pendingSeries)if(row==null)return;
                    SeriesStandings=Array.AsReadOnly(pendingSeries);CompletedLevels=level;pendingSeries=null;
                }
            }catch(IOException){Reject(serverPeer);}catch(InvalidDataException){Reject(serverPeer);}catch(ArgumentException){Reject(serverPeer);}
        }
        long reviveEndEpoch=-1,reviveEndHealthSequence=-1,reviveEndRosterRevision=-1;
        string reviveEndCause;
        string TeamReviveEndCause()
        {
            if(roundRules==null||roundRules.Mode!="revive"||roundRules.Teams<2||hostHealth==null)return null;
            if(reviveEndEpoch==Epoch&&reviveEndHealthSequence==healthStateSequence&&reviveEndRosterRevision==revision)return reviveEndCause;
            reviveEndEpoch=Epoch;reviveEndHealthSequence=healthStateSequence;reviveEndRosterRevision=revision;reviveEndCause=null;
            int teams=0,standing=0;
            foreach(var member in sessions.CaptureMembers()){
                if(member.Life==SessionLife.Spectator)continue;
                if(!member.Loaded||!member.HasPosition||member.Team<0)return null;
                var health=hostHealth.Read(member.CanonicalActorId);
                if(health==null||!health.Connected)return null;
                int side=1<<member.Team;
                teams|=side;
                if(health.Life==LifeState.Alive)standing|=side;
            }
            // Empty teams and spectators cannot trigger a wipe.
            if(HasMultipleTeams(teams)&&(teams&~standing)!=0)
                reviveEndCause=HasMultipleTeams(standing)?"team_wipe":"last_side";
            return reviveEndCause;
        }
        static bool HasMultipleTeams(int teams){return (teams&(teams-1))!=0;}
    }
}
