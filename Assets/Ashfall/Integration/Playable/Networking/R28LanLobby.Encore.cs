using System;using System.Collections.Generic;using System.IO;using Ashfall.Core;using Ashfall.Modules.Networking;
namespace Ashfall.Integration.Playable.Networking
{
    // ENCORE online (Warp Speed 0.2.7, campaign/speed/encore-online/BRIEF.md, NET workstream): the room side of a shared
    // air race. Pure lobby protocol, no Unity types; R28LanSession.Encore.cs adapts it to ISkyjackNet.
    //
    // Wire (all inside the existing lobby packet, so session, epoch and actor checks apply as for every other feature):
    //   "playable.encore/1"        host -> member  Snapshot, reliable ordered  control: Begin, End, Event, Depart
    //   "playable.encore/1"        member -> host  Command,  reliable ordered  Event, Quit, Result
    //   "playable.encore.state/1"  both ways       Delta,    unreliable        racer states (latest wins)
    // A race has its own id; it opens no shared map, so the lobby epoch stays. Any epoch change (host opened a map or the
    // room lobby) aborts the race on every member. The host never sends a member an ENCORE frame while that member still
    // has a map-state frame pending, so a member always learns a new epoch before any frame stamped with it.
    // Authority (SkyjackNet.cs header): every member publishes its own state and events; the host relays them to every
    // other racer (never back to the sender), publishes bot states, tracks finishes and departures, and decides the end.
    public struct R28EncoreSlot{public byte Slot;public bool Human;public string Actor,Name;public int Look;}
    public struct R28EncoreState{public byte Slot;public float Progress,Lat,Vert;public Float3 Position,Velocity;public byte Flags;public float Finish;public double Time;}
    public struct R28EncoreEvent{public byte Kind,Racer,Target;public ushort Id;public double Time;public Float3 At,Dir;public float Value;}
    public struct R28EncoreResult{public byte Slot;public bool Human,Departed;public string Name;public int Place;public float Finish,Progress;}
    public sealed class R28EncoreRace
    {
        public const int MaxRacers=8,GridSize=6;
        public readonly int Id,Seed;public readonly long Epoch;public readonly double StartAt;readonly R28EncoreSlot[] roster;
        // 0.3.0: the course (SkyjackCourses id) and what the room calls this race ("TRACK 2 OF 5" in a MIXTAPE), or "".
        public readonly string Track,Heading;
        // 0.4.0: TONIGHT's race flown by a room ("day/seed/twist", SpeedRoomRaces reads it), or "".
        public readonly string Tonight;
        internal readonly bool[] departed=new bool[MaxRacers];internal readonly float[] finish=new float[MaxRacers];internal double firstHumanFinish=-1;
        internal R28EncoreResult[] results=new R28EncoreResult[0];
        internal R28EncoreRace(int id,int seed,long epoch,double startAt,R28EncoreSlot[] roster,string ownActor,string track="soundhole",string heading="",string tonight="")
        {
            Id=id;Track=track;Heading=heading;Tonight=tonight;Seed=seed;Epoch=epoch;StartAt=startAt;this.roster=roster;OwnSlot=255;
            for(int i=0;i<MaxRacers;i++)finish[i]=-1;
            for(int i=0;i<roster.Length;i++)if(roster[i].Human&&roster[i].Actor==ownActor)OwnSlot=(byte)i;
        }
        public int Count{get{return roster.Length;}}
        public R28EncoreSlot this[int slot]{get{return roster[slot];}}
        public int Humans{get{int n=0;for(int i=0;i<roster.Length;i++)if(roster[i].Human)n++;return n;}}
        // 255 when this member is not racing (joined mid-race or the grid was full of humans).
        public byte OwnSlot{get;private set;}
        public bool Racing{get{return OwnSlot!=255;}}
        public bool Ended{get;internal set;}public bool Aborted{get;internal set;}public double ReturnAt{get;internal set;}
        // Everyone has gone back to the room lobby: the room is free for the next race.
        public bool Finished{get;internal set;}
        // This member went back to the room lobby while the others still fly.
        public bool Quit{get;internal set;}
        public bool Departed(int slot){return slot>=0&&slot<roster.Length&&departed[slot];}
        public float FinishOf(int slot){return slot>=0&&slot<roster.Length?finish[slot]:-1;}
        public R28EncoreResult[] Results{get{return (R28EncoreResult[])results.Clone();}}
        public R28EncoreSlot[] CopyRoster(){return (R28EncoreSlot[])roster.Clone();}
        internal int SlotOf(string actor){for(int i=0;i<roster.Length;i++)if(roster[i].Human&&roster[i].Actor==actor)return i;return -1;}
    }
    public sealed partial class R24LanLobby
    {
        const string EncoreFeature="playable.encore/1",EncoreStateFeature="playable.encore.state/1";
        const byte EncoreBegin=1,EncoreEnd=2,EncoreEventOp=3,EncoreDepart=4,EncoreQuit=5,EncoreResultOp=6;
        const int EncoreStateBytes=50,EncoreEventBytes=41,EncoreQueueCap=1024;
        // Bot persona names by roster row (SkyjackRacers.Roster: 0 TREBLE, 1 BASS, 2 ALTO, 3 TENOR, 4 REED, then the headliners).
        static readonly string[] EncorePersonas={"TREBLE","BASS","ALTO","TENOR","REED","CONDUCTOR","FEEDBACK","ENCORE"};const int EncoreBand=5;
        public const double EncoreLeadSeconds=8,EncoreResultsSeconds=10,EncoreFinishGrace=45,EncoreMaxSeconds=905;
        sealed partial class Peer{internal Queue<byte[]> EncoreFrames;internal readonly int[] EncoreSent=new int[R28EncoreRace.MaxRacers];internal readonly double[] EncoreSentAt=new double[R28EncoreRace.MaxRacers];internal int EncoreRace;internal long EncoreLastState;internal double EncoreRateAt;internal int EncoreRateCount;}
        R28EncoreRace encore;int encoreNextId;long encoreControlSequence,encoreCommandSequence,encoreStateSequence,encoreLastControl;double encoreNextRelay,encoreNextDepartureCheck;
        byte[] encoreBeginFrame,encoreEndFrame;
        readonly R28EncoreState[] encoreStates=new R28EncoreState[R28EncoreRace.MaxRacers];readonly bool[] encoreHas=new bool[R28EncoreRace.MaxRacers];
        readonly double[] encoreReceivedAt=new double[R28EncoreRace.MaxRacers];readonly int[] encoreRevision=new int[R28EncoreRace.MaxRacers];
        readonly Queue<R28EncoreEvent> encoreInbox=new Queue<R28EncoreEvent>(256);readonly Queue<byte[]> encoreOutbox=new Queue<byte[]>(64);
        readonly byte[] encoreScratch=new byte[Wire.MaxPayloadBytes];
        // The race the room is on (or the last one, kept for its results until the next begins). Null when none.
        public R28EncoreRace Encore{get{return encore;}}
        public bool EncoreInProgress{get{return encore!=null&&!encore.Finished;}}
        // 0.4.0: a race is on and this member stands in the room lobby: it came in the middle, lacks the track, found the grid
        // full or went home early. The states of all racers still arrive.
        public bool EncoreWatching{get{return encore!=null&&!encore.Ended&&(!encore.Racing||encore.Quit);}}
        public int EncoreStatesSent{get;private set;}public int EncoreStatesReceived{get;private set;}public int EncoreStatesRelayed{get;private set;}
        public int EncoreEventsSent{get;private set;}public int EncoreEventsReceived{get;private set;}public int EncoreEventsRelayed{get;private set;}public int EncoreRejected{get;private set;}
        // Host time for a local realtime stamp (the same timebase Tick receives): smooth between Ticks.
        public double EncoreHostTime(double localNow)
        {if(State==R24LanLobbyState.Hosting)return localNow;if(!Finite(localNow)||localNow<0)return EstimatedHostTime;return hostClock.Now(localNow);}

