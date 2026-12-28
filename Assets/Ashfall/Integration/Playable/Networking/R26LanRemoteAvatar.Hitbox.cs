#if UNITY_6000_0_OR_NEWER
using Ashfall.Core;using Ashfall.Integration.Playable.HandsWeapons;using UnityEngine;
namespace Ashfall.Integration.Playable.Networking
{
    // HITBOX (r23): the rendered remote avatar's body volumes, solved from exactly the
    // transforms R23PlayerAppearance poses it from (root, tracked head, glove-art hands and the
    // seat). Guest reticles and NetBot evidence use the same R26BodyHitVolumes as host bullets.
    public sealed partial class R24LanRemoteAvatar
    {
        R26BodyHitVolumes renderedBody;int renderedBodyFrame=-1;
        public R26BodyHitVolumes RenderedBody
        {
            get
            {
                if(!initialized||head==null||left==null||right==null)return null;
                if(renderedBodyFrame==Time.frameCount&&renderedBody!=null)return renderedBody;
                if(renderedBody==null)renderedBody=new R26BodyHitVolumes();renderedBodyFrame=Time.frameCount;
                int seat=appearance!=null&&appearance.ScooterSeated?R26BodyHitVolumes.SeatScooter:target!=null&&target.Riding?R26BodyHitVolumes.SeatVehicle:R26BodyHitVolumes.SeatNone;
                renderedBody.Solve(F(transform.position),F(head.position),Q(head.rotation),F(left.position),Q(left.rotation),F(right.position),Q(right.rotation),seat,Q(transform.rotation));
                return renderedBody;
            }
        }
        static readonly string[] WoundParts={"AvatarHead","Jacket","Jacket","Jacket","Belt","LUpperArm","LForearm","RUpperArm","RForearm","LThigh","LShin","LBoot","RThigh","RShin","RBoot"};
        internal int WoundLife {get;private set;}
        internal Transform LocateBulletWound(R26FirearmHit hit,Vector3 acceptedEye,out Vector3 point,out Vector3 normal)
        {
            point=BulletVector(hit.Contact);normal=BulletVector(hit.Normal).normalized;
            var art=appearance==null?null:appearance.CurrentVisualRoot;
            var body=RenderedBody;
            if(!Visible||art==null||body==null)return null;
            var capsule=body.Parts[hit.Part];
            Vector3 start=BulletVector(capsule.A),axis=BulletVector(capsule.B)-start;
            point+=head.position-acceptedEye;
            Vector3 center=start+axis*(axis.sqrMagnitude>.000001f?Mathf.Clamp01(Vector3.Dot(point-start,axis)/axis.sqrMagnitude):0);
            var radial=point-center;if(radial.sqrMagnitude>.000001f)normal=radial.normalized;
            point=center+normal*capsule.Radius;
            var part=art.Find(WoundParts[hit.Part]);
            if(hit.Part>=R26BodyHitVolumes.LeftUpperArm&&hit.Part<=R26BodyHitVolumes.RightForearm)
                part=art.Find(hit.Part<=R26BodyHitVolumes.LeftForearm?"L continuous arm":"R continuous arm")??part;
            var cover=hit.Part>=R26BodyHitVolumes.ChestLeft&&hit.Part<=R26BodyHitVolumes.ChestRight?art.Find("ChestPlate"):null;
            return R26WoundProjection.Find(part,cover,point,normal,out point,out normal);
        }
        static Vector3 BulletVector(Float3 v){return new Vector3(v.X,v.Y,v.Z);}
        static Float3 F(Vector3 v){return new Float3(v.x,v.y,v.z);}
        static R24LanRotation Q(Quaternion q){return new R24LanRotation(q.x,q.y,q.z,q.w);}
    }
}
#endif
