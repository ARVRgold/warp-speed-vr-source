#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;using System.Collections.Generic;using System.Globalization;using Ashfall.Core;using Ashfall.Modules.Networking;
using Ashfall.Integration.Playable.Networking;using UnityEditor;using UnityEngine;
namespace Ashfall.Editor.Playable
{
    // ENCORE online room protocol smoke (campaign/speed/encore-online/net/). Real R24LanLobby instances (one host, guests)
    // over an in-memory transport with per-link latency, every 7th unreliable frame dropped, and a different local clock
    // base per member. Simulated time, no scene, no Unity transport. Checks race begin (same roster/seed/start), clock
    // agreement, state relay (guest -> host -> other guest, bots from the host), event relay without echo, the host's
    // sender checks, departure, finish-driven end with one results board, return-to-lobby timing, late joiners, abort.
    //   tools/encore-net-smoke.sh <out dir>   (prints "ENCORE NET ..." lines and "ENCORE NET SMOKE PASS")
    public static class R28EncoreNetSmoke
    {
        sealed class Msg{public double At;public long Order;public Link Via;public byte[] Bytes;}
        sealed class Link{public End To;public string SeenAs;public double Delay;public bool Open=true;}
        sealed class Net{public double Now;public long Order;public readonly List<Msg> Wire=new List<Msg>();public int Dropped;int unreliable;
            public bool DropUnreliable(){return ++unreliable%7==0;}}
        sealed class End:IPumpedTransport
        {
            readonly Net net;public readonly string Name;public readonly double ClockBase;public R24LanLobby Lobby;
            public readonly Dictionary<string,Link> Links=new Dictionary<string,Link>(StringComparer.Ordinal);readonly Queue<KeyValuePair<string,byte[]>> inbox=new Queue<KeyValuePair<string,byte[]>>();
            public End(Net net,string name,double clockBase){this.net=net;Name=name;ClockBase=clockBase;}
            public double Local{get{return net.Now+ClockBase;}}
            public void Send(string peer,byte[] payload,bool reliable)
            {
                Link link;if(!Links.TryGetValue(peer,out link)||!link.Open)return;
                if(!reliable&&net.DropUnreliable()){net.Dropped++;return;}
                net.Wire.Add(new Msg{At=net.Now+link.Delay,Order=++net.Order,Via=link,Bytes=(byte[])payload.Clone()});
            }
            public void Pump()
            {
                var due=new List<Msg>();foreach(var m in net.Wire)if(m.Via.To==this&&m.At<=net.Now)due.Add(m);
                due.Sort(delegate(Msg a,Msg b){int c=a.At.CompareTo(b.At);return c!=0?c:a.Order.CompareTo(b.Order);});
                foreach(var m in due){net.Wire.Remove(m);if(m.Via.Open)inbox.Enqueue(new KeyValuePair<string,byte[]>(m.Via.SeenAs,m.Bytes));}
            }
            public bool TryReceive(out string peer,out byte[] payload){if(inbox.Count==0){peer=null;payload=null;return false;}var m=inbox.Dequeue();peer=m.Key;payload=m.Value;return true;}
            public void Dispose(){}
        }
        static readonly List<string> lines=new List<string>();
        static void Note(string line){lines.Add(line);Debug.Log(line);}
        static void Need(bool ok,string what){if(!ok)throw new InvalidOperationException("ENCORE NET FAIL: "+what);Note("ENCORE NET ok   "+what);}
        static string F(double v){return v.ToString("0.000",CultureInfo.InvariantCulture);}

        public static void Run()
        {
            int exit=1;
            try{Check();exit=0;Note("ENCORE NET SMOKE PASS");}
            catch(Exception e){Debug.LogError(e.ToString());Note("ENCORE NET SMOKE FAIL: "+e.Message);}
            finally{string dir=Argument("-encoreNetOutput");if(dir!=null){System.IO.Directory.CreateDirectory(dir);System.IO.File.WriteAllLines(System.IO.Path.Combine(dir,"encore-net-smoke.txt"),lines.ToArray());}}
            if(Application.isBatchMode)EditorApplication.Exit(exit);
        }
        static string Argument(string name){var a=Environment.GetCommandLineArgs();for(int i=0;i<a.Length-1;i++)if(a[i]==name)return a[i+1];return null;}

