using System;
using Ashfall.Core;

namespace Ashfall.Integration.Playable.Vehicles
{
    // Three chamfered octagons define a raked armour panel in metres. The renderer
    // joins their rings. The host clips against the same sloped faces and caps.
    internal struct R26ArmourPanel
    {
        internal readonly float X,Y,Z,W,H,D,Cut,Rake;
        internal R26ArmourPanel(float x,float y,float z,float w,float h,float d,float cut,float rake=0)
        { X=x; Y=y; Z=z; W=w/2; H=h/2; D=d/2; Cut=cut; Rake=rake; }

        internal float Entry(Float3 origin,Float3 dir,float range,float margin)
        {
            float x=origin.X-X,z=origin.Z-Z,y=origin.Y-Y-z*Rake;
            float lo=0,hi=range;
            float dy=dir.Y-dir.Z*Rake;
            if(!Slab(x,dir.X,W+margin,ref lo,ref hi)||!Slab(z,dir.Z,D+margin,ref lo,ref hi)||
               !Slab(y,dy,H+margin,ref lo,ref hi))return float.PositiveInfinity;
            // Ring scales at the keel, shoulder and crown. Each inclined face is one half-space.
            if(!Band(x,z,y,dir.X,dir.Z,dy,LowerSlope,1-LowerSlope*ShoulderLevel,margin,ref lo,ref hi) ||
               !Band(x,z,y,dir.X,dir.Z,dy,UpperSlope,1-UpperSlope*ShoulderLevel,margin,ref lo,ref hi))
                return float.PositiveInfinity;
            return lo;
        }
        internal const float KeelScale=.68f,CrownScale=.82f,ShoulderLevel=.20f;
        const float LowerSlope=(1-KeelScale)/(1+ShoulderLevel),UpperSlope=(CrownScale-1)/(1-ShoulderLevel);
        bool Band(float x,float z,float y,float dx,float dz,float dy,float slope,float intercept,float margin,ref float lo,ref float hi)
        {
            float scale=intercept+slope*y/H,rate=slope*dy/H,corner=W+D-Cut;
            return Pair(x,dx,W*scale+margin,W*rate,ref lo,ref hi)&&Pair(z,dz,D*scale+margin,D*rate,ref lo,ref hi)&&
                Pair(x+z,dx+dz,corner*scale+1.414214f*margin,corner*rate,ref lo,ref hi)&&
                Pair(x-z,dx-dz,corner*scale+1.414214f*margin,corner*rate,ref lo,ref hi);
        }
        static bool Pair(float p,float v,float radius,float rate,ref float lo,ref float hi)
        {return Plane(p-radius,v-rate,ref lo,ref hi)&&Plane(-p-radius,-v-rate,ref lo,ref hi);}
        internal static bool Plane(float p,float v,ref float lo,ref float hi)
        {
            if(Math.Abs(v)<.000001f)return p<=0;
            float t=-p/v;if(v<0)lo=Math.Max(lo,t);else hi=Math.Min(hi,t);return lo<=hi;
        }
        static bool Slab(float p,float v,float extent,ref float lo,ref float hi)
        {
            if(Math.Abs(v)<.000001f)return Math.Abs(p)<=extent;
            float a=(-extent-p)/v,b=(extent-p)/v;
            lo=Math.Max(lo,Math.Min(a,b)); hi=Math.Min(hi,Math.Max(a,b)); return lo<=hi;
        }
    }
    internal static class R26VehicleArmour
    {
        internal const float Torso=.55f,BikeEye=1.06f,TankEye=1.12f,HeliEye=1.43f;
        internal static readonly R26ArmourPanel[] Tank={
            new R26ArmourPanel(0,.01f,-.10f,2.34f,.70f,3.44f,.34f),
            new R26ArmourPanel(0,.04f,1.68f,2.16f,.40f,.84f,.22f,-.28f),
            new R26ArmourPanel(-1.18f,-.06f,0,.42f,.60f,4.05f,.15f),
            new R26ArmourPanel(1.18f,-.06f,0,.42f,.60f,4.05f,.15f)};
        internal static readonly R26ArmourPanel[] Turret={
            new R26ArmourPanel(-.55f,.62f,0,.39f,.56f,1.50f,.15f),
            new R26ArmourPanel(.55f,.62f,0,.39f,.56f,1.50f,.15f),
            new R26ArmourPanel(0,.59f,-.64f,1.20f,.53f,.24f,.08f),
            new R26ArmourPanel(0,.61f,.50f,1.12f,.52f,.24f,.08f),
            new R26ArmourPanel(-.32f,.70f,.84f,.32f,.61f,.74f,.12f,-.10f),
            new R26ArmourPanel(.32f,.70f,.84f,.32f,.61f,.74f,.12f,-.10f)};
        internal static readonly R26ArmourPanel[] Bike={
            new R26ArmourPanel(0,-.023f,-.76f,.28f,.23f,.68f,.09f),
            new R26ArmourPanel(0,.17f,-.12f,.42f,.24f,1.58f,.16f),
            new R26ArmourPanel(0,.55f,.70f,.72f,.46f,.58f,.18f,-.32f),
            new R26ArmourPanel(-.37f,.35f,.10f,.14f,.42f,.97f,.06f,.20f),
            new R26ArmourPanel(.37f,.35f,.10f,.14f,.42f,.97f,.06f,.20f)};
        internal static readonly HelicopterSkin HelicopterHull=new HelicopterSkin(.12f,24,
            new[]{-1.65f,-1.1f,-.35f,.8f,1.35f},new[]{.18f,.62f,.75f,.55f,.18f},new[]{.22f,.5f,.42f,.24f,.12f});
        internal static readonly HelicopterSkin HelicopterTail=new HelicopterSkin(.4f,12,
            new[]{-4.35f,-3.8f,-1.1f},new[]{.07f,.12f,.32f},new[]{.08f,.13f,.3f});

