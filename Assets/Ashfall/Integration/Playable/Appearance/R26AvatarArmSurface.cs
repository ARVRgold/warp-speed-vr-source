#if UNITY_6000_0_OR_NEWER || R26_AVATAR_CPU
using UnityEngine;
namespace Ashfall.Integration.Playable.Appearance
{
    // What the arm surface needs from the outfit (AVATAR-ARMS r23b): a source sleeve's measured shape,
    // the diameter its segment is fitted at, and the rows of the baked band texture that sleeve owns.
    internal sealed class R26ArmSleeveFit
    {
        internal readonly R26ArmSleeveShape Shape;internal readonly float Diameter,VFrom,VTo;
        internal R26ArmSleeveFit(R26ArmSleeveShape shape,float diameter,float vFrom,float vTo){Shape=shape;Diameter=diameter;VFrom=vFrom;VTo=vTo;}
    }
    // A capped sleeve with circular fillets. The inside of a tight turn
    // compresses before it reaches the bend axis, where a swept face would flip.
    // r23b: the solid joint band shows only at the shoulder and elbow. Each band ring follows the
    // measured end of the source sleeve it meets, angle by angle, a few millimetres inside it, so the band
    // leaves the sleeve through the steep part of its rounded end (no coplanar faces). Between the joints the
    // tube tucks deep inside the sleeves. Band UVs unroll the sleeve's own surface (u = angle round the
    // sleeve, v = along it, mirrored about where the band leaves), so the band wears the outfit's texture.
    internal sealed class R26AvatarArmSurface
    {
        internal const int Sides=12,Stride=Sides+1;
        const int ShoulderStart=1,ShoulderRings=7,UpperTuck=8,UpperDeep=9,UpperDeepEnd=10,ElbowTuck=11,ElbowStart=12,ElbowRings=9,
            Crease=ElbowStart+ElbowRings/2,ForeTuck=ElbowStart+ElbowRings,ForeDeep=ForeTuck+1,ForeDeepEnd=ForeTuck+2,CuffTuck=ForeTuck+3;
        // The elbow's middle ring is stored twice so each half of the band wears its own sleeve; the cuff's
        // first ring is stored twice so the sleeve and glove materials keep separate UVs.
        internal const int WristStart=CuffTuck+1,WristEnd=WristStart+8,Rings=WristEnd+2,SleeveEnd=Rings*Stride,CreaseCopy=SleeveEnd+Stride,VertexCount=CreaseCopy+Stride+2;
        // DeepStep: from a tuck ring to the thin ring inside the sleeve. ExitMargin: each sleeve end overlaps its fillet
        // 6 mm less than its measured exit, so the band leaves the sleeve on the straight span, before it curves.
        const float DeepStep=.009f,ExitMargin=.006f;
        static readonly float[] cos=new float[Stride],sin=new float[Stride];
        internal readonly Vector3[] Vertices=new Vector3[VertexCount],Normals=new Vector3[VertexCount];
        internal readonly Vector4[] Tangents=new Vector4[VertexCount];
        internal readonly Vector2[] Uv=new Vector2[VertexCount];
        // Source sleeve placement in the Pose frame (R26AvatarJointMath.FitSegment of the measured span).
        internal Vector3 UpperFrom,UpperTo,ForeFrom,ForeTo,UpperAt,ForeAt,UpperScale,ForeScale;
        internal Quaternion UpperRotation,ForeRotation;
        readonly float[] wide=new float[Sides],tall=new float[Sides],shoulderRadii=new float[Sides],upperTop=new float[Sides],upperBottom=new float[Sides],
            foreTop=new float[Sides],foreBottom=new float[Sides],cuffStart=new float[Sides];
        // Per ring (plus the two stored copies): direction, texture v, sleeve-local phase/winding, and owner (0 upper, 1 forearm).
        readonly Vector3[] ringDirection=new Vector3[Rings+2];readonly float[] ringV=new float[Rings+2],ringPhase=new float[Rings+2],ringTurn=new float[Rings+2];
        static R26AvatarArmSurface()
        {
            for(int j=0;j<Sides;j++){float angle=j*Mathf.PI*2/Sides;cos[j]=Mathf.Cos(angle);sin[j]=Mathf.Sin(angle);}
            cos[Sides]=1;
        }
        internal static int[] Indices(bool cuff)
        {
            int first=cuff?WristStart:0,last=cuff?Rings-1:WristStart;
            var result=new int[(last-first)*Sides*6+Sides*3];int n=0;
            for(int r=first;r<last;r++)for(int j=0;j<Sides;j++)
            {
                int a=r*Stride+j,b=a+Stride;
                if(!cuff&&r==Crease)a=CreaseCopy+j;
                if(!cuff&&r+1==WristStart)b=SleeveEnd+j;
                result[n++]=a;result[n++]=a+1;result[n++]=b;
                result[n++]=a+1;result[n++]=b+1;result[n++]=b;
            }
            for(int j=0;j<Sides;j++)
            {
                int a=cuff?(Rings-1)*Stride+j:j;
                result[n++]=VertexCount-(cuff?1:2);result[n++]=cuff?a:a+1;result[n++]=cuff?a+1:a;
            }
            return result;
        }
        static Vector3 Across(Vector3 direction,Vector3 reference)
        {
            var v=Vector3.ProjectOnPlane(reference,direction);
            if(v.sqrMagnitude<.0001f)v=Vector3.ProjectOnPlane(Mathf.Abs(direction.y)<.9f?Vector3.up:Vector3.right,direction);
            return v.normalized;
        }
        struct Bend
        {
            internal readonly Vector3 From,To,Start,End,Axis,Inside;
            internal readonly float Angle,Radius,Arc;
            internal Bend(Vector3 joint,Vector3 from,Vector3 to,float trim)
            {
                From=from;To=to;Start=joint-from*trim;End=joint+to*trim;
                var cross=Vector3.Cross(from,to);
                Axis=cross.sqrMagnitude>.00000001f?cross.normalized:Across(from,Vector3.up);
                Inside=Vector3.Cross(Axis,from);
                Angle=Mathf.Atan2(cross.magnitude,Vector3.Dot(from,to));
                Radius=Angle>.001f?trim/Mathf.Tan(Angle*.5f):float.PositiveInfinity;
                Arc=Angle>.001f?Radius*Angle:2*trim;
            }
            internal Quaternion Rotation(float t){return Quaternion.AngleAxis(Angle*Mathf.Rad2Deg*t,Axis);}
            internal Vector3 Center(float t)
            {
                if(t==0)return Start;
                if(t==1)return End;
                if(Angle<=.001f)return Vector3.Lerp(Start,End,t);
                float a=Angle*t,h=Mathf.Sin(a*.5f);
                return Start+Radius*(From*Mathf.Sin(a)+Inside*(2*h*h));
            }
        }
        void Ring(int ring,Vector3 center,Vector3 direction,Vector3 across,float[] wideBy,float[] tallBy,Vector3 inside,float limit)
        {
            Vector3 up=Vector3.Cross(direction,across);ringDirection[ring]=direction;
            for(int j=0;j<Sides;j++)
            {
                Vector3 radial=across*(wideBy[j]*cos[j])+up*(tallBy[j]*sin[j]);
                float inward=Vector3.Dot(radial,inside);
                if(inward>0)radial-=inside*(inward*(1-limit));
                Vertices[ring*Stride+j]=center+radial;
            }
            Vertices[ring*Stride+Sides]=Vertices[ring*Stride];
        }
        void Round(int ring,Vector3 center,Vector3 direction,Vector3 across,float[] radii)
        {Ring(ring,center,direction,across,radii,radii,Vector3.zero,1);}
        static void Fill(float[] into,float value){for(int j=0;j<Sides;j++)into[j]=value;}
        // Sleeve-local angle of ring vertex 0 and the winding of increasing j, for a ring whose direction runs along the sleeve.
        static void Winding(Quaternion sleeve,Vector3 direction,Vector3 across,out float phase,out float turn)
        {
            var inverse=Quaternion.Inverse(sleeve);Vector3 a=inverse*across,b=inverse*Vector3.Cross(direction,across);
            phase=Mathf.Atan2(a.z,a.x);turn=a.x*b.z-a.z*b.x>=0?1:-1;
        }
        static void Profile(R26ArmSleeveEnd end,float width,float phase,float turn,float[] into)
        {for(int j=0;j<Sides;j++)into[j]=end.At(phase+turn*j*Mathf.PI*2/Sides)*width;}
        Vector3 Fillet(int first,int count,Bend bend,Vector3 across,float[] start,float[] end)
        {
            for(int i=0;i<count;i++)
            {
                float t=(float)i/(count-1),largest=0;var q=bend.Rotation(t);
                for(int j=0;j<Sides;j++){wide[j]=Mathf.Lerp(start[j],end[j],t);largest=Mathf.Max(largest,wide[j]);}
                float limit=Mathf.Min(1,bend.Radius*.72f/Mathf.Max(.001f,largest));
                Ring(first+i,bend.Center(t),i==count-1?bend.To:q*bend.From,q*across,wide,wide,q*bend.Inside,limit);
            }
            return bend.Rotation(1)*across;
        }
        void Mark(int ring,float v,float phase,float turn){ringV[ring]=v;ringPhase[ring]=phase;ringTurn[ring]=turn;}
        static float V(R26ArmSleeveFit fit,float s){return Mathf.Lerp(fit.VFrom,fit.VTo,Mathf.Clamp01(s));}
        internal void Pose(Vector3 seat,Vector3 shoulder,Vector3 elbow,Vector3 wrist,Vector3 handAxis,Vector3 handRight,float scale,Vector3 pole,R26ArmSleeveFit upperFit,R26ArmSleeveFit foreFit)
        {
            // The cuff finishes inside the solid glove back. The last ring
            // follows the wrist art's roll and scale, including held poses.
            // End the bend at the glove back. Keep its two tangent spans within 5 cm.
            float wristHalfSpan=Mathf.Clamp(.020f*scale,.0125f,.025f);
            Vector3 wristJoint=wrist-handAxis*wristHalfSpan;
            Vector3 upper=(elbow-shoulder).normalized,fore=(wristJoint-elbow).normalized;
            if((elbow-shoulder).sqrMagnitude<.0025f||Vector3.Dot(upper,fore)<-.996f)
            {
                // Keep the fallback away from the shoulder-wrist line even in a tightly folded pose.
                Vector3 reach=(wristJoint-shoulder).normalized;
                Vector3 lateral=Vector3.ProjectOnPlane(elbow-shoulder,reach);
                elbow+=(lateral.sqrMagnitude>.000001f?lateral.normalized:Across(reach,pole))*.06f;
                upper=(elbow-shoulder).normalized;fore=(wristJoint-elbow).normalized;
            }
            Vector3 mount=(shoulder-seat).normalized;
            if(Vector3.Dot(mount,upper)<-.996f){seat+=Across(mount,pole)*.045f;mount=(shoulder-seat).normalized;}
            float upperLength=Vector3.Distance(shoulder,elbow),foreLength=Vector3.Distance(elbow,wristJoint);
            // r23b: the shoulder band reaches 6 cm down the upper arm (r21: 7.8 cm), so the sleeve covers more of it.
            float shoulderTrim=Mathf.Min(.06f,upperLength*.25f);
            // The elbow band stays short: 3 cm a side when straight, growing to 7 cm as the arm folds (90 degrees).
            float elbowTurn=Mathf.Atan2(Vector3.Cross(upper,fore).magnitude,Vector3.Dot(upper,fore))*Mathf.Rad2Deg;
            float elbowTrim=Mathf.Min(.07f,Mathf.Min(upperLength,foreLength)*.24f)*Mathf.Lerp(.45f,1,elbowTurn/90);
            float wristTrim=Mathf.Min(wristHalfSpan,foreLength*.45f);
            var socket=new Bend(shoulder,mount,upper,shoulderTrim);
            var hinge=new Bend(elbow,upper,fore,elbowTrim);
            var cuff=new Bend(wristJoint,fore,handAxis,wristTrim);
            var up=upperFit.Shape;var fo=foreFit.Shape;
            // Each source sleeve reaches past the fillet start by its rounded end, so the band leaves through that end.
            float upperBase=Vector3.Distance(socket.End,hinge.Start),foreBase=Vector3.Distance(hinge.End,cuff.Start);
            float upperSpan=(upperBase-2*ExitMargin)/Mathf.Max(.5f,1-up.Start.Exit-up.End.Exit),foreSpan=(foreBase-2*ExitMargin)/Mathf.Max(.5f,1-fo.Start.Exit-fo.End.Exit);
            UpperFrom=socket.End-upper*(up.Start.Exit*upperSpan-ExitMargin);UpperTo=hinge.Start+upper*(up.End.Exit*upperSpan-ExitMargin);
            ForeFrom=hinge.End-fore*(fo.Start.Exit*foreSpan-ExitMargin);ForeTo=cuff.Start+fore*(fo.End.Exit*foreSpan-ExitMargin);
            // Span fraction of each sleeve at its fillet end ring (the band texture mirrors the sleeve about its exit).
            float sTop=up.Start.Exit+ExitMargin/upperSpan,sBottom=up.End.Exit+ExitMargin/upperSpan,fTop=fo.Start.Exit+ExitMargin/foreSpan,fBottom=fo.End.Exit+ExitMargin/foreSpan;
            R26AvatarJointMath.FitSegment(up.From,up.To,UpperFrom,UpperTo,upperFit.Diameter,UpperRotation,out UpperAt,out UpperRotation,out UpperScale);
            R26AvatarJointMath.FitSegment(fo.From,fo.To,ForeFrom,ForeTo,foreFit.Diameter,ForeRotation,out ForeAt,out ForeRotation,out ForeScale);
            float upperWidth=UpperScale.x,foreWidth=ForeScale.x;
            // Inner rings stay ordered on short sleeves.
            float a1=Mathf.Clamp((up.Start.Tuck-sTop)*upperSpan,.004f,upperBase*.3f),a4=upperBase-Mathf.Clamp((up.End.Tuck-sBottom)*upperSpan,.004f,upperBase*.3f);
            float a2=Mathf.Min(a1+DeepStep,Mathf.Lerp(a1,a4,.4f)),a3=Mathf.Max(a4-DeepStep,Mathf.Lerp(a1,a4,.6f));
            float b1=Mathf.Clamp((fo.Start.Tuck-fTop)*foreSpan,.004f,foreBase*.3f),b4=foreBase-Mathf.Clamp((fo.End.Tuck-fBottom)*foreSpan,.004f,foreBase*.3f);
            float b2=Mathf.Min(b1+DeepStep,Mathf.Lerp(b1,b4,.4f)),b3=Mathf.Max(b4-DeepStep,Mathf.Lerp(b1,b4,.6f));
            float phase,turn;
            // Seat and shoulder fillet: from the shoulder cap to the upper sleeve's top end, in that sleeve's angles.
            Vector3 x=Across(mount,pole);
            Winding(UpperRotation,upper,socket.Rotation(1)*x,out phase,out turn);Profile(up.Start,upperWidth,phase,turn,upperTop);
            Fill(shoulderRadii,.048f);Round(0,seat,mount,x,shoulderRadii);
            Mark(0,V(upperFit,sTop+(socket.Arc+Vector3.Distance(seat,socket.Start))/upperSpan),phase,turn);
            Fill(shoulderRadii,.052f);x=Fillet(ShoulderStart,ShoulderRings,socket,x,shoulderRadii,upperTop);
            for(int i=0;i<ShoulderRings;i++)Mark(ShoulderStart+i,V(upperFit,sTop+(1-(float)i/(ShoulderRings-1))*socket.Arc/upperSpan),phase,turn);
            Round(UpperTuck,socket.End+upper*a1,upper,x,upperTop);Mark(UpperTuck,V(upperFit,sTop-a1/upperSpan),phase,turn);
            Fill(wide,up.Deep*upperWidth);Round(UpperDeep,socket.End+upper*a2,upper,x,wide);Mark(UpperDeep,V(upperFit,sTop-a2/upperSpan),phase,turn);
            // Elbow, upper half: the upper sleeve's bottom end.
            Winding(UpperRotation,upper,x,out phase,out turn);Profile(up.End,upperWidth,phase,turn,upperBottom);
            Round(UpperDeepEnd,socket.End+upper*a3,upper,x,wide);Mark(UpperDeepEnd,V(upperFit,1-sBottom+(upperBase-a3)/upperSpan),phase,turn);
            Round(ElbowTuck,socket.End+upper*a4,upper,x,upperBottom);Mark(ElbowTuck,V(upperFit,1-sBottom+(upperBase-a4)/upperSpan),phase,turn);
            float upperPhase=phase,upperTurn=turn;
            // Elbow, forearm half: the forearm sleeve's top end.
            Winding(ForeRotation,fore,hinge.Rotation(1)*x,out phase,out turn);Profile(fo.Start,foreWidth,phase,turn,foreTop);
            // Past a 120 degree fold both ends of the elbow band round down to the thinner end (fully by 170), keeping the folded inside unflipped.
            float fold=Mathf.Clamp01((elbowTurn-120)/50);
            if(fold>0)
            {
                float least=float.PositiveInfinity;for(int j=0;j<Sides;j++)least=Mathf.Min(least,Mathf.Min(upperBottom[j],foreTop[j]));
                for(int j=0;j<Sides;j++){shoulderRadii[j]=Mathf.Lerp(upperBottom[j],least,fold);tall[j]=Mathf.Lerp(foreTop[j],least,fold);}
                x=Fillet(ElbowStart,ElbowRings,hinge,x,shoulderRadii,tall);
            }
            else x=Fillet(ElbowStart,ElbowRings,hinge,x,upperBottom,foreTop);
            for(int i=0;i<ElbowRings;i++)
            {
                float t=(float)i/(ElbowRings-1);
                if(i<=ElbowRings/2)Mark(ElbowStart+i,V(upperFit,1-sBottom-t*hinge.Arc/upperSpan),upperPhase,upperTurn);
                if(i>=ElbowRings/2)Mark(i==ElbowRings/2?Rings+1:ElbowStart+i,V(foreFit,fTop+(1-t)*hinge.Arc/foreSpan),phase,turn);
            }
            Round(ForeTuck,hinge.End+fore*b1,fore,x,foreTop);Mark(ForeTuck,V(foreFit,fTop-b1/foreSpan),phase,turn);
            Fill(wide,fo.Deep*foreWidth);Round(ForeDeep,hinge.End+fore*b2,fore,x,wide);Mark(ForeDeep,V(foreFit,fTop-b2/foreSpan),phase,turn);
            // Wrist: the cuff (glove material) leaves the forearm sleeve's bottom end. Its twist to the hand
            // happens on the long, thin span deep inside the forearm sleeve.
            Vector3 cuffX=Quaternion.Inverse(cuff.Rotation(1))*Across(handAxis,handRight);
            if(Vector3.Dot(cuffX,x)<0)cuffX=-cuffX; // Ellipse axes are unsigned.
            // The cuff stays within r23's 42 mm start; its first ring and the tuck behind it share the wrist turn's compression.
            Winding(ForeRotation,fore,cuffX,out phase,out turn);Profile(fo.End,foreWidth,phase,turn,foreBottom);
            float cuffLargest=0;for(int j=0;j<Sides;j++){foreBottom[j]=Mathf.Min(foreBottom[j],.042f);cuffLargest=Mathf.Max(cuffLargest,foreBottom[j]);}
            Round(ForeDeepEnd,hinge.End+fore*b3,fore,cuffX,wide);Mark(ForeDeepEnd,V(foreFit,1-fBottom+(foreBase-b3)/foreSpan),phase,turn);
            Ring(CuffTuck,hinge.End+fore*b4,fore,cuffX,foreBottom,foreBottom,cuff.Inside,Mathf.Min(1,cuff.Radius*.72f/Mathf.Max(.001f,cuffLargest)));
            Mark(CuffTuck,V(foreFit,1-fBottom+(foreBase-b4)/foreSpan),phase,turn);
            System.Array.Copy(foreBottom,cuffStart,Sides);Mark(Rings,V(foreFit,1-fBottom),phase,turn);
            int cuffRings=WristEnd-WristStart+1;
            for(int i=0;i<cuffRings;i++)
            {
                float t=(float)i/(cuffRings-1),largest=0;var q=cuff.Rotation(t);
                for(int j=0;j<Sides;j++){wide[j]=Mathf.Lerp(cuffStart[j],.030f*scale,t);tall[j]=Mathf.Lerp(cuffStart[j],.020f*scale,t);largest=Mathf.Max(largest,Mathf.Max(wide[j],tall[j]));}
                Ring(WristStart+i,cuff.Center(t),i==cuffRings-1?cuff.To:q*cuff.From,q*cuffX,wide,tall,q*cuff.Inside,Mathf.Min(1,cuff.Radius*.72f/Mathf.Max(.001f,largest)));
            }
            x=cuff.Rotation(1)*cuffX;
            Vector3 tip=wrist+handAxis*(.019f*scale);
            Fill(wide,.023f*scale);Fill(tall,.015f*scale);Ring(Rings-1,tip,handAxis,x,wide,tall,Vector3.zero,1);
            Vertices[VertexCount-2]=seat;Vertices[VertexCount-1]=tip;
            Normals[VertexCount-2]=-mount;Normals[VertexCount-1]=handAxis;
            Tangents[VertexCount-2]=Tangents[VertexCount-1]=new Vector4(x.x,x.y,x.z,1);
            for(int r=0;r<Rings;r++)
            {
                int first=r*Stride;Vector3 center=Vector3.zero;
                for(int j=0;j<Sides;j++)center+=Vertices[first+j];
                center/=Sides;
                for(int j=0;j<Sides;j++)
                {
                    int at=first+j;var radial=(Vertices[at]-center).normalized;
                    var around=(Vertices[first+(j+1)%Sides]-Vertices[first+(j+Sides-1)%Sides]).normalized;
                    Normals[at]=radial;
                    Tangents[at]=new Vector4(around.x,around.y,around.z,1);
                }
                Normals[first+Sides]=Normals[first];Tangents[first+Sides]=Tangents[first];
            }
            System.Array.Copy(Vertices,WristStart*Stride,Vertices,SleeveEnd,Stride);
            System.Array.Copy(Normals,WristStart*Stride,Normals,SleeveEnd,Stride);
            System.Array.Copy(Tangents,WristStart*Stride,Tangents,SleeveEnd,Stride);
            System.Array.Copy(Vertices,Crease*Stride,Vertices,CreaseCopy,Stride);
            System.Array.Copy(Normals,Crease*Stride,Normals,CreaseCopy,Stride);
            System.Array.Copy(Tangents,Crease*Stride,Tangents,CreaseCopy,Stride);
            ringDirection[Rings]=ringDirection[WristStart];ringDirection[Rings+1]=ringDirection[Crease];
            // Band UVs: u runs round the sleeve (tangent), v falls as the ring index rises (bitangent = -direction).
            for(int k=0;k<WristStart+2;k++)
            {
                int ring=k<WristStart?k:k==WristStart?Rings:Rings+1,first=k<WristStart?k*Stride:k==WristStart?SleeveEnd:CreaseCopy;
                float t0=ringPhase[ring]/(2*Mathf.PI),step=ringTurn[ring]/Sides;
                for(int j=0;j<=Sides;j++)
                {
                    int at=first+j;Uv[at]=new Vector2(t0+step*j,ringV[ring]);
                    Vector3 n=Normals[at],t=new Vector3(Tangents[at].x,Tangents[at].y,Tangents[at].z)*ringTurn[ring];
                    Tangents[at]=new Vector4(t.x,t.y,t.z,Vector3.Dot(Vector3.Cross(n,t),-ringDirection[ring])>=0?1:-1);
                }
            }
            // The wrist wears the stitched cloth of the glove sheet (tools/speed-models/hands_v030.py, chart "wrist"), there and back so it has no seam.
            for(int r=WristStart;r<Rings;r++)for(int j=0;j<=Sides;j++)Uv[r*Stride+j]=new Vector2(.282f+.138f*(1-Mathf.Abs(2f*j/Sides-1)),.541f-.062f*(r-WristStart)/(Rings-1-WristStart));
            Uv[VertexCount-2]=Uv[0];Uv[VertexCount-1]=new Vector2(.35f,.51f);
        }
    }
}
#endif
