#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Unity.Collections;
using Unity.Networking.Transport.Relay;
using Unity.Networking.Transport;
using Unity.Networking.Transport.Utilities;
namespace Ashfall.Modules.Networking
{
    // Unity Transport 6.6.0 bundled with Unity 6000.6.8f1. Pump and Send on the Unity main thread. Coordinator owns admission.
    public sealed class UnityTransportAdapter : IPumpedTransport
    {
        private sealed class Received { public string Peer; public byte[] Bytes; }
        private NetworkDriver driver;
        private NetworkPipeline reliable;
        private readonly Dictionary<string,NetworkConnection> peers=new Dictionary<string,NetworkConnection>();
        private readonly BoundedQueue<Received> incoming;
        private readonly int maxPeers, receiveCapacity;
        private long serial;
        private bool disposed;
        private readonly bool relayMode;
        public long MessagesIn { get; private set; }
        public long MessagesOut { get; private set; }
        public event Action<string> Connected;
        public event Action<string> Disconnected;
        public int RejectedPackets { get; private set; }
        // 0.5.5. A mistake in Unity Transport 6.6.0 (SimpleConnectionLayer: IsLocal is only set by the accept packet itself): if the host's
        // first answer is lost or overtaken by the packet behind it, the guest's side counts as a caller from outside: no Connect event, the
        // packet is thrown away, and the next update closes the connection without a word. With 10 ms of jitter that was one join in five
        // (Editor/Playable/V055KnockTest.cs). So the guest speaks first: the host says nothing, not even a heartbeat, until the guest's Hello
        // is there, and a lost answer is simply asked for again after half a second. A guest of an older version says no Hello: after
        // OldGuest seconds the host speaks anyway, and he reads that the versions differ.
        private static readonly byte[] Hello={ 5 }; private const double OldGuest=2; private readonly Dictionary<string,double> quiet=new Dictionary<string,double>();
        private readonly List<string> speak=new List<string>(); private readonly System.Diagnostics.Stopwatch clock=System.Diagnostics.Stopwatch.StartNew();
        // Second net, for a plain connection only (over the relay a driver may connect once): should it happen all the same, knock again.
        private NetworkEndpoint door; private string knocking; private int rest;
        private const int RestPumps=20, MostKnocks=8;
        public int Knocks { get; private set; }
        /// <summary>Tests: this many first answers are treated as if that had happened.</summary>
        public static int LoseAnswers; /// <summary>Tests: a guest of a version that says no Hello.</summary>
        public static bool NoHello;
        public bool DriverCreated {get{return driver.IsCreated;}}
        public UnityTransportAdapter(int maxPeers,int receiveCapacity) : this(maxPeers,receiveCapacity,null) { }
        public UnityTransportAdapter(int maxPeers,int receiveCapacity,RelayServerData? relay)
        {
            if(maxPeers<1) throw new ArgumentOutOfRangeException("maxPeers");
            relayMode=relay.HasValue; this.maxPeers=maxPeers; this.receiveCapacity=receiveCapacity; incoming=new BoundedQueue<Received>(receiveCapacity);
            // 6.6 NetworkParams.cs exposes independent native queue bounds.
            // Defaults are not an application admission/capacity policy.
            var settings=new NetworkSettings(Allocator.Temp);
            try
            {
                settings.WithNetworkConfigParameters(connectTimeoutMS:500,heartbeatTimeoutMS:3000,receiveQueueCapacity:receiveCapacity,sendQueueCapacity:receiveCapacity);
                if(relay.HasValue) { var data=relay.Value; settings.WithRelayParameters(ref data); }
                driver=NetworkDriver.Create(settings);
            }
            finally { settings.Dispose(); }
            try { reliable=driver.CreatePipeline(typeof(ReliableSequencedPipelineStage)); }
            catch { if(driver.IsCreated) driver.Dispose(); throw; }
        }
        public void Listen(ushort port)
        {
            Check(); if(driver.Bind(NetworkEndpoint.AnyIpv4.WithPort(port))!=0 || driver.Listen()!=0) throw new InvalidOperationException("listen-failed");
        }
        public string Connect(NetworkEndpoint endpoint)
        {
            Check(); if(peers.Count>=maxPeers) throw new InvalidOperationException("peer-capacity");
            var connection=driver.Connect(endpoint);
            if(!connection.IsCreated) throw new InvalidOperationException("connect-failed");
            string key=Add(connection); door=endpoint; knocking=key; rest=0; Knocks=1; return key;
        }
        private void KnockAgain()
        {
            if(knocking==null) return; NetworkConnection c;
            if(rest>0) { if(--rest>0) return; c=driver.Connect(door); if(c.IsCreated) { peers[knocking]=c; Knocks++; } else { string key=knocking; knocking=null; if(Disconnected!=null) Disconnected(key); } return; }
            if(!peers.TryGetValue(knocking,out c)) { knocking=null; return; }
            if(driver.GetConnectionState(c)==NetworkConnection.State.Connecting) return; // still waiting; a good answer has cleared "knocking" by now
            peers.Remove(knocking); driver.Disconnect(c);
            if(relayMode || Knocks>=MostKnocks) { string key=knocking; knocking=null; if(Disconnected!=null) Disconnected(key); return; }
            rest=RestPumps; UnityEngine.Debug.Log("ASHFALL NET the host's first answer was lost or late, knocking again ("+Knocks+")");
        }
        public string ConnectRelay(NetworkEndpoint endpoint)
        {
            Check(); if(driver.Bind(NetworkEndpoint.AnyIpv4)!=0) throw new InvalidOperationException("relay-bind-failed");
            return Connect(endpoint);
        }
        private string Add(NetworkConnection connection)
        {
            if(!connection.IsCreated) throw new InvalidOperationException("connection-not-created");
            try
            {
                string key=checked(++serial).ToString(System.Globalization.CultureInfo.InvariantCulture);
                peers.Add(key,connection); return key;
            }
            catch { driver.Disconnect(connection); throw; }
        }
        public void Pump()
        {
            Check(); driver.ScheduleUpdate().Complete();
            if(relayMode && driver.GetRelayConnectionStatus()==RelayConnectionStatus.AllocationInvalid) throw new InvalidOperationException("relay-allocation-expired");
            // Drain events before the next ScheduleUpdate (UTP clears unconsumed events).
            // Driver receive queue is bounded; retained application packets have a separate bound.
            for(int i=0;i<maxPeers;i++)
            {
                var connection=driver.Accept(); if(!connection.IsCreated) break;
                if(peers.Count>=maxPeers) { driver.Disconnect(connection); continue; }
                quiet.Add(Add(connection),clock.Elapsed.TotalSeconds);
            }
            NetworkConnection c; DataStreamReader reader;
            while(true)
            {
                var type=driver.PopEvent(out c,out reader); if(type==NetworkEvent.Type.Empty) break;
                string key=null; foreach(var entry in peers) if(entry.Value==c) { key=entry.Key; break; }
                if(key==null) continue;
                if(type==NetworkEvent.Type.Disconnect) { peers.Remove(key); if(!quiet.Remove(key) && Disconnected!=null) Disconnected(key); }
                else if(type==NetworkEvent.Type.Connect) { if(key==knocking) { if(LoseAnswers>0) { LoseAnswers--; continue; } knocking=null; } if(!NoHello) try { Send(key,Hello,true); } catch(InvalidOperationException) { } if(Connected!=null) Connected(key); }
                else if(type==NetworkEvent.Type.Data && key==knocking) continue; // only in that test
                else if(type==NetworkEvent.Type.Data)
                {
                    if(quiet.Remove(key)) { if(Connected!=null) Connected(key); }
                    if(reader.Length==1) continue; // the Hello, perhaps a late one; nothing else is that short
                    MessagesIn++;
                    if(reader.Length>Wire.MaxPacketBytes || incoming.Count>=receiveCapacity) { RejectedPackets++; ClosePeer(key); continue; }
                    var bytes=new byte[reader.Length]; for(int b=0;b<bytes.Length;b++) bytes[b]=reader.ReadByte();
                    incoming.TryAdd(new Received { Peer=key,Bytes=bytes });
                }
            }
            if(quiet.Count>0)
            {
                double now=clock.Elapsed.TotalSeconds; speak.Clear(); foreach(var entry in quiet) if(now-entry.Value>OldGuest) speak.Add(entry.Key);
                foreach(string key in speak) { quiet.Remove(key); if(Connected!=null) Connected(key); }
            }
            KnockAgain();
        }
public void ClosePeer(string peer)
        {
            Check(); if(peer!=null && peer==knocking) knocking=null; NetworkConnection c; if(!peers.TryGetValue(peer,out c)) return;
            driver.Disconnect(c); peers.Remove(peer); if(!quiet.Remove(peer) && Disconnected!=null) Disconnected(peer);
        }
        public void Send(string peerId,byte[] payload,bool reliableDelivery)
        {
            Check(); if(payload==null || payload.Length>Wire.MaxPacketBytes) throw new ArgumentException("payload");
            NetworkConnection c; if(!peers.TryGetValue(peerId,out c)) throw new InvalidOperationException("unknown-peer");
            DataStreamWriter writer;
            int status=driver.BeginSend(reliableDelivery ? reliable : NetworkPipeline.Null,c,out writer,payload.Length);
            if(status!=0) throw new InvalidOperationException("send-backpressure:"+status);
            for(int i=0;i<payload.Length;i++) writer.WriteByte(payload[i]);
            status=driver.EndSend(writer); if(status<0) throw new InvalidOperationException("send-failed:"+status);
            MessagesOut++;
        }
        public bool TryReceive(out string peerId,out byte[] payload)
        {
            Check(); Received r;
            while(incoming.TryTake(out r)) if(peers.ContainsKey(r.Peer)) { peerId=r.Peer; payload=r.Bytes; return true; }
            peerId=null; payload=null; return false;
        }
        private void Check() { if(disposed) throw new ObjectDisposedException("UnityTransportAdapter"); }
        public void Dispose() { if(disposed) return; disposed=true; driver.Dispose(); peers.Clear(); incoming.Clear(); }
    }
}
#endif



