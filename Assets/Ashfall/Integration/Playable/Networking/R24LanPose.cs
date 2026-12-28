using System;using System.IO;using System.Text;using Ashfall.Core;using Ashfall.Modules.Networking;
namespace Ashfall.Integration.Playable.Networking
{
    // Optional render-pose trailer. Defaults omit the trailer entirely.
    public struct R26ActorAudio
    {
        public byte Jet, Reel; // thrust 0..15 + low fuel bit; left/right reel strength in nibbles.
        public uint Older, Newer;
        public static readonly string[] Reload={"mag_eject","pouch","mag_insert","bolt","open","close","dry"};
        public static readonly string[] Grapple={"shoot","attach","zip-loop","release"};
        public const int FirstGrapple=8;
        internal static uint Cue(ushort sequence,int action,int catalog,int hand,int variant)
        {
            return ((uint)sequence<<16)|(uint)(action|(catalog<<8)|(hand<<14)|((variant&1)<<15));
        }
        internal static bool Fresh(ushort serial,ushort prior){int distance=(serial-prior)&65535;return distance!=0&&distance<32768;}
        internal static bool Consume(uint cue,ref bool have,ref ushort last)
        {
            if(cue==0)return false;ushort serial=(ushort)(cue>>16);
            if(have&&!Fresh(serial,last))return false;
            have=true;last=serial;return true;
        }
        internal static int Action(uint cue){return (int)(cue&255);}
        internal static int Catalog(uint cue){return (int)(cue>>8)&63;}
        internal static int Hand(uint cue){return (int)(cue>>14)&1;}
        internal static int Variant(uint cue){return (int)(cue>>15)&1;}
        static bool ValidCue(uint cue)
        {
            int action=Action(cue);
            return cue==0||action>=1&&action<=Reload.Length&&Catalog(cue)<=32||
                action>=FirstGrapple&&action<FirstGrapple+Grapple.Length&&Catalog(cue)==0;
        }
        internal bool Valid{get{return Jet<=31&&ValidCue(Older)&&ValidCue(Newer)&&(Older==0||Newer!=0&&Fresh((ushort)(Newer>>16),(ushort)(Older>>16)));}}
        internal void Write(BinaryWriter w)
        {
            if(Jet==0&&Reel==0&&Newer==0)return;
            w.Write(Jet);w.Write(Reel);
            if(Older!=0)w.Write(Older);
            if(Newer!=0)w.Write(Newer);
        }
        internal static bool Read(BinaryReader r,out R26ActorAudio value)
        {
            value=default(R26ActorAudio);long remaining=r.BaseStream.Length-r.BaseStream.Position;
            if(remaining==0)return true;
            if(remaining!=2&&remaining!=6&&remaining!=10)return false;
            value.Jet=r.ReadByte();value.Reel=r.ReadByte();
            if(remaining==10)value.Older=r.ReadUInt32();
            if(remaining>=6)value.Newer=r.ReadUInt32();
            return value.Valid;
        }
    }
    public struct R24LanRotation
    {
        public readonly float X,Y,Z,W;
        public R24LanRotation(float x,float y,float z,float w){X=x;Y=y;Z=z;W=w;}
        public bool Unit{get{float n=X*X+Y*Y+Z*Z+W*W;return !Single.IsNaN(n)&&!Single.IsInfinity(n)&&Math.Abs(n-1)<.001f;}}
    }
    public struct R24LanTransform
    {
        public readonly Float3 Position;public readonly R24LanRotation Rotation;
        public R24LanTransform(Float3 position,R24LanRotation rotation){Position=position;Rotation=rotation;}
        public bool Valid{get{return Position.IsFinite&&Math.Abs(Position.X)<=100000&&Math.Abs(Position.Y)<=100000&&Math.Abs(Position.Z)<=100000&&Rotation.Unit;}}
    }
    // Render presence only. These packets never move the local rig, add damage
    // colliders, mark a member Loaded, or authorize any gameplay operation.
    public sealed class R24LanPose
    {
        public const int FirstPackStyle=139,StyleCount=601;
        // Render-only optional traffic attachment. The raw combat root remains world-space.
        internal byte CarId;internal short CarX,CarZ;
        public readonly R26ActorAudio Audio;
        public readonly string Scene;public readonly int Style;public readonly byte Flags;
        public readonly R24LanTransform Root,Head,Left,Right;public readonly Float3 Velocity;public readonly float LeftGrip,RightGrip;
        public bool Diving{get{return (Flags&128)!=0;}}public bool Riding{get{return (Flags&64)!=0;}}public bool Jetting{get{return (Flags&32)!=0;}}public bool Tracked{get{return (Flags&1)!=0;}}public bool Supported{get{return (Flags&8)!=0;}}public bool Gliding{get{return (Flags&16)!=0;}}
        public R24LanPose(string scene,int style,byte flags,R24LanTransform root,R24LanTransform head,R24LanTransform left,R24LanTransform right,Float3 velocity,float leftGrip,float rightGrip,R26ActorAudio audio=default(R26ActorAudio))
        {Audio=audio;Scene=scene;Style=style;Flags=flags;Root=root;Head=head;Left=left;Right=right;Velocity=velocity;LeftGrip=leftGrip;RightGrip=rightGrip;}
        static float Distance2(Float3 a,Float3 b){float x=a.X-b.X,y=a.Y-b.Y,z=a.Z-b.Z;return x*x+y*y+z*z;}
        static bool Grip(float v){return !Single.IsNaN(v)&&v>=0&&v<=1;}
        // ENCORE online race scene: "encore:" + a positive race id (R28LanLobby.Encore.cs), ASCII digits only.
        static bool EncoreScene(string scene){if(scene==null||scene.Length<8||scene.Length>17||!scene.StartsWith("encore:",StringComparison.Ordinal)||scene[7]=='0')return false;for(int i=7;i<scene.Length;i++)if(scene[i]<'0'||scene[i]>'9')return false;return true;}
        // THE PIT with friends: "pit:" + the crawl's id (R33LanSession.Pit.cs).
        static bool PitScene(string scene){if(scene==null||scene.Length<5||scene.Length>14||!scene.StartsWith("pit:",StringComparison.Ordinal)||scene[4]=='0')return false;for(int i=4;i<scene.Length;i++)if(scene[i]<'0'||scene[i]>'9')return false;return true;}
        public bool Valid{get{return CarId<=64&&Math.Abs((int)CarX)<=500&&Math.Abs((int)CarZ)<=500&&Audio.Valid&&(Scene=="menu"||Scene!=null&&Scene.StartsWith("map:",StringComparison.Ordinal)&&Wire.IsHash(Scene.Substring(4))||EncoreScene(Scene)||PitScene(Scene))&&Style>=0&&Style<StyleCount&&!(Gliding&&Diving)&&Root.Valid&&Head.Valid&&Left.Valid&&Right.Valid&&Distance2(Root.Position,Head.Position)<=25&&Distance2(Root.Position,Left.Position)<=25&&Distance2(Root.Position,Right.Position)<=25&&Velocity.IsFinite&&Math.Abs(Velocity.X)<=500&&Math.Abs(Velocity.Y)<=500&&Math.Abs(Velocity.Z)<=500&&Grip(LeftGrip)&&Grip(RightGrip);}}
        internal static bool ValidOutfitTint(byte value){int color=value&31;return value==0||color>=1&&color<=24;}
        static void Vector(BinaryWriter w,Float3 p){w.Write(p.X);w.Write(p.Y);w.Write(p.Z);}
        static Float3 Vector(BinaryReader r){return new Float3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());}
        static void Transform(BinaryWriter w,R24LanTransform t){Vector(w,t.Position);w.Write(t.Rotation.X);w.Write(t.Rotation.Y);w.Write(t.Rotation.Z);w.Write(t.Rotation.W);}
        static R24LanTransform Transform(BinaryReader r){return new R24LanTransform(Vector(r),new R24LanRotation(r.ReadSingle(),r.ReadSingle(),r.ReadSingle(),r.ReadSingle()));}
        public byte[] Encode(){return Encode(0);}
        // Versions 1–4 retain the original byte style. Versions 5–8 carry an expanded outfit as UInt16.
        internal byte[] Encode(byte outfitTint)
        {
            if(!Valid||!ValidOutfitTint(outfitTint))throw new ArgumentException("Finite bounded LAN render pose required");
            using(var s=new MemoryStream())using(var w=new BinaryWriter(s,new UTF8Encoding(false,true))){byte[] scene=Encoding.ASCII.GetBytes(Scene);w.Write((byte)((outfitTint==0?1:2)+(CarId==0?0:2)+(Style>=FirstPackStyle?4:0)));w.Write((byte)scene.Length);w.Write(scene);if(Style>=FirstPackStyle)w.Write((ushort)Style);else w.Write((byte)Style);w.Write(Flags);if(outfitTint!=0)w.Write(outfitTint);if(CarId!=0){w.Write(CarId);w.Write(CarX);w.Write(CarZ);}Transform(w,Root);Transform(w,Head);Transform(w,Left);Transform(w,Right);Vector(w,Velocity);w.Write(LeftGrip);w.Write(RightGrip);Audio.Write(w);return s.ToArray();}
        }
        public static bool TryDecode(byte[] bytes,out R24LanPose pose)
        {byte outfitTint;return TryDecode(bytes,out pose,out outfitTint);}
        internal static bool TryDecode(byte[] bytes,out R24LanPose pose,out byte outfitTint)
        {
            pose=null;outfitTint=0;if(bytes==null||bytes.Length>240)return false;
            try{using(var s=new MemoryStream(bytes,false))using(var r=new BinaryReader(s,new UTF8Encoding(false,true))){int version=r.ReadByte();if(version<1||version>8)return false;bool extended=version>4;if(extended)version-=4;int length=r.ReadByte();if(length<4||length>68||length>s.Length-s.Position)return false;string scene=Encoding.ASCII.GetString(r.ReadBytes(length));int style=extended?r.ReadUInt16():r.ReadByte();if(extended!=(style>=FirstPackStyle))return false;byte flags=r.ReadByte();bool tinted=(version&1)==0;byte packed=tinted?r.ReadByte():(byte)0;if(tinted&&(packed==0||!ValidOutfitTint(packed)))return false;
                byte car=0;short carX=0,carZ=0;if(version>=3){car=r.ReadByte();carX=r.ReadInt16();carZ=r.ReadInt16();if(car==0)return false;}var root=Transform(r);var head=Transform(r);var left=Transform(r);var right=Transform(r);var velocity=Vector(r);float lg=r.ReadSingle(),rg=r.ReadSingle();R26ActorAudio audio;if(!R26ActorAudio.Read(r,out audio))return false;var value=new R24LanPose(scene,style,flags,root,head,left,right,velocity,lg,rg,audio){CarId=car,CarX=carX,CarZ=carZ};if(s.Position!=s.Length||!value.Valid)return false;pose=value;outfitTint=packed;return true;}}catch(IOException){return false;}catch(ArgumentException){return false;}
        }
    }
    public sealed class R24LanPoseSnapshot
    {
        public readonly string Actor;public readonly long Sequence;public readonly double ReceivedAt;public readonly R24LanPose Pose;public readonly byte OutfitTint;internal readonly byte[] Frame;
        internal R24LanPoseSnapshot(string actor,long sequence,double now,R24LanPose pose,byte outfitTint,byte[] frame){Actor=actor;Sequence=sequence;ReceivedAt=now;Pose=pose;OutfitTint=outfitTint;Frame=frame;}
    }
}
