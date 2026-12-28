#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using Ashfall.Integration.Playable.UI.Zine;
namespace Ashfall.Integration.Playable.Input
{
    public sealed partial class R23WeaponWheel:MonoBehaviour
    {
        readonly R23WeaponWheelState state=new R23WeaponWheelState();readonly List<UnityEngine.Object> owned=new List<UnityEngine.Object>();
        readonly Dictionary<string,Texture2D> textures=new Dictionary<string,Texture2D>();readonly Transform[] cards=new Transform[R23WeaponWheelRules.MaximumSlots];
        Transform head,root,pointer;Vector3 anchor;Shader uiShader;Func<string,int,bool> equip;Action backpack,quickToggle;Func<bool> revive;
        public bool Ready {get;private set;}public string Failure {get;private set;}public bool Active {get{return state.Active;}}
        public int HighlightedSector {get{return state.HighlightedSector;}}public string LastRejectedId {get;private set;}
        public event Action<bool> ActiveChanged;public event Action<R23WeaponWheelRequest> RequestAccepted;
        Transform bag;bool utilities=true;
        /// <summary>The backpack and the paddles on the wheel. Off in THE PIT, where you carry only what you find.</summary>
        public bool Utilities {get{return utilities;}set{if(utilities==value)return;utilities=state.Utilities=value;if(bag!=null)bag.gameObject.SetActive(value);stale=true;}}
        public Vector3 Center {get{return root==null?Vector3.zero:root.position;}}
        public void Initialize(Transform view,Func<string,int,bool> tryEquip,Action openBackpack=null,Action toggleHeldItem=null,Func<bool> tryEquipRevive=null)
        {
            if(root!=null||view==null||tryEquip==null)throw new ArgumentException("One head and an accepted inventory equip callback required");
            head=view;equip=tryEquip;backpack=openBackpack;quickToggle=toggleHeldItem;revive=tryEquipRevive;
            try{uiShader=Resources.Load<Shader>("R23VrUi");if(uiShader==null)throw new InvalidOperationException("UI shader required");
                root=new GameObject("Source A-held owned weapon wheel").transform;root.gameObject.SetActive(false);root.localScale=Vector3.one*R23WeaponWheelRules.DisplayScale;
                InitializeLook();
                var bagTexture=Resources.Load<Texture2D>("R23SourceUI/backpack_r23_backpack");
                var bagShader=Resources.Load<Shader>("R23SourceIcon");
                if(bagTexture==null||bagShader==null)throw new InvalidOperationException("Backpack wheel art missing");
                var bagMaterial=new Material(bagShader){renderQueue=4124};owned.Add(bagMaterial);
                bagMaterial.SetTexture("_IconTex",bagTexture);
                bag=Shape("Backpack picture",Quad(.150f,.100f),bagMaterial,root);bag.localPosition=At(4,.224f);
                InitializeDropRing();Ready=true;UpdateSlots();UpdateHighlight();
            }catch(Exception error){Failure=error.ToString();Ready=false;if(root!=null)root.gameObject.SetActive(false);}
        }
        public void SetSlots(params R23WeaponWheelSlot[] slots){SetInventorySlots(Math.Max(3,slots==null?0:slots.Length),slots);}
        public void SetInventorySlots(int capacity,params R23WeaponWheelSlot[] slots)
        {
            bool was=Active,changed=state.Capacity!=capacity;
            if(slots==null||capacity<3||capacity>R23WeaponWheelRules.MaximumSlots||slots.Length>capacity)throw new ArgumentException("Live inventory slots exceed source capacity");
            for(int i=0;i<R23WeaponWheelRules.MaximumSlots;i++){var old=state.Slot(i);var next=i<slots.Length?slots[i]:null;if((old==null)!=(next==null)||(old!=null&&next!=null&&(old.Id!=next.Id||old.Label!=next.Label||old.WeaponId!=next.WeaponId||old.CanEquip!=next.CanEquip||old.Count!=next.Count||old.Equipped!=next.Equipped||old.Empty!=next.Empty)))changed=true;else if(old!=null&&(old.Rounds!=next.Rounds||old.Reserve!=next.Reserve||old.Detail!=next.Detail))counted=true;}
            state.SetSlots(slots,capacity);if(Ready){if(changed)UpdateSlots();SyncVisibility(was);UpdateHighlight();}
        }
        public void Cancel(){pendingDropId=null;bool was=Active;state.Cancel();SyncVisibility(was);}
        // Root combines session focus, aim tracking, alive/game input and menu/backpack
        // availability into valid. This component never pauses gameplay or emits jump.
        public bool Step(float seconds,bool aHeld,bool valid,Ray aim,Vector3 locomotionAnchor,int primaryHand=1)
        {
            if(!Ready)return false;bool was=Active;valid=valid&&Finite(aim.origin)&&Finite(aim.direction)&&aim.direction.sqrMagnitude>.000001f&&Finite(locomotionAnchor)&&head!=null&&isActiveAndEnabled;
            if(was&&valid){root.position+=locomotionAnchor-anchor;anchor=locomotionAnchor;}
            PollDropConfirmation(valid,primaryHand);int pointed=was&&valid?Point(aim):-1;var request=state.Step(seconds,aHeld,valid,pointed,primaryHand);
            if(!was&&Active){Open(aim,locomotionAnchor);Point(aim);}
            SyncVisibility(was);UpdateHighlight();UpdateDropProgress(primaryHand);if(request==null)return false;
            bool accepted=false;if(request.Action==R23WeaponWheelAction.Drop){accepted=RequestDrop(request);LastRejectedId=accepted?null:request.Id;}
            else if(request.Action==R23WeaponWheelAction.Equip){accepted=equip(request.Id,request.Hand);LastRejectedId=accepted?null:request.Id;}
            else if(request.Action==R23WeaponWheelAction.Revive){accepted=Utilities&&revive!=null&&revive();LastRejectedId=accepted?null:request.Id;}
            else if(request.Action==R23WeaponWheelAction.Backpack&&backpack!=null&&Utilities){backpack();accepted=true;}
            else if(request.Action==R23WeaponWheelAction.QuickToggle&&quickToggle!=null){quickToggle();accepted=true;}
            if(accepted&&RequestAccepted!=null)RequestAccepted(request);return accepted;
        }
        void Open(Ray aim,Vector3 locomotionAnchor)
        {
            anchor=locomotionAnchor;root.position=aim.origin+aim.direction.normalized*R23WeaponWheelRules.OpenDistance;Vector3 forward=root.position-head.position;if(forward.sqrMagnitude<.0001f)forward=head.forward;
            Vector3 up=Vector3.up;if(Mathf.Abs(Vector3.Dot(forward.normalized,up))>.95f){up=-head.forward;if(Vector3.Cross(forward,up).sqrMagnitude<.0001f)up=Vector3.forward;if(Vector3.Cross(forward,up).sqrMagnitude<.0001f)up=Vector3.right;}
            root.rotation=Quaternion.LookRotation(forward,up);root.localScale=Vector3.one*R23WeaponWheelRules.DisplayScale;
        }
        int Point(Ray ray)
        {
            var origin=root.InverseTransformPoint(ray.origin);var direction=root.InverseTransformVector(ray.direction);pointer.gameObject.SetActive(false);if(Mathf.Abs(direction.z)<=.0001f)return -1;
            float distance=-origin.z/direction.z;if(float.IsNaN(distance)||float.IsInfinity(distance)||distance<=0)return -1;Vector3 hit=origin+direction*distance;if(!Finite(hit))return -1;
            var xy=Vector2.ClampMagnitude(new Vector2(hit.x,hit.y),.34f);pointer.localPosition=new Vector3(xy.x,xy.y,-.012f);pointer.gameObject.SetActive(true);return R23WeaponWheelRules.Sector(hit.x,hit.y);
        }
        void SyncVisibility(bool before){if(!Active)HideDropRing();if(root!=null)root.gameObject.SetActive(Active&&Ready&&isActiveAndEnabled);if(before!=Active&&ActiveChanged!=null)ActiveChanged(Active);}
        void UpdateSlots()
        {
            Watch();stale=false;RealPictures=DrawnIcons=0;
            for(int i=0;i<cards.Length;i++){if(cards[i]!=null){cards[i].gameObject.SetActive(false);foreach(var filter in cards[i].GetComponentsInChildren<MeshFilter>(true))if(filter.sharedMesh!=null&&owned.Remove(filter.sharedMesh))Destroy(filter.sharedMesh);foreach(var renderer in cards[i].GetComponentsInChildren<Renderer>(true))if(renderer.sharedMaterial!=null&&owned.Remove(renderer.sharedMaterial))Destroy(renderer.sharedMaterial);Destroy(cards[i].gameObject);}var card=new GameObject("Live owned inventory slot "+i).transform;card.gameObject.layer=5;cards[i]=card;card.SetParent(root,false);card.localPosition=At(R23WeaponWheelRules.SectorForSlot(i),.215f);var row=state.Slot(i);if(row==null)continue;
                Texture2D texture;var key=row.WeaponId;if(PutPicture(card,key,row.Stars)){RealPictures++;continue;}if(!textures.TryGetValue(key,out texture)){byte[] bytes=R23WeaponWheelIcons.Read(key);if(bytes!=null){texture=new Texture2D(2,2,TextureFormat.RGBA32,false,false);if(!texture.LoadImage(bytes,true))throw new InvalidOperationException("Source weapon icon "+key);texture.filterMode=FilterMode.Bilinear;texture.wrapMode=TextureWrapMode.Clamp;owned.Add(texture);}textures[key]=texture;}
                if(texture!=null){DrawnIcons++;var shader=Resources.Load<Shader>("R23SourceIcon");if(shader==null)throw new InvalidOperationException("Source icon shader");var mat=new Material(shader);owned.Add(mat);mat.SetTexture("_IconTex",texture);mat.SetColor("_Tint",IconInk(key,row.Stars));mat.renderQueue=4124;float iconWidth=.18432f,iconHeight=iconWidth*texture.height/texture.width;if(iconHeight>.115f){float fit=.115f/iconHeight;iconWidth*=fit;iconHeight*=fit;}var icon=Shape("Original weapon icon "+key,Quad(iconWidth,iconHeight),mat,card);icon.localPosition=new Vector3(0,0,-.022f);if(key=="knife"||key=="katana"||key=="excalibur"||key=="cyberblade")icon.localRotation=Quaternion.Euler(0,0,180);}
            }
            paperStale=lettersStale=true;
        }
        Material Material(Color color){var material=new Material(uiShader);owned.Add(material);material.SetColor("_Color",color);material.renderQueue=4120;return material;}
        Transform Shape(string label,Mesh mesh,Material material,Transform parent){owned.Add(mesh);var go=new GameObject(label);go.layer=5;go.transform.SetParent(parent,false);go.AddComponent<MeshFilter>().sharedMesh=mesh;var renderer=go.AddComponent<MeshRenderer>();renderer.sharedMaterial=material;renderer.shadowCastingMode=ShadowCastingMode.Off;renderer.receiveShadows=false;renderer.sortingOrder=Above;return go.transform;}
        void LateUpdate(){Refresh();}
        static Vector3 At(int sector,float radius){float a=(90-sector*45)*Mathf.Deg2Rad;return new Vector3(Mathf.Cos(a)*radius,Mathf.Sin(a)*radius,-.018f);}
        static Mesh Quad(float width,float height){return Mesh(new[]{new Vector3(-width/2,-height/2,0),new Vector3(width/2,-height/2,0),new Vector3(width/2,height/2,0),new Vector3(-width/2,height/2,0)},new[]{0,1,2,0,2,3},new[]{Vector2.zero,Vector2.right,Vector2.one,Vector2.up});}
        static Mesh Mesh(Vector3[] vertices,int[] triangles,Vector2[] uv){var mesh=new Mesh();mesh.vertices=vertices;mesh.triangles=triangles;var colors=new Color[vertices.Length];for(int i=0;i<colors.Length;i++)colors[i]=Color.white;mesh.colors=colors;if(uv!=null)mesh.uv=uv;mesh.RecalculateBounds();return mesh;}
        static bool Finite(Vector3 v){return !(float.IsNaN(v.x)||float.IsInfinity(v.x)||float.IsNaN(v.y)||float.IsInfinity(v.y)||float.IsNaN(v.z)||float.IsInfinity(v.z));}
        static Color Hex(string code){Color value;ColorUtility.TryParseHtmlString("#"+code,out value);return value;}
        public Vector3 FixtureSectorPoint(int sector,float radius=.215f){if(root==null||sector<0||sector>7)throw new ArgumentOutOfRangeException("sector");return root.TransformPoint(At(sector,radius));}
        public bool FixtureVisible {get{return root!=null&&root.gameObject.activeInHierarchy;}}
        public string StatusText {get{int slot=SlotAt(state.HighlightedSector);var row=slot>=0?state.Slot(slot):null;return row!=null?row.Label:!utilities?"":state.HighlightedSector==4?"BACKPACK":state.HighlightedSector==3?"REVIVE PADDLES":"";}}
        public int InteriorTextCount {get{if(root==null)return 0;int count=0;foreach(var text in root.GetComponentsInChildren<TextMesh>(true))count++;return count;}}
        void OnDisable(){Cancel();}
        void OnDestroy(){Unwatch();state.Cancel();if(root!=null)Destroy(root.gameObject);foreach(var item in owned)if(item!=null)Destroy(item);owned.Clear();textures.Clear();}
    }
}
#endif