        static Net net;static End host;static readonly List<End> all=new List<End>();
        static void Step(double seconds){double until=net.Now+seconds;while(net.Now<until-1e-9){net.Now+=1.0/60;foreach(var e in all)if(e.Lobby!=null&&e.Lobby.State!=R24LanLobbyState.Offline)e.Lobby.Tick(e.Local);}}
        static bool StepUntil(Func<bool> done,double seconds){double until=net.Now+seconds;while(net.Now<until){if(done())return true;Step(1.0/60);}return done();}
        static End Guest(string name,string connection,double clockBase,double up,double down)
        {
            var g=new End(net,name,clockBase);all.Add(g);
            g.Links["host"]=new Link{To=host,SeenAs=connection,Delay=up};host.Links[connection]=new Link{To=g,SeenAs="host",Delay=down};
            g.Lobby=new R24LanLobby(g,delegate(string id){Close(g,id);},delegate{return Guid.NewGuid().ToString("N");},R24LanPeer.LobbyContent);
            host.Lobby.TransportConnected(connection);g.Lobby.StartClient("host",name,g.Local);return g;
        }
        static void Close(End from,string id){Link link;if(!from.Links.TryGetValue(id,out link)||!link.Open)return;link.Open=false;Note("ENCORE NET link closed by "+from.Name+": "+id);}
        static void Leave(End g,string connection)
        {
            g.Links["host"].Open=false;host.Links[connection].Open=false;g.Lobby.Dispose();g.Lobby=null;host.Lobby.TransportDisconnected(connection);
        }
        static int SlotOf(R28EncoreRace race,string actor){for(int i=0;i<race.Count;i++)if(race[i].Human&&race[i].Actor==actor)return i;return -1;}
        static R28EncoreState State(int slot,float progress,double time){return new R28EncoreState{Slot=(byte)slot,Progress=progress,Lat=1.5f,Vert=-2f,Position=new Float3(10,600+slot,progress),Velocity=new Float3(0,0,40),Flags=0,Finish=-1,Time=time};}
        static R28EncoreEvent Event(byte kind,int racer,int target,ushort id,double time,float value){return new R28EncoreEvent{Kind=kind,Racer=(byte)racer,Target=(byte)target,Id=id,Time=time,At=new Float3(1,2,3),Dir=new Float3(0,0,1),Value=value};}
        static int Drain(R24LanLobby lobby,List<R28EncoreEvent> into){int n=0;R28EncoreEvent e;while(lobby.TryReceiveEncoreEvent(out e)){into?.Add(e);n++;}return n;}

