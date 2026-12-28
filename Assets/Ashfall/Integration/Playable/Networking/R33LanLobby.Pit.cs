using System;using System.Collections.Generic;using System.IO;using Ashfall.Core;using Ashfall.Modules.Networking;
namespace Ashfall.Integration.Playable.Networking
{
    // THE PIT with friends (campaign/speed/pit): the room side of a shared crawl. Pure lobby protocol, no Unity types.
    // It knows who is down there and carries two streams of opaque bytes; what they say is Speed/Pit/PitLink.cs.
    //
    // Wire (inside the existing lobby packet, so session, epoch and actor checks apply as for every other feature):
    //   "playable.pit/1"        host -> member  Snapshot, reliable ordered  Begin, End, Roster, Words
    //   "playable.pit/1"        member -> host  Command,  reliable ordered  Words, Quit
    //   "playable.pit.state/1"  both ways       Delta,    unreliable        States (latest wins, the link drops old ones)
    // Four slots; the host has slot 0. Slots are fixed for a member as long as they stay; a free slot goes to whoever
    // comes next, also in the middle of a floor (the link lets them in at the next door). An epoch change (a map or the
    // room lobby was opened) ends the crawl on every member, as with the air races (R28LanLobby.Encore.cs).
    public sealed class R33PitGame
    {
        public const int Slots=4;
        public readonly int Id;public readonly long Epoch;public readonly string Floor;public readonly int Level,Beat;
        internal readonly string[] actors=new string[Slots],names=new string[Slots];internal readonly HashSet<string> quit=new HashSet<string>(StringComparer.Ordinal);
        internal R33PitGame(int id,long epoch,string floor,int level,int beat){Id=id;Epoch=epoch;Floor=floor;Level=level;Beat=beat;}
        public string Actor(int slot){return slot>=0&&slot<Slots?actors[slot]:null;}public string Name(int slot){return slot>=0&&slot<Slots?names[slot]:null;}
        public int SlotOf(string actor){if(actor!=null)for(int i=0;i<Slots;i++)if(actors[i]==actor)return i;return -1;}
        public int Count{get{int n=0;foreach(var a in actors)if(a!=null)n++;return n;}}
        /// <summary>Everybody has gone home (or the room moved on).</summary>
        public bool Finished{get;internal set;}public bool Aborted{get;internal set;}
        /// <summary>Changes with every arrival and departure.</summary>
        public int Revision{get;internal set;}
    }
    public struct R33PitFrame{public int Slot;public byte[] Bytes;}
    public sealed partial class R24LanLobby
    {
        const string PitFeature="playable.pit/1",PitStateFeature="playable.pit.state/1";
        const byte PitBegin=1,PitEnd=2,PitRoster=3,PitWords=4,PitQuit=5;public const int PitMaxBytes=490;const int PitQueueCap=4096;
        sealed partial class Peer{internal Queue<byte[]> PitFrames;internal int PitGame;internal long PitLastState;internal double PitRateAt;internal int PitRateStates,PitRateWords;}
        R33PitGame pit;int pitNextId;long pitControlSequence,pitCommandSequence,pitStateSequence,pitLastControl,pitLastState;double pitNextRoster;
        readonly Queue<R33PitFrame> pitInbox=new Queue<R33PitFrame>(256),pitStates=new Queue<R33PitFrame>(64);readonly Queue<byte[]> pitOutbox=new Queue<byte[]>(64);
        // The crawl the room is on, or the last one. Null when none.
        public R33PitGame Pit{get{return pit;}}public bool PitInProgress{get{return pit!=null&&!pit.Finished;}}
        public int PitRejected{get;private set;}public long PitBytesOut{get;private set;}public int PitFramesOut{get;private set;}
        public int PitSlot{get{return pit==null?-1:pit.SlotOf(OwnActor);}}

