#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    // Optional original Godot body-group metadata. Default surfaces use the strict
    // nine-ray same-collider path. No color/name inference invents these source flags.
    public sealed class R23ImpactMarkSurface:MonoBehaviour
    {
        public bool RenderedBallisticSurface,PaintedBallisticSurface;
        public bool BallisticProxyIgnore,StairSupport,DamageReceiver,HitReceiver;
        /// <summary>Solids that let shots pass where this player stands: what is seen there has another shape, or is not drawn at all (THE PIT, PitFloor.ShotsSee).</summary>
        public static readonly HashSet<Collider> Air=new HashSet<Collider>();
        public static bool ExcludesBallistic(Collider collider)
        {
            if(collider==null)return false;if(Air.Count>0&&Air.Contains(collider))return true;var source=collider.GetComponentInParent<R23ImpactMarkSurface>();
            return source!=null&&(source.BallisticProxyIgnore||source.StairSupport);
        }
    }
}
#endif
