#if UNITY_6000_0_OR_NEWER
using System;using System.Collections;using System.Collections.Generic;using Ashfall.Core;using Ashfall.Integration.Playable.Appearance;using Ashfall.Integration.Playable.HandsWeapons;using UnityEngine;using UnityEngine.Rendering;
namespace Ashfall.Integration.Playable.Networking
{
    // Render-only replica: no XR component, Rigidbody, Collider, health pool,
    // inventory, input sampling or authority/physics writes.
    [DefaultExecutionOrder(900)]
    public sealed partial class R24LanRemoteAvatar:MonoBehaviour
    {
        Ashfall.Integration.Playable.Traversal.R25TraversalPresentation traversal;Ashfall.Integration.Playable.Traversal.R25WebState webState;
        public void SetWeb(Ashfall.Integration.Playable.Traversal.R25WebState state){webState=state;}
        Transform head,left,right,nameTag;R23PlayerAppearance appearance;R23Visuals gloves;R24LanPose target;Camera viewer;
        double poseReceived;
        bool initialized,handsReady,visible,snapped;float nextStyle;int requestedStyle=-1;readonly List<MeshRenderer> handRenderers=new List<MeshRenderer>();
        public string Actor{get;private set;}public string Failure{get;private set;}public bool Ready{get{return handsReady&&appearance!=null&&appearance.Ready;}}
        public bool Visible{get{return visible&&Ready;}}public Transform Head{get{return head;}}public R23PlayerAppearance Appearance{get{return appearance;}}
        public float LargestRawHandFrameSeconds{get;private set;}public float LargestGloveStepSeconds{get;private set;}public int ArtUpdateCount{get;private set;}
        public void Initialize(string actor,string name,Camera viewer,R24LanPose pose)
        {
            if(initialized||pose==null||!pose.Valid)throw new ArgumentException("Actual remote presence required");initialized=true;Actor=actor;this.viewer=viewer;target=pose;poseReceived=Time.realtimeSinceStartupAsDouble;
            head=Child("Remote head");left=Child("Remote left glove art");right=Child("Remote right glove art");nameTag=Child("Remote name");
            var text=nameTag.gameObject.AddComponent<TextMesh>();text.text=name;text.richText=false;text.font=Resources.Load<Font>("R23InventoryUI");text.fontSize=64;text.characterSize=.024f;text.anchor=TextAnchor.MiddleCenter;text.alignment=TextAlignment.Center;text.color=Color.white;
            if(text.font==null)throw new InvalidOperationException("Existing source UI font missing");R26WorldText.BindThroughWalls(text);nameTag.gameObject.layer=18;
            ApplyPose(1);appearance=gameObject.AddComponent<R23PlayerAppearance>();appearance.GloveMaterialChanged+=ApplyGloves;appearance.SetHandArtPointReader(ReadHandPoint);appearance.InitializeRemote(transform,head,left,right,pose.Style);requestedStyle=pose.Style;
            traversal=gameObject.AddComponent<Ashfall.Integration.Playable.Traversal.R25TraversalPresentation>();traversal.Initialize();
            gloves=new R23Visuals();StartCoroutine(LoadGloves());SetVisible(true);
        }
        Transform Child(string label){var t=new GameObject(label).transform;t.SetParent(transform,false);return t;}
        static Vector3 V(Float3 p){return new Vector3(p.X,p.Y,p.Z);}static Quaternion Q(R24LanRotation q){return new Quaternion(q.X,q.Y,q.Z,q.W);}
        bool ReadHandPoint(int hand,Vector3 local,out Vector3 world){var t=hand==0?left:right;world=t.TransformPoint(local);return handsReady;}
        public void Receive(R24LanPose pose){Receive(pose,Time.realtimeSinceStartupAsDouble);}
        public void Receive(R24LanPose pose,double receivedAt){if(pose==null||!pose.Valid)throw new ArgumentException("Remote visual pose");poseReceived=receivedAt;target=pose;}
        public void SetVisible(bool value){visible=value;if(!value){HideTeamSilhouette();StopRescueAudio();}if(!value&&traversal!=null)StopActorTraversal();if(appearance!=null)appearance.SetPresentationState(value,false);if(left!=null)left.gameObject.SetActive(value&&handsReady);if(right!=null)right.gameObject.SetActive(value&&handsReady);if(nameTag!=null)nameTag.gameObject.SetActive(value&&Ready&&teamNameAllowed);}
        void ApplyGloves(Material material){foreach(var renderer in handRenderers)if(renderer!=null){renderer.sharedMaterial=material;renderer.enabled=material!=null;renderer.shadowCastingMode=ShadowCastingMode.Off;}}
        IEnumerator LoadGloves()
        {
            var jobs=new Stack<IEnumerator>();jobs.Push(gloves.Load("right",right));jobs.Push(gloves.Load("left",left));
            try{while(jobs.Count>0){bool moved=false;object current=null;try{moved=jobs.Peek().MoveNext();if(moved)current=jobs.Peek().Current;}catch(Exception e){Failure=e.ToString();break;}if(!moved){var done=jobs.Pop()as IDisposable;if(done!=null)done.Dispose();continue;}var nested=current as IEnumerator;if(nested!=null)jobs.Push(nested);else yield return current;}}
            finally{while(jobs.Count>0){var done=jobs.Pop()as IDisposable;if(done!=null)done.Dispose();}}
            if(Failure!=null)yield break;handRenderers.AddRange(left.GetComponentsInChildren<MeshRenderer>(true));handRenderers.AddRange(right.GetComponentsInChildren<MeshRenderer>(true));ApplyGloves(appearance.CurrentGloveMaterial);gloves.ReleaseLoadedBytes();handsReady=true;SetVisible(visible);
        }
        Vector3 carriedAt,heardFeet;int carriedFrame=-9;bool carried;
        /// <summary>The race knows better where this friend is right now (0.5.2): the head goes there this frame, the body and the hands with it.</summary>
        internal void CarryTo(Vector3 eye,float spin=0){carriedAt=eye;carriedFrame=Time.frameCount;Spin=spin;}
        void ApplyPose(float alpha)
        {
            heardFeet=carried?Vector3.Lerp(heardFeet,V(target.Root.Position),alpha):transform.position;carried=false;
            // Set the parent first, then overwrite all child world targets. A
            // parent move must not add that displacement to received hands.
            Vector3 lead=target.Riding?V(Ashfall.Integration.Playable.Vehicles.R25BikeRider.Remote(new Float3(),target.Velocity,Time.realtimeSinceStartupAsDouble-poseReceived)):Vector3.zero;
            Vector3 hp=head.position,lp=left.position,rp=right.position;Quaternion hq=head.rotation,lq=left.rotation,rq=right.rotation;
            Vector3 rootAt=V(target.Root.Position)+lead;
            var moon=target.CarId==Speed.SpeedMoon.NetId?Speed.SpeedMoon.Active:null;
            if(moon!=null){
                // On THE GREEN ROOM's moon: take its whole step, ease only the rider's own steps on it.
                var carried=moon.transform.TransformPoint(new Vector3(target.CarX*.01f,0,target.CarZ*.01f));
                if((carried-rootAt).sqrMagnitude<36){lead=carried-V(target.Root.Position);var step=moon.Moved;transform.position+=step;hp+=step;lp+=step;rp+=step;rootAt=carried;}
            }
            else if(target.CarId!=0&&World.R26CyberTraffic.Active!=null){
                var car=World.R26CyberTraffic.Active.Car(target.CarId);
                if(car!=null&&car.Solid){
                    var carried=car.transform.TransformPoint(new Vector3(target.CarX*.01f,0,target.CarZ*.01f));carried.y=rootAt.y;
                    if((carried-rootAt).sqrMagnitude<36){
                        // Interpolate head and hands relative to the rendered root; packet delay
                        // must not ease an otherwise still passenger backwards off the roof.
                        lead=carried-V(target.Root.Position);
                        var advance=carried-transform.position;hp+=advance;lp+=advance;rp+=advance;rootAt=carried;
                    }
                }
            }
            else if(Time.frameCount-carriedFrame<=1&&(carriedAt-V(target.Head.Position)).sqrMagnitude<900){
                lead=carriedAt-V(target.Head.Position);rootAt=V(target.Root.Position)+lead;
                carried=true;if(alpha>=1)heardFeet=V(target.Root.Position);var step=carriedAt-hp;transform.position+=step;hp+=step;lp+=step;rp+=step;
            }
            transform.SetPositionAndRotation(target.CarId!=0&&moon==null?rootAt:Vector3.Lerp(transform.position,rootAt,alpha),Quaternion.Slerp(transform.rotation,Q(target.Root.Rotation),alpha));
            head.SetPositionAndRotation(Vector3.Lerp(hp,V(target.Head.Position)+lead,alpha),Quaternion.Slerp(hq,Q(target.Head.Rotation),alpha));left.SetPositionAndRotation(Vector3.Lerp(lp,V(target.Left.Position)+lead,alpha),Quaternion.Slerp(lq,Q(target.Left.Rotation),alpha));right.SetPositionAndRotation(Vector3.Lerp(rp,V(target.Right.Position)+lead,alpha),Quaternion.Slerp(rq,Q(target.Right.Rotation),alpha));
        }
        bool inFace;
        /// <summary>A friend whose head is where yours is (everybody at the same pedestal, the same door): the body is not drawn, or you would look out through its collar. The hands stay.</summary>
        bool InYourFace(){return inFace=teamNameAllowed&&viewer!=null&&(head.position-viewer.transform.position).sqrMagnitude<(inFace?.3f:.2f);}
        void LateUpdate()
        {
            if(!initialized||target==null)return;Upright();if(Time.frameCount-carriedFrame>1)Spin=0;float dt=Mathf.Max(.0001f,Time.unscaledDeltaTime);ApplyPose(target.Riding?1:snapped?1-Mathf.Exp(-18*dt):1);snapped=true;
            if(target.Style!=requestedStyle&&Time.unscaledTime>=nextStyle){requestedStyle=target.Style;nextStyle=Time.unscaledTime+1;appearance.SelectSourceIndex(target.Style);}
            if(appearance.Failure!=null&&!appearance.Ready)Failure=appearance.Failure;appearance.VehicleSeated=target.Riding;appearance.SetFlightTrailMode(target.Gliding?Ashfall.Modules.Flight.FlightMode.Glide:target.Diving?Ashfall.Modules.Flight.FlightMode.Dive:Ashfall.Modules.Flight.FlightMode.Air);appearance.SetMotionState(target.Supported,target.Gliding||head!=null&&Speed.Pit.PitWater.Lies(head.position),Away?Vector3.zero:V(target.Velocity));appearance.SetPresentationState(visible&&(target.Tracked||Away)&&!InYourFace(),false);
            PresentActorTraversal(dt);
            PresentRemoteLifeAndWeapon();TickFootsteps(dt);if(handsReady){float handSeconds=Mathf.Min(dt,.25f);LargestRawHandFrameSeconds=Mathf.Max(LargestRawHandFrameSeconds,dt);LargestGloveStepSeconds=Mathf.Max(LargestGloveStepSeconds,handSeconds);gloves.PoseHand(0,(remoteHand==0?remoteProfile:remoteSecondary??remoteProfile)??"",R24LanLoadout.Melee(remoteProfile),RemoteHolding(0),target.LeftGrip,0,handSeconds);gloves.PoseHand(1,(remoteHand==1?remoteProfile:remoteSecondary??remoteProfile)??"",R24LanLoadout.Melee(remoteProfile),RemoteHolding(1),target.RightGrip,0,handSeconds);ArtUpdateCount++;}PresentTeamTag();PresentTeamSilhouette();if(appearance!=null)RollWith(appearance);
        }
        void OnDestroy(){DisposeTeamSilhouette();DisposeTeamTag();DisposeRemotePresentation();StopAllCoroutines();if(appearance!=null){appearance.GloveMaterialChanged-=ApplyGloves;appearance.SetPresentationState(false,false);}if(gloves!=null){gloves.Dispose();gloves=null;}}
    }
}
#endif
