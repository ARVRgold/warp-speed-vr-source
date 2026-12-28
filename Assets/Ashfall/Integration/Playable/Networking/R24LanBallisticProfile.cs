using System;
namespace Ashfall.Integration.Playable.Networking {
 public sealed class R24LanBallisticProfile {
  public const float MaximumRange=Ashfall.Modules.WeaponHandling.SourceRifleDefinition.FirearmRange;
  public readonly string Id;public readonly float Rate,Speed;public readonly int Pellets;readonly float[] body,head;
  R24LanBallisticProfile(string id,float speed,float rate,int pellets,float[] body,float[] head){Id=id;Speed=speed;Rate=rate;Pellets=pellets;this.body=body;this.head=head;}
  public float Range{get{return Id=="wand"?120:Id=="xbow"?400:Id=="scorch"?80:Id=="shirtgun"?70:Id=="records"?120:MaximumRange;}}
  // 0.2.0: the anti-materiel rifle hits vehicles and builds harder (host vehicle/panel hit paths).
  public float HardTarget{get{return Id=="amr50"?2.5f:1;}}
  public float Travel(double seconds){return (float)Math.Min(Range,Math.Max(0,seconds)*Speed);}
  public float Damage(int stars,bool headshot,float distance){if(stars<1||stars>5||Single.IsNaN(distance)||distance<0||distance>Range)return 0;float fall=Pellets>1?HandsWeapons.R23M1014Definition.DamageScaleAtDistance(distance):1;return (headshot?head:body)[stars-1]/Pellets*fall;}
  // Frozen R6 one_star_050 SHA fd665c932c001ce9005693bbe14cf0183cd7674a185bff500fde95d06e7138eb; rarity SHA fdf8727803a6b278b1acddeb7c5ae1faed2f89e15a42151d46a3792207054428.
  static readonly System.Collections.Generic.Dictionary<string,R24LanBallisticProfile> cached=new System.Collections.Generic.Dictionary<string,R24LanBallisticProfile>(StringComparer.Ordinal);
  public static bool TryRead(string id,out R24LanBallisticProfile result){result=null;if(id==null)return false;if(cached.TryGetValue(id,out result))return true;if(!Create(id,out result))return false;cached.Add(id,result);return true;}
  static bool Create(string id,out R24LanBallisticProfile result){switch(id){
   case "mg338":result=new R24LanBallisticProfile(id,860,8,1,new float[]{24,24,24,24,24},new float[]{32,32,32,32,32});return true;
   case "wand":result=new R24LanBallisticProfile(id,48,1/.72f,1,new float[]{34,36,38,40,42},new float[]{46,48,50,52,54});return true;
   case "cx4":result=new R24LanBallisticProfile(id,820,6f,1,new float[]{19f,19f,19f,19f,19f},new float[]{23f,23f,23f,23f,23f});return true;
   case "dt11":result=new R24LanBallisticProfile(id,400,5f,8,new float[]{96f,96f,96f,96f,96f},new float[]{96f,96f,96f,96f,96f});return true;
   case "px4":result=new R24LanBallisticProfile(id,500,4.76190476f,1,new float[]{30f,31f,33f,34f,36f},new float[]{45f,50f,56f,62f,68f});return true;
   case "mk18":result=new R24LanBallisticProfile(id,850,12.5f,1,new float[]{22f,22f,22f,22f,22f},new float[]{33f,33f,33f,33f,33f});return true;
   case "awp":result=new R24LanBallisticProfile(id,620,1.05263158f,1,new float[]{70f,78f,87f,95f,104f},new float[]{117f,132f,148f,164f,180f});return true;
   case "ump":result=new R24LanBallisticProfile(id,700,14f,1,new float[]{19f,19f,19f,19f,19f},new float[]{23f,23f,23f,23f,23f});return true;
   case "magnum":result=new R24LanBallisticProfile(id,550,3f,1,new float[]{63f,67f,71f,75f,79f},new float[]{81f,93f,106f,119f,134f});return true;
   case "m60":result=new R24LanBallisticProfile(id,950,7.2f,1,new float[]{27f,27f,27f,27f,27f},new float[]{33f,33f,33f,33f,33f});return true;
   case "m1014":result=new R24LanBallisticProfile(id,400,3.43977527f,8,new float[]{77f,77f,77f,77f,77f},new float[]{77f,77f,77f,77f,77f});return true;
   case "p90":result=new R24LanBallisticProfile(id,780,15f,1,new float[]{20f,20f,20f,20f,20f},new float[]{22f,22f,22f,22f,22f});return true;
   case "uzis":result=new R24LanBallisticProfile(id,720,13f,1,new float[]{14f,14f,14f,14f,14f},new float[]{14f,14f,14f,14f,14f});return true;
   case "matadors":result=new R24LanBallisticProfile(id,400,3.125f,8,new float[]{20f,24f,28f,32f,36f},new float[]{20f,24f,28f,32f,36f});return true;
   case "spr":result=new R24LanBallisticProfile(id,800,3.125f,1,new float[]{55f,59f,63f,67f,71f},new float[]{92f,106f,121f,137f,154f});return true;
   case "mp5":result=new R24LanBallisticProfile(id,750,13f,1,new float[]{22f,22f,22f,22f,22f},new float[]{33f,33f,33f,33f,33f});return true;
   case "mp9":result=new R24LanBallisticProfile(id,680,12.5f,1,new float[]{21f,21f,21f,21f,21f},new float[]{26f,26f,26f,26f,26f});return true;
   case "1911":result=new R24LanBallisticProfile(id,650,5f,1,new float[]{44f,45f,47f,49f,51f},new float[]{61f,64f,68f,71f,75f});return true;
   case "tec9":result=new R24LanBallisticProfile(id,450,14.4f,1,new float[]{25f,26f,27f,28f,29f},new float[]{30f,32f,35f,37f,40f});return true;
   case "akm":result=new R24LanBallisticProfile(id,900,11f,1,new float[]{20f,20f,20f,20f,20f},new float[]{30f,30f,30f,30f,30f});return true;
   case "rfb":result=new R24LanBallisticProfile(id,880,9.5f,1,new float[]{19f,19f,19f,19f,19f},new float[]{23f,23f,23f,23f,23f});return true;
   case "fal":result=new R24LanBallisticProfile(id,920,5f,1,new float[]{33f,33f,33f,33f,33f},new float[]{44f,44f,44f,44f,44f});return true;
   case "s85":result=new R24LanBallisticProfile(id,550,1.4f,1,new float[]{65f,69f,73f,77f,81f},new float[]{105f,119f,133f,147f,161f});return true;
   // Warp Speed 0.2.0 new guns (campaign/speed/v020/guns/scaffold/STATS.md).
   case "drum45":result=new R24LanBallisticProfile(id,600,10f,1,new float[]{26f,26f,26f,26f,26f},new float[]{32f,32f,32f,32f,32f});return true;
   case "vec":result=new R24LanBallisticProfile(id,650,20f,1,new float[]{17f,17f,17f,17f,17f},new float[]{21f,21f,21f,21f,21f});return true;
   case "hand50":result=new R24LanBallisticProfile(id,470,2.2f,1,new float[]{58f,61f,64f,67f,70f},new float[]{120f,128f,136f,144f,152f});return true;
   case "amr50":result=new R24LanBallisticProfile(id,850,1.2f,1,new float[]{90f,95f,100f,105f,110f},new float[]{170f,180f,190f,200f,210f});return true;
   case "hyper2":result=new R24LanBallisticProfile(id,880,30f,1,new float[]{26f,26f,26f,26f,26f},new float[]{36f,36f,36f,36f,36f});return true;
   case "pump12":result=new R24LanBallisticProfile(id,420,1.6f,8,new float[]{110f,110f,110f,110f,110f},new float[]{110f,110f,110f,110f,110f});return true;
   case "drum12":result=new R24LanBallisticProfile(id,400,5f,8,new float[]{60f,60f,60f,60f,60f},new float[]{60f,60f,60f,60f,60f});return true;
   case "xbow":result=new R24LanBallisticProfile(id,110,.8f,1,new float[]{75f,79f,83f,87f,91f},new float[]{160f,170f,180f,190f,200f});return true;
   case "lever":result=new R24LanBallisticProfile(id,700,2.5f,1,new float[]{48f,50f,52f,54f,56f},new float[]{80f,85f,90f,95f,100f});return true;
   // gl40 CALLIOPE: the profile carries the round speed, rate cap and centre power per star; the host flies the round (R27Gl40Round), never a ray.
   case "shirtgun":result=new R24LanBallisticProfile(id,HandsWeapons.R33StageRound.ShirtSpeed,1.4f,1,new float[]{18f,20f,22f,24f,26f},new float[]{18f,20f,22f,24f,26f});return true;
   case "records":result=new R24LanBallisticProfile(id,HandsWeapons.R33StageRound.RecordSpeed,1.8f,1,new float[]{45f,48f,51f,54f,57f},new float[]{45f,48f,51f,54f,57f});return true;
   case "gl40":result=new R24LanBallisticProfile(id,HandsWeapons.R27Gl40Round.Speed,1.5f,1,new float[]{110f,117f,124f,131f,138f},new float[]{110f,117f,124f,131f,138f});return true;
   // 0.2.1 SCORCHLINE: the continuous beam lands as fixed 12 Hz damage ticks (V021ScorchBeam.TickRate), 80 m reach, near-instant travel.
   case "scorch":result=new R24LanBallisticProfile(id,4000,12f,1,new float[]{16f,17f,18f,19f,20f},new float[]{20f,21f,22f,23f,24f});return true;
   default:result=null;return false;}}
 }
}
