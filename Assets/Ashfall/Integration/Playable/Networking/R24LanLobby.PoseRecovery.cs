using System;using System.Collections.Generic;using Ashfall.Core;
namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanLobby
    {
        readonly Dictionary<string,double> rawPoseFaults=new Dictionary<string,double>(StringComparer.Ordinal);
        sealed class RawArrival{internal double Started;internal int Count;}
        readonly Dictionary<string,RawArrival> rawArrivals=new Dictionary<string,RawArrival>(StringComparer.Ordinal);
        bool AdmitRawArrival(string actor)
        {
            RawArrival rate;if(!rawArrivals.TryGetValue(actor,out rate)){rate=new RawArrival{Started=clock.Now};rawArrivals.Add(actor,rate);}
            if(clock.Now-rate.Started>1){rate.Started=clock.Now;rate.Count=0;}rate.Count=Math.Min(46,rate.Count+1);return rate.Count<=45;
        }
        public int CorrectedRawTracking{get;private set;}public string LastRawRecoveryFailure{get;private set;}
        void ForgetRawTracking(string actor,bool departed=false){inventoryTracking.Remove(actor);rawTracking.Remove(actor);rawPoseFaults.Remove(actor);if(departed)rawArrivals.Remove(actor);}
        // GUESTSYNC: dev-only trace sink (R26GuestMotionTrace binds it under -ashfallGuestTrace/-ashfallNetBotTrace): key, line.
        public static Action<string,string> MotionTrace;
        // GUESTSYNC dev A/B only (-ashfallGuestSyncLegacy true): the pre-r20 relocation on sustained world-sweep faults.
        public static bool LegacyWorldSweepRelocation;
        public int RebasedRawTracking{get;private set;}
        static string TraceV(Float3 v){var c=System.Globalization.CultureInfo.InvariantCulture;return "("+v.X.ToString("F2",c)+","+v.Y.ToString("F2",c)+","+v.Z.ToString("F2",c)+")";}
        void TraceRawRejection(string actor,string reason){if(MotionTrace!=null)MotionTrace("reject/"+actor+"/"+reason,"reject actor="+actor+" reason="+reason+" total="+RejectedRawTracking);}
        void RecoverRejectedRawTracking(string actor,R24LanRawTrackingHistory history,string reason,long sequence=0,R24LanRawTracking pose=null,float multiplier=1,float slack=0)
        {
            if(State!=R24LanLobbyState.Hosting||SelectedMap==null||SelectedMap.Rules==null||RoundCountdown>0||history==null||(reason!="body"&&reason!="speed"&&reason!="world-sweep"&&reason!="spawn-anchor"))return;
            R24LanSpawn current;if(!TryReadSpawn(actor,out current))return;
            // Anchor faults re-publish the committed placement; motion faults return to the last accepted root.
            Float3 target;if(reason=="spawn-anchor")target=current.Feet;else{if(history.Latest==null||history.Latest.Pose.SpawnRevision!=current.Revision)return;target=history.Latest.Pose.Root.Position;}
            double first;if(!rawPoseFaults.TryGetValue(actor,out first)){rawPoseFaults.Add(actor,clock.Now);if(MotionTrace!=null)MotionTrace("fault/"+actor+"/"+reason,"fault actor="+actor+" reason="+reason+" rev="+current.Revision);return;}
            if(clock.Now-first<.25)return;
            // GUESTSYNC (playtest 2026-11-19 GUEST-TELEPORT): a sustained world-sweep fault used to
            // relocate the guest here: a new spawn revision that the guest adopts as a teleport back
            // to an older root. The guest's own motor already sweeps its head against the same map
            // and build pieces, so this fault is a disagreement between the two worlds (a piece not
            // replicated yet, a head eased into a wall past the clearance push), not motion to undo.
            // Re-base the reference on the guest's own pose instead; it is still speed-checked, and
            // combat never used the rejected samples. Speed, body and spawn-anchor faults still relocate.
            if(reason=="world-sweep"&&pose!=null&&!LegacyWorldSweepRelocation&&RebaseRawTracking(actor,history,sequence,pose,multiplier,slack,clock.Now-first))return;
            long id=checked(++tick);var context=new CommandContext(SessionId,OwnActor,"pose-recovery/"+id.ToString(System.Globalization.CultureInfo.InvariantCulture),id,Epoch,true);
            var result=sessions.RelocateRoot(context,actor,current.Revision,target);
            if(result.Accepted){EjectVehicleRider(actor);RemoveWeb(actor);rawPoseFaults.Remove(actor);CorrectedRawTracking++;LastRawRecoveryFailure=null;if(MotionTrace!=null)MotionTrace("relocate/"+actor,"relocate actor="+actor+" reason="+reason+" rev="+current.Revision+"->"+(current.Revision+1)+" to="+TraceV(target)+(pose!=null?" reported="+TraceV(pose.Root.Position):""));}
            else LastRawRecoveryFailure=result.Reason;
        }
        bool RebaseRawTracking(string actor,R24LanRawTrackingHistory history,long sequence,R24LanRawTracking pose,float multiplier,float slack,double faulted)
        {
            var from=history.Latest;if(!history.Rebase(sequence,clock.Now,pose,multiplier,slack))return false;
            R24LanRawTrackingHistory inventory;if(inventoryTracking.TryGetValue(actor,out inventory)&&inventory.Latest!=null)inventory.Rebase(sequence,clock.Now,pose,multiplier,slack);
            rawPoseFaults.Remove(actor);RebasedRawTracking++;
            if(MotionTrace!=null)MotionTrace("rebase/"+actor,"rebase actor="+actor+" reason=world-sweep faulted="+faulted.ToString("F2",System.Globalization.CultureInfo.InvariantCulture)+"s from="+(from==null?"-":TraceV(from.Pose.Root.Position))+" to="+TraceV(pose.Root.Position)+" total="+RebasedRawTracking);
            return true;
        }
    }
}
