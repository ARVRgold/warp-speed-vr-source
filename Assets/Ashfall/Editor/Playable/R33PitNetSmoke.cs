#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;using System.Collections.Generic;using System.Globalization;using Ashfall.Core;using Ashfall.Modules.Networking;
using Ashfall.Integration.Playable.Networking;using UnityEditor;using UnityEngine;
namespace Ashfall.Editor.Playable
{
    // THE PIT room protocol smoke (campaign/speed/pit): real R24LanLobby instances (one host, up to five guests) over an
    // in-memory transport with latency and every 7th unreliable frame dropped. Simulated time, no scene. Checks the begin,
    // the four fixed slots, words in order both ways, states, a guest going home, the fifth moving up, a member who joins
    // the room in the middle, the next floor, races kept out, the end, and a new room lobby ending it.
    //   tools/speed-pit/net.sh <name>
    public static class R33PitNetSmoke
    {
        sealed class Msg{public double At;public long Order;public Link Via;public byte[] Bytes;}
        sealed class Link{public End To;public string SeenAs;public double Delay;public bool Open=true;}
        sealed class Net{public double Now;public long Order;public readonly List<Msg> Wire=new List<Msg>();int unreliable;public bool Drop(){return ++unreliable%7==0;}}
        sealed class End:IPumpedTransport
        {
            readonly Net net;public readonly string Name;readonly double clockBase;public R24LanLobby Lobby;
            public readonly Dictionary<string,Link> Links=new Dictionary<string,Link>(StringComparer.Ordinal);readonly Queue<KeyValuePair<string,byte[]>> inbox=new Queue<KeyValuePair<string,byte[]>>();
            public End(Net net,string name,double clockBase){this.net=net;Name=name;this.clockBase=clockBase;}public double Local{get{return net.Now+clockBase;}}
            public void Send(string peer,byte[] payload,bool reliable){Link link;if(!Links.TryGetValue(peer,out link)||!link.Open||!reliable&&net.Drop())return;net.Wire.Add(new Msg{At=net.Now+link.Delay,Order=++net.Order,Via=link,Bytes=(byte[])payload.Clone()});}
            public void Pump(){var due=new List<Msg>();foreach(var m in net.Wire)if(m.Via.To==this&&m.At<=net.Now)due.Add(m);due.Sort(delegate(Msg a,Msg b){int c=a.At.CompareTo(b.At);return c!=0?c:a.Order.CompareTo(b.Order);});foreach(var m in due){net.Wire.Remove(m);if(m.Via.Open)inbox.Enqueue(new KeyValuePair<string,byte[]>(m.Via.SeenAs,m.Bytes));}}
            public bool TryReceive(out string peer,out byte[] payload){if(inbox.Count==0){peer=null;payload=null;return false;}var m=inbox.Dequeue();peer=m.Key;payload=m.Value;return true;}
            public void Dispose(){}
        }
        static readonly List<string> lines=new List<string>();static Net net;static End host;static readonly List<End> all=new List<End>();
        static void Note(string line){lines.Add(line);Debug.Log(line);}
        static void Need(bool ok,string what){if(!ok)throw new InvalidOperationException("PIT NET FAIL: "+what);Note("PIT NET ok   "+what);}
        public static void Run()
        {
            int exit=1;try{Check();exit=0;Note("PIT NET SMOKE PASS");}catch(Exception e){Debug.LogError(e.ToString());Note("PIT NET SMOKE FAIL: "+e.Message);}
            finally{var a=Environment.GetCommandLineArgs();for(int i=0;i<a.Length-1;i++)if(a[i]=="-pitOut"){System.IO.Directory.CreateDirectory(a[i+1]);System.IO.File.WriteAllLines(System.IO.Path.Combine(a[i+1],"report.txt"),lines.ToArray());}}
            if(Application.isBatchMode)EditorApplication.Exit(exit);
        }
        static void Step(double seconds){double until=net.Now+seconds;while(net.Now<until-1e-9){net.Now+=1.0/60;foreach(var e in all)if(e.Lobby!=null&&e.Lobby.State!=R24LanLobbyState.Offline)e.Lobby.Tick(e.Local);}}
        static bool Until(Func<bool> done,double seconds){double until=net.Now+seconds;while(net.Now<until){if(done())return true;Step(1.0/60);}return done();}
        static void Close(End from,string id){Link link;if(from.Links.TryGetValue(id,out link))link.Open=false;}
        static End Guest(string name,double clockBase,double delay)
        {
            string c="c-"+name;var g=new End(net,name,clockBase);all.Add(g);g.Links["host"]=new Link{To=host,SeenAs=c,Delay=delay};host.Links[c]=new Link{To=g,SeenAs="host",Delay=delay};
            g.Lobby=new R24LanLobby(g,delegate(string id){Close(g,id);},delegate{return Guid.NewGuid().ToString("N");},R24LanPeer.LobbyContent);host.Lobby.TransportConnected(c);g.Lobby.StartClient("host",name,g.Local);return g;
        }
        static void Leave(End g){string c="c-"+g.Name;g.Links["host"].Open=false;host.Links[c].Open=false;g.Lobby.Dispose();g.Lobby=null;host.Lobby.TransportDisconnected(c);}
        static byte[] Say(int from,int n){return new[]{(byte)from,(byte)(n>>8),(byte)n,(byte)77};}
        static string Slots(R24LanLobby l){string s="";for(int i=0;i<4;i++)s+=(i>0?",":"")+(l.Pit==null||l.Pit.Name(i)==null?"-":l.Pit.Name(i));return s;}
        static bool Same(params End[] who){foreach(var g in who)for(int i=0;i<4;i++)if(g.Lobby.Pit==null||g.Lobby.Pit.Id!=host.Lobby.Pit.Id||g.Lobby.Pit.Actor(i)!=host.Lobby.Pit.Actor(i))return false;return true;}
        // Words from every member to the host and from the host to every member, numbered; all must arrive, in order.
        static void Talk(int count,params End[] who)
        {
            var next=new Dictionary<string,int>();foreach(var g in who){R33PitFrame f;while(g.Lobby.TryReceivePit(out f)){}}{R33PitFrame f;while(host.Lobby.TryReceivePit(out f)){}}
            int up=0,down=0,states=0,wrong=0;void Read(){R33PitFrame f;while(host.Lobby.TryReceivePit(out f)){string key="up"+f.Slot;int n;next.TryGetValue(key,out n);if((f.Bytes[1]<<8|f.Bytes[2])!=n||f.Bytes[0]!=f.Slot)wrong++;next[key]=n+1;up++;}while(host.Lobby.TryReceivePitState(out f)){if(f.Bytes[0]!=f.Slot)wrong++;states++;}foreach(var g in who){while(g.Lobby.TryReceivePit(out f)){string key="down"+g.Name;int n;next.TryGetValue(key,out n);if((f.Bytes[1]<<8|f.Bytes[2])!=n||f.Bytes[0]!=g.Lobby.PitSlot)wrong++;next[key]=n+1;down++;}while(g.Lobby.TryReceivePitState(out f)){if(f.Bytes[0]!=0)wrong++;states++;}}}
            for(int n=0;n<count;n++){foreach(var g in who){int s=g.Lobby.PitSlot;if(!g.Lobby.SendPit(0,Say(s,n)))wrong++;if(!host.Lobby.SendPit(s,Say(s,n)))wrong++;if(n%4==0){g.Lobby.SendPitState(0,Say(s,n));host.Lobby.SendPitState(s,Say(0,n));}}Step(1.0/60);Read();}for(int i=0;i<90;i++){Step(1.0/60);Read();}
            int all=count*who.Length;Need(wrong==0&&up==all&&down==all,"words with "+who.Length+" friends: "+up+" up, "+down+" down of "+all+" each, in order, "+wrong+" wrong");Need(states>count/4*2*who.Length*7/10,"states get through a line that loses every seventh: "+states+" of "+(count+3)/4*2*who.Length);
        }