        static void Check()
        {
            lines.Clear();all.Clear();net=new Net();
            host=new End(net,"host",3.25);all.Add(host);
            host.Lobby=new R24LanLobby(host,delegate(string id){Close(host,id);},delegate{return Guid.NewGuid().ToString("N");},R24LanPeer.LobbyContent);
            host.Lobby.StartHost("ENCORE TEST","Hosty",Ashfall.Integration.Playable.World.R23MapCatalog.DefaultId,new string('a',64),0);
            // Different local clock bases and one-way latencies: A 25/25 ms, B 60 ms up / 30 ms down (asymmetric: the clock
            // estimate is then off by about half the difference, 15 ms, which is what the race sees on a lopsided link).
            var a=Guest("Ada","c-a",1000.5,.025,.025);var b=Guest("Bo","c-b",77.125,.060,.030);
            Need(StepUntil(delegate{return a.Lobby.State==R24LanLobbyState.Connected&&b.Lobby.State==R24LanLobbyState.Connected&&host.Lobby.MemberCount==3;},10),"two guests joined the room (3 members)");
            Need(StepUntil(delegate{return a.Lobby.ClockSynchronized&&b.Lobby.ClockSynchronized;},10),"guest clocks synchronized");
            Step(2.5);

            // ---- race 1: begin ----
            Need(host.Lobby.BeginEncore(424242),"host BeginEncore");
            var hr=host.Lobby.Encore;Need(hr.Count==6&&hr.Humans==3&&hr.OwnSlot==0&&hr[0].Actor==host.Lobby.OwnActor,"host roster: 3 humans (host first) + 3 bots = 6");
            Need(!host.Lobby.BeginEncore(1),"a second BeginEncore during a race is refused");
            Need(StepUntil(delegate{return a.Lobby.Encore!=null&&b.Lobby.Encore!=null;},2),"race begin reached both guests");
            foreach(var g in new[]{a,b}){var r=g.Lobby.Encore;bool same=r.Id==hr.Id&&r.Seed==hr.Seed&&r.StartAt==hr.StartAt&&r.Count==hr.Count;
                for(int i=0;i<r.Count;i++)same&=r[i].Human==hr[i].Human&&r[i].Actor==hr[i].Actor&&r[i].Name==hr[i].Name&&r[i].Look==hr[i].Look;
                Need(same,g.Name+": same race id/seed/start/roster as the host ("+hr.Id+", seed "+r.Seed+", start "+F(r.StartAt)+", "+String.Join(",",Names(r))+")");
                Need(r.Racing&&r.OwnSlot==SlotOf(hr,g.Lobby.OwnActor),g.Name+": own slot "+r.OwnSlot);}
            int sa=a.Lobby.Encore.OwnSlot,sb=b.Lobby.Encore.OwnSlot;
            // ---- clock agreement ----
            double worst=0;for(int i=0;i<20;i++){Step(.25);double h=host.Lobby.EncoreHostTime(host.Local);worst=Math.Max(worst,Math.Max(Math.Abs(a.Lobby.EncoreHostTime(a.Local)-h),Math.Abs(b.Lobby.EncoreHostTime(b.Local)-h)));}
            Note("ENCORE NET clock: worst |guest host-time - host| over 5 s = "+F(worst*1000)+" ms (A 25/25 ms, B 60 up/30 down, 60 Hz ticks)");
            Need(worst<.035,"clock agreement within 35 ms");
            StepUntil(delegate{return host.Lobby.EncoreHostTime(host.Local)>=hr.StartAt+1;},10);
            double raceTime=host.Lobby.EncoreHostTime(host.Local)-hr.StartAt;

            // ---- state relay ----
            Need(a.Lobby.PublishEncoreState(State(sa,123.5f,raceTime)),"guest A publishes its state");
            Need(!a.Lobby.PublishEncoreState(State(sb,1,raceTime)),"guest A cannot publish B's slot");
            var bots=new[]{State(3,90,raceTime),State(4,80,raceTime),State(5,70,raceTime)};Need(host.Lobby.PublishEncoreBots(bots,3),"host publishes 3 bot states");
            Need(host.Lobby.PublishEncoreState(State(0,140,raceTime)),"host publishes its own state");
            Step(.4);
            R28EncoreState s;double at;
            Need(host.Lobby.TryReadEncoreState(sa,out s,out at)&&s.Progress==123.5f&&s.Lat==1.5f,"host has A's state");
            Need(b.Lobby.TryReadEncoreState(sa,out s,out at)&&s.Progress==123.5f&&s.Position.Z==123.5f&&s.Time==raceTime,"guest B has A's state through the host");
            Need(a.Lobby.TryReadEncoreState(4,out s,out at)&&s.Progress==80&&b.Lobby.TryReadEncoreState(5,out s,out at)&&s.Progress==70,"both guests have the host's bot states");
            Need(a.Lobby.TryReadEncoreState(0,out s,out at)&&s.Progress==140,"guest A has the host's own state");
            Need(!a.Lobby.TryReadEncoreState(sa,out s,out at),"guest A never gets its own state back");
            // Latest wins: 20 states at 10 Hz with drops; B ends on A's last one.
            // A racer that then stops changing still reaches B: the host resends an unchanged state once a second.
            for(int i=1;i<=20;i++){a.Lobby.PublishEncoreState(State(sa,123.5f+i,raceTime+.1*i));Step(.1);}Step(2.5);
            Need(b.Lobby.TryReadEncoreState(sa,out s,out at)&&s.Progress==143.5f,"latest state wins at B after 20 updates with every 7th unreliable frame dropped (B sees "+s.Progress+")");
            // An older state never replaces a newer one.
            a.Lobby.PublishEncoreState(State(sa,5,raceTime));Step(.4);
            Need(b.Lobby.TryReadEncoreState(sa,out s,out at)&&s.Progress==143.5f,"an older state does not replace a newer one");

            // ---- events: relay without echo ----
            var got=new List<R28EncoreEvent>();Drain(host.Lobby,null);Drain(a.Lobby,null);Drain(b.Lobby,null);
            Need(a.Lobby.SendEncoreEvent(Event(1,sa,3,7,raceTime,.5f)),"guest A sends Fire");Step(.4);
            int hn=Drain(host.Lobby,got),an=Drain(a.Lobby,null),bn=Drain(b.Lobby,got);
            Need(hn==1&&bn==1&&an==0&&got[0].Kind==1&&got[0].Racer==sa&&got[0].Id==7&&got[1].Value==.5f,"A's Fire reached host and B, not echoed to A ("+hn+"/"+bn+"/"+an+")");
            got.Clear();Need(host.Lobby.SendEncoreEvent(Event(9,3,255,2,raceTime,0)),"host sends a bot Chat");Step(.4);
            hn=Drain(host.Lobby,null);an=Drain(a.Lobby,got);bn=Drain(b.Lobby,got);
            Need(hn==0&&an==1&&bn==1&&got[0].Kind==9&&got[0].Racer==3,"host Chat reached both guests, not echoed to the host");
            Need(b.Lobby.SendEncoreEvent(Event(3,3,sb,11,raceTime,.4f)),"guest B sends an accepted Hit as the target (bot shooter)");Step(.4);
            hn=Drain(host.Lobby,null);an=Drain(a.Lobby,null);bn=Drain(b.Lobby,null);Need(hn==1&&an==1&&bn==0,"B's Hit relayed to host and A only");
            Need(!a.Lobby.SendEncoreEvent(Event(2,sa,255,1,raceTime,0))&&!a.Lobby.SendEncoreEvent(Event(1,sb,3,1,raceTime,0)),"guest refuses bot-only kinds and events for another racer");
            // Ordered burst: 30 reliable events arrive in order at B.
            got.Clear();for(int i=0;i<30;i++)a.Lobby.SendEncoreEvent(Event(6,sa,255,(ushort)(100+i),raceTime,0));Step(.5);Drain(b.Lobby,got);
            bool ordered=got.Count==30;for(int i=0;ordered&&i<30;i++)ordered=got[i].Id==100+i;Need(ordered,"30 reliable events arrive at B complete and in order");Drain(host.Lobby,null);

            // ---- finish, departure, end ----
            Need(a.Lobby.SendEncoreEvent(Event(8,sa,255,0,200,200)),"guest A finishes (200 s)");Step(.4);
            Need(hr.FinishOf(sa)==200&&!hr.Ended,"host recorded A's finish; race goes on");
            Leave(b,"c-b");all.Remove(b);
            Need(StepUntil(delegate{return hr.Departed(sb)&&a.Lobby.Encore.Departed(sb);},2),"B left: departed on host and on A");
            Need(!hr.Ended,"race still running while the host races");
            host.Lobby.PublishEncoreBots(new[]{State(3,4000,raceTime+2),State(4,4100,raceTime+2),State(5,3900,raceTime+2)},3);
            Need(host.Lobby.SendEncoreEvent(Event(8,0,255,0,210,210)),"host finishes (210 s)");
            Need(StepUntil(delegate{return a.Lobby.Encore.Ended;},2)&&hr.Ended&&!hr.Aborted,"every human finished or left: race ended on host and A");
            var hres=hr.Results;var ares=a.Lobby.Encore.Results;bool board=hres.Length==ares.Length&&hres.Length==5+1;
            for(int i=0;board&&i<hres.Length;i++)board=hres[i].Slot==ares[i].Slot&&hres[i].Place==ares[i].Place&&hres[i].Finish==ares[i].Finish&&hres[i].Departed==ares[i].Departed&&hres[i].Name==ares[i].Name;
            Note("ENCORE NET results: "+Board(hres));
            Need(board,"A's results board equals the host's");
            Need(hres[0].Slot==sa&&hres[0].Place==1&&hres[1].Slot==0&&hres[1].Place==2&&hres[2].Slot==4&&hres[5].Slot==sb&&hres[5].Departed&&hres[5].Place==0,"places: A 1st, host 2nd, bots by progress, departed B unplaced");
            Need(a.Lobby.Encore.ReturnAt==hr.ReturnAt&&Math.Abs(hr.ReturnAt-host.Lobby.EncoreHostTime(host.Local)-R24LanLobby.EncoreResultsSeconds)<.5,"same ReturnAt (~10 s results hold)");
            Step(R24LanLobby.EncoreResultsSeconds-1);Need(host.Lobby.EncoreInProgress&&a.Lobby.EncoreInProgress,"still on the results board before ReturnAt");
            Step(1.5);Need(!host.Lobby.EncoreInProgress&&!a.Lobby.EncoreInProgress,"after ReturnAt the room is back in its lobby on host and A");

            // ---- race 2: late joiner waits, guest quits, host abort ----
            Need(host.Lobby.BeginEncore(99),"host begins race 2");var r2=host.Lobby.Encore;
            Need(r2.Count==6&&r2.Humans==2,"race 2 grid: 2 humans + 4 bots");
            Need(StepUntil(delegate{return a.Lobby.Encore!=null&&a.Lobby.Encore.Id==r2.Id;},2),"race 2 reached A");
            var c=Guest("Cy","c-c",5.0,.040,.040);
            Need(StepUntil(delegate{return c.Lobby.Encore!=null;},5),"late joiner C learns a race is running");
            Need(!c.Lobby.Encore.Racing&&c.Lobby.Encore.Id==r2.Id&&c.Lobby.EncoreInProgress,"C is not on the grid and waits (race in progress)");
            // 0.4.0: C sees the race it is not in.
            Need(c.Lobby.EncoreWatching&&!a.Lobby.EncoreWatching&&!host.Lobby.EncoreWatching,"C watches; the two on the grid do not");
            StepUntil(delegate{return host.Lobby.EncoreHostTime(host.Local)>=r2.StartAt;},10);
            int sa2=a.Lobby.Encore.OwnSlot;a.Lobby.QuitEncore();
            Need(StepUntil(delegate{return r2.Departed(sa2);},2)&&!a.Lobby.EncoreInProgress,"A quits race 2: departed on host, A back in the room lobby");
            double t2=Math.Max(0,host.Lobby.EncoreHostTime(host.Local)-r2.StartAt);host.Lobby.PublishEncoreState(State(0,321,t2));host.Lobby.PublishEncoreBots(new[]{State(2,222,t2),State(3,333,t2)},2);Step(1.6);
            R28EncoreState w;double wat;foreach(var g in new[]{a,c})Need(g.Lobby.EncoreWatching&&g.Lobby.TryReadEncoreState(0,out w,out wat)&&w.Progress==321&&g.Lobby.TryReadEncoreState(3,out w,out wat)&&w.Progress==333,g.Name+" watches: the host and the bots still move on its map");
            Need(c.Lobby.Encore.Departed(sa2)&&!c.Lobby.PublishEncoreState(State(0,1,t2))&&!c.Lobby.SendEncoreEvent(Event(6,0,255,1,t2,0)),"C saw A leave, and cannot speak for a racer");
            var d=Guest("Di","c-d",9.0,.030,.030);Need(StepUntil(delegate{return d.Lobby.EncoreWatching&&d.Lobby.Encore.Departed(sa2);},6),"D comes even later and learns who is already out");
            Need(StepUntil(delegate{return d.Lobby.TryReadEncoreState(0,out w,out wat)&&w.Progress==321;},3),"D gets the states that no longer change");
            Need(!host.Lobby.BeginEncore(5),"no new race while one is flown");Leave(d,"c-d");all.Remove(d);Step(.5);
            Need(host.Lobby.EndEncore()&&r2.Aborted,"host ends race 2 (HOME)");
            Need(StepUntil(delegate{return c.Lobby.Encore!=null&&c.Lobby.Encore.Ended&&!c.Lobby.EncoreInProgress;},2)&&!host.Lobby.EncoreInProgress,"abort reaches everyone; room free at once");
            Need(host.Lobby.BeginEncore(7)&&host.Lobby.Encore.Humans==3,"race 3 takes the late joiner (3 humans)");
            Need(StepUntil(delegate{return c.Lobby.Encore.Id==host.Lobby.Encore.Id&&c.Lobby.Encore.Racing;},2),"C races in race 3");
            host.Lobby.EndEncore();Step(1);

            RoomCheck(a,c);

            // ---- the club channel (0.3.0): cards, tapes, the room's MIXTAPE ----
            ClubCheck(a,c);

            int rejected=host.Lobby.RejectedFrames+a.Lobby.RejectedFrames+c.Lobby.RejectedFrames;
            Note("ENCORE NET counters: host statesRecv="+host.Lobby.EncoreStatesReceived+" statesRelayed="+host.Lobby.EncoreStatesRelayed+" eventsRelayed="+host.Lobby.EncoreEventsRelayed+" encoreRejected="+host.Lobby.EncoreRejected+" | A statesSent="+a.Lobby.EncoreStatesSent+" statesRecv="+a.Lobby.EncoreStatesReceived+" eventsRecv="+a.Lobby.EncoreEventsReceived+" | unreliable dropped by the wire="+net.Dropped+" | lobby rejected frames="+rejected);
            Need(rejected==0,"no lobby frame rejected anywhere (no disconnects)");
            Need(host.Lobby.State==R24LanLobbyState.Hosting&&a.Lobby.State==R24LanLobbyState.Connected&&c.Lobby.State==R24LanLobbyState.Connected,"everyone still in the room");
            foreach(var e in all)if(e.Lobby!=null)e.Lobby.Dispose();
        }
        // 0.4.0: rematch from the results, a missing track, TONIGHT in a room, a full room, and the host going home.
        static void RoomCheck(End a,End c)
        {
            string ia=a.Lobby.OwnActor,ic=c.Lobby.OwnActor;
            // C does not have the track.
            Need(host.Lobby.BeginEncore(31,3,"star-jar","","",delegate(string actor){return actor==ic;}),"room: a race on a track C does not have");var r=host.Lobby.Encore;
            Need(StepUntil(delegate{return a.Lobby.Encore.Id==r.Id&&c.Lobby.Encore.Id==r.Id;},2)&&r.Humans==2&&r.Count==6&&SlotOf(r,ic)<0&&a.Lobby.Encore.Racing&&c.Lobby.EncoreWatching&&c.Lobby.Encore.Track=="star-jar","room: C is not on the grid and watches; A races; bots fill the grid to 6");
            StepUntil(delegate{return host.Lobby.EncoreHostTime(host.Local)>=r.StartAt+1;},10);
            a.Lobby.SendEncoreEvent(Event(8,a.Lobby.Encore.OwnSlot,255,0,100,100));host.Lobby.SendEncoreEvent(Event(8,0,255,0,101,101));
            Need(StepUntil(delegate{return r.Ended&&a.Lobby.Encore.Ended&&c.Lobby.Encore.Ended;},3)&&c.Lobby.Encore.Results.Length==6&&c.Lobby.Encore.Results[0].Name=="Ada","room: the result reaches C as well");
            // AGAIN and NEXT TRACK: straight from the results.
            Need(host.Lobby.EncoreInProgress,"room: the results are up");
            Need(host.Lobby.BeginEncore(32,3,"forge:screamline","TONIGHT: THE GATECRASHER","2026-12-24/gatecrasher/123456789",null,1),"room: the next race starts from the results");var n=host.Lobby.Encore;
            Need(r.Finished&&n.Id!=r.Id&&StepUntil(delegate{return a.Lobby.Encore.Id==n.Id&&c.Lobby.Encore.Id==n.Id;},2)&&a.Lobby.Encore.Racing&&c.Lobby.Encore.Racing&&!a.Lobby.Encore.Ended,"room: everybody goes along, C too");
            foreach(var g in new[]{a,c}){var x=g.Lobby.Encore;Need(x.Tonight=="2026-12-24/gatecrasher/123456789"&&x.Heading=="TONIGHT: THE GATECRASHER"&&x.Track=="forge:screamline"&&x.Count==6&&!x[5].Human&&x[5].Name=="FEEDBACK"&&x[5].Look==6,"room: "+g.Name+" knows TONIGHT's day, twist and seed, and the headliner on the last slot");}
            Need(!host.Lobby.BeginEncore(33),"room: but never into a race that runs");host.Lobby.EndEncore();Step(1);
            // Eight in a room, the longest words there are.
            var more=new List<End>();for(int i=0;i<5;i++)more.Add(Guest("Guest Number "+i,"c-m"+i,3+i,.03,.03));
            Need(StepUntil(delegate{foreach(var g in more)if(g.Lobby.State!=R24LanLobbyState.Connected||!g.Lobby.ClockSynchronized)return false;return host.Lobby.MemberCount==8;},20),"room: eight people");
            Need(host.Lobby.BeginEncore(int.MaxValue,3,new string('t',48),new string('h',48),new string('n',64),null,2),"room: a race of eight with the longest track, heading and TONIGHT");var big=host.Lobby.Encore;
            Need(big.Humans==8&&big.Count==8,"room: eight humans, no bot and no headliner");
            Need(StepUntil(delegate{foreach(var g in all)if(g.Lobby.Encore==null||g.Lobby.Encore.Id!=big.Id||!g.Lobby.Encore.Racing)return false;return true;},3),"room: it reached all eight, each has a slot");
            StepUntil(delegate{return host.Lobby.EncoreHostTime(host.Local)>=big.StartAt+1;},10);double t=host.Lobby.EncoreHostTime(host.Local)-big.StartAt;
            bool told=true;for(int i=0;i<10;i++){foreach(var g in all)told&=g.Lobby.PublishEncoreState(State(g.Lobby.Encore.OwnSlot,1000+g.Lobby.Encore.OwnSlot,t+.1*i));Step(.1);}Need(told,"room: all eight say where they are, ten times a second");Step(2);
            foreach(var g in all){int seen=0;R28EncoreState s;double at;for(int i=0;i<8;i++)if(i!=g.Lobby.Encore.OwnSlot&&g.Lobby.TryReadEncoreState(i,out s,out at)&&s.Progress==1000+i)seen++;Need(seen==7,"room: "+g.Name+" sees the seven others");}
            // Everybody but A and C goes home in the middle.
            for(int i=0;i<more.Count;i++){Leave(more[i],"c-m"+i);all.Remove(more[i]);}
            Need(StepUntil(delegate{return a.Lobby.MemberCount==3&&a.Lobby.Encore.Departed(7);},4),"room: five left in the middle, A sees them out");host.Lobby.EndEncore();Step(1);
            HostGoesHome();
        }
        // The host's headset goes dark in the middle of a race: the guests are told, nobody hangs. In a net of its own.
        static void HostGoesHome()
        {
            var keep=net;var keepHost=host;var keepAll=all.ToArray();all.Clear();net=new Net();host=new End(net,"host2",8);all.Add(host);
            host.Lobby=new R24LanLobby(host,delegate(string id){Close(host,id);},delegate{return Guid.NewGuid().ToString("N");},R24LanPeer.LobbyContent);
            host.Lobby.StartHost("SHORT ROOM","Gone",Ashfall.Integration.Playable.World.R23MapCatalog.DefaultId,new string('b',64),0);
            var e=Guest("Eve","c-e",40,.03,.03);var f=Guest("Finn","c-f",50,.03,.03);
            Need(StepUntil(delegate{return e.Lobby.ClockSynchronized&&f.Lobby.ClockSynchronized&&e.Lobby.State==R24LanLobbyState.Connected&&f.Lobby.State==R24LanLobbyState.Connected&&host.Lobby.MemberCount==3;},12),"host gone: a room of three");Step(1);
            Need(host.Lobby.BeginEncore(9,3),"host gone: a race begins");Need(StepUntil(delegate{return e.Lobby.Encore!=null&&e.Lobby.Encore.Racing&&f.Lobby.Encore!=null;},2),"host gone: Eve and Finn fly");Step(4);
            var race=e.Lobby.Encore;all.Remove(host);host.Lobby.Dispose();host.Lobby=null;
            foreach(var g in new[]{e,f}){g.Links["host"].Open=false;g.Lobby.TransportDisconnected("host");Need(g.Lobby.State==R24LanLobbyState.Offline&&g.Lobby.Encore!=null,"host gone: "+g.Name+" knows it, and still holds the race for its board");}
            Step(1);Need(!race.Ended,"host gone: nobody wrote a false result into it");
            foreach(var g in all)g.Lobby.Dispose();all.Clear();net=keep;host=keepHost;all.AddRange(keepAll);
        }
        static List<R30ClubMessage> Heard(End e){var l=new List<R30ClubMessage>();R30ClubMessage m;while(e.Lobby.TryReceiveClub(out m))l.Add(m);return l;}
        static bool Same(byte[] a,byte[] b){if(a==null||b==null||a.Length!=b.Length)return false;for(int i=0;i<a.Length;i++)if(a[i]!=b[i])return false;return true;}
        static byte[] Noise(int n,int seed){var b=new byte[n];new System.Random(seed).NextBytes(b);return b;}
        static void ClubCheck(End a,End c)
        {
            foreach(var e in new[]{host,a,c})Heard(e);string h=host.Lobby.OwnActor,ia=a.Lobby.OwnActor,ic=c.Lobby.OwnActor;
            Need(a.Lobby.SendClub(1,new byte[]{7,8}),"club: A says something short");Step(.4);var hh=Heard(host);var hc=Heard(c);
            Need(hh.Count==1&&hc.Count==1&&Heard(a).Count==0&&hh[0].From==ia&&hc[0].From==ia&&hc[0].Data.Length==2&&hc[0].Kind==1,"club: host and C heard it once, from A");
            Need(c.Lobby.SendClub(2,new byte[]{1},ia),"club: C whispers to A");Step(.4);var ha=Heard(a);Need(ha.Count==1&&ha[0].From==ic&&Heard(host).Count==0&&Heard(c).Count==0,"club: only A heard it");
            var tape=Noise(5200,3);Need(a.Lobby.SendClub(4,tape,ic),"club: A sends a lap of 5200 bytes to C");Need(host.Lobby.SendClub(6,new byte[]{9}),"club: the host talks in between");Step(1.5);hc=Heard(c);
            Need(hc.Count==2&&hc[0].Kind==6&&Same(hc[1].Data,tape)&&hc[1].From==ia,"club: the quick word overtakes the lap, and the lap arrives whole");Heard(a);
            for(int i=0;i<200;i++)a.Lobby.SendClub(5,new[]{(byte)i});Step(3);hh=Heard(host);Need(hh.Count<=80*2&&hh.Count>=60&&host.Lobby.State==R24LanLobbyState.Hosting&&a.Lobby.State==R24LanLobbyState.Connected,"club: 200 words in one breath are cut to "+hh.Count+", nobody is thrown out");Heard(c);
            Need(!a.Lobby.SendClub(4,new byte[R24LanLobby.ClubMaxBytes+1])&&!host.Lobby.SendClub(1,new byte[1],h),"club: too long, and to yourself, are refused");
            // A MIXTAPE sheet survives the room moving on (a race begins and ends between two words).
            var tour=Ashfall.Integration.Playable.Speed.Mixtape.Read("R|soundhole;B|forge:backstage;L|forge:screamline|low_gravity");tour.Alone=false;tour.Join(h,"HOSTY");tour.Join(ia,"ADA");tour.Join(ic,"CY");tour.Join("botmove/0","TREBLE");
            tour.Book(new Dictionary<string,int>{{h,3},{ia,1},{ic,2},{"botmove/0",4}});byte[] page;using(var m=new System.IO.MemoryStream()){tour.Save(new System.IO.BinaryWriter(m));page=m.ToArray();}
            Need(host.Lobby.BeginEncore(77),"club: a race begins");Need(host.Lobby.SendClub(8,page),"club: the host hands out the sheet ("+page.Length+" bytes)");Step(.6);host.Lobby.EndEncore();Step(.6);
            foreach(var e in new[]{a,c}){var got=Heard(e);var sheet=got.Count==1?Ashfall.Integration.Playable.Speed.Mixtape.Load(new System.IO.BinaryReader(new System.IO.MemoryStream(got[0].Data)),e.Lobby.OwnActor):null;Need(sheet!=null&&sheet.Done==1&&sheet.Table()[0].Name=="ADA"&&sheet.Find(e.Lobby.OwnActor).You&&sheet.Find(h).Total==6,"club: "+e.Name+" holds the same sheet");}
        }
        static string[] Names(R28EncoreRace r){var n=new string[r.Count];for(int i=0;i<r.Count;i++)n[i]=r[i].Name;return n;}
        static string Board(R28EncoreResult[] rows){var t=new List<string>();foreach(var r in rows)t.Add((r.Place==0?"-":r.Place.ToString(CultureInfo.InvariantCulture))+" "+r.Name+(r.Finish>=0?" "+r.Finish.ToString("0.0",CultureInfo.InvariantCulture)+"s":r.Departed?" LEFT":" DNF "+r.Progress.ToString("0",CultureInfo.InvariantCulture)+"m"));return String.Join(" | ",t.ToArray());}
    }
}
#endif
