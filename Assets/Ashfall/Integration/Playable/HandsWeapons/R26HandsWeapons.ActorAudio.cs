#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Networking;
using UnityEngine;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    public sealed partial class R23HandsWeapons
    {
        ushort soundSerial;
        uint olderSound, latestSound;
        double olderAt, latestAt;
        Action<string,string,int,Vector3> reloadSink;
        internal void BindActorReloads()
        {
            if(reloadSink==null)reloadSink=RecordReload;
            if(audioCues!=null)audioCues.WorldReload=reloadSink;
            foreach(var dual in dualViews)if(dual!=null&&dual.View!=null)dual.View.BindReload(reloadSink);
        }
        void RecordReload(string profile,string action,int variant,Vector3 at)
        {
            int index=Array.IndexOf(R26ActorAudio.Reload,action),catalog=R23WeaponPickupRules.CatalogIndex(profile);
            if(index<0||catalog>32)return;
            int hand=(at-left.position).sqrMagnitude<(at-right.position).sqrMagnitude?0:1;
            RecordActorCue(index+1,catalog,hand,variant);
        }
        internal void RecordGrappleCue(int hand,string name)
        {
            int index=Array.IndexOf(R26ActorAudio.Grapple,name);
            if(index>=0)RecordActorCue(R26ActorAudio.FirstGrapple+index,0,hand,0);
        }
        void RecordActorCue(int action,int catalog,int hand,int variant)
        {
            olderSound=latestSound;olderAt=latestAt;latestAt=Time.unscaledTimeAsDouble;
            latestSound=R26ActorAudio.Cue(unchecked(++soundSerial),action,catalog,hand,variant);
        }
        internal void ReadActorCues(ref R26ActorAudio audio)
        {
            double now=Time.unscaledTimeAsDouble;
            if(now-latestAt<=.24)audio.Newer=latestSound;
            if(now-olderAt<=.24)audio.Older=olderSound;
        }
        internal void ClearActorCues(){olderSound=latestSound=0;}
        internal AudioClip WorldActionClip(string profile,string action,int variant)
        {return audioCues==null?null:audioCues.WorldActionClip(profile,action,variant);}
    }
    internal sealed partial class R23Audio
    {
        internal Action<string,string,int,Vector3> WorldReload;
        internal AudioClip WorldActionClip(string profile,string action,int variant)
        {
            AudioClip[] choices;
            if(!clips.TryGetValue(profile+"/"+action,out choices)&&!clips.TryGetValue("/"+action,out choices))return null;
            return choices.Length==0?null:choices[variant%choices.Length];
        }
        internal static float MechanicalGain(string profile)
        {return profile=="m60"||profile=="awp"||profile=="dt11"?.31622777f:.1995f;}
    }
}
#endif
