#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using Ashfall.Integration.Playable.Bots;
namespace Ashfall.Integration.Playable.Appearance
{
    // DEATH-RAGDOLL (r23): a short-lived, render-only player corpse built from the avatar's live pose.
    // Body plan and feel follow Godot ragdoll.gd: torso, head, two arms, two thighs, two shins;
    // ConeTwist swings .55/1.15/.9/.75 rad, twist .4 rad, damping .35/1.8, friction .75, bounce .02.
    // Quest budget: 8 box bodies on the ragdoll layer (world contact only, never gameplay raycasts),
    // shared kit meshes (only the two arm tubes and glove poses are copied), no shadows,
    // at most four corpses, Lifetime seconds then a short sink.
    public sealed class R26DeathRagdoll:MonoBehaviour
    {
        public const int MaximumCorpses=6;
        public const float Lifetime=20,Sink=.6f,HeadClearance=.45f;
        // Warp Speed playtest 1 ("bot deaths more obvious, the ragdoll must be really apparent"): corpses may fly as
        // fast as the speed game (the shared 12 m/s ragdoll cap made a 50 m/s kill crumple in place), spin harder,
        // and travel farther before they are retired, and six may lie around at once instead of four.
        public const float MaxLaunchSpeed=46,MaxSpinSpeed=22,MaxSpread=160,MaxFling=40;
        static readonly List<R26DeathRagdoll> live=new List<R26DeathRagdoll>(MaximumCorpses);
        public static int LiveCount{get{live.RemoveAll(x=>x==null||x.retired);return live.Count;}}
        // FNV-1a of the actor id: every peer derives the same push for the same player.
        public static int Seed(string actor){unchecked{uint h=2166136261;if(actor!=null)foreach(char c in actor){h^=c;h*=16777619;}return (int)(h&0x7fffffff);}}
        public static void RetireAll(){foreach(var corpse in live.ToArray())if(corpse!=null)corpse.Retire();live.Clear();}
        readonly List<Rigidbody> bodies=new List<Rigidbody>(8);readonly List<UnityEngine.Object> owned=new List<UnityEngine.Object>();
        internal System.Action ReleaseBuilderOutfitKit;
        internal void OwnBuilderOutfitMaterial(Material material){owned.Add(material);}
        readonly List<GameObject> eyeHidden=new List<GameObject>();readonly List<int> eyeLayers=new List<int>();
        PhysicsMaterial contact;Transform ownerEye;Rigidbody head;float age;bool retired,sinking;
        public float Age{get{return age;}}
        public int BodyCount{get{return bodies.Count;}}
        public bool Retired{get{return retired;}}
        public Rigidbody BodyAt(int index){return bodies[index];}
        internal static R26DeathRagdoll Begin(string name,Vector3 at)
        {
            live.RemoveAll(x=>x==null||x.retired);
            while(live.Count>=MaximumCorpses){var oldest=live[0];live.RemoveAt(0);if(oldest!=null)oldest.Retire();}
            var corpse=new GameObject(name).AddComponent<R26DeathRagdoll>();corpse.transform.position=at;
            corpse.contact=new PhysicsMaterial("R26 corpse friction.75/bounce.02"){dynamicFriction=.75f,staticFriction=.75f,bounciness=.02f,frictionCombine=PhysicsMaterialCombine.Average,bounceCombine=PhysicsMaterialCombine.Minimum};
            live.Add(corpse);return corpse;
        }
        internal Rigidbody Body(string label,Vector3 center,Quaternion rotation,Vector3 size,float mass)
        {
            var node=new GameObject("Corpse "+label);node.layer=R24RagdollRules.ColliderLayer;node.transform.SetParent(transform,false);node.transform.SetPositionAndRotation(center,rotation);
            var body=node.AddComponent<Rigidbody>();body.isKinematic=true;body.useGravity=true;body.mass=mass;body.linearDamping=.35f;body.angularDamping=1.8f;
            body.maxLinearVelocity=MaxLaunchSpeed;body.maxAngularVelocity=MaxSpinSpeed;body.interpolation=RigidbodyInterpolation.Interpolate;
            var shape=node.AddComponent<BoxCollider>();shape.size=size;shape.sharedMaterial=contact;
            shape.includeLayers=R24RagdollRules.WorldMask;shape.excludeLayers=~R24RagdollRules.WorldMask;shape.layerOverridePriority=1;
            bodies.Add(body);return body;
        }
        internal void Joint(Rigidbody parent,Rigidbody child,Vector3 anchor,Vector3 twistAxis,float swing)
        {
            if(parent==null||child==null)return;
            var joint=child.gameObject.AddComponent<CharacterJoint>();joint.connectedBody=parent;joint.autoConfigureConnectedAnchor=false;
            joint.anchor=child.transform.InverseTransformPoint(anchor);joint.connectedAnchor=parent.transform.InverseTransformPoint(anchor);
            Vector3 axis=twistAxis.sqrMagnitude>.000001f?twistAxis.normalized:Vector3.up;Vector3 side=Vector3.Cross(axis,Mathf.Abs(axis.y)<.9f?Vector3.up:Vector3.right).normalized;
            joint.axis=child.transform.InverseTransformDirection(axis);joint.swingAxis=child.transform.InverseTransformDirection(side);
            joint.lowTwistLimit=new SoftJointLimit{limit=-.4f*Mathf.Rad2Deg};joint.highTwistLimit=new SoftJointLimit{limit=.4f*Mathf.Rad2Deg};
            joint.swing1Limit=joint.swing2Limit=new SoftJointLimit{limit=swing*Mathf.Rad2Deg};joint.enableCollision=false;joint.enableProjection=true;
        }
        // Shares the source mesh and material; the copy keeps the source renderer's current world pose.
        internal GameObject Attach(Rigidbody body,Transform source,Mesh mesh,Material[] materials,bool ownMesh,bool includeSourceScale=true)
        {
            if(body==null||source==null||mesh==null||materials==null)return null;if(ownMesh)owned.Add(mesh);
            var node=new GameObject(source.name);node.layer=source.gameObject.layer;node.transform.SetParent(body.transform,false);
            node.transform.localPosition=body.transform.InverseTransformPoint(source.position);node.transform.localRotation=Quaternion.Inverse(body.rotation)*source.rotation;node.transform.localScale=includeSourceScale?source.lossyScale:Vector3.one;
            node.AddComponent<MeshFilter>().sharedMesh=mesh;var renderer=node.AddComponent<MeshRenderer>();renderer.sharedMaterials=materials;
            renderer.shadowCastingMode=ShadowCastingMode.Off;renderer.receiveShadows=false;return node;
        }
        // The owner's eye starts inside the head: keep head art on the eye-excluded mirror layer
        // until the head has fallen HeadClearance metres away (the out-of-body view).
        internal void HideFromOwnerEye(Transform eye,Rigidbody headBody,GameObject art)
        {
            if(eye==null||art==null)return;ownerEye=eye;head=headBody;
            foreach(var child in art.GetComponentsInChildren<Transform>(true)){eyeHidden.Add(child.gameObject);eyeLayers.Add(child.gameObject.layer);child.gameObject.layer=R23PlayerAppearance.MirrorHeadLayer;}
        }
        internal void Launch(Vector3 velocity,Vector3 forward,Vector3 right,int seed)
        {
            if(float.IsNaN(velocity.x+velocity.y+velocity.z)||float.IsInfinity(velocity.x+velocity.y+velocity.z))velocity=Vector3.zero;
            velocity=Vector3.ClampMagnitude(velocity,MaxLaunchSpeed);
            Physics.SyncTransforms();
            foreach(var body in bodies){body.isKinematic=false;body.collisionDetectionMode=CollisionDetectionMode.ContinuousSpeculative;body.linearVelocity=velocity;}
            if(bodies.Count==0)return;
            // Every peer derives the same push from the actor: a forward crumple with a small per-player lean.
            float lean=((seed&255)/255f-.5f),turn=(((seed>>8)&255)/255f-.5f);
            var torso=bodies[0];torso.AddForce(forward*1.1f+Vector3.up*1.4f,ForceMode.Impulse);
            torso.AddTorque(right*1.2f+forward*(-lean*.8f)+Vector3.up*(turn*.4f),ForceMode.Impulse);
        }
        // Warp Speed: the killing blow throws the body. push is a velocity change (m/s) along the hit; the head and
        // limbs take a little more or less than the torso and the body tumbles about the hit's side axis, so it reads
        // as a violent fling, never a slump. Call right after Launch.
        internal void Fling(Vector3 push,int seed)
        {
            if(bodies.Count==0||float.IsNaN(push.x+push.y+push.z)||float.IsInfinity(push.x+push.y+push.z))return;
            push=Vector3.ClampMagnitude(push,MaxFling);float strength=push.magnitude;if(strength<.01f)return;
            Vector3 along=push/strength,side=Vector3.Cross(Vector3.up,along);if(side.sqrMagnitude<.0001f)side=Vector3.right;side.Normalize();
            for(int i=0;i<bodies.Count;i++)
            {
                var body=bodies[i];if(body==null||body.isKinematic)continue;
                // Deterministic per-limb spread from the actor seed: every peer flings the same way.
                float jitter=(((seed>>(i*3))&7)/7f-.5f);
                float share=i==0?1f:i==1?1.2f:.85f+.3f*jitter;
                body.AddForce(push*share+side*(jitter*.18f*strength),ForceMode.VelocityChange);
            }
            var torso=bodies[0];if(!torso.isKinematic)torso.AddTorque(side*Mathf.Min(14f,2f+strength*.45f)+Vector3.up*(((seed>>5)&15)/15f-.5f)*4f,ForceMode.VelocityChange);
        }
        void Update()
        {
            if(retired)return;float dt=Mathf.Min(Time.deltaTime,.25f);age+=dt;
            if(eyeHidden.Count>0&&(ownerEye==null||head==null||(head.worldCenterOfMass-ownerEye.position).sqrMagnitude>HeadClearance*HeadClearance||age>2.5f))
            {for(int i=0;i<eyeHidden.Count;i++)if(eyeHidden[i]!=null)eyeHidden[i].layer=eyeLayers[i];eyeHidden.Clear();eyeLayers.Clear();}
            foreach(var body in bodies)if(body!=null&&!body.isKinematic&&(body.position-transform.position).sqrMagnitude>MaxSpread*MaxSpread){Retire();return;}
            if(age>=Lifetime&&!sinking){sinking=true;foreach(var body in bodies)if(body!=null){body.collisionDetectionMode=CollisionDetectionMode.Discrete;body.isKinematic=true;body.interpolation=RigidbodyInterpolation.None;}}
            if(sinking){transform.position+=Vector3.down*(.9f*dt/Sink);if(age>=Lifetime+Sink)Retire();}
        }
        public void Retire()
        {
            if(retired)return;retired=true;live.Remove(this);
            foreach(var body in bodies)if(body!=null){body.collisionDetectionMode=CollisionDetectionMode.Discrete;body.isKinematic=true;}
            gameObject.SetActive(false);foreach(var mesh in owned)if(mesh!=null)Destroy(mesh);owned.Clear();
            if(contact!=null){Destroy(contact);contact=null;}ReleaseBuilderOutfitKit?.Invoke();ReleaseBuilderOutfitKit=null;Destroy(gameObject);
        }
        void OnDestroy(){if(!retired){retired=true;live.Remove(this);foreach(var mesh in owned)if(mesh!=null)Destroy(mesh);owned.Clear();if(contact!=null)Destroy(contact);ReleaseBuilderOutfitKit?.Invoke();}}
    }
}
#endif