        // ---- host ----
        // A floor for the whole room. A crawl that is already on is replaced (the lift to the next floor).
        public bool BeginPit(string floor,int level,int beat)
        {
            Check();if(State!=R24LanLobbyState.Hosting||EncoreInProgress||!Wire.IsText(floor,48,false)||level<0||level>3||beat<0||beat>99)return false;
            if(pitNextId<=0)pitNextId=1+(Environment.TickCount&0xFFFFF);var last=PitInProgress?pit:null;
            pit=new R33PitGame(pitNextId++,Epoch,floor,level,beat);pit.actors[0]=OwnActor;pit.names[0]=displayName;
            if(last!=null)foreach(var a in last.quit)pit.quit.Add(a);
            // Whoever was down there keeps their slot; then the others in roster order.
            if(last!=null)for(int i=1;i<R33PitGame.Slots;i++)if(last.actors[i]!=null&&HasMember(last.actors[i])){pit.actors[i]=last.actors[i];pit.names[i]=last.names[i];}
            pitInbox.Clear();pitStates.Clear();FillPitSlots();foreach(var peer in peers.Values)if(peer.Admitted)PitWelcome(peer);
            changed=true;return true;
        }
        public bool EndPit(){Check();if(State!=R24LanLobbyState.Hosting||!PitInProgress)return false;byte[] b=new byte[5];int o=0;b[o++]=PitEnd;PutI(b,ref o,pit.Id);var frame=PitControl(b);foreach(var peer in peers.Values)if(peer.Admitted&&peer.PitGame==pit.Id)EnqueuePit(peer,frame);pit.Finished=true;changed=true;return true;}
        bool FillPitSlots()
        {
            bool any=false;foreach(var m in members){if(m.Actor==OwnActor||IsBotActor(m.Actor)||pit.quit.Contains(m.Actor)||pit.SlotOf(m.Actor)>=0)continue;int free=-1;for(int i=1;i<R33PitGame.Slots&&free<0;i++)if(pit.actors[i]==null)free=i;if(free<0)break;pit.actors[free]=m.Actor;pit.names[free]=m.Name;any=true;}
            if(any)pit.Revision++;return any;
        }
        void PitWelcome(Peer peer){if(peer.PitGame==pit.Id)return;peer.PitGame=pit.Id;peer.PitLastState=0;EnqueuePit(peer,PitControl(PitBeginPayload()));}
        byte[] PitBeginPayload(){using(var m=new MemoryStream())using(var w=new BinaryWriter(m,Utf8)){w.Write(PitBegin);w.Write(pit.Id);w.Write((byte)pit.Level);w.Write((byte)pit.Beat);Write(w,pit.Floor,48);WritePitRoster(w);return m.ToArray();}}
        void WritePitRoster(BinaryWriter w){for(int i=0;i<R33PitGame.Slots;i++){w.Write(pit.actors[i]!=null);if(pit.actors[i]!=null)Write(w,pit.actors[i],64);}}
        void SendPitRoster(){byte[] payload;using(var m=new MemoryStream())using(var w=new BinaryWriter(m,Utf8)){w.Write(PitRoster);w.Write(pit.Id);WritePitRoster(w);payload=m.ToArray();}var frame=PitControl(payload);foreach(var peer in peers.Values)if(peer.Admitted&&peer.PitGame==pit.Id)EnqueuePit(peer,frame);}

