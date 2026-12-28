using System;using System.Collections.Generic;using System.IO;using Ashfall.Integration.Playable.Safety;using Ashfall.Modules.Networking;
namespace Ashfall.Integration.Playable.Networking
{
    // REPORT AND BLOCK (0.3.2), the lobby's side. Everybody brings a lasting player id into the room (join message, one more field
    // in the roster row); it is what blocks, mutes and reports hold on to, because an actor id is new in every room and a name
    // can change. The id is what the other game claims: checked for form, never proven, never shown.
    // A blocked player keeps the real name on the wire (R24LanMember.RealName) and reads BLOCKED PLAYER on this headset (Name).
    public sealed partial class R24LanLobby
    {
        sealed partial class Peer{internal string PlayerId;}
        readonly Dictionary<string,string> playerIds=new Dictionary<string,string>(StringComparer.Ordinal);   // host: actor -> lasting id
        readonly HashSet<string> keptOut=new HashSet<string>(StringComparer.Ordinal);                          // host: kicked, until this room ends
        readonly List<KeyValuePair<string,string>> seenNames=new List<KeyValuePair<string,string>>();          // lasting id, name it had here
        readonly Dictionary<string,string> actorIds=new Dictionary<string,string>(StringComparer.Ordinal);     // everybody seen in this room, also who left
        Func<string,bool> isBlocked;
        public string OwnPlayerId{get;private set;}
        /// <summary>Host: joins turned away because the player is blocked or was kicked. No protocol fault, so not in RejectedFrames.</summary>
        public int JoinsRefused{get;private set;}
        public int Kicks{get;private set;}
        /// <summary>Voice packets of blocked players, dropped before anything decodes them.</summary>
        public int VoiceBlocked{get;private set;}
        /// <summary>The block list of this headset. The list itself may change later: call RefreshBlocked then.</summary>
        public void BindBlockList(Func<string,bool> blocked){Check();isBlocked=blocked;RefreshBlocked();}
        void SetOwnPlayer(string id){OwnPlayerId=SafetyRules.ValidId(id)?id:SafetyRules.NewLocalId();}
        bool Blocks(string id){return isBlocked!=null&&!String.IsNullOrEmpty(id)&&id!=OwnPlayerId&&isBlocked(id);}
        // Two games with one id are let in: after a lost connection the host still holds the old line for up to half a minute, and a
        // refusal would lock out the player who comes right back. Only the host's own id cannot come in a second time.
        bool Refuses(string id){return id==OwnPlayerId||keptOut.Contains(id)||Blocks(id);}
        void RefuseJoin(string connection){JoinsRefused++;closePeer(connection);TransportDisconnectedIfRetained(connection);}
        string PlayerIdOf(string actor){string id;return actor==OwnActor?OwnPlayerId:playerIds.TryGetValue(actor,out id)?id:"";}
        R24LanMember Seen(R24LanMember m)
        {
            if(m.PlayerId.Length>0&&m.Actor!=OwnActor){if(actorIds.Count>=512)actorIds.Clear();actorIds[m.Actor]=m.PlayerId;bool known=false;foreach(var pair in seenNames)known|=pair.Key==m.PlayerId&&pair.Value==m.RealName;if(!known){if(seenNames.Count==128)seenNames.RemoveAt(0);seenNames.Add(new KeyValuePair<string,string>(m.PlayerId,m.RealName));}}
            bool blocked=m.Actor!=OwnActor&&Blocks(m.PlayerId);return blocked==m.Blocked?m:new R24LanMember(m.Actor,m.RealName,m.Team,m.Host,m.WorldLoaded,m.PlayerId,blocked);
        }
        /// <summary>The block list changed: names follow at once, and a room of your own lets the blocked players go.</summary>
        public void RefreshBlocked()
        {
            Check();if(State==R24LanLobbyState.Hosting)DropPeers(delegate(Peer p){return Blocks(p.PlayerId);});
            bool any=false;var next=new R24LanMember[members.Length];for(int i=0;i<next.Length;i++){next[i]=Seen(members[i]);any|=!ReferenceEquals(next[i],members[i]);}
            if(any){members=next;Dirty(Status);}
        }
        /// <summary>Host: this player leaves now and cannot come back until the room ends.</summary>
        public bool Kick(string actor)
        {
            Check();if(State!=R24LanLobbyState.Hosting||actor==null||actor==OwnActor)return false;
            string id=PlayerIdOf(actor);if(DropPeers(delegate(Peer p){return p.Actor==actor;})==0)return false;if(id.Length>0)keptOut.Add(id);Kicks++;return true;
        }
        int DropPeers(Predicate<Peer> which)
        {
            var gone=new List<string>();foreach(var pair in peers)if(pair.Value.Admitted&&which(pair.Value))gone.Add(pair.Key);
            foreach(string connection in gone){closePeer(connection);TransportDisconnectedIfRetained(connection);}return gone.Count;
        }
        internal bool ActorBlocked(string actor){string id;return actor!=null&&actor!=OwnActor&&actorIds.TryGetValue(actor,out id)&&Blocks(id);}
        /// <summary>For names that travel without their player (result rows, winners): BLOCKED PLAYER when only a blocked player had it here.</summary>
        public string ShownName(string name)
        {
            if(name==null||isBlocked==null||name==displayName)return name;bool blocked=false;foreach(var pair in seenNames)blocked|=pair.Value==name&&Blocks(pair.Key);if(!blocked)return name;
            foreach(var m in members)if(!m.Blocked&&m.RealName==name)return name;return SafetyRules.BlockedName;
        }
        // Join message: name, lasting id. (A rename still carries the name alone.)
        static byte[] EncodeJoin(string name,string id){using(var m=new MemoryStream())using(var w=new BinaryWriter(m,Utf8)){Write(w,name,64);Write(w,id,SafetyRules.LongestId);return m.ToArray();}}
        static bool ReadJoin(byte[] bytes,out string name,out string id)
        {name=id=null;try{using(var m=new MemoryStream(bytes,false))using(var r=new BinaryReader(m,Utf8)){name=Read(r,64);id=Read(r,SafetyRules.LongestId);return SafetyRules.ValidId(id)&&m.Position==m.Length;}}catch(InvalidDataException){return false;}catch(IOException){return false;}catch(ArgumentException){return false;}}
        // Roster row: the id is the last field, preceded by whether there is one. Only the host's bots have none.
        static void WriteRowId(BinaryWriter w,R24LanMember row){bool some=row.PlayerId.Length>0;w.Write(some);if(some)Write(w,row.PlayerId,SafetyRules.LongestId);}
        static bool ReadRowId(BinaryReader r,string actor,out string id)
        {id="";byte some=r.ReadByte();if(some>1)return false;if(some==0)return IsBotActor(actor);id=Read(r,SafetyRules.LongestId);return SafetyRules.ValidId(id);}
    }
}
