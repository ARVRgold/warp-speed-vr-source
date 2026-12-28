#if UNITY_6000_0_OR_NEWER
using System.Collections;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Networking;
using UnityEngine;
namespace Ashfall.Integration.Playable.Traversal
{
    // Collider-free procedural art. Optional clips share the existing WAV bank.
    public sealed partial class R25TraversalPresentation:MonoBehaviour
    {
        readonly LineRenderer[] lines=new LineRenderer[2],cores=new LineRenderer[2],rings=new LineRenderer[2];
        readonly R26GrappleTetherArt[] tetherArt = new R26GrappleTetherArt[2];
        R24LanRemoteAvatar remoteAvatar;
        Transform flame;Mesh flameMesh;
        Material material;R24ItemAudio audioBank;
        readonly AudioSource[] zipVoices=new AudioSource[2];AudioSource jetVoice,cueVoice,creakVoice;bool ready,jetWas,lowWas;float nextCreak;
        public void Initialize()
        {
            if(ready)return;ready=true;
            TryGetComponent(out remoteAvatar);
            material=new Material(Shader.Find("Sprites/Default"));material.color=Color.white;
            for(int i=0;i<2;i++){
                lines[i]=Line("Grapple cable glow",Color.cyan,.024f,17);
                cores[i]=Line("Grapple cable core",Color.white,.006f,17);
                rings[i]=Line("Grapple contact ring",Color.cyan,.008f,25);
                lines[i].numCapVertices=cores[i].numCapVertices=2;
                tetherArt[i] = R26GrappleTetherArt.Add(lines[i], cores[i], rings[i]);
            }
            flame=new GameObject("Centered jet exhaust").transform;flame.SetParent(transform,false);
            flameMesh=new Mesh();var vertices=new Vector3[13];var triangles=new int[36];var colors=new Color[13];
            vertices[0]=new Vector3(0,-.60f,0);colors[0]=new Color(.02f,.32f,1,0);
            for(int k=0;k<12;k++){
                float angle=k*Mathf.PI/6;vertices[k+1]=new Vector3(Mathf.Cos(angle)*.085f,0,Mathf.Sin(angle)*.085f);
                colors[k+1]=new Color(.58f,.92f,1,.97f);
                triangles[k*3]=0;triangles[k*3+1]=k+1;triangles[k*3+2]=(k+1)%12+1;
            }
            flameMesh.vertices=vertices;flameMesh.triangles=triangles;flameMesh.colors=colors;flameMesh.RecalculateNormals();
            flame.gameObject.AddComponent<MeshFilter>().sharedMesh=flameMesh;
            flame.gameObject.AddComponent<MeshRenderer>().sharedMaterial=material;
            var light=flame.gameObject.AddComponent<Light>();light.type=LightType.Point;light.color=Color.cyan;light.range=1;light.intensity=.5f;light.shadows=LightShadows.None;
            audioBank=new R24ItemAudio();jetVoice=audioBank.Voice(transform,"Jet loop",-16,35,true);cueVoice=audioBank.Voice(transform,"Traversal cue",-12,35);creakVoice=audioBank.Voice(transform,"Web creak",-22,20);
            for(int i=0;i<2;i++)zipVoices[i]=audioBank.Voice(transform,"Web zip loop",-22,25,true);
            StartCoroutine(Load());Hide();
        }
        IEnumerator Load(){string[] jets={"ignite","thrust-loop","sputter","low-fuel"},web={"shoot","attach","zip-loop","creak","release"};foreach(string name in jets)yield return audioBank.LoadOptional(name,"Expansion/Audio/jetpack/"+name+".wav");foreach(string name in web)yield return audioBank.LoadOptional(name,"Expansion/Audio/web/"+name+".wav");}
        LineRenderer Line(string name,Color color,float width,int count){var go=new GameObject(name);go.transform.SetParent(transform,false);var line=go.AddComponent<LineRenderer>();line.sharedMaterial=material;line.useWorldSpace=true;line.positionCount=count;line.startWidth=line.endWidth=width;line.startColor=line.endColor=color;line.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;return line;}
        static void Ring(LineRenderer line,Vector3 center,Vector3 right,Vector3 up,float radius){for(int k=0;k<line.positionCount;k++){float a=k*2*Mathf.PI/(line.positionCount-1);line.SetPosition(k,center+(right*Mathf.Cos(a)+up*Mathf.Sin(a))*radius);}}
        public void Cue(string name,Vector3 at){if(!ready)return;cueVoice.transform.position=at;audioBank.Play(cueVoice,name);}
        static readonly Color PlayerLock=new Color(1,.55f,.19f);
        static readonly Color TerrainLock=new Color(.20f,.84f,1);
        public static void StylePlayerTether(LineRenderer line)
        {
            line.numCapVertices=3;line.widthCurve=new AnimationCurve(new Keyframe(0,.45f),new Keyframe(.18f,.96f),new Keyframe(.5f,.72f),new Keyframe(.82f,.96f),new Keyframe(1,.55f));
            var gradient=new Gradient();
            gradient.SetKeys(new[]{new GradientColorKey(Color.white,0),new GradientColorKey(PlayerLock,.30f),new GradientColorKey(new Color(1,.84f,.59f),.66f),new GradientColorKey(PlayerLock,1)},
                new[]{new GradientAlphaKey(.95f,0),new GradientAlphaKey(.95f,1)});
            line.colorGradient=gradient;line.widthMultiplier=.022f;
            R26GrapplePlayerTetherArt.Add(line, PlayerLock);
        }
        public static void BindPlayerTetherLauncher(LineRenderer line, R24LanRemoteAvatar avatar, int hand)
        {
            if (line.TryGetComponent<R26GrapplePlayerTetherArt>(out var art)) art.Bind(avatar, hand);
        }
        public void Web(int hand,Vector3 wrist,Vector3 anchor,bool attached,float flight,float length,bool aiming,Vector3 candidate,float pull=0,bool player=false)
        {
            if(!ready)return;var zip=zipVoices[hand];zip.transform.position=wrist;if(attached&&flight<=0&&pull>.1f){if(!zip.isPlaying)audioBank.Play(zip,"zip-loop");zip.pitch=.8f+.4f*pull;}else zip.Stop();var line=lines[hand];var core=cores[hand];var ring=rings[hand];line.enabled=core.enabled=ring.enabled=attached||aiming;if(!line.enabled){tetherArt[hand]?.Hide();return;}
            Color lockColor=player?PlayerLock:TerrainLock;
            line.startColor=new Color(lockColor.r,lockColor.g,lockColor.b,attached?.58f:.29f);
            line.endColor=ring.startColor=ring.endColor=lockColor;
            core.startColor=core.endColor=Color.Lerp(lockColor,Color.white,attached?.8f:.45f);
            line.startWidth=attached?.026f:.014f;line.endWidth=attached?.018f:.010f;
            core.startWidth=attached?.008f:.0035f;core.endWidth=attached?.005f:.0025f;
            Vector3 end=attached?anchor:candidate;
            if(attached&&flight>0)end=Vector3.Lerp(anchor,wrist,Mathf.Clamp01(flight*120/Mathf.Max(2,Vector3.Distance(wrist,anchor))));
            float slack=attached?Mathf.Clamp(length-Vector3.Distance(wrist,anchor),0,.8f):0;
            for(int k=0;k<line.positionCount;k++){
                float t=(float)k/(line.positionCount-1);var at=Vector3.Lerp(wrist,end,t)+Vector3.down*(t*(1-t)*slack);
                line.SetPosition(k,at);core.SetPosition(k,at);
            }
            if (attached && tetherArt[hand]?.Show(lockColor, flight > 0, pull, remoteAvatar, hand) == true)
            {
                core.enabled = false;
                line.startColor = new Color(lockColor.r, lockColor.g, lockColor.b, .23f);
                line.endColor = new Color(lockColor.r, lockColor.g, lockColor.b, .40f);
            }
            else tetherArt[hand]?.Hide();
            Vector3 normal=(wrist-end).normalized,right=Vector3.Cross(normal,Vector3.up).normalized;if(right.sqrMagnitude<.1f)right=Vector3.right;
            Ring(ring,end,right,Vector3.Cross(normal,right),player?.16f:aiming?.1f:.065f);
            if(attached&&flight<=0&&slack<.05f&&Time.unscaledTime>nextCreak){nextCreak=Time.unscaledTime+1.4f;creakVoice.transform.position=wrist;audioBank.Play(creakVoice,"creak");}
        }
        public void Jet(Vector3 head,Quaternion rotation,bool active,float power,float fuel,Transform offhand)
        {
            if(!ready)return;
            flame.gameObject.SetActive(active);
            if(active){
                Vector3 forward=Vector3.ProjectOnPlane(rotation*Vector3.forward,Vector3.up);
                Quaternion bodyYaw=forward.sqrMagnitude>.001f?Quaternion.LookRotation(forward,Vector3.up):flame.rotation;
                flame.SetPositionAndRotation(head+bodyYaw*new Vector3(0,-.65f,-.29f),bodyYaw);
                flame.localScale=new Vector3(1,Mathf.Max(.18f,power)*(.90f+.10f*Mathf.Sin(Time.unscaledTime*63)),1);
            }
            jetVoice.transform.position=head;
            if(active&&!jetWas){Cue("ignite",head);audioBank.Play(jetVoice,"thrust-loop");}
            if(active&&jetVoice.clip==null)audioBank.Play(jetVoice,"thrust-loop");
            if(!active)jetVoice.Stop();jetVoice.pitch=.7f+.3f*power;jetVoice.volume=jetGain*power*actorSfx;
            if(active&&power<.5f&&jetWas&&!actorSputtering)Cue("sputter",head);actorSputtering=active&&power<.5f;
            if(fuel<=.2f&&!lowWas)Cue("low-fuel",head);lowWas=fuel<=.2f;jetWas=active;
        }
        public void Hide(){if(!ready)return;foreach(var line in lines)line.enabled=false;foreach(var art in tetherArt)art?.Hide();foreach(var ring in rings)ring.enabled=false;foreach(var core in cores)core.enabled=false;flame.gameObject.SetActive(false);audioBank.Stop();jetWas=actorSputtering=false;}
        void OnDisable(){Hide();}
        void OnDestroy(){StopAllCoroutines();if(audioBank!=null)audioBank.Dispose();if(material!=null)Destroy(material);if(flameMesh!=null)Destroy(flameMesh);}
    }
}
#endif
