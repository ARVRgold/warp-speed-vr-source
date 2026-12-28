#if UNITY_6000_0_OR_NEWER || R26_AVATAR_CPU
using System.Collections.Generic;
using UnityEngine;
namespace Ashfall.Integration.Playable.Appearance
{
    // AVATAR-ARMS (r23b): the joint band only shows at the shoulder and elbow, and leaves each
    // source sleeve through the steep part of its rounded end. Measured once per outfit in source
    // units about the sleeve's fitted axis (x/z angle, y along the span), like JointGeometry.
    internal sealed class R26ArmSleeveEnd
    {
        internal const int Bins=24;
        // Band radius by sleeve-local angle: the sleeve's outer surface just behind its rounded end, less clearance.
        internal readonly float[] Radius=new float[Bins];
        // Span fractions measured from this end's tip: where the band leaves the rounded end, and how deep its full ring tucks in.
        internal float Exit,Tuck;
        internal float At(float angle)
        {
            float x=Mathf.Repeat(angle/(2*Mathf.PI),1)*Bins;int a=(int)x;float f=x-a;
            return Mathf.Lerp(Radius[a%Bins],Radius[(a+1)%Bins],f);
        }
    }
    internal sealed class R26ArmSleeveShape
    {
        // Fine cells (1.25 mm along a 20 cm sleeve, 7.5 degrees round it) so narrow grooves are not hidden behind ridges.
        const int Rows=160,Fine=48;
        // World clearance between band and sleeve surface; nominal posed sleeve length; the steepest crossing kept (tan 35 degrees).
        internal const float Clearance=.003f,NominalLength=.2f,SteepSlope=.7f;
        internal Vector3 From,To;internal float Deep;
        internal readonly R26ArmSleeveEnd Start=new R26ArmSleeveEnd(),End=new R26ArmSleeveEnd();
        // Sleeve-local angle of a source point about the fitted axis; matches the baked texture's u.
        internal static float Angle(Vector3 local,Vector3 from,Vector3 to,out float s,out float radius)
        {
            float length=to.y-from.y;s=length>.0001f?(local.y-from.y)/length:0;
            Vector3 axis=Vector3.Lerp(from,to,s);float dx=local.x-axis.x,dz=local.z-axis.z;radius=Mathf.Sqrt(dx*dx+dz*dz);
            return Mathf.Atan2(dz,dx);
        }
        // diameter: the fitted width the sleeve is drawn at (source units to metres across the arm).
        internal static R26ArmSleeveShape Measure(List<Vector3[]> points,List<int[]> triangles,Vector3 from,Vector3 to,float diameter)
        {
            float clearance=Clearance/diameter;
            var shape=new R26ArmSleeveShape();shape.From=from;shape.To=to;
            const int bins=Fine;var outer=new float[Rows,bins];
            for(int p=0;p<points.Count;p++)
            {
                var v=points[p];var t=triangles[p];var u=new float[v.Length];var s=new float[v.Length];var r=new float[v.Length];
                for(int i=0;i<v.Length;i++)
                {
                    u[i]=Mathf.Repeat(Angle(v[i],from,to,out s[i],out r[i])/(2*Mathf.PI),1)*bins;s[i]*=Rows;
                    int row=(int)s[i],column=(int)u[i];if(row>=0&&row<Rows&&column>=0&&column<bins)outer[row,column]=Mathf.Max(outer[row,column],r[i]);
                }
                // Outermost surface per cell (cell centres inside a triangle take its interpolated radius). Only the
                // end thirds are read at full precision; vertices alone bound the middle (the thin inner rings sit well inside).
                for(int i=0;i+2<t.Length;i+=3)
                {
                    int a=t[i],b=t[i+1],c=t[i+2];float ua=u[a],ub=u[b],uc=u[c];
                    if(Mathf.Min(s[a],Mathf.Min(s[b],s[c]))>Rows*.34f&&Mathf.Max(s[a],Mathf.Max(s[b],s[c]))<Rows*.66f)continue;
                    float low=Mathf.Min(ua,Mathf.Min(ub,uc)),high=Mathf.Max(ua,Mathf.Max(ub,uc));
                    if(high-low>bins*.5f){if(ua<bins*.5f)ua+=bins;if(ub<bins*.5f)ub+=bins;if(uc<bins*.5f)uc+=bins;low=Mathf.Min(ua,Mathf.Min(ub,uc));high=Mathf.Max(ua,Mathf.Max(ub,uc));}
                    float den=(s[b]-s[c])*(ua-uc)+(uc-ub)*(s[a]-s[c]);if(Mathf.Abs(den)<1e-9f)continue;
                    int y0=Mathf.Max(0,Mathf.FloorToInt(Mathf.Min(s[a],Mathf.Min(s[b],s[c])))),y1=Mathf.Min(Rows-1,Mathf.CeilToInt(Mathf.Max(s[a],Mathf.Max(s[b],s[c]))));
                    for(int y=y0;y<=y1;y++)for(int x=Mathf.FloorToInt(low);x<=Mathf.CeilToInt(high);x++)
                    {
                        float px=x+.5f,py=y+.5f;
                        float w0=((s[b]-s[c])*(px-uc)+(uc-ub)*(py-s[c]))/den,w1=((s[c]-s[a])*(px-uc)+(ua-uc)*(py-s[c]))/den,w2=1-w0-w1;
                        if(w0<-.0001f||w1<-.0001f||w2<-.0001f)continue;
                        int column=((x%bins)+bins)%bins;outer[y,column]=Mathf.Max(outer[y,column],w0*r[a]+w1*r[b]+w2*r[c]);
                    }
                }
            }
            // Fill cells no surface reached from their neighbours around the arm.
            for(int pass=0;pass<3;pass++)for(int y=0;y<Rows;y++)for(int x=0;x<bins;x++)if(outer[y,x]<=0)
                outer[y,x]=Mathf.Max(outer[y,(x+1)%bins],outer[y,(x+bins-1)%bins]);
            float steep=SteepSlope*NominalLength/Rows/diameter; // source radius change per row at the steepest kept crossing
            MeasureEnd(shape.Start,outer,false,clearance,steep);MeasureEnd(shape.End,outer,true,clearance,steep);
            float least=float.PositiveInfinity,inner=float.PositiveInfinity;
            for(int x=0;x<R26ArmSleeveEnd.Bins;x++)least=Mathf.Min(least,Mathf.Min(shape.Start.Radius[x],shape.End.Radius[x]));
            int first=Mathf.CeilToInt(shape.Start.Tuck*Rows),last=Rows-1-Mathf.CeilToInt(shape.End.Tuck*Rows);
            for(int y=first;y<=last;y++)for(int x=0;x<bins;x++)if(outer[y,x]>0)inner=Mathf.Min(inner,outer[y,x]);
            shape.Deep=Mathf.Min(least*.6f,float.IsPositiveInfinity(inner)?least*.6f:inner*.8f);
            return shape;
        }
        static float Row(float[,] outer,int row)
        {
            var values=new List<float>();for(int x=0;x<Fine;x++)if(outer[row,x]>0)values.Add(outer[row,x]);
            if(values.Count==0)return 0;values.Sort();return values[values.Count/2];
        }
        static void MeasureEnd(R26ArmSleeveEnd end,float[,] outer,bool top,float clearance,float steep)
        {
            const int bins=Fine;System.Func<int,int> row=k=>top?Rows-1-k:k;
            // Body girth a little behind the end (median round the sleeve).
            var body=new List<float>();for(int k=Rows*12/100;k<=Rows/4;k++)body.Add(Row(outer,row(k)));body.Sort();float girth=body[body.Count/2];
            // Per fine angle, the band region starts where the rounded end stops being steep (slope under 35 degrees),
            // reaches 85% of the body girth, or (past 70% of it) meets a flange step, whichever comes first: the band
            // ring stays below the sleeve there, so it leaves through a face at least 35 degrees off parallel and
            // never swells to the size of a flange or pauldron.
            int span=Mathf.Max(3,Rows/10),per=Fine/R26ArmSleeveEnd.Bins,limit=Rows*15/100,deepest=0;var start=new int[bins];
            for(int x=0;x<bins;x++)
            {
                int k=0;
                while(k+1<limit&&outer[row(k),x]<girth*.85f)
                {
                    float rise=outer[row(k+1),x]-outer[row(k),x];
                    if(rise<steep||outer[row(k),x]>=girth*.7f&&rise>steep*4)break;
                    k++;
                }
                start[x]=k;deepest=Mathf.Max(deepest,k);
            }
            int tuck=deepest+span;
            // Radius[x] bounds the surface from angle (x-1)/Bins to (x+1)/Bins (plus a cell), so At()'s blend of two neighbours stays inside.
            for(int x=0;x<R26ArmSleeveEnd.Bins;x++)
            {
                float least=float.PositiveInfinity;
                for(int d=-per-1;d<=per;d++){int column=(x*per+d+bins)%bins;for(int k=start[column];k<tuck;k++){float r=outer[row(k),column];if(r>0)least=Mathf.Min(least,r);}}
                end.Radius[x]=Mathf.Max(float.IsPositiveInfinity(least)?girth*.5f:least-clearance,girth*.2f);
            }
            // Exit: where the band's ring meets the rounded end, as a median over the angles.
            var exits=new List<float>();
            for(int x=0;x<bins;x++){float radius=end.At((x+.5f)*2*Mathf.PI/bins);int k=start[x];while(k>0&&outer[row(k-1),x]>=radius)k--;exits.Add((float)k/Rows);}
            exits.Sort();end.Exit=exits[bins/2];end.Tuck=(float)tuck/Rows;
        }
        // The sleeve's surface unrolled about its fitted axis into one bake region: x = angle (0..1),
        // y = vFrom..vTo along the span, z = view depth (outermost surface nearest the bake camera).
        // Normal, tangent and bitangent are re-expressed in (around, along, outward), the band's tangent frame.
        internal static void Unroll(Vector3[] points,Vector3[] normals,Vector4[] tangents,Vector2[] uv,int[] triangles,Vector3 from,Vector3 to,float vFrom,float vTo,
            List<Vector3> position,List<Vector2> sourceUv,List<Vector3> normal,List<Vector4> tangent,List<Vector3> bitangent,List<int> indices)
        {
            int n=points.Length,start=position.Count;var u=new float[n];var radius=new float[n];float largest=0;
            int capacity=start+n+n/8;position.Capacity=Mathf.Max(position.Capacity,capacity);sourceUv.Capacity=Mathf.Max(sourceUv.Capacity,capacity);
            normal.Capacity=Mathf.Max(normal.Capacity,capacity);tangent.Capacity=Mathf.Max(tangent.Capacity,capacity);bitangent.Capacity=Mathf.Max(bitangent.Capacity,capacity);
            indices.Capacity=Mathf.Max(indices.Capacity,indices.Count+triangles.Length+triangles.Length/8);
            var middle=new List<float>(n);Vector3 axis=(to-from).normalized;
            for(int i=0;i<n;i++)
            {
                float s,r;float angle=Angle(points[i],from,to,out s,out r);u[i]=Mathf.Repeat(angle/(2*Mathf.PI),1);radius[i]=r;largest=Mathf.Max(largest,r);middle.Add(r);
                Vector3 outward=new Vector3(Mathf.Cos(angle),0,Mathf.Sin(angle));outward=(outward-axis*Vector3.Dot(outward,axis)).normalized;
                Vector3 around=Vector3.Cross(outward,axis);
                Vector3 nn=normals[i],tt=new Vector3(tangents[i].x,tangents[i].y,tangents[i].z),bb=Vector3.Cross(nn,tt)*tangents[i].w;
                position.Add(new Vector3(u[i],Mathf.Lerp(vFrom,vTo,s),0));sourceUv.Add(uv[i]);
                normal.Add(new Vector3(Vector3.Dot(nn,around),Vector3.Dot(nn,axis),Vector3.Dot(nn,outward)));
                tangent.Add(new Vector4(Vector3.Dot(tt,around),Vector3.Dot(tt,axis),Vector3.Dot(tt,outward),0));
                bitangent.Add(new Vector3(Vector3.Dot(bb,around),Vector3.Dot(bb,axis),Vector3.Dot(bb,outward)));
            }
            middle.Sort();float pole=middle[middle.Count/2]*.2f,scale=1/Mathf.Max(.0001f,largest*1.02f);
            for(int i=0;i<n;i++){var p=position[start+i];p.z=-(1.5f-radius[i]*scale);position[start+i]=p;}
            for(int i=0;i+2<triangles.Length;i+=3)
            {
                int a=triangles[i],b=triangles[i+1],c=triangles[i+2];
                // A fan round a closed tip has no meaningful angle; it lies outside every band sample.
                if(radius[a]<pole||radius[b]<pole||radius[c]<pole)continue;
                if(Mathf.Max(u[a],Mathf.Max(u[b],u[c]))-Mathf.Min(u[a],Mathf.Min(u[b],u[c]))<=.5f){indices.Add(start+a);indices.Add(start+b);indices.Add(start+c);continue;}
                // Across the angle seam: one copy unwrapped past 1 and one shifted below 0.
                for(int copy=0;copy<6;copy++)
                {
                    int k=copy%3==0?a:copy%3==1?b:c;var p=position[start+k];if(u[k]<.5f)p.x+=1;if(copy>=3)p.x-=1;
                    indices.Add(position.Count);position.Add(p);sourceUv.Add(sourceUv[start+k]);normal.Add(normal[start+k]);tangent.Add(tangent[start+k]);bitangent.Add(bitangent[start+k]);
                }
            }
        }
    }
}
#endif
