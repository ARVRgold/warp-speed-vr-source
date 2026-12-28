#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
namespace Ashfall.Integration.Playable.Gallery
{
    // r23 SKINS23 menu occlusion. The r22 weapons page draws its skin board on the left half of the menu board
    // (UI/R26VrUI.WeaponSkins.cs), but the preview gun still docked 1.15 m in front of the board centre, so the cards
    // covered it. On the menu anchor the dock now starts 0.4 m in front of the board's right half. After every dock,
    // the docked meshes' bounds are projected from the viewer's eye onto the board, and the gun is shifted so its
    // silhouette lands in the free right-hand area: clear of the skin cards and PAGE buttons on the left, and of the
    // weapon name and arrows below. A gun too long for that area keeps its muzzle end on the area's left edge and runs
    // past the board's right edge into the open backdrop. The 0.4 m gap keeps parallax small: a 0.4 m lean moves the
    // projection by at most about 12 cm (sized from the nearest corner), and the margins include that. The fit eye is the nominal eye of the lobby slot the player
    // stands in (spacing from R26VRRig.MenuMemberOffset), not the live head, so a docked gun never chases head motion,
    // and the same gun always docks in the same place.
    public sealed partial class R23LobbyWeaponGallery
    {
        // Menu-anchor space, metres. The board spans x -1.1..1.1 and y -.6875...6875 (R23VrUI.FrontPoint) and faces -z.
        static readonly Vector3 MenuDockBase=new Vector3(.62f,.20f,-.40f);
        // Free board area for the gun's projection: right of the skin cards (x -.06) and the PAGE > button (x .103),
        // inside the board edge (x 1.1), above the weapon name (y -.28) and below the PAGE buttons (y .468).
        // 0.2.1: the v020 gear sheet (V020VrUI.Gear, shifted .54 m left) ends at about x .35, so a long gun's muzzle
        // must start at .40 or more, or it covers the sheet's right column (skins, scroll bar).
        const float FreeLeft=.40f,FreeRight=1.07f,FreeBottom=.032f,FreeTop=.44f,LeanAllowance=.4f,SlotSpacing=.8f,RowSpacing=.9f;
        // Lobby slot 0 standing eye (R23Lobby.Spawn, head 1.65 m) in anchor space.
        static readonly Vector3 MenuDockSlotEye=new Vector3(-.1f,.35f,-2.25f);
        readonly List<MeshFilter> menuDockFilters=new List<MeshFilter>();
        // Evidence: the fitted dock and the eye it was fitted for, in anchor space, and the gun's projected board area.
        public Vector3 MenuDockLocal {get;private set;}
        public Vector3 MenuDockEyeLocal {get;private set;}
        public Rect MenuDockProjection {get;private set;}
        public bool MenuDockFitted {get;private set;}
        public static Rect MenuDockFreeArea {get{return Rect.MinMaxRect(FreeLeft,FreeBottom,FreeRight,FreeTop);}}

        void DisplayDock(){DisplayDockPose();FitMenuDock();}

        // The nominal eye of the lobby slot nearest the head: slot columns are .8 m apart and rows .9 m.
        Vector3 MenuDockEye()
        {
            Vector3 live=dockAnchor.InverseTransformPoint(head.transform.position),eye=MenuDockSlotEye;
            if(float.IsNaN(live.x)||float.IsNaN(live.z)||live.z>-.9f||live.z<-9||Mathf.Abs(live.x)>4)return eye;
            eye.x+=Mathf.Round((live.x-eye.x)/SlotSpacing)*SlotSpacing;eye.z+=Mathf.Round((live.z-eye.z)/RowSpacing)*RowSpacing;
            if(eye.z>-1.35f)eye.z=-1.35f;
            return eye;
        }

