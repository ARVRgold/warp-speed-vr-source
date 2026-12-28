#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.Consumables;
using Ashfall.Integration.Playable.Explosives;
using Ashfall.Integration.Playable.HandsWeapons;
using UnityEngine;

namespace Ashfall.Integration.Playable.Gallery
{
    public sealed partial class R23LobbyWeaponGallery
    {
        internal R23VRExplosives ThrowableSource;
        internal R23VRConsumables ConsumableSource;
        readonly Dictionary<string,Transform> throwableModels=new Dictionary<string,Transform>();
        string throwableId;
        Transform throwableArt;
        bool ThrowableVisible {get{return throwableArt!=null&&throwableArt.gameObject.activeInHierarchy;}}
        static bool IsConsumable(string id){return R23VRConsumables.ValidGalleryKind(id);}
        static bool IsThrowable(string id){return id=="grapple"||R23VRExplosives.ValidGalleryKind(id)||IsConsumable(id);}

        void SelectThrowable(string id)
        {
            if(throwableArt!=null)
            {
                if(content!=null)throwableArt.SetParent(content,false);
                throwableArt.gameObject.SetActive(false);
            }
            throwableId=IsThrowable(id)?id:null;
            throwableArt=null;
        }

        void DockThrowable()
        {
            if(throwableArt==null && !throwableModels.TryGetValue(throwableId,out throwableArt))
            {
                if(throwableId=="grapple")
                {
                    throwableArt=new GameObject("Gallery grapple gun").transform;
                    throwableArt.SetParent(content,false);
                    Traversal.R25GrappleArt.Build(throwableArt);
                }
                else if(IsConsumable(throwableId))
                {
                    if(ConsumableSource!=null)
                        throwableArt=ConsumableSource.CreateGalleryArt(throwableId,content);
                }
                else if(ThrowableSource!=null)
                    throwableArt=ThrowableSource.CreateGalleryArt(throwableId,content);
                if(throwableArt==null)return;
                throwableModels.Add(throwableId,throwableArt);
            }
            throwableArt.SetParent(content,false);
            throwableArt.SetPositionAndRotation(dockPosition,dockRotation);
            throwableArt.gameObject.SetActive(true);
        }

        bool SampleThrowable(R23HandsInputSnapshot input,bool focused,int primaryHand)
        {
            if(throwableArt==null)DisplayDock();
            if(holder>=0)
            {
                var hand=input.Hand(holder);
                if(!focused||!hand.Tracked||hand.Reserved||!hand.GripHeld)Release();
            }
            var primary=input.Hand(primaryHand);
            if(holder<0&&throwableArt!=null&&primary.GripHeld&&!previousGrip[primaryHand])
            {
                var hand=primaryHand==0?left:right;
                var delta=throwableArt.position-hand.position;
                float distance=delta.magnitude;
                float aim=distance<.00001f?1:Vector3.Dot(R23TrackedGripPose.Forward(hand),delta/distance);
                if(R23GalleryRules.CanGrab(distance,aim,primary.Tracked,primary.Reserved,focused))
                {
                    holder=primaryHand;
                    throwableArt.SetParent(hand,false);
                    throwableArt.localRotation=R23TrackedGripPose.LocalRotation;
                    var offset=throwableId=="grapple"?Vector3.zero:IsConsumable(throwableId)&&ConsumableSource!=null?ConsumableSource.GalleryHeldOffset(throwableId):new Vector3(0,.025f,.055f);
                    throwableArt.localPosition=throwableId=="grapple"?Vector3.zero:throwableArt.localRotation*offset;
                    if(HoldingChanged!=null)HoldingChanged(holder,true);
                }
            }
            previousGrip[0]=input.Left.GripHeld;
            previousGrip[1]=input.Right.GripHeld;
            Publish();
            return false;
        }

        R23GalleryViewState ThrowableState()
        {
            bool ready=IsWeaponReady(throwableId);
            string error=WeaponFailure(throwableId);
            string status=error??(ready?(holder<0?"GRIP TO INSPECT":"RELEASE TO RETURN"):"LOADING");
            string label=throwableId=="grapple"?"GRAPPLE GUN":IsConsumable(throwableId)?V020ItemNames.Item(throwableId):R23GrenadeState.KindLabel(throwableId);
            return new R23GalleryViewState(throwableId,label,status,error,true,ready,!ready&&error==null,holder>=0,false,holder,0,0,0,0,null);
        }
    }
}
#endif
