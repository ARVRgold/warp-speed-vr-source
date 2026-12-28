using System;
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Modules.Flight;
namespace Ashfall.Integration.Playable.JumpPads
{
    public sealed class R23SourcePad
    {
        public readonly LaunchPad Pad;public readonly double Radius;public readonly bool Tilted;
        public R23SourcePad(string id,Float3 center,Float3 normal,double radius,float speed,bool tilted)
            :this(id,center,normal,radius,speed,tilted,null){}
        internal readonly R26PadStrip Strip;
        internal R23SourcePad(string id,Float3 center,Float3 normal,double radius,float speed,bool tilted,R26PadStrip strip)
        {Pad=new LaunchPad(id,center,normal,(float)radius,speed);Radius=radius;Tilted=tilted;Strip=strip;}
    }
    // Current map_semantics_r14.gd rounded witness search. No enlarged volume or projected feet.
    public static class R23PadContactMath
    {
        static Float3 Add(Float3 a,Float3 b){return new Float3(a.X+b.X,a.Y+b.Y,a.Z+b.Z);}
        static Float3 Sub(Float3 a,Float3 b){return new Float3(a.X-b.X,a.Y-b.Y,a.Z-b.Z);}
        static Float3 Mul(Float3 a,float k){return new Float3(a.X*k,a.Y*k,a.Z*k);}
        static float Dot(Float3 a,Float3 b){return a.X*b.X+a.Y*b.Y+a.Z*b.Z;}
        static double Clamp(double x,double lo,double hi){return Math.Max(lo,Math.Min(hi,x));}
        static bool Finite(double x){return !Double.IsNaN(x)&&!Double.IsInfinity(x);}
        static uint Bits(float x){return BitConverter.ToUInt32(BitConverter.GetBytes(x),0);}
        static float Value(uint bits){return BitConverter.ToSingle(BitConverter.GetBytes(bits),0);}
        public static bool Contains(Float3 center,Float3 normal,double radius,Float3 point)
        {
            if(!point.IsFinite||!center.IsFinite||!normal.IsFinite||!Finite(radius)||radius<=0)return false;
            Float3 delta=Sub(point,center);float signed=Dot(delta,normal);Float3 lateral=Sub(delta,Mul(normal,signed));
            return (double)signed>=-.28&&(double)signed<=.75&&(double)Dot(lateral,lateral)<=radius*radius;
        }
        static bool Bounds(Float3 p,Float3 a,Float3 b)
        {return p.IsFinite&&p.X>=Math.Min(a.X,b.X)&&p.X<=Math.Max(a.X,b.X)&&p.Y>=Math.Min(a.Y,b.Y)&&p.Y<=Math.Max(a.Y,b.Y)&&p.Z>=Math.Min(a.Z,b.Z)&&p.Z<=Math.Max(a.Z,b.Z);}
        public static bool TrySwept(Float3 center,Float3 normal,double radius,Float3 start,Float3 end,out Float3 contact)
        {
            contact=new Float3();if(!center.IsFinite||!normal.IsFinite||!start.IsFinite||!end.IsFinite||!Finite(radius)||radius<=0)return false;
            Float3 motion=Sub(end,start);float length2=Dot(motion,motion);
            if(length2>=.000001f)
            {
                Float3 legacy=Add(start,Mul(motion,(float)Clamp(Dot(Sub(center,start),motion)/length2,0,1)));
                if(Contains(center,normal,radius,legacy)){contact=legacy;return true;}
            }
            float reach=(float)(radius+.76);
            if(center.X<Math.Min(start.X,end.X)-reach||center.X>Math.Max(start.X,end.X)+reach||center.Y<Math.Min(start.Y,end.Y)-reach||center.Y>Math.Max(start.Y,end.Y)+reach||center.Z<Math.Min(start.Z,end.Z)-reach||center.Z>Math.Max(start.Z,end.Z)+reach)return false;
            double dx=(double)start.X-center.X,dy=(double)start.Y-center.Y,dz=(double)start.Z-center.Z,mx=(double)end.X-start.X,my=(double)end.Y-start.Y,mz=(double)end.Z-start.Z;
            double h=dx*normal.X+dy*normal.Y+dz*normal.Z,dh=mx*normal.X+my*normal.Y+mz*normal.Z,low=0,high=1;
            if(dh!=0){double a=(-.28-h)/dh,b=(.75-h)/dh;low=Math.Max(low,Math.Min(a,b));high=Math.Min(high,Math.Max(a,b));}
            else if(h<-.28||h>.75){low=1;high=0;}
            double rx=dx-normal.X*h,ry=dy-normal.Y*h,rz=dz-normal.Z*h,vx=mx-normal.X*dh,vy=my-normal.Y*dh,vz=mz-normal.Z*dh;
            double aa=vx*vx+vy*vy+vz*vz,closest=aa>0?-(rx*vx+ry*vy+rz*vz)/aa:.5;
            var seeds=new List<double>{.5,0,1,Clamp(closest,0,1)};
            if(low<=high)
            {
                seeds.Add(Clamp(closest,low,high));seeds.Add((low+high)*.5);seeds.Add(low);seeds.Add(high);
                if(aa>0)
                {
                    double x=rx+vx*closest,y=ry+vy*closest,z=rz+vz*closest,room=radius*radius-(x*x+y*y+z*z);
                    if(room>=0){double width=Math.Sqrt(room/aa),enter=Math.Max(low,closest-width),leave=Math.Min(high,closest+width);if(enter<=leave){seeds.Add((enter+leave)*.5);seeds.Add(enter);seeds.Add(leave);}}
                }
            }
            var times=new List<double>();var seen=new HashSet<double>();int[] steps={0,-1,1,-2,2,-3,3,-4,4,-8,8,-16,16,-32,32,-64,64};
            foreach(double seed in seeds)
            {
                if(!Finite(seed)||seed<0||seed>1)continue;if(seen.Add(seed))times.Add(seed);long bits=Bits((float)seed);
                foreach(int step in steps){long adjacent=bits+step;if(adjacent<0||adjacent>1065353216)continue;double t=Value((uint)adjacent);if(seen.Add(t))times.Add(t);}
            }
            double[] coordinateSteps={-4,-2,-1,-.5,-.25,.25,.5,1,2,4};
            foreach(double seed in seeds)
            {
                if(!Finite(seed)||seed<0||seed>1)continue;
                var quantized=new Float3((float)(start.X+mx*seed),(float)(start.Y+my*seed),(float)(start.Z+mz*seed));
                double[] componentMotion={mx,my,mz};float[] coordinates={quantized.X,quantized.Y,quantized.Z};
                for(int axis=0;axis<3;axis++)
                {
                    if(componentMotion[axis]==0)continue;float component=coordinates[axis];uint raw=Bits(component);float neighbor=Value(raw==0||raw==2147483648?1:raw+1);
                    double dt=Math.Abs((double)neighbor-component)/Math.Abs(componentMotion[axis]);if(!Finite(dt))continue;
                    foreach(double step in coordinateSteps){double t=seed+step*dt;if(Finite(t)&&t>=0&&t<=1&&seen.Add(t))times.Add(t);}
                }
            }
            Float3 reverse=Sub(start,end);
            foreach(double t in times)
            {
                Float3[] points={Add(start,Mul(motion,(float)t)),Add(end,Mul(reverse,(float)(1-t))),Add(Mul(start,(float)(1-t)),Mul(end,(float)t)),new Float3((float)(start.X+mx*t),(float)(start.Y+my*t),(float)(start.Z+mz*t))};
                foreach(var point in points)if(Bounds(point,start,end)&&Contains(center,normal,radius,point)){contact=point;return true;}
            }
            return false;
        }
    }
    public sealed class R23PadContacts
    {
        readonly R23SourcePad[] pads;
        readonly bool[] latched;
        readonly float[] linkedSeconds;
        Float3 previous;
        bool hasPrevious;
        double lastNow=-1;
        public float LinkedFlightSeconds {get;private set;}
        public string LastPadId {get;private set;}public Float3 LastContact {get;private set;}public Float3 LastPadCenter {get;private set;}

