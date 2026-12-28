#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Climbing
{
    public sealed partial class R23HeadCollision
    {
        const float TankGrade=.5773503f; // tan(30 degrees)
        const float TankRampProbeSpacing=.35f;
        const float TankRampMaxLift=1.05f;
        // A 4.4 x 2.7 m footprint at 30 degrees can rest around a low centre.
        const float TankChassisGroundReach=2.1f;

        static Vector3 TankLiftedMotion(Vector3 center,Quaternion q,Vector3 across,Vector3 fallback,float height)
        {
            var lift=Vector3.up*height;
            if((TankSweep(center,q,lift)-lift).sqrMagnitude>.000001f)return fallback;
            var travel=TankSweep(center+lift,q,across);
            if(travel.sqrMagnitude<=Vector3.ProjectOnPlane(fallback,Vector3.up).sqrMagnitude+.00000001f)return fallback;
            return lift+travel+TankSweep(center+lift+travel,q,-lift);
        }

        static Vector3 TankUnembed(Vector3 center,Quaternion q,float rampHeight)
        {
            // Do not cast the full hull from an overlapping start. Sweep its
            // upper face for overhead clearance and test the full hull at each lift.
            var roofHalf=new Vector3(TankHalf.x,.015f,TankHalf.z);
            var roof=center+q*(Vector3.up*(TankHalf.y-roofHalf.y));
            if(Physics.CheckBox(roof,roofHalf,q,TankMask,QueryTriggerInteraction.Ignore))return Vector3.zero;
            RaycastHit ceiling;
            float maxLift=Physics.BoxCast(roof,roofHalf,Vector3.up,out ceiling,q,rampHeight,TankMask,QueryTriggerInteraction.Ignore)
                ? Mathf.Max(0,ceiling.distance-TankSkin):rampHeight;
            for(float height=.025f;height<=maxLift;height+=.025f)
                if(TankClearAt(center+Vector3.up*height,q))return Vector3.up*height;
            return Vector3.zero;
        }

        float TankRampLift(Vector3 root,float yaw,Vector3 across,RaycastHit ground)
        {
            float length=across.magnitude;
            if(length<.0001f)return TankStep;
            var direction=across/length;
            var heading=Quaternion.Euler(0,yaw,0);
            float reach=TankHalf.z*Mathf.Abs(Vector3.Dot(direction,heading*Vector3.forward))
                +TankHalf.x*Mathf.Abs(Vector3.Dot(direction,heading*Vector3.right))+length;
            int count=Mathf.CeilToInt(reach/TankRampProbeSpacing);
            float spacing=reach/count,lastY=ground.point.y,extra=0;
            bool crossedLip=false;
            float grade=-(ground.normal.x*direction.x+ground.normal.z*direction.z)/ground.normal.y;
            for(int i=1;i<=count;i++)
            {
                float distance=i*spacing;
                var point=root+direction*distance;
                // Only contiguous, driveable ground can grant extra hull lift.
                // Keep the 35 cm step path for discontinuities and ordinary obstacles.
                point.y=lastY;
                float gradeRise=spacing*TankGrade+.02f;
                float allowedRise=gradeRise+(crossedLip?0:TankStep);
                if(!Physics.Raycast(point+Vector3.up*(allowedRise+.02f),Vector3.down,out var floor,2*allowedRise+.04f,TankMask,QueryTriggerInteraction.Ignore)||
                    floor.normal.y<.8660254f||Mathf.Abs(floor.point.y-lastY)>allowedRise)break;
                crossedLip|=Mathf.Abs(floor.point.y-lastY)>gradeRise;
                lastY=floor.point.y;
                extra=Mathf.Max(extra,lastY-ground.point.y-distance*grade);
            }
            return Mathf.Clamp(extra+TankSkin,TankStep,TankRampMaxLift);
        }
    }
}
#endif
