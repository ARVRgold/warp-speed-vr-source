#if UNITY_6000_0_OR_NEWER
using Ashfall.Core;using Ashfall.Modules.WeaponHandling;using System;using System.Collections;using System.Collections.Generic;using UnityEngine;
namespace Ashfall.Integration.Playable.HandsWeapons {
 public sealed class R24M60View:MonoBehaviour {
  R23Visuals visuals;Transform art,cover,box,belt,handle,carrier,offered,held,arrow;internal bool ReloadArrows=true;internal bool CueWanted;internal Vector3 CueWorld,CueDirectionWorld;internal Transform OfferedBox{get{return offered;}}
  R24M60Owner contactOwner;bool previousGrip;
  Vector3 contactCorrection,boxGrip;bool initialized;R26M60BeltPresentation advancingBelt;
  public bool Ready{get;private set;}public string Failure{get;private set;}public Transform Model{get;private set;}public Transform Muzzle{get;private set;}public Transform Flash{get;private set;}
  public void InitializeModel(Transform sourceModel){if(initialized||sourceModel==null)throw new ArgumentException("M60 actual source model required");initialized=true;Model=sourceModel;StartCoroutine(Guard(Load()));}
  IEnumerator Guard(IEnumerator work){var jobs=new Stack<IEnumerator>();jobs.Push(work);while(jobs.Count>0){object value;try{var top=jobs.Peek();if(!top.MoveNext()){jobs.Pop();continue;}value=top.Current;}catch(Exception e){Failure=e.ToString();yield break;}var nested=value as IEnumerator;if(nested!=null)jobs.Push(nested);else yield return value;}Ready=true;}
  IEnumerator Load(){visuals=new R23Visuals();art=Node("Source complete main M60 body",Model);cover=Node("Source hinged M60 cover",Model);cover.localPosition=V(R24M60Definition.CoverHome);handle=Node("Source M60 actual charging knob",Model);handle.localPosition=V(R24M60Definition.HandleHome);box=Node("Source donor detachable M60 box",Model);belt=Node("Source donor eight linked M60 cartridges",Model);offered=Node("Source M60 offered donor box",Model);held=Node("Source M60 support-held donor box",transform);
   var raw=Node("Source untransformed M60 mesh decode",Model);yield return visuals.Load("m60-main",raw);foreach(var renderer in raw.GetComponentsInChildren<MeshRenderer>()){Transform target=renderer.name.StartsWith("Cover/",StringComparison.Ordinal)?cover:renderer.name.StartsWith("Bolt/",StringComparison.Ordinal)?handle:art;renderer.transform.SetParent(target,false);if(renderer.name=="Body/6")carrier=renderer.transform;}Destroy(raw.gameObject);
   raw=Node("Source M60 reload donor decode",Model);yield return visuals.Load("m60-donor",raw);foreach(var renderer in raw.GetComponentsInChildren<MeshRenderer>()){bool magazine=renderer.name.StartsWith("Magazine/",StringComparison.Ordinal);renderer.transform.SetParent(magazine?box:belt,false);if(magazine){foreach(var parent in new[]{offered,held}){var copy=Node("Original M60 donor magazine",parent);R26WeaponSkins.BindLooseMagazine(renderer,copy.gameObject,false);}}}Destroy(raw.gameObject);if(box.childCount==0||cover.childCount==0||handle.childCount==0||belt.childCount==0)throw new InvalidOperationException("Actual M60 articulated source partitions absent");
   Muzzle=Node("Actual M60 source muzzle",Model);Muzzle.localPosition=V(R24M60Definition.Muzzle);Flash=Node("Source M60 flash plane",Model);Flash.localPosition=new Vector3(0,.04f,.93f);arrow=Node("Source PhysicalReloadMotionChevron",Model);arrow.gameObject.SetActive(false);yield return visuals.Load("m60-arrow",arrow);R27ReloadArrowArt.Tint(arrow);visuals.ReleaseLoadedBytes();PresentDock();
  }
  const float ReloadReach = .105f;
  static readonly Vector3 PreBuild54Belt = new Vector3(.0762f,.0254f,-.035f);

  string Skin => R26WeaponSkins.Effective(R24M60Definition.Id);

  Vector3 BeltHome(bool leftHanded)
  {
   var home=V(R24M60Definition.BeltHome);
   string skin=Skin;
   switch(skin)
   {
    case R26WeaponSkins.OriginalId: home=PreBuild54Belt;home.z+=.0127f;break;
    case "timberline": home.z+=.0508f-.0254f/3f;break;
   }
   return Reflect(home,leftHanded);
  }