        // ---- every member ----
        /// <summary>Reliable, ordered. Host: to one slot; member: to the host.</summary>
        public bool SendPit(int slot,byte[] words)
        {
            Check();if(!PitInProgress||words==null||words.Length==0||words.Length>PitMaxBytes)return false;byte[] b=new byte[5+words.Length];int o=0;b[o++]=PitWords;PutI(b,ref o,pit.Id);Buffer.BlockCopy(words,0,b,5,words.Length);
            if(State==R24LanLobbyState.Hosting){string actor=pit.Actor(slot);if(slot==0||actor==null)return false;foreach(var peer in peers.Values)if(peer.Admitted&&peer.Actor==actor){EnqueuePit(peer,PitControl(b));return true;}return false;}
            if(State!=R24LanLobbyState.Connected||PitSlot<0)return false;QueuePitCommand(b);return true;
        }
        public bool TryReceivePit(out R33PitFrame frame){Check();if(pitInbox.Count>0){frame=pitInbox.Dequeue();return true;}frame=default(R33PitFrame);return false;}
        /// <summary>Unreliable. Host: to one slot; member: to the host.</summary>
        public bool SendPitState(int slot,byte[] state)
        {
            Check();if(!PitInProgress||state==null||state.Length==0||state.Length>PitMaxBytes)return false;string to=null;
            if(State==R24LanLobbyState.Hosting){string actor=pit.Actor(slot);if(slot==0||actor==null)return false;foreach(var pair in peers)if(pair.Value.Admitted&&pair.Value.Actor==actor&&pair.Value.MapState==null&&pair.Value.PitGame==pit.Id&&(pair.Value.PitFrames==null||pair.Value.PitFrames.Count<64))to=pair.Key;}
            else if(State==R24LanLobbyState.Connected&&PitSlot>=0)to=serverPeer;if(to==null)return false;
            byte[] b=new byte[4+state.Length];int o=0;PutI(b,ref o,pit.Id);Buffer.BlockCopy(state,0,b,4,state.Length);PitBytesOut+=b.Length;PitFramesOut++;
            return SendPresence(to,Packet(PacketKind.Delta,PitStateFeature,OwnActor,b,checked(++pitStateSequence)));
        }
        public bool TryReceivePitState(out R33PitFrame frame){Check();if(pitStates.Count>0){frame=pitStates.Dequeue();return true;}frame=default(R33PitFrame);return false;}
        /// <summary>A member goes home alone; the host ends it for everybody.</summary>
        public void QuitPit()
        {
            Check();if(!PitInProgress)return;if(State==R24LanLobbyState.Hosting){EndPit();return;}
            if(State==R24LanLobbyState.Connected){byte[] b=new byte[5];int o=0;b[o++]=PitQuit;PutI(b,ref o,pit.Id);QueuePitCommand(b);}pit.Finished=true;changed=true;
        }

        // ---- tick ----
        void TickPit()
        {
            if(pit==null)return;if(State==R24LanLobbyState.Offline){pit=null;return;}
            if(!pit.Finished&&pit.Epoch!=Epoch){pit.Finished=pit.Aborted=true;changed=true;}
            if(State==R24LanLobbyState.Hosting)
            {
                if(!pit.Finished&&clock.Now>=pitNextRoster)
                {
                    pitNextRoster=clock.Now+.25;bool news=false;for(int i=1;i<R33PitGame.Slots;i++)if(pit.actors[i]!=null&&!HasMember(pit.actors[i])){pit.actors[i]=pit.names[i]=null;pit.Revision++;news=true;}if(!news)news=FillPitSlots(); /* a place is handed on one tick later, so the crawl sees it empty first */ if(news){SendPitRoster();changed=true;}
                    foreach(var peer in peers.Values)if(peer.Admitted)PitWelcome(peer);
                }
                foreach(var pair in peers){var peer=pair.Value;if(!peer.Admitted||peer.MapState!=null||peer.PitFrames==null)continue;while(peer.PitFrames.Count>0&&Send(pair.Key,peer.PitFrames.Peek()))peer.PitFrames.Dequeue();}
            }
            else if(State==R24LanLobbyState.Connected)while(pitOutbox.Count>0&&Send(serverPeer,pitOutbox.Peek()))pitOutbox.Dequeue();
        }
        // A headset that cannot keep up for four thousand words is gone; nothing that matters may be dropped from the middle.
        void EnqueuePit(Peer peer,byte[] frame){if(peer.PitFrames==null)peer.PitFrames=new Queue<byte[]>(64);if(peer.PitFrames.Count>=PitQueueCap){PitRejected++;return;}peer.PitFrames.Enqueue(frame);PitBytesOut+=frame.Length;PitFramesOut++;}
        void QueuePitCommand(byte[] payload){if(pitOutbox.Count>=PitQueueCap){PitRejected++;return;}pitOutbox.Enqueue(Packet(PacketKind.Command,PitFeature,OwnActor,payload,checked(++pitCommandSequence)));PitBytesOut+=payload.Length;PitFramesOut++;}
        byte[] PitControl(byte[] payload){return Packet(PacketKind.Snapshot,PitFeature,OwnActor,payload,checked(++pitControlSequence));}

