using System;using Ashfall.Core;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    public enum R33StageEvent { None, Bounce, Stick, Hit }
    /// <summary>
    /// 0.4.0: what SHIRT CANNON and RECORD SLINGER throw. Pure and the same everywhere: the host of a room (R33LanLobby.Throws), the player alone
    /// (R33HandsWeapons.Throws) and the bots alone (R33BotStage) step this at 50 Hz; whoever steps it says what is in the way (R27Gl40Sweep).
    /// A shirt flies in an arc and ends at the first thing it meets. A record flies straight, comes off two walls (each one makes it hit harder)
    /// and stays in the third; a blade sends it back to whoever threw it.
    /// </summary>
    public sealed class R33StageRound
    {
        public const string Shirt="shirtgun",Record="records";
        public const float ShirtSpeed=26,RecordSpeed=38,Gravity=9.8f,Step=.02f,Thin=.03f,ShirtGirth=.16f,RecordGirth=.14f,ShirtAge=4,RecordAge=3.2f;
        /// <summary>Two ricochets; each keeps nearly all of the speed and adds this share of the damage.</summary>
        public const int Ricochets=2;public const float Keep=.96f,Bonus=.2f;
        /// <summary>Over your eyes for this long and never longer; a swipe takes it off sooner.</summary>
        public const float WearSeconds=1.5f,Push=8.5f,Lift=3f;
        /// <summary>After one shirt the next one only pushes for this long, so nobody is kept in the dark.</summary>
        public const float Rest=2.5f;
        /// <summary>A blade this near to the record, moving at least this fast, sends it back this much faster.</summary>
        public const float BatReach=.26f,BatSpeed=1.4f,BatGain=1.25f;
        public static bool Is(string kind){return kind==Shirt||kind==Record;}
        public static float Speed(string kind){return kind==Shirt?ShirtSpeed:RecordSpeed;}
        public static float Girth(string kind){return kind==Shirt?ShirtGirth:RecordGirth;}
        public readonly string Id,Kind;public Float3 Position,Velocity;public float Age;public int Bounces,Batted;public bool Ended;
        public R33StageRound(string id,string kind,Float3 origin,Float3 way){Id=id??"";Kind=kind;Position=origin;Velocity=Scale(Unit(way),Speed(kind));}
        /// <summary>What it does to somebody now, from the power it was thrown with.</summary>
        public float Damage(float power){return Kind==Record?power*(1+Bonus*Math.Min(Ricochets,Bounces)):power;}
        /// <summary>The way the one who is hit goes.</summary>
        public Float3 Shove{get{var flat=Unit(new Float3(Velocity.X,0,Velocity.Z));return new Float3(flat.X*Push,Lift,flat.Z*Push);}}
        /// <summary>One step of at most Step seconds. Hit: Position is where it touched somebody. Stick: it stays where it is, Velocity still says how it came.</summary>
        public R33StageEvent Advance(float dt,R27Gl40Sweep sweep)
        {
            if(Ended||sweep==null||!(dt>0))return R33StageEvent.None;dt=Math.Min(dt,Step);Age+=dt;
            var velocity=Kind==Shirt?new Float3(Velocity.X,Velocity.Y-Gravity*dt,Velocity.Z):Velocity;var next=Add(Position,Scale(velocity,dt));
            float distance;Float3 normal;var contact=sweep(Position,next,out distance,out normal);
            if(contact==R27Gl40Contact.None){Position=next;Velocity=velocity;if(Age<(Kind==Shirt?ShirtAge:RecordAge))return R33StageEvent.None;Ended=true;return R33StageEvent.Stick;}
            var way=Unit(velocity);float length=Length(Scale(velocity,dt));distance=Single.IsNaN(distance)?0:Math.Max(0,Math.Min(length,distance));Position=Add(Position,Scale(way,distance));Velocity=velocity;
            if(contact==R27Gl40Contact.Body){Ended=true;return R33StageEvent.Hit;}
            if(Kind==Shirt||Bounces>=Ricochets){Ended=true;return R33StageEvent.Stick;}
            if(!normal.IsFinite||Length(normal)<.5f)normal=Scale(way,-1);normal=Unit(normal);if(Dot(normal,way)>0)normal=Scale(normal,-1);
            Velocity=Scale(Add(velocity,Scale(normal,-2*Dot(velocity,normal))),Keep);Position=Add(Position,Scale(normal,Thin+.01f));Bounces++;return R33StageEvent.Bounce;
        }
        /// <summary>A blade sends it back: straight at that point, faster, with both ricochets to spend again.</summary>
        public void Return(Float3 at){var way=Add(at,Scale(Position,-1));if(Length(way)<.05f)way=Scale(Velocity,-1);Velocity=Scale(Unit(way),RecordSpeed*(float)Math.Pow(BatGain,Math.Min(4,Batted+1)));Batted++;Bounces=0;Age=0;}
        /// <summary>Distance between two pieces of line: a blade and the way of a record during one step.</summary>
        public static float Apart(Float3 a,Float3 b,Float3 c,Float3 d)
        {
            var u=Sub(b,a);var v=Sub(d,c);var w=Sub(a,c);float A=Dot(u,u),B=Dot(u,v),C=Dot(v,v),D=Dot(u,w),E=Dot(v,w),z=A*C-B*B,s=z<1e-8f?0:Clamp((B*E-C*D)/z),t=C<1e-8f?0:Clamp((B*s+E)/C);s=A<1e-8f?0:Clamp((B*t-D)/A);
            return Length(Sub(Add(a,Scale(u,s)),Add(c,Scale(v,t))));
        }
        /// <summary>Which way to throw a shirt so that it comes down there; at 45 degrees when that is too far.</summary>
        public static Float3 Lob(Float3 from,Float3 at)
        {
            var d=Sub(at,from);float up=d.Y,far=(float)Math.Sqrt(d.X*d.X+d.Z*d.Z);if(far<.5f)return Unit(d);float v2=ShirtSpeed*ShirtSpeed,root=v2*v2-Gravity*(Gravity*far*far+2*up*v2),tan=root>0?(v2-(float)Math.Sqrt(root))/(Gravity*far):1;return Unit(new Float3(d.X/far,tan,d.Z/far));
        }
        static float Clamp(float x){return x<0?0:x>1?1:x;}
        static Float3 Add(Float3 a,Float3 b){return new Float3(a.X+b.X,a.Y+b.Y,a.Z+b.Z);}static Float3 Sub(Float3 a,Float3 b){return new Float3(a.X-b.X,a.Y-b.Y,a.Z-b.Z);}static Float3 Scale(Float3 a,float s){return new Float3(a.X*s,a.Y*s,a.Z*s);}
        static float Dot(Float3 a,Float3 b){return a.X*b.X+a.Y*b.Y+a.Z*b.Z;}static float Length(Float3 a){return (float)Math.Sqrt(Dot(a,a));}static Float3 Unit(Float3 a){float n=Length(a);return n>1e-6f?Scale(a,1/n):new Float3(0,0,1);}
    }
}
