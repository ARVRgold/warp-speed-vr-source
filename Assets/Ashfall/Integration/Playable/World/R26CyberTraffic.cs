using System;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.World
{
    // Ambient street traffic from Cyber Bird's city_life_r5.gd. Poses depend only
    // on lane, slot and the existing room clock, so joining requires no car packets.
    [DefaultExecutionOrder(-250)]
    public sealed class R26CyberTraffic : MonoBehaviour
    {
        static readonly float[] Radii={352.7f,349.8f,266.2f,261.8f,90.2f,85.8f};
        static readonly int[] Counts={14,14,12,12,6,6};
        readonly Mesh[] models=new Mesh[3];
        readonly MeshRenderer[] cars=new MeshRenderer[64];
        readonly R26CyberCar[] bodies=new R26CyberCar[64];
        internal static R26CyberTraffic Active {get; private set;}
        internal R26CyberCar Car(byte id){return id>0&&id<=bodies.Length?bodies[id-1]:null;}
        internal bool WithinReach {get;private set;}
        void OnEnable(){Active=this;}
        void OnDisable(){if(Active==this)Active=null;}
        Camera eye;
        Material paint;
        R23PlayableLoop loop;

        internal void Initialize(Camera camera){eye=camera;}
        void Start()
        {
            loop=GetComponentInParent<R23PlayableLoop>();
            var asset=Resources.Load<TextAsset>("R26CyberTraffic");
            var shader=Resources.Load<Shader>("R23PlayableWorld");
            if(asset==null||shader==null){enabled=false;Debug.LogError("Cyber Bird traffic resources missing");return;}
            paint=new Material(shader){name="Cyber Bird traffic paint",enableInstancing=true};
            using(var reader=new BinaryReader(new MemoryStream(asset.bytes,false)))
            {
                if(reader.ReadUInt32()!=0x31524143)throw new InvalidDataException("Cyber Bird traffic format");
                for(int i=0;i<models.Length;i++)models[i]=ReadModel(reader);
            }
            int car=0;
            for(int lane=0;lane<Counts.Length;lane++)
                for(int slot=0;slot<Counts[lane];slot++)
                {
                    var node=new GameObject("Traffic "+lane+"-"+slot);node.layer=gameObject.layer;node.transform.SetParent(transform,false);
                    node.AddComponent<MeshFilter>().sharedMesh=models[(lane+slot)%3];
                    var renderer=node.AddComponent<MeshRenderer>();renderer.sharedMaterial=paint;renderer.shadowCastingMode=ShadowCastingMode.Off;
                    renderer.receiveShadows=false;renderer.enabled=false;cars[car]=renderer;
                    bodies[car]=node.AddComponent<R26CyberCar>();bodies[car].Initialize((lane+slot)%3,(byte)(car+1));car++;
                }
        }
        static Mesh ReadModel(BinaryReader r)
        {
            int vertices=r.ReadInt32(),count=r.ReadInt32();
            if(vertices<1||vertices>65535||count<3||count>100000||count%3!=0)throw new InvalidDataException("Cyber Bird traffic mesh");
            var p=new Vector3[vertices];var n=new Vector3[vertices];var c=new Color32[vertices];var index=new int[count];
            for(int i=0;i<vertices;i++)
            {
                p[i]=new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());n[i]=new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
                c[i]=new Color32(r.ReadByte(),r.ReadByte(),r.ReadByte(),r.ReadByte());
            }
            for(int i=0;i<count;i++)index[i]=r.ReadUInt16();
            var mesh=new Mesh();mesh.vertices=p;mesh.normals=n;mesh.colors32=c;mesh.triangles=index;mesh.UploadMeshData(true);return mesh;
        }

        internal static void Pose(int lane,int slot,double time,out Vector3 position,out Vector3 forward)
        {
            const double corner=8;
            double radius=Radii[lane],straight=2*(radius-corner),arc=Math.PI*corner*.5,quarter=arc+straight,length=4*quarter;
            int direction=lane%2==0?1:-1;
            double distance=(length*slot/Counts[lane]+time*(lane<4?4.2:3.6)*direction)%length;
            if(distance<0)distance+=length;
            int side=Math.Min(3,(int)(distance/quarter));double along=distance-side*quarter;
            // First Godot corner starts at (r-8,-r), then turns onto the east avenue.
            double x,z,dx,dz;
            if(along<arc)
            {
                double angle=along/corner;
                x=radius-corner+corner*Math.Sin(angle);z=-radius+corner-corner*Math.Cos(angle);
                dx=Math.Cos(angle);dz=Math.Sin(angle);
            }
            else{x=radius;z=-radius+corner+along-arc;dx=0;dz=1;}
            for(int turn=0;turn<side;turn++)
            {double old=x;x=-z;z=old;old=dx;dx=-dz;dz=old;}
            position=new Vector3((float)x,.03f,(float)(-2400-z));
            forward=new Vector3((float)(direction*dx),0,(float)(-direction*dz));
        }
        void Update()
        {
            if(eye==null||cars[0]==null)return;
            var lobby=loop!=null&&loop.LanSession!=null?loop.LanSession.Lobby:null;
            double time=lobby!=null?lobby.EstimatedHostTime:Time.realtimeSinceStartupAsDouble;
            bool host=lobby!=null&&lobby.State==Networking.R24LanLobbyState.Hosting;
            WithinReach=false;Vector3 localEye=transform.InverseTransformPoint(eye.transform.position);int car=0;
            for(int lane=0;lane<Counts.Length;lane++)
                for(int slot=0;slot<Counts[lane];slot++)
                {
                    Vector3 position,direction;Pose(lane,slot,time,out position,out direction);
                    var renderer=cars[car];float distance2=(position-localEye).sqrMagnitude;bool near=distance2<150*150;WithinReach|=distance2<10*10;
                    if(renderer.enabled!=near)renderer.enabled=near;
                    var body=bodies[car++];
                    body.Place(position,near||host?Quaternion.LookRotation(direction):Quaternion.identity,near,host||near);
                    if(host||near)body.SmashOverlappingBuilds(loop,lobby);
                }
        }
        void OnDestroy(){foreach(var mesh in models)if(mesh!=null)Destroy(mesh);if(paint!=null)Destroy(paint);}
    }
}
