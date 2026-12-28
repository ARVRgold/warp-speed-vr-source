using System;
using Ashfall.Core;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    // 0.2.0 E1 generic pellets: one fixed ring pattern for every magazine-fed shotgun on the
    // generic SourceRifleDefinition path (and for host bot volleys). With pellets 8 and 3.5 degrees
    // it is exactly R23M1014Volley.DirectionsFor: ring angle 2*pi*i/n, even pellets at 0.4 radius.
    public static class R27PelletPattern
    {
        public const int MaximumPellets=8;
        public const float DefaultSpreadDegrees=3.5f;
        public static Float3[] Directions(Float3 forward,Float3 right,Float3 up,int pellets,float spreadDegrees,float spreadScale=1)
        {
            if(pellets<=1)return new[]{forward};
            if(pellets>MaximumPellets)pellets=MaximumPellets;
            if(float.IsNaN(spreadScale)||float.IsInfinity(spreadScale)||spreadScale<=0)spreadScale=1;
            var result=new Float3[pellets];double radiusFull=Math.Tan((double)spreadDegrees*spreadScale*Math.PI/180);
            for(int i=0;i<pellets;i++)
            {
                double angle=Math.PI*2*i/pellets,radius=radiusFull*(i%2==0?.4:1),x=Math.Cos(angle)*radius,y=Math.Sin(angle)*radius;
                double a=forward.X+right.X*x+up.X*y,b=forward.Y+right.Y*x+up.Y*y,c=forward.Z+right.Z*x+up.Z*y,length=Math.Sqrt(a*a+b*b+c*c);
                result[i]=length>1e-9?new Float3((float)(a/length),(float)(b/length),(float)(c/length)):forward;
            }
            return result;
        }
        // Basis from the forward ray alone (bots carry no muzzle frame): right = up x forward.
        public static Float3[] Directions(Float3 forward,int pellets,float spreadDegrees)
        {
            if(pellets<=1)return new[]{forward};
            double fl=Math.Sqrt((double)forward.X*forward.X+(double)forward.Y*forward.Y+(double)forward.Z*forward.Z);
            if(!(fl>1e-6))return new[]{forward};
            var f=new Float3((float)(forward.X/fl),(float)(forward.Y/fl),(float)(forward.Z/fl));
            double rx=f.Z,ry=0,rz=-f.X,rl=Math.Sqrt(rx*rx+rz*rz);
            if(rl<1e-4){rx=1;rz=0;rl=1;}
            var right=new Float3((float)(rx/rl),(float)(ry/rl),(float)(rz/rl));
            var up=new Float3(f.Y*right.Z-f.Z*right.Y,f.Z*right.X-f.X*right.Z,f.X*right.Y-f.Y*right.X);
            return Directions(f,right,up,pellets,spreadDegrees);
        }
    }
}
