#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    // Shared non-allocating physics query scratch buffers and cached MainCamera lookup.
    // All helpers fall back to the allocating API on the rare occasion a query fills the scratch array,
    // preserving exact semantics while eliminating per-frame managed array churn on Quest 3.
    internal static class R26PhysicsScratch
    {
        static readonly RaycastHit[] rayBuf = new RaycastHit[32];
        static readonly Collider[] colBuf = new Collider[32];
        static Camera cachedMainCamera;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() { cachedMainCamera = null; }

        internal static Camera MainCamera
        {
            get
            {
                if (cachedMainCamera == null || !cachedMainCamera.isActiveAndEnabled || !cachedMainCamera.CompareTag("MainCamera"))
                    cachedMainCamera = Camera.main;
                return cachedMainCamera;
            }
        }

        internal static int Raycast(Vector3 origin, Vector3 direction, float maxDistance, int layerMask, out RaycastHit[] hits)
        {
            int n = Physics.RaycastNonAlloc(origin, direction, rayBuf, maxDistance, layerMask, QueryTriggerInteraction.Ignore);
            if (n < rayBuf.Length) { hits = rayBuf; return n; }
            hits = Physics.RaycastAll(origin, direction, maxDistance, layerMask, QueryTriggerInteraction.Ignore);
            return hits.Length;
        }

        internal static int SphereCast(Vector3 origin, float radius, Vector3 direction, float maxDistance, int layerMask, out RaycastHit[] hits)
        {
            int n = Physics.SphereCastNonAlloc(origin, radius, direction, rayBuf, maxDistance, layerMask, QueryTriggerInteraction.Ignore);
            if (n < rayBuf.Length) { hits = rayBuf; return n; }
            hits = Physics.SphereCastAll(origin, radius, direction, maxDistance, layerMask, QueryTriggerInteraction.Ignore);
            return hits.Length;
        }

        internal static int CapsuleCast(Vector3 p1, Vector3 p2, float radius, Vector3 direction, float maxDistance, int layerMask, out RaycastHit[] hits)
        {
            int n = Physics.CapsuleCastNonAlloc(p1, p2, radius, direction, rayBuf, maxDistance, layerMask, QueryTriggerInteraction.Ignore);
            if (n < rayBuf.Length) { hits = rayBuf; return n; }
            hits = Physics.CapsuleCastAll(p1, p2, radius, direction, maxDistance, layerMask, QueryTriggerInteraction.Ignore);
            return hits.Length;
        }

        internal static int OverlapSphere(Vector3 position, float radius, int layerMask, out Collider[] colliders)
        {
            int n = Physics.OverlapSphereNonAlloc(position, radius, colBuf, layerMask, QueryTriggerInteraction.Ignore);
            if (n < colBuf.Length) { colliders = colBuf; return n; }
            colliders = Physics.OverlapSphere(position, radius, layerMask, QueryTriggerInteraction.Ignore);
            return colliders.Length;
        }

        internal static int OverlapBox(Vector3 center, Vector3 halfExtents, Quaternion orientation, int layerMask, out Collider[] colliders)
        {
            int n = Physics.OverlapBoxNonAlloc(center, halfExtents, colBuf, orientation, layerMask, QueryTriggerInteraction.Ignore);
            if (n < colBuf.Length) { colliders = colBuf; return n; }
            colliders = Physics.OverlapBox(center, halfExtents, orientation, layerMask, QueryTriggerInteraction.Ignore);
            return colliders.Length;
        }
    }
}
#endif