        // ---- host: begin / end ----
        // 0.4.0: a race whose results are up may be followed by the next one at once (AGAIN, NEXT TRACK). lacks names the
        // members who do not have the track: they are not put on the grid, they watch (EncoreWatching). star 0 to 2: that
        // headliner flies the last bot slot (TONIGHT's gatecrasher), in a grid full of humans one slot more if there is one.
        // Humans first (host first, then members in roster order, bots of the shooter runtime excluded), up to 8;
        // host-simulated bots fill the grid to 6. The green light is lead seconds from now on the host clock.
        public bool BeginEncore(int seed,double leadSeconds=EncoreLeadSeconds,string track="soundhole",string heading="",string tonight="",Func<string,bool> lacks=null,int star=-1)
        {
            Check();if(State!=R24LanLobbyState.Hosting||EncoreInProgress&&!encore.Ended||PitInProgress||seed<=0||!Finite(leadSeconds)||!Wire.IsText(track,48,false)||heading==null||heading.Length>0&&!Wire.IsText(heading,48,false)||tonight==null||tonight.Length>0&&!Wire.IsText(tonight,64,false))return false;
            if(encore!=null)encore.Finished=true;
            leadSeconds=Math.Max(3,Math.Min(30,leadSeconds));
            var slots=new List<R28EncoreSlot>(R28EncoreRace.MaxRacers);
            slots.Add(new R28EncoreSlot{Slot=0,Human=true,Actor=OwnActor,Name=displayName,Look=0});
            foreach(var m in members){if(slots.Count>=R28EncoreRace.MaxRacers)break;if(m.Actor==OwnActor||IsBotActor(m.Actor)||lacks!=null&&lacks(m.Actor))continue;slots.Add(new R28EncoreSlot{Slot=(byte)slots.Count,Human=true,Actor=m.Actor,Name=m.Name,Look=slots.Count});}
            int humans=slots.Count;for(int b=0;humans+b<R28EncoreRace.GridSize;b++)slots.Add(new R28EncoreSlot{Slot=(byte)slots.Count,Human=false,Actor=null,Name=EncorePersonas[b],Look=b});
            if(star>=0&&EncoreBand+star<EncorePersonas.Length&&slots.Count<R28EncoreRace.MaxRacers+(humans<slots.Count?1:0)){if(humans<slots.Count)slots.RemoveAt(slots.Count-1);slots.Add(new R28EncoreSlot{Slot=(byte)slots.Count,Human=false,Actor=null,Name=EncorePersonas[EncoreBand+star],Look=EncoreBand+star});}
            if(encoreNextId<=0)encoreNextId=1+(Environment.TickCount&0xFFFFF);int id=encoreNextId++;
            encore=new R28EncoreRace(id,seed,Epoch,clock.Now+leadSeconds,slots.ToArray(),OwnActor,track,heading,tonight);ResetEncoreStore();encoreEndFrame=null;
            encoreBeginFrame=EncoreControl(EncoreBeginPayload(encore));
            foreach(var peer in peers.Values)if(peer.Admitted){peer.EncoreRace=id;EnqueueEncore(peer,encoreBeginFrame);Array.Clear(peer.EncoreSent,0,peer.EncoreSent.Length);Array.Clear(peer.EncoreSentAt,0,peer.EncoreSentAt.Length);peer.EncoreLastState=0;}
            changed=true;return true;
        }
        // Host HOME (or the harness) closes the race now; everyone returns to the room lobby at once.
        public bool EndEncore(){Check();if(State!=R24LanLobbyState.Hosting||!EncoreInProgress||encore.Ended)return false;CloseEncore(true);return true;}
        void CloseEncore(bool aborted)
        {
            var race=encore;race.Ended=true;race.Aborted=aborted;race.ReturnAt=clock.Now+(aborted?0:EncoreResultsSeconds);race.results=EncoreStandings(race);
            byte[] b=encoreScratch;int o=0;b[o++]=EncoreEnd;PutI(b,ref o,race.Id);PutD(b,ref o,race.ReturnAt);b[o++]=(byte)(aborted?1:0);b[o++]=(byte)race.results.Length;
            foreach(var row in race.results){b[o++]=row.Slot;b[o++]=(byte)row.Place;b[o++]=(byte)((row.Departed?1:0)|(row.Finish>=0?2:0));PutF(b,ref o,row.Finish);PutF(b,ref o,row.Progress);}
            encoreEndFrame=EncoreControl(Slice(b,o));
            foreach(var peer in peers.Values)if(peer.Admitted&&peer.EncoreRace==race.Id)EnqueueEncore(peer,encoreEndFrame);
            changed=true;
        }
        // Finished racers by time; the rest by progress (DNF); humans who left unfinished last and unplaced.
        R28EncoreResult[] EncoreStandings(R28EncoreRace race)
        {
            var rows=new List<R28EncoreResult>(race.Count);
            for(int i=0;i<race.Count;i++)rows.Add(new R28EncoreResult{Slot=(byte)i,Human=race[i].Human,Name=race[i].Name,Departed=race.departed[i]&&race.finish[i]<0,Finish=race.finish[i],Progress=encoreHas[i]?encoreStates[i].Progress:0});
            rows.Sort(delegate(R28EncoreResult a,R28EncoreResult b){
                if(a.Departed!=b.Departed)return a.Departed?1:-1;bool fa=a.Finish>=0,fb=b.Finish>=0;
                if(fa!=fb)return fa?-1:1;if(fa&&a.Finish!=b.Finish)return a.Finish.CompareTo(b.Finish);
                if(!fa&&a.Progress!=b.Progress)return b.Progress.CompareTo(a.Progress);return a.Slot.CompareTo(b.Slot);});
            int place=1;var result=rows.ToArray();for(int i=0;i<result.Length;i++)result[i].Place=result[i].Departed?0:place++;return result;
        }
        void ResetEncoreStore(){Array.Clear(encoreHas,0,encoreHas.Length);Array.Clear(encoreRevision,0,encoreRevision.Length);encoreInbox.Clear();encoreOutbox.Clear();encoreNextRelay=0;encoreNextDepartureCheck=0;}

