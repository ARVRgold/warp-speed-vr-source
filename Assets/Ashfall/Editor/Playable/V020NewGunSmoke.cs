#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Text;
using Ashfall.Core;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.World.Loot;
using Ashfall.Modules.WeaponHandling;
using UnityEditor;
using UnityEngine;
namespace Ashfall.Editor.Playable
{
    // Warp Speed 0.2.0 new-gun scaffold (campaign/speed/v020/guns/scaffold).
    // Developer unhide for the editor: menu "Warp Speed/New guns: unhide (dev)" or the batch argument
    // -v020GunsUnhide true with -executeMethod Ashfall.Editor.Playable.V020NewGunSmoke.Run (then the
    // usual R23SmokeControl arguments, e.g. -ashfallVRSmoke <new json> -ashfallArsenalOnly true).
    // SessionState survives the play-mode domain reload, so the gate is open before the hands load art.
    [InitializeOnLoad]
    public static class V020NewGunSmoke
    {
        const string Key="Ashfall.V020.GunsUnhide",OwnArtKey="Ashfall.V020.OwnArt",MenuPath="Warp Speed/New guns: unhide (dev)";
        // -v020OwnArt <ids>: those guns load their own new art although StandInArt still lends a donor (art agents' smoke).
        static V020NewGunSmoke(){if(SessionState.GetBool(Key,false))R27WeaponArtGate.DeveloperOverride=true;string own=SessionState.GetString(OwnArtKey,"");if(own.Length>0)R27WeaponArtGate.DeveloperOwnArt=own;}
        [MenuItem(MenuPath)]static void Toggle(){bool open=!SessionState.GetBool(Key,false);SessionState.SetBool(Key,open);R27WeaponArtGate.DeveloperOverride=open?(bool?)true:null;Debug.Log("V020 new guns "+(open?"UNHIDDEN (developer)":"gated"));}
        [MenuItem(MenuPath,true)]static bool ToggleCheck(){UnityEditor.Menu.SetChecked(MenuPath,SessionState.GetBool(Key,false));return true;}
        public static void Run()
        {
            bool open=R23PlayableBuild.Argument("-v020GunsUnhide")=="true";SessionState.SetBool(Key,open);R27WeaponArtGate.DeveloperOverride=open?(bool?)true:null;
            string own=R23PlayableBuild.Argument("-v020OwnArt");SessionState.SetString(OwnArtKey,own??"");R27WeaponArtGate.DeveloperOwnArt=string.IsNullOrEmpty(own)?null:own;
            Debug.Log("V020 GATE "+(open?"OPEN":"CLOSED")+" for this smoke run"+(string.IsNullOrEmpty(own)?"":"; own art for "+own));
            R23SmokeControl.Run();
        }
        static void Need(bool okay,string text){if(!okay)throw new InvalidOperationException(text);}

        // E1: the generic ring with 8 pellets at 3.5 degrees is the M1014 pattern, bit for bit, at every rarity spread.
        public static string PelletEquivalence()
        {
            var random=new System.Random(20261212);int compared=0;
            for(int trial=0;trial<64;trial++)
            {
                var f=new Vector3((float)random.NextDouble()*2-1,(float)random.NextDouble()*2-1,(float)random.NextDouble()*2-1).normalized;if(f.sqrMagnitude<.5f)f=Vector3.forward;
                var q=Quaternion.LookRotation(f,Vector3.up);var r=q*Vector3.right;var u=q*Vector3.up;f=q*Vector3.forward;
                var pose=new R23M1014Pose{Origin=new Float3(0,0,0),Forward=new Float3(f.x,f.y,f.z),Right=new Float3(r.x,r.y,r.z),Up=new Float3(u.x,u.y,u.z)};
                if(!pose.Valid)continue;
                foreach(float spread in new[]{1f,.9f,.8f,.7f,.6f})
                {
                    var a=R23M1014Volley.DirectionsFor(pose,spread);var b=R27PelletPattern.Directions(pose.Forward,pose.Right,pose.Up,8,R27PelletPattern.DefaultSpreadDegrees,spread);
                    Need(a.Length==8&&b.Length==8,"Pellet count");
                    for(int i=0;i<8;i++)Need(a[i].X==b[i].X&&a[i].Y==b[i].Y&&a[i].Z==b[i].Z,"E1 pattern differs from M1014 at pellet "+i+" spread "+spread);
                    compared++;
                }
            }
            var single=R27PelletPattern.Directions(new Float3(0,0,1),new Float3(1,0,0),new Float3(0,1,0),1,3.5f);
            Need(single.Length==1&&single[0].Z==1,"Single-pellet guns must keep exactly one ray");
            var bot=R27PelletPattern.Directions(new Float3(0,0,1),8,3.5f);Need(bot.Length==8,"Bot fan count");
            foreach(var d in bot){double n=Math.Sqrt(d.X*d.X+d.Y*d.Y+d.Z*d.Z);Need(Math.Abs(n-1)<1e-5&&d.Z>.99f,"Bot fan ray not a unit ray within the cone");}
            return compared+" volleys (64 random muzzle frames x 5 rarity spreads) bit-identical to R23M1014Volley.DirectionsFor; 1-pellet stays 1 ray; bot fan 8 unit rays";
        }

