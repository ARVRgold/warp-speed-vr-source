#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable.AudioTraversal
{
    // SPEED Wave 7 (stream A, playtest-1 item 4): impacts of OTHER players' and bots' bullets near you. Before this only
    // your own bullet contacts made a surface sound, so incoming fire hitting your cover was silent. A ricochet
    // ping/thwack at the contact point (within IncomingRange of your head) tells you where fire is landing.
    // Hits on your own body are skipped (the hurt cue owns those). Fixed pool of 4, rate limited, no allocation.
    public sealed partial class R23TraversalAudio
    {
        public const float IncomingRange=28f;
        readonly AudioSource[] incoming=new AudioSource[4];int incomingCursor;double lastIncoming;
        public int IncomingImpacts{get;private set;}
        public void PlayIncomingImpact(Vector3 point,bool metal)
        {
            if(!isActiveAndEnabled||rig==null||rig.Head==null||!Ready||sfxVolume<=0||!Finite(point))return;
            Vector3 ear=rig.Head.transform.position;float distance=(point-ear).magnitude;if(distance>IncomingRange)return;
            // Inside the body capsule (head down to the feet): a hit on you, not a near miss.
            Vector3 down=point-ear;float along=Mathf.Clamp(-down.y,0,1.6f);if((down+Vector3.up*along).sqrMagnitude<.45f*.45f)return;
            double now=Time.unscaledTimeAsDouble;if(now-lastIncoming<.03)return;lastIncoming=now;
            AudioClip[] choices;
            if(!clips.TryGetValue("ricochet",out choices)||choices.Length==0)
                if(!clips.TryGetValue(metal?"impact_metal":"impact_concrete",out choices)||choices.Length==0)return;
            int slot=incomingCursor;incomingCursor=(incomingCursor+1)%incoming.Length;
            var voice=incoming[slot];
            if(voice==null){incoming[slot]=voice=Voice(transform,"R28 incoming impact "+slot,true);R28SpatialMix.Apply(voice,R28SpatialMix.Incoming);}
            voice.Stop();voice.transform.position=point;voice.clip=UI.R25LegacyPack.Resolve(choices[pitch.Next(choices.Length)]);
            voice.pitch=(metal?1.04f:.94f)+(float)pitch.NextDouble()*.14f;voice.volume=.63f*sfxVolume;voice.priority=R28SpatialMix.Priority(distance,40);voice.Play();IncomingImpacts++;
        }
    }
}
#endif