        // ---- every member: states, events, results ----
        public bool PublishEncoreState(in R28EncoreState state)
        {
            Check();var race=encore;if(race==null||race.Ended||!race.Racing||state.Slot!=race.OwnSlot||!ValidEncoreState(state,race))return false;
            if(State==R24LanLobbyState.Hosting){StoreEncoreState(state);return true;}
            if(State!=R24LanLobbyState.Connected)return false;
            byte[] b=encoreScratch;int o=0;PutI(b,ref o,race.Id);PutState(b,ref o,state);
            if(!SendPresence(serverPeer,Packet(PacketKind.Delta,EncoreStateFeature,OwnActor,Slice(b,o),checked(++encoreStateSequence))))return false;
            EncoreStatesSent++;return true;
        }
        // Host only: the bots it simulates.
        public bool PublishEncoreBots(R28EncoreState[] bots,int count)
        {
            Check();var race=encore;if(State!=R24LanLobbyState.Hosting||race==null||race.Ended||bots==null||count<0||count>bots.Length)return false;
            for(int i=0;i<count;i++){var s=bots[i];if(s.Slot<race.Count&&!race[s.Slot].Human&&ValidEncoreState(s,race))StoreEncoreState(s);else EncoreRejected++;}
            return true;
        }
        public bool TryReadEncoreState(int slot,out R28EncoreState state,out double receivedAt)
        {
            state=default(R28EncoreState);receivedAt=0;var race=encore;if(race==null||slot<0||slot>=race.Count||!encoreHas[slot])return false;
            state=encoreStates[slot];receivedAt=encoreReceivedAt[slot];return true;
        }
        public bool SendEncoreEvent(in R28EncoreEvent e)
        {
            Check();var race=encore;if(race==null||race.Ended||!race.Racing||!ValidEncoreEvent(e,race))return false;
            if(State==R24LanLobbyState.Hosting){ObserveEncoreEvent(race,e);RelayEncoreEvent(race,e,null);EncoreEventsSent++;return true;}
            if(State!=R24LanLobbyState.Connected||race.OwnSlot!=e.Racer&&race.OwnSlot!=e.Target||e.Kind==2||e.Kind==9)return false;
            byte[] b=encoreScratch;int o=0;b[o++]=EncoreEventOp;PutI(b,ref o,race.Id);PutEvent(b,ref o,e);
            QueueEncoreCommand(Slice(b,o));EncoreEventsSent++;ObserveEncoreEvent(race,e);return true;
        }
        public bool TryReceiveEncoreEvent(out R28EncoreEvent e){Check();if(encoreInbox.Count>0){e=encoreInbox.Dequeue();return true;}e=default(R28EncoreEvent);return false;}
        public bool EncoreDeparted(int slot){var race=encore;return race!=null&&race.Departed(slot);}
        public void ReportEncoreResult(int slot,float seconds)
        {
            Check();var race=encore;if(race==null||race.Ended||slot<0||slot>=race.Count||!(seconds>=0)||seconds>3600)return;
            if(State==R24LanLobbyState.Hosting){RecordEncoreFinish(race,slot,seconds);return;}
            if(State!=R24LanLobbyState.Connected||slot!=race.OwnSlot)return;
            byte[] b=encoreScratch;int o=0;b[o++]=EncoreResultOp;PutI(b,ref o,race.Id);b[o++]=(byte)slot;PutF(b,ref o,seconds);QueueEncoreCommand(Slice(b,o));
        }
        // A member leaves the race early (HOME): the host marks it departed unless it already finished; the host itself
        // ends the race instead.
        public void QuitEncore()
        {
            Check();var race=encore;if(race==null||race.Finished)return;
            if(State==R24LanLobbyState.Hosting){if(!race.Ended)CloseEncore(true);return;}
            if(race.Racing&&!race.Ended&&race.finish[race.OwnSlot]<0){race.departed[race.OwnSlot]=true;if(State==R24LanLobbyState.Connected){byte[] b=encoreScratch;int o=0;b[o++]=EncoreQuit;PutI(b,ref o,race.Id);QueueEncoreCommand(Slice(b,o));}}
            // This member is back in the room lobby; the race goes on without it.
            race.Quit=!race.Ended;race.Finished=true;
        }

