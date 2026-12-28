#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable.HandsWeapons {
 public struct R23HandArtFrame {public string Profile;public bool Melee;public Vector3 Position;public Quaternion Rotation;}
 public delegate bool R23HandArtReader(int hand,out R23HandArtFrame frame);
 public sealed partial class R23HandsWeapons {
  R23HandArtReader externalHandArt;
  public void SetExternalHandArtReader(R23HandArtReader reader){externalHandArt=reader;}
  bool ReadExternalHandArt(int hand,out R23HandArtFrame frame){frame=new R23HandArtFrame();return externalHandArt!=null&&externalHandArt(hand,out frame);}
 }
 public static class R23HandArtFit {
  internal static Vector3 PrimaryContact(string profile,float sourceScale,bool useDefault=false){
   var native=R23WeaponGripFit.ForProfile(profile).ModelContact(sourceScale);
   return new Vector3(native.X,native.Y,native.Z)+R26WeaponSkins.PrimaryGripDelta(profile,sourceScale,useDefault);
  }
  public static R23HandArtFrame Primary(string profile,Transform actualModel,float sourceScale,int hand){var fit=R23WeaponGripFit.ForProfile(profile);var point=PrimaryContact(profile,sourceScale);return new R23HandArtFrame{Profile=profile,Melee=R24MeleeProfiles.ForId(profile)!=null,Position=actualModel.TransformPoint(point),Rotation=actualModel.rotation*Quaternion.AngleAxis(fit.PitchRadians*Mathf.Rad2Deg,Vector3.right)*Quaternion.Inverse(R23TrackedGripPose.LocalRotation)*R23TrackedGripPose.GloveLocalRotation(hand)};}
  internal static Ashfall.Core.Float3 SourceSupportPoint(string profile){
   if(R26WeaponSkins.TrySupportGrip(profile,out var point))return point;
   if(profile=="gl40"&&R27WeaponArtGate.UsesStandIn(profile))return new Ashfall.Core.Float3(0,-.015f,.74f); // gl40 on SMAW art: the support hand under the barrel, ahead of the breech (R27Gl40Break)
   switch(R27WeaponArtGate.ArtId(profile)){ // 0.2.0: stand-in art keeps its donor's fore-grip
    case "p90":
     // The original chassis ends closer to the fingers than the replacement art.
     return new Ashfall.Core.Float3(0,-.085f,R26WeaponSkins.Effective(profile)==R26WeaponSkins.OriginalId?.025f:.075f);
    case "mp9": return new Ashfall.Core.Float3(0,-.065f,.201f);
    case "drum45": return new Ashfall.Core.Float3(0,-.045f,.262f); // own art: the vertical fore-grip (drum45_datums.SUPPORT)
    case "vec": return new Ashfall.Core.Float3(0,-.026f,.216f); // own art: the tape-wrapped fore-grip (vec_datums.SUPPORT)
    case "amr50": return new Ashfall.Core.Float3(0,-.025f,.36f); // own art: the webbing-wrapped bumper-bar fore-end (amr50_datums.SUPPORT)
    case "hyper2": return new Ashfall.Core.Float3(0,-.012f,.318f); // own art: the drum-shell handguard belly between its lugs (hyper2_datums.SUPPORT)
    case "drum12": return new Ashfall.Core.Float3(0,-.026f,.312f); // own art: the galvanised barrier-steel fore-end belly (drum12_datums.SUPPORT)
    case "xbow": return new Ashfall.Core.Float3(0,-.035f,.36f); // own art: the leather-sleeved fore-end, fist 10 mm under SupportPoint so it closes round the sleeve (xbow_datums.GLOVE_SUPPORT)
    case "scorch": return new Ashfall.Core.Float3(0,-.031f,.32f); // own art: under the rag-wrapped fore-grip (build_scorch.SUPPORT)
    case "shirtgun": return new Ashfall.Core.Float3(0,-.03f,.42f); // 0.4.0: the pump under the barrel
    case "records": return new Ashfall.Core.Float3(0,-.035f,.252f); // 0.4.0: the microphone under the snout
    case "lever": return new Ashfall.Core.Float3(0,-.025f,.36f); // own art: the short oak fore-end belly, roll 0 (lever_datums.SUPPORT)
    case "fal": return new Ashfall.Core.Float3(0,.028f,.27f);
    case "akm": return new Ashfall.Core.Float3(0,.010f,.26f);
    case "s85": return new Ashfall.Core.Float3(0,-.002f,.21f);
    case "dt11": return R24Dt11Definition.Foregrip;
    case "m1014": return R23M1014Definition.Foregrip;
    case "magnum": return new Ashfall.Core.Float3(0,-.065f,.095f);
    case "1911": case "tec9": case "hand50":{
     var d=Ashfall.Modules.WeaponHandling.SourceRifleDefinition.ForId(profile);
     var palm=PrimaryContact(profile,d.ModelScale)+new Vector3(0,-.007f,.012f)/d.ModelScale;
     return new Ashfall.Core.Float3(palm.x,palm.y,palm.z);
    }
   }
   var definition=Ashfall.Modules.WeaponHandling.SourceRifleDefinition.ForId(profile);
   return definition==null?new Ashfall.Core.Float3(0,-.025f,.36f):definition.SupportPoint;
  }
  public static R23HandArtFrame Support(string profile,Transform model,int hand){
   bool melee=R24MeleeProfiles.ForId(profile)!=null;
   var p=melee?R24MeleeRuntime.SupportPoint:SourceSupportPoint(profile);
   var point=new Vector3(p.X,p.Y,p.Z);
   string art=R27WeaponArtGate.ArtId(profile);bool cup=art=="1911"||art=="tec9"||profile=="hand50";
   if(cup)point.x+=(hand==0?-.019f:.019f)/Mathf.Abs(model.lossyScale.x);
   float roll=cup?28:art=="akm"||art=="fal"||art=="s85"?68:0;
   var basis=model.rotation*Quaternion.AngleAxis(hand==0?-roll:roll,Vector3.forward);
   return new R23HandArtFrame{Profile=profile,Melee=melee,Position=model.TransformPoint(point),Rotation=R23TrackedGripPose.SupportArtRotation(basis,hand)};
  }
 }
}
#endif
