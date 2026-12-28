#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;
namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        public bool SetBotDifficulty(float value)
        {
            Require();
            if(LanMapHostOnly||float.IsNaN(value)||float.IsInfinity(value))return false;
            Publish(Settings.With(botDifficulty:Mathf.Round(Mathf.Clamp01(value)*100)/100),true);
            return true;
        }
    }
}
#endif
