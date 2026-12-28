#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable.Traversal
{
    public sealed partial class R25TraversalPresentation
    {
        float actorSfx=1;
        // Wave 7 (stream A): the jet loop's source gain. The local player keeps .12 (-18 dB); remote players and
        // bots use R28SpatialMix.RemoteJetGain with a long custom rolloff so a jetpack is locatable at 60-80 m.
        float jetGain=.12f;
        bool actorSputtering;
        internal AudioClip ActorClip(string key){return audioBank==null?null:audioBank.Clip(key);}
        internal void UseRemoteSpatialMix()
        {
            if(jetVoice==null)return;jetGain=AudioTraversal.R28SpatialMix.RemoteJetGain;
            AudioTraversal.R28SpatialMix.Apply(jetVoice,AudioTraversal.R28SpatialMix.Jet);jetVoice.dopplerLevel=AudioTraversal.R28SpatialMix.FlightDoppler;
            AudioTraversal.R28SpatialMix.Apply(cueVoice,AudioTraversal.R28SpatialMix.JetCue);cueVoice.dopplerLevel=0;
        }
        int remotePriority=-1;
        internal void SetRemoteDistance(float distance)
        {
            int value=AudioTraversal.R28SpatialMix.Priority(float.IsInfinity(distance)?200:distance,64);
            if(value==remotePriority||jetVoice==null)return;remotePriority=value;jetVoice.priority=value;cueVoice.priority=value;
        }
        internal void SetActorSfx(float value)
        {
            if(Mathf.Approximately(value,actorSfx))return;
            actorSfx=value;if(audioBank!=null)audioBank.SetVolume(value);
        }
    }
}
#endif
