#if UNITY_6000_0_OR_NEWER
using System;using System.Collections;using System.Collections.Generic;using Ashfall.Integration.Playable.Speed.Pit;using UnityEngine;using UnityEngine.Networking;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    /// <summary>
    /// The printed cartoon bits and the sounds of THE PIT, for its three weapons in the shooter. Loaded in the background the first time one of
    /// them is about to be used; without THE PIT's files the weapons still work, only quieter and plainer.
    /// </summary>
    internal sealed partial class R33StageKit : MonoBehaviour
    {
        static readonly KeyValuePair<string,int>[] Sounds={S("axe_hit",4),S("axe_swing",3),S("axe_slam",1),S("shirtgun_fire",1),S("shirtgun_pump",1),S("shirtgun_burst",3),S("record_throw",3),S("record_bounce",3),S("record_hit",4)};
        static KeyValuePair<string,int> S(string name,int takes){return new KeyValuePair<string,int>(name,takes);}
        static readonly Color Pink=new Color(1f,.24f,.58f),Sky=new Color(.2f,.9f,1f),Lemon=new Color(1f,.9f,.22f);
        R23HandsWeapons owner;PitFx fx;Texture2D atlas;readonly Dictionary<string,AudioClip[]> clips=new Dictionary<string,AudioClip[]>(StringComparer.Ordinal);readonly AudioSource[] voices=new AudioSource[10];int voice,take;float dizzyUntil=-1,nextStar;
        /// <summary>Bits alive now, sounds loaded (tests).</summary>
        internal int Bits{get{return fx==null?0:fx.Used+rings.Count;}}internal int Loaded{get;private set;}internal bool Ready{get;private set;}internal string LastSound{get;private set;}
        internal PitFx Fx{get{return fx;}}
        internal static R33StageKit Attach(R23HandsWeapons owner)
        {
            var go=new GameObject("Stage weapon kit");go.transform.SetParent(owner.StageRoot,false);var kit=go.AddComponent<R33StageKit>();kit.owner=owner;
            for(int i=0;i<kit.voices.Length;i++){var v=new GameObject("Stage weapon voice "+i).AddComponent<AudioSource>();v.transform.SetParent(go.transform,false);v.playOnAwake=false;v.spatialBlend=1;v.rolloffMode=AudioRolloffMode.Logarithmic;v.minDistance=1.5f;kit.voices[i]=v;}
            kit.StartCoroutine(kit.Load());kit.StartCoroutine(kit.LoadArts());return kit;
        }
        IEnumerator Load()
        {
            using(var request=ContentRequest.Get(PitFiles.Url("Fx/atlas.png"))){yield return request.SendWebRequest();if(request.result==UnityWebRequest.Result.Success){atlas=new Texture2D(2,2,TextureFormat.RGBA32,true,false){wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Trilinear,name="Stage bits"};PackedPicture.Load(atlas,request.downloadHandler.data,true);fx=new PitFx(transform,atlas){Extra=DrawRings};}}
            foreach(var s in Sounds){var list=new AudioClip[s.Value];clips[s.Key]=list;for(int i=0;i<s.Value;i++){int at=i;yield return PitSound.Fetch("Sound/"+s.Key+(s.Value>1?"_"+(i+1):"")+".ogg",delegate(AudioClip clip){list[at]=clip;if(clip!=null)Loaded++;});}}
            Ready=true;
        }
        internal void Play(string name,Vector3 at,float gain=1,float range=40,float pitch=1)
        {
            LastSound=name;AudioClip[] list;if(!clips.TryGetValue(name,out list)||list.Length==0)return;var clip=list[take++%list.Length];if(clip==null)return;
            var v=voices[voice++%voices.Length];v.Stop();v.transform.position=at;v.clip=clip;v.maxDistance=range;v.pitch=pitch*(1+(((take*37)%11)-5)*.008f);v.volume=Mathf.Clamp01(gain)*owner.StageVolume;v.Play();
        }
        void LateUpdate()
        {
            if(owner!=null)StepThrows();
            if(fx==null||owner==null||owner.StageHead==null)return;var eye=owner.StageHead.transform;
            if(Time.unscaledTime<dizzyUntil&&Time.unscaledTime>=nextStar){nextStar=Time.unscaledTime+.09f;float a=Time.unscaledTime*7f;var way=Vector3.ProjectOnPlane(eye.forward,Vector3.up).normalized;var side=Vector3.Cross(Vector3.up,way);
                fx.Pop(PitBit.Star,eye.position+way*1.7f+side*Mathf.Cos(a)*.75f+Vector3.up*(.42f+.1f*Mathf.Sin(a)),.2f,.05f,.5f,Lemon);}
            for(int i=rings.Count-1;i>=0;i--)if(Time.unscaledTime-rings[i].Born>RingSeconds)rings.RemoveAt(i);
            if(fx.Used>0||rings.Count>0||wasBusy){wasBusy=fx.Used>0||rings.Count>0;fx.Step(Mathf.Min(Time.deltaTime,.05f),eye.position,eye.rotation);}
        }
        bool wasBusy;
        // The chord's edge: two chains of lightning that run out over the floor, sharp at any size (a stretched picture of a ring is not).
        struct Ring{public Vector3 At;public float Born;}readonly List<Ring> rings=new List<Ring>();const float RingSeconds=.55f;
        void DrawRings(PitFx f)
        {
            foreach(var ring in rings)for(int chain=0;chain<2;chain++){
                float t=Mathf.Clamp01((Time.unscaledTime-ring.Born-chain*.07f)/(RingSeconds-.07f));if(t<=0)continue;float reach=R33Chord.Radius*(1-(1-t)*(1-t))*(chain==0?1:.72f),wide=Mathf.Lerp(.34f,.2f,t)*(chain==0?1:.7f);int n=chain==0?20:13;int flick=(int)(Time.unscaledTime*18);
                var ink=(Color)(chain==0?Pink:Sky);ink.a=t<.6f?1:Mathf.Clamp01((1-t)/.4f);
                for(int k=0;k<n;k++){float a=(k+.13f*(flick%5))*6.2831853f/n,b=a+6.2831853f/n*1.12f;Vector3 p=new Vector3(Mathf.Sin(a),0,Mathf.Cos(a)),q=new Vector3(Mathf.Sin(b),0,Mathf.Cos(b));float r=reach+(((k*7+flick*3)%5)-2)*.03f;
                    f.Quad(ring.At+p*(r-wide),ring.At+q*(r-wide),ring.At+q*(r+wide),ring.At+p*(r+wide),PitBit.Bolt,(Color32)ink);}
            }
        }
        void OnDestroy(){ForgetThrows();if(visuals!=null)visuals.Dispose();if(fx!=null)fx.Dispose();if(atlas!=null)Destroy(atlas);foreach(var list in clips.Values)foreach(var c in list)if(c!=null)Destroy(c);clips.Clear();}
        // ---- AXE
        internal void AxeHit(Vector3 at,int beats)
        {
            Play("axe_hit",at,.9f,45);if(fx==null)return;fx.Hit(at,.42f,beats==0?Lemon:beats==1?Sky:Pink);
            for(int i=0;i<beats;i++)fx.Burst(PitBit.Note,at+Vector3.up*(.12f+.1f*i),1,.9f,.2f,.8f,i==0?Sky:Pink,-1.2f);
        }
        /// <summary>The ring runs out over the floor to where it stops holding people, with bolts along its edge.</summary>
        internal void Chord(Vector3 at)
        {
            Play("axe_slam",at,1,90);if(fx==null)return;var floor=at;RaycastHit hit;if(Physics.Raycast(at+Vector3.up*.1f,Vector3.down,out hit,2.6f,1<<0,QueryTriggerInteraction.Ignore))floor=hit.point+Vector3.up*.03f;
            rings.Add(new Ring{At=floor+Vector3.up*.05f,Born=Time.unscaledTime});
            fx.Pop(PitBit.Star,at,.3f,.9f,.13f,Lemon);fx.Pop(PitBit.Star,at,.2f,.55f,.17f,Color.white);
            for(int i=0;i<10;i++){float a=i*.6283f;var way=new Vector3(Mathf.Sin(a),0,Mathf.Cos(a));fx.Line(at+way*.25f,floor+way*(R33Chord.Radius*.92f)+Vector3.up*.35f,.12f,.2f+.012f*i,(i&1)==0?Sky:Lemon,PitBit.Bolt);}
            fx.Burst(PitBit.Note,at+Vector3.up*.2f,7,3.2f,.26f,1f,Pink,1.5f);
        }
        internal void Dizzy(float seconds){dizzyUntil=Mathf.Max(dizzyUntil,Time.unscaledTime+seconds);Play("axe_slam",owner.StageHead!=null?owner.StageHead.transform.position:transform.position,.35f,10,.8f);}
    }
}
#endif
