#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.HandsWeapons;using Ashfall.Modules.HealthStates;using UnityEngine;
namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanSession
    {
        double lastLocalVolley=double.NegativeInfinity; // WPN-CX4-SEMI ammo settle clock (SendVolley)
        public int HitConfirmsPresented{get;private set;}public R26HitConfirm LastHitConfirm{get;private set;} // HITBOX NetBot evidence
        readonly R24LanRemoteAvatar[] aimAvatars=new R24LanRemoteAvatar[R26RemoteAimVolumes.Capacity];readonly Transform[] aimHeads=new Transform[R26RemoteAimVolumes.Capacity];
        struct PendingBulletEffect{public R26HitConfirm Hit;public double At;public R24LanRemoteAvatar View;public int Life;}
        readonly System.Collections.Generic.List<PendingBulletEffect> bulletEffects=new System.Collections.Generic.List<PendingBulletEffect>(32);
        R24LanLobby bulletEffectLobby;long bulletEffectEpoch;
        // Every session frame (from SyncAmmo): host-confirmed hit markers, then remote aim volumes.
        void SyncCombatFeedback()
        {
            if(peer==null||root==null||root.Gameplay==null)return;var lobby=peer.Lobby;R26HitConfirm hit;int budget=16;
            if(bulletEffectLobby!=lobby||bulletEffectEpoch!=lobby.Epoch){bulletEffects.Clear();bulletEffectLobby=lobby;bulletEffectEpoch=lobby.Epoch;}
            while(budget-->0&&lobby.TryDequeueHitConfirm(out hit))if(root.Ready&&(root.Lobby==null||!root.Lobby.Visible))PresentHitConfirm(hit);
            AdvanceBulletEffects();
            SyncRemoteAim(lobby);
        }
        void QueueBulletEffect(R26HitConfirm hit)
        {
            var f=hit.Firearm.Value;
            double at=root.Gameplay.StreakArrival(f.Shooter,f.Volley,f.Pellet,BulletPoint(f.Contact));
            remoteAvatars.TryGetValue(hit.Victim,out var view);
            var effect=new PendingBulletEffect{Hit=hit,At=at,View=view,Life=view==null?-1:view.WoundLife};
            if(bulletEffects.Count>=32)bulletEffects.RemoveAt(0);
            bulletEffects.Add(effect);
        }
        void AdvanceBulletEffects()
        {
            if(!root.Ready||root.Lobby!=null&&root.Lobby.Visible){bulletEffects.Clear();return;}
            double now=Time.unscaledTimeAsDouble;
            for(int i=bulletEffects.Count-1;i>=0;i--){
                var e=bulletEffects[i];if(e.At>now)continue;
                bulletEffects.RemoveAt(i);
                var hit=e.Hit;var f=hit.Firearm.Value;
                Vector3 point=BulletPoint(f.Contact),normal=BulletPoint(f.Normal),wound=point,surface=normal;
                var view=e.View;Transform attachment=null;
                if(view!=null&&view.WoundLife==e.Life&&!hit.Kill&&RemotePresentationLife(hit.Victim)==LifeState.Alive)
                    attachment=view.LocateBulletWound(f,BulletPoint(hit.Point),out wound,out surface);
                root.Gameplay.PlayActorBulletHit(point,normal,hit.Health>0,view==null?null:view.transform,attachment,wound,surface);
            }
        }
        // MP-HITMARKER: the local practice/bot hit presentation (source hit cue + one damage
        // number). Blades use the admitted contact. Guns use the displayed or host victim head.
        void PresentHitConfirm(R26HitConfirm hit)
        {
            if(hit.Firearm.HasValue&&hit.Victim!=peer.Lobby.OwnActor)QueueBulletEffect(hit);
            if(hit.Observer)return;
            Speed.SpeedHeat.Dealt(hit.Total);if(Speed.AllNighter.SpeedNight.Active!=null)Speed.AllNighter.SpeedNight.Active.RoomHit(hit); // 0.3.0: riffs in a room
            root.Gameplay.PlayConfirmedHitCue();HitConfirmsPresented++;LastHitConfirm=hit;if(root.CombatDamageNumbers==null)return;
            if(hit.BladeContact){root.CombatDamageNumbers.EmitBlade(hit.Total,new Vector3(hit.Point.X,hit.Point.Y,hit.Point.Z),hit.Shield>0,hit.Headshot);return;}
            R24LanRemoteAvatar view;Transform head;Vector3 anchor;
            if(remoteAvatars.TryGetValue(hit.Victim,out view)&&view!=null&&view.Visible&&(head=AimHead(view))!=null)anchor=head.position;
            else if(hit.Located)anchor=new Vector3(hit.Point.X,hit.Point.Y,hit.Point.Z);else return;
            root.CombatDamageNumbers.Emit(hit.Total,anchor+Vector3.up*.15f,hit.Shield>0,hit.Headshot); // 0.2.0 step 10: headshots print in enemy ink
        }
        // MP-RETICLE: visible, living remote avatars become reticle aim volumes this frame.
        void SyncRemoteAim(R24LanLobby lobby)
        {
            var gameplay=root.Gameplay;gameplay.BeginRemoteAim();if(!root.Ready||lobby.SelectedMap!=null&&lobby.SelectedMap.Rules==null)return;
            foreach(var entry in remoteAvatars){var view=entry.Value;if(view==null||!view.Visible)continue;R24LanHealthState health;if(lobby.TryReadHealth(entry.Key,out health)&&health.Life!=LifeState.Alive)continue;var head=AimHead(view);if(head!=null&&!gameplay.AddRemoteAimBody(head,view.RenderedBody))break;}
        }
        // R24LanRemoteAvatar keeps its head transform private; resolve the named child once per avatar.
        Transform AimHead(R24LanRemoteAvatar view)
        {
            for(int i=0;i<aimAvatars.Length;i++)if(ReferenceEquals(aimAvatars[i],view)&&aimHeads[i]!=null)return aimHeads[i];
            var head=view.transform.Find("Remote head");if(head==null)return null;
            for(int i=0;i<aimAvatars.Length;i++)if(aimAvatars[i]==null){aimAvatars[i]=view;aimHeads[i]=head;break;}
            return head;
        }
    }
}
#endif
