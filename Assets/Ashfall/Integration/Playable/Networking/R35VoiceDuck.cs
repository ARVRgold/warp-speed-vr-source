#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable.Networking
{
    /// <summary>0.5.4: while a friend talks, the whole game steps back by 8 dB, and comes up again when they are done (both players turned the game down to hear each other, Dec 27, 2026).
    /// The voices themselves do not listen to the listener's volume (R26ProximityVoice): they stay as loud as they are.</summary>
    public static class VoiceDuck
    {
        const string Key="ashfall.voice.duck";internal const float Low=.4f;const float Hold=.4f,Down=.15f,Up=.8f;static int on=-1;static float hold;static bool used;
        public static bool On{get{if(on<0)on=PlayerPrefs.GetInt(Key,1);return on==1;}set{on=value?1:0;PlayerPrefs.SetInt(Key,on);PlayerPrefs.Save();}}
        public static float Gain{get;private set;}=1;
        internal static void Step(bool talking,float master,float dt)
        {
            hold=talking?Hold:hold-dt;bool low=On&&hold>0;Gain=Mathf.MoveTowards(Gain,low?Low:1,dt*(1-Low)/(low?Down:Up));if(Gain<1)used=true;if(!used)return;
            // Zero is somebody else's silence (the quiet beat of a song, a test): leave it alone.
            float want=Mathf.Clamp01(master)*Gain,now=AudioListener.volume;if(now>.0001f&&Mathf.Abs(now-want)>.0005f)AudioListener.volume=want;
        }
    }
}
#endif
