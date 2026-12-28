#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
namespace Ashfall.Integration.Playable.Appearance
{
    public sealed partial class R23PlayerAppearance
    {
        // DEATH-RAGDOLL (r23): copy the avatar as it stands this frame into a falling corpse.
        // The avatar itself is untouched, so the ghost, revive and respawn paths keep their state.
        // Gloves are the caller's art roots (local HandsWeapons gloves or the remote replica's).
        // ownerEye: the dying player's own camera, or null for remote viewers.
        public R26DeathRagdoll SpawnDeathRagdoll(Transform leftGlove,Transform rightGlove,Transform ownerEye,Vector3 velocity,int seed)
        {
            if(current==null||current.Root==null||!current.Root.activeInHierarchy||PreviewMode||joints==null||jointJacket==null||jointHead==null)return null;
            FinishArms();
            var kitMaterials=new Dictionary<Mesh,Material>();
            foreach(var part in current.Kit.Parts)if(part.Mesh!=null&&part.Material!=null&&!kitMaterials.ContainsKey(part.Mesh))kitMaterials.Add(part.Mesh,part.Material);
            Quaternion frame=jointJacket.rotation;Vector3 up=frame*Vector3.up,front=frame*Vector3.forward,side=frame*Vector3.right;
            Vector3 hip=current.Parts["Belt"].position,shoulders=(armShoulder[0]+armShoulder[1])*.5f;
            if(armShoulder[0]==Vector3.zero||armShoulder[1]==Vector3.zero)shoulders=hip+up*Mathf.Max(.16f,jointJacket.localScale.y);
            float torsoLength=Mathf.Clamp(Vector3.Dot(shoulders-hip,up),.2f,.75f);
            var corpse=R26DeathRagdoll.Begin("R26 death ragdoll / "+current.Profile.id,hip);
            var torso=corpse.Body("torso",hip+up*(torsoLength*.5f),frame,new Vector3(.36f,torsoLength+.1f,.24f),12);
            foreach(string label in new[]{"Jacket","ChestPlate","Belt"})CopyPart(corpse,torso,current.Parts[label],kitMaterials);
            Vector3 neck=jointHead.TransformPoint(joints.NeckBase);
            var head=corpse.Body("head",jointHead.TransformPoint(joints.NeckBase+new Vector3(0,.17f,0)),jointHead.rotation,new Vector3(.22f,.26f,.24f),3);
            corpse.Joint(torso,head,neck,jointHead.up,.55f);
            if(packBack!=null)CopyPart(corpse,torso,packBack,kitMaterials);
            if(leftPackWing!=null)CopyPart(corpse,torso,leftPackWing,kitMaterials);
            if(rightPackWing!=null)CopyPart(corpse,torso,rightPackWing,kitMaterials);
            var headArt=new List<GameObject>();CopyPart(corpse,head,jointHead,kitMaterials,headArt);
            foreach(var art in headArt)art.layer=0; // Local head art is on the eye-excluded mirror layer.
            if(ownerEye!=null)foreach(var art in headArt)corpse.HideFromOwnerEye(ownerEye,head,art);
            for(int i=0;i<2;i++)
            {
                string prefix=i==0?"L":"R";
                Vector3 from=armShoulder[i],to=armWrist[i];
                if(from==Vector3.zero||to==Vector3.zero||(to-from).sqrMagnitude<.0001f){from=shoulders+side*(i==0?-.2f:.2f);to=from-up*.55f;}
                Vector3 along=(to-from).normalized;
                var arm=corpse.Body(prefix+" arm",(from+to)*.5f,Quaternion.FromToRotation(Vector3.up,along),new Vector3(.11f,Mathf.Max(.12f,(to-from).magnitude*.92f),.11f),3);
                corpse.Joint(torso,arm,from,along,1.15f);
                if(trackedSleeves[i*2]!=null)
                {
                    for(int segment=0;segment<2;segment++)
                    {
                        var skin=trackedSleeves[i*2+segment];var baked=new Mesh();skin.BakeMesh(baked);
                        corpse.Attach(arm,skin.transform,baked,new[]{current.Materials[0]},true,includeSourceScale:false);
                    }
                    if(packWristNodes[i]!=null&&packWristMeshes[i]!=null&&current.GloveMaterial!=null)
                    {
                        var cuff=Instantiate(packWristMeshes[i]);cuff.name="R26 corpse wrist";
                        corpse.Attach(arm,packWristNodes[i].transform,cuff,new[]{current.GloveMaterial},true);
                    }
                }
                else {CopyPart(corpse,arm,jointUpper[i],kitMaterials);CopyPart(corpse,arm,jointForearm[i],kitMaterials);}
                if(armNodes[i]!=null&&armMeshes[i]!=null)
                {
                    // The joint band's own material (ARMS2), never a ghost override on the live renderer.
                    Material sleeve=armBandMaterial;var upperFilter=jointUpper[i].GetComponentInChildren<MeshFilter>(true);
                    if(sleeve==null&&(upperFilter==null||!kitMaterials.TryGetValue(upperFilter.sharedMesh,out sleeve)))sleeve=armNodes[i].GetComponent<MeshRenderer>().sharedMaterials[0];
                    var tube=Instantiate(armMeshes[i]);tube.name="R26 corpse sleeve";corpse.Attach(arm,armNodes[i].transform,tube,new[]{sleeve,current.GloveMaterial},true);
                }
                var glove=i==0?leftGlove:rightGlove;
                if(glove!=null&&current.GloveMaterial!=null)foreach(var renderer in glove.GetComponentsInChildren<MeshRenderer>(false))
                {
                    if(renderer.sharedMaterial!=CurrentGloveMaterial||!renderer.enabled)continue;var filter=renderer.GetComponent<MeshFilter>();if(filter==null||filter.sharedMesh==null)continue;
                    // Articulated gloves are CPU-posed shared meshes: keep this frame's finger pose.
                    var pose=Instantiate(filter.sharedMesh);pose.name="R26 corpse glove";var copy=corpse.Attach(arm,renderer.transform,pose,new[]{current.GloveMaterial},true);if(copy!=null)copy.layer=0;
                }
                foreach(bool shin in new[]{false,true})
                {
                    var part=current.Parts[prefix+(shin?"Shin":"Thigh")];float length=Mathf.Max(.1f,part.localScale.y);Vector3 axis=part.up;
                    var body=corpse.Body(prefix+(shin?" shin":" thigh"),part.position,part.rotation,new Vector3(shin?.12f:.14f,length*.9f,shin?.12f:.14f),shin?3:4);
                    CopyPart(corpse,body,part,kitMaterials);if(shin)CopyPart(corpse,body,current.Parts[prefix+"Boot"],kitMaterials);
                    corpse.Joint(shin?corpse.BodyAt(corpse.BodyCount-2):torso,body,part.position-axis*(length*.5f),axis,shin?.75f:.9f);
                }
            }
            Vector3 forward=Vector3.ProjectOnPlane(front,Vector3.up);if(forward.sqrMagnitude<.0001f)forward=Vector3.ProjectOnPlane(-up,Vector3.up);forward.Normalize();
            TintBuilderRagdoll(corpse,head.transform);
            corpse.Launch(velocity,forward,Vector3.Cross(Vector3.up,forward),seed);
            return corpse;
        }
        static void CopyPart(R26DeathRagdoll corpse,Rigidbody body,Transform part,Dictionary<Mesh,Material> kitMaterials,List<GameObject> copies=null)
        {
            if(part==null)return;
            foreach(var renderer in part.GetComponentsInChildren<MeshRenderer>(true))
            {
                var filter=renderer.GetComponent<MeshFilter>();if(filter==null||filter.sharedMesh==null)continue;Material material;
                // Kit materials, never a ghost override that may already sit on the live renderer.
                var materials=kitMaterials.TryGetValue(filter.sharedMesh,out material)?new[]{material}:renderer.sharedMaterials;
                var skin=WornRenderer(filter) as SkinnedMeshRenderer;
                var mesh=filter.sharedMesh;
                if(skin!=null){mesh=new Mesh();skin.BakeMesh(mesh);}
                var copy=corpse.Attach(body,renderer.transform,mesh,materials,skin!=null,includeSourceScale:skin==null);
                if(copy!=null){copy.layer=0;if(copies!=null)copies.Add(copy);}
            }
        }
    }
}
#endif
