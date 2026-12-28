#if UNITY_6000_0_OR_NEWER || R26_AVATAR_CPU
using UnityEngine;
namespace Ashfall.Integration.Playable.Appearance
{
    // Shared with the license-free CPU harness. Inputs/outputs are presentation points only.
    public static class R26AvatarJointMath
    {
        public const float HeadTiltLimit=25,WristBendLimit=65,NeckSeatAllowance=.02f,SourceEyeY=1.68f;
        // AVATAR-HEAD (r23): the rendered head sits this far behind the tracked eye, along the
        // upright body yaw, so it rests over the shoulders instead of an inch in front of them.
        public const float HeadSetBack=.025f;
        public static Vector3 SetBackEye(Vector3 eye,Quaternion uprightYaw){return eye-uprightYaw*Vector3.forward*HeadSetBack;}
        public static Vector3 Collar(Vector3 neckBase,Vector3 eye,Quaternion uprightYaw,Vector3 jacketAt,Quaternion jacketRotation,Vector3 jacketScale,Vector3 jacketMin,Vector3 jacketMax)
        {
            // Neutral authored eye-to-neck offset locates the joint near the shoulder line.
            // Clamp into the actual posed jacket, independently of head pitch/roll and chest armour.
            Vector3 desired=eye+uprightYaw*(neckBase-new Vector3(0,SourceEyeY,0));
            Vector3 local=Quaternion.Inverse(jacketRotation)*(desired-jacketAt);
            local=new Vector3(local.x/jacketScale.x,local.y/jacketScale.y,local.z/jacketScale.z);
            local=Vector3.Max(jacketMin,Vector3.Min(jacketMax,local));
            return jacketAt+jacketRotation*Vector3.Scale(local,jacketScale);
        }
        public static void Head(Vector3 neckBase,Vector3 collar,Vector3 eye,Quaternion tracked,Quaternion uprightYaw,out Vector3 at,out Quaternion rotation)
        {
            rotation=Quaternion.RotateTowards(uprightYaw,tracked,HeadTiltLimit);
            Vector3 eyeFromNeck=new Vector3(0,SourceEyeY,0)-neckBase;
            Vector3 seat=collar+Vector3.ClampMagnitude(eye-(collar+rotation*eyeFromNeck),NeckSeatAllowance);
            at=seat-rotation*neckBase;
        }
        static Vector3 Project(Vector3 v,Vector3 axis){return v-axis*Vector3.Dot(v,axis);}
        static Vector3 Perpendicular(Vector3 axis,Vector3 preferred)
        {
            Vector3 p=Project(preferred,axis);
            if(p.sqrMagnitude<.000001f)p=Project(Mathf.Abs(axis.y)<.9f?Vector3.up:Vector3.right,axis);
            return p.normalized;
        }
        static float SmoothConfidence(float value)
        {
            float t=Mathf.Clamp01(value);
            return t*t*(3-2*t);
        }
        static Vector3 FollowPole(Vector3 axis,Vector3 target,Vector3 previous,Vector3 fallback)
        {
            Vector3 projected=Project(target,axis);
            if(previous.sqrMagnitude<.5f)return Perpendicular(axis,projected.sqrMagnitude>.000001f?projected:fallback);
            Vector3 carried=Perpendicular(axis,previous);
            if(projected.sqrMagnitude<.000001f)return carried;
            float turn=Mathf.Atan2(Vector3.Dot(axis,Vector3.Cross(carried,projected)),Vector3.Dot(carried,projected))/Mathf.Deg2Rad;
            float confidence=SmoothConfidence(projected.magnitude/.20f);
            return Quaternion.AngleAxis(Mathf.Clamp(turn,-12,12)*confidence,axis)*carried;
        }

        public static void Arm(Vector3 shoulder,Vector3 wrist,Vector3 handForward,Vector3 pole,ref Vector3 previousBend,ref Vector3 previousForearm,out Vector3 elbow)
        {
            Vector3 offset=wrist-shoulder;
            float distance=offset.magnitude;
            Vector3 axis=distance>.0001f?offset/distance:Vector3.down;
            // Analytic equal-length two-bone solve; allow suit stretch beyond human reach.
            float length=Mathf.Max(.32f,distance*.501f);
            Vector3 bend=FollowPole(axis,pole,previousBend,pole);
            previousBend=bend;
            elbow=shoulder+axis*distance*.5f+bend*Mathf.Sqrt(Mathf.Max(0,length*length-distance*distance*.25f));
            Vector3 forearm=(wrist-elbow).normalized;
            if(previousForearm.sqrMagnitude>.5f)forearm=Vector3.Lerp(previousForearm,forearm,.15f).normalized;
            if(handForward.sqrMagnitude>.000001f)
            {
                Vector3 hand=handForward.normalized;
                float cosine=Mathf.Cos(WristBendLimit*Mathf.Deg2Rad);
                if(Vector3.Dot(hand,forearm)<cosine)
                {
                    // Carry the wrist cone's azimuth through the opposite-hand
                    // direction. The glove attachment remains fixed.
                    Vector3 turn=FollowPole(hand,forearm,previousForearm,-pole);
                    forearm=hand*cosine+turn*Mathf.Sin(WristBendLimit*Mathf.Deg2Rad);
                }
            }
            elbow=wrist-forearm*length;
            previousForearm=forearm;
        }