        // Existing shotguns' gameplay numbers, asserted against the pre-change values (git d89d287).
        public static string ExistingShotgunTable()
        {
            var sb=new StringBuilder();
            foreach(var row in new[]{new{Id="m1014",Pellets=8,Body=77f,Rate=3.43977527f,Speed=400f},new{Id="dt11",Pellets=8,Body=96f,Rate=5f,Speed=400f},new{Id="matadors",Pellets=8,Body=20f,Rate=3.125f,Speed=400f}})
            {
                R24LanBallisticProfile p;Need(R24LanBallisticProfile.TryRead(row.Id,out p),"profile "+row.Id);
                Need(p.Pellets==row.Pellets&&p.Rate==row.Rate&&p.Speed==row.Speed&&p.HardTarget==1&&p.Range==R24LanBallisticProfile.MaximumRange,"Existing shotgun profile changed: "+row.Id);
                foreach(float d in new[]{0f,8f,16f,25f,100f})
                {
                    float expected=row.Body/row.Pellets*R23M1014Definition.DamageScaleAtDistance(d);
                    Need(p.Damage(1,false,d)==expected,"Existing shotgun damage changed: "+row.Id+" at "+d);
                    sb.Append(row.Id).Append(" ").Append(d).Append("m=").Append(p.Damage(1,false,d).ToString("0.###")).Append("/pellet; ");
                }
                Need(SourceRifleDefinition.ForId(row.Id)==null,"Existing shotgun moved onto the generic path: "+row.Id);
            }
            return sb.ToString();
        }