  void FitParts(bool leftHanded)
  {
   var scale=new Vector3(leftHanded?-1:1,1,1);
   cover.localPosition=V(R24M60Definition.CoverHome);
   box.localScale=offered.localScale=belt.localScale=scale;
   box.localRotation=offered.localRotation=Quaternion.identity;
   box.localPosition=V(R24M60Definition.Seat(leftHanded));
   offered.localPosition=V(R24M60Definition.Offer(leftHanded));
   handle.localScale=Vector3.one;
  }

  internal R23ShotPose ShotPose()
  {
   Muzzle.localRotation=Quaternion.identity;
   return new R23ShotPose(F(Muzzle.position),F(Muzzle.right),F(Muzzle.up),F(Muzzle.forward));
  }

  internal bool ClaimsReloadGrip(R24M60Stage stage,bool leftHanded,Vector3 hand)
  {
   if(stage==R24M60Stage.Ready)return false;
   var point=Model.InverseTransformPoint(hand);
   return TryVisualReloadPoint(stage,leftHanded,point) ||
          R24M60Definition.Reach(F(point),R24M60Definition.Grab(stage,leftHanded),ReloadReach);
  }

  bool TryVisualReloadPoint(R24M60Stage stage,bool leftHanded,Vector3 point)
  {
   float reachSquared=ReloadReach*ReloadReach;
   if(stage==R24M60Stage.NeedsFeed)
   {
    var offset=BeltHome(leftHanded)-V(R24M60Definition.Mirror(R24M60Definition.BeltHome,leftHanded));
    return offset.sqrMagnitude>0 &&
           (point-offset-V(R24M60Definition.Grab(stage,leftHanded))).sqrMagnitude<=reachSquared;
   }
   return false;
  }

