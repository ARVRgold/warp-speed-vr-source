#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    public sealed partial class R24VRRevivePaddles
    {
        const float MeterWidth=.29f,MeterHeight=.023f,MeterDepth=.003f;
        Transform meterBacking;
        float displayedCharge,chargeVelocity;

        void ResetMeterCharge(){displayedCharge=chargeVelocity=0;}

        void PresentMeter(Camera head,float dt)
        {
            if(head==null){meter.gameObject.SetActive(false);return;}
            Vector3 forward=Vector3.ProjectOnPlane(head.transform.forward,Vector3.up).normalized;
            if(forward.sqrMagnitude<.5f)forward=Vector3.forward;
            var rotation=Quaternion.LookRotation(forward,Vector3.up);
            meter.SetPositionAndRotation(head.transform.position+rotation*new Vector3(-.05f,-.875f,2),rotation);
            meter.localScale=Vector3.one*2.5f;meter.gameObject.SetActive(true);

            float remaining=PresentedRemaining;
            bool ready=remaining>0;
            float charge=Mathf.Clamp01(PresentedCharge);
            if(ready||charge==0||!SharedTouch)
            {
                displayedCharge=ready?1:charge;chargeVelocity=0;
            }
            else if(dt>0)
            {
                // Health receipts coalesce progress in tenths. Ease between received
                // values; readiness, contact and audio still read the authoritative state.
                displayedCharge=Mathf.SmoothDamp(displayedCharge,charge,ref chargeVelocity,.35f,Mathf.Infinity,dt);
            }

            meterBacking.gameObject.SetActive(!ready);
            fill.gameObject.SetActive(displayedCharge>0);
            fill.localScale=new Vector3(MeterWidth*displayedCharge,MeterHeight,MeterDepth);
            fill.localPosition=new Vector3(-MeterWidth*.5f*(1-displayedCharge),0,ready?0:-MeterDepth);
            fontMaterial.SetTexture("_MainTex",font.material.mainTexture);
            label.text=ready?"READY "+remaining.ToString("F1")+"s":"CHARGE "+Mathf.FloorToInt(displayedCharge*100)+"%";
        }
    }
}
#endif
