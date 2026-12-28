#if UNITY_6000_0_OR_NEWER
using Ashfall.Core;
using UnityEngine;
using Ashfall.Integration.Playable.Traversal;

namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanLobby
    {
        internal double StationPresentationCooldown(int index)
        {return index>=0&&index<stationReady.Length?StationCooldownRemaining(index):-1;}
    }
    public sealed partial class R24LanSession
    {
        R24LanLobby soundLobby;long soundEpoch=-1;
        string soundScene;
        R26ActorAudio ActorSoundState(string scene,bool tracked)
        {
            var result=default(R26ActorAudio);
            foreach(var slot in actorPulls)if(slot!=null&&slot.Victim!=null&&slot.Loop.isPlaying&&Time.unscaledTimeAsDouble-slot.LastSeen>.15)slot.Loop.Stop();
            if(soundLobby!=peer.Lobby||soundEpoch!=peer.Lobby.Epoch||scene!=soundScene){
                root.Gameplay.ClearActorCues();root.Gameplay.BindActorReloads();
                soundLobby=peer.Lobby;soundEpoch=soundLobby.Epoch;soundScene=scene;
            }
            if(!tracked||scene=="menu"){root.Gameplay.ClearActorCues();return result;}
            if(root.Rig.LocalTraversalView!=null&&root.TraversalAudio!=null)
                root.Rig.LocalTraversalView.SetActorSfx(root.TraversalAudio.ActorSfx);
            result=root.Rig.TraversalSoundState();root.Gameplay.ReadActorCues(ref result);return result;
        }
        void ClearActorSound()
        {
            if(root!=null){
                if(root.Supplies!=null)root.Supplies.SharedPickupAudio=false;
                if(root.Gameplay!=null)root.Gameplay.ClearActorCues();
                if(root.TraversalAudio!=null)root.TraversalAudio.StopActorActions();
            }
            ClearActorPullAudio();soundLobby=null;soundEpoch=-1;soundScene=null;
        }
        void BindPickupSound()
        {
            if(weaponSync.OnChange==null){weaponSync.OnChange=WeaponClaimSound;foodSync.OnChange=FoodClaimSound;
                grenadeSync.OnChange=GrenadeClaimSound;supplySync.OnChange=SupplyClaimSound;}
            if(root.Supplies!=null)root.Supplies.SharedPickupAudio=true;
        }
        void WeaponClaimSound(R24LanLootState before,R24LanLootState after)
        {
            if(before.Owner==""&&after.Owner!="")
                CommonPickupSound(after.Owner,after.Position,14);
        }
        void FoodClaimSound(R24LanFoodState before,R24LanFoodState after)
        {
            if(before.Owner==""&&after.Owner!=""&&!after.Consumed)
                CommonPickupSound(after.Owner,after.Position,12);
        }
        void GrenadeClaimSound(R24LanGrenadeState before,R24LanGrenadeState after)
        {
            if(before.Owner==""&&after.Owner!=""&&!after.Spent)CommonPickupSound(after.Owner,after.Position,14);
        }
        bool HearWorldPickups{get{return root.TraversalAudio!=null&&root.Ready&&root.Map!=null&&root.Map.ManifestSha256==peer.Lobby.MapManifestHash&&(root.Lobby==null||!root.Lobby.Visible);}}
        void CommonPickupSound(string actor,Float3 position,float range)
        {
            if(!HearWorldPickups||root.Supplies==null)return;
            if(actor==peer.Lobby.OwnActor){root.Supplies.PlayPickupCue();return;}
            root.TraversalAudio.ActionAt(root.Supplies.PickupClip,BulletPoint(position),Consumables.R24VRSupplies.PickupGain,range);
        }
        void SupplyClaimSound(R24LanSupplyState before,R24LanSupplyState after)
        {
            if(before.Collector==""&&after.Collector!="")CommonPickupSound(after.Collector,after.Position,8);
        }

        // The host already identifies each player tether by victim and revision. Reuse
        // four loop voices across successive tethers, stopping on the existing end edge.
        sealed class PullSound
        {
            internal string Victim;internal long Revision;internal double LastSeen;internal AudioSource Loop;internal R25TraversalPresentation View;
        }
        readonly PullSound[] actorPulls=new PullSound[4];
        void PresentActorPullAudio(string shooter,int hand,string victim,long revision,Vector3 from,Vector3 to)
        {
            var bank=root.TraversalAudio;if(bank==null)return;
            R24LanRemoteAvatar avatar;
            var view=shooter==peer.Lobby.OwnActor?root.Rig.LocalTraversalView:
                remoteAvatars.TryGetValue(shooter,out avatar)?avatar.TraversalView:null;
            if(view==null)return;
            PullSound slot=null;
            foreach(var entry in actorPulls)if(entry!=null&&entry.Victim==victim){slot=entry;break;}
            if(!bank.Audible(from,35)&&!bank.Audible(to,35)){if(slot!=null)slot.Loop.Stop();return;}
            if(slot==null){
                for(int i=0;i<actorPulls.Length;i++)if(actorPulls[i]==null||actorPulls[i].Victim==null){
                    if(actorPulls[i]==null){
                        var node=new GameObject("R26 player tether reel "+i);node.transform.SetParent(transform,false);
                        var voice=node.AddComponent<AudioSource>();voice.playOnAwake=false;voice.loop=true;voice.spatialBlend=1;
                        voice.rolloffMode=AudioRolloffMode.Logarithmic;voice.minDistance=1;voice.maxDistance=25;voice.dopplerLevel=0;
                        actorPulls[i]=new PullSound{Loop=voice};
                    }
                    slot=actorPulls[i];break;
                }
            }
            if(slot==null)return;
            if(slot.Victim!=victim||slot.Revision!=revision){
                slot.Victim=victim;slot.Revision=revision;slot.View=view;
                bank.ActionAt(view.ActorClip("attach"),to,.25118864f,35);
                if(victim!=peer.Lobby.OwnActor&&pullAudio!=null)bank.ActionAt(pullAudio.Clip("tug"),to,.14125375f,15);
            }
            slot.LastSeen=Time.unscaledTimeAsDouble;var loop=slot.Loop;loop.transform.position=from;loop.pitch=1.2f;loop.volume=.07943282f*bank.ActorSfx;
            if(!bank.Audible(from,25)){if(loop.isPlaying)loop.Stop();return;}
            if(!loop.isPlaying){loop.clip=UI.R25LegacyPack.Resolve(view.ActorClip("zip-loop"));if(loop.clip!=null)loop.Play();}
        }
        void EndActorPullAudio(string victim)
        {
            foreach(var slot in actorPulls)if(slot!=null&&slot.Victim==victim){
                if(root!=null&&root.TraversalAudio!=null&&slot.View!=null)
                    root.TraversalAudio.ActionAt(slot.View.ActorClip("release"),slot.Loop.transform.position,.25118864f,35);
                slot.Loop.Stop();slot.View=null;slot.Victim=null;
            }
        }
        void ClearActorPullAudio()
        {
            foreach(var slot in actorPulls)if(slot!=null&&slot.Victim!=null){slot.Loop.Stop();slot.View=null;slot.Victim=null;}
        }
    }
}
#endif
