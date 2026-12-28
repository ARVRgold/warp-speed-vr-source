#if UNITY_6000_0_OR_NEWER
using System;using System.Collections;using System.Collections.Generic;using Ashfall.Modules.WeaponHandling;using UnityEngine;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    // Actual downloaded body / independently hinged barrels plus retained source
    // functional chambers/shell pair. Host alone owns root pose and inventory.
    public sealed class R24Dt11View:MonoBehaviour
    {
        sealed class Casing{public Transform Root;public Vector3 Velocity;public float Life;}
        R23Visuals visuals;bool initialized;long openSeen=-1;readonly List<Casing> cases=new List<Casing>();int cursor;Quaternion neutralRotation=Quaternion.identity;
        public void SetNeutralRotation(Quaternion rotation){neutralRotation=rotation;}
        public bool Ready{get;private set;}public string Failure{get;private set;}public Transform Model{get;private set;}public Transform Hinge{get;private set;}public Transform Offer{get;private set;}public Transform HeldPair{get;private set;}public Transform Arrow{get;private set;}public Transform Muzzle{get;private set;}
        public void InitializeModel(Transform model){if(initialized||model==null)throw new InvalidOperationException("DT11 model initialization");initialized=true;Model=model;Hinge=Node("Source DT11 hinged barrels",Model);Hinge.localPosition=V(R24Dt11Definition.Hinge);Offer=Node("Source DT11 offered pair",Model);HeldPair=Node("Source DT11 held pair",Model);Arrow=Node("Source UP close",Model);Arrow.gameObject.SetActive(false);Muzzle=Node("Source DT11 actual muzzle",Model);Muzzle.localPosition=V(R24Dt11Definition.Muzzle);visuals=new R23Visuals();StartCoroutine(LoadSafely());}
        static Transform Node(string name,Transform parent){var t=new GameObject(name).transform;t.gameObject.layer=18;t.SetParent(parent,false);return t;}
        Transform[] offeredShells,heldShells,seats;
        readonly Vector3[] offsets=new Vector3[2];
        Vector3 breech,hingePivot;float shellScale=1;
        bool nodePivots;
        static Vector3 HingeRest => V(R24Dt11Definition.Hinge);
        public Vector3 ChamberWorld(float angle)
        {
            var rot=Quaternion.AngleAxis(angle*Mathf.Rad2Deg,Vector3.right);
            return Model.TransformPoint(HingeRest+ClosePivotShift(angle)+rot*(breech-HingeRest+Vector3.forward*ShellMid));
        }
        float ShellMid => .0228f*shellScale;
        public Vector3 OfferWorld(float angle) => ChamberWorld(angle)-Model.TransformDirection(Quaternion.AngleAxis(angle*Mathf.Rad2Deg,Vector3.right)*Vector3.forward)*(.084f*Model.lossyScale.z);
        internal Vector3 ReloadInputLocal(Vector3 hand,float angle)
        {
            // Map the displayed seat to the mechanism's frame without moving a tracked hand.
            return V(R24Dt11Definition.Chamber(angle))+Model.InverseTransformVector(hand-ChamberWorld(angle));
        }
        Transform[] Pair(Transform prototype,Transform root)
        {
            var pair=new Transform[2];
            for(int i=0;i<2;i++)pair[i]=Instantiate(prototype.gameObject,root,false).transform;
            return pair;
        }
        void FitShells()
        {
            if(!Ready)return;
            bool imported=R26WeaponSkins.TryDt11Breech(out var fit);
            hingePivot=R26WeaponSkins.ActiveArtPivot("dt11","dt11-barrels",0);
            bool fine=!imported&&hingePivot!=Vector3.zero;
            nodePivots=hingePivot==Vector3.zero;
            if(nodePivots)hingePivot=new Vector3(0,.022f,.145f)-HingeRest;
            breech=imported?new Vector3(0,fit.x,fit.y):fine?new Vector3(0,.0225f,.100f):new Vector3(0,.040f,.113f);
            Vector3 half=imported?Vector3.up*fit.z:fine?Vector3.up*.0095f:Vector3.right*.01153f;
            shellScale=imported?fit.w/.0068f:1;
            for(int i=0;i<2;i++){
                offsets[i]=half*(i==0?-1:1);
                foreach(var shell in new[]{offeredShells[i],heldShells[i],seats[i]})shell.localScale=Vector3.one*shellScale;
                offeredShells[i].localPosition=heldShells[i].localPosition=offsets[i]-Vector3.forward*ShellMid;
            }
            PositionSeats();
        }
        void PositionSeats()
        {
            float angle=Hinge.localEulerAngles.x*Mathf.Deg2Rad;
            Vector3 pivotShift=ClosePivotShift(angle);
            // Pack meshes receive their own art pivot in R26WeaponSkins.
            // Original barrels are plain mesh children, so rotate their parent about the pin.
            Hinge.localPosition=HingeRest+(nodePivots?pivotShift:Vector3.zero);
            Vector3 shift=nodePivots?Vector3.zero:Quaternion.Inverse(Hinge.localRotation)*pivotShift;
            for(int i=0;i<2;i++)seats[i].localPosition=breech-HingeRest+offsets[i]+shift;
        }
        void OnArtReady(string profile){if(profile=="dt11")FitShells();}
        IEnumerator Load()
        {
            yield return visuals.Load("dt11",Model);
            yield return visuals.Load("dt11-barrels",Hinge);
            var prototype=Node("Detailed DT11 shell",Model);
            yield return visuals.Load("dt11-shell",prototype);
            offeredShells=Pair(prototype,Offer);heldShells=Pair(prototype,HeldPair);seats=Pair(prototype,Hinge);
            for(int i=0;i<8;i++){
                var root=Instantiate(prototype.gameObject,Model,false).transform;
                root.name="Source DT11 ejected shell "+i;
                root.gameObject.SetActive(false);cases.Add(new Casing{Root=root});
            }
            prototype.gameObject.SetActive(false);Destroy(prototype.gameObject);
            visuals.ReleaseLoadedBytes();Offer.gameObject.SetActive(false);HeldPair.gameObject.SetActive(false);Arrow.gameObject.SetActive(false);
            Ready=true;FitShells();
            R26WeaponSkins.Changed+=FitShells;R26WeaponSkins.ImportedArtReady+=OnArtReady;
        }
        IEnumerator LoadSafely(){var stack=new Stack<IEnumerator>();stack.Push(Load());while(stack.Count>0){bool more=false;object value=null;try{more=stack.Peek().MoveNext();if(more)value=stack.Peek().Current;}catch(Exception ex){Failure=ex.Message;yield break;}if(!more){stack.Pop();continue;}var child=value as IEnumerator;if(child!=null)stack.Push(child);else yield return value;}}
        static Vector3 V(Ashfall.Core.Float3 p){return new Vector3(p.X,p.Y,p.Z);}
        public void Present(R24Dt11Owner owner,Transform support,bool usable,float seconds,bool effects=true)
        {
            if(!Ready||owner==null)return;
            var s=owner.Snapshot;
            Hinge.localRotation=Quaternion.AngleAxis(s.BoltTravel*Mathf.Rad2Deg,Vector3.right);PositionSeats();
            bool loading=usable&&s.Phase==ReloadPhase.NeedsMagazine&&owner.Reserve!=0;
            bool held=loading&&owner.ReloadGripInProgress&&support!=null;
            Offer.gameObject.SetActive(loading&&!held);HeldPair.gameObject.SetActive(held);
            Offer.SetPositionAndRotation(OfferWorld(s.BoltTravel),Hinge.rotation);
            if(held)HeldPair.SetPositionAndRotation(support.position,Hinge.rotation);
            for(int i=0;i<2;i++){
                bool available=i==0||owner.Reserve!=1;
                offeredShells[i].gameObject.SetActive(available);heldShells[i].gameObject.SetActive(available);
                seats[i].gameObject.SetActive(((owner.LiveMask|owner.SpentMask)&(1<<i))!=0);
            }
            if(openSeen>=0&&owner.OpenEvents>openSeen&&effects)EjectCasings(owner.EjectionAngle);openSeen=owner.OpenEvents;float dt=Mathf.Clamp(seconds,0,.05f);if(usable&&effects)foreach(var casing in cases)if(casing.Life>0){casing.Life-=dt;casing.Root.gameObject.SetActive(casing.Life>0);casing.Velocity+=Vector3.down*9.8f*dt;var start=casing.Root.position;var delta=casing.Velocity*dt;RaycastHit hit;if(delta.sqrMagnitude>0&&Physics.Raycast(start,delta.normalized,out hit,delta.magnitude,(1<<0)|(1<<19),QueryTriggerInteraction.Ignore)){casing.Root.position=hit.point+hit.normal*.02f;casing.Velocity=Vector3.Reflect(casing.Velocity,hit.normal)*.25f;}else casing.Root.position+=delta;}}
        void EjectCasings(float oldHingeAngle){if(cases.Count==0)return;for(int i=0;i<2;i++){var c=cases[cursor++%cases.Count];c.Root.SetParent(null,true);var rot=Quaternion.AngleAxis(oldHingeAngle*Mathf.Rad2Deg,Vector3.right);
                c.Root.SetPositionAndRotation(Model.TransformPoint(HingeRest+ClosePivotShift(oldHingeAngle)+rot*(breech-HingeRest+offsets[i])),Model.rotation*rot);
                c.Root.localScale=Model.lossyScale*shellScale;c.Root.gameObject.SetActive(true);c.Velocity=neutralRotation*new Vector3(i==0?-.3f:.3f,1.3f,-.9f);c.Life=2;}}
        public bool IsTransient(Transform child){if(Offer!=null&&(child==Offer||child.IsChildOf(Offer))||HeldPair!=null&&(child==HeldPair||child.IsChildOf(HeldPair))||Arrow!=null&&(child==Arrow||child.IsChildOf(Arrow)))return true;foreach(var c in cases)if(c.Root!=null&&(child==c.Root||child.IsChildOf(c.Root)))return true;return false;}
        // Pure geometry query for Root reachable-drop checks. Never rewrites model/tracked transforms.
        public bool TryGetBounds(R24Dt11Owner owner,out Bounds bounds){bounds=new Bounds();if(!Ready||owner==null)return false;bool any=false;float scale=Model!=null&&Mathf.Abs(Model.localScale.x)>.0001f?Mathf.Abs(Model.localScale.x):R24Dt11Definition.Scale;var desired=Matrix4x4.TRS(HingeRest+(nodePivots?ClosePivotShift(owner.Snapshot.BoltTravel):Vector3.zero),Quaternion.AngleAxis(owner.Snapshot.BoltTravel*Mathf.Rad2Deg,Vector3.right),Vector3.one);foreach(var filter in Model.GetComponentsInChildren<MeshFilter>(true)){if(filter.sharedMesh==null||filter.name.StartsWith("R23 feedback",StringComparison.Ordinal)||IsTransient(filter.transform))continue;bool live=false,spent=false;for(int i=0;i<2;i++){if(filter.name.StartsWith("LiveShellCap"+i,StringComparison.Ordinal)){live=true;if((owner.LiveMask&(1<<i))==0)spent=true;}if(filter.name.StartsWith("SpentShellCap"+i,StringComparison.Ordinal)){live=true;if((owner.SpentMask&(1<<i))==0)spent=true;}}if(live&&spent)continue;var matrix=filter.transform.IsChildOf(Hinge)?desired*Hinge.worldToLocalMatrix*filter.transform.localToWorldMatrix:Model.worldToLocalMatrix*filter.transform.localToWorldMatrix;matrix=Matrix4x4.Scale(Vector3.one*scale)*matrix;var b=filter.sharedMesh.bounds;for(int i=0;i<8;i++){var point=matrix.MultiplyPoint3x4(b.center+Vector3.Scale(b.extents,new Vector3((i&1)==0?-1:1,(i&2)==0?-1:1,(i&4)==0?-1:1)));if(!any){bounds=new Bounds(point,Vector3.zero);any=true;}else bounds.Encapsulate(point);}}return any;}
        // Static source lobby dock is a fresh authored model, independent of
        // the discarded live097 preview. This changes art only, never ammo.
        Vector3 ClosePivotShift(float angle)
        {
            var pivot=hingePivot;
            return pivot-Quaternion.AngleAxis(angle*Mathf.Rad2Deg,Vector3.right)*pivot;
        }
        internal Vector3 CloseGripWorld(float angle){return Model.TransformPoint(V(R24Dt11Definition.CloseGrip(angle))+ClosePivotShift(angle));}
        internal Vector3 CloseInputLocal(Vector3 world,float angle){return Model.InverseTransformPoint(world)-ClosePivotShift(angle);}
        public void PresentDock(){ClearTransient();if(Hinge==null)return;Hinge.localRotation=Quaternion.identity;if(seats!=null){PositionSeats();foreach(var shell in seats)shell.gameObject.SetActive(true);}openSeen=-1;}
        public void SynchronizeInstance(R24Dt11Owner owner){openSeen=owner==null?-1:owner.OpenEvents;}
        public void ClearTransient(){if(Offer!=null)Offer.gameObject.SetActive(false);if(HeldPair!=null)HeldPair.gameObject.SetActive(false);if(Arrow!=null)Arrow.gameObject.SetActive(false);foreach(var c in cases){c.Life=0;if(c.Root!=null)c.Root.gameObject.SetActive(false);}}
        void OnDestroy(){R26WeaponSkins.Changed-=FitShells;R26WeaponSkins.ImportedArtReady-=OnArtReady;ClearTransient();foreach(var c in cases)if(c.Root!=null)Destroy(c.Root.gameObject);if(visuals!=null)visuals.Dispose();}
    }
}
#endif