  // Lock the offset on the grip edge and preserve the controller's full stroke.
  public void AdjustTrackedReloadPoint(R24M60Owner owner,ref HandlingInput input)
  {
   bool tracking=Ready && owner!=null && input.Enabled && !input.Paused && input.PrimaryTracked &&
                 !input.PrimaryClimbing && input.SupportTracked && !input.SupportReserved && input.Grip;
   if(owner!=contactOwner || !tracking)
   {
    previousGrip=false;contactCorrection=Vector3.zero;boxGrip=Vector3.zero;contactOwner=owner;
   }
   if(!tracking)return;
   var point=V(input.SupportLocal);
   if(!previousGrip)
   {
    previousGrip=true;
    if(TryVisualReloadPoint(owner.Stage,input.LeftHanded,point))
    {
     contactCorrection=V(R24M60Definition.Grab(owner.Stage,input.LeftHanded))-point;
     if(owner.Stage==R24M60Stage.BoxRemoved)boxGrip=offered.InverseTransformPoint(Model.TransformPoint(point));
    }
   }
   input.SupportLocal=F(point+contactCorrection);
  }
  public void Present(R24M60Owner owner,Transform support,bool leftHanded,bool visible){if(!Ready||owner==null)return;if(!visible){previousGrip=false;contactCorrection=boxGrip=Vector3.zero;}FitParts(leftHanded);var stage=owner.Stage;float sign=leftHanded?-1:1,progress=owner.MotionProgress;bool contact=owner.Contact&&owner.MotionStage==stage;
   float angle=stage==R24M60Stage.Ready||stage==R24M60Stage.NeedsCharge?0:1.35f;if(contact&&stage==R24M60Stage.BoxSeated)angle=1.35f*(1-progress);cover.localRotation=Quaternion.Euler(angle*Mathf.Rad2Deg,0,0);
   if(contact&&stage==R24M60Stage.CoverOpen)box.localPosition-=Vector3.up*.09f*progress;
   bool seated=stage==R24M60Stage.Ready||stage==R24M60Stage.CoverOpen||stage==R24M60Stage.NeedsFeed||stage==R24M60Stage.BoxSeated||stage==R24M60Stage.NeedsCharge;
   box.gameObject.SetActive(seated);belt.gameObject.SetActive(seated&&owner.Loaded>0);
   float travel=owner.BeltFed?0:.08f;if(contact&&stage==R24M60Stage.NeedsFeed)travel=.08f*(1-progress);
   belt.localPosition=BeltHome(leftHanded)-Vector3.right*(travel*sign);
   if(visible&&advancingBelt==null)advancingBelt=new R26M60BeltPresentation(belt);if(advancingBelt!=null)advancingBelt.Present(owner,visible&&seated&&owner.Loaded>0);
   float charge=contact&&stage==R24M60Stage.NeedsCharge?.11f*progress:0;
   handle.localPosition=V(R24M60Definition.Handle(leftHanded))-Vector3.forward*charge;
   if(carrier!=null)carrier.localPosition=Skin=="timberline"?Vector3.back*charge:Vector3.zero;
   offered.gameObject.SetActive(visible&&stage==R24M60Stage.BoxRemoved&&owner.Reserve!=0);held.gameObject.SetActive(visible&&stage==R24M60Stage.HoldingBox&&support!=null);if(held.gameObject.activeSelf){held.SetPositionAndRotation(support.position,Model.rotation*box.localRotation);held.localScale=Vector3.Scale(box.localScale,Model.localScale);held.position-=held.TransformVector(boxGrip);}
   arrow.gameObject.SetActive(false);var point=V(R24M60Definition.Grab(stage,leftHanded));if(stage==R24M60Stage.BoxSeated)point=cover.localPosition+cover.localRotation*V(R24M60Definition.CoverGrab);arrow.localPosition=point+Vector3.right*.06f;Vector3 direction=stage==R24M60Stage.CoverOpen||stage==R24M60Stage.BoxSeated?Vector3.down:stage==R24M60Stage.NeedsFeed?Vector3.right*sign:stage==R24M60Stage.NeedsCharge?Vector3.back:Vector3.up;arrow.localRotation=Quaternion.FromToRotation(Vector3.up,direction);// 1.0.4: the belt, cover and handle stages are drawn by R23HandsWeapons.PresentReloadArrows (box stages use its insert arrow).
   // Only the visible (held) presentation updates the cue; invisible preview copies must not clear it.
   if(visible){CueWanted=ReloadArrows&&(stage==R24M60Stage.NeedsFeed||stage==R24M60Stage.BoxSeated||stage==R24M60Stage.NeedsCharge);CueWorld=Model.TransformPoint(arrow.localPosition);CueDirectionWorld=Model.TransformDirection(direction).normalized;}
  }
  public void PresentDock()
  {
   if(advancingBelt!=null)advancingBelt.Present(null,false);
   FitParts(false);
   cover.localRotation=Quaternion.identity;
   box.gameObject.SetActive(true);
   belt.gameObject.SetActive(true);
   belt.localPosition=BeltHome(false);
   handle.localPosition=V(R24M60Definition.HandleHome);
   if(carrier!=null)carrier.localPosition=Vector3.zero;
   ClearTransient();
  }
  public bool PartVisible(Transform item){return !(box!=null&&item.IsChildOf(box)&&!box.gameObject.activeSelf)&&!(belt!=null&&item.IsChildOf(belt)&&!belt.gameObject.activeSelf);}
  public bool IsTransient(Transform item){return (advancingBelt!=null&&(item==advancingBelt.Root||item.IsChildOf(advancingBelt.Root)))||arrow!=null&&(item==arrow||item.IsChildOf(arrow))||offered!=null&&(item==offered||item.IsChildOf(offered))||held!=null&&(item==held||item.IsChildOf(held));}
  public void ClearTransient(){if(offered!=null)offered.gameObject.SetActive(false);if(held!=null)held.gameObject.SetActive(false);if(arrow!=null)arrow.gameObject.SetActive(false);}
  static Vector3 Reflect(Vector3 p,bool left)=>new Vector3(left?-p.x:p.x,p.y,p.z);
  static Float3 F(Vector3 p)=>new Float3(p.x,p.y,p.z);
  static Transform Node(string name,Transform parent){var t=new GameObject(name).transform;t.gameObject.layer=18;t.SetParent(parent,false);return t;}static Vector3 V(Ashfall.Core.Float3 p){return new Vector3(p.X,p.Y,p.Z);}
  void OnDisable(){ClearTransient();}void OnDestroy(){ClearTransient();if(advancingBelt!=null)advancingBelt.Dispose();foreach(var part in new[]{art,cover,box,belt,handle,offered,held,arrow,Muzzle,Flash})if(part!=null)Destroy(part.gameObject);if(visuals!=null)visuals.Dispose();}
 }
}
#endif
