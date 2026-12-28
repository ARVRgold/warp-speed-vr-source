using System;
using System.Collections.Generic;
using System.IO;
using Ashfall.Core;
using Ashfall.Modules.Combat;
using Ashfall.Modules.Construction;
using Ashfall.Modules.HealthStates;
using Ashfall.Modules.Networking;
namespace Ashfall.Integration.Playable.Networking
{
    public struct R26BulletSurface
    {
        public float Distance;public Float3 Normal;public byte RangeTarget;
    }
    public struct R26BulletContact
    {
        public string Actor;public long Id;public byte Pellet,RangeTarget;public bool MapSurface,MetalCover,BodyContact;public Float3 Point,Normal;public float Damage;
    }
    public sealed partial class R24LanLobby
    {
        const byte ContactLayout=11;
        sealed class Flight
        {
            public string Actor,Mount;public long Id;public R24LanBallisticProfile Gun;public int Stars,Mask,Team;
            public double Start,View;public float Distance;public Float3 Origin;public Float3[] Rays;
        }
        // HITBOX: what the shooter saw of a body is older than the flight clock by the shooter's
        // one-way latency (command receipt minus its host-time stamp) plus R24LanRemoteAvatar's
        // exponential smoothing (rate 18/s, a 1/18 s lag on a moving pose). Total body rewind is capped.
        const double RemoteAvatarLag=1.0/18,BodyRewindLimit=.35;
        struct VehicleCover{internal string Id,Kind,Rider;internal Float3 Center,Up;internal float Yaw,TurretYaw,Pitch,Lift;}
        struct GuardCover{internal string Owner;internal BulletGuard Guard;}
        sealed class CoverSample
        {
            internal double Time;internal PlacedPanel[] Panels;
            internal readonly List<VehicleCover> Vehicles=new List<VehicleCover>();
            internal readonly List<GuardCover> Guards=new List<GuardCover>();
        }
        readonly CoverSample[] coverHistory=new CoverSample[32];int coverNext,coverCount;
        long panelVersion=-1;PlacedPanel[] panelShapes;
        void CaptureCover()
        {
            int slot=coverNext;var last=coverCount==0?null:coverHistory[(coverNext+31)%32];
            if(last!=null&&Math.Floor(clock.Now*128)==Math.Floor(last.Time*128))slot=(coverNext+31)%32;
            else{coverNext=(coverNext+1)%32;coverCount=Math.Min(32,coverCount+1);}
            var frame=coverHistory[slot]??(coverHistory[slot]=new CoverSample());frame.Time=clock.Now;
            if(panelVersion!=constructionRevision||panelShapes==null){panelShapes=SharedPanels;panelVersion=constructionRevision;}
            frame.Panels=panelShapes;frame.Vehicles.Clear();frame.Guards.Clear();
            if(VehiclesLive)foreach(var v in vehicles.Values)if(!v.Destroyed)frame.Vehicles.Add(new VehicleCover{Id=v.Id,Kind=v.Kind,Rider=v.Rider,Center=VehicleRoot(v),Yaw=VehicleYaw(v),TurretYaw=v.TurretYaw,Pitch=v.GunPitch,Lift=GunLift(v),Up=CoverUp(v)});
            foreach(var pair in equipment){BulletGuard guard;if(TryFlightGuard(pair.Key,pair.Value,out guard))frame.Guards.Add(new GuardCover{Owner=pair.Key,Guard=guard});}
        }
        bool TryFlightGuard(string actor,EquippedWeapon e,out BulletGuard guard)
        {
            guard=null;if(e.Id==null||e.Blade==null||e.Suppressed||e.Blocked||clock.Now-e.At>.5||clock.Now-e.SampleAt>.15)return false;
            var member=sessions.Get(actor);var h=member==null?null:hostHealth.Read(member.CanonicalActorId);CombatActor owner;R24LanRawTrackingSample pose;
            return h!=null&&h.Life==LifeState.Alive&&combat.TryGetValue(actor,out owner)&&owner.Weapons.ContainsKey(e.Id)&&Fresh(actor,clock.Now,out pose)&&e.Blade.TryReadBulletGuard(e.Model,true,out guard);
        }
        CoverSample CoverAt(double at)
        {
            int i=(coverNext+31)%32;for(int n=1;n<coverCount&&coverHistory[i].Time>at+.000001;n++)i=(i+31)%32;
            return coverHistory[i];
        }
        // HITBOX: a body is the rewound tracked pose at t0 (root, head, glove-art hands), swept by
        // its head displacement to t1. Per-bone capsules are solved lazily after the broad phase.
        struct BodySweep{internal string Actor;internal Float3 Head,Delta,Root,Left,Right;internal R24LanRotation HeadRotation,LeftRotation,RightRotation,RootRotation;internal float Bound;internal int Seat;internal bool Solved;}
        readonly BodySweep[] movingBodies=new BodySweep[Capacity];
        readonly R26BodyHitVolumes[] bodyVolumes=new R26BodyHitVolumes[Capacity];
        public long BodyBroadPhaseRejects{get;private set;}public long BodySolves{get;private set;}public string LastBodyHitPart{get;private set;}
        static Float3 LerpPoint(Float3 a,Float3 b,float t){return new Float3(a.X+(b.X-a.X)*t,a.Y+(b.Y-a.Y)*t,a.Z+(b.Z-a.Z)*t);}
        static R24LanRotation LerpRotation(R24LanRotation a,R24LanRotation b,float t)
        {
            float sign=a.X*b.X+a.Y*b.Y+a.Z*b.Z+a.W*b.W<0?-1:1;
            float x=a.X+(b.X*sign-a.X)*t,y=a.Y+(b.Y*sign-a.Y)*t,z=a.Z+(b.Z*sign-a.Z)*t,w=a.W+(b.W*sign-a.W)*t;
            float n=(float)Math.Sqrt(x*x+y*y+z*z+w*w);return n>1e-6f?new R24LanRotation(x/n,y/n,z/n,w/n):a;
        }
        // The rider's seat as remote viewers pose it: hoverbike riders astride (ScooterSeated), other riders seated.
        int SeatOf(string actor)
        {
            foreach(var v in vehicles.Values)if(v.Rider==actor&&!v.Destroyed)return v.Kind=="hoverbike"?R26BodyHitVolumes.SeatScooter:R26BodyHitVolumes.SeatVehicle;
            R24LanPoseSnapshot presence;return TryReadPresence(actor,out presence)&&presence.Pose.Riding?R26BodyHitVolumes.SeatVehicle:R26BodyHitVolumes.SeatNone;
        }
        R26BodyHitVolumes SolveBody(int k)
        {
            var volumes=bodyVolumes[k]??(bodyVolumes[k]=new R26BodyHitVolumes());var b=movingBodies[k];
            if(!b.Solved){volumes.Solve(b.Root,b.Head,b.HeadRotation,b.Left,b.LeftRotation,b.Right,b.RightRotation,b.Seat,b.RootRotation);movingBodies[k].Solved=true;BodySolves++;}
            return volumes;
        }
        int SampleBodies(Flight f,Ashfall.Modules.Sessions.MemberSnapshot[] roster,double t0,double t1)
        {
            int count=0;var histories=roundRules==null?inventoryTracking:rawTracking;
            foreach(var member in roster){
                if(member.ActorId==f.Actor||!member.Loaded||!member.HasPosition)continue;
                var hp=hostHealth.Read(member.CanonicalActorId);if(hp==null||!hp.Connected||hp.Life!=LifeState.Alive)continue;
                R24LanRawTrackingSample pose;if(!Fresh(member.ActorId,t1,out pose))continue;
                Float3 h0,h1;var history=histories[member.ActorId];double v0=t0-f.View,v1=t1-f.View;
                if(!history.HeadAt(v1,out h1)&&!history.HeadAt(v1=t1,out h1))continue;if(!history.HeadAt(v0,out h0)){h0=h1;v0=v1;}
                R24LanRawTracking a,b;float blend;if(!history.PoseAt(v0,out a,out b,out blend))continue;
                var root=LerpPoint(a.Root.Position,b.Root.Position,blend);var left=LerpPoint(a.Left.Position,b.Left.Position,blend);var right=LerpPoint(a.Right.Position,b.Right.Position,blend);
                movingBodies[count++]=new BodySweep{Actor=member.ActorId,Head=h0,Delta=Sub(h1,h0),Root=root,Left=left,Right=right,Seat=SeatOf(member.ActorId),RootRotation=LerpRotation(a.Root.Rotation,b.Root.Rotation,blend),
                    HeadRotation=LerpRotation(a.Head.Rotation,b.Head.Rotation,blend),
                    LeftRotation=R26BodyHitVolumes.GloveArt(LerpRotation(a.Left.Rotation,b.Left.Rotation,blend),0),
                    RightRotation=R26BodyHitVolumes.GloveArt(LerpRotation(a.Right.Rotation,b.Right.Rotation,blend),1),
                    Bound=0};movingBodies[count-1].Bound=R26BodyHitVolumes.BoundRadius(root,h0,left,right,movingBodies[count-1].Seat);
            }
            return count;
        }
        static bool NearSegment(Float3 from,Float3 to,Float3 p,float margin)
        {
            return p.X>=Math.Min(from.X,to.X)-margin&&p.X<=Math.Max(from.X,to.X)+margin&&p.Y>=Math.Min(from.Y,to.Y)-margin&&p.Y<=Math.Max(from.Y,to.Y)+margin&&p.Z>=Math.Min(from.Z,to.Z)-margin&&p.Z<=Math.Max(from.Z,to.Z)+margin;
        }
        readonly List<Flight> flights=new List<Flight>();
        readonly Stack<Flight> flightPool=new Stack<Flight>();
        readonly Queue<R26BulletContact> bulletContacts=new Queue<R26BulletContact>();
        readonly R26BulletContact[] contactsThisStep=new R26BulletContact[8];
        readonly string[] victimsThisStep=new string[8];readonly bool[] headsThisStep=new bool[8];readonly int[] partsThisStep=new int[8];readonly Float3[] anchorsThisStep=new Float3[8];
        Func<Float3,Float3,float,double,double,R26BulletSurface> firearmSurface;long contactReceived;
        public void BindFirearmSurface(Func<Float3,Float3,float,double,double,R26BulletSurface> trace){Check();firearmSurface=trace;}
        public bool TryDequeueBulletContact(out R26BulletContact value){value=default(R26BulletContact);if(bulletContacts.Count==0)return false;value=bulletContacts.Dequeue();return true;}
        void ClearBulletFlights(){flights.Clear();coverCount=coverNext=0;panelShapes=null;flightFrames.Clear();bulletContacts.Clear();contactReceived=0;}
        internal long LastLocalGameCommand{get{return gameCommandSequence;}}
        void LaunchMountedBullet(string actor,string mount,Float3 origin,Float3 direction,R24LanBallisticProfile profile)
        {
            if(actor==OwnActor)checked{gameCommandSequence++;}
            LaunchVolley(actor,new R24LanShot(profile.Id,0,clock.Now,origin,new[]{direction}),profile,1,false,mount);
        }
        void LaunchVolley(string actor,R24LanShot shot,R24LanBallisticProfile gun,int stars,bool blocked,string mount=null)
        {
            long id=gameCommandSequence;if(actor!=OwnActor){bool foundPeer=false;foreach(var peer in peers.Values)if(peer.Actor==actor){id=peer.LastGameCommand;foundPeer=true;break;}if(!foundPeer)id=checked(++gameCommandSequence);}
            id=Math.Max(1,id);double start=Math.Max(clock.Now-.2,Math.Min(clock.Now,shot.Time));
            var history=roundRules==null?inventoryTracking:rawTracking;R24LanRawTrackingHistory self;
            if(history.TryGetValue(actor,out self))start=Math.Max(start,self.OldestTime);
            if(coverCount>0)start=Math.Max(start,coverHistory[(coverNext-coverCount+32)%32].Time);
            var rays=blocked?new Float3[0]:shot.Directions;for(int i=0;i<rays.Length;i++)rays[i]=Normalize(rays[i]);
            StatsShot(actor,gun.Id,mount);BroadcastRemoteVolley(actor,shot,rays,id,start);if(blocked){CancelBulletPrediction(actor,id);return;}
            var f=flightPool.Count>0?flightPool.Pop():new Flight();f.Actor=actor;f.Mount=mount;f.Id=id;f.Origin=shot.Origin;f.Rays=rays;f.Mask=(1<<rays.Length)-1;
            f.Gun=gun;f.Team=sessions.Get(actor).Team;f.Stars=stars;f.Start=start;f.Distance=0;
            f.View=Math.Max(0,Math.Min(Math.Max(0,clock.Now-Math.Min(clock.Now,shot.Time))+RemoteAvatarLag,BodyRewindLimit-(clock.Now-start)));flights.Add(f);
        }
        static Float3 Along(Float3 a,Float3 d,float length){return new Float3(a.X+d.X*length,a.Y+d.Y*length,a.Z+d.Z*length);}
        void TickBulletFlights()
        {
            if(!InventoryLive){if(flights.Count!=0||coverCount!=0)ClearBulletFlights();return;}
            CaptureCover();if(flights.Count==0)return;
            var roster=sessions.CaptureMembers();
            for(int i=0;i<flights.Count;){
                var f=flights[i];float end=f.Gun.Travel(clock.Now-f.Start);
                while(f.Mask!=0&&end>f.Distance){
                    // Resolve a backlog on the host timeline in small swept intervals.
                    float next=Math.Min(end,f.Distance+f.Gun.Speed*.02f);
                    SweepVolley(f,next,roster);f.Distance=next;
                }
                if(f.Mask!=0&&f.Distance<f.Gun.Range){i++;continue;}
                flights.RemoveAt(i);f.Rays=null;flightPool.Push(f);
            }
        }
        void SweepVolley(Flight f,float next,Ashfall.Modules.Sessions.MemberSnapshot[] roster)
        {
            int count=0;float length=next-f.Distance;
            double t0=f.Start+f.Distance/f.Gun.Speed,t1=f.Start+next/f.Gun.Speed;
            var cover=CoverAt(t1);int bodies=f.Mount!=null&&!CombatLive?0:SampleBodies(f,roster,t0,t1);
            for(int j=0;j<f.Rays.Length;j++){
                if((f.Mask&(1<<j))==0)continue;
                var d=f.Rays[j];var from=Along(f.Origin,d,f.Distance);
                var surface=firearmSurface!=null?firearmSurface(from,d,length,t0,t1):new R26BulletSurface{Distance=ballisticTrace(from,d,length)};
                float nearest=surface.Distance;if(!Finite(nearest)||nearest<0)nearest=0;
                bool map=nearest<=length&&(firearmSurface!=null||nearest<length);nearest=Math.Min(length,nearest);
                var end=Along(from,d,nearest);bool guarded=false;
                foreach(var g in cover.Guards){float fraction;if(g.Owner!=f.Actor&&g.Guard.Intersects(from,Along(from,d,nearest),out fraction)){nearest*=fraction;guarded=true;map=false;}}
                string panel=null,bike=null;
                var panels=cover.Time>=clock.Now-.000001&&panelVersion!=constructionRevision?SharedPanels:cover.Panels;
                foreach(var p in panels){if(!NearSegment(from,end,p.Shape.Center,8))continue;
                    float t=BoxRay(from,d,p.Shape,nearest);if(t<=nearest&&(panel==null||t<nearest||String.CompareOrdinal(p.Id,panel)<0)){panel=p.Id;nearest=t;}}
                foreach(var v in cover.Vehicles){if(v.Id==f.Mount)continue;
                    float t=VehicleFlightEntry(v,bodies,from,d,nearest,length,t0-f.View);if(t<nearest||t==nearest&&!map&&!guarded&&panel==null&&bike==null){bike=v.Id;panel=null;nearest=t;}}
                string victim=null;bool head=false;Float3 anchor=new Float3();int victimPart=-1;
                for(int k=0;k<bodies;k++){
                    var body=movingBodies[k];var h0=body.Head;
                    var relative=Sub(Along(new Float3(),d,length),body.Delta);
                    if(!NearSegment(from,Along(from,relative,1),h0,body.Bound))continue;
                    float rel=(float)Math.Sqrt(Distance2(relative,new Float3()));
                    if(rel<=0)continue;var u=Normalize(relative);
                    // Broad phase: the conservative bound sphere about the eye before any per-bone solve.
                    if(MovingSphere(from,u,h0,body.Bound)>rel){BodyBroadPhaseRejects++;continue;}
                    int part;float hit=SolveBody(k).Raycast(from,u,rel,out part)*length/rel;if(part<0)continue;
                    if(hit<nearest||hit==nearest&&!map&&!guarded&&panel==null&&bike==null&&victim==null){nearest=hit;victim=body.Actor;anchor=Along(h0,body.Delta,hit/length);head=part==R26BodyHitVolumes.Head;victimPart=part;LastBodyHitPart=R26BodyHitVolumes.Names[part];}
                }
                if(victim==null&&panel==null&&bike==null&&!map&&!guarded&&nearest>=length)continue;
                f.Mask&=~(1<<j);bool native=map&&victim==null&&panel==null&&bike==null;
                float damage=f.Gun.Damage(f.Stars,head,f.Distance+nearest);
                contactsThisStep[count]=new R26BulletContact{Actor=f.Actor,Id=f.Id,Pellet=(byte)j,Point=Along(from,d,nearest),Normal=native&&surface.Normal.IsFinite&&Distance2(surface.Normal,new Float3())>.1?surface.Normal:Along(new Float3(),d,-1),RangeTarget=native?surface.RangeTarget:(byte)0,MapSurface=native,BodyContact=victim!=null,MetalCover=victim==null&&(panel!=null||bike!=null),Damage=damage};
                anchorsThisStep[count]=anchor;victimsThisStep[count]=victim;headsThisStep[count]=head;partsThisStep[count]=victim==null?-1:victimPart;count++;
                if(victim==null){if(bike!=null&&CombatLive)DamageVehicle(bike,damage*f.Gun.HardTarget,true);else if(panel!=null&&InventoryLive)DamageSharedPanel(panel,damage*f.Gun.HardTarget);}
            }
            if(count==0)return;
            BroadcastContacts(f,count);
            if(!CombatLive)return;
            for(int j=0;j<count;j++){
                string victim=victimsThisStep[j];if(victim==null)continue;float amount=0;bool head=false;int part=partsThisStep[j];
                for(int k=j;k<count;k++)if(victimsThisStep[k]==victim){amount+=contactsThisStep[k].Damage*(headsThisStep[k]?roundRules.Headshots:1);head|=headsThisStep[k];victimsThisStep[k]=null;}
                var contact=contactsThisStep[j];
                var firearm=new R26FirearmHit{Shooter=f.Actor,Volley=f.Id,Pellet=contact.Pellet,Part=(byte)part,Contact=contact.Point,Normal=contact.Normal};
                SpeedMomentumScale(f.Actor,victim,f.Start,ref amount);StatsBefore(victim);bool applied=ApplyCombatDamageAt(f.Actor,victim,amount,false,f.Team,head?2:1,f.Origin,null,anchorsThisStep[j],firearm:firearm);StatsAfter(f.Actor,victim,f.Mount!=null?"mounted_gun":f.Gun.Id,f.Id,f.Start,true,head?2:1,f.Team,applied);
                if(ShotDiagnostics!=null)ShotDiagnostics("contact id="+f.Id+" shooter="+f.Actor+" victim="+victim+" launch="+f.Start.ToString("F5")+" now="+clock.Now.ToString("F5")+" applied="+applied+" part="+(part<0?"-":R26BodyHitVolumes.Names[part])+" head="+head+" view="+f.View.ToString("F3"));
            }
        }
        static float MovingSphere(Float3 from,Float3 unit,Float3 center,float radius){return Distance2(from,center)<=radius*radius?0:SphereRay(from,unit,center,radius);}
        void QueueContact(R26BulletContact contact){if(bulletContacts.Count>=512)bulletContacts.Dequeue();bulletContacts.Enqueue(contact);}
        readonly Dictionary<string,Queue<byte[]>> flightFrames=new Dictionary<string,Queue<byte[]>>(StringComparer.Ordinal);
        void SendFlight(string connection,byte[] frame)
        {
            Queue<byte[]> q;
            if(!flightFrames.TryGetValue(connection,out q)){if(Send(connection,frame))return;q=new Queue<byte[]>();flightFrames.Add(connection,q);}
            else if(q.Count==0&&Send(connection,frame))return;
            if(q.Count<128)q.Enqueue(frame);
        }
        void FlushFlights()
        {
            if(flightFrames.Count==0)return;
            foreach(var peer in peers){Queue<byte[]> q;if(!flightFrames.TryGetValue(peer.Key,out q))continue;
                int budget=16;while(q.Count!=0&&budget-->0&&Send(peer.Key,q.Peek()))q.Dequeue();}
        }
        void CancelBulletPrediction(string actor,long id)
        {
            var stop=new R26BulletContact{Actor=actor,Id=id,Pellet=255};
            if(actor==OwnActor){QueueContact(stop);return;}
            foreach(var peer in peers)if(peer.Value.Actor==actor){
                using(var stream=new MemoryStream())using(var w=new BinaryWriter(stream,Utf8)){
                    w.Write(ContactLayout);Write(w,actor,64);w.Write(id);w.Write((byte)0);
                    SendFlight(peer.Key,Packet(PacketKind.Snapshot,ScoreFeature,OwnActor,stream.ToArray(),checked(++remoteVisualSequence)));
                }return;
            }
        }
        void BroadcastContacts(Flight f,int count)
        {
            using(var stream=new MemoryStream())using(var w=new BinaryWriter(stream,Utf8)){
                w.Write(ContactLayout);Write(w,f.Actor,64);w.Write(f.Id);w.Write((byte)count);
                for(int i=0;i<count;i++){var c=contactsThisStep[i];QueueContact(c);w.Write((byte)(c.Pellet|(c.MapSurface?8:0)|(c.MetalCover?16:0)|(c.BodyContact?32:0)));w.Write(c.RangeTarget);w.Write(c.Point.X);w.Write(c.Point.Y);w.Write(c.Point.Z);w.Write(c.Normal.X);w.Write(c.Normal.Y);w.Write(c.Normal.Z);w.Write(c.Damage);}
                var frame=Packet(PacketKind.Snapshot,ScoreFeature,OwnActor,stream.ToArray(),checked(++remoteVisualSequence));foreach(var peer in peers)if(RemotePeerReady(peer.Value))SendFlight(peer.Key,frame);
            }
        }
        bool ReadBulletContacts(Packet packet)
        {
            if(packet.Payload==null||packet.Payload.Length==0||packet.Payload[0]!=ContactLayout)return false;
            if(packet.BaseSequence!=-1||packet.Sequence<=contactReceived)return true;
            try{using(var s=new MemoryStream(packet.Payload,false))using(var r=new BinaryReader(s,Utf8)){
                r.ReadByte();string actor=Read(r,64);long id=r.ReadInt64();int n=r.ReadByte();if(!HasMember(actor)||id<=0||n>8||s.Length-s.Position!=30*n)return true;
                if(n==0){if(actor==OwnActor){contactReceived=packet.Sequence;QueueContact(new R26BulletContact{Actor=actor,Id=id,Pellet=255});}return true;}
                int mask=0;for(int i=0;i<n;i++){
                    int flags=r.ReadByte();if(flags>63||((flags&56)!=0&&(flags&56)!=8&&(flags&56)!=16&&(flags&56)!=32))return true;var c=new R26BulletContact{Actor=actor,Id=id,Pellet=(byte)(flags&7),MapSurface=(flags&8)!=0,MetalCover=(flags&16)!=0,BodyContact=(flags&32)!=0,RangeTarget=r.ReadByte(),Point=new Float3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle()),Normal=new Float3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle()),Damage=r.ReadSingle()};
                    if(c.RangeTarget!=0&&!c.MapSurface||(mask&(1<<c.Pellet))!=0||!c.Point.IsFinite||!c.Normal.IsFinite||!Finite(c.Damage)||c.Damage<0)return true;
                    mask|=1<<c.Pellet;contactsThisStep[i]=c;
                }
                contactReceived=packet.Sequence;for(int i=0;i<n;i++)QueueContact(contactsThisStep[i]);
            }}catch(InvalidDataException){}catch(IOException){}catch(ArgumentException){}return true;
        }
    }
    // HITBOX (r23): per-bone hit capsules in the shape of the remote avatar, solved from the
    // same inputs R23PlayerAppearance poses a remote avatar from (RemoteMode, upright, not
    // riding): rig root (ground), tracked eye/head rotation and the two glove-art hands.
    // Body frame, collar/head seat, two-bone arm IK (R26AvatarJointMath.Arm, solved without
    // the per-frame carried bend so the host stays deterministic) and the leg solve are
    // transcribed; capsule radii come from the median outfit meshbins (hitbox23 evidence).
    // Pure, allocation-free after construction; host bullets, guest reticles and GRAPPLE can
    // all solve from either host-accepted raw tracking or rendered presence poses.
    public struct R26BodyCapsule{public Float3 A,B;public float Radius;}
    public sealed class R26BodyHitVolumes
    {
        public const int SeatNone=0,SeatVehicle=1,SeatScooter=2;
        public const int Head=0,Neck=1,ChestLeft=2,ChestRight=3,Pelvis=4,LeftUpperArm=5,LeftForearm=6,RightUpperArm=7,RightForearm=8,LeftThigh=9,LeftShin=10,LeftBoot=11,RightThigh=12,RightShin=13,RightBoot=14,Count=15;
        public static readonly string[] Names={"head","neck","chest-left","chest-right","pelvis","left-upper-arm","left-forearm","right-upper-arm","right-forearm","left-thigh","left-shin","left-boot","right-thigh","right-shin","right-boot"};
        // Median AvatarHead core bottom (neck joint) in source standing coordinates; SourceEyeY 1.68.
        const float SourceEyeY=1.68f,NeckBaseY=1.47f,HeadTiltLimit=25,ArmRadius=.065f,ForearmRadius=.055f;
        public readonly R26BodyCapsule[] Parts=new R26BodyCapsule[Count];
        public Float3 Eye,Shoulder,Hip,LeftElbow,RightElbow,LeftWrist,RightWrist,LeftKnee,RightKnee,LeftFoot,RightFoot;
        public float Height;
        // Glove-art rotation of a raw tracked controller (R23TrackedGripPose.GloveLocalRotation; Unity-free copy).
        public static R24LanRotation GloveArt(R24LanRotation raw,int hand)
        {
            var g=hand==0?new R24LanRotation(.40611717f,-.54012005f,.64663062f,.35384745f):new R24LanRotation(-.40611717f,-.54012005f,.64663062f,-.35384745f);
            return Mul(raw,g);
        }
        // Conservative bound before any solve: every capsule lies inside this sphere about the eye.
        public static float BoundRadius(Float3 root,Float3 eye,Float3 left,Float3 right,int riding=SeatNone)
        {
            // Legs/boots (riding included) reach at most height+.35 from the eye. An elbow is the IK
            // length L<=max(.32,.501*|wrist-shoulder|) from a wrist within .06 of the glove; tips add .13.
            float d=Math.Max(Length(Sub(left,eye)),Length(Sub(right,eye)));
            // Seated hips follow the shoulder. Include the shin, boot and forward knee spread.
            float body=Math.Max(Clamp(eye.Y-root.Y,.55f,2.2f)+.35f,1.3f);if(riding!=SeatNone)body=Math.Max(body,1.65f);
            return Math.Max(body,d+.13f+Math.Max(.32f,.501f*(d+.34f)));
        }
        public void Solve(Float3 root,Float3 eye,R24LanRotation head,Float3 leftArt,R24LanRotation leftArtRotation,Float3 rightArt,R24LanRotation rightArtRotation,int riding=SeatNone,R24LanRotation rootRotation=default(R24LanRotation),float eyeToShoulder=.18f,float bodyRear=.06f)
        {
            Eye=eye;float ground=root.Y;Height=Clamp(eye.Y-ground,.55f,2.2f);var up=new Float3(0,1,0);bool scooter=riding==SeatScooter&&rootRotation.Unit;
            var forward=Rotate(riding!=SeatNone&&rootRotation.Unit?rootRotation:head,new Float3(0,0,1));forward=new Float3(forward.X,0,forward.Z);
            if(Dot(forward,forward)<=.001f)forward=new Float3(0,0,1);forward=Normalize(forward);
            float yawAngle=(float)Math.Atan2(forward.X,forward.Z);var yaw=new R24LanRotation(0,(float)Math.Sin(yawAngle*.5),0,(float)Math.Cos(yawAngle*.5));
            var right=Rotate(yaw,new Float3(1,0,0));var rear=Scale(forward,-1);var front=forward;
            Shoulder=Add(Sub(eye,Scale(up,Math.Min(eyeToShoulder,Height*.25f))),Scale(rear,bodyRear));
            Hip=Add(new Float3(eye.X,ground+Math.Min(Height*.49f,Height-.28f),eye.Z),Scale(rear,bodyRear));
            if(riding!=SeatNone)Hip=Sub(Shoulder,Scale(up,Vehicles.R26VehicleArmour.Torso));
            float chest=Math.Max(.16f,Shoulder.Y-Hip.Y);
            // Torso: the posed jacket (x -.35..+.32, z -.25..+.18 about hip+up*chest/2, y hip-.1*chest..shoulder+.14*chest)
            // as two vertical capsules, together .64 wide and .38 deep.
            var back=Scale(front,-.035f);float low=Math.Min(.10f,chest*.3f),high=Math.Max(low,chest-.06f);
            for(int i=0;i<2;i++){var side=Add(Scale(right,i==0?-.13f:.13f),back);Parts[ChestLeft+i]=Capsule(Add(Add(Hip,Scale(up,low)),side),Add(Add(Hip,Scale(up,high)),side),.19f);}
            // Pelvis: Belt (x +-.245, y -.31..+.06) as a horizontal capsule.
            var pelvis=Add(Sub(Hip,Scale(up,.12f)),Scale(front,-.01f));Parts[Pelvis]=Capsule(Sub(pelvis,Scale(right,.08f)),Add(pelvis,Scale(right,.08f)),.17f);
            // Collar and head seat (R26AvatarJointMath.Collar/Head with the median neck base; the
            // jacket clamp never binds for an upright body).
            // AVATAR-HEAD (r23): the head seats R26AvatarJointMath.HeadSetBack (.025 m) behind the tracked eye along the upright yaw.
            var setBack=Sub(eye,Scale(forward,.025f));
            var collar=Sub(setBack,new Float3(0,SourceEyeY-NeckBaseY,0));
            var tilt=RotateTowards(yaw,head,HeadTiltLimit);var eyeFromNeck=new Float3(0,SourceEyeY-NeckBaseY,0);
            var seat=Add(collar,ClampLength(Sub(setBack,Add(collar,Rotate(tilt,eyeFromNeck))),.02f));
            // Head mesh spans y 1.445..1.90 and x/z +-.155 about the source eye: capsule 1.58..1.75, r .135.
            var headUp=Rotate(tilt,up);var renderedEye=Add(seat,Rotate(tilt,eyeFromNeck));
            Parts[Head]=Capsule(Sub(renderedEye,Scale(headUp,.10f)),Add(renderedEye,Scale(headUp,.07f)),.135f);
            Parts[Neck]=Capsule(Sub(seat,Scale(up,.04f)),Sub(renderedEye,Scale(headUp,.15f)),.065f);
            for(int i=0;i<2;i++){
                float side=i==0?-1:1;var art=i==0?leftArt:rightArt;var q=i==0?leftArtRotation:rightArtRotation;
                var s=Add(Shoulder,Scale(right,side*.205f));
                // Profile wrist locator (identical for every outfit) plus the cuff offset of PresentJointArm.
                var wrist=Add(art,Rotate(q,new Float3(side*-.001026332f+side*.0024f,.022985152f-.0025f,-.053501696f+.0025f)));
                var hand=Rotate(q,new Float3(0,0,1));
                var inverse=new R24LanRotation(0,-yaw.Y,0,yaw.W);
                var elbow=Add(s,Rotate(yaw,Arm(Rotate(inverse,Sub(wrist,s)),Rotate(inverse,hand),new Float3(side*.75f,-.55f,-.3f))));
                var tip=Add(wrist,Scale(hand,.07f));
                Parts[LeftUpperArm+2*i]=Capsule(s,elbow,ArmRadius);Parts[LeftForearm+2*i]=Capsule(elbow,tip,ForearmRadius);
                if(i==0){LeftElbow=elbow;LeftWrist=wrist;}else{RightElbow=elbow;RightWrist=wrist;}
                // Legs: R23PlayerAppearance.Present remote branch without the cosmetic walk phase.
                var foot=Add(Add(new Float3(eye.X,ground+.07f,eye.Z),Scale(right,side*.115f)),Scale(rear,.10f));
                var leg=Add(Hip,Scale(right,side*.105f));var knee=Add(Scale(Add(leg,foot),.5f),Scale(front,Math.Min(.12f,Height*.10f)));
                if(scooter){knee=Sub(Add(Add(leg,Scale(front,.35f)),Scale(right,side*.18f)),Scale(up,.17f));foot=Sub(Sub(knee,Scale(front,.10f)),Scale(up,.34f));}
                else if(riding!=SeatNone){knee=Sub(Add(leg,Scale(front,.35f)),Scale(up,.12f));foot=Sub(knee,Scale(up,.38f));} // VehicleSeated legs
                Parts[LeftThigh+3*i]=Capsule(leg,knee,.095f);Parts[LeftShin+3*i]=Capsule(knee,foot,.08f);
                Parts[LeftBoot+3*i]=Capsule(Add(foot,Scale(front,-.02f)),Add(foot,Scale(front,.15f)),.07f);
                if(i==0){LeftKnee=knee;LeftFoot=foot;}else{RightKnee=knee;RightFoot=foot;}
            }
        }
        // Nearest entry along a unit ray within maxDistance, or +Infinity. Starting inside a capsule is 0.
        public float Raycast(Float3 origin,Float3 unit,float maxDistance,out int part)
        {
            part=-1;float best=Single.PositiveInfinity;
            for(int i=0;i<Count;i++){float t=CapsuleEntry(origin,unit,Parts[i]);if(t<best||t==best&&part<0){best=t;part=i;}}
            if(!(best<=maxDistance)){part=-1;return Single.PositiveInfinity;}return best;
        }
        public static float CapsuleEntry(Float3 o,Float3 u,R26BodyCapsule c)
        {
            double ax=c.A.X,ay=c.A.Y,az=c.A.Z,bx=c.B.X-ax,by=c.B.Y-ay,bz=c.B.Z-az,ox=o.X-ax,oy=o.Y-ay,oz=o.Z-az,r=c.Radius;
            double baba=bx*bx+by*by+bz*bz,baoa=bx*ox+by*oy+bz*oz,along=baba>0?Math.Max(0,Math.Min(1,baoa/baba)):0;
            double px=ox-bx*along,py=oy-by*along,pz=oz-bz*along;if(px*px+py*py+pz*pz<=r*r)return 0;
            float best=Math.Min(HandsWeapons.R26RemoteAimVolumes.SphereEntry(o.X,o.Y,o.Z,u.X,u.Y,u.Z,c.A.X,c.A.Y,c.A.Z,c.Radius),HandsWeapons.R26RemoteAimVolumes.SphereEntry(o.X,o.Y,o.Z,u.X,u.Y,u.Z,c.B.X,c.B.Y,c.B.Z,c.Radius));
            if(baba<1e-10)return best;
            double bard=bx*u.X+by*u.Y+bz*u.Z,rdoa=u.X*ox+u.Y*oy+u.Z*oz,oaoa=ox*ox+oy*oy+oz*oz;
            double a=baba-bard*bard,b=baba*rdoa-baoa*bard,k=baba*oaoa-baoa*baoa-r*r*baba,h=b*b-a*k;
            if(a>1e-10&&h>=0){double t=(-b-Math.Sqrt(h))/a,y=baoa+t*bard;if(t>=0&&y>0&&y<baba&&t<best)best=(float)t;}
            return best;
        }
        // R26AvatarJointMath.Arm in the torso frame with no carried bend/forearm (first-frame solve).
        static Float3 Arm(Float3 wrist,Float3 handForward,Float3 pole)
        {
            float distance=Length(wrist);var axis=distance>.0001f?Scale(wrist,1/distance):new Float3(0,-1,0);
            float length=Math.Max(.32f,distance*.501f);
            var bend=Project(pole,axis);var carried=Perpendicular(axis,pole);
            if(Dot(bend,bend)<.04f){float m=Length(bend);if(Dot(bend,carried)<0)bend=Scale(bend,-1);bend=Lerp(carried,m>0?Scale(bend,1/m):bend,Clamp(m/.2f,0,1));}
            bend=Perpendicular(axis,bend);
            var elbow=Add(Scale(axis,distance*.5f),Scale(bend,(float)Math.Sqrt(Math.Max(0,length*length-distance*distance*.25f))));
            var forearm=Normalize(Sub(wrist,elbow));
            if(Dot(handForward,handForward)>.000001f){
                var hand=Normalize(handForward);float cosine=(float)Math.Cos(65*Math.PI/180);
                if(Dot(hand,forearm)<cosine){
                    var turn=Project(forearm,hand);
                    if(Dot(turn,turn)<.04f){var carriedTurn=Perpendicular(hand,Scale(pole,-1));float m=Length(turn);if(Dot(turn,carriedTurn)<0)turn=Scale(turn,-1);turn=Lerp(carriedTurn,m>0?Scale(turn,1/m):turn,Clamp(m/.2f,0,1));}
                    forearm=Add(Scale(hand,cosine),Scale(Perpendicular(hand,turn),(float)Math.Sin(65*Math.PI/180)));
                }
            }
            return Sub(wrist,Scale(forearm,length));
        }
        static R26BodyCapsule Capsule(Float3 a,Float3 b,float r){return new R26BodyCapsule{A=a,B=b,Radius=r};}
        static float Clamp(float v,float lo,float hi){return v<lo?lo:v>hi?hi:v;}
        static Float3 Add(Float3 a,Float3 b){return new Float3(a.X+b.X,a.Y+b.Y,a.Z+b.Z);}
        static Float3 Sub(Float3 a,Float3 b){return new Float3(a.X-b.X,a.Y-b.Y,a.Z-b.Z);}
        static Float3 Scale(Float3 a,float s){return new Float3(a.X*s,a.Y*s,a.Z*s);}
        static float Dot(Float3 a,Float3 b){return a.X*b.X+a.Y*b.Y+a.Z*b.Z;}
        static float Length(Float3 a){return (float)Math.Sqrt(Dot(a,a));}
        static Float3 Normalize(Float3 a){float m=Length(a);return m>1e-6f?Scale(a,1/m):new Float3();}
        static Float3 Lerp(Float3 a,Float3 b,float t){return new Float3(a.X+(b.X-a.X)*t,a.Y+(b.Y-a.Y)*t,a.Z+(b.Z-a.Z)*t);}
        static Float3 ClampLength(Float3 a,float max){float m=Length(a);return m>max?Scale(a,max/m):a;}
        static Float3 Project(Float3 v,Float3 axis){return Sub(v,Scale(axis,Dot(v,axis)));}
        static Float3 Perpendicular(Float3 axis,Float3 preferred)
        {
            var p=Project(preferred,axis);
            if(Dot(p,p)<.000001f)p=Project(Math.Abs(axis.Y)<.9f?new Float3(0,1,0):new Float3(1,0,0),axis);
            return Normalize(p);
        }
        public static Float3 Rotate(R24LanRotation q,Float3 v)
        {
            float tx=2*(q.Y*v.Z-q.Z*v.Y),ty=2*(q.Z*v.X-q.X*v.Z),tz=2*(q.X*v.Y-q.Y*v.X);
            return new Float3(v.X+q.W*tx+q.Y*tz-q.Z*ty,v.Y+q.W*ty+q.Z*tx-q.X*tz,v.Z+q.W*tz+q.X*ty-q.Y*tx);
        }
        static R24LanRotation Mul(R24LanRotation a,R24LanRotation b)
        {
            return new R24LanRotation(a.W*b.X+a.X*b.W+a.Y*b.Z-a.Z*b.Y,a.W*b.Y+a.Y*b.W+a.Z*b.X-a.X*b.Z,a.W*b.Z+a.Z*b.W+a.X*b.Y-a.Y*b.X,a.W*b.W-a.X*b.X-a.Y*b.Y-a.Z*b.Z);
        }
        // Quaternion.RotateTowards: at most maxDegrees from a toward b along the shortest arc.
        static R24LanRotation RotateTowards(R24LanRotation a,R24LanRotation b,float maxDegrees)
        {
            double dot=(double)a.X*b.X+(double)a.Y*b.Y+(double)a.Z*b.Z+(double)a.W*b.W,abs=Math.Min(1,Math.Abs(dot));
            double angle=Math.Acos(abs)*2*180/Math.PI;if(angle<=maxDegrees||angle<1e-6)return Normalized(b);
            double t=maxDegrees/angle,sign=dot<0?-1:1,theta=Math.Acos(abs),sin=Math.Sin(theta);
            double wa=Math.Sin((1-t)*theta)/sin,wb=sign*Math.Sin(t*theta)/sin;
            return Normalized(new R24LanRotation((float)(wa*a.X+wb*b.X),(float)(wa*a.Y+wb*b.Y),(float)(wa*a.Z+wb*b.Z),(float)(wa*a.W+wb*b.W)));
        }
        static R24LanRotation Normalized(R24LanRotation q)
        {
            double n=Math.Sqrt((double)q.X*q.X+(double)q.Y*q.Y+(double)q.Z*q.Z+(double)q.W*q.W);
            return n>1e-9?new R24LanRotation((float)(q.X/n),(float)(q.Y/n),(float)(q.Z/n),(float)(q.W/n)):new R24LanRotation(0,0,0,1);
        }
    }
}
