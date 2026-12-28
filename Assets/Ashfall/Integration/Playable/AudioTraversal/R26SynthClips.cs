#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;
namespace Ashfall.Integration.Playable.AudioTraversal
{
    // Original ASHFALL synthesis (CC0). Mono so the scene can place the pass on its actual trajectory.
    public static class R26SynthClips
    {
        public const int Rate=32000;
        public const float PassTime=.028f;
        public static float[] Whiz(bool close,int variant)
        {
            float duration=(close?.23f:.30f)+variant*.012f;
            var data=new float[(int)(Rate*duration)];
            uint seed=5317u+(uint)variant*7919u+(close?19u:33u);
            double phase=0,low=0,band=0,peak=.001;
            for(int i=0;i<data.Length;i++){
                double t=(double)i/Rate, dt=t-PassTime;
                double drop=.5-.5*Math.Tanh(dt/.023);
                double hz=(860+variant*127)*(1+1.65*drop);
                phase+=2*Math.PI*hz/Rate;
                seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;
                double noise=(seed&0xffffff)/8388608.0-1;
                double f=2*Math.Sin(Math.PI*hz*1.53/Rate);
                band+=f*(noise-low-.62*band);low+=f*band;
                double env=dt<0?Math.Pow(t/PassTime,1.4):Math.Exp(-dt/(close?.047:.068));
                double zip=.44*Math.Sin(phase)+.13*Math.Sin(1.96*phase)+.48*band;
                // A bipolar pressure pulse and a short high-frequency tear; no low boom or impact tail.
                double snap=0;
                if(close&&dt>=0){
                    double u=dt/(.0015+variant*.00018);
                    if(u<1)snap=2.2*(1-2*u);
                    snap+=noise*Math.Exp(-dt/.0032)*.9;
                }
                double sample=(env*zip+snap)*Math.Min(1,(duration-t)/.012);
                data[i]=(float)sample;peak=Math.Max(peak,Math.Abs(sample));
            }
            float gain=(float)((close?.96:.71)/peak);
            for(int i=0;i<data.Length;i++)data[i]*=gain;
            return data;
        }
        public static AudioClip ToClip(string name,float[] samples)
        {
            var clip=AudioClip.Create(name,samples.Length,1,Rate,false);clip.SetData(samples,0);return clip;
        }
    }
}
#endif
