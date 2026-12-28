#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
namespace Ashfall.Integration.Playable.Vehicles
{
    internal static class R26VehicleCockpits
    {
        // One hard-edged mesh for all plates on each independently moving assembly.
        static void Armour(Transform parent,string name,R26ArmourPanel[] panels,Material finish,float yOffset=0)
        {
            var vertices=new List<Vector3>();var faces=new List<int>();
            foreach(var p in panels){
                float w=p.W,d=p.D,k=p.Cut;
                var x=new[]{-w+k,w-k,w,w,w-k,-w+k,-w,-w};
                var z=new[]{-d,-d,-d+k,d-k,d,d,d-k,-d+k};
                var top=new Vector3[8];var low=new Vector3[8];var shoulder=new Vector3[8];
                for(int j=0;j<8;j++){
                    top[j]=Corner(p,x[j],z[j],R26ArmourPanel.CrownScale,1,yOffset);
                    low[j]=Corner(p,x[j],z[j],R26ArmourPanel.KeelScale,-1,yOffset);
                    shoulder[j]=Corner(p,x[j],z[j],1,R26ArmourPanel.ShoulderLevel,yOffset);
                }
                for(int j=0;j<8;j++){
                    int n=(j+1)%8;
                    Quad(vertices,faces,low[j],shoulder[j],shoulder[n],low[n]);
                    Quad(vertices,faces,shoulder[j],top[j],top[n],shoulder[n]);
                }
                int cap=vertices.Count;vertices.AddRange(low);vertices.AddRange(top);
                for(int j=1;j<7;j++)faces.AddRange(new[]{cap,cap+j,cap+j+1,cap+8,cap+9+j,cap+8+j});
            }
            var mesh=new Mesh{name=name};mesh.SetVertices(vertices);var colours=new Color[vertices.Count];for(int i=0;i<colours.Length;i++)colours[i]=SpeedRidePaint.Livery;mesh.colors=colours;mesh.SetTriangles(faces,0);mesh.RecalculateNormals();mesh.RecalculateBounds();
            var go=new GameObject(name);go.transform.SetParent(parent,false);go.AddComponent<MeshFilter>().sharedMesh=mesh;go.AddComponent<MeshRenderer>().sharedMaterial=finish;
        }
        static Vector3 Corner(R26ArmourPanel p,float x,float z,float scale,float level,float offset)
        {return new Vector3(p.X+x*scale,p.Y+offset+p.H*level+p.Rake*z*scale,p.Z+z*scale);}
        static void Quad(List<Vector3> vertices,List<int> faces,Vector3 a,Vector3 b,Vector3 c,Vector3 d)
        {
            int i=vertices.Count;vertices.Add(a);vertices.Add(b);vertices.Add(c);vertices.Add(d);
            faces.AddRange(new[]{i,i+1,i+2,i,i+2,i+3});
        }
        internal static void Tank(Transform root,Transform turret,Transform carriage,Transform pivot,Material paint,Material turretPaint,Material steel,Material dark)
        {
            Armour(root,"Stepped hull and track shoulders",R26VehicleArmour.Tank,paint);
            Armour(turret,"Open cupola and split turret cheeks",R26VehicleArmour.Turret,turretPaint,-turret.localPosition.y);
            var fittings=new R25VehicleMesh();var sights=new R25VehicleMesh();
            for(int side=-1;side<=1;side+=2){
                // Axle caps remain coaxial with the rotating drum at every elevation.
                fittings.Loft(new Vector3(side*.264f,0,0),Quaternion.Euler(0,90,0),new[]{-.043f,.043f},new[]{.12f,.12f},new[]{.12f,.12f},2,12);
                for(int i=0;i<3;i++)sights.Plate(new Vector3(side*.55f,.46f,-.32f+.19f*i),new Vector3(.18f,.055f,.14f),Quaternion.identity);
            }
            sights.Attach(turret,"Cupola sight blocks",dark);fittings.Attach(carriage,"Trunnion caps",steel);
            var carrier=new R25VehicleMesh();carrier.Paint=SpeedRidePaint.Second;
            for(int side=-1;side<=1;side+=2){
                carrier.Plate(new Vector3(side*.29f,-.15f,0),new Vector3(.10f,.40f,.40f),Quaternion.identity);
            }
            carrier.Attach(carriage,"Moving fork",paint);
            var gun=new R25VehicleMesh();gun.Paint=SpeedRidePaint.Bone;
            gun.Loft(Vector3.zero,Quaternion.Euler(0,90,0),new[]{-.25f,.25f},new[]{.194f,.194f},new[]{.194f,.194f},2,12);
            gun.Loft(Vector3.zero,Quaternion.identity,R26VehicleArmour.GunZ,R26VehicleArmour.GunR,R26VehicleArmour.GunR,2,12);
            gun.Attach(pivot,"Rolling drum, gun tube and brake",paint);
            var sleeve=new R25VehicleMesh();
            sleeve.Loft(Vector3.zero,Quaternion.identity,R26VehicleArmour.CollarZ,R26VehicleArmour.CollarR,R26VehicleArmour.CollarR,2,12);
            for(int side=-1;side<=1;side+=2)for(int j=0;j<3;j++)
                sleeve.Plate(new Vector3(side*.108f,0,1.46f+j*.075f),new Vector3(.012f,.087f,.044f),Quaternion.identity);
            sleeve.Attach(pivot,"Insulated collar and vent inserts",dark);
        }
        internal static void Bike(Transform root,Transform cowl,Material shell,Material accent,Material light)
        {
            Armour(root,"Split rider fairing and raked nose shield",R26VehicleArmour.Bike,shell);
            var details=new R25VehicleMesh();details.Paint=new Color(.22f,.28f,.30f);
            for(int side=-1;side<=1;side+=2){
                details.Plate(new Vector3(side*.255f,-.08f,.12f),new Vector3(.21f,.055f,.37f),Quaternion.identity);
                for(int j=0;j<4;j++)details.Plate(new Vector3(side*.444f,.34f+j*.012f,-.20f+j*.13f),new Vector3(.019f,.114f,.051f),Quaternion.Euler(-19,0,0));
                details.Tube(new[]{new Vector3(side*.42f,.29f,-.28f),new Vector3(side*.28f,-.095f,-.02f),new Vector3(side*.28f,-.095f,.26f)},.025f,6);
            }
            details.Attach(root,"Vented cheek inserts and boot rests",shell);
            var livery=new R25VehicleMesh();
            for(int side=-1;side<=1;side+=2){
                livery.Tube(new[]{new Vector3(side*.309f,.62f,.97f),new Vector3(side*.357f,.66f,.79f),new Vector3(side*.338f,.71f,.58f)},.024f,6);
                livery.Tube(new[]{new Vector3(side*.414f,.45f,-.30f),new Vector3(side*.438f,.49f,-.13f),new Vector3(side*.437f,.56f,.23f)},.019f,6);
            }
            livery.Attach(root,"Twin pinstripes and cowl guards",accent);
            var dash=new R25VehicleMesh();
            dash.Plate(new Vector3(0,.75f,.451f),new Vector3(.28f,.11f,.02f),Quaternion.Euler(24,0,0));
            for(int i=0;i<5;i++)dash.Plate(new Vector3(-.08f+i*.04f,.765f,.434f),new Vector3(.022f,.021f,.012f),Quaternion.identity);
            dash.Attach(cowl,"Recessed instrument telltales",light);
        }
    }
    public sealed partial class R25ArmourPresentation
    {
        Transform carriage,liftPost;
        Vector3 carriageRest;
        void BuildGunCarriage()
        {
            carriageRest=gunPivot.localPosition;
            carriage=new GameObject("Suspended trunnion carriage").transform;
            carriage.SetParent(turret,false);carriage.localPosition=carriageRest;
            gunPivot.SetParent(carriage,false);gunPivot.localPosition=Vector3.zero;
            R26VehicleCockpits.Tank(hull,turret,carriage,gunPivot,paint,turretPaint,edge,dark);
            var posts=new R25VehicleMesh();
            for(int side=-1;side<=1;side+=2)posts.Plate(new Vector3(side*.30f,.5f,0),new Vector3(.20f,1,.38f),Quaternion.identity);
            liftPost=posts.Attach(turret,"Telescoping trunnion guides",edge).transform;
            liftPost.localPosition=carriageRest-Vector3.up*.24f;liftPost.localScale=new Vector3(1,.24f,1);
        }
        internal float RequiredGunLift(Vector3 direction)
        {
            // Project each banked chassis section onto the gun corridor. Uphill
            // track shoulders only raise the carriage when the tube sweeps over them.
            Vector3 up=hull.up,forward=Vector3.ProjectOnPlane(direction,Vector3.up).normalized;
            if(up.y>.9999f)return 0;
            var pivot=R26VehicleArmour.TankPivot(R25VehicleKinds.AimYaw(new Ashfall.Core.Float3(direction.x,direction.y,direction.z)),ChassisUp);
            Vector3 side=Vector3.Cross(Vector3.up,forward);
            Vector3 right=hull.right,front=hull.forward;
            Vector3 localSide=new Vector3(Mathf.Abs(Vector3.Dot(side,right)),Mathf.Abs(Vector3.Dot(side,up)),Mathf.Abs(Vector3.Dot(side,front)));
            Vector3 localRun=new Vector3(Mathf.Abs(Vector3.Dot(forward,right)),Mathf.Abs(Vector3.Dot(forward,up)),Mathf.Abs(Vector3.Dot(forward,front)));
            Vector3 localHeight=new Vector3(Mathf.Abs(right.y),up.y,Mathf.Abs(front.y));
            float lift=0,run=Vector3.Dot(direction,forward);
            foreach(var panel in R26VehicleArmour.Tank){
                Vector3 extent=new Vector3(panel.W+.08f,panel.H+Mathf.Abs(panel.Rake)*panel.D+.09f,panel.D+.10f);
                Vector3 at=right*panel.X+up*panel.Y+front*panel.Z-new Vector3(pivot.X,pivot.Y,pivot.Z);
                if(Mathf.Abs(Vector3.Dot(at,side))>Vector3.Dot(extent,localSide)+.20f)continue;
                float z=Vector3.Dot(at,forward),span=Vector3.Dot(extent,localRun)+.15f;
                float near=Mathf.Max(0,(z-span)/run);
                float far=Mathf.Min(R25VehicleKinds.TankBarrelLength,(z+span)/run);
                if(far<near)continue;
                float roof=at.y+Vector3.Dot(extent,localHeight);
                float axis=direction.y*(direction.y<0?far:near);
                lift=Mathf.Max(lift,roof+.17f-axis);
            }
            return lift;
        }
        internal Ashfall.Core.Float3 ChassisUp {get{var v=hull.up;return new Ashfall.Core.Float3(v.x,v.y,v.z);}}
        void PoseGunCarriage(float pitch)
        {
            // Traverse with the deck while the barrel keeps its world aim.
            gunPivot.rotation=Quaternion.Euler(-pitch,tankGunYaw,0);
            float lift=RequiredGunLift(gunPivot.forward);
            Vector3 liftDirection=turret.InverseTransformDirection(Vector3.up);
            carriage.localPosition=carriageRest+liftDirection*lift;
            liftPost.localRotation=Quaternion.FromToRotation(Vector3.up,liftDirection);
            liftPost.localPosition=carriageRest-liftDirection*.24f;
            liftPost.localScale=new Vector3(1,.24f+lift,1);
            float recoil=fired>0?Mathf.Max(0,.1f-(Time.unscaledTime-shotTime))*1.2f:0;
            gunPivot.localPosition=gunPivot.localRotation*Vector3.back*recoil;
        }
    }
}
#endif