        // ---- tick ----
        void TickEncore()
        {
            var race=encore;if(race==null)return;
            if(State==R24LanLobbyState.Offline){encore=null;return;}
            if(!race.Finished&&race.Epoch!=Epoch){race.Ended=true;race.Aborted=true;race.ReturnAt=EstimatedHostTime;race.Finished=true;changed=true;}
            if(State==R24LanLobbyState.Hosting)TickEncoreHost(race);
            else if(State==R24LanLobbyState.Connected)while(encoreOutbox.Count>0&&Send(serverPeer,encoreOutbox.Peek()))encoreOutbox.Dequeue();
            if(race.Ended&&!race.Finished&&EstimatedHostTime>=race.ReturnAt){race.Finished=true;changed=true;}
        }
        void TickEncoreHost(R28EncoreRace race)
        {
            if(!race.Finished){
                // Late joiners learn a race is running (they wait in the room lobby); racers never get it twice.
                foreach(var peer in peers.Values)if(peer.Admitted&&peer.EncoreRace!=race.Id&&!race.Ended){
                    peer.EncoreRace=race.Id;Array.Clear(peer.EncoreSent,0,peer.EncoreSent.Length);Array.Clear(peer.EncoreSentAt,0,peer.EncoreSentAt.Length);EnqueueEncore(peer,encoreBeginFrame);
                    for(int i=0;i<race.Count;i++)if(race.departed[i])EnqueueEncore(peer,EncoreDepartFrame(race,i));}
                if(!race.Ended&&clock.Now>=encoreNextDepartureCheck){encoreNextDepartureCheck=clock.Now+.25;
                    for(int i=1;i<race.Count;i++)if(race[i].Human&&!race.departed[i]&&!HasMember(race[i].Actor))MarkEncoreDeparted(race,i);}
                if(!race.Ended){
                    int active=0,racing=0;for(int i=0;i<race.Count;i++)if(race[i].Human&&!race.departed[i]){active++;if(race.finish[i]<0)racing++;}
                    double raceTime=clock.Now-race.StartAt;
                    if(raceTime>=0&&(active==0||racing==0||race.firstHumanFinish>=0&&clock.Now>=race.firstHumanFinish+EncoreFinishGrace||raceTime>EncoreMaxSeconds))CloseEncore(false);
                }
                if(!race.Ended&&clock.Now>=encoreNextRelay){encoreNextRelay=clock.Now+.1;RelayEncoreStates(race);}
            }
            foreach(var pair in peers){var peer=pair.Value;if(!peer.Admitted||peer.MapState!=null||peer.EncoreFrames==null)continue;
                while(peer.EncoreFrames.Count>0&&Send(pair.Key,peer.EncoreFrames.Peek()))peer.EncoreFrames.Dequeue();}
        }
        // Everybody who knows of the race gets the states that changed since their last batch, their own excluded; since
        // 0.4.0 also those who are not flying it, so the room lobby can show it on the map. ~10 Hz, unreliable. A state
        // that stopped changing (finished, parked) is resent once a second, so a dropped last frame is repaired.
        void RelayEncoreStates(R28EncoreRace race)
        {
            foreach(var pair in peers)
            {
                var peer=pair.Value;if(!peer.Admitted||peer.MapState!=null||peer.EncoreRace!=race.Id)continue;int own=race.SlotOf(peer.Actor);
                byte[] b=encoreScratch;int o=0;PutI(b,ref o,race.Id);int countAt=o++;int count=0;
                for(int s=0;s<race.Count;s++){if(s==own||!encoreHas[s]||encoreRevision[s]<=peer.EncoreSent[s]&&clock.Now-peer.EncoreSentAt[s]<1)continue;PutState(b,ref o,encoreStates[s]);peer.EncoreSent[s]=encoreRevision[s];peer.EncoreSentAt[s]=clock.Now;count++;}
                if(count==0)continue;b[countAt]=(byte)count;
                if(SendPresence(pair.Key,Packet(PacketKind.Delta,EncoreStateFeature,OwnActor,Slice(b,o),checked(++encoreStateSequence))))EncoreStatesRelayed+=count;
            }
        }
        void StoreEncoreState(in R28EncoreState s)
        {
            int i=s.Slot;if(encoreHas[i]&&s.Time<encoreStates[i].Time)return;
            encoreStates[i]=s;encoreHas[i]=true;encoreReceivedAt[i]=clock.Now;encoreRevision[i]++;
            var race=encore;if(State==R24LanLobbyState.Hosting&&race!=null&&s.Finish>=0)RecordEncoreFinish(race,i,s.Finish);
        }
        void RecordEncoreFinish(R28EncoreRace race,int slot,float seconds)
        {
            if(race.Ended||slot<0||slot>=race.Count||race.finish[slot]>=0||!(seconds>=0)||seconds>3600)return;
            race.finish[slot]=seconds;if(race[slot].Human&&race.firstHumanFinish<0)race.firstHumanFinish=clock.Now;changed=true;
        }
        void ObserveEncoreEvent(R28EncoreRace race,in R28EncoreEvent e){if(e.Kind==8&&e.Racer<race.Count)RecordEncoreFinish(race,e.Racer,e.Value);}
        void MarkEncoreDeparted(R28EncoreRace race,int slot)
        {
            if(race.departed[slot])return;race.departed[slot]=true;changed=true;
            var frame=EncoreDepartFrame(race,slot);
            foreach(var peer in peers.Values)if(peer.Admitted&&peer.EncoreRace==race.Id&&peer.Actor!=race[slot].Actor)EnqueueEncore(peer,frame);
        }
        byte[] EncoreDepartFrame(R28EncoreRace race,int slot){byte[] b=encoreScratch;int o=0;b[o++]=EncoreDepart;PutI(b,ref o,race.Id);b[o++]=(byte)slot;return EncoreControl(Slice(b,o));}
        // Reliable, ordered, to every racer peer except the one the event came from (no echo).
        void RelayEncoreEvent(R28EncoreRace race,in R28EncoreEvent e,string fromActor)
        {
            byte[] b=encoreScratch;int o=0;b[o++]=EncoreEventOp;PutI(b,ref o,race.Id);PutEvent(b,ref o,e);byte[] frame=null;
            foreach(var peer in peers.Values){if(!peer.Admitted||peer.EncoreRace!=race.Id||peer.Actor==fromActor||race.SlotOf(peer.Actor)<0)continue;
                if(frame==null)frame=EncoreControl(Slice(b,o));EnqueueEncore(peer,frame);EncoreEventsRelayed++;}
        }
        void EnqueueEncore(Peer peer,byte[] frame){if(peer.EncoreFrames==null)peer.EncoreFrames=new Queue<byte[]>(64);if(peer.EncoreFrames.Count>=EncoreQueueCap){peer.EncoreFrames.Dequeue();EncoreRejected++;}peer.EncoreFrames.Enqueue(frame);}
        void QueueEncoreCommand(byte[] payload){if(encoreOutbox.Count>=EncoreQueueCap){encoreOutbox.Dequeue();EncoreRejected++;}encoreOutbox.Enqueue(Packet(PacketKind.Command,EncoreFeature,OwnActor,payload,checked(++encoreCommandSequence)));}
        byte[] EncoreControl(byte[] payload){return Packet(PacketKind.Snapshot,EncoreFeature,OwnActor,payload,checked(++encoreControlSequence));}
        void Inbox(in R28EncoreEvent e){if(encoreInbox.Count>=EncoreQueueCap){encoreInbox.Dequeue();EncoreRejected++;}encoreInbox.Enqueue(e);EncoreEventsReceived++;}

