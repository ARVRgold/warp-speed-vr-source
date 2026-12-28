#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable.Climbing
{
    public sealed partial class R23HeadCollision
    {
        static readonly Vector3 TankHalf=new Vector3(1.35f,.35f,2.2f);
        const int TankMask=(1<<0)|(1<<8);
        const float TankSkin=.02f,TankStep=.35f;
        static bool TankClearAt(Vector3 center,Quaternion q)
        {return !Physics.CheckBox(center,TankHalf,q,TankMask,QueryTriggerInteraction.Ignore);}
        static Vector3 TankSweep(Vector3 center,Quaternion q,Vector3 motion)
        {
            float length=motion.magnitude;if(length<.000001f)return Vector3.zero;
            RaycastHit hit;var direction=motion/length;
            if(Physics.BoxCast(center,TankHalf,direction,out hit,q,length+TankSkin,TankMask,QueryTriggerInteraction.Ignore))
                motion=direction*Mathf.Clamp(hit.distance-TankSkin,0,length);
            return TankClearAt(center+motion,q)?motion:Vector3.zero;
        }
        public static float TankSteering(Vector3 root,float yaw,float target,Vector3 up)
        {
            if(Mathf.Approximately(yaw,target))return yaw;
            var tilt=Quaternion.FromToRotation(Vector3.up,up);
            var current=tilt*Quaternion.Euler(0,yaw,0);var next=tilt*Quaternion.Euler(0,target,0);
            var center=root+tilt*(Vector3.up*.3f);
            return TankClearAt(center,next)||!TankClearAt(center,current)?target:yaw;
        }
        public Vector3 TankParkingMotion(Vector3 root,float yaw,Vector3 desired)
        {
            var q=Quaternion.Euler(0,yaw,0);RaycastHit floor;
            // At a concave join the front and rear tracks can hold the hull above
            // the centre support. Keep sweeping its grounded orientation even
            // when the centre sits below the motor's 1.2 m spring range.
            bool supported=Support(root,root+Vector3.up*.2f,out floor)&&floor.normal.y>=.8660254f&&root.y-floor.point.y<=TankChassisGroundReach;
            if(supported)q=Quaternion.FromToRotation(Vector3.up,floor.normal)*q;
            Vector3 center=root+q*(Vector3.up*.3f);
            var across=Vector3.ProjectOnPlane(desired,Vector3.up);
            if(!TankClearAt(center,q))
            {
                // At a seam, a new contact normal can put the hull into the slope
                // before the motor can follow its height. Restore clear support first.
                if(!supported)return Vector3.zero;
                return TankUnembed(center,q,TankRampLift(root,yaw,across,floor));
            }
            var direct=TankSweep(center,q,desired);
            if(!supported||across.sqrMagnitude<.00000001f||(direct-desired).sqrMagnitude<.000001f)return direct;
            var step=TankLiftedMotion(center,q,across,direct,TankStep);
            if((Vector3.ProjectOnPlane(step,Vector3.up)-across).sqrMagnitude<.000001f)return step;
            float lift=TankRampLift(root,yaw,across,floor);
            return lift>TankStep?TankLiftedMotion(center,q,across,step,lift):step;
        }
    }
}
#endif