        internal static Vector3 SourceArmElbow(Vector3 wrist,Vector3 pole,float upperLength,float foreLength,ref Vector3 previousBend)
        {
            float distance=wrist.magnitude;
            Vector3 axis=distance>.0001f?wrist/distance:Vector3.down;
            Vector3 bend=FollowPole(axis,pole,previousBend,pole);
            previousBend=bend;
            float reach=upperLength+foreLength;
            // Preserve the source length ratio when the controllers reach past
            // the suit. Let the elbow straighten fully at the reach limit.
            if(distance>=reach)return wrist*(upperLength/reach);
            if(distance<.0001f)return bend*foreLength;

            // A controller can come closer to the shoulder than the difference
            // between the two lengths. Shorten the upper arm only in that fold.
            float fold=Mathf.InverseLerp(0f,upperLength-foreLength,distance);
            upperLength=Mathf.Lerp(foreLength,upperLength,fold*fold);
            float along=(distance*distance+upperLength*upperLength-foreLength*foreLength)/(2f*distance);
            float across=Mathf.Sqrt(Mathf.Max(0f,upperLength*upperLength-along*along));
            return axis*along+bend*across;
        }

        internal static Quaternion SleeveRotation(Vector3 source,Vector3 along,Quaternion rest,Quaternion previous)
        {
            Vector3 from=source.normalized,to=along.normalized;
            var desired=Quaternion.FromToRotation(from,to)*rest;
            if(previous.Equals(default(Quaternion)))return desired;

            // A shortest arc from the bind pose has no unique roll near 180 degrees.
            // Carry the last sleeve frame onto the new axis, then ease its roll
            // towards the authored frame when the two directions separate.
            var carried=Quaternion.FromToRotation(previous*(Quaternion.Inverse(rest)*from),to)*previous;
            float confidence=SmoothConfidence((1+Vector3.Dot(from,to))/.14f);
            return Quaternion.RotateTowards(carried,desired,6*confidence);
        }
        public static void FitSegment(Vector3 localFrom,Vector3 localTo,Vector3 from,Vector3 to,float diameter,out Vector3 at,out Quaternion rotation,out Vector3 scale)
        {
            FitSegment(localFrom,localTo,from,to,diameter,default(Quaternion),out at,out rotation,out scale);
        }
        internal static void FitSegment(Vector3 localFrom,Vector3 localTo,Vector3 from,Vector3 to,float diameter,Quaternion lastRotation,out Vector3 at,out Quaternion rotation,out Vector3 scale)
        {
            Vector3 delta=localTo-localFrom,offset=to-from;float distance=Mathf.Max(.001f,offset.magnitude);
            // A folded upper sleeve can be shorter than its off-axis endpoint separation.
            float width=Mathf.Min(diameter,distance*.5f/Mathf.Max(.0001f,Mathf.Sqrt(delta.x*delta.x+delta.z*delta.z)));
            float radial=(delta.x*delta.x+delta.z*delta.z)*width*width;
            scale=new Vector3(width,Mathf.Sqrt(Mathf.Max(.00000001f,distance*distance-radial))/Mathf.Max(.0001f,delta.y),width);
            rotation=SleeveRotation(Vector3.Scale(delta,scale),offset.sqrMagnitude>.000001f?offset:Vector3.down,Quaternion.identity,lastRotation);
            at=from-rotation*Vector3.Scale(localFrom,scale);
        }
    }
#if UNITY_6000_0_OR_NEWER
    public sealed partial class R23PlayerAppearance
    {
        struct JointSpan {public Vector3 From,To;public JointSpan(Vector3 from,Vector3 to){From=from;To=to;}}
        sealed class JointGeometry
        {
            public Vector3 NeckBase,JacketMin,JacketMax;
            public Bounds HeadBounds;
            public readonly float LookDownDepth;
            public readonly JointSpan[] Upper=new JointSpan[2],Forearm=new JointSpan[2];
            public readonly Vector2[] SleeveUv=new Vector2[2];
            // Each source sleeve's measured ends, where the joint bands meet it (AVATAR-ARMS r23b).
            public readonly R26ArmSleeveShape[] UpperShape=new R26ArmSleeveShape[2],ForeShape=new R26ArmSleeveShape[2];
            static R26ArmSleeveShape Shape(Kit kit,string label,JointSpan span,float diameter)
            {
                var points=new System.Collections.Generic.List<Vector3[]>();var triangles=new System.Collections.Generic.List<int[]>();
                foreach(var part in kit.Parts)if(part.Label==label){points.Add(part.Mesh.vertices);triangles.Add(part.Mesh.triangles);}
                return R26ArmSleeveShape.Measure(points,triangles,span.From,span.To,diameter);
            }
            static JointSpan Span(Kit kit,string label)
            {
                Bounds bounds=new Bounds();bool first=true;
                foreach(var part in kit.Parts)if(part.Label==label){if(first){bounds=part.Mesh.bounds;first=false;}else bounds.Encapsulate(part.Mesh.bounds);}
                Vector3 lowMin=Vector3.one*float.PositiveInfinity,lowMax=Vector3.one*float.NegativeInfinity,highMin=lowMin,highMax=lowMax;
                // Union all surfaces. End-ring centres exclude off-axis armour when fitting sleeves.
                foreach(var part in kit.Parts)if(part.Label==label)foreach(var v in part.Mesh.vertices)
                {
                    if(v.y<=bounds.min.y+.003f){lowMin=Vector3.Min(lowMin,v);lowMax=Vector3.Max(lowMax,v);}
                    if(v.y>=bounds.max.y-.003f){highMin=Vector3.Min(highMin,v);highMax=Vector3.Max(highMax,v);}
                }
                Vector3 low=(lowMin+lowMax)*.5f,high=(highMin+highMax)*.5f;low.y=bounds.min.y;high.y=bounds.max.y;return new JointSpan(low,high);
            }
            public JointGeometry(Kit kit)
            {
                // Jacket bounds include every surface; no ChestPlate is required for a neck joint.
                bool first=true;Bounds jacket=new Bounds();foreach(var part in kit.Parts)if(part.Label=="Jacket"){if(first){jacket=part.Mesh.bounds;first=false;}else jacket.Encapsulate(part.Mesh.bounds);}
                JacketMin=jacket.min;JacketMax=jacket.max;
                bool firstHead=true;Bounds headBounds=new Bounds(new Vector3(0,1.66f,0),new Vector3(.22f,.30f,.24f));
                foreach(var part in kit.Parts)if(part.Label=="AvatarHead"){if(firstHead){headBounds=part.Mesh.bounds;firstHead=false;}else headBounds.Encapsulate(part.Mesh.bounds);}
                HeadBounds=headBounds;
                LookDownDepth=WearerChestDepth(kit);
                // Hair, masks and plumes can hang below the neck. Use the central throat
                // cross-section, sized from the jacket width/depth, rather than their lowest ornament.
                float radius=Mathf.Clamp(Mathf.Min(jacket.size.x,jacket.size.z)*.2f,.04f,.10f),bottom=float.PositiveInfinity;
                foreach(var part in kit.Parts)if(part.Label=="AvatarHead")foreach(var v in part.Mesh.vertices)if(v.x*v.x+v.z*v.z<=radius*radius)bottom=Mathf.Min(bottom,v.y);
                if(float.IsPositiveInfinity(bottom))NeckBase=Span(kit,"AvatarHead").From;
                else
                {
                    Vector3 low=Vector3.one*float.PositiveInfinity,high=Vector3.one*float.NegativeInfinity;
                    foreach(var part in kit.Parts)if(part.Label=="AvatarHead")foreach(var v in part.Mesh.vertices)if(v.x*v.x+v.z*v.z<=radius*radius&&v.y<=bottom+.003f){low=Vector3.Min(low,v);high=Vector3.Max(high,v);}
                    NeckBase=(low+high)*.5f;NeckBase.y=bottom;
                }
                if(kit.Profile.sourceIndex>=Networking.R24LanPose.FirstPackStyle)return;
                for(int i=0;i<2;i++)
                {
                    string prefix=i==0?"L":"R",upper=prefix+"UpperArm";
                    Upper[i]=Span(kit,upper);Forearm[i]=Span(kit,prefix+"Forearm");
                    foreach(var part in kit.Parts)if(part.Label==upper){SleeveUv[i]=SleeveClothUv(part.Mesh,Upper[i]);break;}
                    UpperShape[i]=Shape(kit,upper,Upper[i],UpperSleeveDiameter);ForeShape[i]=Shape(kit,prefix+"Forearm",Forearm[i],ForeSleeveDiameter);
                }
            }
        }
        sealed partial class Kit {public JointGeometry Joints;}
        readonly Transform[] jointUpper=new Transform[2],jointForearm=new Transform[2];
        readonly Vector3[] jointBend=new Vector3[2],jointForearmAxis=new Vector3[2],jointWrist=new Vector3[2];
        Transform jointJacket,jointHead,packBack,leftPackWing,rightPackWing;JointGeometry joints;
        void CacheJointGeometry()
        {
            if(current.Kit.Joints==null)current.Kit.Joints=new JointGeometry(current.Kit);
            joints=current.Kit.Joints;jointJacket=current.Parts["Jacket"];jointHead=current.Parts["AvatarHead"];
            current.Parts.TryGetValue("PackBack",out packBack);
            current.Parts.TryGetValue("LWing",out leftPackWing);current.Parts.TryGetValue("RWing",out rightPackWing);
            for(int i=0;i<2;i++)
            {
                string prefix=i==0?"L":"R";jointUpper[i]=current.Parts[prefix+"UpperArm"];jointForearm[i]=current.Parts[prefix+"Forearm"];
                var w=i==0?current.Profile.leftWrist:current.Profile.rightWrist;jointWrist[i]=w!=null&&w.Length>=3?new Vector3(w[0],w[1],w[2]):Vector3.zero;
                jointBend[i]=Vector3.zero;jointForearmAxis[i]=Vector3.zero;
                armSurfaces[i].UpperRotation=armSurfaces[i].ForeRotation=default;
                upperSleeveRotation[i]=default;
            }
            CacheArmSurfaces();
            ConfigureBodyShadowCasting();
        }
        // The authored eye-height slice of the head extends forward of its
        // origin. Place that origin behind the tracked eye for the worn model.
        const float TrackedHeadDepth=.095f;
        void PresentJointHead(Quaternion uprightYaw,float wearerSetback=0)
        {
            Vector3 forward=uprightYaw*Vector3.forward;
            if(current.Profile.sourceIndex>=Networking.R24LanPose.FirstPackStyle)
            {
                // Pivot at the base of the neck (collarbone) so head tilt/yaw moves
                // the entire jaw, chin, and helmet cleanly without mid-face shear.
                // The weighted neck blends the small head translation into the collar.
                var sourceNeck=new Vector3(0,1.525f,0);
                var collarWorld=jointJacket.TransformPoint(new Vector3(0,(sourceNeck.y-1.20f)/.55f,0));
                if(!PreviewMode)
                {
                    float depth=Vector3.Dot(head.position-collarWorld,forward);
                    collarWorld-=forward*Mathf.Max(0f,TrackedHeadDepth-depth);
                }
                var headRotation=Quaternion.RotateTowards(uprightYaw,head.rotation,R26AvatarJointMath.HeadTiltLimit);
                jointHead.SetPositionAndRotation(collarWorld-headRotation*sourceNeck,headRotation);
                jointHead.localScale=Vector3.one;
                if(packBack!=null)
                {
                    packBack.SetPositionAndRotation(jointJacket.position,jointJacket.rotation);
                    packBack.localScale=jointJacket.localScale;
                }
                PosePackWing(leftPackWing,-1);PosePackWing(rightPackWing,1);
                return;
            }
            Vector3 eye=PreviewMode?R26AvatarJointMath.SetBackEye(head.position,uprightYaw):head.position-forward*TrackedHeadDepth;
            Vector3 collar=R26AvatarJointMath.Collar(joints.NeckBase,eye,uprightYaw,jointJacket.position,jointJacket.rotation,jointJacket.localScale,joints.JacketMin,joints.JacketMax);
            Vector3 at;Quaternion rotation;R26AvatarJointMath.Head(joints.NeckBase,collar,eye,head.rotation,uprightYaw,out at,out rotation);
            jointHead.SetPositionAndRotation(at,rotation);jointHead.localScale=Vector3.one;
        }
        void PosePackWing(Transform wing,int side)
        {
            if(wing==null)return;
            var hinge=new Vector3(side*.27f,(1.405f-1.20f)/.55f,-.181f);
            float fold=PreviewMode?1:1-proneBlend;
            var rotation=jointJacket.rotation*Quaternion.AngleAxis(-side*44f*fold,Vector3.forward);
            wing.SetPositionAndRotation(jointJacket.TransformPoint(hinge)-rotation*Vector3.Scale(hinge,jointJacket.localScale),rotation);
            wing.localScale=jointJacket.localScale;
        }
        // Original lobby avatar segment lengths (shoulder to elbow, elbow to wrist).
        static readonly float LegacyUpperLength=new Vector3(.095f,-.27f,-.015f).magnitude;
        static readonly float LegacyForeLength=new Vector3(-.04f,-.23f,.055f).magnitude;

