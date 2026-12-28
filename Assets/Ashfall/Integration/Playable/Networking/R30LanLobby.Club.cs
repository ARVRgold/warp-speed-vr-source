using System;using System.Collections.Generic;using Ashfall.Modules.Networking;
namespace Ashfall.Integration.Playable.Networking
{
    // THE CLUB (0.3.0 spec 6): one small channel for what friends share in a room besides the fight itself: levels, best
    // laps (TAPES), scores, a MIXTAPE, the tape in BOOTLEG, a WARP that hits somebody. Pure lobby protocol, no Unity types.
    //
    // Wire: "playable.club/1", reliable ordered, host -> member as Snapshot and member -> host as Command.
    //   [kind][from][to, empty = everyone][blob id][part][parts][up to ClubPart bytes]
    // The host stamps who sent it (a member can only speak for itself) and passes it on; long messages travel in parts,
    // one part per tick behind everything quick, so a tape never holds up a fight. Unlike the fight, a message is not tied
    // to a map: it survives the room moving from one place to the next, so these frames are read before the epoch check.
    // What a message means is decided by its reader (R30RoomClub): the host rules on anything that hurts or scores.
    public struct R30ClubMessage{public byte Kind;public string From;public byte[] Data;}
    public sealed partial class R24LanLobby
    {
        const string ClubFeature="playable.club/1";
        internal const int ClubPart=370;public const int ClubMaxBytes=48*1024;
        const int ClubQueueCap=512,ClubBulkCap=2048,ClubPerSecond=80;const long ClubBulkBudget=4L*1024*1024;
        sealed partial class Peer
        {
            internal readonly Queue<byte[]> ClubQuick=new Queue<byte[]>(),ClubBulk=new Queue<byte[]>();
            internal double ClubRateAt;internal int ClubRateCount;internal long ClubLast,ClubBytes;
        }
        sealed class ClubBlob{internal byte Kind;internal int Id,Next,Parts,Bytes;internal byte[][] Rows;}
        readonly Dictionary<string,ClubBlob> clubBlobs=new Dictionary<string,ClubBlob>(StringComparer.Ordinal);
        readonly Queue<R30ClubMessage> clubInbox=new Queue<R30ClubMessage>();
        readonly Queue<byte[]> clubQuick=new Queue<byte[]>(),clubBulk=new Queue<byte[]>();
        long clubSequence,clubLast;int clubBlobId;
        public int ClubSent{get;private set;}public int ClubReceived{get;private set;}public int ClubRejected{get;private set;}

        /// <summary>To everyone else in the room, or to one member. False when there is no room or it is too long.</summary>
        public bool SendClub(byte kind,byte[] data,string to=null)
        {
            Check();data=data??new byte[0];
            if(State!=R24LanLobbyState.Hosting&&State!=R24LanLobbyState.Connected||data.Length>ClubMaxBytes||to==OwnActor)return false;
            int parts=Math.Max(1,(data.Length+ClubPart-1)/ClubPart),id=clubBlobId=(clubBlobId+1)&0xFFFF;
            for(int i=0;i<parts;i++){
                int at=i*ClubPart,n=Math.Min(ClubPart,data.Length-at);var frame=ClubFrame(kind,OwnActor,to??"",id,i,parts,data,at,n);
                if(State==R24LanLobbyState.Hosting)ClubPass(frame,parts>1,OwnActor,to);
                else ClubPut(parts>1?clubBulk:clubQuick,frame,parts>1);
            }
            ClubSent++;return true;
        }
        public bool TryReceiveClub(out R30ClubMessage m){Check();if(clubInbox.Count>0){m=clubInbox.Dequeue();return true;}m=default(R30ClubMessage);return false;}

