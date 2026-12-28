#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        Transform warningCircle;
        Mesh warningDiskMesh;
        long warningEpoch=-1;
        int lastWarningSecond=-1;
        float warningAt=-100;
        AudioSource warningVoice;
        AudioClip warningTone;
        static readonly Color WarningRed=new Color(1f,.23f,.25f,1f);

        void ClearRoundFeedbackVisuals()
        {
            if(warningDiskMesh!=null)Destroy(warningDiskMesh);
            warningDiskMesh=null;warningCircle=null;
        }
        public void SetRoundFeedback(long epoch,int seconds,bool audible)
        {
            if(warningEpoch!=epoch||seconds<0){warningEpoch=epoch;lastWarningSecond=-1;warningAt=-100;}
            bool play=Page==R23UiPage.Playing&&compactMatchState!=null&&compactMatchState.Visible;
            if(play&&seconds>=1&&seconds!=lastWarningSecond){
                bool minute=seconds==60||lastWarningSecond>60&&seconds<60;
                bool halfMinute=seconds==30||lastWarningSecond>30&&seconds<30;
                if(minute||halfMinute||seconds<=10){warningAt=Time.unscaledTime;if(audible)PlayRoundWarning(seconds);}
                lastWarningSecond=seconds;
            }
            bool timerWarning=play&&seconds>=1&&seconds<=60;
            if(hudBand!=null)hudBand.SetClockWarning(timerWarning?(seconds<=10?seconds.ToString():string.Format("{0}:{1:00}",seconds/60,seconds%60)):null);
            if(compactClockText!=null){
                compactClockText.color=timerWarning?WarningRed:Hex(R25Theme.Text);
                compactPersonalText.gameObject.SetActive(timerWarning&&compactMatchState.Personal.Length>0);
                if(timerWarning){
                    string digits=seconds<=10?seconds.ToString():string.Format("{0}:{1:00}",seconds/60,seconds%60);
                    if(compactClockText.text!=digits){compactClockText.text=digits;FitText(compactClockLabel);}
                    if(warningCircle==null)BuildWarningCircle();
                    float elapsed=Time.unscaledTime-warningAt;
                    bool pulse=elapsed<.8f;
                    warningCircle.gameObject.SetActive(pulse);
                    if(pulse){
                        Vector3 at=compactClockText.transform.localPosition;at.y=compactClockLabel.TargetY;at.z+=.002f;warningCircle.localPosition=at;
                        warningCircle.localScale=Vector3.one*(.032f+.016f*Mathf.Sin(Mathf.PI*elapsed/.8f));
                    }
                }else if(warningCircle!=null)warningCircle.gameObject.SetActive(false);
            }
        }
        void BuildWarningCircle()
        {
            warningCircle=Child(compactMatchHud,"Round timer pulse");
            warningDiskMesh=new Mesh {name="Round timer pulse circle"};
            const int sides=48;
            var vertices=new Vector3[sides+1];var indices=new int[sides*3];var colors=new Color[sides+1];
            colors[0]=new Color(.35f,.015f,.025f,.94f);
            for(int i=0;i<sides;i++){
                float angle=2*Mathf.PI*i/sides;
                vertices[i+1]=new Vector3(Mathf.Cos(angle)*.5f,Mathf.Sin(angle)*.5f,0);
                indices[i*3]=0;indices[i*3+1]=(i+1)%sides+1;indices[i*3+2]=i+1;
                colors[i+1]=colors[0];
            }
            warningDiskMesh.vertices=vertices;warningDiskMesh.triangles=indices;warningDiskMesh.colors=colors;
            warningCircle.gameObject.AddComponent<MeshFilter>().sharedMesh=warningDiskMesh;
            var renderer=warningCircle.gameObject.AddComponent<MeshRenderer>();renderer.sharedMaterial=flatMaterial;renderer.sortingOrder=5;
        }
        void PlayRoundWarning(int seconds)
        {
            if(Settings.SfxVolume<=0)return;
            if(warningVoice==null){
                var node=Child(transform,"Round timer audio cue").gameObject;
                warningVoice=node.AddComponent<AudioSource>();warningVoice.playOnAwake=false;warningVoice.spatialBlend=0;
                const int rate=22050;
                var samples=new float[rate/6];
                for(int i=0;i<samples.Length;i++){
                    float position=i/(float)samples.Length;
                    samples[i]=.28f*Mathf.Sin(2*Mathf.PI*660*i/rate)*Mathf.Min(1,position*25)*Mathf.Pow(1-position,2);
                }
                warningTone=AudioClip.Create("Round timer warning",samples.Length,1,rate,false);
                warningTone.SetData(samples,0);warningVoice.clip=warningTone;
            }
            warningVoice.pitch=seconds<=10?1.16f:1f;
            warningVoice.volume=R23MenuAudioEdges.Gain(Settings.SfxVolume);
            warningVoice.Play();
        }
    }
}
#endif
