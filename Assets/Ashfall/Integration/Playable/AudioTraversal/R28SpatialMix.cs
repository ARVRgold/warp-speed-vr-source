#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable.AudioTraversal
{
    // SPEED Wave 7 (stream A, playtest-1 item 2/4): one place for the distance laws of OTHER players' and bots' sounds,
    // so you can find people by ear. Unity custom rolloff curves are normalised to maxDistance. Each law is:
    // full level inside Near, then (Near/d)^Exponent (exponent 1 = -6 dB per doubling of distance), then a smooth
    // fade to silence between FadeFrom and Max. Max doubles as the cull range (beyond it nothing plays).
    // Curves are built once and shared by every source; nothing here allocates after the first call.
    public static class R28SpatialMix
    {
        public struct Law
        {
            public readonly float Near,Exponent,FadeFrom,Max;
            public Law(float near,float exponent,float fadeFrom,float max){Near=near;Exponent=exponent;FadeFrom=fadeFrom;Max=max;}
        }
        // Footsteps: clear at 10 m (-10 dB), still there at 20-25 m (-16 to -22 dB), gone by 27 m.
        public static readonly Law Steps=new Law(2.5f,.85f,18,27);
        // Wind rush of someone flying fast: audible to ~60 m.
        public static readonly Law Wind=new Law(4,.8f,45,68);
        // Jetpack burn: the loudest movement sound, locatable at 60-80 m.
        public static readonly Law Jet=new Law(4,.68f,58,88);
        public static readonly Law JetCue=new Law(3,.75f,45,70);
        // Other players' and bots' gunshots: directional out to ~120 m.
        public static readonly Law Shot=new Law(3,.72f,95,150);
        // World events in SpeedAudioPlayer: boost pads, rings, launches (yours or someone else's), drone blasts.
        public static readonly Law Boost=new Law(4,.75f,70,110);
        // Ricochet/impact of someone else's bullet near you.
        public static readonly Law Incoming=new Law(2,.8f,20,30);
        public const float RemoteJetGain=.6f,FlightDoppler=.35f;
        static AnimationCurve steps,wind,jet,jetCue,shot,boost,incoming;
        public static float Gain(Law law,float distance)
        {
            if(!(distance>law.Near))return 1;if(distance>=law.Max)return 0;
            float gain=Mathf.Pow(law.Near/distance,law.Exponent);
            if(distance>law.FadeFrom){float u=(distance-law.FadeFrom)/(law.Max-law.FadeFrom);gain*=1-u*u*(3-2*u);}
            return gain;
        }
        static AnimationCurve Build(Law law)
        {
            // Quadratic spacing in normalised distance: dense where the level changes fastest (near the source).
            const int count=48;var keys=new Keyframe[count+1];
            for(int i=0;i<=count;i++){
                float x=i/(float)count;x*=x;float d=x*law.Max,e=.002f;
                float slope=(Gain(law,(x+e)*law.Max)-Gain(law,Mathf.Max(0,x-e)*law.Max))/(x+e-Mathf.Max(0,x-e));
                keys[i]=new Keyframe(x,Gain(law,d),slope,slope);
            }
            keys[count].value=0;return new AnimationCurve(keys);
        }
        static AnimationCurve CurveFor(Law law)
        {
            if(law.Max==Steps.Max&&law.Near==Steps.Near)return steps??(steps=Build(Steps));
            if(law.Max==Wind.Max&&law.Near==Wind.Near)return wind??(wind=Build(Wind));
            if(law.Max==Jet.Max&&law.Near==Jet.Near)return jet??(jet=Build(Jet));
            if(law.Max==JetCue.Max&&law.Near==JetCue.Near)return jetCue??(jetCue=Build(JetCue));
            if(law.Max==Shot.Max&&law.Near==Shot.Near)return shot??(shot=Build(Shot));
            if(law.Max==Incoming.Max&&law.Near==Incoming.Near)return incoming??(incoming=Build(Incoming));
            return boost??(boost=Build(Boost));
        }
        // Configure once per source (not per play).
        public static void Apply(AudioSource source,Law law)
        {
            if(source==null)return;
            source.spatialBlend=1;source.rolloffMode=AudioRolloffMode.Custom;source.minDistance=law.Near;source.maxDistance=law.Max;
            source.SetCustomCurve(AudioSourceCurveType.CustomRolloff,CurveFor(law));source.spread=0;
        }
        // Unity keeps the 32 real voices for the lowest numbers: near sources win, far ones virtualise first.
        public static int Priority(float distance,int nearest){return Mathf.Clamp(nearest+(int)(distance*1.6f),0,255);}
    }
}
#endif