        // Every exposure list, scanned with the gate as it stands. Open: every new id appears where it belongs.
        public static string GateScan()
        {
            bool open=R27WeaponArtGate.DeveloperOpen;var ids=R27WeaponArtGate.NewGunIds;var seen=new List<string>();
            Action<string,string[],string[]> list=(name,values,expected)=>{foreach(string id in ids){bool present=Array.IndexOf(values,id)>=0;bool want=!R27WeaponArtGate.Hidden(id)&&Array.IndexOf(expected??ids,id)>=0;Need(present==want,name+(present?" shows ":" lacks ")+id+" with the gate "+(open?"open":"closed"));}seen.Add(name+"("+values.Length+")");};
            list("HostItemIds",R24PlayableMatchRules.HostItemIds,null);
            list("StartWeapons(bot cycle)",R24PlayableMatchRules.StartWeapons,null);
            list("StartOptions",R24PlayableMatchRules.StartOptions,null);
            list("SpeedPrimaries",SpeedStartingLoadout.Primaries,new[]{"drum45","vec","amr50","hyper2","pump12","drum12","xbow","lever","gl40","shirtgun","records"});
            list("SpeedSidearms",SpeedStartingLoadout.Sidearms,new[]{"hand50"});
            list("CreativeCatalog",R24CreativeCatalog.Weapons(),null);
            foreach(string id in ids)Need(R24CreativeCatalog.Contains("weapon",id)==!R27WeaponArtGate.Hidden(id),"Creative grant check for "+id);
            // Loot: every forge/archive map id in the catalog, 400 sites each.
            // Shipped guns (art accepted, off AwaitingArt) are ordinary loot; only guns still awaiting art must stay out.
            var newCatalog=new HashSet<int>();foreach(string id in ids)if(open||R27WeaponArtGate.Hidden(id))newCatalog.Add(R23WeaponPickupRules.CatalogIndex(id));
            int draws=0,newDraws=0;var maps=new List<string>();foreach(var entry in Ashfall.Integration.Playable.World.R23MapCatalog.AvailableMaps)maps.Add(entry.Id);Need(maps.Count>0,"No shipped map choices to draw loot on"); // 0.2.0 (B5): shipped forge maps only (archive Classic/Alpha/Paintball ids dropped)
            foreach(string map in maps)for(int site=0;site<400;site++)foreach(var pick in R24MixedLootRecipe.Cache(map,site)){if(pick.Category!=R24CacheCategory.Gun)continue;draws++;if(newCatalog.Contains(pick.Catalog))newDraws++;}
            Need(newCatalog.Count==0||(open?newDraws>0:newDraws==0),"Loot "+(open?"never":"")+" drew a new gun with the gate "+(open?"open":"closed")+" ("+newDraws+")");
            // Bots: a saved botmove.gun of a gated id falls back to a visible gun.
            var resolve=typeof(Ashfall.Integration.Playable.BotMove.R26BotRuntime).GetMethod("ResolveBotMode",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.Static);Need(resolve!=null,"R26BotCombat.ResolveBotMode not found");
            string gated=Array.Find(ids,R27WeaponArtGate.AwaitingArtFor)??"pump12";string mode=(string)resolve.Invoke(null,new object[]{"guns:"+gated,R24PlayableMatchRules.ForPreset("team_respawn")});
            bool gatedHidden=R27WeaponArtGate.Hidden(gated);Need(gatedHidden?mode!="guns:"+gated:mode=="guns:"+gated,"Bot mode for "+gated+" (hidden="+gatedHidden+"): "+mode);
            // Registration stays whole either way (a developer host's equipment must still decode).
            foreach(string id in ids){R24LanBallisticProfile p;R23RarityStats s;Need(R24LanBallisticProfile.TryRead(id,out p)&&R23WeaponRarity.TryRead(id,1,out s)&&SourceRifleDefinition.ForId(id)!=null&&(R24LanLoadout.Family(id)!=null||R24LanLoadout.IsExplosiveLauncher(id))&&R24LanLoadout.Profile(R23WeaponPickupRules.CatalogIndex(id))==id&&R24PlayableMatchRules.CatalogItem(R23WeaponPickupRules.CatalogIndex(id))==id&&R24PlayableMatchRules.IsHostItem(id),"Registration incomplete: "+id);}
            return "gate "+(open?"OPEN":"CLOSED")+": "+string.Join(", ",seen)+"; loot "+maps.Count+" maps x400 sites, "+draws+" gun draws, "+newDraws+" new-gun draws; bot mode guns:"+gated+" -> "+mode;
        }

