using System; using System.Collections.Generic; using System.Net; using System.Net.Sockets; using System.Text; using Ashfall.Modules.Networking; using UnityEditor; using UnityEngine; using Unity.Networking.Transport;
namespace Ashfall.Editor.Playable
{
    // 0.5.5. Joins over a line that loses packets: host, guest and the line in one process, no scene. Each join must bring the host's first message to the guest and the guest's answer back.
    //   tools/testcopy.sh run tools/unity.sh -batchmode -quit -nographics -executeMethod Ashfall.Editor.Playable.V055KnockTest.Run -ashfallOut <file> [-ashfallKnockSay 1]
    public static class V055KnockTest
    {
        private sealed class Line : IDisposable
        {
            public Func<bool,int,bool> Lose=(fromHost,n)=>false; public float Delay=.02f, Jitter; public readonly StringBuilder Log=new StringBuilder(); public int Passed, Lost;
            private readonly Socket door, back; private EndPoint guest; private readonly EndPoint host; private int up, down; private readonly System.Random rng;
            private struct Late { public double At; public bool FromHost; public byte[] Data; } private readonly List<Late> late=new List<Late>(); private readonly byte[] box=new byte[4096];
            public Line(int port,int seed) { rng=new System.Random(seed); door=New(port+1); back=New(port+2); host=new IPEndPoint(IPAddress.Loopback,port); }
            private static Socket New(int port) { // fixed ports below the system's own range: with port 0 two sockets could get the same one
                var s=new Socket(AddressFamily.InterNetwork,SocketType.Dgram,ProtocolType.Udp) { Blocking=false }; s.Bind(new IPEndPoint(IPAddress.Loopback,port)); return s; }
            public ushort Port { get { return (ushort)((IPEndPoint)door.LocalEndPoint).Port; } }
            public void Step(double now)
            {
                EndPoint who=new IPEndPoint(IPAddress.Any,0);
                while(door.Available>0) { int n=door.ReceiveFrom(box,ref who); guest=who; Take(false,n,now); }
                while(back.Available>0) { int n=back.ReceiveFrom(box,ref who); Take(true,n,now); }
                for(int i=0;i<late.Count;i++) if(late[i].At<=now) { var l=late[i]; late.RemoveAt(i--); if(l.FromHost) door.SendTo(l.Data,guest); else back.SendTo(l.Data,host); }
            }
            private void Take(bool fromHost,int n,double now)
            {
                int number=fromHost ? down++ : up++; bool lost=Lose(fromHost,number); var data=new byte[n]; Array.Copy(box,data,n); if(lost) Lost++; else Passed++;
                if(Log.Length<6000) Log.Append(now.ToString("0.000")).Append(fromHost ? " host  " : " guest ").Append(n).Append(" bytes ").Append(BitConverter.ToString(data,0,Math.Min(6,n))).Append(lost ? " LOST" : "").Append('\n');
                if(!lost) late.Add(new Late { At=now+Delay+(rng.NextDouble()*2-1)*Jitter, FromHost=fromHost, Data=data });
            }
            public void Dispose() { door.Close(); back.Close(); }
        }
        private static ushort next=21000;
        // One join. Many run side by side, so a hundred take no longer than the slowest one.
        private sealed class Trial : IDisposable
        {
            public string Result; public float Seconds; public int Knocks { get { return guest.Knocks; } } public readonly Line Line;
            private readonly UnityTransportAdapter host, guest; private readonly List<string> offers=new List<string>(); private readonly string key; private int connected; private bool gone, heard, answered;
            public Trial(int seed,Func<System.Random,Func<bool,int,bool>> lose,float delay,float jitter)
            {
                ushort port=next; next+=3; host=new UnityTransportAdapter(24,256); guest=new UnityTransportAdapter(24,256); Line=new Line(port,seed) { Delay=delay, Jitter=jitter, Lose=lose(new System.Random(seed)) };
                host.Listen(port); host.Connected+=p=>offers.Add(p); host.Disconnected+=p=>offers.Remove(p); guest.Connected+=p=>connected++; guest.Disconnected+=p=>gone=true; key=guest.Connect(NetworkEndpoint.LoopbackIpv4.WithPort(Line.Port));
            }
            public void Step(double now)
            {
                if(Result!=null) return; host.Pump(); string from; byte[] bytes;
                for(int i=offers.Count-1;i>=0;i--) try { host.Send(offers[i],Encoding.ASCII.GetBytes("offer"),true); offers.RemoveAt(i); } catch(InvalidOperationException) { }
                guest.Pump(); while(guest.TryReceive(out from,out bytes)) if(Encoding.ASCII.GetString(bytes)=="offer") { heard=true; guest.Send(key,Encoding.ASCII.GetBytes("join"),true); }
                while(host.TryReceive(out from,out bytes)) if(Encoding.ASCII.GetString(bytes)=="join") answered=true;
                Line.Step(now); Seconds=(float)now; if(answered) Result="ok"; else if(gone) Result="guest says disconnected (connected "+connected+", heard "+heard+")"; else if(now>10) Result="no answer after 10 s (connected "+connected+", heard "+heard+")";
            }
            public void Dispose() { host.Dispose(); guest.Dispose(); Line.Dispose(); }
        }
        private static List<Trial> Together(List<Trial> all)
        { var clock=System.Diagnostics.Stopwatch.StartNew(); bool open=true; while(open) { open=false; double now=clock.Elapsed.TotalSeconds; foreach(var t in all) { t.Step(now); if(t.Result==null) open=true; } System.Threading.Thread.Sleep(4); } return all; }
        public static void Run()
        {
            string file=null; bool say=false; var args=Environment.GetCommandLineArgs(); for(int i=0;i<args.Length-1;i++) { if(args[i]=="-ashfallOut") file=args[i+1]; if(args[i]=="-ashfallKnockSay") say=args[i+1]=="1"; }
            var o=new StringBuilder(); int bad=0;
            Func<int[],Func<System.Random,Func<bool,int,bool>>> first=which=>rng=>(fromHost,n)=>fromHost && Array.IndexOf(which,n)>=0;
            var sets=new[]{ new int[0], new[]{0}, new[]{1}, new[]{0,1}, new[]{0,1,2}, new[]{0,2,4} }; var some=new List<Trial>(); foreach(var set in sets) some.Add(new Trial(1,first(set),.02f,0));
            Together(some); for(int i=0;i<sets.Length;i++) { var t=some[i]; bool ok=t.Result=="ok"; if(!ok) bad++; o.AppendLine((ok ? "PASS" : "FAIL")+" host packets lost ["+string.Join(",",sets[i])+"]: "+t.Seconds.ToString("0.00")+" s, knocks "+t.Knocks+" "+t.Result); if(say || !ok) o.AppendLine(t.Line.Log.ToString()); t.Dispose(); }
            UnityTransportAdapter.NoHello=true; some.Clear(); for(int i=0;i<5;i++) some.Add(new Trial(50+i,first(new int[0]),.02f,0)); Together(some); UnityTransportAdapter.NoHello=false;
            foreach(var t in some) { bool ok=t.Result=="ok" && t.Seconds>1.9f; if(!ok) bad++; o.AppendLine((ok ? "PASS" : "FAIL")+" a guest of an older version is spoken to after "+t.Seconds.ToString("0.00")+" s "+t.Result); t.Dispose(); }
            foreach(var c in new[]{ new[]{45f,10f,1f,200f}, new[]{90f,30f,5f,200f}, new[]{60f,55f,3f,200f} })
            {
                int fails=0, again=0; var times=new List<float>(); float lost=c[2];
                for(int i=0;i<(int)c[3];i+=40) { some.Clear(); for(int j=0;j<40;j++) some.Add(new Trial(100+i+j,rng=>(fromHost,n)=>rng.NextDouble()*100<lost,c[0]/1000,c[1]/1000));
                    foreach(var t in Together(some)) { if(t.Result!="ok") { fails++; if(fails<=2) o.AppendLine(t.Result+"\n"+t.Line.Log); } if(t.Knocks>1) again++; times.Add(t.Seconds); t.Dispose(); } }
                times.Sort(); if(fails>0) bad++; o.AppendLine((fails==0 ? "PASS" : "FAIL")+" "+c[3]+" joins at "+c[0]+" +- "+c[1]+" ms, "+c[2]+" % lost: "+fails+" failed, "+again+" knocked again, middle "+times[times.Count/2].ToString("0.00")+" s, worst "+times[times.Count-1].ToString("0.00")+" s");
            }
            o.AppendLine(bad==0 ? "KNOCK TEST PASS" : "KNOCK TEST FAIL "+bad); if(file!=null) System.IO.File.WriteAllText(file,o.ToString()); Debug.Log(o.ToString()); EditorApplication.Exit(bad==0 ? 0 : 1);
        }
    }
}
