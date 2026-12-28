#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable.Traversal
{
    public static class R25GrappleArt
    {
        public static void Build(Transform root){Build(root,true);}
        internal static void Build(Transform root,bool registerWeapon)
        {
            if (!R26GrappleFineArt.TryBuild(root)) BuildLegacy(root);
            if(registerWeapon)HandsWeapons.R26WeaponSkins.RegisterBuilderGrapple(root);
        }

        static void BuildLegacy(Transform root)
        {
            var owner=root.gameObject.AddComponent<R25GrappleMaterials>();
            var shader=Shader.Find("Universal Render Pipeline/Lit");
            owner.Body=new Material(shader);owner.Body.color=new Color(.075f,.102f,.12f);owner.Body.SetFloat("_Smoothness",.30f);
            owner.Metal=new Material(shader);owner.Metal.color=new Color(.48f,.56f,.61f);owner.Metal.SetFloat("_Metallic",.68f);owner.Metal.SetFloat("_Smoothness",.52f);
            owner.Charge=new Material(shader);owner.Charge.color=new Color(.05f,.85f,.76f);
            owner.Charge.EnableKeyword("_EMISSION");owner.Charge.SetColor("_EmissionColor",new Color(.05f,1.1f,.85f));
            owner.Shell=Housing();
            var chassis=new GameObject("Beveled launcher housing");chassis.layer=root.gameObject.layer;chassis.transform.SetParent(root,false);
            chassis.AddComponent<MeshFilter>().sharedMesh=owner.Shell;chassis.AddComponent<MeshRenderer>().sharedMaterial=owner.Body;
            Part(root,"Raked grip",PrimitiveType.Cube,new Vector3(0,-.058f,-.016f),new Vector3(.048f,.138f,.062f),owner.Body).localRotation=Quaternion.Euler(13,0,0);
            Part(root,"Grip heel",PrimitiveType.Cube,new Vector3(0,-.122f,-.029f),new Vector3(.055f,.013f,.067f),owner.Metal).localRotation=Quaternion.Euler(13,0,0);
            Part(root,"Hook shaft",PrimitiveType.Cylinder,new Vector3(0,.04f,.276f),new Vector3(.017f,.036f,.017f),owner.Metal).localRotation=Quaternion.Euler(90,0,0);
            Part(root,"Charge tube",PrimitiveType.Cylinder,new Vector3(0,.064f,.216f),new Vector3(.022f,.051f,.022f),owner.Charge).localRotation=Quaternion.Euler(90,0,0);
            for(int side=-1;side<=1;side+=2){
                Part(root,"Cable drum flange",PrimitiveType.Cylinder,new Vector3(side*.045f,.030f,.112f),new Vector3(.103f,.012f,.103f),owner.Metal).localRotation=Quaternion.Euler(0,0,90);
                Part(root,"Insulated hub",PrimitiveType.Cylinder,new Vector3(side*.058f,.030f,.112f),new Vector3(.073f,.004f,.073f),owner.Body).localRotation=Quaternion.Euler(0,0,90);
                Part(root,"Hub status light",PrimitiveType.Cylinder,new Vector3(side*.064f,.030f,.112f),new Vector3(.036f,.003f,.036f),owner.Charge).localRotation=Quaternion.Euler(0,0,90);
                Part(root,"Hook jaw",PrimitiveType.Cube,new Vector3(side*.023f,.04f,.285f),new Vector3(.013f,.023f,.059f),owner.Metal).localRotation=Quaternion.Euler(0,-side*29,0);
                Part(root,"Hook tip",PrimitiveType.Cube,new Vector3(side*.033f,.04f,.312f),new Vector3(.012f,.019f,.022f),owner.Metal).localRotation=Quaternion.Euler(0,side*28,0);
            }
        }
        static Mesh Housing()
        {
            var sections=new[]{
                new Vector4(-.026f,.025f,.026f,.023f),new Vector4(.018f,.041f,.044f,.031f),
                new Vector4(.171f,.050f,.048f,.033f),new Vector4(.250f,.029f,.025f,.039f)};
            var outline=new[]{new Vector2(-.64f,-1),new Vector2(.64f,-1),new Vector2(1,-.58f),new Vector2(1,.58f),
                new Vector2(.64f,1),new Vector2(-.64f,1),new Vector2(-1,.58f),new Vector2(-1,-.58f)};
            var points=new Vector3[sections.Length,8];
            for(int band=0;band<sections.Length;band++)for(int i=0;i<8;i++){
                var q=sections[band];var p=outline[i];points[band,i]=new Vector3(p.x*q.y,q.w+p.y*q.z,q.x);
            }
            var vertices=new System.Collections.Generic.List<Vector3>(100);var triangles=new System.Collections.Generic.List<int>(180);
            for(int band=0;band<sections.Length-1;band++)for(int i=0;i<8;i++){
                int next=(i+1)%8,at=vertices.Count;
                vertices.Add(points[band,i]);vertices.Add(points[band,next]);vertices.Add(points[band+1,next]);vertices.Add(points[band+1,i]);
                triangles.AddRange(new[]{at,at+1,at+2,at,at+2,at+3});
            }
            for(int cap=0;cap<2;cap++){
                int band=cap==0?0:sections.Length-1,at=vertices.Count;
                for(int i=0;i<8;i++)vertices.Add(points[band,i]);
                for(int i=1;i<7;i++)triangles.AddRange(cap==0?new[]{at,at+i+1,at+i}:new[]{at,at+i,at+i+1});
            }
            var mesh=new Mesh();mesh.name="ASHFALL grapple housing";mesh.SetVertices(vertices);mesh.SetTriangles(triangles,0);mesh.RecalculateNormals();
            return mesh;
        }
        static Transform Part(Transform root,string name,PrimitiveType shape,Vector3 at,Vector3 scale,Material material)
        {
            var go=GameObject.CreatePrimitive(shape);go.name=name;go.layer=root.gameObject.layer;
            var collider=go.GetComponent<Collider>();collider.enabled=false;Object.Destroy(collider);
            go.transform.SetParent(root,false);go.transform.localPosition=at;go.transform.localScale=scale;
            go.GetComponent<Renderer>().sharedMaterial=material;return go.transform;
        }
        public static byte[] Icon()
        {
            var icon=Resources.Load<TextAsset>("R26Grapple/R26KestrelPackIcon");
            if(icon!=null)return icon.bytes;
            var texture=new Texture2D(128,64,TextureFormat.RGBA32,false);var pixels=new Color32[128*64];
            for(int y=0;y<64;y++)for(int x=0;x<128;x++){
                bool body=x>=25&&x<=94&&y>=30&&y<=45;
                bool grip=x>=30&&x<=46&&y>=10&&y<30;
                bool hook=x>=94&&x<=117&&y>=35&&y<=40||x>=109&&x<=114&&y>=27&&y<=47;
                bool drum=(x-64)*(x-64)+(y-33)*(y-33)<144;
                bool strip=x>=35&&x<=87&&y>=43&&y<=47;
                pixels[y*128+x]=strip?new Color32(0,240,255,255):hook||drum?new Color32(186,211,225,255):body||grip?new Color32(110,135,158,255):new Color32(0,0,0,0);
            }
            texture.SetPixels32(pixels);texture.Apply();byte[] bytes=texture.EncodeToPNG();Object.Destroy(texture);return bytes;
        }
    }
    public sealed class R25GrappleMaterials:MonoBehaviour
    {
        public Material Body,Metal,Charge;public Mesh Shell;
        void OnDestroy(){if(Body!=null)Destroy(Body);if(Metal!=null)Destroy(Metal);if(Charge!=null)Destroy(Charge);if(Shell!=null)Destroy(Shell);}
    }
}
#endif
