#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Appearance
{
    public sealed partial class R23PlayerAppearance
    {
        static readonly Matrix4x4 PackJacket=Matrix4x4.TRS(new Vector3(0,1.20f,0),Quaternion.identity,new Vector3(1,.55f,1));
        static readonly string[] PackBodyLabels =
        {
            "Jacket", "Belt", "AvatarHead", "LThigh", "LShin", "LBoot", "RThigh", "RShin", "RBoot"
        };
        static readonly Matrix4x4[] PackBodyRest =
        {
            PackJacket, PackTranslation(0,.91f,0), Matrix4x4.identity,
            PackLegFrame(-1,false), PackLegFrame(-1,true), PackTranslation(-.13f,.08f,.03f),
            PackLegFrame(1,false), PackLegFrame(1,true), PackTranslation(.13f,.08f,.03f)
        };
        static Matrix4x4 PackTranslation(float x,float y,float z) => Matrix4x4.Translate(new Vector3(x,y,z));
        static Matrix4x4 PackLegFrame(int side,bool shin)
        {
            var knee=new Vector3(side*.12f,.51f,.02f);
            var a=shin?knee:new Vector3(side*.105f,.91f,0);
            var b=shin?new Vector3(side*.13f,.12f,-.015f):knee;
            var along=(b-a).normalized;
            var across=Vector3.ProjectOnPlane(Vector3.right,along).normalized;
            float width=shin?.115f:.14f;
            return Matrix4x4.TRS((a+b)*.5f,Quaternion.LookRotation(Vector3.Cross(across,along),along),new Vector3(width,(b-a).magnitude,width));
        }

        static float Ease(float a,float b,float value) => Mathf.SmoothStep(0,1,Mathf.InverseLerp(a,b,value));

        // Measure the highest visible contour in three vertical slices through the
        // torso. This runs once per decoded kit, including outfits with no chest plate.
        static float WearerChestDepth(Kit kit)
        {
            const int samples=73;
            const float step=.005f;
            var top=new float[3,samples];
            float eye=Calibration.R23CalibrationState.TargetEye;
            float chest=eye-Mathf.Min(kit.Profile.eyeToShoulder,eye*.25f)-eye*.49f;
            foreach(var part in kit.Parts)
            {
                bool jacket=part.Label=="Jacket";
                if(!jacket&&part.Label!="ChestPlate")continue;
                var points=part.Mesh.vertices;
                var triangles=part.Mesh.triangles;
                bool follows=kit.Profile.chestplateFollowsJacket;
                float scale=jacket||follows?1:Mathf.Min(1,chest/.30f)*.55f/chest;
                float height=jacket?1.2f:follows?1.24f:1.244f;
                float depth=jacket?0:follows?.17f:.18f;
                for(int i=0;i<points.Length;i++)
                {
                    points[i].y=height+points[i].y*scale*(jacket?.55f:1);
                    points[i].z+=depth;
                }
                for(int i=0;i<triangles.Length;i+=3)
                {
                    Vector3 a=points[triangles[i]],b=points[triangles[i+1]],c=points[triangles[i+2]];
                    if(Mathf.Min(a.x,Mathf.Min(b.x,c.x))>.032f||Mathf.Max(a.x,Mathf.Max(b.x,c.x))<-.032f)continue;
                    b-=a;c-=a;
                    float area=b.x*c.z-b.z*c.x;
                    if(Mathf.Abs(area)<.00000001f)continue;
                    int start=Mathf.Max(0,Mathf.CeilToInt((a.z+Mathf.Min(0,Mathf.Min(b.z,c.z)))/step));
                    int end=Mathf.Min(samples-1,Mathf.FloorToInt((a.z+Mathf.Max(0,Mathf.Max(b.z,c.z)))/step));
                    for(int side=0;side<3;side++)
                    {
                        float x=(side-1)*.032f-a.x;
                        if(x<Mathf.Min(0,Mathf.Min(b.x,c.x))||x>Mathf.Max(0,Mathf.Max(b.x,c.x)))continue;
                        for(int z=start;z<=end;z++)
                        {
                            float d=z*step-a.z;
                            float u=(x*c.z-d*c.x)/area,v=(b.x*d-b.z*x)/area;
                            if(u>=-.00001f&&v>=-.00001f&&u+v<=1.00001f)
                                top[side,z]=Mathf.Max(top[side,z],a.y+u*b.y+v*c.y);
                        }
                    }
                }
            }

            float authored=kit.Profile.bodyRear,selected=authored,best=float.PositiveInfinity;
            var costs=new float[samples];
            for(int z=0;z<samples;z++)
            {
                // Prefer the front of the upper torso, with a margin around both
                // eye rays and a small bias towards the authored body placement.
                float cost=3*Mathf.Abs(z*step-(authored+.055f))+8*Mathf.Max(0,authored+.015f-z*step);
                for(int side=0;side<3;side++)
                {
                    float y=top[side,z];
                    cost+=y==0?3:Mathf.Abs(y-1.415f)+4*Mathf.Max(0,y-1.495f)+2*Mathf.Max(0,1.24f-y);
                }
                costs[z]=cost;
            }
            for(int z=1;z<samples-1;z++)
            {
                float cost=costs[z]+.22f*(costs[z-1]+costs[z+1]);
                if(cost>=best)continue;
                best=cost;selected=z*step;
            }
            return best<8?selected:authored;
        }

        static BoneWeight Weight(int jointA,float a,int jointB,float b,int jointC=0,float c=0,int jointD=0,float d=0)
        {
            // Unity's classic bone weights must be ordered from largest to smallest.
            Swap(ref jointA,ref a,ref jointB,ref b);
            Swap(ref jointC,ref c,ref jointD,ref d);
            Swap(ref jointA,ref a,ref jointC,ref c);
            Swap(ref jointB,ref b,ref jointD,ref d);
            Swap(ref jointB,ref b,ref jointC,ref c);
            return new BoneWeight{boneIndex0=jointA,boneIndex1=jointB,boneIndex2=jointC,boneIndex3=jointD,
                weight0=a,weight1=b,weight2=c,weight3=d};
        }
        static void Swap(ref int a,ref float av,ref int b,ref float bv)
        {
            if(av>=bv)return;
            (a,b)=(b,a);
            (av,bv)=(bv,av);
        }

        static BoneWeight PackBodyWeight(Vector3 p,int section)
        {
            if(section==2 || p.y>=1.495f)
            {
                // Graceful anatomical neck bend (collar 1.495m -> upper neck 1.565m) that keeps
                // lateral shoulder armor and rear collars on the torso, guarantees bit-identical
                // weights across the shared y=1.555 Jacket/AvatarHead seam, and locks forward-
                // projecting faces/beaks (e.g. plaguedr) cleanly onto the head bone with no cut.
                float neckY=Ease(1.495f,1.565f,p.y);
                float lateral=1f-Ease(.095f,.145f,Mathf.Abs(p.x));
                float rear=1f-Ease(.095f,.145f,Mathf.Max(0f,-p.z));
                float mask=Mathf.Max(lateral*rear,Ease(1.555f,1.585f,p.y));
                float head=neckY*mask;
                if(section==2)
                {
                    // Any AvatarHead geometry protruding forward past the collar seam (z > 0.088)
                    // or hanging forward below the collar seam (beak tip/chin) moves rigidly with the head.
                    float frontBeak=Ease(.088f,.115f,p.z);
                    float lowFront=Ease(.020f,.055f,p.z)*(1f-Ease(1.535f,1.550f,p.y));
                    head=Mathf.Max(head,Mathf.Max(frontBeak,lowFront));
                }
                return Weight(2,head,0,1-head);
            }
            if(p.y>.91f)
            {
                float jacket=Ease(.91f,1.07f,p.y);
                return Weight(0,jacket,1,1-jacket);
            }
            float right=Ease(-.073f,.073f,p.x),left=1-right;
            if(p.y>.67f)
            {
                float belt=Ease(.67f,.91f,p.y);
                return Weight(1,belt,3,(1-belt)*left,6,(1-belt)*right);
            }
            if(p.y>.30f)
            {
                float thigh=Ease(.41f,.61f,p.y);
                return Weight(3,thigh*left,6,thigh*right,4,(1-thigh)*left,7,(1-thigh)*right);
            }
            float shin=Ease(.075f,.20f,p.y);
            return Weight(4,shin*left,7,shin*right,5,(1-shin)*left,8,(1-shin)*right);
        }

        sealed partial class Kit
        {
            readonly Mesh[] weightedBody=new Mesh[PackBodyLabels.Length];
            public Mesh PackBody(Mesh source,int section)
            {
                if(weightedBody[section]!=null)return weightedBody[section];
                var sourceFrame=PackBodyRest[section];
                var normalFrame=sourceFrame.inverse.transpose;
                var mesh=Instantiate(source);
                mesh.name=source.name+" tracked";
                var points=mesh.vertices;
                var normals=mesh.normals;
                bool hasNormals=normals!=null&&normals.Length==points.Length;
                var weights=new BoneWeight[points.Length];
                for(int i=0;i<points.Length;i++)
                {
                    var worldPoint=sourceFrame.MultiplyPoint3x4(points[i]);
                    points[i]=worldPoint;
                    if(hasNormals)normals[i]=normalFrame.MultiplyVector(normals[i]).normalized;
                    weights[i]=PackBodyWeight(worldPoint,section);
                }
                var bindPoses=new Matrix4x4[PackBodyRest.Length];
                for(int i=0;i<bindPoses.Length;i++)bindPoses[i]=PackBodyRest[i].inverse;
                mesh.vertices=points;
                if(hasNormals)mesh.normals=normals;
                mesh.RecalculateBounds();
                mesh.RecalculateTangents();
                mesh.bindposes=bindPoses;
                mesh.boneWeights=weights;
                Own(mesh);
                return weightedBody[section]=mesh;
            }
        }

        void CreateTrackedBody()
        {
            var bones=new Transform[PackBodyLabels.Length];
            for(int i=0;i<bones.Length;i++)bones[i]=current.Parts[PackBodyLabels[i]];
            var boundsRoot=bones[1]; // Belt tracks world avatar position at uniform scale (1,1,1).
            bool local=!RemoteMode&&!PreviewMode;
            for(int i=0;i<bones.Length;i++)
            {
                var part=bones[i];
                var mesh=current.Kit.PackBody(part.GetComponent<MeshFilter>().sharedMesh,i);
                if(local&&i==0&&TrySplitAboveShoulderMesh(mesh,false,out var below,out var above))
                {
                    localSplitMeshes.Add(below);
                    localSplitMeshes.Add(above);
                    CreatePackSkin(part,below,bones,boundsRoot);
                    var highSkin=CreatePackSkin(part,above,bones,boundsRoot);
                    highSkin.gameObject.name="Tracked Jacket above shoulder";
                    highSkin.gameObject.layer=MirrorHeadLayer;
                    continue;
                }
                CreatePackSkin(part,mesh,bones,boundsRoot);
            }
        }

        static SkinnedMeshRenderer CreatePackSkin(Transform part,Mesh mesh,Transform[] bones,Transform boundsRoot=null)
        {
            var original=part.GetComponent<MeshRenderer>();
            var node=new GameObject("Tracked "+part.name){layer=part.gameObject.layer};
            node.transform.SetParent(part,false);
            var skin=node.AddComponent<SkinnedMeshRenderer>();
            skin.sharedMesh=mesh;
            skin.bones=bones;
            skin.rootBone=boundsRoot!=null?boundsRoot:part;
            skin.quality=SkinQuality.Bone4;
            skin.localBounds=new Bounds(Vector3.zero,new Vector3(4f,4f,4f));
            skin.sharedMaterial=original.sharedMaterial;
            skin.shadowCastingMode=original.shadowCastingMode;
            original.enabled=false;
            return skin;
        }

        float packWalkPhase,packWalkBlend;
        Vector3 packWalkVelocity;
        const float PackStanceFraction=.62f;

        void AdvancePackWalk(float speed,Vector3 velocity,float seconds)
        {
            if(!tracked||paused||AirbornePose||VehicleSeated||ScooterSeated||proneBlend>.001f)
            {
                packWalkPhase=packWalkBlend=0;
                packWalkVelocity=Vector3.zero;
                return;
            }

            seconds=Mathf.Min(seconds,.067f);
            // Keep footfall spacing within the reach of the imported legs at high game speeds.
            float travelSpeed=speed>.12f?Mathf.Min(speed,3.5f):0;
            packWalkVelocity=Vector3.MoveTowards(packWalkVelocity,velocity.normalized*travelSpeed,seconds*12);
            packWalkBlend=Mathf.MoveTowards(packWalkBlend,Mathf.InverseLerp(.05f,.65f,travelSpeed),seconds*5);
            if(packWalkBlend<=0){packWalkPhase=0;return;}
            packWalkPhase=Mathf.Repeat(packWalkPhase+PackWalkCadence(packWalkVelocity.magnitude)*seconds,1);
        }

        static float PackWalkCadence(float speed) => Mathf.Clamp(.84f+.38f*speed,.84f,2.15f);

        void PackWalkFoot(int hand,BodyFrame frame,float blend,ref Vector3 foot,out float lift,out float pitch)
        {
            float cycle=Mathf.Repeat(packWalkPhase+hand*.5f,1);
            float speed=packWalkVelocity.magnitude;
            float halfStanceTime=PackStanceFraction/(2*PackWalkCadence(speed));
            // Shorten lateral travel to keep the feet on their own sides during a strafe.
            float side=Mathf.Clamp(Vector3.Dot(packWalkVelocity,frame.Right)*halfStanceTime,-.11f,.11f);
            float forward=Mathf.Clamp(Vector3.Dot(packWalkVelocity,frame.Front)*halfStanceTime,-.37f,.37f);
            float travel=1-2*cycle/PackStanceFraction;
            lift=pitch=0;
            if(cycle>PackStanceFraction)
            {
                float swing=(cycle-PackStanceFraction)/(1-PackStanceFraction);
                // Match the ground sweep's velocity at liftoff and touchdown.
                travel=Mathf.SmoothStep(-1,1,swing)+2*(1-PackStanceFraction)/PackStanceFraction*swing*(1-swing)*(2*swing-1);
                float arch=Mathf.Sin(Mathf.PI*swing);
                lift=arch*arch*Mathf.Lerp(.045f,.115f,speed/2.5f)*blend;
                pitch=Mathf.Sin(2*Mathf.PI*swing)*10*blend;
            }
            foot+=(frame.Front*forward+frame.Right*side)*(travel*blend);
        }

        static Vector3 PackWalkingKnee(Vector3 hip,Vector3 foot,BodyFrame frame)
        {
            Vector3 span=foot-hip;
            float length=span.magnitude;
            var forward=Vector3.ProjectOnPlane(frame.Front,span).normalized;
            // Keep an approximately fixed leg length and let knee flex recover
            // the lifted foot. Crouching blends back to the planted stance solve.
            float halfLeg=Mathf.Max(.28f,(frame.Height*.49f-.07f)*.502f);
            float bend=Mathf.Sqrt(Mathf.Max(.0004f,halfLeg*halfLeg-length*length*.25f));
            return (hip+foot)*.5f+forward*bend;
        }

        static float PackGroundKneeForward(float eyeHeight,float hipToFootDistance)
        {
            // The authored standing leg has only a small knee bend. Blend into
            // the crouch solve as the eye drops toward the planted feet.
            const float standingEye=Calibration.R23CalibrationState.TargetEye;
            float crouchBend=Climbing.R23GrabCrouchLimit.KneeForward(standingEye,hipToFootDistance);
            float crouch=Ease(.06f,.44f,standingEye-eyeHeight);
            return Mathf.Lerp(.025f,crouchBend,crouch);
        }

        void KeepPackBodyBelowEye(ref BodyFrame frame)
        {
            // Use the same center and scale as the jacket pose. Measuring from
            // the shoulder instead would count a whole extra torso when upright.
            float centerY=frame.Hip.y+frame.Up.y*frame.Chest*.5f;
            float upY=frame.Up.y*frame.Chest;
            float frontY=frame.Front.y;
            float top=centerY+Mathf.Max(upY*joints.JacketMin.y,upY*joints.JacketMax.y)
                +Mathf.Max(frontY*joints.JacketMin.z,frontY*joints.JacketMax.z);
            float drop=Mathf.Max(0,top-(frame.Eye.y-.085f));
            frame.Shoulder-=Vector3.up*drop;
            frame.Hip-=Vector3.up*drop;
        }
    }
}
#endif