        // ---- receive (hooks in R24LanLobby.Receive) ----
        bool ReceivePitHost(Peer peer,Packet p)
        {
            bool state=p.Kind==PacketKind.Delta&&p.FeatureId==PitStateFeature,command=p.Kind==PacketKind.Command&&p.FeatureId==PitFeature;if(!state&&!command)return false;
            var b=p.Payload;int slot=pit==null?-1:pit.SlotOf(peer.Actor);if(pit==null||pit.Finished||b==null||b.Length<5||slot<1)return true;
            if(clock.Now-peer.PitRateAt>=1){peer.PitRateAt=clock.Now;peer.PitRateStates=peer.PitRateWords=0;}
            if(state){int o=0;if(p.Sequence<=peer.PitLastState||GetI(b,ref o)!=pit.Id)return true;peer.PitLastState=p.Sequence;if(++peer.PitRateStates>40){PitRejected++;return true;}Keep(pitStates,slot,b,4,64);return true;}
            int at=0;byte op=b[at++];if(GetI(b,ref at)!=pit.Id)return true;
            if(op==PitQuit&&b.Length==5){pit.quit.Add(peer.Actor);pit.actors[slot]=pit.names[slot]=null;pit.Revision++;pitNextRoster=clock.Now+.25;SendPitRoster();changed=true;return true;}
            if(op==PitWords&&b.Length>5){if(++peer.PitRateWords>200){PitRejected++;return true;}Keep(pitInbox,slot,b,5,PitQueueCap);return true;}
            PitRejected++;return true;
        }
        bool ReceivePitGuest(Packet p)
        {
            bool state=p.Kind==PacketKind.Delta&&p.FeatureId==PitStateFeature,control=p.Kind==PacketKind.Snapshot&&p.FeatureId==PitFeature;if(!state&&!control)return false;var b=p.Payload;
            if(state){int o=0;if(State!=R24LanLobbyState.Connected||pit==null||pit.Finished||b==null||b.Length<5||p.Sequence<=pitLastState||GetI(b,ref o)!=pit.Id){DroppedUnreliableFrames++;return true;}pitLastState=p.Sequence;Keep(pitStates,0,b,4,64);return true;}
            if(p.Sequence<=pitLastControl||b==null||b.Length<5){PitRejected++;return true;}pitLastControl=p.Sequence;int at=0;byte op=b[at++];int id=GetI(b,ref at);
            if(op==PitBegin)
            {
                try{using(var m=new MemoryStream(b,at,b.Length-at,false))using(var r=new BinaryReader(m,Utf8)){int level=r.ReadByte(),beat=r.ReadByte();var game=new R33PitGame(id,p.Epoch,Read(r,48),level,beat);if(level>3||beat>99||!ReadPitRoster(r,game)||m.Position!=m.Length){PitRejected++;return true;}pit=game;pitInbox.Clear();pitStates.Clear();pitOutbox.Clear();changed=true;}}
                catch(InvalidDataException){PitRejected++;}catch(IOException){PitRejected++;}catch(ArgumentException){PitRejected++;}return true;
            }
            if(pit==null||pit.Id!=id||pit.Finished)return true;
            if(op==PitEnd&&b.Length==5){pit.Finished=true;changed=true;return true;}
            if(op==PitRoster){try{using(var m=new MemoryStream(b,at,b.Length-at,false))using(var r=new BinaryReader(m,Utf8))if(!ReadPitRoster(r,pit))PitRejected++;pit.Revision++;changed=true;}catch(InvalidDataException){PitRejected++;}catch(IOException){PitRejected++;}catch(ArgumentException){PitRejected++;}return true;}
            if(op==PitWords&&b.Length>5){Keep(pitInbox,0,b,5,PitQueueCap);return true;}
            PitRejected++;return true;
        }
        bool ReadPitRoster(BinaryReader r,R33PitGame game){var actors=new string[R33PitGame.Slots];for(int i=0;i<actors.Length;i++)actors[i]=r.ReadBoolean()?Read(r,64):null;if(actors[0]!=hostActor)return false;for(int i=0;i<actors.Length;i++){game.actors[i]=actors[i];game.names[i]=actors[i]==null?null:EncoreMemberName(actors[i],i);}return true;}
        static void Keep(Queue<R33PitFrame> queue,int slot,byte[] b,int from,int cap){if(queue.Count>=cap)queue.Dequeue();var bytes=new byte[b.Length-from];Buffer.BlockCopy(b,from,bytes,0,bytes.Length);queue.Enqueue(new R33PitFrame{Slot=slot,Bytes=bytes});}
    }
}
