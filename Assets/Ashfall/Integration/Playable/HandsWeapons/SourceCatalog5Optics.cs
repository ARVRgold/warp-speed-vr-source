#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    // Attach to the actual scaled weapon model. No colliders, camera or tracked-root writes.
    public sealed class SourceCatalog5Optics:MonoBehaviour
    {
        Transform assembly=null;bool initialized;
        public Transform RearReference {get;private set;}public Transform FrontReference {get;private set;}
        public void Initialize(string id,float modelScale,Transform actualMuzzle)
        {
            if(initialized)throw new InvalidOperationException("Catalog optic initialized");
            if(float.IsNaN(modelScale)||float.IsInfinity(modelScale)||modelScale<=0)throw new ArgumentOutOfRangeException("modelScale");initialized=true;
            if(id=="rfb")
            {
                if(actualMuzzle==null)throw new ArgumentNullException("actualMuzzle");
                gameObject.AddComponent<R23ReflexOptic>().Initialize(modelScale,actualMuzzle,.165f-.006f/modelScale);
                // The reused housing helper defers primitive-collider destruction until end of
                // frame; disable its visual colliders immediately before any host physics query.
                foreach(var c in GetComponentsInChildren<Collider>(true))c.enabled=false;
                foreach(var r in GetComponentsInChildren<Renderer>(true))r.gameObject.layer=18;
                return;
            }
            if(id=="fal"||id=="s85")
            {
                // 0.4.1: the S85 has the same sight as the others, with the dot that follows the bore, a hoop in its paint and a dark rim.
                var rings=gameObject.AddComponent<R23ReflexOptic>();
                rings.InitializeCx4Rings(actualMuzzle,id=="s85"?.135f-.01f/1.12f-.0127f/modelScale:.146f,.605f,.045f);
                RearReference=rings.RearReference;FrontReference=rings.FrontReference;
                return;
            }
        }
        internal Transform RingAssembly {get{return assembly;}}
        void OnDestroy(){if(assembly!=null)Destroy(assembly.gameObject);}
    }
}
#endif