        // gl40 CALLIOPE (campaign/speed/weapons/gl40/LOG.md). Pure checks, valid with the gate open or closed: the shared round
        // stepper against a 10 m wall and a target, the falloff through the shared blast, the heavy vehicle class, the campaign
        // lock, and the break-action reload on the generic owner (LocalRifleSandbox, the same owner the hands use).
        public static string Gl40Launcher()
        {
            const string id=R27Gl40Round.Kind;var sb=new StringBuilder();
            // 1. Wall 10 m ahead (z=10). With a floor 1.6 m below: one bounce, then the floor contact bursts it. Without: the 1.0 s fuse.
            Float3 firstBurst=new Float3();
            for(int pass=0;pass<3;pass++)
            {
                bool floor=pass<2;var round=new R27Gl40Round("projectile/7",new Float3(0,0,0),new Float3(0,0,R27Gl40Round.Speed));
                R27Gl40Sweep sweep=delegate(Float3 a,Float3 b,out float distance,out Float3 normal){return Gl40Planes(a,b,floor,out distance,out normal);};
                int bounces=0;float bounceAge=-1,deflection=0,kept=0;Float3 bouncePoint=new Float3();
                for(int step=0;step<2000&&!round.Ended;step++)
                {
                    var v=round.Velocity;var mirror=new Float3(v.X,v.Y-R27Gl40Round.Gravity*R27Gl40Round.Step,-v.Z);
                    var e=round.Advance(R27Gl40Round.Step,sweep);
                    if(e==R27Gl40Event.Bounce){bounces++;bounceAge=round.Age;bouncePoint=round.Position;kept=Gl40Length(round.Velocity)/Gl40Length(mirror);deflection=Gl40Angle(mirror,round.Velocity);}
                }
                Need(round.Ended&&bounces==1,"gl40 wall shot: "+bounces+" bounces, ended "+round.Ended);
                Need(Math.Abs(bouncePoint.Z-10)<.1f&&bounceAge>.29f&&bounceAge<.34f,"gl40 bounce not at the 10 m wall: z "+bouncePoint.Z+" at "+bounceAge+" s");
                Need(kept>.399f&&kept<.401f&&deflection<=R27Gl40Round.SpinDegrees+.01f,"gl40 bounce keeps "+kept+" of its speed, turned "+deflection+" deg");
                float fuse=round.SinceBounce;
                if(floor)Need(fuse<R27Gl40Round.FuseAfterBounce-.05f&&Math.Abs(round.Position.Y+1.6f)<.1f,"gl40 second contact (floor) did not burst it: "+fuse+" s after the bounce at y "+round.Position.Y);
                else Need(fuse>=R27Gl40Round.FuseAfterBounce-.001f&&fuse<=R27Gl40Round.FuseAfterBounce+R27Gl40Round.Step+.001f,"gl40 fuse burst "+fuse+" s after the bounce");
                if(pass==0)firstBurst=round.Position;
                else if(pass==1)Need(round.Position.X==firstBurst.X&&round.Position.Y==firstBurst.Y&&round.Position.Z==firstBurst.Z,"gl40 round is not deterministic for one id");
                if(pass!=1)sb.Append(floor?"wall 10 m: 1 bounce at z ":"wall 10 m, no floor: 1 bounce at z ").Append(bouncePoint.Z.ToString("F2")).Append(" (").Append(bounceAge.ToString("F2")).Append(" s, keeps ").Append(kept.ToString("F3")).Append(", spin ").Append(deflection.ToString("F1")).Append(" deg), burst ").Append(fuse.ToString("F2")).Append(floor?" s later on the floor; ":" s later on the fuse; ");
            }
            // 2. A direct hit bursts at once: a body (0,-.45,10) r .5 on the line of fire.
            {
                var round=new R27Gl40Round("projectile/8",new Float3(0,0,0),new Float3(0,0,R27Gl40Round.Speed));var target=new Float3(0,-.45f,10);R27Gl40Event last=R27Gl40Event.None;int bounces=0;
                R27Gl40Sweep sweep=delegate(Float3 a,Float3 b,out float distance,out Float3 normal)
                {var c=Gl40Planes(a,b,true,out distance,out normal);float body=Gl40Sphere(a,b,target,.5f+R27Gl40Round.CollisionRadius);if(body>=0&&(c==R27Gl40Contact.None||body<distance)){distance=body;normal=new Float3(0,0,-1);return R27Gl40Contact.Body;}return c;};
                for(int step=0;step<2000&&!round.Ended;step++){last=round.Advance(R27Gl40Round.Step,sweep);if(last==R27Gl40Event.Bounce)bounces++;}
                float miss=Gl40Length(new Float3(round.Position.X-target.X,round.Position.Y-target.Y,round.Position.Z-target.Z));
                Need(round.Ended&&bounces==0&&!round.Bounced&&last==R27Gl40Event.Burst&&miss<=.5f+R27Gl40Round.CollisionRadius+.02f&&round.Age<.35f,"gl40 direct hit did not burst at once: bounces "+bounces+", "+miss+" m from the body at "+round.Age+" s");
                sb.Append("target 10 m: burst on contact at ").Append(round.Age.ToString("F2")).Append(" s, no bounce; ");
            }
            // 3. Falloff: 110 at the centre, 20 at the 4 m edge, linear; the shared blast applies the same curve (other kinds unchanged).
            var blast=new Ashfall.Integration.Playable.Explosives.R23GrenadeBlast("gl40/smoke",id,0,new Float3(0,0,0),R27Gl40Round.Radius,R27Gl40Round.CentrePower,true);
            float centre=blast.DamageAt(new Float3(0,0,0)),at35=blast.DamageAt(new Float3(3.5f,0,0)),edge=blast.DamageAt(new Float3(0,4f,0)),outside=blast.DamageAt(new Float3(0,0,4.05f));
            Need(Math.Abs(centre-110)<.001f&&Math.Abs(at35-31.25f)<.001f&&Math.Abs(edge-20)<.001f&&outside==0,"gl40 falloff: "+centre+" / "+at35+" / "+edge+" / "+outside);
            Need(Math.Abs(R27Gl40Round.DamageAt(110,3.5f)-at35)<.001f,"gl40 stepper and blast falloff differ");
            var frag=new Ashfall.Integration.Playable.Explosives.R23GrenadeBlast("frag/smoke","frag",0,new Float3(0,0,0),4,110,true);Need(Math.Abs(frag.DamageAt(new Float3(3.5f,0,0))-13.75f)<.001f,"frag falloff changed");
            R24LanBallisticProfile p;Need(R24LanBallisticProfile.TryRead(id,out p)&&p.Speed==R27Gl40Round.Speed&&p.Pellets==1&&p.Damage(1,false,0)==110&&p.Damage(5,false,0)==138,"gl40 ballistic profile");
            sb.Append("falloff ").Append(centre.ToString("F2")).Append(" centre / ").Append(at35.ToString("F2")).Append(" at 3.5 m / ").Append(edge.ToString("F2")).Append(" at 4 m / 0 beyond (frag at 3.5 m still 13.75); stars 110..138; ");
            // 4. Heavy vehicle class: gl40 blasts reach hulls as non-bullet damage (R24LanLobby.BlastProjectile -> DamageVehicle(bullet:false)),
            // so a tank takes the full amount where a bullet hit is scaled by R25VehicleKinds.BulletScale.
            Need(R24LanLoadout.HeavyHit(id)&&R24LanLoadout.HeavyHit("smaw")&&R24LanLoadout.HeavyHit("amr50")&&!R24LanLoadout.HeavyHit("akm")&&R24LanLoadout.IsExplosiveLauncher(id)&&R24LanLoadout.LauncherReloads(id)==5,"gl40 heavy class / launcher predicates");
            float tankBullet=Ashfall.Integration.Playable.Vehicles.R25VehicleKinds.BulletScale("tank");
            sb.Append("vehicles: heavy class like smaw/amr50 (a centre burst takes ").Append(centre.ToString("F0")).Append(" off a tank hull; a bullet of equal damage ").Append((centre*tankBullet).ToString("F1")).Append("); ");
            // 5. No campaign lock (0.3.0: the campaign is gone): only the art gate can hide gl40 or any other gun.
            foreach(string any in R27WeaponArtGate.NewGunIds)Need(R27WeaponArtGate.Hidden(any)==R27WeaponArtGate.ArtHidden(any),"campaign lock still on "+any);
            sb.Append("no campaign lock (art gate only); ");
            // 6. Break action on the generic owner: fire -> closed on the fired case -> push the barrel down (or the opening control)
            // -> take the round at the offer point -> seat it in the breech -> lift the barrel shut. 1 loaded + 5 reloads = 6 rounds.
            var d=SourceRifleDefinition.ForId(id);Need(d!=null&&d.BreakAction&&d.Capacity==1&&d.SourceManualControls&&d.VrOpeningOnly,"gl40 definition");
            var reserve=new R23RifleReserve(R24LanLoadout.LauncherReloads(id));
            var gun=new Ashfall.Integration.DesktopPlaytest.Combat.LocalRifleSandbox(new string[0],new Gl40OpenSight(),d,reserve,"gl40/smoke");
            var rest=new Float3(.3f,-.3f,-.2f);float pull=(d.HandlePull+.01f)/d.ReloadScale;int fired=0,opens=0;
            Func<Float3,bool,bool,HandlingAction,bool> move=(hand,grip,trigger,act)=>gun.StepSource(.05f,new HandlingInput{Enabled=true,PrimaryTracked=true,SupportTracked=true,Grip=grip,Trigger=trigger,SupportLocal=hand},act,false);
            for(int shot=0;shot<6;shot++)
            {
                for(int i=0;i<16;i++)move(rest,false,false,HandlingAction.Sample);
                var s=gun.Snapshot;Need(s.Phase==ReloadPhase.Ready&&s.Loaded==1&&R27Gl40Break.Angle(s,d)==0,"gl40 not closed and loaded before shot "+(shot+1)+": "+s.Phase+" loaded "+s.Loaded);
                Need(move(rest,false,true,HandlingAction.Sample),"gl40 did not fire shot "+(shot+1));fired++;
                s=gun.Snapshot;Need(s.Phase==ReloadPhase.NeedsMagazine&&s.SpentChamber&&s.Loaded==0&&R27Gl40Break.Angle(s,d)==0,"gl40 did not stay closed on the fired case: "+s.Phase+" spent "+s.SpentChamber);
                move(rest,false,false,HandlingAction.Sample);move(d.Offer,true,false,HandlingAction.Sample);move(d.Offer,false,false,HandlingAction.Sample);
                Need(gun.Snapshot.Phase==ReloadPhase.NeedsMagazine&&gun.Snapshot.SpentChamber,"closed gl40 accepted a round");
                if(shot==1)move(rest,false,false,HandlingAction.Eject); // the VR opening control
                else
                {
                    move(d.Charging,true,false,HandlingAction.Sample);var down=new Float3(d.Charging.X,d.Charging.Y-pull*.5f,d.Charging.Z);move(down,true,false,HandlingAction.Sample);
                    s=gun.Snapshot;Need(s.SpentChamber&&s.BoltTravel>0&&R27Gl40Break.Angle(s,d)>0&&R27Gl40Break.Angle(s,d)<R27Gl40Break.OpenDegrees,"gl40 barrel does not follow a half push: travel "+s.BoltTravel);
                    down=new Float3(d.Charging.X,d.Charging.Y-pull,d.Charging.Z);move(down,true,false,HandlingAction.Sample);move(down,false,false,HandlingAction.Sample);
                }
                s=gun.Snapshot;Need(s.Phase==ReloadPhase.NeedsMagazine&&!s.SpentChamber&&R27Gl40Break.Angle(s,d)==R27Gl40Break.OpenDegrees,"gl40 did not break open (shot "+(shot+1)+"): spent "+s.SpentChamber);opens++;
                int before=reserve.Available;move(d.Offer,true,false,HandlingAction.Sample);
                if(shot==5){Need(before==0&&gun.Snapshot.Phase==ReloadPhase.NeedsMagazine,"empty gl40 offered a seventh round");break;}
                Need(gun.Snapshot.Phase==ReloadPhase.HeldMagazine,"gl40 round not taken at the offer point");
                move(d.Insert,true,false,HandlingAction.Sample);s=gun.Snapshot;Need(s.Phase==ReloadPhase.NeedsRack&&s.Seated==1&&reserve.Available==before-1&&R27Gl40Break.Angle(s,d)==R27Gl40Break.OpenDegrees,"gl40 round not seated in the open breech");
                move(d.Insert,false,false,HandlingAction.Sample);var open=R27Gl40Break.OpenCharging(d);move(open,true,false,HandlingAction.Sample);
                var up=new Float3(open.X,open.Y+pull,open.Z);move(up,true,false,HandlingAction.Sample);move(up,false,false,HandlingAction.Sample);
                s=gun.Snapshot;Need(s.Phase==ReloadPhase.Ready&&s.Loaded==1&&R27Gl40Break.Angle(s,d)==0,"gl40 lift did not close the gun: "+s.Phase+" loaded "+s.Loaded);
            }
            Need(fired==6&&reserve.Available==0,"gl40 fired "+fired+" rounds, reserve "+reserve.Available);
            sb.Append("break action: ").Append(fired).Append(" shots (1 + ").Append(R24LanLoadout.LauncherReloads(id)).Append(" reloads), each closed on the fired case, ").Append(opens).Append(" opens (push down; once by the opening control), round taken and seated, lift closes; empty launcher offers nothing");
            return sb.ToString();
        }
        sealed class Gl40OpenSight:IInteractionQuery{public bool HasLineOfSight(string actorId,string semanticOwnerId,Float3 origin,Float3 target,float range){return true;}}
        // Wall plane z=10 facing the shooter; floor y=-1.6 when asked.
        static R27Gl40Contact Gl40Planes(Float3 a,Float3 b,bool floor,out float distance,out Float3 normal)
        {
            float r=R27Gl40Round.CollisionRadius,length=Gl40Length(new Float3(b.X-a.X,b.Y-a.Y,b.Z-a.Z)),best=2;distance=0;normal=new Float3(0,0,-1);
            if(b.Z>a.Z&&a.Z<10-r&&b.Z>=10-r)best=(10-r-a.Z)/(b.Z-a.Z);
            if(floor&&b.Y<a.Y&&a.Y>-1.6f+r&&b.Y<=-1.6f+r){float t=(a.Y-(-1.6f+r))/(a.Y-b.Y);if(t<best){best=t;normal=new Float3(0,1,0);}}
            if(best>1)return R27Gl40Contact.None;distance=best*length;return R27Gl40Contact.World;
        }
        static float Gl40Sphere(Float3 a,Float3 b,Float3 c,float radius)
        {
            float dx=b.X-a.X,dy=b.Y-a.Y,dz=b.Z-a.Z,length=(float)Math.Sqrt(dx*dx+dy*dy+dz*dz);if(length<1e-6f)return -1;dx/=length;dy/=length;dz/=length;
            float ox=a.X-c.X,oy=a.Y-c.Y,oz=a.Z-c.Z,bq=ox*dx+oy*dy+oz*dz,cq=ox*ox+oy*oy+oz*oz-radius*radius,disc=bq*bq-cq;if(disc<0)return -1;
            float t=-bq-(float)Math.Sqrt(disc);if(t<0)t=cq<=0?0:-1;return t>=0&&t<=length?t:-1;
        }
        static float Gl40Length(Float3 v){return (float)Math.Sqrt(v.X*v.X+v.Y*v.Y+v.Z*v.Z);}
        static float Gl40Angle(Float3 a,Float3 b){double d=(a.X*b.X+a.Y*b.Y+a.Z*b.Z)/(Gl40Length(a)*Gl40Length(b));return (float)(Math.Acos(Math.Max(-1,Math.Min(1,d)))*180/Math.PI);}

