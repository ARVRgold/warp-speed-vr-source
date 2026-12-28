#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.Builder;
using Ashfall.Modules.Construction;

namespace Ashfall.Integration.Playable.Gallery
{
    public sealed partial class R23LobbyWeaponGallery { internal Transform PaintGalleryRoot {get{return content;}} }
}
namespace Ashfall.Integration.Playable.HandsWeapons
{
    public sealed partial class R23HandsWeapons { internal bool PaintOwned(Transform t){return t.IsChildOf(weapon)||secondaryModel!=null&&t.IsChildOf(secondaryModel);} }
    public static partial class R26WeaponSkins
    {
        internal static void PaintParts(R23PlayableLoop loop,string profile,List<R26PaintTarget> output)
        {
            if(!byProfile.TryGetValue(profile,out var list))return;
            string skin=Effective(profile);Transform gallery=loop.Gallery==null?null:loop.Gallery.PaintGalleryRoot;
            foreach(var e in list){
                if(e.Filter==null||e.Renderer==null||!e.Filter.gameObject.activeInHierarchy||!e.Renderer.enabled||e.Filter.sharedMesh==null)continue;
                bool preview=gallery!=null&&e.Filter.transform.IsChildOf(gallery);
                if(output!=null?!preview:!preview&&!loop.Gameplay.PaintOwned(e.Filter.transform))continue;
                string key="gun/"+profile+"/"+skin+"/"+e.Key;
                if(output!=null)output.Add(new R26PaintTarget(e.Filter,e.Renderer,key));
                else R26PaintLayer.Bind(e.Filter.gameObject,e.Filter.sharedMesh,e.Renderer,R26PaintStudio.Read(key));
            }
        }
        internal static void RefreshPaint(R23PlayableLoop loop)
        {
            foreach(var p in Profiles)if(PlayerPrefs.HasKey("R26Paint/v1/profile/"+p))PaintParts(loop,p,null);
            foreach(var p in BuilderBladeProfiles)if(PlayerPrefs.HasKey("R26Paint/v1/profile/"+p))PaintParts(loop,p,null);
        }
    }
}
namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        internal bool PaintControlPressed(int hand){return pressed[hand]!=null;}
        internal void PaintRebuild(){Build();}
    }
}
namespace Ashfall.Integration.Playable.Appearance
{
    public sealed partial class R23PlayerAppearance
    {
        internal void PaintParts(List<R26PaintTarget> output)
        {
            if(RemoteMode||current==null)return;
            foreach(var f in current.Root.GetComponentsInChildren<MeshFilter>(true)){
                if(f.sharedMesh==null)continue;var r=WornRenderer(f);if(r==null)continue;
                var name=f.sharedMesh.name;if(!name.StartsWith(current.Profile.id+"/",System.StringComparison.Ordinal))continue;
                string key="outfit/"+name+"/"+f.name;
                if(output!=null){if(r.enabled&&r.gameObject.activeInHierarchy)output.Add(new R26PaintTarget(f,r,key));}
                else R26PaintLayer.Bind(f.gameObject,f.sharedMesh,r,R26PaintStudio.Read(key));
            }
        }
    }
}
namespace Ashfall.Integration.Playable.Builder
{
    internal sealed class R26PaintTarget
    {
        internal Transform Node;internal Mesh Mesh;internal Renderer Renderer;internal string Key;internal R26BuilderPiece Piece;
        internal R26PaintTarget(MeshFilter f,Renderer r,string key){Node=f.transform;Mesh=f.sharedMesh;Renderer=r;Key=key;}
        internal R26PaintTarget(Transform t,Mesh mesh,R26BuilderPiece piece){Node=t;Mesh=mesh;Piece=piece;}
    }