        public R23PadContacts(R23SourcePad[] pads)
        {
            if(pads==null)throw new ArgumentNullException("pads");
            this.pads=(R23SourcePad[])pads.Clone();latched=new bool[pads.Length];linkedSeconds=new float[pads.Length];
            for(int i=0;i<pads.Length;i++)linkedSeconds[i]=TimeToAlignedPad(i);
            LinkedFlightSeconds=.3f;
        }
        float TimeToAlignedPad(int index)
        {
            var source=pads[index];if(!source.Tilted||source.Strip!=null)return .3f;
            var n=source.Pad.Normal;float nearest=float.MaxValue;
            foreach(var next in pads)
            {
                if(next==source||next.Strip!=null)continue;
                var c=source.Pad.Center;var target=next.Pad.Center;
                float x=target.X-c.X,y=target.Y-c.Y,z=target.Z-c.Z;
                float along=x*n.X+y*n.Y+z*n.Z;
                if(along<=source.Radius+next.Radius||along>=nearest||along>source.Pad.Speed*1.2f)continue;
                x-=along*n.X;y-=along*n.Y;z-=along*n.Z;
                if(x*x+y*y+z*z<next.Radius*next.Radius*.25)nearest=along;
            }
            return nearest==float.MaxValue?.3f:Math.Max(.3f,nearest/source.Pad.Speed+.04f);
        }
        public void ResetContacts(){hasPrevious=false;Array.Clear(latched,0,latched.Length);LinkedFlightSeconds=.3f;}