        // Clip against the triangles of each loft section. Using both planes of a
        // nonplanar quad keeps cover inside the skin when ring proportions change.
        internal sealed class HelicopterSkin
        {
            internal readonly float Y;
            internal readonly int Sides;
            internal readonly float[] Z,Width,Height;
            readonly SkinPlane[][] sections;
            struct SkinPlane
            {
                internal readonly Float3 Normal;
                internal readonly float Distance;
                internal SkinPlane(Float3 a,Float3 b,Float3 c)
                {
                    var u=new Float3(b.X-a.X,b.Y-a.Y,b.Z-a.Z);
                    var v=new Float3(c.X-a.X,c.Y-a.Y,c.Z-a.Z);
                    var n=new Float3(u.Y*v.Z-u.Z*v.Y,u.Z*v.X-u.X*v.Z,u.X*v.Y-u.Y*v.X);
                    float length=(float)Math.Sqrt(Dot(n,n));
                    Normal=new Float3(n.X/length,n.Y/length,n.Z/length);
                    Distance=Dot(Normal,a);
                }
            }
            internal HelicopterSkin(float y,int sides,float[] z,float[] width,float[] height)
            {
                Y=y;Sides=sides;Z=z;Width=width;Height=height;
                sections=new SkinPlane[z.Length-1][];
                for(int r=0;r<sections.Length;r++){
                    var planes=sections[r]=new SkinPlane[2*sides];
                    for(int i=0;i<sides;i++){
                        int next=(i+1)%sides;
                        var a=Corner(r,i);var b=Corner(r,next);var c=Corner(r+1,next);var d=Corner(r+1,i);
                        planes[2*i]=new SkinPlane(a,b,c);
                        planes[2*i+1]=new SkinPlane(a,c,d);
                    }
                }
            }
            Float3 Corner(int r,int i)
            {
                double a=i*2*Math.PI/Sides;
                return new Float3(Width[r]*(float)Math.Cos(a),Y+Height[r]*(float)Math.Sin(a),Z[r]);
            }
            static float Dot(Float3 a,Float3 b){return a.X*b.X+a.Y*b.Y+a.Z*b.Z;}
            internal float Entry(Float3 o,Float3 d,float range,float margin)
            {
                float best=float.PositiveInfinity;
                for(int r=0;r<sections.Length;r++){
                    float lo=0,hi=Math.Min(best,range);
                    if(!R26ArmourPanel.Plane(Z[r]-margin-o.Z,-d.Z,ref lo,ref hi)||
                        !R26ArmourPanel.Plane(o.Z-Z[r+1]-margin,d.Z,ref lo,ref hi))continue;
                    bool inside=true;
                    foreach(var p in sections[r]){
                        if(R26ArmourPanel.Plane(Dot(p.Normal,o)-p.Distance-margin,Dot(p.Normal,d),ref lo,ref hi))continue;
                        inside=false;break;
                    }
                    if(inside)best=lo;
                }
                return best;
            }
        }

