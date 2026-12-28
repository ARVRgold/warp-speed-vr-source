#if UNITY_6000_0_OR_NEWER
using System;using System.Collections.Generic;using Ashfall.Core;using Ashfall.Modules.WeaponHandling;using Ashfall.Integration.Playable.Explosives;using Ashfall.Integration.Playable.Networking;using UnityEngine;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    // Warp Speed 0.2.0 gl40 CALLIOPE on the hands (campaign/speed/weapons/gl40/LOG.md).
    // In a LAN session the host flies the round (R24LanLobby.Gl40) and this only presents; offline the same R27Gl40Round
    // stepper runs here against Unity physics. A burst goes through the shared explosion path: blast.Apply on the playable
    // effects (practice targets, valley bots, build panels, self damage), BOTMOVE and campaign bots through WorldHit (once
    // per bot), and SmawDetonated for the explosion graphics.
    public sealed partial class R23HandsWeapons
    {
        sealed class Gl40Flight{public R27Gl40Round Round;public float Power;public Transform View;public float Spin;}
        readonly List<Gl40Flight> gl40Flights=new List<Gl40Flight>();long gl40Serial;string gl40SpentPending;Collider gl40Contact;
        AudioSource[] gl40Voices;int gl40Voice;Material gl40Material,gl40BandMaterial;bool gl40WasSpent;string gl40SpentAction;
        readonly RaycastHit[] gl40Hits=new RaycastHit[32];readonly Collider[] gl40Overlap=new Collider[96];
        /// <summary>Rounds in flight offline (tests).</summary>
        public int Gl40FlyingRounds{get{return gl40Flights.Count;}}
        /// <summary>Offline bursts and bounces (tests, campaign hooks).</summary>
        public event Action<R23GrenadeBlast> Gl40Burst;public event Action<Vector3> Gl40Bounce;
        bool IsGl40{get{return ActiveWeaponId==R27Gl40Round.Kind;}}

        // Called from LaunchBullets after the shot is published (LAN) and the muzzle flash is lit.
        bool LaunchGl40(Vector3 origin,Vector3 direction,string action)
        {
            gl40SpentPending=action;if(SharedProjectileAuthority)return true;
            R24LanBallisticProfile gun;R23WeaponInstanceInfo instance;int stars=round.TryReadWeaponInstance(action,out instance)?instance.Stars:1;
            float power=R24LanBallisticProfile.TryRead(R27Gl40Round.Kind,out gun)?gun.Damage(stars,false,0):R27Gl40Round.CentrePower;
            var flight=new Gl40Flight{Round=new R27Gl40Round("local/gl40/"+(++gl40Serial).ToString(System.Globalization.CultureInfo.InvariantCulture),To(origin),To(direction.normalized*R27Gl40Round.Speed)),Power=power};
            flight.View=Gl40RoundView(content!=null?content:transform);flight.View.position=origin;flight.View.rotation=Quaternion.LookRotation(direction)*Quaternion.Euler(90,0,0);
            gl40Flights.Add(flight);return true;
        }

        void AdvanceGl40Rounds()
        {
            if(gl40SpentPending!=null&&!SharedProjectileAuthority)DiscardSpentGl40(gl40SpentPending);gl40SpentPending=null;
            if(gl40Flights.Count==0)return;
            float dt=gameplayPaused?0:Mathf.Min(Time.deltaTime,.1f);
            for(int i=gl40Flights.Count-1;i>=0;i--){
                var f=gl40Flights[i];float left=dt;
                while(left>1e-5f&&!f.Round.Ended){
                    float step=Mathf.Min(R27Gl40Round.Step,left);left-=step;gl40Contact=null;
                    var e=f.Round.Advance(step,SweepGl40Local);
                    if(e==R27Gl40Event.Bounce){var at=From(f.Round.Position);PlayGl40At("bounce",at,.9f,40);if(Gl40Bounce!=null)Gl40Bounce(at);}
                }
                if(f.View!=null){f.View.position=From(f.Round.Position);var v=From(f.Round.Velocity);if(!f.Round.Bounced&&v.sqrMagnitude>.01f)f.View.rotation=Quaternion.LookRotation(v)*Quaternion.Euler(90,0,0);else{var axis=From(f.Round.SpinAxis);f.View.rotation=Quaternion.AngleAxis(f.Round.SpinRate*dt,axis)*f.View.rotation;}}
                if(f.Round.Ended){gl40Flights.RemoveAt(i);if(f.View!=null)Destroy(f.View.gameObject);BurstGl40Local(f);}
            }
        }

        R27Gl40Contact SweepGl40Local(Float3 from,Float3 to,out float distance,out Float3 normal)
        {
            var a=From(from);var d=From(to)-a;float length=d.magnitude;distance=length;normal=new Float3(0,1,0);
            if(length<1e-6f)return R27Gl40Contact.None;var direction=d/length;
            int mask=Physics.DefaultRaycastLayers&Ashfall.Integration.Playable.Bots.R24RagdollRules.GameplayQueryMask;
            int count=Physics.SphereCastNonAlloc(a,R27Gl40Round.CollisionRadius,direction,gl40Hits,length,mask,QueryTriggerInteraction.Ignore);
            float best=float.PositiveInfinity;RaycastHit nearest=new RaycastHit();
            for(int i=0;i<count;i++){var h=gl40Hits[i];if(h.collider==null||Excluded(h.collider)||R23ImpactMarkSurface.ExcludesBallistic(h.collider))continue;float t=h.distance;if(t<best){best=t;nearest=h;}}
            var result=R27Gl40Contact.None;
            if(best<float.PositiveInfinity){
                distance=best;var n=nearest.normal;if(best<=0&&nearest.point==Vector3.zero)n=-direction;normal=To(n);gl40Contact=nearest.collider;
                bool body=WorldBulletActor!=null&&WorldBulletActor(nearest.collider);foreach(var t in targets)if(t.Owns(nearest.collider)){body=true;break;}
                result=body?R27Gl40Contact.Body:R27Gl40Contact.World;
            }
            // Warp Speed sky roads are world for the round: it bounces off them.
            if(Ashfall.Integration.Playable.Speed.SkyRoads.SpeedSkyRoads.RaycastRoads(a,direction,Mathf.Min(length,distance),out float roadAt,out Vector3 roadNormal)&&roadAt<distance){distance=roadAt;normal=To(roadNormal);gl40Contact=null;result=R27Gl40Contact.World;}
            return result;
        }

        void BurstGl40Local(Gl40Flight f)
        {
            var centre=f.Round.Position;var at=From(centre);
            var blast=new R23GrenadeBlast(f.Round.Id,R27Gl40Round.Kind,0,centre,R27Gl40Round.Radius,f.Power,true);
            if(smawEffects!=null&&head!=null)blast.Apply(smawEffects,To(head.transform.position));
            // BOTMOVE and campaign bots take blast damage through the bullet lane's WorldHit, once per bot (valley bots and
            // practice targets were already hit by Apply above).
            if(WorldHit!=null&&WorldBulletActor!=null&&MeleeWorldTargetId!=null){
                int mask=Physics.DefaultRaycastLayers&Ashfall.Integration.Playable.Bots.R24RagdollRules.GameplayQueryMask;
                int n=Physics.OverlapSphereNonAlloc(at,R27Gl40Round.Radius,gl40Overlap,mask,QueryTriggerInteraction.Ignore);
                var nearest=new Dictionary<string,KeyValuePair<Collider,float>>(StringComparer.Ordinal);
                for(int i=0;i<n;i++){var c=gl40Overlap[i];if(c==null||!WorldBulletActor(c))continue;string key=MeleeWorldTargetId(c);if(key==null||!key.StartsWith("botmove/",StringComparison.Ordinal))continue;
                    float distance=Vector3.Distance(c.ClosestPoint(at),at);KeyValuePair<Collider,float> prior;if(!nearest.TryGetValue(key,out prior)||distance<prior.Value)nearest[key]=new KeyValuePair<Collider,float>(c,distance);}
                foreach(var pair in nearest.Values){float amount=R27Gl40Round.DamageAt(f.Power,pair.Value);if(amount<=0)continue;ActorBulletContact=false;ActorBulletOrigin=at;ActorBulletPoint=pair.Key.ClosestPoint(at);ActorBulletNormal=(ActorBulletPoint-at).sqrMagnitude>1e-6f?(ActorBulletPoint-at).normalized:Vector3.up;WorldHit(pair.Key,amount);}
            }
            foreach(var target in targets)target.Refresh(round);
            if(SmawDetonated!=null)SmawDetonated(blast);
            PlayGl40At("burst",at,1f,160);
            if(Gl40Burst!=null)Gl40Burst(blast);
        }

        // A launcher with no round loaded and none left to load is thrown away, like the SMAW.
        void DiscardSpentGl40(string action)
        {
            if(action==null||round==null||!ownedWeapons.Contains(action)||!round.IsLauncherInstance(action))return;
            var state=round.ReadWeapon(action);if(state.Loaded>0||round.ReadReserve(action)!=0)return;
            ownedWeapons.Remove(action);ownedWeaponOrder.Remove(action);
            if(activeActionId!=action){UpdateWeaponPresentation();return;}
            HasWeapon=false;holstered=true;foreach(string other in ownedWeaponOrder){round.SelectWeapon(other);activeActionId=other;selectedWeapon=Array.IndexOf(weaponIds,ResolveWeaponProfile(other));break;}
            ApplyWeaponSelection();UpdateWeaponPresentation();
        }
        /// <summary>LAN: the host's ammo row says this launcher is spent (SMAW or gl40); drop it from the local inventory.</summary>
        internal void RetireNetworkLauncher(string id)
        {
            if(ResolveWeaponProfile(id)=="smaw"){RetireNetworkSmaw(id);return;}
            if(id==null||round==null||!round.IsLauncherInstance(id)||!ownedWeapons.Contains(id))return;
            var state=round.ReadWeapon(id);if(state.Loaded>0||round.ReadReserve(id)!=0)return;
            ownedWeapons.Remove(id);ownedWeaponOrder.Remove(id);if(activeActionId!=id){UpdateWeaponPresentation();return;}
            HasWeapon=false;holstered=true;foreach(string action in ownedWeaponOrder){round.SelectWeapon(action);activeActionId=action;selectedWeapon=Array.IndexOf(weaponIds,ResolveWeaponProfile(action));break;}
            ApplyWeaponSelection();UpdateWeaponPresentation();
        }

        // Reload cues: the shot leaves the gun closed on its case (no cue); breaking open is "break_open" (played by
        // PresentGl40Break), the round going in is "mag_insert", closing is "bolt" (the snap shut).
        static string Gl40ReloadCue(ReloadPhase before,ReloadPhase after)
        {
            if(before==ReloadPhase.Ready&&after==ReloadPhase.NeedsMagazine)return "";
            if(after==ReloadPhase.NeedsMagazine)return "";
            return ReloadCue(before,after);
        }

        // ---- presentation
        // The SMAW stand-in art has no round: give it a "Magazine/" part (a 40 mm grenade, plain olive with a brass band,
        // no markings) seated at the breech, before the magazine presentation is built from Magazine/ parts.
        void PrepareGl40StandIn()
        {
            int i=Array.IndexOf(weaponIds,R27Gl40Round.Kind);if(i<0||i>=weaponModels.Count||weaponModels[i]==null)return;
            foreach(var r in weaponModels[i].GetComponentsInChildren<MeshRenderer>(true))if(r.name.StartsWith("Magazine/",StringComparison.Ordinal))return;
            var definition=WeaponDefinition(R27Gl40Round.Kind);if(definition==null)return;float s=definition.ModelScale>0?definition.ModelScale:1;
            var go=new GameObject("Magazine/gl40-round");go.layer=weaponModels[i].gameObject.layer;go.transform.SetParent(weaponModels[i],false);
            go.AddComponent<MeshFilter>().sharedMesh=Gl40RoundMesh(magazineHomes[i],.04f/s,.09f/s);
            go.AddComponent<MeshRenderer>().sharedMaterial=Gl40Material(false);
        }
        static Mesh Gl40RoundMesh(Vector3 centre,float diameter,float length)
        {
            // A closed cylinder along +Z with a rounded-off nose ring, vertices in model space so loose copies sit right.
            const int sides=16;var v=new List<Vector3>();var n=new List<Vector3>();var t=new List<int>();float r=diameter*.5f,h=length*.5f;
            for(int k=0;k<=sides;k++){float a=k*Mathf.PI*2/sides;var d=new Vector3(Mathf.Cos(a),Mathf.Sin(a),0);v.Add(centre+d*r+Vector3.back*h);n.Add(d);v.Add(centre+d*r*.82f+Vector3.forward*h);n.Add((d+Vector3.forward*.4f).normalized);}
            for(int k=0;k<sides;k++){int a=k*2;t.AddRange(new[]{a,a+1,a+2,a+1,a+3,a+2});}
            int back=v.Count;v.Add(centre+Vector3.back*h);n.Add(Vector3.back);int front=v.Count;v.Add(centre+Vector3.forward*h);n.Add(Vector3.forward);
            for(int k=0;k<sides;k++){int a=k*2;t.AddRange(new[]{back,a+2,a});t.AddRange(new[]{front,a+1,a+3});}
            var mesh=new Mesh{name="gl40 round"};mesh.SetVertices(v);mesh.SetNormals(n);mesh.SetTriangles(t,0);mesh.RecalculateBounds();return mesh;
        }
        Material Gl40Material(bool band)
        {
            if(band&&gl40BandMaterial!=null)return gl40BandMaterial;if(!band&&gl40Material!=null)return gl40Material;
            var m=new Material(Shader.Find("Universal Render Pipeline/Lit"));m.SetColor("_BaseColor",band?new Color(.62f,.47f,.2f):new Color(.24f,.27f,.17f));m.SetFloat("_Metallic",band?.8f:.25f);m.SetFloat("_Smoothness",band?.55f:.35f);targetMaterials.Add(m);
            if(band)gl40BandMaterial=m;else gl40Material=m;return m;
        }
        Transform Gl40RoundView(Transform parent)
        {
            var body=GameObject.CreatePrimitive(PrimitiveType.Cylinder);body.name="gl40 round in flight";Destroy(body.GetComponent<Collider>());body.transform.SetParent(parent,false);
            body.transform.localScale=new Vector3(.04f,.045f,.04f);body.GetComponent<Renderer>().sharedMaterial=Gl40Material(false);
            var band=GameObject.CreatePrimitive(PrimitiveType.Cylinder);band.name="gl40 round band";Destroy(band.GetComponent<Collider>());band.transform.SetParent(body.transform,false);
            band.transform.localPosition=new Vector3(0,.55f,0);band.transform.localScale=new Vector3(1.06f,.18f,1.06f);band.GetComponent<Renderer>().sharedMaterial=Gl40Material(true);
            return body.transform;
        }
        /// <summary>Remote/host rounds drawn by the LAN session use the same look.</summary>
        internal Transform CreateGl40RoundView(Transform parent){return Gl40RoundView(parent);}

        // Tips "Barrel/" parts, the seated round and the stand-in charging block about the break pivot; hides the offered
        // round while the gun is still closed on its case; plays the break-open cue when the gun opens.
        void PresentGl40Break(int i,HandlingSnapshot state,bool selected)
        {
            var definition=WeaponDefinition(R27Gl40Round.Kind);if(definition==null||weaponModels[i]==null)return;
            float angle=R27Gl40Break.Angle(state,definition);var turn=Quaternion.AngleAxis(angle,Vector3.right);var pivot=From(R27Gl40Break.Pivot);
            foreach(var r in weaponModels[i].GetComponentsInChildren<MeshRenderer>(true)){
                if(!r.name.StartsWith("Barrel/",StringComparison.Ordinal)&&!r.name.StartsWith("Magazine/",StringComparison.Ordinal))continue;
                var tr=r.transform;Vector3 restPosition;if(!boltRestPositions.TryGetValue(tr,out restPosition)){restPosition=tr.localPosition;boltRestPositions.Add(tr,restPosition);gl40RestRotations[tr]=tr.localRotation;}
                tr.localPosition=pivot+turn*(restPosition-pivot);tr.localRotation=turn*gl40RestRotations[tr];
            }
            foreach(var part in boltParts[i])if(part!=null&&!part.name.StartsWith("Barrel/",StringComparison.Ordinal)){var rest=boltRestPositions[part];part.localPosition=pivot+turn*(rest-pivot);part.localRotation=turn;}
            if(state.SpentChamber&&offeredMagazines[i]!=null)offeredMagazines[i].gameObject.SetActive(false);
            bool spent=state.Phase==ReloadPhase.NeedsMagazine&&state.SpentChamber;string action=i==selectedWeapon?activeActionId:weaponIds[i];
            if(selected&&action==gl40SpentAction&&gl40WasSpent&&!spent&&state.Phase==ReloadPhase.NeedsMagazine&&audioCues!=null&&FeedbackAllowed)audioCues.Play(R27Gl40Round.Kind,"break_open",false);
            if(selected){gl40WasSpent=spent;gl40SpentAction=action;}
        }
        readonly Dictionary<Transform,Quaternion> gl40RestRotations=new Dictionary<Transform,Quaternion>();

        internal void PlayGl40At(string action,Vector3 at,float gain,float range)
        {
            var clip=WorldActionClip(R27Gl40Round.Kind,action,UnityEngine.Random.Range(0,4));if(clip==null)return;
            if(gl40Voices==null){gl40Voices=new AudioSource[6];for(int k=0;k<gl40Voices.Length;k++){var go=new GameObject("gl40 world voice "+k);go.transform.SetParent(content!=null?content:transform,false);var s=go.AddComponent<AudioSource>();s.playOnAwake=false;s.spatialBlend=1;s.rolloffMode=AudioRolloffMode.Logarithmic;s.minDistance=2;gl40Voices[k]=s;}}
            var voice=gl40Voices[gl40Voice++%gl40Voices.Length];voice.Stop();voice.transform.position=at;voice.clip=clip;voice.maxDistance=range;voice.volume=Mathf.Clamp01(gain)*sfxVolume;voice.Play();
        }
    }
}
#endif