        // Clip the swept body sample to a finite cylinder oriented along the actual launch face.
        // A scaled pad scales its contact thickness. Upright body samples reach tilted faces
        // before the feet clip the backing. The contact ray stays in the local surface column.
        static bool Contact(R23SourcePad row,Float3 from,Float3 to,float margin,Func<Float3,Float3,bool> clear,out Float3 contact)
        {
            if(row.Strip!=null)return row.Strip.Contact(row.Pad.Center,from,to,margin,clear,out contact);
            contact=new Float3();var c=row.Pad.Center;var n=row.Pad.Normal;
            double radius=row.Radius+.16+margin,scale=Math.Max(1,Math.Min(3,row.Radius/1.3));
            double reach=radius+1.7*scale+.9+margin;
            if(c.X<Math.Min(from.X,to.X)-reach||c.X>Math.Max(from.X,to.X)+reach||
                c.Y<Math.Min(from.Y,to.Y)-reach||c.Y>Math.Max(from.Y,to.Y)+reach||
                c.Z<Math.Min(from.Z,to.Z)-reach||c.Z>Math.Max(from.Z,to.Z)+reach)return false;
            double below=-.28*scale-margin,above=.75*scale+margin;
            double mx=to.X-from.X,my=to.Y-from.Y,mz=to.Z-from.Z;
            double dh=mx*n.X+my*n.Y+mz*n.Z,vx=mx-dh*n.X,vy=my-dh*n.Y,vz=mz-dh*n.Z;
            double aa=vx*vx+vy*vy+vz*vz;
            int samples=n.Y<.985f?3:1;
            for(int i=0;i<samples;i++)
            {
                double x=from.X-c.X,y=from.Y+i*.45-c.Y,z=from.Z-c.Z;
                double h=x*n.X+y*n.Y+z*n.Z,lo=0,hi=1;
                if(Math.Abs(dh)<1e-8){if(h<below||h>above)continue;}
                else{double a=(below-h)/dh,b=(above-h)/dh;lo=Math.Max(lo,Math.Min(a,b));hi=Math.Min(hi,Math.Max(a,b));}
                x-=h*n.X;y-=h*n.Y;z-=h*n.Z;
                double bproj=x*vx+y*vy+z*vz,cc=x*x+y*y+z*z-radius*radius;
                if(aa<1e-12){if(cc>0)continue;}
                else{double disc=bproj*bproj-aa*cc;if(disc<0)continue;double root=Math.Sqrt(disc);lo=Math.Max(lo,(-bproj-root)/aa);hi=Math.Min(hi,(-bproj+root)/aa);}
                if(lo>hi)continue;
                // Prefer the current position whenever the sample still overlaps.
                double t=hi,height=h+t*dh;
                contact=new Float3((float)(from.X+t*mx),(float)(from.Y+i*.45+t*my),(float)(from.Z+t*mz));
                float d=(float)(.12-height);
                var face=new Float3(contact.X+n.X*d,contact.Y+n.Y*d,contact.Z+n.Z*d);
                if(clear!=null)
                {
                    var end=new Float3(contact.X+n.X*.12f,contact.Y+n.Y*.12f,contact.Z+n.Z*.12f);
                    if(!clear(face,end))continue;
                }
                return true;
            }
            return false;
        }
        public bool TryLaunch(Float3 feet,double now,bool ready,bool climbing,bool mantling,bool ghost,Func<Float3,Float3,bool> clearContact,Func<Float3,float,bool> launch)
        {
            if(!feet.IsFinite||Double.IsNaN(now)||Double.IsInfinity(now)||now<0||now<lastNow||clearContact==null||launch==null)return false;
            lastNow=now;
            if(!ready||ghost||climbing||mantling){hasPrevious=false;return false;}
            Float3 from=hasPrevious?previous:feet;previous=feet;hasPrevious=true;
            float dx=feet.X-from.X,dy=feet.Y-from.Y,dz=feet.Z-from.Z;
            if(dx*dx+dy*dy+dz*dz>225)from=feet;
            for(int i=0;i<pads.Length;i++)
            {
                var row=pads[i];Float3 contact;
                if(latched[i]){latched[i]=Contact(row,feet,feet,.2f,null,out contact);continue;}
                if(!Contact(row,from,feet,0,clearContact,out contact))continue;
                var n=row.Pad.Normal;
                LinkedFlightSeconds=linkedSeconds[i];
                if(!launch(n,row.Pad.Speed)){LinkedFlightSeconds=.3f;continue;}
                LinkedFlightSeconds=.3f;latched[i]=true;LastPadId=row.Pad.Id;LastContact=contact;LastPadCenter=row.Pad.Center;return true;
            }
            return false;
        }
    }