        // Host/guest wire: what a guest decodes from a host carrying the pump (and a dual HEADSTONE secondary).
        public static string WireRoundTrip()
        {
            var rows=new[]{new R26RemoteEquipment("host-a","pump12",1,false,false),new R26RemoteEquipment("host-b","hand50",1,false,false,false,"hand50"),new R26RemoteEquipment("host-c","xbow",0,false,false)};
            R26RemoteEquipment[] back;Need(R26RemoteWire.TryEquipment(R26RemoteWire.Equipment(rows),out back)&&back.Length==3,"Equipment packet with new guns rejected");
            for(int i=0;i<3;i++)Need(back[i].Actor==rows[i].Actor&&back[i].Profile==rows[i].Profile&&back[i].Hand==rows[i].Hand&&back[i].SecondaryProfile==rows[i].SecondaryProfile,"Equipment row changed in transit: "+rows[i].Profile);
            var dirs=R27PelletPattern.Directions(new Float3(0,0,1),new Float3(1,0,0),new Float3(0,1,0),8,3f);
            R26RemoteVolley volley;Need(R26RemoteWire.TryVolley(R26RemoteWire.Volley(new R26RemoteVolley("host-a","pump12",1,12.5,new Float3(1,2,3),dirs,7)),out volley)&&volley.Profile=="pump12"&&volley.Directions.Length==8,"Pump volley did not survive the remote wire");
            R24LanShot shot;Need(R24LanShot.TryDecode(new R24LanShot("pump12",0,3.25,new Float3(1,2,3),dirs).Encode(),out shot)&&shot.Directions.Length==8,"Pump host shot did not decode");
            Need(!new R24LanShot("hand50",0,1,new Float3(),dirs).Valid,"A 1-pellet gun accepted 8 rays");
            return "equipment rows pump12/hand50(+dual code "+R24LanLoadout.SidearmCode("hand50")+")/xbow decode intact; pump12 8-ray volley and host shot decode; hand50 rejects 8 rays";
        }
    }
}
#endif
