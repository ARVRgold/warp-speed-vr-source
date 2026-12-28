#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    // Warp Speed 0.2.0 HANGMAN (lever): on its own art the lever turns instead of sliding. The own art carries the lever
    // as "Bolt/Lever/<n>" (with its sally) and the bolt on top as "Bolt/<n>". The rack gesture is unchanged (the support
    // hand pulls the sally straight back; BoltTravel 0..90 mm): the lever turns about its rear hinge pin (Pivot, on the
    // lower tang behind the trigger) by MaxAngle * BoltTravel / .09, so the ring swings back with the hand, and the bolt
    // slides back BoltTravel * BoltRatio. Only lever's own art uses this; every other gun, and lever on its S85 stand-in
    // art, keeps the linear BoltTravel path untouched.
    public static class R27LeverAction
    {
        public static readonly Vector3 Pivot=new Vector3(0f,-0.01f,-0.03f);
        public const float MaxAngle=42f;
        public const float BoltRatio=.62f;
        public static bool Active(string id){return id=="lever"&&!R27WeaponArtGate.UsesStandIn("lever");}
        public static bool IsLever(Transform part){return part!=null&&part.name.StartsWith("Bolt/Lever/",System.StringComparison.Ordinal);}
        public static float Angle(float travel){return MaxAngle*Mathf.Clamp01(travel/.09f);}
        public static void Local(Transform part,Vector3 rest,float travel,out Vector3 position,out Quaternion rotation)
        {
            if(IsLever(part)){rotation=Quaternion.AngleAxis(Angle(travel),Vector3.right);position=rest+Pivot-rotation*Pivot;}
            else{rotation=Quaternion.identity;position=rest-Vector3.forward*(travel*BoltRatio);}
        }
        public static void Pose(Transform part,Vector3 rest,float travel)
        {
            if(part==null)return;Vector3 position;Quaternion rotation;Local(part,rest,travel,out position,out rotation);part.localPosition=position;part.localRotation=rotation;
        }
    }
}
#endif
