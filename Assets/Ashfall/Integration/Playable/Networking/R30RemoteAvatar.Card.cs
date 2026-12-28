#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Speed;using Ashfall.Integration.Playable.UI;using Ashfall.Integration.Playable.UI.Zine;using UnityEngine;using UnityEngine.Rendering;
namespace Ashfall.Integration.Playable.Networking
{
    // 0.3.0 spec 8.4: a friend's level over their name and the patch they pinned to their tag beside it. Both come from their
    // card (SpeedRoom); without one the tag is the plain name it always was.
    public sealed partial class R24LanRemoteAvatar
    {
        TextMesh cardLevel;MeshRenderer cardPatch;Material cardPatchInk;string cardShown;float cardLook;
        internal Vector3 HandAt(int hand){return hand==0?left.position:right.position;}
        /// <summary>The last pose that came in, and where the smoothed feet are.</summary>
        internal R24LanPose Heard{get{return target;}}
        internal Vector3 FeetAt{get{return transform.position;}}
        /// <summary>From the body the race carries (0.5.2) back to where the received positions have it: the road a friend leaves lies on the way they really flew, not on the predicted one.</summary>
        internal Vector3 Behind{get{return carried?heardFeet-transform.position:Vector3.zero;}}
        /// <summary>The hand without the gun.</summary>
        internal int FreeHand{get{return remoteHand==0?1:0;}}
        internal Vector3 ChestAt{get{return head.position+Vector3.down*.42f;}}
        void PresentCard()
        {
            if(!nameTag.gameObject.activeSelf||Time.unscaledTime<cardLook)return;cardLook=Time.unscaledTime+.5f;
            var card=SpeedRoom.CardOf(Actor);string now=card==null||!card.Known?"":card.Level+"/"+card.Patch+"/"+card.Plate+"/"+liveName;if(now==cardShown)return;cardShown=now;
            if(cardPatch!=null){Destroy(cardPatch.gameObject);cardPatch=null;}if(cardPatchInk!=null){Destroy(cardPatchInk);cardPatchInk=null;}
            if(now==""){if(cardLevel!=null)cardLevel.gameObject.SetActive(false);return;}
            if(cardLevel==null){
                var child=new GameObject("Remote level").transform;child.SetParent(nameTag,false);child.gameObject.layer=18;child.localPosition=new Vector3(0,.135f,0);
                cardLevel=child.gameObject.AddComponent<TextMesh>();cardLevel.font=Resources.Load<Font>("R23InventoryUI");cardLevel.fontSize=64;cardLevel.characterSize=.0135f;cardLevel.richText=false;cardLevel.anchor=TextAnchor.MiddleCenter;cardLevel.alignment=TextAlignment.Center;cardLevel.color=new Color(1f,.80f,.20f);R26WorldText.BindThroughWalls(cardLevel);
            }
            cardLevel.gameObject.SetActive(true);cardLevel.text="LEVEL "+card.Level;
            var picture=card.Patch.Length==0?null:R23VrUI.PatchPicture(card.Patch,card.Plate);if(picture==null)return;
            float half=0;var text=nameTag.GetComponent<MeshRenderer>();if(text!=null)half=text.localBounds.extents.x;half=Mathf.Clamp(half,.08f,.9f);
            cardPatchInk=ZineMaterials.Photo(picture,0f);cardPatchInk.SetFloat("_Backdrop",0f);cardPatchInk.SetFloat("_ZWrite",0f);cardPatchInk.renderQueue=3000;cardPatchInk.SetFloat("_SrcBlend",(float)BlendMode.SrcAlpha);cardPatchInk.SetFloat("_DstBlend",(float)BlendMode.OneMinusSrcAlpha);
            const float edge=.27f;cardPatch=TornMesh.Attach(nameTag,"Remote patch",TornMesh.Get(new Vector2(edge,edge),0,ZineEdge.Clean,Color.white),cardPatchInk,0,0);cardPatch.gameObject.layer=18;cardPatch.transform.localPosition=new Vector3(-half-edge*.5f-.05f,.045f,0);cardPatch.transform.localRotation=Quaternion.Euler(0,0,6);
        }
        void DisposeCard(){if(cardPatchInk!=null)Destroy(cardPatchInk);}
    }
}
#endif
