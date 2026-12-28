#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Builder
{
    // Large source pieces use shared geometry. Copying a complete building into a cell mesh
    // every time a nearby object moves would make a dense map expensive to edit and render.
    internal sealed class R242StockInstance : MonoBehaviour
    {
        sealed class Shared { internal Mesh mesh; internal Material[] pages; internal int users; }
        static readonly Dictionary<int,Shared> cache = new Dictionary<int,Shared>();
        static readonly R242StockBatch batch = new R242StockBatch();
        static readonly int tint = Shader.PropertyToID("_InstanceTint"), finish = Shader.PropertyToID("_InstanceFinish");
        MeshFilter filter; MeshRenderer surface; MaterialPropertyBlock properties; int key=-1;
        public static bool ShouldShare(R26BuilderPiece p)
        {
            return R242Stock.Piece(p.stock)?.model == true && R242Stock.Template(p).Triangles.Length>=3600;
        }
        internal void Bind(R26BuilderPiece p)
        {
            if(filter==null){filter=gameObject.AddComponent<MeshFilter>();surface=gameObject.AddComponent<MeshRenderer>();properties=new MaterialPropertyBlock();}
            int next=p.stock*512+p.stockMaterial;
            if(key!=next)
            {
                Release();
                if(!cache.TryGetValue(next,out var shared))
                {
                    var neutral=new R26BuilderPiece{stock=p.stock,stockMaterial=p.stockMaterial,color=R26BuilderRules.PaletteCount-1};
                    var mesh=new Mesh{name=R242Stock.Piece(p.stock).name,hideFlags=HideFlags.DontSave};
                    batch.Clear();batch.Add(neutral,Vector3.zero);batch.Bake(mesh,surface,false);mesh.UploadMeshData(true);
                    shared=new Shared{mesh=mesh,pages=surface.sharedMaterials};cache.Add(next,shared);
                }
                key=next;shared.users++;filter.sharedMesh=shared.mesh;surface.sharedMaterials=shared.pages;
            }
            properties.SetColor(tint,R26BuilderRules.PaletteColor(p.color));
            properties.SetFloat(finish,p.finish);surface.SetPropertyBlock(properties);
        }
        void Release()
        {
            if(key<0)return;
            var shared=cache[key];if(--shared.users==0){Destroy(shared.mesh);cache.Remove(key);}key=-1;
        }
        void OnDestroy(){Release();}
    }
}
#endif
