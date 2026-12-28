#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;using System.Collections.Generic;using System.Globalization;using Ashfall.Core;using Ashfall.Modules.Networking;using Ashfall.Modules.Sessions;using Ashfall.Modules.HealthStates;
using Ashfall.Integration.Playable.HandsWeapons;using Ashfall.Integration.Playable.Match;
namespace Ashfall.Integration.Playable.Networking {
 // Room check of AXE, SHIRT CANNON and RECORD SLINGER: a real host, two real guests and one of the host's bots play a real match over an
 // in-memory line with delay that loses every 7th unreliable frame. A plain room of walls, simulated time, no scene and no Unity engine calls, so
 // tools/speed-weapons/room.sh runs it in seconds outside Unity. Not in any build.
 public sealed partial class R24LanLobby {
  public static class StageRoomTest {
   sealed class Msg{public double At;public long Order;public Link Via;public byte[] Bytes;}
   sealed class Link{public End To;public string SeenAs;public double Delay;public bool Open=true;}
   sealed class Net{public double Now;public long Order;public readonly List<Msg> Wire=new List<Msg>();int unreliable;public bool Drop(){return ++unreliable%7==0;}}
   sealed class End:IPumpedTransport {
    readonly Net net;public readonly string Name;public readonly double Base;public R24LanLobby Lobby;public readonly Dictionary<string,Link> Links=new Dictionary<string,Link>(StringComparer.Ordinal);readonly Queue<KeyValuePair<string,byte[]>> inbox=new Queue<KeyValuePair<string,byte[]>>();
    // The body: feet, which way it looks, both hands; what it holds; what it saw of the others.
    public Float3 Feet;public bool Back;public Func<double,R24LanTransform> Hand;public string Held;public double NextPose,NextHeld;public readonly List<R25MeleeHit> Rows=new List<R25MeleeHit>();public readonly Dictionary<string,Seen> Flown=new Dictionary<string,Seen>(StringComparer.Ordinal);
    public End(Net net,string name,double clockBase){this.net=net;Name=name;Base=clockBase;}public double Local{get{return net.Now+Base;}}
    public void Send(string peer,byte[] payload,bool reliable){Link link;if(!Links.TryGetValue(peer,out link)||!link.Open||!reliable&&net.Drop())return;net.Wire.Add(new Msg{At=net.Now+link.Delay,Order=++net.Order,Via=link,Bytes=(byte[])payload.Clone()});}
    public void Pump(){var due=new List<Msg>();foreach(var m in net.Wire)if(m.Via.To==this&&m.At<=net.Now)due.Add(m);due.Sort(delegate(Msg a,Msg b){int c=a.At.CompareTo(b.At);return c!=0?c:a.Order.CompareTo(b.Order);});foreach(var m in due){net.Wire.Remove(m);if(m.Via.Open)inbox.Enqueue(new KeyValuePair<string,byte[]>(m.Via.SeenAs,m.Bytes));}}
    public bool TryReceive(out string peer,out byte[] payload){if(inbox.Count==0){peer=null;payload=null;return false;}var m=inbox.Dequeue();peer=m.Key;payload=m.Value;return true;}
    public void Dispose(){}
    public Float3 Head{get{return new Float3(Feet.X,Feet.Y+1.6f,Feet.Z);}}
   }
   sealed class Seen{public string Kind;public int Rows,Turns;public bool Ended,Met,Batted;public Float3 Way,Last;}
   // Inner walls: x -6..6, y 0..6, z -10..10.
   sealed class Hall:IR24LanProjectileWorld,ISpawnWorld {
    public static readonly Float3 Low=new Float3(-6,0,-10),High=new Float3(6,6,10);
    public bool Sweep(Float3 from,Float3 to,float radius,out float distance,out Float3 normal){
     var d=Sub(to,from);float range=(float)Math.Sqrt(Distance2(from,to));distance=range;normal=new Float3();bool hit=false;float best=1;
     Side(from.X,d.X,Low.X+radius,High.X-radius,new Float3(1,0,0),ref best,ref normal,ref hit);Side(from.Y,d.Y,Low.Y+radius,High.Y-radius,new Float3(0,1,0),ref best,ref normal,ref hit);Side(from.Z,d.Z,Low.Z+radius,High.Z-radius,new Float3(0,0,1),ref best,ref normal,ref hit);distance=range*best;return hit;
    }
    static void Side(float at,float way,float low,float high,Float3 axis,ref float best,ref Float3 normal,ref bool hit){if(way==0)return;float t=((way<0?low:high)-at)/way;if(t<0)t=0;if(t>best)return;best=t;hit=true;normal=way<0?axis:new Float3(-axis.X,-axis.Y,-axis.Z);}
    public float Trace(Float3 from,Float3 way,float range){float distance;Float3 normal;Sweep(from,R23WeaponPoseMath.Add(from,R23WeaponPoseMath.Scale(way,range)),0,out distance,out normal);return distance;}
    public SpawnSite[] Sites(string map,bool warmup){var sites=new List<SpawnSite>();for(int i=0;i<8;i++)sites.Add(new SpawnSite("hall/"+i,new Float3(-3+(i%4)*2,0,i<4?-4:4),-1,true,false));return sites.ToArray();}
    public bool IsSafe(string map,string actor,Float3 feet){return true;}
   }
   static List<string> lines;static Net net;static End host;static List<End> all;static string bot;static Float3 botFeet;static double nextBot;
   static void Note(string line){lines.Add(line);}
   static void Need(bool ok,string what){if(!ok)throw new InvalidOperationException("ROOM FAIL: "+what+" | host: shot="+host.Lobby.LastShotRejection+" raw="+host.Lobby.LastRawTrackingRejection+" melee="+host.Lobby.MeleeHostLastReset);Note("ok   "+what);}
   static string F(float v){return v.ToString("0.0",CultureInfo.InvariantCulture);}
   static R24LanRotation Yaw(double turn){return new R24LanRotation(0,(float)Math.Sin(turn/2),0,(float)Math.Cos(turn/2));}
   static End Guest(string name,double clockBase,double delay){
    string c="c-"+name;var g=new End(net,name,clockBase);all.Add(g);g.Links["host"]=new Link{To=host,SeenAs=c,Delay=delay};host.Links[c]=new Link{To=g,SeenAs="host",Delay=delay};
    g.Lobby=new R24LanLobby(g,delegate(string id){g.Links["host"].Open=false;},delegate{return Guid.NewGuid().ToString("N");},R24LanPeer.LobbyContent);host.Lobby.TransportConnected(c);g.Lobby.StartClient("host",name,g.Local);return g;
   }
   static void Body(End e){
    var l=e.Lobby;R24LanSpawn spawn;if(l.SelectedMap==null||!l.SelectedMap.Active||l.SelectedMap.Rules==null||l.RoundCountdown>0)return;
    if(!l.TryReadSpawn(l.OwnActor,out spawn)){l.RequestSpawn();return;}
    if(net.Now>=e.NextPose){e.NextPose=net.Now+.04;double face=e.Back?Math.PI:0;var root=new R24LanTransform(e.Feet,Yaw(face));float side=e.Back?-1:1;
     var right=e.Hand!=null?e.Hand(net.Now):new R24LanTransform(new Float3(e.Feet.X+.2f*side,e.Feet.Y+1.3f,e.Feet.Z+.35f*side),Yaw(face));var left=new R24LanTransform(new Float3(e.Feet.X-.2f*side,e.Feet.Y+1.1f,e.Feet.Z+.25f*side),Yaw(face));
     l.PublishRawTracking(new R24LanRawTracking(l.SelectedMap.ManifestHash,7,root,new R24LanTransform(e.Head,Yaw(face)),left,right,0,1,spawn.Revision));}
    if(net.Now>=e.NextHeld){e.NextHeld=net.Now+.08;l.RequestEquipment(e.Held,1,false);}
   }
   static void Look(End e){
    R25MeleeHit hit;while(e.Lobby.TryDequeueMeleeHit(out hit))e.Rows.Add(hit);
    foreach(var row in e.Lobby.SharedProjectiles){if(!R33StageRound.Is(row.Kind))continue;Seen s;if(!e.Flown.TryGetValue(row.Id,out s))e.Flown[row.Id]=s=new Seen{Kind=row.Kind,Way=row.Velocity};if(s.Ended)continue;s.Rows++;s.Last=row.Position;s.Batted|=row.Active;
     bool still=Distance2(row.Velocity,new Float3())<.01;if(!still&&row.Kind==R33StageRound.Record&&Distance2(Normalize(row.Velocity),Normalize(s.Way))>.05)s.Turns++;if(!still)s.Way=row.Velocity;if(row.Ended){s.Ended=true;s.Met=still;}}
   }
   static void Step(double seconds){double until=net.Now+seconds;while(net.Now<until-1e-9){net.Now+=1.0/72;
     foreach(var e in all)Body(e);
     if(bot!=null&&net.Now>=nextBot){nextBot=net.Now+.04;R24LanSpawn at;var l=host.Lobby;if(l.SelectedMap!=null&&l.SelectedMap.Active&&l.SelectedMap.Rules!=null&&l.RoundCountdown<=0){if(!l.TryReadSpawn(bot,out at))l.SpawnHostBot(bot);else l.PublishBotRawTracking(bot,new R24LanRawTracking(l.SelectedMap.ManifestHash,7,new R24LanTransform(botFeet,Yaw(0)),new R24LanTransform(new Float3(botFeet.X,1.6f,botFeet.Z),Yaw(0)),new R24LanTransform(new Float3(botFeet.X-.2f,1.1f,botFeet.Z+.2f),Yaw(0)),new R24LanTransform(new Float3(botFeet.X+.2f,1.1f,botFeet.Z+.2f),Yaw(0)),0,1,at.Revision));}}
     foreach(var e in all)if(e.Lobby.State!=R24LanLobbyState.Offline)e.Lobby.Tick(e.Local);foreach(var e in all)Look(e);}}
   static bool Until(Func<bool> done,double seconds){double until=net.Now+seconds;while(net.Now<until){if(done())return true;Step(1.0/72);}return done();}
   static float Life(string actor){R24LanHealthState h;return host.Lobby.TryReadHealth(actor,out h)?h.Health+h.Shield:-1;}
   static bool Throw(End who,string gun,Float3 at,bool lob=true){who.Held=gun;Step(.2);var from=new Float3(who.Feet.X,who.Feet.Y+1.35f,who.Feet.Z+(who.Back?-.5f:.5f));var way=gun==R33StageRound.Shirt&&lob?R33StageRound.Lob(from,at):Normalize(Sub(at,from));return who.Lobby.SubmitShot(gun,0,from,new[]{way});}
   static int Hear(End who,string kind,string target,int hand){int n=0;foreach(var r in who.Rows)if(r.Kind==kind&&(target==null||r.Target==target)&&(hand<0||r.Hand==hand))n++;return n;}
   static Seen Newest(End who,string kind){Seen last=null;long best=-1;foreach(var p in who.Flown){long n=long.Parse(p.Key.Substring(11),CultureInfo.InvariantCulture);if(p.Value.Kind==kind&&n>best){best=n;last=p.Value;}}return last;}
   static int Count(End who,string kind){int n=0;foreach(var s in who.Flown.Values)if(s.Kind==kind)n++;return n;}
   // Throws and waits until everybody has seen the end of it; what the target lost.
   static float Lost(End who,string gun,Float3 at,string target,out Seen seen){float before=Life(target);int rows=Count(all[2],gun);Need(Throw(who,gun,at),who.Name+" throws");Need(Until(delegate{return Count(all[2],gun)>rows&&Newest(all[2],gun).Ended;},5),"the third one in the room sees "+gun+" fly and end");Step(.2);seen=Newest(all[2],gun);return before-Life(target);}

