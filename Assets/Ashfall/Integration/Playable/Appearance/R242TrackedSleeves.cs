#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Appearance
{
    public sealed partial class R23PlayerAppearance
    {
        // The pack supplies a continuous coat in one A-pose. Give the two source sleeve
        // sections identical weights on their cut ring so they bend together at the elbow.
        // The forearm carries roll as one piece. The glove cuff handles wrist flex.
        static readonly Vector3 PackShoulder=new Vector3(.185f,1.48f,-.035f);
        static readonly Vector3 PackElbow=new Vector3(.408f,1.245f,-.045f);
        static readonly Vector3 PackWrist=new Vector3(.565f,1.085f,-.015f);
        readonly SkinnedMeshRenderer[] trackedSleeves=new SkinnedMeshRenderer[4];
        static readonly float PackUpperLength=Vector3.Distance(PackShoulder,PackElbow);
        static readonly float PackForeLength=Vector3.Distance(PackElbow,PackWrist);
        readonly Transform[] packElbowBones=new Transform[2];
        readonly Transform[] packArmWings=new Transform[2];
        readonly Quaternion[] upperSleeveRotation=new Quaternion[2];
        readonly GameObject[] packWristNodes=new GameObject[2];
        readonly Mesh[] packWristMeshes=new Mesh[2];
        readonly MeshRenderer[] packWristRenderers=new MeshRenderer[2];
        readonly PackWristBridge[] packWristBridges={new PackWristBridge(),new PackWristBridge()};

        static Vector3 Side(Vector3 point,int hand){if(hand==0)point.x=-point.x;return point;}
        static Matrix4x4 SleeveFrame(Vector3 a,Vector3 b,float diameter)
        {
            var delta=b-a;
            return Matrix4x4.TRS((a+b)*.5f,Quaternion.FromToRotation(Vector3.up,delta),new Vector3(diameter,delta.magnitude,diameter));
        }

        sealed partial class Kit
        {
            readonly Mesh[] weightedSleeves=new Mesh[4];
            public readonly float[] PackCuffRadius=new float[2];
            public Mesh Sleeve(Mesh source,int hand,bool fore)
            {
                int slot=hand*2+(fore?1:0);
                if(weightedSleeves[slot]!=null)return weightedSleeves[slot];
                var shoulder=Side(PackShoulder,hand);var elbow=Side(PackElbow,hand);var wrist=Side(PackWrist,hand);
                var upperFrame=SleeveFrame(shoulder,elbow,UpperSleeveDiameter);
                var foreFrame=SleeveFrame(elbow,wrist,ForeSleeveDiameter);
                var upperRestRot=Quaternion.FromToRotation(Vector3.up,elbow-shoulder);
                var foreRestRot=Quaternion.FromToRotation(Vector3.up,wrist-elbow);
                var elbowRestFrame=Matrix4x4.TRS(elbow,Quaternion.Slerp(upperRestRot,foreRestRot,.5f),Vector3.one);
                var sourceFrame=fore?foreFrame:upperFrame;
                var normalFrame=sourceFrame.inverse.transpose;
                var mesh=UnityEngine.Object.Instantiate(source);mesh.name=source.name+" tracked";
                var vertices=mesh.vertices;var normals=mesh.normals;bool hasNormals=normals!=null&&normals.Length==vertices.Length;
                var weights=new BoneWeight[vertices.Length];
                var along=(wrist-shoulder).normalized;
                var upperDir=(elbow-shoulder).normalized;float upperLen=(elbow-shoulder).magnitude;
                Vector3 cuffCenter=Vector3.zero;
                if(fore)
                    cuffCenter=MeasurePackCuff(vertices,out PackCuffRadius[hand]);
                for(int i=0;i<vertices.Length;i++)
                {
                    // The cut is at y=0.5 in the source forearm frame. It can
                    // be off-axis even for an otherwise correctly fitted sleeve.
                    Vector3 local=vertices[i];
                    local-=cuffCenter*Ease(.05f,.5f,local.y);
                    Vector3 p=sourceFrame.MultiplyPoint3x4(local);
                    vertices[i]=p;
                    if(hasNormals)normals[i]=normalFrame.MultiplyVector(normals[i]).normalized;
                    float lateral=Mathf.Abs(p.x);
                    // Steep armpit plane (0.18 slope) matches retarget.py and never pins the
                    // underside of the upper sleeve or elbow to the torso when arms rise overhead.
                    float armpitCut=lateral+.18f*p.y-(.185f+.18f*1.43f);
                    float capCut=lateral-.55f*p.y-(.185f-.55f*1.43f);
                    float cut=Mathf.Min(armpitCut,capCut);
                    float alongUpper=Vector3.Dot(p-shoulder,upperDir);
                    float move=fore?1f:Mathf.SmoothStep(0,1,Mathf.Clamp01(cut/.05f));
                    if(!fore&&alongUpper>upperLen*.48f)
                        move=Mathf.Max(move,Ease(upperLen*.48f,upperLen*.66f,alongUpper));
                    // 3-bone elbow weighting: upper + elbow-bisector + forearm, identical across the elbow cut ring.
                    float sElbow=Vector3.Dot(p-elbow,along);
                    float elbowBand=Mathf.Clamp01(Mathf.Abs(sElbow)/.058f);
                    float wElbow=(1f-elbowBand*elbowBand*(3f-2f*elbowBand))*.68f;
                    float foreFrac=Ease(-.058f,.058f,sElbow);
                    float wUpper=(1f-wElbow)*(1f-foreFrac);
                    float wFore=(1f-wElbow)*foreFrac;
                    weights[i]=Weight(0,1f-move,1,move*wUpper,2,move*wElbow,3,move*wFore);
                }
                mesh.vertices=vertices;if(hasNormals)mesh.normals=normals;mesh.RecalculateBounds();mesh.RecalculateTangents();
                mesh.bindposes=new[]{PackJacket.inverse,upperFrame.inverse,elbowRestFrame.inverse,foreFrame.inverse};
                mesh.boneWeights=weights;Own(mesh);weightedSleeves[slot]=mesh;return mesh;
            }
        }

        static Vector3 MeasurePackCuff(Vector3[] vertices,out float radius)
        {
            Vector3 min=Vector3.one*float.PositiveInfinity,max=Vector3.one*float.NegativeInfinity;
            foreach(var point in vertices)
            {
                if(point.y<.498f||point.x*point.x+point.z*point.z>1f)continue;
                min=Vector3.Min(min,point);
                max=Vector3.Max(max,point);
            }
            var size=max-min;
            if(size.x<.1f||size.z<.1f)
            {
                radius=.022f;
                return Vector3.zero;
            }
            radius=Mathf.Clamp(Mathf.Min(size.x,size.z)*ForeSleeveDiameter*.5f-.003f,.010f,.030f);
            var center=(min+max)*.5f;
            center.y=0;
            return Vector3.ClampMagnitude(center,.35f);
        }

        void CreateTrackedSleeves()
        {
            var boundsRoot=current.Parts.TryGetValue("Belt",out var belt)?belt:jointJacket;
            for(int hand=0;hand<2;hand++)
            {
                string prefix=hand==0?"L":"R";
                current.Parts.TryGetValue(prefix+"ArmWing",out packArmWings[hand]);
                var elbowNode=new GameObject(prefix+" tracked elbow").transform;
                elbowNode.SetParent(current.Root.transform,false);
                packElbowBones[hand]=elbowNode;
                var bones=new[]{jointJacket,jointUpper[hand],elbowNode,jointForearm[hand]};
                for(int segment=0;segment<2;segment++)
                {
                    var part=segment==0?jointUpper[hand]:jointForearm[hand];
                    var mesh=current.Kit.Sleeve(part.GetComponent<MeshFilter>().sharedMesh,hand,segment==1);
                    trackedSleeves[hand*2+segment]=CreatePackSkin(part,mesh,bones,boundsRoot);
                }

                // Bendable wrist bridge connecting the forearm cuff cleanly into the articulated glove.
                var bridgeNode=new GameObject(prefix+" pack wrist bridge");
                bridgeNode.transform.SetParent(current.Root.transform,false);
                packWristNodes[hand]=bridgeNode;
                var bridgeMesh=new Mesh{name="R245 bendable wrist bridge"};
                bridgeMesh.MarkDynamic();
                var bridge=packWristBridges[hand];
                bridgeMesh.vertices=bridge.Vertices;
                bridgeMesh.normals=bridge.Normals;
                bridgeMesh.tangents=bridge.Tangents;
                bridgeMesh.uv=bridge.Uv;
                bridgeMesh.triangles=PackWristBridge.Indices;
                packWristMeshes[hand]=bridgeMesh;
                bridgeNode.AddComponent<MeshFilter>().sharedMesh=bridgeMesh;
                var renderer=bridgeNode.AddComponent<MeshRenderer>();
                renderer.sharedMaterial=CurrentGloveMaterial;
                renderer.shadowCastingMode=ShadowCastingMode.Off;
                packWristRenderers[hand]=renderer;
            }
        }

        void DisposeTrackedSleeves()
        {
            System.Array.Clear(trackedSleeves,0,trackedSleeves.Length);
            for(int i=0;i<2;i++)
            {
                if(packElbowBones[i]!=null)Destroy(packElbowBones[i].gameObject);
                if(packWristNodes[i]!=null)Destroy(packWristNodes[i]);
                if(packWristMeshes[i]!=null)Destroy(packWristMeshes[i]);
                packElbowBones[i]=null;
                packArmWings[i]=null;
                packWristNodes[i]=null;packWristMeshes[i]=null;packWristRenderers[i]=null;
            }
        }

        static Renderer WornRenderer(MeshFilter filter)
        {
            var skin=filter.GetComponentInChildren<SkinnedMeshRenderer>(true);
            return skin!=null?(Renderer)skin:filter.GetComponent<MeshRenderer>();
        }

        void PoseTrackedSleeves(int hand,Vector3 shoulder,Vector3 elbow,Vector3 wrist,Vector3 handAxis,Vector3 handRight,float handScale,Quaternion body)
        {
            var a=Side(PackShoulder,hand);var b=Side(PackElbow,hand);var c=Side(PackWrist,hand);
            armShoulder[hand]=shoulder;armWrist[hand]=wrist;
            Vector3 restUpper=b-a,restFore=c-b;
            Quaternion upperRest=Quaternion.FromToRotation(Vector3.up,restUpper);
            Quaternion foreRest=Quaternion.FromToRotation(Vector3.up,restFore);

            // 1. Upper arm bone (smooth carried roll, zero 180-degree flip overhead).
            Vector3 localUpper=Quaternion.Inverse(body)*(elbow-shoulder);
            if(localUpper.sqrMagnitude<.000001f)localUpper=restUpper.normalized*.001f;
            upperSleeveRotation[hand]=R26AvatarJointMath.SleeveRotation(restUpper,localUpper,upperRest,upperSleeveRotation[hand]);
            Quaternion upperWorldRot=body*upperSleeveRotation[hand];
            jointUpper[hand].SetPositionAndRotation((shoulder+elbow)*.5f,upperWorldRot);
            jointUpper[hand].localScale=new Vector3(UpperSleeveDiameter,localUpper.magnitude,UpperSleeveDiameter);
            // Follow the upper arm in a rigid shoulder frame so the entire membrane
            // stays together when the forearm and torso move independently.
            if(packArmWings[hand]!=null)
                packArmWings[hand].SetPositionAndRotation(shoulder,upperWorldRot*Quaternion.Inverse(upperRest));

            // Carry the upper arm frame through the elbow, then add forearm roll.
            Vector3 uDir=(elbow-shoulder).normalized;
            Vector3 foreDelta=wrist-elbow;float foreLen=Mathf.Max(.001f,foreDelta.magnitude);
            Vector3 fDir=foreDelta.sqrMagnitude>.000001f?foreDelta.normalized:upperWorldRot*Vector3.up;
            Quaternion restAlignment=Quaternion.Inverse(upperRest)*Quaternion.Inverse(Quaternion.FromToRotation(restUpper.normalized,restFore.normalized))*foreRest;
            Quaternion foreWorldRot=Quaternion.FromToRotation(uDir,fDir)*upperWorldRot*restAlignment;
            Vector3 safeHandAxis=handAxis.sqrMagnitude>.0001f?handAxis.normalized:fDir;
            // Remove the hand's flex before reading its roll. Apply the roll
            // about the forearm axis, with a continuous angle at a flipped hand.
            Vector3 restWide=Vector3.ProjectOnPlane(Vector3.forward,restFore.normalized).normalized;
            Vector3 sleeveWide=foreWorldRot*(Quaternion.Inverse(foreRest)*restWide);
            Vector3 handWide=Quaternion.FromToRotation(safeHandAxis,fDir)*handRight;
            float roll=Mathf.Asin(Mathf.Clamp(Vector3.Dot(Vector3.Cross(sleeveWide,handWide),fDir),-1f,1f));
            float rollConfidence=Ease(-1f,-.8f,Vector3.Dot(safeHandAxis,fDir));
            foreWorldRot=Quaternion.AngleAxis(roll*Mathf.Rad2Deg*.65f*rollConfidence,fDir)*foreWorldRot;
            jointForearm[hand].SetPositionAndRotation((elbow+wrist)*.5f,foreWorldRot);
            jointForearm[hand].localScale=new Vector3(ForeSleeveDiameter,foreLen,ForeSleeveDiameter);

            // 3. Volume-preserving elbow helper bone at the slerp-0.5 bisector.
            if(packElbowBones[hand]!=null)
            {
                float bendAngle=Vector3.Angle(uDir,fDir);
                Quaternion elbowRot=Quaternion.Slerp(upperWorldRot,foreWorldRot,.5f);
                Vector3 elbowPos=elbow;
                float elbowScale=1f;
                if(bendAngle>4f)
                {
                    float halfRad=Mathf.Min(bendAngle,135f)*.5f*Mathf.Deg2Rad;
                    Vector3 outward=uDir-fDir;
                    if(outward.sqrMagnitude>.0001f)
                        elbowPos+=outward.normalized*(.015f*Mathf.Sin(halfRad));
                    elbowScale=Mathf.Lerp(1f,1.16f,Mathf.Clamp01(bendAngle/115f));
                }
                packElbowBones[hand].SetPositionAndRotation(elbowPos,elbowRot);
                packElbowBones[hand].localScale=Vector3.one*elbowScale;
            }

            // The only wrist bend sits between the straight sleeve and the glove.
            if(packWristNodes[hand]!=null&&packWristMeshes[hand]!=null)
            {
                Vector3 safeHandRight=handRight.sqrMagnitude>.0001f?handRight.normalized:Vector3.Cross(safeHandAxis,Vector3.up);
                wristWanted[hand]=new WristBend{Fore=fDir,Length=foreLen,HandAxis=safeHandAxis,HandRight=safeHandRight,Scale=handScale,Radius=current.Kit.PackCuffRadius[hand]};
                if(!RemoteMode||!wristBent[hand].Made||InView(packWristRenderers[hand],wrist))BendWrist(hand);
                packWristNodes[hand].transform.SetPositionAndRotation(wrist,Quaternion.identity);
                if(packWristRenderers[hand]!=null&&CurrentGloveMaterial!=null&&packWristRenderers[hand].sharedMaterial!=CurrentGloveMaterial)
                    packWristRenderers[hand].sharedMaterial=CurrentGloveMaterial;
            }
        }

        // Smooth bendable wrist cuff mesh (glove material) bridging the forearm sleeve cuff
        // cleanly into the oval back of the articulated VR glove, matching R26AvatarArmSurface.
        sealed class PackWristBridge
        {
            const int Sides=12,Stride=Sides+1,BendRings=9,Rings=BendRings+2;
            const int VertexCount=Rings*Stride+2;
            static readonly float[] cos=new float[Stride],sin=new float[Stride];
            internal static readonly int[] Indices;
            internal readonly Vector3[] Vertices=new Vector3[VertexCount],Normals=new Vector3[VertexCount];
            internal readonly Vector4[] Tangents=new Vector4[VertexCount];
            internal readonly Vector2[] Uv=new Vector2[VertexCount];

            static PackWristBridge()
            {
                for(int j=0;j<Sides;j++){float a=j*Mathf.PI*2/Sides;cos[j]=Mathf.Cos(a);sin[j]=Mathf.Sin(a);}
                cos[Sides]=1;
                var idx=new int[(Rings-1)*Sides*6+Sides*6];int n=0;
                for(int r=0;r<Rings-1;r++)for(int j=0;j<Sides;j++)
                {
                    int a=r*Stride+j,b=a+Stride;
                    idx[n++]=a;idx[n++]=a+1;idx[n++]=b;
                    idx[n++]=a+1;idx[n++]=b+1;idx[n++]=b;
                }
                for(int j=0;j<Sides;j++)
                {
                    idx[n++]=VertexCount-2;idx[n++]=j+1;idx[n++]=j;
                    int end=(Rings-1)*Stride+j;
                    idx[n++]=VertexCount-1;idx[n++]=end;idx[n++]=end+1;
                }
                Indices=idx;
            }

            internal PackWristBridge()
            {
                // Map cleanly to the proximal wrist region of the glove UV (pure clean hand/glove color).
                for(int r=0;r<Rings;r++)for(int j=0;j<=Sides;j++)
                    Uv[r*Stride+j]=new Vector2(.28f+.14f*(float)j/Sides,.48f+.06f*(float)r/(Rings-1));
                Uv[VertexCount-2]=Uv[VertexCount-1]=new Vector2(.35f,.50f);
            }

            static Vector3 Across(Vector3 dir,Vector3 preferred)
            {
                var p=Vector3.ProjectOnPlane(preferred,dir);
                if(p.sqrMagnitude<.0001f)p=Vector3.ProjectOnPlane(Mathf.Abs(dir.y)<.9f?Vector3.up:Vector3.right,dir);
                return p.normalized;
            }

            void WriteRing(int ring,Vector3 center,Vector3 dir,Vector3 across,float w,float h,Vector3 inside,float limit)
            {
                Vector3 up=Vector3.Cross(dir,across);
                int first=ring*Stride;
                for(int j=0;j<Sides;j++)
                {
                    Vector3 radial=across*(w*cos[j])+up*(h*sin[j]);
                    float inward=Vector3.Dot(radial,inside);
                    if(inward>0)radial-=inside*(inward*(1-limit));
                    Vertices[first+j]=center+radial;
                }
                Vertices[first+Sides]=Vertices[first];
                for(int j=0;j<Sides;j++)
                {
                    int at=first+j;
                    var rad=(Vertices[at]-center).normalized;
                    var around=(Vertices[first+(j+1)%Sides]-Vertices[first+(j+Sides-1)%Sides]).normalized;
                    Normals[at]=rad;
                    Tangents[at]=new Vector4(around.x,around.y,around.z,1);
                }
                Normals[first+Sides]=Normals[first];Tangents[first+Sides]=Tangents[first];
            }

            internal void Pose(Vector3 foreDir,float foreLen,Vector3 handAxis,Vector3 handRight,float scale,float cuffRadius)
            {
                // Both tangent segments meet at the wrist. The first ring
                // stays on the forearm axis for every angle of the glove.
                float trim=Mathf.Min(Mathf.Clamp(.018f*scale,.012f,.024f),foreLen*.35f);
                Vector3 start=-foreDir*trim;
                Vector3 end=handAxis*trim;
                Vector3 cross=Vector3.Cross(foreDir,handAxis);
                Vector3 axis=cross.sqrMagnitude>1e-8f?cross.normalized:Across(foreDir,Vector3.up);
                Vector3 inside=Vector3.Cross(axis,foreDir);
                float angle=Mathf.Atan2(cross.magnitude,Vector3.Dot(foreDir,handAxis));
                float radius=angle>.001f?Mathf.Max(0,trim/Mathf.Tan(angle*.5f)):float.PositiveInfinity;
                Quaternion endRot=Quaternion.AngleAxis(angle*Mathf.Rad2Deg,axis);
                Vector3 startAcross=Quaternion.Inverse(endRot)*Across(handAxis,handRight);

                float cuffW=Mathf.Min(.034f*scale,cuffRadius),cuffH=Mathf.Min(.029f*scale,cuffRadius);
                float gloveW=.030f*scale,gloveH=.020f*scale;
                // Ring 0: tucked 2.2cm inside the distal forearm cuff so sleeve movement never opens a gap.
                Vector3 tuckCenter=start-foreDir*.022f;
                WriteRing(0,tuckCenter,foreDir,startAcross,cuffW*.92f,cuffH*.92f,Vector3.zero,1f);
                for(int i=0;i<BendRings;i++)
                {
                    float t=(float)i/(BendRings-1);
                    Quaternion q=Quaternion.AngleAxis(angle*Mathf.Rad2Deg*t,axis);
                    Vector3 center;
                    if(i==0)center=start;
                    else if(i==BendRings-1)center=end;
                    else if(angle<=.001f)center=Vector3.Lerp(start,end,t);
                    else {float a=angle*t,h=Mathf.Sin(a*.5f);center=start+radius*(foreDir*Mathf.Sin(a)+inside*(2*h*h));}
                    float w=Mathf.Lerp(cuffW,gloveW,t),hRad=Mathf.Lerp(cuffH,gloveH,t);
                    float limit=Mathf.Min(1f,radius*.72f/Mathf.Max(.001f,Mathf.Max(w,hRad)));
                    WriteRing(1+i,center,i==BendRings-1?handAxis:q*foreDir,q*startAcross,w,hRad,q*inside,limit);
                }
                // Final ring: seated inside the solid glove back.
                Vector3 tip=handAxis*(trim+.009f*scale);
                Vector3 endAcross=endRot*startAcross;
                WriteRing(Rings-1,tip,handAxis,endAcross,.023f*scale,.015f*scale,Vector3.zero,1f);
                Vertices[VertexCount-2]=tuckCenter;Normals[VertexCount-2]=-foreDir;Tangents[VertexCount-2]=new Vector4(startAcross.x,startAcross.y,startAcross.z,1);
                Vertices[VertexCount-1]=tip;Normals[VertexCount-1]=handAxis;Tangents[VertexCount-1]=new Vector4(endAcross.x,endAcross.y,endAcross.z,1);
            }
        }
    }
}
#endif
