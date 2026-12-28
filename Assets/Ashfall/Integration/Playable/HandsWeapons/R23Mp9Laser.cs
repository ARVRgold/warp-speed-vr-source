#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;
using UnityEngine.Rendering;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    // Original mp9_laser091 world-space camera-facing beam. Caller supplies the
    // real clipped bore ray; this presenter never aims, fires, or damages anything.
    public sealed class R23Mp9Laser:IDisposable
    {
        readonly GameObject root;readonly Mesh mesh;readonly Material material;readonly MeshRenderer renderer;
        readonly Vector3[] points=new Vector3[12];bool built;static readonly int[] Faces={0,1,2,0,2,3,4,5,6,4,6,7,4,7,8,4,8,9,4,9,10,4,10,11};
        public bool Visible {get{return renderer!=null&&renderer.enabled;}}public Vector3 WorldStart {get;private set;}public Vector3 WorldEnd {get;private set;}
        public R23Mp9Laser(Transform content){if(content==null)throw new ArgumentNullException("content");root=new GameObject("Source MP9 physical red laser");root.layer=19;root.transform.SetParent(content,false);mesh=new Mesh();mesh.name="Source MP9 beam2tri";mesh.MarkDynamic();root.AddComponent<MeshFilter>().sharedMesh=mesh;material=new Material(Shader.Find("Universal Render Pipeline/Unlit"));material.SetColor("_BaseColor",new Color(3,.032f,.018f,.8f));material.SetFloat("_Surface",1);material.SetFloat("_SrcBlend",5);material.SetFloat("_DstBlend",10);material.SetFloat("_ZWrite",0);material.SetFloat("_Cull",0);material.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");material.renderQueue=3000;renderer=root.AddComponent<MeshRenderer>();renderer.sharedMaterial=material;renderer.shadowCastingMode=ShadowCastingMode.Off;renderer.receiveShadows=false;renderer.enabled=false;}
        public void Present(Vector3 start,Vector3 end,Vector3 headPosition,Vector3 boreRight,bool visible){renderer.enabled=false;if(!visible)return;var direction=end-start;if(direction.sqrMagnitude<.0000001f)return;// 0.4.1: the beam and the spot at its end keep their size to the eye, so the red reaches a far wall instead of thinning out.
            float away=Vector3.Distance(headPosition,end),near=.0012f,far=Mathf.Max(near,away*.0008f),spot=Mathf.Max(.004f,away*.0032f);
            var side=Vector3.Cross(direction.normalized,headPosition-start).normalized;if(side.sqrMagnitude<.0000001f)side=boreRight;
            var look=(headPosition-end).normalized;var at=end+look*Mathf.Min(.03f,away*.2f);var right=Vector3.Cross(look,Vector3.up).normalized;if(right.sqrMagnitude<.5f)right=side;var up=Vector3.Cross(right,look);
            var inverse=root.transform.worldToLocalMatrix;points[0]=inverse.MultiplyPoint3x4(start-side*near);points[1]=inverse.MultiplyPoint3x4(start+side*near);points[2]=inverse.MultiplyPoint3x4(end+side*far);points[3]=inverse.MultiplyPoint3x4(end-side*far);
            for(int i=0;i<8;i++){float turn=i*Mathf.PI/4;points[4+i]=inverse.MultiplyPoint3x4(at+(right*Mathf.Cos(turn)+up*Mathf.Sin(turn))*spot);}
            mesh.vertices=points;if(!built){mesh.triangles=Faces;built=true;}mesh.RecalculateBounds();WorldStart=start;WorldEnd=end;renderer.enabled=true;}
        public void Hide(){if(renderer!=null)renderer.enabled=false;}
        public void Dispose(){Hide();UnityEngine.Object.Destroy(root);UnityEngine.Object.Destroy(mesh);UnityEngine.Object.Destroy(material);}
    }
}
#endif