   /// <summary>Plays it all; the lines say what was seen, an exception what was not.</summary>
   public static string[] Run(){
    lines=new List<string>();net=new Net();all=new List<End>();bot=null;nextBot=0;var hall=new Hall();string map=World.R23MapCatalog.DefaultId,hash=new string('a',64);
    var rules=R24PlayableMatchRules.ForPreset("free_for_all",map).With("protection",0f).With("zone_enabled",false).With("health_regen",0f).With("shield_regen",0f).With("score_limit",0).With("time_limit",0).With("damage",.2f).With("loadout","custom").With("start_items","axe+shirtgun+records");
    host=new End(net,"host",3.25);all.Add(host);host.Lobby=new R24LanLobby(host,delegate(string id){Link link;if(host.Links.TryGetValue(id,out link))link.Open=false;},delegate{return Guid.NewGuid().ToString("N");},R24LanPeer.LobbyContent);
    host.Lobby.StartHost("STAGE ROOM","Hosty",map,hash,0);host.Lobby.BindSpawnWorld(hall);host.Lobby.BindCombatWorld(hall.Trace);host.Lobby.BindProjectileWorld(hall);host.Lobby.BindRawTrackingWorldQuery(delegate(Float3 a,Float3 b){return true;});
    var ada=Guest("Ada",1000.5,.025);var bo=Guest("Bo",77.1,.06);host.Feet=new Float3(0,0,-4);ada.Feet=new Float3(0,0,4);ada.Back=true;bo.Feet=new Float3(4.5f,0,8);bo.Back=true;botFeet=new Float3(-4.5f,0,-8);
    Need(Until(delegate{return ada.Lobby.State==R24LanLobbyState.Connected&&bo.Lobby.State==R24LanLobbyState.Connected&&host.Lobby.MemberCount==3;},10),"two guests in the room");
    host.Lobby.SyncHostBots(new[]{0});foreach(var m in host.Lobby.Members)if(IsBotActor(m.Actor))bot=m.Actor;Need(bot!=null,"and one bot of the host");
    Need(host.Lobby.BeginRoundSelection(rules,hash,4711),"the match is chosen");Need(Until(delegate{return ada.Lobby.SelectedMap!=null&&ada.Lobby.SelectedMap.Rules!=null&&bo.Lobby.SelectedMap!=null&&bo.Lobby.SelectedMap.Rules!=null;},5),"and heard of");
    foreach(var e in all)Need(e.Lobby.ReportMapLoaded(hash),e.Name+" has loaded it");string me=host.Lobby.OwnActor,you=ada.Lobby.OwnActor,third=bo.Lobby.OwnActor;
    Need(Until(delegate{R24LanRawTrackingSample raw;return host.Lobby.CombatLive&&host.Lobby.Fresh(me,host.Lobby.clock.Now,out raw)&&host.Lobby.Fresh(you,host.Lobby.clock.Now,out raw)&&host.Lobby.Fresh(third,host.Lobby.clock.Now,out raw)&&host.Lobby.Fresh(bot,host.Lobby.clock.Now,out raw);},12),"the match runs, everybody stands in it");
    foreach(string id in new[]{me,you,third,bot})foreach(string gun in new[]{"axe","shirtgun","records"}){int loaded,reserve;if(!host.Lobby.TryReadAmmo(id,gun,out loaded,out reserve)||gun!="axe"&&loaded!=R24LanLoadout.Capacity(gun,1))Need(false,"custody of "+gun+": "+loaded);}Note("ok   the start kit axe+shirtgun+records is in everybody's hands ("+R24LanLoadout.Capacity("shirtgun",1)+" shirts, "+R24LanLoadout.Capacity("records",1)+" records)");

    // SHIRT CANNON: a guest at the host, twice within the rest, then the host at the guest.
    Seen seen;float lost=Lost(ada,"shirtgun",host.Head,me,out seen);Need(Math.Abs(lost-18*.2f)<.05f&&seen.Met,"a shirt meets the host: "+F(lost*5)+" damage");Need(Hear(host,ShirtRow,me,0)==1&&Hear(ada,ShirtRow,me,0)==1&&Hear(bo,ShirtRow,me,0)==1,"all three hear that it hangs over the host's visor");
    R25MeleeHit worn=host.Rows.Find(delegate(R25MeleeHit r){return r.Kind==ShirtRow;});Need(worn.Point.Z< -7&&worn.Point.Y>2,"with a push away from the thrower: "+F(worn.Point.X)+" "+F(worn.Point.Y)+" "+F(worn.Point.Z)+" m/s");
    int accepted=host.Lobby.AcceptedShots;for(int i=0;i<3;i++)ada.Lobby.SubmitShot("shirtgun",0,ada.Head,new[]{new Float3(0,1,0)});Step(.3);Need(host.Lobby.AcceptedShots==accepted+2&&host.Lobby.LastShotRejection=="cadence","of three in one breath the host refuses the third, as with every gun (it allows one for a late line)");Step(3);
    lost=Lost(ada,"shirtgun",host.Head,me,out seen);Need(lost>3&&Hear(bo,ShirtRow,me,0)==2,"after the rest it covers again");Step(.4);lost=Lost(ada,"shirtgun",host.Head,me,out seen);Need(lost>3&&Hear(bo,ShirtRow,me,0)==2&&Hear(bo,ShirtRow,me,1)==1,"the next one right after it only pushes");
    lost=Lost(host,"shirtgun",ada.Head,you,out seen);Need(Math.Abs(lost-3.6f)<.05f&&Hear(ada,ShirtRow,you,0)==1,"the host's shirt over a guest");
    Throw(host,"shirtgun",new Float3(-5.9f,1.5f,0),false);Need(Until(delegate{return Newest(bo,"shirtgun").Ended&&!Newest(bo,"shirtgun").Met;},4),"a shirt that misses ends at the wall, x "+F(Newest(bo,"shirtgun").Last.X));

    // RECORD SLINGER: straight, off one wall, off two and into the third.
    lost=Lost(ada,"records",new Float3(0,1.3f,-4),me,out seen);Need(Math.Abs(lost-45*.2f)<.05f&&seen.Met&&seen.Turns==0,"a record straight at the host: "+F(lost*5));Step(.7);
    int bounced=host.Lobby.RecordBounces;var from=new Float3(0,1.35f,3.5f);float wall=5.96f;lost=Lost(ada,"records",new Float3(wall,1.3f,-.25f),me,out seen);Need(host.Lobby.RecordBounces==bounced+1&&Math.Abs(lost-54*.2f)<.05f&&seen.Met&&seen.Turns>=1,"off the side wall into the host: "+F(lost*5)+", the third one sees "+seen.Turns+" turn");Step(.7);
    lost=Lost(ada,"records",new Float3(wall,1.35f,1.2f),me,out seen);Need(!seen.Met&&seen.Turns==2&&lost==0,"off two walls and stuck in the third, "+seen.Turns+" turns, at x "+F(seen.Last.X)+" z "+F(seen.Last.Z));

    // A blade sends records back.
    host.Held="axe";float mine=Life(me),yours=Life(you);int tries=0;host.Hand=delegate(double t){double turn=.9*Math.Sin(t*Math.PI*2*1.6);return new R24LanTransform(new Float3(.1f,1.3f,-3.7f),Yaw(turn));};Step(.5);
    while(host.Lobby.RecordsBatted==0&&tries<7){tries++;Throw(ada,"records",new Float3(0,1.3f,-4));Step(.6);}Need(host.Lobby.RecordsBatted>0,"the swinging axe bats a guest's record back, try "+tries);Step(1);Need(Life(you)<yours,"into the one who threw it: "+F((yours-Life(you))*5)+" damage ("+F(mine-Life(me))+" lost by the host)");Seen back=null;foreach(var s in bo.Flown.Values)if(s.Batted)back=s;Need(back!=null&&back.Kind=="records","the third one sees it come back");
    host.Hand=null;Step(.4);

    // AXE: strokes in rhythm at arm's length, the third one rings.
    ada.Held="records";host.Feet=new Float3(0,0,2.9f);Step(.5);Need(Math.Abs(ada.Feet.Z-host.Feet.Z)<1.2f,"the host steps up to the guest");int rang=host.Lobby.ChordsRung,held=host.Lobby.ChordsHeld,struck=host.Lobby.MeleeHostApplied;float strokes=Life(you);double start=net.Now;float arm=.48f;
    // One stroke: 0.3 s through her from the side, 0.6 s back over the head.
    host.Hand=delegate(double t){double p=((t-start)%.9)/.9;double way=p<.34?-1+2*(p/.34):1-2*((p-.34)/.66);float up=p<.34?0:(float)(.9*Math.Sin((p-.34)/.66*Math.PI));return new R24LanTransform(new Float3(.05f+arm*(float)way,1.15f+up,3.15f),Yaw((arm>0?.7:1.2)*way));};
    Need(Until(delegate{return host.Lobby.ChordsRung>rang;},8),"the axe rings after "+(host.Lobby.MeleeHostApplied-struck)+" hits, "+F((strokes-Life(you))*5)+" damage");Need((strokes-Life(you))*5>240,"three strokes with the whole arm do nearly 90 each");Need(host.Lobby.ChordsHeld==held+1,"and holds the one in front of it");
    accepted=host.Lobby.AcceptedShots;Step(.35);ada.Lobby.SubmitShot("records",0,ada.Head,new[]{new Float3(1,0,0)});Step(.2);Need(host.Lobby.AcceptedShots==accepted&&host.Lobby.LastShotRejection=="chord","who is held cannot shoot (after the quarter second of grace for a late line)");Need(Hear(ada,R33Chord.Kind,null,-1)==2&&Hear(bo,R33Chord.Kind,null,-1)==2,"everybody hears the ring and who it holds");
    host.Hand=null;host.Feet=new Float3(0,0,-4);Step(1);ada.Lobby.SubmitShot("records",0,ada.Head,new[]{new Float3(1,0,0)});Step(.2);Need(host.Lobby.AcceptedShots==accepted+1,"a second later the guest shoots again");Step(3);

    // The host's bot throws both.
    foreach(string gun in new[]{"shirtgun","records"}){float life=Life(me);var muzzle=new Float3(botFeet.X,1.35f,botFeet.Z+.4f);var goal=new Float3(0,1.3f,-4);host.Lobby.PublishBotEquipment(bot,gun);Need(host.Lobby.SubmitBotShot(bot,gun,muzzle,gun=="shirtgun"?R33StageRound.Lob(muzzle,goal):Normalize(Sub(goal,muzzle))),"the bot throws "+gun);Step(1.2);Need(life-Life(me)>3&&Newest(ada,gun).Met,"and meets the host: "+F((life-Life(me))*5));}
    Need(Hear(ada,ShirtRow,me,0)==3,"the guests see the bot's shirt on the host");
    // To the end: a kill with a record counts and has its name.
    int deaths=0;for(int i=0;i<40&&deaths==0;i++){Throw(bo,"records",new Float3(botFeet.X,1.3f,botFeet.Z));Step(.4);R24LanHealthState h;if(host.Lobby.TryReadHealth(bot,out h)&&h.Life!=LifeState.Alive)deaths++;if(i%7==6){bo.Lobby.SubmitReload("records",-1);Step(1.6);}}
    R24LanScoreRow score;Need(deaths==1&&Until(delegate{return ada.Lobby.TryReadScore(third,out score)&&score.Kills==1;},2),"a guest takes the bot out with records, the board counts it");
    var kills=(System.Collections.IList)typeof(Stats.R26StatsTracker).GetField("kills",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance).GetValue(host.Lobby.statsRound);var last=kills.Count==0?null:(Stats.R26StatsKill)kills[kills.Count-1];Need(last!=null&&last.Weapon=="records"&&last.Killer==third&&last.Victim==bot,"the match report names the weapon: "+(last==null?"nothing":last.Weapon+", "+last.Class));
    foreach(var g in new[]{ada,bo})Need(g.Lobby.State==R24LanLobbyState.Connected,g.Name+" is still in the room at the end");
    Note("shirts worn "+host.Lobby.ShirtsWorn+", ricochets "+host.Lobby.RecordBounces+", batted "+host.Lobby.RecordsBatted+", rings "+host.Lobby.ChordsRung+", simulated "+F((float)net.Now)+" s");foreach(var e in all)e.Lobby.Dispose();return lines.ToArray();
   }
  }
 }
}
#endif
