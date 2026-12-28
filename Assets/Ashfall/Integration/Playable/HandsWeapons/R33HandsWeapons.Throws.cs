#if UNITY_6000_0_OR_NEWER
using System;using System.Collections.Generic;using Ashfall.Core;using Ashfall.Integration.Playable.Networking;using UnityEngine;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    // 0.4.0, SHIRT CANNON and RECORD SLINGER in our own hands. In a room the host flies what we throw (R33LanLobby.Throws) and this only shows the muzzle;
    // alone the same R33StageRound flies here, against the physics of the map, and lands like a bullet: same numbers, same hit marks, same riffs.
    public sealed partial class R23HandsWeapons
    {
        sealed class StageFlight{internal R33StageRound Round;internal R33StageView View;internal LocalBullet Bullet;}
        readonly List<StageFlight> stageFlights=new List<StageFlight>();long stageSerial;Collider stageContact;float stageGirth;
        /// <summary>Tests: thrown and still in the air.</summary>
        public int StageFlying{get{return stageFlights.Count;}}
        /// <summary>Alone: one of ours came off a wall, stayed in one or met somebody (then with the collider).</summary>
        public event Action<R33StageRound,R33StageEvent,Collider> StageThrew;
        /// <summary>Alone: a shirt or a record met this collider; the way it pushes.</summary>
        public event Action<string,Collider,Vector3> StageLanded;
        internal Transform StageHand(int hand){return hand==0?left:right;}
        internal void StagePulse(int hand,float strength,float seconds){Pulse(hand,strength,seconds);}
        /// <summary>A shirt over our own eyes and a push. In a room the host says so, alone a bot's cannon does.</summary>
        internal void WearShirt(Vector3 push,bool covers)
        {
            if(covers)StageKit.Cover(R33StageRound.WearSeconds);Pulse(0,.7f,.1f);Pulse(1,.7f,.1f);push=Vector3.ClampMagnitude(push,R33StageRound.Push+R33StageRound.Lift);if(push.sqrMagnitude>.04f)Speed.SpeedModifierBus.RaiseVelocityImpulse(push.normalized,push.magnitude);
        }
        // ---- the turntable: 33 a minute, much faster for a moment after every throw
        Transform[] platters;float platterTurn,platterSpeed;static readonly Vector3 PlatterAt=new Vector3(0,0,.138f);
        /// <summary>Tests: how far the platter has turned, in degrees.</summary>
        public float PlatterTurn{get{return platterTurn;}}
        internal void TurnPlatter(float dt)
        {
            if(ActiveWeaponId!=R33StageRound.Record||selectedWeapon<0||selectedWeapon>=weaponModels.Count)return;if(platters==null||platters.Length==0){var found=new List<Transform>();foreach(var r in weaponModels[selectedWeapon].GetComponentsInChildren<MeshRenderer>(true))if(r.name.StartsWith("Platter/",StringComparison.Ordinal))found.Add(r.transform);platters=found.ToArray();if(platters.Length==0)return;}
            platterSpeed=Mathf.Lerp(198,platterSpeed,Mathf.Exp(-3*dt));platterTurn+=platterSpeed*dt;var turn=Quaternion.AngleAxis(platterTurn%360,Vector3.up);foreach(var p in platters)if(p!=null){p.localRotation=turn;p.localPosition=PlatterAt-turn*PlatterAt;}
        }
        bool LaunchStage(Vector3 origin,Vector3 way,string action,R24LanBallisticProfile gun)
        {
            string kind=ActiveWeaponId;platterSpeed=1900;StageKit.Muzzle(kind,origin,way);if(SharedProjectileAuthority)return true;R23WeaponInstanceInfo instance;int stars=round.TryReadWeaponInstance(action,out instance)?instance.Stars:1;
            var r=new R33StageRound("local/stage/"+(++stageSerial).ToString(System.Globalization.CultureInfo.InvariantCulture),kind,To(origin),To(way));
            stageFlights.Add(new StageFlight{Round=r,View=StageKit.Throw(kind,origin,From(r.Velocity)),Bullet=new LocalBullet{Origin=origin,Direction=way,Gun=gun,Stars=stars,Volley=++localVolley,StartTime=Time.timeAsDouble}});return true;
        }
        void AdvanceStageFlights()
        {
            if(stageFlights.Count==0)return;float dt=gameplayPaused?0:Mathf.Min(Time.deltaTime,.1f);
            for(int i=stageFlights.Count-1;i>=0;i--)
            {
                var f=stageFlights[i];float left=dt;stageGirth=R33StageRound.Girth(f.Round.Kind);
                while(left>1e-5f&&!f.Round.Ended)
                {
                    float step=Mathf.Min(R33StageRound.Step,left);left-=step;stageContact=null;var e=f.Round.Advance(step,SweepStageLocal);if(e==R33StageEvent.None)continue;var at=From(f.Round.Position);var v=From(f.Round.Velocity);
                    if(e==R33StageEvent.Bounce)StageKit.Bounce(at,false);else if(e==R33StageEvent.Stick)StageKit.Land(f.View,at,v);else LandStage(f,stageContact,at,v);
                    if(StageThrew!=null)StageThrew(f.Round,e,stageContact);
                }
                if(f.Round.Ended){StageKit.Drop(f.View);stageFlights.RemoveAt(i);}else StageKit.Fly(f.View,From(f.Round.Position),From(f.Round.Velocity),dt);
            }
        }
        /// <summary>Thin for walls (it goes through every gap a bullet would), as wide as it is for people.</summary>
        R27Gl40Contact SweepStageLocal(Float3 from,Float3 to,out float distance,out Float3 normal)
        {
            var contact=SweepGl40Local(from,to,out distance,out normal);stageContact=gl40Contact;var a=From(from);var d=From(to)-a;float length=d.magnitude;if(length<1e-6f)return contact;
            int mask=Physics.DefaultRaycastLayers&Bots.R24RagdollRules.GameplayQueryMask,count=Physics.SphereCastNonAlloc(a,stageGirth,d/length,gl40Hits,Mathf.Min(length,distance),mask,QueryTriggerInteraction.Ignore);
            for(int i=0;i<count;i++)
            {
                var h=gl40Hits[i];if(h.collider==null||h.distance>distance||Excluded(h.collider))continue;bool body=WorldBulletActor!=null&&WorldBulletActor(h.collider);if(!body)foreach(var t in targets)if(t.Owns(h.collider)){body=true;break;}
                if(!body)continue;distance=h.distance;normal=To(-d/length);stageContact=h.collider;contact=R27Gl40Contact.Body;
            }
            return contact;
        }
        void LandStage(StageFlight f,Collider collider,Vector3 at,Vector3 v)
        {
            StageKit.Strike(f.Round.Kind,at,v,f.Round.Bounces);if(collider==null)return;R23PracticeTarget target=null;foreach(var t in targets)if(t.Owns(collider)){target=t;break;}
            int before=localDamage.Count;AccumulateContact(f.Bullet,collider,target,Vector3.Distance(f.Bullet.Origin,at),collider.ClosestPoint(at),-v.normalized);
            if(localDamage.Count>before){var g=localDamage[before];g.Damage=f.Round.Damage(g.Damage);localDamage[before]=g;}ApplyGroups();
            var push=From(f.Round.Shove);if(f.Round.Kind==R33StageRound.Shirt&&target!=null)StageKit.Dress("target/"+target.TargetId,target.Head.transform,R33StageRound.WearSeconds);if(StageLanded!=null)StageLanded(f.Round.Kind,collider,push);
        }
    }
}
#endif