        // ---- receive (hooks in R24LanLobby.Receive) ----
        // Host: an admitted member's frame. True when it was an ENCORE frame (handled or dropped; never a reject).
        bool ReceiveEncoreHost(Peer peer,Packet p)
        {
            bool state=p.Kind==PacketKind.Delta&&p.FeatureId==EncoreStateFeature,command=p.Kind==PacketKind.Command&&p.FeatureId==EncoreFeature;
            if(!state&&!command)return false;
            var race=encore;var b=p.Payload;int slot=race==null?-1:race.SlotOf(peer.Actor);
            if(race==null||race.Ended||b==null||b.Length<5||slot<0||race.departed[slot]){if(command&&race==null)EncoreRejected++;return true;}
            if(state){
                if(p.Sequence<=peer.EncoreLastState)return true;
                if(clock.Now-peer.EncoreRateAt>=1){peer.EncoreRateAt=clock.Now;peer.EncoreRateCount=0;}if(++peer.EncoreRateCount>40){EncoreRejected++;return true;}
                int o=0;if(GetI(b,ref o)!=race.Id||b.Length!=4+EncoreStateBytes)return true;var s=GetState(b,ref o);
                if(s.Slot!=slot||!ValidEncoreState(s,race)){EncoreRejected++;return true;}
                peer.EncoreLastState=p.Sequence;StoreEncoreState(s);EncoreStatesReceived++;return true;
            }
            int at=0;byte op=b[at++];if(GetI(b,ref at)!=race.Id)return true;
            if(op==EncoreEventOp&&b.Length==5+EncoreEventBytes){
                var e=GetEvent(b,ref at);
                // Own racer, or the target of a shot/bump it accepted; bot-only kinds (Mine, Chat) come from the host alone.
                if(!ValidEncoreEvent(e,race)||e.Racer!=slot&&e.Target!=slot||e.Kind==2||e.Kind==9){EncoreRejected++;return true;}
                ObserveEncoreEvent(race,e);Inbox(e);RelayEncoreEvent(race,e,peer.Actor);return true;
            }
            if(op==EncoreQuit&&b.Length==5){MarkEncoreDeparted(race,slot);return true;}
            if(op==EncoreResultOp&&b.Length==10){int s=b[at++];float seconds=GetF(b,ref at);if(s==slot)RecordEncoreFinish(race,s,seconds);else EncoreRejected++;return true;}
            EncoreRejected++;return true;
        }
        // Member: a frame from the host (session and host actor already checked). True when it was an ENCORE frame.
        bool ReceiveEncoreGuest(Packet p)
        {
            bool state=p.Kind==PacketKind.Delta&&p.FeatureId==EncoreStateFeature,control=p.Kind==PacketKind.Snapshot&&p.FeatureId==EncoreFeature;
            if(!state&&!control)return false;var b=p.Payload;
            if(state){
                var race=encore;if(State!=R24LanLobbyState.Connected||race==null||race.Ended||b==null||b.Length<5){DroppedUnreliableFrames++;return true;}
                int o=0;if(GetI(b,ref o)!=race.Id)return true;int count=b[o++];if(count>race.Count||b.Length!=5+count*EncoreStateBytes){EncoreRejected++;return true;}
                for(int i=0;i<count;i++){var s=GetState(b,ref o);if(s.Slot>=race.Count||s.Slot==race.OwnSlot||!ValidEncoreState(s,race)){EncoreRejected++;continue;}StoreEncoreState(s);EncoreStatesReceived++;}
                return true;
            }
            if(p.Sequence<=encoreLastControl||b==null||b.Length<5){EncoreRejected++;return true;}encoreLastControl=p.Sequence;
            int at=0;byte op=b[at++];int id=GetI(b,ref at);
            if(op==EncoreBegin){var race=ReadEncoreBegin(b,at,id,p.Epoch);if(race==null){EncoreRejected++;return true;}encore=race;ResetEncoreStore();changed=true;return true;}
            var current=encore;if(current==null||current.Id!=id)return true;
            if(op==EncoreEventOp&&b.Length==5+EncoreEventBytes){var e=GetEvent(b,ref at);if(ValidEncoreEvent(e,current)&&!current.Ended){ObserveEncoreEvent(current,e);Inbox(e);}else EncoreRejected++;return true;}
            if(op==EncoreDepart&&b.Length==6){int s=b[at];if(s<current.Count)current.departed[s]=true;changed=true;return true;}
            if(op==EncoreEnd&&b.Length>=15){
                double returnAt=GetD(b,ref at);bool aborted=b[at++]==1;int count=b[at++];if(!Finite(returnAt)||count>current.Count||b.Length!=15+count*11){EncoreRejected++;return true;}
                var rows=new R28EncoreResult[count];
                for(int i=0;i<count;i++){int s=b[at++],place=b[at++],flags=b[at++];float finish=GetF(b,ref at),progress=GetF(b,ref at);if(s>=current.Count){EncoreRejected++;return true;}
                    rows[i]=new R28EncoreResult{Slot=(byte)s,Place=place,Departed=(flags&1)!=0,Finish=finish,Progress=progress,Human=current[s].Human,Name=current[s].Name};if(rows[i].Departed)current.departed[s]=true;if(finish>=0)current.finish[s]=finish;}
                current.results=rows;current.ReturnAt=returnAt;current.Aborted=aborted;current.Ended=true;changed=true;return true;
            }
            EncoreRejected++;return true;
        }
        R28EncoreRace ReadEncoreBegin(byte[] b,int at,int id,long epoch)
        {
            if(id<=0||b.Length<at+4+8+1)return null;int seed=GetI(b,ref at);double startAt=GetD(b,ref at);int count=b[at++];
            if(seed<=0||!Finite(startAt)||startAt<0||count<1||count>R28EncoreRace.MaxRacers)return null;
            var slots=new R28EncoreSlot[count];string track="soundhole",heading="",tonight="";
            try{using(var m=new MemoryStream(b,at,b.Length-at,false))using(var r=new BinaryReader(m,Utf8)){
                for(int i=0;i<count;i++){byte flags=r.ReadByte();int look=r.ReadByte();bool human=(flags&1)!=0;string actor=human?Read(r,64):null;if(flags>1||human&&look>=R28EncoreRace.MaxRacers||!human&&look>=EncorePersonas.Length)return null;
                    string name=human?EncoreMemberName(actor,i):EncorePersonas[look];slots[i]=new R28EncoreSlot{Slot=(byte)i,Human=human,Actor=actor,Name=name,Look=look};}
                track=Read(r,48);heading=r.ReadBoolean()?Read(r,48):"";tonight=r.ReadBoolean()?Read(r,64):"";
                if(m.Position!=m.Length||!slots[0].Human||slots[0].Actor!=hostActor)return null;}}
            catch(InvalidDataException){return null;}catch(IOException){return null;}catch(ArgumentException){return null;}
            return new R28EncoreRace(id,seed,epoch,startAt,slots,OwnActor,track,heading,tonight);
        }
        string EncoreMemberName(string actor,int slot){foreach(var m in members)if(m.Actor==actor)return m.Name;return actor==OwnActor&&displayName!=null?displayName:"PLAYER "+(slot+1);}
        byte[] EncoreBeginPayload(R28EncoreRace race)
        {
            using(var m=new MemoryStream())using(var w=new BinaryWriter(m,Utf8)){
                w.Write(EncoreBegin);w.Write(race.Id);w.Write(race.Seed);w.Write(race.StartAt);w.Write((byte)race.Count);
                for(int i=0;i<race.Count;i++){var s=race[i];w.Write((byte)(s.Human?1:0));w.Write((byte)s.Look);if(s.Human)Write(w,s.Actor,64);}
                Write(w,race.Track,48);w.Write(race.Heading.Length>0);if(race.Heading.Length>0)Write(w,race.Heading,48);w.Write(race.Tonight.Length>0);if(race.Tonight.Length>0)Write(w,race.Tonight,64);
                return m.ToArray();}
        }