    internal static class R26PaintPanel
    {
        internal const string Key="build/panel";
        internal static void Apply(GameObject box,Panel panel)
        {
            string data=R26PaintStudio.Read(Key);if(string.IsNullOrEmpty(data))return;
            Vector3 d=box.transform.localPosition,size=box.transform.localScale;
            float side=Geometry.Side;
            for(int sign=-1;sign<=1;sign+=2){
                var n=(panel.Axis==0?Vector3.right:panel.Axis==1?Vector3.up:Vector3.forward)*sign;
                var up=panel.Axis==1?Vector3.forward:Vector3.up;
                var rot=Quaternion.LookRotation(-n,up);var across=rot*Vector3.right;
                var face=new GameObject("R26 panel paint");face.layer=box.layer;
                var t=face.transform;t.SetParent(box.transform.parent,false);t.localRotation=rot;
                t.localPosition=d+Vector3.Scale(n,size)*.5f;
                float w=Mathf.Abs(Vector3.Dot(across,size)),h=Vector3.Dot(up,size);t.localScale=new Vector3(w,h,1);
                var layer=R26PaintLayer.Bind(face,Resources.GetBuiltinResource<Mesh>("Quad.fbx"),null,data);
                // The quad atlas fills [2,382] pixels. Sample the corresponding portion of the full design at openings.
                float inset=(R26PaintAtlas.Size-4f)/R26PaintAtlas.Size;
                layer.Crop(new Vector4(w/side,h/side,Vector3.Dot(d,across)/side*inset,Vector3.Dot(d,up)/side*inset));
            }
        }
    }
}
#endif
#if UNITY_6000_0_OR_NEWER
namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        bool PaintGearEntry(R26PaintMode mode,string profile,float x,float y)
        {
            if(R26Builder.Ensure(this)==null)return false;
            var studio=R26PaintStudio.Instance;
            if(studio.Mode==mode){PaintControls(false);return true;}
            BuilderChoice("FREEHAND BRUSH",x,y,270,52,false,delegate {studio.Open(mode,profile);Build();});return false;
        }
        void PaintControls(bool map)
        {
            var s=R26PaintStudio.Instance;var b=R26Builder.Instance;title.text="";
            FrontText("FREEHAND BRUSH",330,map?110:72,27,550);
            BuilderSwatches(65,155,78,45,9,7,R26PaintStudio.ColorIndex,delegate(int i){s.ClearNext=false;s.Notice="";R26PaintStudio.ColorIndex=i;R26PaintStudio.Erase=false;Build();});
            BuilderChoice("SIZE   "+(R26PaintStudio.SizeIndex+1)+" / 4",65,385,245,52,false,delegate{R26PaintStudio.SizeIndex=(R26PaintStudio.SizeIndex+1)%4;Build();});
            BuilderChoice("OPACITY   "+UnityEngine.Mathf.RoundToInt(100*R26PaintStudio.Opacities[R26PaintStudio.OpacityIndex])+"%",325,385,245,52,false,delegate{R26PaintStudio.OpacityIndex=(R26PaintStudio.OpacityIndex+1)%3;Build();});
            BuilderChoice("EDGE   "+new[]{"SOFT","MEDIUM","FIRM"}[R26PaintStudio.HardnessIndex],65,449,245,52,false,delegate{R26PaintStudio.HardnessIndex=(R26PaintStudio.HardnessIndex+1)%3;Build();});
            BuilderChoice("MIRROR "+(R26PaintStudio.Mirror?"ON":"OFF"),325,449,245,52,R26PaintStudio.Mirror,delegate{R26PaintStudio.Mirror=!R26PaintStudio.Mirror;Build();});
            BuilderChoice("ERASER",65,513,115,52,R26PaintStudio.Erase,delegate{s.ClearNext=false;s.Notice="";R26PaintStudio.Erase=!R26PaintStudio.Erase;Build();});
            BuilderChoice("CLEAR PART",187,513,138,52,s.ClearNext,delegate{s.ClearNext=!s.ClearNext;s.Notice="";Build();},17);
            BuilderChoice("UNDO",332,513,112,52,false,delegate{if(map)b.Undo();else s.History(false);Build();});
            BuilderChoice("REDO",451,513,119,52,false,delegate{if(map)b.Redo();else s.History(true);Build();});
            FrontText(s.ClearNext?"Tap a surface with the brush to clear its paint.":!string.IsNullOrEmpty(s.Notice)?s.Notice:map?"Close tools, aim at a piece and hold trigger to draw.":"Aim at the model and hold trigger to draw.",320,600,18,570);
            if(s.Mode==R26PaintMode.Outfit)BuilderChoice("TURN OUTFIT",620,604,230,50,false,delegate{GetComponentInParent<R23PlayableLoop>().Preview.TurnPaint(45);});
            if(map){
                BuilderChoice("PAINT OBJECTS",65,638,245,55,false,b.CloseMenu);
                BuilderChoice("FILL TOOL",325,638,245,55,false,delegate{b.SetTool(R26BuilderTool.Paint);Build();});
            } else BuilderChoice("DONE",65,638,245,55,false,delegate{s.Close();Build();});
        }
    }
}
#endif
