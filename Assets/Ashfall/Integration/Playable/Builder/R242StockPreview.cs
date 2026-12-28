#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using UnityEngine.Rendering;
namespace Ashfall.Integration.Playable.Builder
{
    public sealed class R242StockPreview : MonoBehaviour
    {
        Mesh mesh;
        static readonly R242StockBatch batch = new R242StockBatch();
        public static GameObject Make(int model, int material, int layer)
        {
            var entry=R242Stock.Piece(model);
            var piece = new R26BuilderPiece { stock=model, stockMaterial=material, shape=model==0 ? (int)R26BuilderShape.Cube : 0,
                color=R26BuilderRules.PaletteCount-1, Size=entry!=null ? entry.Size : Vector3.one };
            var node=new GameObject(entry?.name ?? R242Stock.Surface(material)?.name ?? "Builder preview"); node.layer=layer;
            var owner=node.AddComponent<R242StockPreview>(); owner.mesh=new Mesh { name=node.name, hideFlags=HideFlags.DontSave };
            var renderer=node.AddComponent<MeshRenderer>(); renderer.shadowCastingMode=ShadowCastingMode.Off; renderer.receiveShadows=false; renderer.sortingOrder=40;
            node.AddComponent<MeshFilter>().sharedMesh=owner.mesh;
            batch.Clear(); batch.Add(piece, Vector3.zero); batch.Bake(owner.mesh,renderer,true);owner.mesh.UploadMeshData(true);
            return node;
        }
        void OnDestroy() { if (mesh!=null) Destroy(mesh); }
    }
}
#endif
