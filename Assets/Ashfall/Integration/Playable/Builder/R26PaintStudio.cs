#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.UI;

namespace Ashfall.Integration.Playable.Builder
{
    internal enum R26PaintMode { Off,Weapon,Outfit,Panel }
    internal sealed class R26PaintStudio : MonoBehaviour
    {
        internal static R26PaintStudio Instance;
        internal static int ColorIndex=15,SizeIndex=1,OpacityIndex=2,HardnessIndex=1;
        internal static bool Erase,Mirror;
        internal static readonly float[] Sizes={.006f,.014f,.032f,.075f};
        internal static readonly float[] Opacities={.25f,.55f,1};
        internal static readonly float[] Hardness={.15f,.65f,.95f};
        internal bool ClearNext;
        internal R26PaintMode Mode;internal string Profile,Notice;
        R23PlayableLoop loop;R26Builder builder;
        readonly List<R26PaintTarget> targets=new List<R26PaintTarget>();
        readonly Dictionary<Mesh,MeshCollider> pickers=new Dictionary<Mesh,MeshCollider>();
        static int queryId;Scene queryScene;GameObject panel;R26PaintTarget panelTarget,active;R26PaintLayer layer;
        bool armed,continuous;Vector3 lastPoint,lastNormal;float nextRefresh,nextBindings;
        readonly List<Change> history=new List<Change>();int cursor;
        sealed class Change { public string Key,Before,After; }
        GameObject handle,tip;LineRenderer beam;Material ink,wood;
        internal static string Read(string key){return PlayerPrefs.GetString("R26Paint/v1/"+key,"");}
        internal static void Write(string key,string value){PlayerPrefs.SetString("R26Paint/v1/"+key,value);}
        internal static void Init(R26Builder owner,R23PlayableLoop root)
        {Instance=owner.gameObject.AddComponent<R26PaintStudio>();Instance.loop=root;Instance.builder=owner;}
        internal void Open(R26PaintMode mode,string profile=null)
        {
            Close();Mode=mode;Profile=profile;armed=false;Notice="";nextRefresh=0;
        }
        internal void Close()
        {
            End();ClearNext=false;Mode=R26PaintMode.Off;Profile=null;history.Clear();cursor=0;armed=false;targets.Clear();
            if(panel!=null)Destroy(panel);panel=null;panelTarget=null;HideBrush();DropPickers();
        }
        internal void SetPanel(Transform parent,Vector3 local)
        {
            if(panel==null){panel=GameObject.CreatePrimitive(PrimitiveType.Quad);panel.name="Match build paint canvas";
                var c=panel.GetComponent<Collider>();c.enabled=false;Destroy(c);
                var r=panel.GetComponent<MeshRenderer>();panelTarget=new R26PaintTarget(panel.GetComponent<MeshFilter>(),r,R26PaintPanel.Key);
                R26PaintLayer.Bind(panel,panelTarget.Mesh,r,Read(panelTarget.Key));}
            panel.layer=parent.gameObject.layer;panel.transform.SetPositionAndRotation(parent.TransformPoint(local),parent.rotation);panel.transform.localScale=Vector3.one*.72f;
        }
        void DropPickers()
        {
            if(queryScene.IsValid()&&queryScene.isLoaded)SceneManager.UnloadSceneAsync(queryScene);
            queryScene=default(Scene);pickers.Clear();
        }
        // Isolated, static colliders provide PhysX mesh BVHs. They never participate in locomotion or game queries.
        bool Hit(R26PaintTarget t,Ray world,ref float nearest,out Vector3 point,out Vector3 normal)
        {
            point=normal=Vector3.zero;if(t==null||t.Node==null||t.Mesh==null||!t.Mesh.isReadable||!t.Node.gameObject.activeInHierarchy||t.Renderer!=null&&!t.Renderer.enabled)return false;
            var m=t.Node.worldToLocalMatrix;var ray=new Ray(m.MultiplyPoint3x4(world.origin),m.MultiplyVector(world.direction).normalized);
            if(!t.Mesh.bounds.IntersectRay(ray))return false;
            if(!pickers.TryGetValue(t.Mesh,out var picker)){
                if(!queryScene.IsValid())queryScene=SceneManager.CreateScene("R26 brush surface queries "+(++queryId),new CreateSceneParameters(LocalPhysicsMode.Physics3D));
                var go=new GameObject("Brush pick mesh");SceneManager.MoveGameObjectToScene(go,queryScene);
                picker=go.AddComponent<MeshCollider>();picker.sharedMesh=t.Mesh;pickers.Add(t.Mesh,picker);
            }
            if(!picker.Raycast(ray,out var hit,float.MaxValue))return false;
            point=t.Node.TransformPoint(hit.point);float distance=Vector3.Dot(point-world.origin,world.direction);
            if(distance<0||distance>=nearest)return false;nearest=distance;
            normal=m.transpose.MultiplyVector(hit.normal).normalized;return true;
        }
        internal void Step(R26BuilderHand hand,R26PaintTarget piece=null,bool sceneTool=false)
        {
            if(!hand.Tracked){End();armed=false;HideBrush();return;}
            if(!hand.Trigger)armed=true;
            float nearest=sceneTool?60:10;var ray=new Ray(hand.Origin,hand.Direction.normalized);
            R26PaintTarget target=null;Vector3 p=Vector3.zero,n=Vector3.up;
            if(sceneTool){if(Hit(piece,ray,ref nearest,out p,out n))target=piece;}
            else foreach(var t in targets){if(Hit(t,ray,ref nearest,out var q,out var f)){target=t;p=q;n=f;}}
            float radius=Sizes[SizeIndex]*(sceneTool?5:Mode==R26PaintMode.Outfit?1.8f:1f);
            Brush(hand, target!=null?p:ray.GetPoint(.32f),target!=null,radius);
            if(!hand.Trigger){End();return;}
            if(!armed)return;
            if(target==null||active!=null&&active.Node!=target.Node){End();continuous=false;}
            if(target==null)return;
            if(active==null){
                active=target;layer=active.Node.GetComponent<R26PaintLayer>()??active.Node.gameObject.AddComponent<R26PaintLayer>();
                layer.Configure(target.Mesh,target.Renderer,Value(target));continuous=false;
            }
            Vector3 previous=target.Node.TransformPoint(lastPoint);
            if(ClearNext){
                ClearNext=false;Notice="";layer.Configure(target.Mesh,target.Renderer,"");End();armed=false;
                if(!sceneTool)loop.UI.PaintRebuild();return;
            }
            if(continuous&&(p-previous).sqrMagnitude<radius*radius*.08f)return;
            Vector3 a=continuous&&Vector3.Dot(n,target.Node.TransformDirection(lastNormal))>.70f&&Vector3.Distance(p,previous)<radius*12?previous:p;
            var mark=R26PaintMark.Make(target.Node,a,p,n,radius,Erase?255:ColorIndex,Opacities[OpacityIndex],Hardness[HardnessIndex]);
            if(!layer.Add(mark)){if(Notice!="SURFACE UNAVAILABLE"){Notice="SURFACE UNAVAILABLE";if(!sceneTool)loop.UI.PaintRebuild();}return;}
            if(Mirror){
                float mid=target.Mesh.bounds.center.x;mark.From.x=2*mid-mark.From.x;mark.To.x=2*mid-mark.To.x;mark.Normal.x=-mark.Normal.x;layer.Add(mark);
            }
            continuous=true;lastPoint=target.Node.InverseTransformPoint(p);lastNormal=target.Node.InverseTransformDirection(n);
        }
        string Value(R26PaintTarget t){return t.Piece!=null?t.Piece.paint??"":Read(t.Key);}
        internal void End()
        {
            if(layer!=null&&active!=null){
                string before=Value(active),after=layer.Finish();
                if(before!=after){
                    if(active.Piece!=null){var s=builder.Scene;s.BeginStep("BRUSH");s.Edit(active.Piece.id);active.Piece.paint=after;s.Commit(active.Piece);s.EndStep();}
                    else{if(cursor<history.Count)history.RemoveRange(cursor,history.Count-cursor);if(history.Count==24){history.RemoveAt(0);cursor--;}
                        history.Add(new Change{Key=active.Key,Before=before,After=after});cursor++;
                        SaveSlot(active.Key,after);}
                }
            }
            active=null;layer=null;continuous=false;
        }
        void SaveSlot(string key,string value)
        {
            Write(key,value);if(Mode==R26PaintMode.Weapon)PlayerPrefs.SetInt("R26Paint/v1/profile/"+Profile,1);
            PlayerPrefs.Save();nextBindings=0;
            foreach(var t in targets)if(t.Key==key&&t.Node!=null)R26PaintLayer.Bind(t.Node.gameObject,t.Mesh,t.Renderer,value);
            if(Mode==R26PaintMode.Outfit&&loop.Appearance!=null)loop.Appearance.PaintParts(null);
        }
        internal void History(bool redo)
        {
            End();if(redo?cursor>=history.Count:cursor<=0)return;var c=history[redo?cursor++:--cursor];SaveSlot(c.Key,redo?c.After:c.Before);
        }
        internal void RefreshTargets()
        {
            targets.Clear();
            if(Mode==R26PaintMode.Weapon)R26WeaponSkins.PaintParts(loop,Profile,targets);
            if(Mode==R26PaintMode.Outfit&&loop.Preview!=null&&loop.Preview.Visible&&loop.Preview.PaintAppearance!=null)loop.Preview.PaintAppearance.PaintParts(targets);
            if(Mode==R26PaintMode.Panel&&panelTarget!=null)targets.Add(panelTarget);
        }
        void LateUpdate()
        {
            if(loop==null||!loop.Ready)return;
            if(Time.unscaledTime>=nextBindings&&active==null){nextBindings=Time.unscaledTime+1;R26WeaponSkins.RefreshPaint(loop);}
            if(Mode==R26PaintMode.Off){
                if(builder.Phase!=R26BuilderPhase.Edit||builder.MenuOpen||builder.Tool!=R26BuilderTool.Brush){End();HideBrush();if(pickers.Count>0)DropPickers();}
                return;
            }
            if(Mode==R26PaintMode.Weapon&&(loop.UI.WeaponSkinViewed!=Profile)||Mode==R26PaintMode.Outfit&&loop.UI.Page!=R23UiPage.Appearance||Mode==R26PaintMode.Panel&&!loop.UI.BuilderHubOpen){Close();return;}
            if(Time.unscaledTime>=nextRefresh){RefreshTargets();nextRefresh=Time.unscaledTime+.3f;}
            var frame=builder.PaintFrame();
            bool off=Mode==R26PaintMode.Weapon&&loop.Gallery!=null&&loop.Gallery.HoldingHand>=0;
            int dominant=loop.UI.Settings.DominantHand==0?0:1;
            int hand=off?1-loop.Gallery.HoldingHand:dominant;
            if(loop.UI.PaintControlPressed(hand)){End();armed=false;return;}
            Step(hand==dominant?frame.Tool:frame.Off);
        }
        static GameObject Part(PrimitiveType type,Transform parent,Material mat,Vector3 pos,Vector3 size)
        {
            var go=GameObject.CreatePrimitive(type);var c=go.GetComponent<Collider>();c.enabled=false;Destroy(c);
            go.layer=2;go.transform.SetParent(parent,false);go.transform.localPosition=pos;go.transform.localScale=size;go.GetComponent<MeshRenderer>().sharedMaterial=mat;return go;
        }
        void Brush(R26BuilderHand hand,Vector3 point,bool hit,float radius)
        {
            if(handle==null){
                handle=new GameObject("VR paintbrush");ink=new Material(Shader.Find("Universal Render Pipeline/Unlit"));wood=new Material(ink);wood.color=new Color(.31f,.18f,.08f);
                var shaft=Part(PrimitiveType.Cylinder,handle.transform,wood,new Vector3(0,0,.048f),new Vector3(.014f,.055f,.014f));shaft.transform.localRotation=Quaternion.Euler(90,0,0);
                Part(PrimitiveType.Sphere,handle.transform,ink,new Vector3(0,0,.112f),new Vector3(.019f,.019f,.042f));
                tip=Part(PrimitiveType.Sphere,handle.transform,ink,Vector3.zero,Vector3.one*.008f);
                beam=handle.AddComponent<LineRenderer>();beam.sharedMaterial=ink;beam.positionCount=2;beam.widthMultiplier=.0018f;beam.useWorldSpace=true;
            }
            handle.SetActive(true);handle.transform.SetPositionAndRotation(hand.Origin,Quaternion.LookRotation(hand.Direction));
            ink.color=Erase?Color.white:R26BuilderRules.PaletteColor(ColorIndex);
            beam.SetPosition(0,hand.Origin+hand.Direction*.127f);beam.SetPosition(1,point);beam.enabled=hit;
            tip.SetActive(hit);tip.transform.position=point;tip.transform.localScale=Vector3.one*Mathf.Clamp(radius*.22f,.002f,.01f);
        }
        void HideBrush(){if(handle!=null&&handle.activeSelf)handle.SetActive(false);}
        void OnApplicationPause(bool paused){if(paused)End();}
        void OnDestroy(){Close();if(handle!=null)Destroy(handle);if(ink!=null)Destroy(ink);if(wood!=null)Destroy(wood);if(Instance==this)Instance=null;}
    }
}
#endif
