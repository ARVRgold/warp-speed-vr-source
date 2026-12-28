using System;using System.Collections.Generic;using Ashfall.Modules.Networking;
namespace Ashfall.Integration.Playable.Networking
{
    // VOICE (r23): opt-in proximity voice over the existing lobby transport (LAN UDP or Unity Relay), after Godot voice_r4.gd.
    // Message kind: PacketKind.Delta, feature "playable.voice/1", sent UNRELIABLE (like presence). Payload: R26VoiceCodec voice/1.
    // Guest -> host: ActorId = the speaker (authenticated by the connection, like presence). Host -> guest: the host re-frames
    // the payload with ActorId = speaker, Sequence = the speaker's sequence, and forwards it only to admitted peers whose
    // fresh presence is in the speaker's scene and within 42 m of the speaker's head (host poses, never client claims).
    // The host's own voice takes the same route. Nothing is stored: frames are delivered to Voice listeners and dropped.
    public sealed partial class R24LanLobby
    {
        const string VoiceFeature="playable.voice/1";
        // The two Receive hooks in R24LanLobby.cs (requests/ROUNDS23.md, VOICE; applied by ROUNDS23 under UNITY_6000_0_OR_NEWER).
        // Without them an unknown voice frame makes the receiver Reject the connection, so the gate follows the same guard: a
        // build (or CPU harness) without the hooks never sends voice.
#if UNITY_6000_0_OR_NEWER
        public static readonly bool VoiceTransportWired=true;
#else
        public static readonly bool VoiceTransportWired=false;
#endif
        sealed class VoiceRate{internal double WindowAt;internal int Count;internal long Last;}
        readonly Dictionary<string,VoiceRate> voiceRates=new Dictionary<string,VoiceRate>(StringComparer.Ordinal);
        long voiceSequence,voiceConfigSequence;
        double nextVoiceConfigBroadcast;
        R26VoiceChatMode activeVoiceMode=R26VoiceChatMode.Everyone;
        float activeVoiceRange=R26VoiceCodec.Range;
        public R26VoiceChatMode ActiveVoiceMode{get{return activeVoiceMode;}}
        public float ActiveVoiceRange{get{return activeVoiceRange;}}
        // Speaker actor, its packet sequence, the voice/1 payload. Raised on the main thread from Tick.
        public event Action<string,long,byte[]> VoiceReceived;
        public int VoiceSent{get;private set;}public int VoiceForwarded{get;private set;}public int VoiceDelivered{get;private set;}public int VoiceRejected{get;private set;}
        public bool VoiceAvailable{get{return VoiceTransportWired&&(State==R24LanLobbyState.Hosting||State==R24LanLobbyState.Connected);}}
        public void SyncHostVoiceConfig(R26VoiceChatMode mode,float rangeMetres,bool forceBroadcast=false)
        {
            if(State!=R24LanLobbyState.Hosting)return;
            float clamped=R26VoiceSettings.ClampRange(rangeMetres);
            bool changed=mode!=activeVoiceMode||Math.Abs(clamped-activeVoiceRange)>.01f;
            activeVoiceMode=mode;activeVoiceRange=clamped;
            if(!changed&&!forceBroadcast&&clock.Now<nextVoiceConfigBroadcast)return;
            nextVoiceConfigBroadcast=clock.Now+2.0;
            byte[] payload=R26VoiceSettings.EncodeConfig(activeVoiceMode,activeVoiceRange);
            byte[] frame=Packet(PacketKind.Delta,VoiceFeature,OwnActor,payload,++voiceConfigSequence);
            foreach(var pair in peers)if(pair.Value.Admitted)SendPresence(pair.Key,frame);
        }
        public bool PublishVoice(byte[] payload)
        {
            Check();if(!VoiceAvailable||payload==null||payload.Length<3||payload.Length>R26VoiceCodec.MaxPayloadBytes)return false;
            var frame=Packet(PacketKind.Delta,VoiceFeature,OwnActor,payload,++voiceSequence);VoiceSent++;
            if(State==R24LanLobbyState.Hosting){ForwardVoice(OwnActor,voiceSequence,payload);return true;}
            return SendPresence(serverPeer,frame);
        }
        // Host: a guest's frame. Bounded and presentation-only: excess or replayed frames are dropped, never queued.
        void ReadClientVoice(Peer peer,Packet p)
        {
            if(!AcceptVoice(peer.Actor,p))return;
            ForwardVoice(peer.Actor,p.Sequence,p.Payload);
        }
        // Guest: a frame the host forwarded (or a 4-byte host voice mode/range config sync).
        void ReadServerVoice(Packet p)
        {
            R26VoiceChatMode cfgMode;float cfgRange;
            if(p.Payload!=null&&R26VoiceSettings.TryDecodeConfig(p.Payload,out cfgMode,out cfgRange))
            {
                activeVoiceMode=cfgMode;activeVoiceRange=cfgRange;
                return;
            }
            if(p.ActorId==OwnActor||!HasMember(p.ActorId)||!AcceptVoice(p.ActorId,p))return;
            Deliver(p.ActorId,p.Sequence,p.Payload);
        }
        bool AcceptVoice(string actor,Packet p)
        {
            if(p.Sequence<=0||p.BaseSequence!=-1||p.Payload==null||p.Payload.Length<3||p.Payload.Length>R26VoiceCodec.MaxPayloadBytes||p.Payload[0]!=R26VoiceCodec.Version){VoiceRejected++;return false;}
            VoiceRate rate;if(!voiceRates.TryGetValue(actor,out rate)){if(voiceRates.Count>=Capacity*2)voiceRates.Clear();rate=new VoiceRate{WindowAt=clock.Now};voiceRates[actor]=rate;}
            if(clock.Now-rate.WindowAt>=1){rate.WindowAt=clock.Now;rate.Count=0;}
            // 25 packets/s nominal; 40/s leaves room for jitter bursts. Actor ids are fresh per join, so sequences only rise.
            if(++rate.Count>40||p.Sequence<=rate.Last){VoiceRejected++;return false;}
            rate.Last=p.Sequence;return true;
        }
        void ForwardVoice(string speaker,long sequence,byte[] payload)
        {
            R24LanPoseSnapshot from;bool haveFrom=FreshVoicePose(speaker,out from);
            int speakerTeam=VoiceTeamOf(speaker);
            byte[] frame=null;
            foreach(var pair in peers)
            {
                var listener=pair.Value;if(!listener.Admitted||listener.Actor==speaker)continue;
                if(!ShouldForwardVoice(speaker,speakerTeam,haveFrom,from,listener.Actor))continue;
                if(frame==null)frame=Packet(PacketKind.Delta,VoiceFeature,speaker,payload,sequence);
                if(SendPresence(pair.Key,frame))VoiceForwarded++;
            }
            if(speaker!=OwnActor&&ShouldForwardVoice(speaker,speakerTeam,haveFrom,from,OwnActor))Deliver(speaker,sequence,payload);
        }
        int VoiceTeamOf(string actor)
        {
            var member=sessions==null?null:sessions.Get(actor);
            return member==null?-1:member.Team;
        }
        bool ShouldForwardVoice(string speaker,int speakerTeam,bool haveFrom,R24LanPoseSnapshot from,string listener)
        {
            int listenerTeam=VoiceTeamOf(listener);
            // When teams are unassigned (e.g. lobby or FFA), treat players as same team only for TeamOnly fallback;
            // for Team+Proximity require real shared team (>= 0) so FFA/unassigned falls back to proximity.
            bool sameTeam=speakerTeam>=0&&speakerTeam==listenerTeam;
            if(ActiveVoiceMode==R26VoiceChatMode.TeamOnly&&speakerTeam<0&&listenerTeam<0)sameTeam=true;
            R24LanPoseSnapshot to;bool haveTo=FreshVoicePose(listener,out to);
            bool sameScene=haveFrom&&haveTo&&from.Pose.Scene==to.Pose.Scene;
            float distSq=0f;bool hasDist=false;
            if(sameScene)
            {
                var x=from.Pose.Head.Position;var y=to.Pose.Head.Position;
                float dx=x.X-y.X,dy=x.Y-y.Y,dz=x.Z-y.Z;
                distSq=dx*dx+dy*dy+dz*dz;hasDist=true;
            }
            bool unusedGlobal;
            return R26VoiceSettings.ShouldDeliver(ActiveVoiceMode,ActiveVoiceRange,sameScene,sameTeam,hasDist,distSq,out unusedGlobal);
        }
        bool FreshVoicePose(string actor,out R24LanPoseSnapshot snapshot)
        {return poses.TryGetValue(actor,out snapshot)&&snapshot.Pose!=null&&clock.Now-snapshot.ReceivedAt<=1.5;}
        static bool VoiceInRange(R24LanPoseSnapshot a,R24LanPoseSnapshot b)
        {var x=a.Pose.Head.Position;var y=b.Pose.Head.Position;return a.Pose.Scene==b.Pose.Scene&&R26VoiceCodec.InRange(x.X,x.Y,x.Z,y.X,y.Y,y.Z);}
        void Deliver(string speaker,long sequence,byte[] payload){if(ActorBlocked(speaker)){VoiceBlocked++;return;}VoiceDelivered++;var handler=VoiceReceived;if(handler!=null)handler(speaker,sequence,payload);}
    }
}
