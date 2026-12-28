#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Integration.Playable.Networking;
using UnityEngine;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    public sealed partial class R23HandsWeapons
    {
        struct LocalBullet
        {
            public Vector3 Origin,Direction;public R24LanBallisticProfile Gun;
            public long Volley;public double StartTime;public float Distance;public System.Action<Collider,float> Mounted;public int Stars,Slot;public long Visual;
        }
        struct Streak
        {
            public LineRenderer Line;public Vector3 Origin,Direction,EmissionPoint,LaunchRoot;public Transform MuzzleAnchor;public bool LocalRoot,AtMuzzle;public double Start;
            public R24LanBallisticProfile Gun;public string Actor;public long Id,Visual;public int Pellet;public bool Whiz;public float Prev;
            public R26TracerStyle Style;public bool Contact;public R26TracerPath Path;public float VisibleTip;public R26TracerSweep Sweep;public double EndTime;public int LaunchFrame,EndFrame;public bool FlashOnly,Finished;public Vector3 EndPoint;public float EndDistance;
        }
        readonly List<LocalBullet> localBullets=new List<LocalBullet>(64);
        void NameSegment(in LocalBullet b){LocalSegmentDamage=b.Gun.Damage(b.Stars,false,b.Distance);LocalSegmentId=b.Visual;}
        Material arcBoltMaterial;
        R26TracerPalette firearmTracers;

        void InitializeFlightTracers()
        {
            firearmTracers=new R26TracerPalette();
            arcBoltMaterial=R26CombatFxTracer.CreateArcMaterial(RemoteTracerMaterial);
            targetMaterials.Add(arcBoltMaterial);
            for(int i=0;i<streaks.Length;i++)streaks[i].Line=R26TracerPalette.CreateLine(transform,"Pooled firearm streak");
        }
        const int StreakCapacity=96;
        readonly Streak[] streaks=new Streak[StreakCapacity];int streakCursor;long visualGeneration;
        internal World.R26RangeLane BulletLane;
        long localVolley,lastShotgunVolley;
        readonly HashSet<string> shotgunTargets=new HashSet<string>();
        struct DamageGroup{public LocalBullet Bullet;public Collider Surface;public R23PracticeTarget Target;public bool Head;public float Damage;public Vector3 Point,Normal;}
        readonly List<DamageGroup> localDamage=new List<DamageGroup>(8);
        internal System.Action<long,int,int,LineRenderer> ObserveLocalStreak;
        internal long PredictedVolleyId;internal string PredictedActor;
        internal System.Func<float> ReadHeadshotMultiplier;internal System.Func<Collider,bool> WorldBulletHeadshot,WorldBulletActor;
        float HeadshotMultiplier{get{if(ReadHeadshotMultiplier==null)return 1;float m=ReadHeadshotMultiplier();return float.IsNaN(m)||float.IsInfinity(m)||m<0?1:m;}}
        internal int ShowFlight(Vector3 origin,Vector3 direction,R24LanBallisticProfile gun,double delay,string actor,long id,int pellet,bool hostile=false,Vector3? emissionPoint=null,bool? enemy=null)
        {
            int slot=streakCursor;for(int i=0;i<streaks.Length;i++){if(streaks[i].Line==null||!streaks[i].Line.enabled){slot=i;break;}}
            streakCursor=(slot+1)%streaks.Length;var s=streaks[slot];
            if(awpView!=null&&awpView.Scope!=null)awpView.Scope.ReleaseTracer(s.Line);
            s.Style=R26TracerSettings.Style;s.Contact=false;
            firearmTracers.Begin(s.Line,s.Style,gun.Id=="wand"?arcBoltMaterial:null,enemy??hostile,gun.Id);
            s.LocalRoot=s.AtMuzzle=false;s.MuzzleAnchor=null;s.Sweep=default;s.FlashOnly=s.Finished=false;s.EndDistance=gun.Range;s.EndPoint=origin+direction*s.EndDistance;
            s.Origin=origin;s.EmissionPoint=emissionPoint??origin;s.Direction=direction;s.Gun=gun;s.Actor=actor;s.Id=id;s.Pellet=pellet;s.Whiz=hostile;s.Prev=0;
            s.Path=new R26TracerPath(s.EmissionPoint);
            s.Start=Time.unscaledTimeAsDouble+delay;s.Visual=++visualGeneration;s.Line.enabled=true;
            streaks[slot]=s;
            float launched=Mathf.Min(s.EndDistance,gun.Travel(Time.unscaledTimeAsDouble-s.Start));
            streaks[slot].Prev=launched;DrawStreak(slot,launched);
            return slot;
        }
        // AUDIO20 BULLET-WHIZ: hostile (remote player or bot) flights only; never the local shooter's own streaks.
        AudioTraversal.R26BulletWhiz bulletWhiz;
        internal AudioTraversal.R26BulletWhiz BulletWhiz{get{if(bulletWhiz==null){var node=new GameObject("Bullet whiz");node.transform.SetParent(transform,false);bulletWhiz=node.AddComponent<AudioTraversal.R26BulletWhiz>();}return bulletWhiz;}}
        internal bool WhizSegment(Vector3 origin,Vector3 direction,float d0,float d1,float speed,long key,bool world,string who=null)
        {
            if(head==null)return false;var w=BulletWhiz;w.SetSfxVolume(sfxVolume);w.Ear=head.transform;
            return w.Segment(origin,direction,d0,d1,speed,key,head.transform.position,world,(1<<0)|(1<<8),who);
        }
        // Buffer network presentation by enough time to receive the contact before the tip arrives.
        // The muzzle flash stays immediate and the streak still covers speed * elapsed once moving.
        internal static float NetworkStreakBuffer{get{return Mathf.Clamp(Time.unscaledDeltaTime*2,.018f,.05f);}}
        void DrawStreak(int slot,float distance)
        {
            ref var s=ref streaks[slot];
            bool arc=s.Gun.Id=="wand";
            float tail=arc?Mathf.Max(0,distance-.9f):R26TracerPalette.Tail(s.Style,ref s.Sweep,distance,s.Gun.Speed,s.Gun.Id=="awp");
            s.AtMuzzle=tail<9f && distance>0;
            s.VisibleTip=distance;
            if(s.LocalRoot && distance>0)
            {
                if(s.MuzzleAnchor!=null && s.MuzzleAnchor.gameObject.activeInHierarchy)
                {
                    Vector3 live=s.MuzzleAnchor.position;
                    s.Path.EmitLive(live,Time.frameCount);
                    // 1.0.4: the true world path. Bending the near end toward the moving barrel drew
                    // a different line every frame while strafing.
                    s.Path.Draw(s.Line,s.EndPoint,s.EndDistance,tail,distance);
                }
                else
                {
                    s.Path.Emit(s.EmissionPoint,player.position-s.LaunchRoot,Time.frameCount);
                    s.Path.Draw(s.Line,s.EndPoint,s.EndDistance,tail,distance);
                }
            }
            else
            {
                s.Path.Draw(s.Line,s.EndPoint,s.EndDistance,tail,distance);
            }
            s.Line.forceRenderingOff=distance<=0;
            if(arc)R26CombatFxTracer.PresentArc(s.Line);
            else firearmTracers.Draw(s.Line,s.Style,TracerViewerPosition,-1f,s.Gun.Id=="awp");
        }
        readonly List<int> muzzleStreaks=new List<int>(StreakCapacity);
        Transform ResolveLocalMuzzleAnchor(int side)
        {
            // 1.0.5: dual guns keep each tracer on the gun that fired it (the shared muzzle follows only one gun).
            if(side>=2&&side<=3){if(side-2!=primaryHand&&secondaryMuzzle!=null)return secondaryMuzzle;}
            else if(IsDual&&DualReady){var dual=ActiveDualView.View.MuzzleAnchor(side);if(dual!=null)return dual;}
            if(IsM60&&M60Ready&&m60View!=null&&m60View.Flash!=null)return m60View.Flash;
            if(selectedWeapon==6&&m1014View!=null&&m1014View.Muzzle!=null)return m1014View.Muzzle;
            return muzzle;
        }
        void BindLocalEmitter(int slot,int side=0)
        {
            if(player==null)return;
            streaks[slot].LocalRoot=true;streaks[slot].LaunchRoot=player.position;
            streaks[slot].MuzzleAnchor=ResolveLocalMuzzleAnchor(side);
            if(!muzzleStreaks.Contains(slot))muzzleStreaks.Add(slot);
        }
        void RefreshMuzzleStreaks()
        {
            for(int i=muzzleStreaks.Count-1;i>=0;i--){
                ref var shot=ref streaks[muzzleStreaks[i]];
                if(!shot.LocalRoot||!shot.Line.enabled||shot.Finished||(!shot.AtMuzzle && shot.Prev>0))muzzleStreaks.RemoveAt(i);
                else if(shot.AtMuzzle)DrawStreak(muzzleStreaks[i],shot.VisibleTip);
            }
        }
        void LimitStreak(int slot,Vector3 point,bool contact=true)
        {
            ref var s=ref streaks[slot];
            if(awpView!=null&&awpView.Scope!=null)awpView.Scope.MarkTracerContact(s.Line,point);
            s.Contact=contact;s.EndPoint=point;s.EndDistance=Mathf.Clamp(Vector3.Dot(point-s.Origin,s.Direction),0,s.Gun.Range);
            if(s.Prev>=s.EndDistance)FinishStreak(slot);
        }
        void FinishStreak(int slot)
        {
            ref var s=ref streaks[slot];
            if(!s.Finished){s.Finished=true;s.EndFrame=Time.frameCount;s.EndTime=Time.unscaledTimeAsDouble;}
            DrawStreak(slot,s.EndDistance);
        }
        internal double StreakArrival(string actor,long id,int pellet,Vector3 point)
        {
            for(int i=0;i<streaks.Length;i++){
                var s=streaks[i];if(s.Line!=null&&s.Line.enabled&&s.Actor==actor&&s.Id==id&&s.Pellet==pellet)return s.Start+Mathf.Clamp(Vector3.Dot(point-s.Origin,s.Direction),0,s.EndDistance)/s.Gun.Speed;
            }
            return Time.unscaledTimeAsDouble;
        }
        internal void PlayActorBulletHit(Vector3 point,Vector3 normal,bool health,Transform owner,Transform attachment,Vector3 woundPoint,Vector3 woundNormal)
        {
            if(impactMarks!=null)impactMarks.PlayActorImpact(point,normal,health,owner,attachment,woundPoint,woundNormal);
        }
        internal void ClearActorWounds(Transform owner){if(impactMarks!=null)impactMarks.ClearActorWounds(owner);}
        internal event System.Action<Vector3,Vector3,Vector3> LocalBulletSegment;
        // The bullet LocalBulletSegment is speaking about: what it would do at this range, and which one it is (races even out hits).
        internal float LocalSegmentDamage=-1;internal long LocalSegmentId;
        internal bool ActorBulletContact;internal long ActorBulletVolley;internal long LocalVolley{get{return localVolley;}}
        internal Vector3 ActorBulletOrigin,ActorBulletPoint,ActorBulletNormal;
        void ClearFlights()
        {
            localDamage.Clear();localBullets.Clear();foreach(var s in streaks)if(s.Line!=null)s.Line.enabled=false;
        }
        internal void StopFlight(R26BulletContact c)
        {
            for(int i=0;i<streaks.Length;i++){var s=streaks[i];if(s.Line!=null&&s.Actor==c.Actor&&s.Id==c.Id&&(s.Pellet==c.Pellet||c.Pellet==255))s.Line.enabled=false;}
        }
        internal void AcceptBulletContact(R26BulletContact c,Collider surface,bool own)
        {
            var point=From(c.Point);var normal=From(c.Normal);
            for(int i=0;i<streaks.Length;i++){
                var s=streaks[i];if(s.Line!=null&&s.Line.enabled&&s.Actor==c.Actor&&s.Id==c.Id&&s.Pellet==c.Pellet){LimitStreak(i,point);break;}
            }
            if(c.BodyContact)return;
            if((impactMarks==null||!impactMarks.PlaySurfaceImpact(point,normal,surface,c.MapSurface,c.MetalCover))&&gunFeedback!=null)gunFeedback.Impact(point,normal,Time.unscaledTime);
            if(surface!=null&&impactMarks!=null)impactMarks.AddHit(point,normal,surface,false);
            if(own&&c.MapSurface&&surface!=null&&SurfaceImpact!=null)SurfaceImpact(point,surface);
        }
        internal int ShowBotFlight(Vector3 origin,Vector3 direction,R24LanBallisticProfile gun,out long generation,bool enemy=true)
        {
            int slot=ShowFlight(origin,direction,gun,Mathf.Min(.025f,Time.unscaledDeltaTime),null,0,0,false,null,enemy);
            generation=streaks[slot].Visual;return slot;
        }
        internal void EndBotFlight(int slot,long generation,Vector3 point,bool contact)
        {
            if(contact){var incoming=AudioTraversal.R23TraversalAudio.Local;if(incoming!=null)incoming.PlayIncomingImpact(point,false);} // Wave 7 audio: bot fire landing near you
            if(streaks[slot].Visual!=generation||!streaks[slot].Line.enabled)return;
            LimitStreak(slot,point,contact);FinishStreak(slot);
        }
        // Warp Speed item 13: a bullet stopped by a sky road throws metal sparks off the deck (no decal: roads dissolve).
        internal void RoadImpact(Vector3 point,Vector3 normal,Vector3 direction)
        {
            if(Vector3.Dot(normal,direction)>0)normal=-normal;
            if((impactMarks==null||!impactMarks.PlaySurfaceImpact(point,normal,null,false,true))&&gunFeedback!=null)gunFeedback.Impact(point,normal,Time.unscaledTime);
        }
        internal void CancelBotFlight(int slot,long generation)
        {
            if(streaks[slot].Visual==generation)streaks[slot].Line.enabled=false;
        }
        internal void ShowMountedFlight(Vector3 origin,Vector3 direction,R24LanBallisticProfile gun,string actor,long id,System.Action<Collider,float> offline)
        {
            int slot=ShowFlight(origin,direction,gun,actor==null?0:PredictedStreakDelay,actor,id,0);
            if(offline!=null)localBullets.Add(new LocalBullet{Origin=origin,Direction=direction,Gun=gun,StartTime=Time.timeAsDouble,Stars=1,Slot=slot,Visual=streaks[slot].Visual,Mounted=offline});
        }
        readonly System.Random offlineSniperSpread=new System.Random();
        internal void ShowConfirmedSniper(R26RemoteVolley shot)
        {
            R24LanBallisticProfile gun;
            if(shot.Directions.Length!=1||!R24LanBallisticProfile.TryRead(shot.Profile,out gun))return;
            int slot=ShowFlight(From(shot.Origin),From(shot.Directions[0]),gun,NetworkStreakBuffer,shot.Actor,shot.Id,0);
            BindLocalEmitter(slot);latestLocalSlots[0]=slot;latestLocalGenerations[0]=streaks[slot].Visual;
            if(ObserveLocalStreak!=null)ObserveLocalStreak(shot.Id,0,0,streaks[slot].Line);
            if(shot.Profile=="awp"&&IsAwp)BindScopeStreak(slot);
        }
        void BindScopeStreak(int slot)
        {
            if(awpView!=null&&awpView.Scope!=null)awpView.Scope.BindTracer(streaks[slot].Line,streaks[slot].Origin);
        }
        internal float PredictedStreakDelay;
        static float LocalStreakLead{get{return Mathf.Clamp(Time.unscaledDeltaTime*.5f,0,.008f);}}
        bool LaunchBullets(Float3 origin,Float3[] rays,float flash,int side=0)
        {
            string action=BallisticActionId;
            R24LanBallisticProfile gun;if(!R24LanBallisticProfile.TryRead(commandWeapon==null?ActiveWeaponId:ResolveWeaponProfile(action),out gun))return false;
            bool sniper=R24LanLoadout.Family(ActiveWeaponId)=="sniper";
            if(sniper&&!SharedProjectileAuthority){
                var direction=To(From(rays[0]).normalized);
                var support=lastInput.Hand(1-primaryHand);
                bool held=haveInputSnapshot&&support.Tracked&&!support.Reserved&&support.GripHeld;
                if(!R26SniperPosture.Aimed(ActiveWeaponId,To(head.transform.position),To(head.transform.forward),To(PrimaryTransform.position),
                    To(SupportTransform.position),held,origin,direction))rays=new[]{R26SniperPosture.Scatter(direction,offlineSniperSpread)};
            }
            var a=From(origin);int firingHand=side>=2&&side<=3?side-2:primaryHand;
            if(WeaponWallObstructed(ClampedHandPosition(firingHand),a))return false;
            PublishBallistic(origin,rays,side);if((side<2||side-2==primaryHand)&&ActiveWeaponId!="xbow"&&ActiveWeaponId!="scorch"&&!R33StageRound.Is(ActiveWeaponId))muzzleFlashUntil=Time.unscaledTime+flash;// the crossbow has no flash (and so no smoke)
            if(ActiveWeaponId==R27Gl40Round.Kind)return LaunchGl40(a,From(rays[0]).normalized,action); // gl40: a lobbed round, not a ray (R27HandsWeapons.Gl40)
            if(R33StageRound.Is(ActiveWeaponId))return LaunchStage(a,From(rays[0]).normalized,action,gun); // a shirt or a record (R33HandsWeapons.Throws)
            // The host returns the resolved sniper ray on the existing launch lane.
            if(sniper&&SharedProjectileAuthority)return true;
            var delta=a-head.transform.position;RaycastHit hit;
            if(delta.sqrMagnitude>.000001f&&Nearest(head.transform.position,delta.normalized,delta.magnitude,out hit))return true;
            R23WeaponInstanceInfo instance;int stars=round.TryReadWeaponInstance(action,out instance)?instance.Stars:1;
            long volley=++localVolley;System.Array.Clear(latestLocalGenerations,0,8);
            if(gun.Pellets>1){lastShotgunVolley=volley;shotgunTargets.Clear();LastShotgunPelletCount=rays.Length;LastShotgunTargetGroups=0;}
            for(int i=0;i<rays.Length;i++){
                // 1.0.4: your own tracer leaves on the frame you fire (with a half-frame lead so the
                // first dash starts at the muzzle). It used to wait PredictedStreakDelay (18-50 ms plus
                // ping) for the host's contact, which put it ~6 degrees behind a swinging gun.
                var direction=From(rays[i]).normalized;int slot=ShowFlight(a,direction,gun,-LocalStreakLead,SharedProjectileAuthority?PredictedActor:null,PredictedVolleyId,i);
                if(SharedProjectileAuthority){RaycastHit predicted;if(FlightNearest(a,direction,gun.Range,out predicted))LimitStreak(slot,predicted.point,false);}
                BindLocalEmitter(slot,side);streaks[slot].LaunchFrame=Time.frameCount;streaks[slot].FlashOnly=SharedProjectileAuthority&&PredictedVolleyId==0;
                if(ActiveWeaponId=="scorch")streaks[slot].Line.enabled=false; // 0.2.1: the continuous beam is the visual, not a streak per tick
                if(ObserveLocalStreak!=null)ObserveLocalStreak(PredictedVolleyId,i,side,streaks[slot].Line);
                latestLocalSlots[i]=slot;latestLocalGenerations[i]=streaks[slot].Visual;
                if(i==0&&IsAwp)BindScopeStreak(slot);
                if(!SharedProjectileAuthority)localBullets.Add(new LocalBullet{Origin=a,Direction=direction,Volley=volley,StartTime=Time.timeAsDouble,Gun=gun,Stars=stars,Slot=slot,Visual=streaks[slot].Visual});
            }
            return true;
        }
        void AdvanceFlights()
        {
            AdvanceGl40Rounds();AdvanceStageFlights();
            double now=Time.unscaledTimeAsDouble;
            for(int i=0;i<streaks.Length;i++){var s=streaks[i];if(s.Line==null||!s.Line.enabled)continue;
                if(s.FlashOnly){if(Time.frameCount>s.LaunchFrame)s.Line.enabled=false;continue;}
                if(s.Finished)
                {
                    bool arc=s.Gun.Id=="wand",sniper=s.Gun.Id=="awp";
                    double hold=arc?0:R26TracerPalette.HoldSeconds(s.Style,sniper);
                    if(Time.frameCount>s.EndFrame&&now-s.EndTime>=hold)s.Line.enabled=false;
                    else if(!arc&&hold>0)// Warp Speed: Classic streaks also fade out over their hold.
                        firearmTracers.Draw(s.Line,s.Style,TracerViewerPosition,(float)(now-s.EndTime),sniper);
                    continue;
                }
                float distance=Mathf.Min(s.EndDistance,s.Gun.Travel(now-s.Start));
                if(s.Whiz&&distance>s.Prev&&WhizSegment(s.Origin,s.Direction,s.Prev,distance,s.Gun.Speed,s.Id*31+(s.Actor==null?0:s.Actor.GetHashCode()),true,s.Actor))Speed.SpeedHeat.NearMiss();
                streaks[i].Prev=distance;
                if(distance>=s.EndDistance)FinishStreak(i);else DrawStreak(i,distance);
            }
            for(int i=localBullets.Count-1;i>=0;i--){
                var b=localBullets[i];float end=b.Gun.Travel(Time.timeAsDouble-b.StartTime);if(end<=b.Distance)continue;
                RaycastHit hit;var start=b.Origin+b.Direction*b.Distance;bool contact=b.Mounted==null?FlightNearest(start,b.Direction,end-b.Distance,out hit):Physics.Raycast(start,b.Direction,out hit,end-b.Distance,(1<<0)|(1<<8),QueryTriggerInteraction.Ignore);
                float travel=contact?hit.distance:end-b.Distance+1;Collider collider=hit.collider;
                Vector3 point=hit.point,normal=hit.normal;
                if(b.Mounted==null&&BulletLane!=null&&BulletLane.Active){
                    var result=new R26BulletSurface{Distance=travel};
                    BulletLane.SweepMovers(start,b.Direction,end-b.Distance,b.StartTime+b.Distance/b.Gun.Speed,b.StartTime+end/b.Gun.Speed,ref result);
                    if(result.RangeTarget!=0){travel=result.Distance;point=start+b.Direction*travel;normal=From(result.Normal);collider=BulletLane.ContactCollider(result.RangeTarget);contact=true;}
                }
                // Warp Speed item 13: a sky road before the contact stops the bullet (sparks; no damage, no decal).
                if(Ashfall.Integration.Playable.Speed.SkyRoads.SpeedSkyRoads.RaycastRoads(start,b.Direction,Mathf.Min(travel,end-b.Distance),out float roadAt,out Vector3 roadNormal)){
                    point=start+b.Direction*roadAt;NameSegment(b);LocalBulletSegment?.Invoke(b.Origin,start,point);LocalSegmentDamage=-1;RoadImpact(point,roadNormal,b.Direction);if(b.Mounted==null)Ashfall.Integration.Playable.Speed.AllNighter.RiffMods.BulletLanded?.Invoke(b.Volley,point,true);
                    if(streaks[b.Slot].Visual==b.Visual){LimitStreak(b.Slot,point);FinishStreak(b.Slot);}
                    localBullets[i]=localBullets[localBullets.Count-1];localBullets.RemoveAt(localBullets.Count-1);continue;
                }
                NameSegment(b);LocalBulletSegment?.Invoke(b.Origin,start,contact?point:b.Origin+b.Direction*end);LocalSegmentDamage=-1;
                if(contact){
                    if(Vector3.Dot(normal,b.Direction)>0)normal=-normal;
                    R23PracticeTarget target=null;foreach(var t in targets)if(t.Owns(collider)){target=t;break;}
                    if(target==null&&(WorldBulletActor==null||!WorldBulletActor(collider))){
                        if((impactMarks==null||!impactMarks.PlaySurfaceImpact(point,normal,collider,false))&&gunFeedback!=null)gunFeedback.Impact(point,normal,Time.unscaledTime);
                        if(impactMarks!=null)impactMarks.AddHit(point,normal,collider,b.Gun.Pellets>1);
                        if(SurfaceImpact!=null)SurfaceImpact(point,collider);
                    }
                    if(streaks[b.Slot].Visual==b.Visual){LimitStreak(b.Slot,point);FinishStreak(b.Slot);}
                    float distance=b.Distance+travel;
                    if(b.Mounted==null)Ashfall.Integration.Playable.Speed.AllNighter.RiffMods.BulletLanded?.Invoke(b.Volley,point,false);
                    if(b.Mounted!=null)b.Mounted(collider,b.Gun.Damage(b.Stars,false,distance));
                    else AccumulateContact(b,collider,target,distance,point,normal);
                }
                if(contact||end>=b.Gun.Range){
                    localBullets[i]=localBullets[localBullets.Count-1];localBullets.RemoveAt(localBullets.Count-1);
                }else{b.Distance=end;localBullets[i]=b;}
            }
            ApplyGroups();
        }
        void AccumulateContact(LocalBullet b,Collider collider,R23PracticeTarget target,float distance,Vector3 point,Vector3 normal)
        {
            bool headshot=target!=null?collider==target.Head:WorldBulletHeadshot!=null&&WorldBulletHeadshot(collider);
            int index=0;
            while(index<localDamage.Count&&(localDamage[index].Bullet.Volley!=b.Volley||localDamage[index].Target!=target||target==null&&localDamage[index].Surface!=collider))index++;
            var g=index<localDamage.Count?localDamage[index]:new DamageGroup{Bullet=b,Target=target,Surface=collider,Point=point,Normal=normal};
            g.Head|=headshot;g.Damage+=headshot?b.Gun.Damage(b.Stars,true,distance)*HeadshotMultiplier:b.Gun.Damage(b.Stars,false,distance);
            if(index<localDamage.Count)localDamage[index]=g;else localDamage.Add(g);
        }
        void ApplyGroups()
        {
            foreach(var g in localDamage){
                if(g.Surface!=null&&WorldHit!=null){ActorBulletContact=true;ActorBulletVolley=g.Bullet.Volley;ActorBulletOrigin=g.Bullet.Origin;ActorBulletPoint=g.Point;ActorBulletNormal=g.Normal;try{WorldHit(g.Surface,g.Damage);}finally{ActorBulletContact=false;}}
                var t=g.Target;if(t==null)continue;var before=round.ReadTarget(t.TargetId);
                if(!round.ApplyTargetDamage(t.TargetId,g.Damage,g.Head))continue;
                t.Refresh(round);var after=round.ReadTarget(t.TargetId);if(audioCues!=null)audioCues.Play(g.Bullet.Gun.Id,"hit",false);
                bool visible=t.TryBulletWoundPoint(g.Surface,g.Point,g.Bullet.Direction,out Vector3 wound);
                var attachment=visible&&after.Life==Ashfall.Modules.HealthStates.LifeState.Alive?g.Surface.transform:null;
                PlayActorBulletHit(g.Point,g.Normal,before.Health>after.Health,t.transform,attachment,wound,g.Normal);
                if(TargetDamaged!=null)TargetDamaged(t.TargetId,g.Head,before.Shield-after.Shield,before.Health-after.Health);
                if(g.Bullet.Volley==lastShotgunVolley&&shotgunTargets.Add(t.TargetId))LastShotgunTargetGroups++;
            }
            localDamage.Clear();
        }
        readonly RaycastHit[] bulletHits=new RaycastHit[32];
        bool FlightNearest(Vector3 origin,Vector3 direction,float length,out RaycastHit nearest)
        {
            int mask=Physics.DefaultRaycastLayers&Ashfall.Integration.Playable.Bots.R24RagdollRules.GameplayQueryMask;
            bool previousBackfaces=Physics.queriesHitBackfaces;
            int count;RaycastHit[] hits;
            try
            {
                Physics.queriesHitBackfaces=true;
                count=Physics.RaycastNonAlloc(origin,direction,bulletHits,length,mask,QueryTriggerInteraction.Ignore);
                hits=bulletHits;if(count==hits.Length){hits=Physics.RaycastAll(origin,direction,length,mask,QueryTriggerInteraction.Ignore);count=hits.Length;}
            }
            finally{Physics.queriesHitBackfaces=previousBackfaces;}
            nearest=new RaycastHit();float best=float.PositiveInfinity;
            for(int i=0;i<count;i++){var h=hits[i];if(h.distance<best&&(BulletLane==null||!BulletLane.MovingCollider(h.collider))&&!Excluded(h.collider)&&!R23ImpactMarkSurface.ExcludesBallistic(h.collider)){best=h.distance;nearest=h;}}
            return best<float.PositiveInfinity;
        }
    }
}
#endif
