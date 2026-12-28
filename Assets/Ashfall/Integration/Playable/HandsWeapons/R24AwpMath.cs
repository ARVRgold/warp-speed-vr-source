using System;using Ashfall.Core;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    public static class R24AwpMath
    {
        // 1.0.3: the author's ruling is two levels, 6x and 12x, matching the 6x/12x scope labels.
        // (SCOPES2 measured the Pop 1 entry level at 6.15-6.20x from the author's r17 clip.)
        public const float BaseMagnification=6f,HighMagnification=12f;
        // Source model.basis * Rx(-2.5deg) reflected ONCE into +Z Unity.
        public static R23ShotPose Calibrated(R23ShotPose model,float modelScale=1f)
        {if(!model.Valid)throw new ArgumentException("finite model frame");float a=2.5f*(float)Math.PI/180,c=(float)Math.Cos(a),s=(float)Math.Sin(a);return new R23ShotPose(model.Point(R24AwpDefinition.Muzzle,modelScale),model.Right,R23WeaponPoseMath.Add(R23WeaponPoseMath.Scale(model.Up,c),R23WeaponPoseMath.Scale(model.Forward,s)),R23WeaponPoseMath.Add(R23WeaponPoseMath.Scale(model.Forward,c),R23WeaponPoseMath.Scale(model.Up,-s)));}
        // 1.0.4: the AWP ZOOM setting multiplies both levels (0.5-2, default 1).
        static float zoomMultiplier=1;
        public static float ZoomMultiplier{get{return zoomMultiplier;}set{zoomMultiplier=float.IsNaN(value)||float.IsInfinity(value)?1:Math.Max(.5f,Math.Min(2f,value));}}
        public static float ScaledOpticalFov(float level){if(level!=BaseMagnification&&level!=HighMagnification)throw new ArgumentOutOfRangeException("level");return(float)(Math.Atan((.15/.45)/(level*zoomMultiplier))*360/Math.PI);}
        public static float OpticalFov(float magnification){if(magnification!=4&&magnification!=BaseMagnification&&magnification!=8&&magnification!=HighMagnification)throw new ArgumentOutOfRangeException("magnification");return(float)(Math.Atan((.15/.45)/magnification)*360/Math.PI);}
    }
    public sealed class R24AwpZoom
    {
        bool forwardDown=true,session;public float Magnification{get;private set;}
        public R24AwpZoom(){Magnification=R24AwpMath.BaseMagnification;}
        public void Sample(float x,float y,bool scoped,bool valid)
        {if(!valid||!scoped||float.IsNaN(x)||float.IsNaN(y)||float.IsInfinity(x)||float.IsInfinity(y)){Reset();return;}if(!session){session=true;Magnification=R24AwpMath.BaseMagnification;forwardDown=y>.25f;}if(y<.25f)forwardDown=false;else if(y>.7f&&Math.Abs(x)<.5f&&!forwardDown){Magnification=Magnification==R24AwpMath.HighMagnification?R24AwpMath.BaseMagnification:R24AwpMath.HighMagnification;forwardDown=true;}}
        public void Reset(){Magnification=R24AwpMath.BaseMagnification;forwardDown=true;session=false;}
    }
    internal static class R26SniperPosture
    {
        // Distances are measured relative to the current head and shot axis, including when seated.
        internal static bool Aimed(string profile,Float3 eye,Float3 gaze,Float3 primary,Float3 support,
            bool supportHeld,Float3 muzzle,Float3 forward)
        {
            if(profile=="spr"||profile=="s85")return true;
            if(!supportHeld||R23WeaponPoseMath.Dot(gaze,forward)<.90f)return false;
            var hands=R23WeaponPoseMath.Add(support,R23WeaponPoseMath.Scale(primary,-1));
            float reach=R23WeaponPoseMath.Dot(hands,forward);
            var definition=Ashfall.Modules.WeaponHandling.SourceRifleDefinition.ForId(profile);
            float foregrip=definition.SupportPoint.Z*definition.ReloadScale;
            var offset=R23WeaponPoseMath.Add(hands,R23WeaponPoseMath.Scale(forward,-foregrip));
            if(reach<.10f||R23WeaponPoseMath.Dot(offset,offset)>.25f*.25f)return false;
            var sight=R23WeaponPoseMath.Add(muzzle,R23WeaponPoseMath.Scale(eye,-1));
            float depth=R23WeaponPoseMath.Dot(sight,forward);
            return depth>.15f&&depth<2f&&PerpendicularSquared(sight,forward,depth)<=.17f*.17f;
        }

        static float PerpendicularSquared(Float3 offset,Float3 axis,float depth)
        {
            var perpendicular=R23WeaponPoseMath.Add(offset,R23WeaponPoseMath.Scale(axis,-depth));
            return R23WeaponPoseMath.Dot(perpendicular,perpendicular);
        }

        // Sample uniformly in solid angle over a cone about the submitted direction.
        // 1.0.4 (author): the no-scope cone shrank 2.5x (30 -> 12 degrees), cutting the angular
        // standard deviation by 2.5 (it scales with the cone for a uniform cap).
        internal const double NoScopeConeRadians=Math.PI/6/2.5;
        internal static Float3 Scatter(Float3 forward,Random random)
        {
            double cosine=1-random.NextDouble()*(1-Math.Cos(NoScopeConeRadians));
            double sine=Math.Sqrt(1-cosine*cosine),phi=random.NextDouble()*2*Math.PI;
            var up=Math.Abs(forward.Y)<.95f?new Float3(0,1,0):new Float3(1,0,0);
            var right=R23WeaponPoseMath.Cross(up,forward);
            right=R23WeaponPoseMath.Scale(right,1/(float)Math.Sqrt(R23WeaponPoseMath.Dot(right,right)));
            return R23WeaponPoseMath.Add(R23WeaponPoseMath.Scale(forward,(float)cosine),R23WeaponPoseMath.Add(R23WeaponPoseMath.Scale(right,(float)(sine*Math.Cos(phi))),
                R23WeaponPoseMath.Scale(R23WeaponPoseMath.Cross(forward,right),(float)(sine*Math.Sin(phi)))));
        }
    }
}
