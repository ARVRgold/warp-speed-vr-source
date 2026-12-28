#if UNITY_6000_0_OR_NEWER
using System;using System.Collections.Generic;using Ashfall.Core;using Ashfall.Modules.HealthStates;using Ashfall.Modules.Networking;
namespace Ashfall.Integration.Playable.Networking
{
    // HOSTSET: host health/shield regen (host authority, same prepared-gain lane as stations and food) and
    // NAME-INSTANT live renames. Driven once per frame by R26HostSettingsDriver through R23PlayableLoop.TickHostSettings.
    public sealed partial class R24LanLobby
    {
        // NAME-INSTANT: a member's new name, guest -> host, reliable ordered command (payload = EncodeName).
        // The host renames the session member and republishes the roster, which every guest already applies.
        public const string RenameFeature="playable.rename/1";
        // The host-side dispatch for RenameFeature is one line in R24LanLobby.cs (applied by ROUNDS23, after the VOICE hook).
        // Without that line a host REJECTS the unknown command and drops the guest: keep this false if the hook is ever removed.
        internal static bool RenameRouted=true;
        string pendingRename;long renameSequence;
        public int RenamesApplied{get;private set;}public string LastRenameRefusal{get;private set;}
        public bool RequestRename(string name)
        {
            Check();if(String.IsNullOrEmpty(name)||!Wire.IsText(name,64,false))return false;
            if(State==R24LanLobbyState.Hosting){displayName=name;return ApplyRename(OwnActor,name);}
            if(State!=R24LanLobbyState.Connected&&State!=R24LanLobbyState.Connecting)return false;
            // A hello not yet built carries the new name; one already sent is followed by a rename once connected.
            displayName=name;if(!RenameRouted){LastRenameRefusal="host-dispatch-not-wired";return false;}
            pendingRename=name;FlushRename();return true;
        }
        void FlushRename()
        {
            if(pendingRename==null||State!=R24LanLobbyState.Connected)return;
            if(Send(serverPeer,Packet(PacketKind.Command,RenameFeature,OwnActor,EncodeName(pendingRename),++renameSequence)))pendingRename=null;
        }
        // Host dispatch target. True when the packet was a rename (consumed).
        internal bool ReadHostSettingsCommand(string connection,string actor,Packet packet)
        {
            if(packet.FeatureId!=RenameFeature)return false;
            Peer peer;string name;
            if(packet.BaseSequence!=-1||!peers.TryGetValue(connection,out peer)||peer.Actor!=actor||!ReadName(packet.Payload,out name)){LastRenameRefusal="malformed";return true;}
            if(ApplyRename(actor,name))peer.Name=name;return true;
        }
        bool ApplyRename(string actor,string name)
        {
            var result=sessions.Rename(actor,name);if(!result.Accepted){LastRenameRefusal=result.Reason;return false;}
            RenamesApplied++;PublishRoster();return true;
        }
        // Allocation-free roster reads for the name sync: the array is replaced on every roster revision.
        internal object RosterIdentity{get{return members;}}
        internal R24LanMember RosterAt(int index){return members[index];}
        // ---------- regen ----------
        sealed class RegenTrack{internal float Health=-1,Shield=-1;internal double LastLoss;internal long Life=-1;}
        readonly Dictionary<string,RegenTrack> regenTracks=new Dictionary<string,RegenTrack>(StringComparer.Ordinal);
        double nextRegenTick;
        public int RegenGains{get;private set;}
        internal void TickHostSettings()
        {
            if(disposed||pumping)return;
            if(State==R24LanLobbyState.Connected){FlushRename();return;}
            if(State!=R24LanLobbyState.Hosting||hostHealth==null)return;
            var rules=GameplayRules;bool live=rules!=null&&SelectedMap!=null&&SelectedMap.Active&&!SelectedMap.Cancelled&&!SelectedMap.Results&&RoundCountdown<=0;
            if(!live){regenTracks.Clear();return;}
            // Once per second: losses are seen at this cadence too, so damage restarts the delay within a second.
            double now=clock.Now;if(now<nextRegenTick)return;nextRegenTick=now+1;
            bool regen=rules.HealthRegen>0||rules.ShieldRegen>0,gained=false;if(!regen){regenTracks.Clear();return;}
            foreach(var member in sessions.CaptureMembers())
            {
                var h=hostHealth.Read(member.CanonicalActorId);if(h==null)continue;
                RegenTrack t;if(!regenTracks.TryGetValue(member.CanonicalActorId,out t)){t=new RegenTrack{LastLoss=now};regenTracks.Add(member.CanonicalActorId,t);}
                if(t.Life!=h.LifeGeneration){t.Life=h.LifeGeneration;t.LastLoss=now;}
                else if(h.Health<t.Health-.001f||h.Shield<t.Shield-.001f)t.LastLoss=now;
                t.Health=h.Health;t.Shield=h.Shield;
                if(!h.Connected||h.Life!=LifeState.Alive||now-t.LastLoss<Match.R24PlayableMatchRules.RegenDelay)continue;
                float hp=Math.Max(0,Math.Min(rules.HealthRegen,100-h.Health)),shield=Math.Max(0,Math.Min(rules.ShieldRegen,100-h.Shield));if(hp<=0&&shield<=0)continue;
                var snapshot=h;
                var result=AsMember(member.CanonicalActorId,delegate(CommandContext c){HealthService.PreparedGain gain;if(!hostHealth.PrepareGain(c,c.CommandId,c.ActorId,snapshot.Revision,snapshot.LifeGeneration,snapshot.ConnectionGeneration,hp,shield,out gain))return RuleResult.Reject("regen-gain");if(!gain.Validate()){gain.Abort();return RuleResult.Reject("regen-stale");}gain.CommitValidated();return RuleResult.Accept();});
                if(result.Accepted){gained=true;RegenGains++;var after=hostHealth.Read(member.CanonicalActorId);if(after!=null){t.Health=after.Health;t.Shield=after.Shield;}}
            }
            if(gained)SyncHostHealth();
        }
    }
}
#endif
