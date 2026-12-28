using System;
using System.Globalization;
using System.Security.Cryptography;
using System.Text;
using Ashfall.Core;
using Ashfall.Integration.Playable.Match;

namespace Ashfall.Integration.Playable.Vehicles
{
    static class R26CatalogVehicles
    {
        internal const int RoomLimit=16;
        internal const double IdleSeconds=120;
        const string Prefix="cv/";
        static readonly float[] Turns={0,35,-35,70,-70,110,-110,180};

        internal static bool IsCatalogId(string id){return id.StartsWith(Prefix,StringComparison.Ordinal);}
        internal static string Id(string actor,long token)
        {
            using(var hash=SHA256.Create())
            {
                var bytes=hash.ComputeHash(Encoding.UTF8.GetBytes(actor+"/"+token.ToString(CultureInfo.InvariantCulture)));
                return Prefix+BitConverter.ToString(bytes,0,12).Replace("-","");
            }
        }

        internal static bool Allowed(string kind,R24PlayableMatchRules rules)
        {
            return R25VehicleKinds.Valid(kind)&&(rules==null||rules.Vehicles&&
                (kind!="tank"||rules.Tanks)&&(kind!="helicopter"||rules.Helicopters));
        }

        internal static float Radius(string kind){return kind=="helicopter"?4f:kind=="tank"?2.7f:1.3f;}
        internal static bool Overlaps(Float3 a,Float3 b,float radius)
        {
            float x=a.X-b.X,z=a.Z-b.Z;
            return Math.Abs(a.Y-b.Y)<3&&x*x+z*z<radius*radius;
        }

        internal static bool TryPlace(string kind,Float3 feet,Float3 head,Float3 desired,
            Func<string,Float3,float,Float3?> ground,Func<Float3,Float3,bool> clear,Func<Float3,bool> available,
            out Float3 at,out float yaw)
        {
            at=new Float3();yaw=0;
            if(!feet.IsFinite||!head.IsFinite||!desired.IsFinite||ground==null||clear==null)return false;
            float dx=desired.X-feet.X,dz=desired.Z-feet.Z;
            if(dx*dx+dz*dz<.25f||dx*dx+dz*dz>9||Math.Abs(desired.Y-feet.Y)>2)return false;
            float heading=R25VehicleKinds.AimYaw(new Float3(dx,0,dz));
            float distance=kind=="helicopter"?8f:kind=="tank"?6f:3.2f;
            for(int ring=0;ring<2;ring++,distance+=2.5f)
            {
                foreach(float turn in Turns)
                {
                    yaw=(heading+turn+360)%360;
                    var direction=R25VehicleKinds.AimDirection(yaw,0);
                    var candidate=new Float3(feet.X+distance*direction.X,feet.Y,feet.Z+distance*direction.Z);
                    var floor=ground(kind,candidate,yaw);
                    if(!floor.HasValue||!floor.Value.IsFinite||Math.Abs(floor.Value.Y-feet.Y)>2.5f)continue;
                    var point=new Float3(floor.Value.X,floor.Value.Y+(kind=="helicopter"?.65f:.55f),floor.Value.Z);
                    if(!clear(head,new Float3(point.X,point.Y+.35f,point.Z))||!available(point))continue;
                    at=point;return true;
                }
            }
            return false;
        }
    }
}
