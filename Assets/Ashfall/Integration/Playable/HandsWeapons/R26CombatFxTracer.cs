#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    // A tracer leaves the muzzle on its first visible frame. Late tracking may
    // refine that frame's origin. Subsequent frames share the same world-space path.
    internal struct R26TracerPath
    {
        Vector3 origin;
        int firstFrame;
        bool emitted;

        public R26TracerPath(Vector3 muzzle)
        {
            origin=muzzle;
            firstFrame=0;
            emitted=false;
        }

        public void Emit(Vector3 muzzle,Vector3 rootOffset,int frame)
        {
            if(emitted && frame!=firstFrame)return;
            firstFrame=frame;
            emitted=true;
            origin=muzzle+(rootOffset.sqrMagnitude<.75f*.75f?rootOffset:Vector3.zero);
        }

        public void EmitLive(Vector3 liveMuzzle,int frame)
        {
            if(emitted && frame!=firstFrame)return;
            firstFrame=frame;
            emitted=true;
            if((liveMuzzle-origin).sqrMagnitude<2.25f)origin=liveMuzzle;
        }

        public void Draw(LineRenderer line,Vector3 contact,float distance,float tail,float tip)
        {
            DrawFrom(line,origin,contact,distance,tail,tip);
        }

        // Smoothly keeps local tracers anchored to the live barrel over the first ~9 m (30 ft)
        // while strafing, then converges cleanly onto the true world-space impact trajectory.
        public void DrawNearMuzzle(LineRenderer line,Vector3 liveMuzzle,Vector3 contact,float distance,float tail,float tip)
        {
            const float NearBlendMetres=9f;
            Vector3 start=origin;
            if(tail<NearBlendMetres && (liveMuzzle-origin).sqrMagnitude<2.25f)
                start=Vector3.Lerp(origin,liveMuzzle,Mathf.Clamp01(1f-tail/NearBlendMetres));
            DrawFrom(line,start,contact,distance,tail,tip);
        }

        static void DrawFrom(LineRenderer line,Vector3 start,Vector3 contact,float distance,float tail,float tip)
        {
            if(distance<=0)
            {
                line.SetPosition(0,contact);
                line.SetPosition(1,contact);
                return;
            }
            line.SetPosition(0,Vector3.LerpUnclamped(start,contact,Mathf.Clamp01(tail/distance)));
            line.SetPosition(1,Vector3.LerpUnclamped(start,contact,Mathf.Clamp01(tip/distance)));
        }
    }

    public static class R26CombatFxTracer
    {
        public static Material CreateArcMaterial(Material basis){
            var arc=new Material(basis){name="Arc wand bolt"};
            arc.SetColor("_Color",new Color(.42f,2.2f,2.8f));return arc;
        }
        public static void PresentArc(LineRenderer line){
            line.startWidth=.035f;line.endWidth=.09f;
        }
        // Two endpoint widths, no camera search, material clone, allocation or raycast.
        public static void Present(LineRenderer line,Vector3 eye)
        {
            line.startWidth=R26CombatFxTracerState.Width(Vector3.Distance(eye,line.GetPosition(0)));line.endWidth=R26CombatFxTracerState.Width(Vector3.Distance(eye,line.GetPosition(1)));
            line.startColor=Color.white;line.endColor=Color.white;
        }
    }
    public sealed partial class R23HandsWeapons
    {
        public Vector3 TracerViewerPosition{get{return head==null?transform.position:head.transform.position;}}
    }
}
#endif