        static byte[] ClubFrame(byte kind,string from,string to,int id,int part,int parts,byte[] data,int at,int n)
        {
            byte[] a=System.Text.Encoding.UTF8.GetBytes(from),b=System.Text.Encoding.UTF8.GetBytes(to);var f=new byte[9+a.Length+b.Length+n];int o=0;
            f[o++]=kind;f[o++]=(byte)a.Length;Buffer.BlockCopy(a,0,f,o,a.Length);o+=a.Length;f[o++]=(byte)b.Length;Buffer.BlockCopy(b,0,f,o,b.Length);o+=b.Length;
            f[o++]=(byte)id;f[o++]=(byte)(id>>8);f[o++]=(byte)part;f[o++]=(byte)(part>>8);f[o++]=(byte)parts;f[o++]=(byte)(parts>>8);
            Buffer.BlockCopy(data,at,f,o,n);return f;
        }
        static bool ClubRead(byte[] f,out byte kind,out string from,out string to,out int id,out int part,out int parts,out int body)
        {
            kind=0;from=to=null;id=part=parts=body=0;if(f==null||f.Length<9)return false;int o=0;kind=f[o++];
            int a=f[o++];if(a>64||o+a+7>f.Length)return false;from=System.Text.Encoding.UTF8.GetString(f,o,a);o+=a;
            int b=f[o++];if(b>64||o+b+6>f.Length)return false;to=System.Text.Encoding.UTF8.GetString(f,o,b);o+=b;
            id=f[o]|f[o+1]<<8;part=f[o+2]|f[o+3]<<8;parts=f[o+4]|f[o+5]<<8;body=o+6;
            return parts>=1&&parts<=(ClubMaxBytes+ClubPart-1)/ClubPart&&part<parts&&f.Length-body<=ClubPart&&(part==parts-1||f.Length-body==ClubPart);
        }
        void ClubPut(Queue<byte[]> q,byte[] frame,bool bulk){if(q.Count>=(bulk?ClubBulkCap:ClubQueueCap)){ClubRejected++;return;}q.Enqueue(frame);}
        // Host: to one member or to all but the sender.
        void ClubPass(byte[] frame,bool bulk,string from,string to)
        {foreach(var p in peers.Values)if(p.Admitted&&p.Actor!=from&&(string.IsNullOrEmpty(to)||p.Actor==to))ClubPut(bulk?p.ClubBulk:p.ClubQuick,frame,bulk);}

        void TickClub()
        {
            if(State==R24LanLobbyState.Hosting){
                foreach(var pair in peers){var p=pair.Value;if(!p.Admitted||p.MapState!=null||p.Roster!=null)continue;
                    bool open=true;while(open&&p.ClubQuick.Count>0)if(open=ClubSend(pair.Key,PacketKind.Snapshot,p.ClubQuick.Peek()))p.ClubQuick.Dequeue();
                    if(open&&p.ClubBulk.Count>0&&ClubSend(pair.Key,PacketKind.Snapshot,p.ClubBulk.Peek()))p.ClubBulk.Dequeue();}
            }
            else if(State==R24LanLobbyState.Connected){
                bool open=true;while(open&&clubQuick.Count>0)if(open=ClubSend(serverPeer,PacketKind.Command,clubQuick.Peek()))clubQuick.Dequeue();
                if(open&&clubBulk.Count>0&&ClubSend(serverPeer,PacketKind.Command,clubBulk.Peek()))clubBulk.Dequeue();
            }
            else if(clubQuick.Count+clubBulk.Count+clubBlobs.Count>0){clubQuick.Clear();clubBulk.Clear();clubBlobs.Clear();}
        }
        // The packet is stamped when it leaves, so it always carries the room's present epoch.
        bool ClubSend(string peer,PacketKind kind,byte[] frame){return Send(peer,Packet(kind,ClubFeature,OwnActor,frame,checked(++clubSequence)));}