        internal static float BikeBob(double time){return (float)Math.Sin(time*2)*.012f;}
        internal static float BikeRoll(float yaw,Float3 velocity)
        {
            double angle=yaw*Math.PI/180;
            return Clamp(-1.5f*(velocity.X*(float)Math.Cos(angle)-velocity.Z*(float)Math.Sin(angle)),12);
        }
        static float Clamp(float value,float max){return Math.Max(-max,Math.Min(max,value));}
        internal static Float3 AirframeUp(string kind,float yaw,Float3 velocity)
        {
            float bank=BikeRoll(yaw,velocity);
            double roll=(kind=="helicopter"?-Clamp(bank/10,1)*4:bank)*Math.PI/180;
            double pitch=kind=="helicopter"?Math.Min(1,Math.Sqrt(velocity.X*velocity.X+velocity.Z*velocity.Z)/18)*4*Math.PI/180:0;
            float c=(float)Math.Cos(roll);
            return new Float3(-(float)Math.Sin(roll),c*(float)Math.Cos(pitch),c*(float)Math.Sin(pitch));
        }
        // The visual and ray tests use identical twelve-sided conical sections.
        internal static readonly float[] GunZ={0,.27f,.37f,1.34f,1.42f,R25VehicleKinds.TankBarrelLength};
        internal static readonly float[] GunR={.142f,.142f,.102f,.076f,.115f,.10f};
        internal static readonly float[] CollarZ={.32f,.38f,.84f,.92f},CollarR={.116f,.13f,.13f,.102f};
        static readonly float[] DrumZ={-.25f,.25f},DrumR={.194f,.194f};
        static readonly float[] NX=new float[12],NY=new float[12];
        static readonly float Apothem=(float)Math.Cos(Math.PI/12);
        static R26VehicleArmour(){
            for(int i=0;i<12;i++){double a=(i+.5)*Math.PI/6;NX[i]=(float)Math.Cos(a);NY[i]=(float)Math.Sin(a);}
        }
        static float Tube(Float3 o,Float3 d,float[] z,float[] radius,float range,float margin)
        {
            float best=float.PositiveInfinity;
            for(int i=1;i<z.Length;i++){
                float lo=0,hi=Math.Min(best,range);
                if(!R26ArmourPanel.Plane(z[i-1]-margin-o.Z,-d.Z,ref lo,ref hi)||
                    !R26ArmourPanel.Plane(o.Z-z[i]-margin,d.Z,ref lo,ref hi))continue;
                float slope=Apothem*(radius[i]-radius[i-1])/(z[i]-z[i-1]);
                float extent=Apothem*radius[i-1]+(o.Z-z[i-1])*slope+margin;
                bool inside=true;
                for(int j=0;j<12&&inside;j++)inside=R26ArmourPanel.Plane(o.X*NX[j]+o.Y*NY[j]-extent,d.X*NX[j]+d.Y*NY[j]-slope*d.Z,ref lo,ref hi);
                if(inside)best=lo;
            }
            return best;
        }
        static Float3 GunFrame(Float3 v,float c,float s,float cp,float sp)
        {float z=v.X*s+v.Z*c;return new Float3(v.X*c-v.Z*s,v.Y*cp-z*sp,v.Y*sp+z*cp);}
        internal static Float3 TankTurretForward(float yaw,Float3 up)
        {
            var forward=R25VehicleKinds.AimDirection(yaw,0);
            if(up.Y<=0||up.Y>=.9999999f)return forward;
            // Keep the commanded horizontal bearing while traversing in the chassis plane.
            float y=-(up.X*forward.X+up.Z*forward.Z)/up.Y;
            float scale=1/(float)Math.Sqrt(1+y*y);
            return new Float3(forward.X*scale,y*scale,forward.Z*scale);
        }
        internal static Float3 TankPivot(float yaw,Float3 up)
        {
            if(up.Y<=0||up.Y>=.9999999f)up=new Float3(0,1,0);
            var forward=TankTurretForward(yaw,up);
            float h=R25VehicleKinds.TankMuzzleHeight,z=R25VehicleKinds.TankPivotForward;
            return new Float3(up.X*h+forward.X*z,up.Y*h+forward.Y*z,up.Z*h+forward.Z*z);
        }
        internal static float Ray(string kind,Float3 origin,Float3 unit,Float3 center,float yaw,float turretYaw,float range,float margin,float pitch,float lift,Float3 up)
        {
            var offset=new Float3(origin.X-center.X,origin.Y-center.Y,origin.Z-center.Z);
            if(kind!="tank"){
                var localOrigin=UndoAirframe(UndoYaw(offset,yaw),up);
                var localDirection=UndoAirframe(UndoYaw(unit,yaw),up);
                if(kind!="helicopter")return Trace(Bike,localOrigin,localDirection,range,margin);
                float hull=HelicopterHull.Entry(localOrigin,localDirection,range,margin);
                return Math.Min(hull,HelicopterTail.Entry(localOrigin,localDirection,Math.Min(range,hull),margin));
            }
            float t=Trace(Tank,UndoYaw(UndoBank(offset,up),yaw),UndoYaw(UndoBank(unit,up),yaw),range,margin);
            var turretForward=UndoBank(TankTurretForward(turretYaw,up),up);
            float deckYaw=R25VehicleKinds.AimYaw(turretForward);
            t=Math.Min(t,Trace(Turret,UndoYaw(UndoBank(offset,up),deckYaw),UndoYaw(UndoBank(unit,up),deckYaw),Math.Min(t,range),margin));
            double a=turretYaw*Math.PI/180,b=pitch*Math.PI/180;
            float c=(float)Math.Cos(a),s=(float)Math.Sin(a),cp=(float)Math.Cos(b),sp=(float)Math.Sin(b);
            var pivot=TankPivot(turretYaw,up);
            pivot=new Float3(offset.X-pivot.X,offset.Y-pivot.Y-lift,offset.Z-pivot.Z);
            var o=GunFrame(pivot,c,s,cp,sp);var d=GunFrame(unit,c,s,cp,sp);
            float end=Math.Min(t,range),x=o.X+d.X*end,y=o.Y+d.Y*end,z=o.Z+d.Z*end;
            if(Math.Min(o.X,x)>.26f+margin||Math.Max(o.X,x)<-.26f-margin||Math.Min(o.Y,y)>.20f+margin||
                Math.Max(o.Y,y)<-.20f-margin||Math.Min(o.Z,z)>R25VehicleKinds.TankBarrelLength+margin||Math.Max(o.Z,z)<-.20f-margin)return t;
            t=Math.Min(t,Tube(o,d,GunZ,GunR,end,margin));
            t=Math.Min(t,Tube(o,d,CollarZ,CollarR,Math.Min(t,range),margin));
            return Math.Min(t,Tube(new Float3(-o.Z,o.Y,o.X),new Float3(-d.Z,d.Y,d.X),DrumZ,DrumR,Math.Min(t,range),margin));
        }
        static Float3 UndoBank(Float3 v,Float3 up)
        {
            if(up.Y<=0||up.Y>=.9999999f)return v;
            // Shortest rotation from the chassis normal to world up.
            float dot=(up.X*v.X+up.Z*v.Z)/(1+up.Y);
            return new Float3(v.X-up.X*(v.Y+dot),v.Y*up.Y+v.X*up.X+v.Z*up.Z,v.Z-up.Z*(v.Y+dot));
        }
        static Float3 UndoAirframe(Float3 v,Float3 up)
        {
            if(up.Y<=0||up.Y>=.9999999f)return v;
            // Airframe up is yaw-local. Unity applies the local roll before pitch.
            float cr=(float)Math.Sqrt(up.Y*up.Y+up.Z*up.Z),sr=-up.X;
            float cp=up.Y/cr,sp=up.Z/cr,y=v.Y*cp+v.Z*sp;
            return new Float3(cr*v.X+sr*y,cr*y-sr*v.X,cp*v.Z-sp*v.Y);
        }
        static Float3 UndoYaw(Float3 v,float yaw)
        {
            double a=yaw*Math.PI/180;float c=(float)Math.Cos(a),s=(float)Math.Sin(a);
            return new Float3(c*v.X-s*v.Z,v.Y,s*v.X+c*v.Z);
        }
        static float Trace(R26ArmourPanel[] panels,Float3 o,Float3 d,float range,float margin)
        {
            float best=float.PositiveInfinity;
            foreach(var panel in panels)best=Math.Min(best,panel.Entry(o,d,Math.Min(best,range),margin));
            return best;
        }
    }
}