        static void Check()
        {
            lines.Clear();all.Clear();net=new Net();host=new End(net,"host",3.25);all.Add(host);host.Lobby=new R24LanLobby(host,delegate(string id){Close(host,id);},delegate{return Guid.NewGuid().ToString("N");},R24LanPeer.LobbyContent);
            host.Lobby.StartHost("PIT TEST","Hosty",Ashfall.Integration.Playable.World.R23MapCatalog.DefaultId,new string('a',64),0);
            Need(!host.Lobby.PitInProgress&&!host.Lobby.EndPit(),"nothing on yet");
            var a=Guest("Ada",1000.5,.025);var b=Guest("Bo",77.1,.06);Need(Until(delegate{return a.Lobby.State==R24LanLobbyState.Connected&&b.Lobby.State==R24LanLobbyState.Connected&&host.Lobby.MemberCount==3;},10),"two guests in the room");Step(1);
            Need(!a.Lobby.BeginPit("lost-and-found",1,0),"a guest cannot open the pit");Need(!host.Lobby.BeginPit("",1,0)&&!host.Lobby.BeginPit("x",9,0),"bad floors are refused");
            Need(host.Lobby.BeginPit("lost-and-found",1,0),"the host opens floor 1");Need(Until(delegate{return a.Lobby.PitInProgress&&b.Lobby.PitInProgress;},2)&&Same(a,b),"both guests hear it, same places: "+Slots(a.Lobby));
            Need(a.Lobby.PitSlot==1&&b.Lobby.PitSlot==2&&host.Lobby.PitSlot==0&&a.Lobby.Pit.Floor=="lost-and-found"&&a.Lobby.Pit.Level==1,"places 0, 1, 2, floor and difficulty");Need(!host.Lobby.BeginEncore(5),"no air race starts meanwhile");
            Talk(240,a,b);
            Need(!host.Lobby.SendPit(3,Say(3,0))&&!host.Lobby.SendPit(1,new byte[600]),"words to nobody and words too long are refused");
            var c=Guest("Cy",5,.09);Need(Until(delegate{return c.Lobby.PitSlot==3&&Same(a,b,c);},10),"a third guest joins the room in the middle and gets the last place: "+Slots(c.Lobby));
            var d=Guest("Di",9,.04);Need(Until(delegate{return d.Lobby.PitInProgress;},10)&&d.Lobby.PitSlot==-1&&Same(a,b,c,d),"a fifth person hears of it and waits");Need(!d.Lobby.SendPit(0,Say(1,0)),"who waits cannot talk into it");Talk(120,a,b,c);
            a.Lobby.QuitPit();Need(!a.Lobby.PitInProgress,"Ada goes home alone");Need(Until(delegate{return d.Lobby.PitSlot==1&&Same(b,c,d);},3),"Di moves up: "+Slots(d.Lobby));Step(2);Need(host.Lobby.Pit.SlotOf(a.Lobby.OwnActor)<0&&!a.Lobby.PitInProgress&&host.Lobby.MemberCount==5,"Ada stays home and in the room");Talk(120,b,c,d);
            int first=host.Lobby.Pit.Id;Need(host.Lobby.BeginPit("death-by-catering",2,0),"the lift: floor 2");Need(Until(delegate{return Same(b,c,d)&&d.Lobby.Pit.Floor=="death-by-catering";},3)&&host.Lobby.Pit.Id!=first,"the friends come along: "+Slots(b.Lobby));Need(b.Lobby.PitSlot==2&&c.Lobby.PitSlot==3&&d.Lobby.PitSlot==1,"everybody keeps their place");Need(host.Lobby.Pit.SlotOf(a.Lobby.OwnActor)<0,"Ada is still home");
            Leave(c);Need(Until(delegate{return host.Lobby.Pit.Actor(3)==null&&Same(b,d);},20),"Cy's headset dies: the place is free: "+Slots(b.Lobby));Talk(60,b,d);
            Need(host.Lobby.EndPit(),"the host goes home");Need(Until(delegate{return !b.Lobby.PitInProgress&&!d.Lobby.PitInProgress&&b.Lobby.Pit.Finished;},3)&&!b.Lobby.Pit.Aborted,"it ends for everybody, no error");Need(host.Lobby.State==R24LanLobbyState.Hosting&&b.Lobby.State==R24LanLobbyState.Connected&&host.Lobby.MemberCount==4,"the room is still whole");
            Need(host.Lobby.BeginPit("dead-air",0,3)&&Until(delegate{return a.Lobby.PitInProgress&&a.Lobby.PitSlot>0&&Same(a,b,d);},3)&&a.Lobby.Pit.Beat==3,"a new crawl takes Ada along again, from room 3");Talk(60,a,b,d);
            Need(host.Lobby.EndPit()&&Until(delegate{return !a.Lobby.PitInProgress;},3),"and ends");Need(host.Lobby.BeginEncore(77)&&!host.Lobby.BeginPit("dead-air",0,0),"during an air race the pit stays shut");
            Need(host.Lobby.PitRejected+a.Lobby.PitRejected+b.Lobby.PitRejected+d.Lobby.PitRejected==0,"no word was refused on the way");
        }
    }
}
#endif
