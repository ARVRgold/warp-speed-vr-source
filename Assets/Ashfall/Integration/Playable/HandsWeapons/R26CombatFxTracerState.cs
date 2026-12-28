using System;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    // Each displayed segment covers the space swept since the preceding frame.
    // Repeated presentation or contact corrections in one frame reuse its original tail limit.
    public struct R26TracerSweep
    {
        int frame;
        float previousTip, currentTip;
        public float Tail(int renderFrame,float distance,float speed,bool sniper)
        {
            if(frame!=renderFrame){previousTip=currentTip;frame=renderFrame;}
            currentTip=distance;
            return Math.Min(previousTip,Math.Max(0,distance-speed*(sniper?.028f:.018f)));
        }
    }

    public static class R26CombatFxTracerState
    {
        // 0.143 degrees, with the existing near-bore stroke as a minimum.
        public const float WidthPerMetre=.0025f,MinimumWidth=.003f;
        public static float Width(float distance){return Single.IsNaN(distance)||Single.IsInfinity(distance)?MinimumWidth:Math.Max(MinimumWidth,Math.Max(0,distance)*WidthPerMetre);}
    }
}