        // Called before the epoch check. True when it was a club frame (read or dropped; never a reason to close the line).
        bool ReceiveClub(string connection,Packet p)
        {
            if(p.FeatureId!=ClubFeature)return false;
            byte kind;string from,to;int id,part,parts,body;
            if(State==R24LanLobbyState.Hosting){
                Peer peer;if(!peers.TryGetValue(connection,out peer)||p.SessionId!=SessionId||p.ActorId!=peer.Actor||!peer.Admitted||p.Kind!=PacketKind.Command)return false;
                if(p.Sequence<=peer.ClubLast||!ClubRead(p.Payload,out kind,out from,out to,out id,out part,out parts,out body)||from!=peer.Actor){ClubRejected++;return true;}
                peer.ClubLast=p.Sequence;
                if(parts==1){if(clock.Now-peer.ClubRateAt>=1){peer.ClubRateAt=clock.Now;peer.ClubRateCount=0;}if(++peer.ClubRateCount>ClubPerSecond){ClubRejected++;return true;}}
                else if((peer.ClubBytes+=p.Payload.Length)>ClubBulkBudget){ClubRejected++;return true;}
                if(to!=OwnActor)ClubPass(p.Payload,parts>1,from,to);
                if(to.Length==0||to==OwnActor)ClubTake(kind,from,id,part,parts,p.Payload,body);
                return true;
            }
            if(connection!=serverPeer||SessionId==null||p.SessionId!=SessionId||p.ActorId!=hostActor||p.Kind!=PacketKind.Snapshot)return false;
            if(p.Sequence<=clubLast||!ClubRead(p.Payload,out kind,out from,out to,out id,out part,out parts,out body)||from==OwnActor){ClubRejected++;return true;}
            clubLast=p.Sequence;ClubTake(kind,from,id,part,parts,p.Payload,body);return true;
        }
        void ClubTake(byte kind,string from,int id,int part,int parts,byte[] f,int body)
        {
            var row=new byte[f.Length-body];Buffer.BlockCopy(f,body,row,0,row.Length);
            if(parts==1){ClubInbox(kind,from,row);return;}
            ClubBlob blob;string key=from+"/"+kind;
            if(part==0)clubBlobs[key]=blob=new ClubBlob{Kind=kind,Id=id,Parts=parts,Rows=new byte[parts][]};
            else if(!clubBlobs.TryGetValue(key,out blob)||blob.Id!=id||blob.Next!=part||blob.Parts!=parts){clubBlobs.Remove(key);ClubRejected++;return;}
            blob.Rows[part]=row;blob.Next++;blob.Bytes+=row.Length;if(blob.Next<parts)return;
            clubBlobs.Remove(key);var all=new byte[blob.Bytes];int o=0;foreach(var r in blob.Rows){Buffer.BlockCopy(r,0,all,o,r.Length);o+=r.Length;}
            ClubInbox(kind,from,all);
        }
        void ClubInbox(byte kind,string from,byte[] data){if(clubInbox.Count>=ClubQueueCap){clubInbox.Dequeue();ClubRejected++;}clubInbox.Enqueue(new R30ClubMessage{Kind=kind,From=from,Data=data});ClubReceived++;}
        /// <summary>Host only: a WARP through somebody or a riff's blast. The number is what it takes off (the damage rule is for guns), except GLASS, where everything breaks.</summary>
        public bool ApplyClubBlow(string attacker,string target,float amount,Ashfall.Core.Float3 point)
        {
            Check();if(State!=R24LanLobbyState.Hosting||!CombatLive||attacker==null||target==null||attacker==target||!(amount>0)||amount>500||!point.IsFinite||!HasMember(attacker))return false;
            StatsBefore(target);bool applied=ApplyCombatDamageAt(attacker,target,amount,false,int.MinValue,1,point,null,point,scaleDamage:roundRules!=null&&roundRules.Damage>=20);
            StatsAfter(attacker,target,"warp",0,clock.Now,false,1,int.MinValue,applied);return applied;
        }
        internal bool ClubHasMember(string actor){return HasMember(actor);}
    }
}