        // ---- validation and allocation-free codecs (little-endian, like BinaryWriter) ----
        static bool Near(float v,float limit){return !float.IsNaN(v)&&!float.IsInfinity(v)&&Math.Abs(v)<=limit;}
        static bool Near(Float3 v,float limit){return Near(v.X,limit)&&Near(v.Y,limit)&&Near(v.Z,limit);}
        static bool ValidEncoreState(in R28EncoreState s,R28EncoreRace race)
        {return s.Slot<race.Count&&Near(s.Progress,1e6f)&&Near(s.Lat,1e4f)&&Near(s.Vert,1e4f)&&Near(s.Position,1e5f)&&Near(s.Velocity,2000)&&(s.Finish==-1||s.Finish>=0&&s.Finish<=3600)&&Finite(s.Time)&&s.Time>=-120&&s.Time<=3600;}
        static bool ValidEncoreEvent(in R28EncoreEvent e,R28EncoreRace race)
        {return e.Kind>=1&&e.Kind<=13&&(e.Racer<race.Count||e.Racer==255)&&(e.Target<race.Count||e.Target==255)&&Finite(e.Time)&&e.Time>=-120&&e.Time<=3600&&Near(e.At,1e5f)&&Near(e.Dir,1e5f)&&Near(e.Value,1e5f);}
        static byte[] Slice(byte[] b,int count){var copy=new byte[count];Buffer.BlockCopy(b,0,copy,0,count);return copy;}
        static void PutI(byte[] b,ref int o,int v){b[o++]=(byte)v;b[o++]=(byte)(v>>8);b[o++]=(byte)(v>>16);b[o++]=(byte)(v>>24);}
        static void PutF(byte[] b,ref int o,float v){PutI(b,ref o,BitConverter.SingleToInt32Bits(v));}
        static void PutD(byte[] b,ref int o,double v){long l=BitConverter.DoubleToInt64Bits(v);PutI(b,ref o,(int)l);PutI(b,ref o,(int)(l>>32));}
        static void PutV(byte[] b,ref int o,Float3 v){PutF(b,ref o,v.X);PutF(b,ref o,v.Y);PutF(b,ref o,v.Z);}
        static int GetI(byte[] b,ref int o){int v=b[o]|b[o+1]<<8|b[o+2]<<16|b[o+3]<<24;o+=4;return v;}
        static float GetF(byte[] b,ref int o){return BitConverter.Int32BitsToSingle(GetI(b,ref o));}
        static double GetD(byte[] b,ref int o){long lo=(uint)GetI(b,ref o),hi=GetI(b,ref o);return BitConverter.Int64BitsToDouble(lo|hi<<32);}
        static Float3 GetV(byte[] b,ref int o){float x=GetF(b,ref o),y=GetF(b,ref o),z=GetF(b,ref o);return new Float3(x,y,z);}
        static void PutState(byte[] b,ref int o,in R28EncoreState s){b[o++]=s.Slot;PutF(b,ref o,s.Progress);PutF(b,ref o,s.Lat);PutF(b,ref o,s.Vert);PutV(b,ref o,s.Position);PutV(b,ref o,s.Velocity);b[o++]=s.Flags;PutF(b,ref o,s.Finish);PutD(b,ref o,s.Time);}
        static R28EncoreState GetState(byte[] b,ref int o){var s=new R28EncoreState();s.Slot=b[o++];s.Progress=GetF(b,ref o);s.Lat=GetF(b,ref o);s.Vert=GetF(b,ref o);s.Position=GetV(b,ref o);s.Velocity=GetV(b,ref o);s.Flags=b[o++];s.Finish=GetF(b,ref o);s.Time=GetD(b,ref o);return s;}
        static void PutEvent(byte[] b,ref int o,in R28EncoreEvent e){b[o++]=e.Kind;b[o++]=e.Racer;b[o++]=e.Target;b[o++]=(byte)e.Id;b[o++]=(byte)(e.Id>>8);PutD(b,ref o,e.Time);PutV(b,ref o,e.At);PutV(b,ref o,e.Dir);PutF(b,ref o,e.Value);}
        static R28EncoreEvent GetEvent(byte[] b,ref int o){var e=new R28EncoreEvent();e.Kind=b[o++];e.Racer=b[o++];e.Target=b[o++];e.Id=(ushort)(b[o]|b[o+1]<<8);o+=2;e.Time=GetD(b,ref o);e.At=GetV(b,ref o);e.Dir=GetV(b,ref o);e.Value=GetF(b,ref o);return e;}
    }
}
