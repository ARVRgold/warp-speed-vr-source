#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    internal sealed class R26ScopeGlint : MonoBehaviour
    {
        Material material;

        internal static void Attach(Transform remoteModel,string profile,float modelScale)
        {
            var star=GameObject.CreatePrimitive(PrimitiveType.Quad);
            star.name="Remote scope glint";
            star.layer=24; // Visible to both the head camera and the optical cameras.
            star.transform.SetParent(remoteModel,false);
            // In front of the objective rim, in the original model's coordinate system.
            star.transform.localPosition=(profile=="awp"?new Vector3(0,.109f,.290f):new Vector3(0,.103f,.276f))*modelScale;
            var collider=star.GetComponent<Collider>();
            collider.enabled=false;
            Destroy(collider);
            var glint=star.AddComponent<R26ScopeGlint>();
            glint.material=new Material(Resources.Load<Shader>("R26ScopeGlint"));
            var renderer=star.GetComponent<MeshRenderer>();
            renderer.sharedMaterial=glint.material;
            renderer.shadowCastingMode=ShadowCastingMode.Off;
            renderer.receiveShadows=false;
        }

        void OnDestroy(){if(material!=null)Destroy(material);}
    }
}
#endif