    // Wide horizontal pad footprint. Its launch vector is independent of the deck plane.
    internal sealed class R26PadStrip
    {
        readonly double sideX, sideZ, halfWidth, halfDepth;

        internal R26PadStrip(Float3 tangent, double width, double depth)
        {
            double length=Math.Sqrt((double)tangent.X*tangent.X+(double)tangent.Z*tangent.Z);
            if(!tangent.IsFinite||length<.9||Math.Abs(tangent.Y)>.01||
                !(width>0&&width<=100&&depth>0&&depth<=100))throw new ArgumentException("pad strip");
            sideX=tangent.X/length;sideZ=tangent.Z/length;halfWidth=width*.5;halfDepth=depth*.5;
        }

        static bool Clip(double start,double motion,double low,double high,ref double enter,ref double exit)
        {
            if(Math.Abs(motion)<1e-8)return start>=low&&start<=high;
            double a=(low-start)/motion,b=(high-start)/motion;
            enter=Math.Max(enter,Math.Min(a,b));exit=Math.Min(exit,Math.Max(a,b));
            return enter<=exit;
        }

        internal bool Contact(Float3 center,Float3 from,Float3 to,float margin,Func<Float3,Float3,bool> clear,out Float3 contact)
        {
            contact=new Float3();
            double x=from.X-center.X,y=from.Y-center.Y,z=from.Z-center.Z;
            double dx=to.X-from.X,dy=to.Y-from.Y,dz=to.Z-from.Z;
            double enter=0,exit=1,w=halfWidth+margin,d=halfDepth+margin;
            if(!Clip(y,dy,-.03-margin,.32+margin,ref enter,ref exit)||
                !Clip(x*sideX+z*sideZ,dx*sideX+dz*sideZ,-w,w,ref enter,ref exit)||
                !Clip(z*sideX-x*sideZ,dz*sideX-dx*sideZ,-d,d,ref enter,ref exit))return false;
            contact=new Float3((float)(from.X+exit*dx),(float)(from.Y+exit*dy),(float)(from.Z+exit*dz));
            if(clear==null)return true;
            var face=new Float3(contact.X,center.Y+.02f,contact.Z);
            var body=new Float3(contact.X,contact.Y+.12f,contact.Z);
            return clear(face,body);
        }
    }
}