        // Always starts from MenuDockBase and runs a fixed number of passes, so one gun seen from one slot always gets the
        // same dock, whichever call (browse, release, late model load) docked it.
        void FitMenuDock()
        {
            MenuDockFitted=false;if(floating||dockAnchor==null||holder>=0||content==null||head==null)return;
            Vector3 eye=MenuDockEye(),start=dockAnchor.TransformPoint(MenuDockBase);MenuDockEyeLocal=eye;
            if(dockPosition!=start){dockPosition=start;DisplayDockPose();}
            Rect seen=new Rect();Vector3 local=MenuDockBase;
            for(int pass=0;pass<4;pass++)
            {
                local=dockAnchor.InverseTransformPoint(dockPosition);
                float near;if(!ProjectDockedPreview(eye,local,out seen,out near)){MenuDockLocal=local;return;}
                float board=-eye.z,gun=local.z-eye.z;if(gun<.3f||gun>=board||near<.3f){MenuDockLocal=local;MenuDockProjection=seen;return;}
                if(pass==3)break;
                // Leaning moves the nearest corners' projection most, so they size the margin.
                float margin=LeanAllowance*(board-near)/near,left=FreeLeft+margin,right=FreeRight,bottom=FreeBottom+margin,top=FreeTop-margin;
                float dx=seen.width<=right-left?(left+right)*.5f-seen.center.x:left-seen.xMin;
                float dy=seen.height<=top-bottom?(bottom+top)*.5f-seen.center.y:bottom-seen.yMin;
                // A shift at the gun's depth moves its projection by board/gun times as much.
                float scale=gun/board;Vector3 next=new Vector3(Mathf.Clamp(local.x+dx*scale,-.2f,1.8f),Mathf.Clamp(local.y+dy*scale,-.6f,.8f),local.z);
                dockPosition=dockAnchor.TransformPoint(next);DisplayDockPose();
            }
            MenuDockLocal=local;MenuDockProjection=seen;MenuDockFitted=true;
        }

        // Board-plane (anchor z = 0) rectangle covered by the bounds of every visible preview mesh near the dock, seen from eye,
        // and the depth from the eye of the nearest bounds corner.
        bool ProjectDockedPreview(Vector3 eye,Vector3 dock,out Rect area,out float nearest)
        {
            area=new Rect();nearest=float.MaxValue;bool found=false;float x0=0,x1=0,y0=0,y1=0;var toAnchor=dockAnchor.worldToLocalMatrix;
            menuDockFilters.Clear();content.GetComponentsInChildren(false,menuDockFilters);
            foreach(var filter in menuDockFilters)
            {
                if(filter==null||filter.sharedMesh==null||filter.name.StartsWith("R23 feedback",StringComparison.Ordinal))continue;
                var renderer=filter.GetComponent<MeshRenderer>();if(renderer==null||!renderer.enabled)continue;
                var bounds=filter.sharedMesh.bounds;var pose=toAnchor*filter.transform.localToWorldMatrix;
                if((pose.MultiplyPoint3x4(bounds.center)-dock).sqrMagnitude>2.56f)continue; // only meshes docked with the gun
                for(int corner=0;corner<8;corner++)
                {
                    var p=pose.MultiplyPoint3x4(bounds.center+Vector3.Scale(bounds.extents,new Vector3((corner&1)==0?-1:1,(corner&2)==0?-1:1,(corner&4)==0?-1:1)));
                    float depth=p.z-eye.z;if(depth<.05f)return false;nearest=Mathf.Min(nearest,depth);
                    float t=-eye.z/depth,x=eye.x+(p.x-eye.x)*t,y=eye.y+(p.y-eye.y)*t;
                    if(!found){x0=x1=x;y0=y1=y;found=true;}else{x0=Mathf.Min(x0,x);x1=Mathf.Max(x1,x);y0=Mathf.Min(y0,y);y1=Mathf.Max(y1,y);}
                }
            }
            if(found)area=Rect.MinMaxRect(x0,y0,x1,y1);
            return found;
        }
    }
}
#endif
