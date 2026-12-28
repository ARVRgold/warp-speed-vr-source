#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
namespace Ashfall.Integration.Playable.AudioTraversal
{
    // AUDIO20 REMOTE-FOOTSTEPS. Why remote steps were silent: R23TraversalAudio is ticked only from the local rig
    // (R23PlayableLoop), its single "foot" voice is parented to the local feet, and R24LanRemoteAvatar had no step
    // audio at all, so a replicated avatar or a KESTREL bot never made a sound however it moved.
    // This partial adds a small shared pool of 3D voices and one entry point for any remote walker.
    public sealed partial class R23TraversalAudio
    {
        public const int RemoteVoiceCount=8;public static readonly float RemoteRange=R28SpatialMix.Steps.Max;
        // Wave 7: the local player's traversal bank, so bots (which never pass through LAN presence) can bind to it.
        public static R23TraversalAudio Local{get;private set;}
        static readonly bool remoteTrace=Environment.GetEnvironmentVariable("ASHFALL_AUDIO_TRACE")=="1";
        AudioSource[] remoteVoices;readonly double[] remoteStarted=new double[RemoteVoiceCount];int remoteCursor,remoteVariant;
        readonly RaycastHit[] remoteHits=new RaycastHit[6];readonly Dictionary<Collider,string> surfaceKinds=new Dictionary<Collider,string>();
        public int RemoteFootfalls{get;private set;}public int RemoteCulledRange{get;private set;}public int RemoteCulledNotReady{get;private set;}public int RemoteCulledVoices{get;private set;}
        public float LastRemoteFootDistance{get;private set;}public Vector3 LastRemoteFootPoint{get;private set;}public string LastRemoteFootClip{get;private set;}
        void BuildRemoteVoices()
        {
            remoteVoices=new AudioSource[RemoteVoiceCount];
            for(int i=0;i<RemoteVoiceCount;i++){var v=Voice(transform,"R26 remote footstep "+i,true);R28SpatialMix.Apply(v,R28SpatialMix.Steps);v.priority=140;remoteVoices[i]=v;}
        }
        // point: world position of the walker's feet. weight: pitch scale (heavy bots below 1).
        // impact: landing speed in m/s (0 = unknown); a hard landing from flight thuds louder and lower.
        public bool PlayRemoteFootfall(Vector3 point,R23Footfall kind,float weight=1,string who=null,float impact=0,float calm=0)
        {
            if(rig==null||kind==R23Footfall.None)return false;
            if(!Ready){RemoteCulledNotReady++;return false;}
            Vector3 ear=rig.Head.transform.position;float distance=(point-ear).magnitude;
            if(float.IsNaN(distance)||distance>RemoteRange){RemoteCulledRange++;return false;}
            if(remoteVoices==null)BuildRemoteVoices();
            double now=Time.unscaledTimeAsDouble;int slot=-1;
            for(int n=0;n<RemoteVoiceCount;n++){int c=(remoteCursor+n)%RemoteVoiceCount;if(!remoteVoices[c].isPlaying){slot=c;break;}}
            if(slot<0){slot=remoteCursor;if(now-remoteStarted[slot]<.08){RemoteCulledVoices++;return false;}}
            string surface=RemoteSurface(point),key=surface+"_step";
            if(kind==R23Footfall.Sprint&&Has(surface+"_run_step"))key=surface+"_run_step";
            AudioClip[] choices;if(!clips.TryGetValue(key,out choices)||choices.Length==0)return false;
            remoteCursor=(slot+1)%RemoteVoiceCount;var voice=remoteVoices[slot];voice.Stop();
            var clip=Ashfall.Integration.Playable.UI.R25LegacyPack.Resolve(choices[remoteVariant%choices.Length]);int picked=remoteVariant%choices.Length;remoteVariant=remoteVariant==int.MaxValue?0:remoteVariant+1;
            // Audible by design: the 3D rolloff (R28SpatialMix.Steps) does the distance work.
            // Wave 7: +3 dB at the source (walk -6, sprint -3, landing -1 dB); hard landings up to 0 dB and lower.
            float hard=kind==R23Footfall.Landing?Mathf.Clamp01((impact-4)/18):0;
            float gain=Mathf.Min(1,Mathf.Pow(10,((kind==R23Footfall.Landing?-1+hard:kind==R23Footfall.Sprint?-3:-6)-calm)/20f))*sfxVolume;
            voice.priority=R28SpatialMix.Priority(distance,60);
            voice.transform.position=point+Vector3.up*.1f;voice.clip=clip;voice.volume=gain;voice.pitch=(.96f+(float)pitch.NextDouble()*.08f)*(kind==R23Footfall.Landing?.84f-.14f*hard:1)*weight;voice.Play();
            remoteStarted[slot]=now;RemoteFootfalls++;LastRemoteFootDistance=distance;LastRemoteFootPoint=point;LastRemoteFootClip=key+"#"+picked;
            if(remoteTrace)Debug.Log("[AUDIO20] FOOT cue who="+who+" kind="+kind+" surface="+surface+" az="+(Mathf.Atan2(rig.Head.transform.InverseTransformPoint(point).x,rig.Head.transform.InverseTransformPoint(point).z)*Mathf.Rad2Deg).ToString("F0")+" dist="+distance.ToString("F2")+" at="+point.ToString("F2")+" ear="+ear.ToString("F2")+" vol="+gain.ToString("F3")+" clip="+LastRemoteFootClip+" played="+RemoteFootfalls);
            return true;
        }
        string RemoteSurface(Vector3 point)
        {
            int count=Physics.RaycastNonAlloc(point+Vector3.up*.3f,Vector3.down,remoteHits,.9f,Ashfall.Integration.Playable.Bots.R24RagdollRules.GameplayQueryMask,QueryTriggerInteraction.Ignore);
            float nearest=float.PositiveInfinity;Collider found=null;
            for(int i=0;i<count;i++){var c=remoteHits[i].collider;if(c==null||c.gameObject.layer==19||c.transform==feet||c.transform.IsChildOf(feet)||remoteHits[i].distance>=nearest)continue;nearest=remoteHits[i].distance;found=c;}
            if(found==null)return "concrete";
            string kind;if(surfaceKinds.TryGetValue(found,out kind))return kind;
            if(SurfaceResolver!=null)kind=R23TraversalState.SurfaceType(SurfaceResolver(found));
            else{kind="concrete";for(var node=found.transform;node!=null;node=node.parent){string k=R23TraversalState.SurfaceType(node.name);if(k!="concrete"){kind=k;break;}}}
            if(surfaceKinds.Count>512)surfaceKinds.Clear();surfaceKinds[found]=kind;return kind;
        }
    }
}
#endif
