using System;
using System.IO;
using Ashfall.Core;
namespace Ashfall.Integration.Playable.Traversal
{
    public static class R25TraversalVector
    {
        public static Float3 Add(Float3 a, Float3 b) { return new Float3(a.X+b.X,a.Y+b.Y,a.Z+b.Z); }
        public static Float3 Sub(Float3 a, Float3 b) { return new Float3(a.X-b.X,a.Y-b.Y,a.Z-b.Z); }
        public static Float3 Mul(Float3 a, float n) { return new Float3(a.X*n,a.Y*n,a.Z*n); }
        public static float Dot(Float3 a, Float3 b) { return a.X*b.X+a.Y*b.Y+a.Z*b.Z; }
        public static float Length(Float3 a) { return (float)Math.Sqrt(Dot(a,a)); }
        public static Float3 Limit(Float3 a,float cap) { float n=Length(a);return !a.IsFinite?new Float3():n>cap?Mul(a,cap/n):a; }
        public static Float3 Unit(Float3 a) { float n=Length(a);return n>.00001f?Mul(a,1/n):new Float3(); }
    }
    public static class R25TraversalGestures
    {
        // Head-yaw local space: reserve hips/torso and the backpack behind the shoulders.
        public static bool ReservedZone(Float3 hand)
        {
            return !hand.IsFinite || Math.Abs(hand.X)<.45f && hand.Y<-.25f && hand.Y>-1.25f && hand.Z<.25f && hand.Z>-.45f
                || Math.Abs(hand.X)<.6f && hand.Y<.2f && hand.Y>-.6f && hand.Z<-.12f && hand.Z>-.65f;
        }
    }
    public sealed class R25JetPack
    {
        // SPEED wave 3A: real 9.8 m/s^2 gravity, a 13 m/s stick-cruise floor that never clamps faster
        // momentum, and an afterburner hand-off to the airplane solver while gliding.
        public const float Gravity=9.8f,Thrust=26f,CruiseSpeed=13f,CruiseAccel=14f,ClimbCap=9f;
        // 0.1.0 jetpack nerf (playtest 2): the glide afterburner's thrust (28) and top-speed bonus (18 m/s) are
        // halved; fuel refills 4x slower (.5 -> .125 per second). Unpowered glide and jetpack cruise are unchanged.
        public const float GlideThrust=14f,GlideMaxSpeedBonus=9f;
        // 0.2.5 (author, 2026-12-20): recharge time -30% (8 s -> 5.6 s for a full tank) and firing time -15%
        // (a full tank burns 2.72 s instead of 3.2 s): shorter, more frequent bursts.
        const float FuelRefillRate=.125f/.7f,FullBurnSeconds=2.72f;
        public float Fuel=1;
        internal Float3? SteeredThrustInput;
        public float Power { get; private set; }
        // True when this step burned fuel as glide afterburner: velocity is returned unchanged and the
        // caller hands GlideThrust*Power to the flight solver along the head-pitch flight path.
        public bool GlideAfterburner { get; private set; }
        float airborne,rest,phase;
        public void Cancel() { Power=0;airborne=0;rest=0;GlideAfterburner=false; }
        public Float3 Step(float dt,bool allowed,bool supported,bool climbing,bool held,bool glide,Float3 velocity,Float3 direction,float glideSpeed)
        {
            Power=0;GlideAfterburner=false;
            if(float.IsNaN(dt)||dt<=0||dt>.1f||!velocity.IsFinite||!direction.IsFinite)return new Float3();
            phase+=dt;
            if(supported||climbing){airborne=0;rest+=dt;if(rest>.8f)Fuel=Math.Min(1,Fuel+FuelRefillRate*Math.Min(dt,rest-.8f));}
            else {rest=0;airborne+=dt;if(allowed&&!held)Fuel=Math.Min(1,Fuel+FuelRefillRate*dt);}
            if(!allowed||supported||climbing||!held||airborne<.12f||Fuel<=0)return velocity;
            Power=Fuel<.08f&&((int)(phase*20)%2)==0?.4f:1;
            float consumed=Math.Min(Fuel,dt/FullBurnSeconds);Power*=consumed/(dt/FullBurnSeconds);Fuel=Math.Max(0,Fuel-consumed);
            if(glide&&SteeredThrustInput is Float3 stick){direction=new Float3(direction.Z*stick.X+direction.X*stick.Z,0,-direction.X*stick.X+direction.Z*stick.Z);glide=false;}
            if(glide){GlideAfterburner=true;return velocity;}
            return Cruise(dt,Power,velocity,direction);
        }
        // Accelerate toward at least CruiseSpeed along the stick; faster momentum is kept and only
        // turned (at the same lateral authority), never braked. No stick leaves momentum untouched.
        internal static Float3 Cruise(float dt,float power,Float3 velocity,Float3 direction)
        {
            Float3 h=new Float3(velocity.X,0,velocity.Z),stick=R25TraversalVector.Limit(new Float3(direction.X,0,direction.Z),1);
            float input=R25TraversalVector.Length(stick),authority=CruiseAccel*dt*power;
            if(input>.01f)
            {
                Float3 u=R25TraversalVector.Unit(stick);
                float speed=R25TraversalVector.Length(h);
                if(speed>CruiseSpeed*input)
                {
                    // Fast: rotate the existing momentum toward the stick at the cruise authority, magnitude preserved.
                    Float3 turned=R25TraversalVector.Add(h,R25TraversalVector.Limit(R25TraversalVector.Sub(R25TraversalVector.Mul(u,speed),h),authority));
                    h=R25TraversalVector.Mul(R25TraversalVector.Unit(turned),speed);
                }
                else
                {
                    Float3 target=R25TraversalVector.Mul(u,CruiseSpeed*input);
                    h=R25TraversalVector.Add(h,R25TraversalVector.Limit(R25TraversalVector.Sub(target,h),authority));
                }
            }
            float pull=Gravity*Ashfall.Modules.Flight.R26FreefallTuning.Pull,vy=velocity.Y>ClimbCap?velocity.Y-pull*dt:Math.Min(ClimbCap,velocity.Y+(Thrust*power-pull)*dt);
            return new Float3(h.X,vy,h.Z);
        }
    }
    public sealed class R25WebRope
    {
        const float ReelSpeed=22,ReelTugSpeed=6;
        public const float MaxReelSpeed=ReelSpeed+ReelTugSpeed;
        public bool Attached { get; private set; }
        public Float3 Anchor { get; private set; }
        public float Length { get; private set; }
        public float FlightRemaining { get; private set; }
        public bool Zipped { get; private set; }
        float life,blocked,cooldown,zipCooldown;
        public bool Fire(Float3 wrist,Float3 anchor)
        {
            float d=R25TraversalVector.Length(R25TraversalVector.Sub(anchor,wrist));
            if(Attached||cooldown>0||!wrist.IsFinite||!anchor.IsFinite||d<2.5f||d>45)return false;
            Anchor=anchor;Length=Math.Max(2,d);FlightRemaining=d/120;life=blocked=0;Attached=true;return true;
        }
        public void Detach() { if(Attached)cooldown=.35f;Attached=false;FlightRemaining=0; }
        public void Tick(float dt,bool held,bool anchorAlive,bool obstructed)
        {
            Zipped=false;if(float.IsNaN(dt)||dt<=0||dt>.1f){Detach();return;}
            cooldown=Math.Max(0,cooldown-dt);zipCooldown=Math.Max(0,zipCooldown-dt);
            if(!Attached)return;life+=dt;FlightRemaining=Math.Max(0,FlightRemaining-dt);blocked=obstructed?blocked+dt:0;
            if(!held||!anchorAlive||life>=12||blocked>.3f)Detach();
        }
        public Float3 Reel(Float3 head,float trigger,float tug,float dt)
        {
            if(!Attached||FlightRemaining>0||!head.IsFinite||float.IsNaN(trigger)||float.IsInfinity(trigger)||float.IsNaN(tug)||float.IsInfinity(tug)||float.IsNaN(dt)||dt<=0||dt>.1f)return new Float3();
            float speed=ReelSpeed*Math.Max(0,Math.Min(1,trigger));
            if(Zip(tug))speed+=ReelTugSpeed;
            // The reel owns displacement. Previous motion and gravity never bend its path.
            return R25TraversalVector.Limit(R25TraversalVector.Sub(Anchor,head),speed*dt);
        }
        public static float ReachFraction(Float3 hand,Float3 anchor,Float3 outward,Float3 motion,float reach)
        {
            float gap=R25TraversalVector.Dot(R25TraversalVector.Sub(hand,anchor),outward);
            float advance=-R25TraversalVector.Dot(motion,outward);
            if(gap<=reach)return 0;
            return advance>0?Math.Min(1,(gap-reach)/advance):1;
        }
        bool Zip(float tug)
        {
            if(tug<=2.2f||zipCooldown>0)return false;
            zipCooldown=.6f;Zipped=true;return true;
        }
        // Preserve the swing solver API for existing callers. The gun's held
        // trigger uses Reel, whose displacement has neither gravity nor slack.
        public Float3 Forces(Float3 p,Float3 velocity,float trigger,float tug,float dt)
        {
            if(!velocity.IsFinite||!p.IsFinite||float.IsNaN(trigger)||float.IsInfinity(trigger)||float.IsNaN(tug)||float.IsInfinity(tug)||float.IsNaN(dt)||dt<=0||dt>.1f)return new Float3();
            if(!Attached||FlightRemaining>0)return velocity;
            trigger=Math.Max(0,Math.Min(1,trigger));Length=Math.Max(2,Length-9*trigger*dt);
            Float3 delta=R25TraversalVector.Sub(Anchor,p);float distance=R25TraversalVector.Length(delta);Float3 n=R25TraversalVector.Unit(delta);
            if(distance>=Length-.05f)velocity=R25TraversalVector.Add(velocity,R25TraversalVector.Mul(n,22*trigger*dt));
            if(Zip(tug))velocity=R25TraversalVector.Add(velocity,R25TraversalVector.Mul(n,6));
            return R25TraversalVector.Limit(velocity,32);
        }
        public Float3 Constrain(Float3 p,ref Float3 velocity)
        {
            if(!p.IsFinite||!velocity.IsFinite){velocity=new Float3();return new Float3();}
            if(!Attached||FlightRemaining>0)return p;
            Float3 d=R25TraversalVector.Sub(p,Anchor);float distance=R25TraversalVector.Length(d);
            if(distance<=Length)return p;Float3 n=R25TraversalVector.Unit(d);float outward=R25TraversalVector.Dot(velocity,n);
            if(outward>0)velocity=R25TraversalVector.Sub(velocity,R25TraversalVector.Mul(n,outward));
            return R25TraversalVector.Add(Anchor,R25TraversalVector.Mul(n,Length));
        }
        // Corrections are never launch energy: only accepted physical displacement enters here.
        public static Float3 Accept(Float3 physical,float dt,float cap=32) { return dt>0&&dt<=.1f?R25TraversalVector.Limit(R25TraversalVector.Mul(physical,1/dt),cap):new Float3(); }
    }
    public sealed class R25WebState
    {
        public readonly bool LeftAttached,RightAttached;
        public readonly Float3 LeftAnchor,RightAnchor;
        public R25WebState(bool left,Float3 a,bool right,Float3 b){LeftAttached=left;LeftAnchor=a;RightAttached=right;RightAnchor=b;}
        public bool Valid {get{return LeftAnchor.IsFinite&&RightAnchor.IsFinite&&R25TraversalVector.Length(LeftAnchor)<=173205&&R25TraversalVector.Length(RightAnchor)<=173205;}}
        public bool Near(Float3 head){return Valid&&head.IsFinite&&(!LeftAttached||R25TraversalVector.Length(R25TraversalVector.Sub(LeftAnchor,head))<=60)&&(!RightAttached||R25TraversalVector.Length(R25TraversalVector.Sub(RightAnchor,head))<=60);}
        public byte[] Encode(){using(var s=new MemoryStream())using(var w=new BinaryWriter(s)){w.Write((byte)((LeftAttached?1:0)|(RightAttached?2:0)));w.Write(LeftAnchor.X);w.Write(LeftAnchor.Y);w.Write(LeftAnchor.Z);w.Write(RightAnchor.X);w.Write(RightAnchor.Y);w.Write(RightAnchor.Z);return s.ToArray();}}
        public static bool Decode(byte[] bytes,out R25WebState state){state=null;if(bytes==null||bytes.Length!=25||bytes[0]>3)return false;using(var s=new MemoryStream(bytes))using(var r=new BinaryReader(s)){int bits=r.ReadByte();var a=new Float3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());var b=new Float3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());var v=new R25WebState((bits&1)!=0,a,(bits&2)!=0,b);if(!v.Valid)return false;state=v;return true;}}
        public bool Same(R25WebState b){if(b==null)return false;byte[] x=Encode(),y=b.Encode();for(int i=0;i<x.Length;i++)if(x[i]!=y[i])return false;return true;}
    }
}