        /// <summary>A forearm was placed this frame: hand, wrist, elbow, the hand's right. What is worn on the arm (the HEAT cuff) follows it.</summary>
        public event System.Action<int,Vector3,Vector3,Vector3> ForearmPosed;
        void PresentJointArm(int i,Vector3 shoulder,Vector3 rightAxis,Vector3 rear)
        {
            float side=i==0?-1:1;Vector3 s=shoulder+rightAxis*side*.205f;Transform hand=i==0?left:right;
            bool packed=trackedSleeves[2*i]!=null;
            if(packed)s=jointJacket.TransformPoint(PackJacket.inverse.MultiplyPoint3x4(Side(PackShoulder,i)));
            // All outfits use the same glove art. Centre the cuff on its oval
            // back face, slightly lower than the authored wrist locator.
            Vector3 local=jointWrist[i]+new Vector3(side*.0024f,-.0025f,.0025f);
            Vector3 wrist=Vector3.zero,knuckle=Vector3.zero,edge=Vector3.zero;
            bool art=handArtPointReader!=null&&handArtPointReader(i,local,out wrist)
                &&handArtPointReader(i,local+Vector3.forward*.05f,out knuckle)&&handArtPointReader(i,local+Vector3.right*.05f,out edge);
            if(!art)
            {
                wrist=hand.TransformPoint(local)+(i==0?leftPresentationOffset:rightPresentationOffset);
                knuckle=wrist+hand.TransformVector(Vector3.forward*.05f);edge=wrist+hand.TransformVector(Vector3.right*.05f);
            }
            // Solve and retain redundant IK directions in the torso frame.
            Quaternion body=Quaternion.LookRotation(-rear,Vector3.up),inverse=Quaternion.Inverse(body);
            Vector3 handAxis=(knuckle-wrist).normalized,handRight=(edge-wrist).normalized;
            Vector3 pole=new Vector3(side*.75f,-.55f,-.3f);
            Vector3 reach=inverse*(wrist-s);
            Vector3 elbow;
            if(PreviewMode)
                R26AvatarJointMath.Arm(Vector3.zero,reach,inverse*handAxis,pole,ref jointBend[i],ref jointForearmAxis[i],out elbow);
            else
                elbow=R26AvatarJointMath.SourceArmElbow(reach,pole,packed?PackUpperLength:LegacyUpperLength,
                    packed?PackForeLength:LegacyForeLength,ref jointBend[i]);
            Vector3 elbowWorld=s+body*elbow;
            Vector3 seat=s-rightAxis*(side*.105f)-jointJacket.up*.032f;
            float handScale=Mathf.Clamp((edge-wrist).magnitude*20,.5f,2);
            Vector3 handTip=wrist+handAxis*(.14f*handScale);if(shadowArmShoulder[i]!=s||shadowArmElbow[i]!=elbowWorld||shadowArmWrist[i]!=wrist||shadowArmHandTip[i]!=handTip)shadowArmsMoved=true;
            shadowArmShoulder[i]=s;shadowArmElbow[i]=elbowWorld;shadowArmWrist[i]=wrist;shadowArmHandTip[i]=handTip;
            ForearmPosed?.Invoke(i,wrist,elbowWorld,handRight);
            if(packed){PoseTrackedSleeves(i,s,elbowWorld,wrist,handAxis,handRight,handScale,body);return;}
            PresentArmSurface(i,seat,s,elbowWorld,wrist,handAxis,handRight,handScale,pole,body);
        }
        // Source sleeve placed by the arm surface (its FitSegment), in the seat/body frame.
        static void PlaceSleeve(Transform part,Vector3 seat,Quaternion body,Vector3 at,Quaternion rotation,Vector3 scale)
        {part.SetPositionAndRotation(seat+body*at,body*rotation);part.localScale=scale;}
    }
#endif
}
#endif
