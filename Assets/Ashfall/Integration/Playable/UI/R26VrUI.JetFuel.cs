#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        R23VRRig fuelRig;
        Transform sprintIcon,jetpackIcon;

        void UpdateSprintOrJetFuel(R23HudSnapshot value)
        {
            if(staminaFill==null)return;
            if(fuelRig==null&&view!=null)fuelRig=view.GetComponentInParent<R23VRRig>();
            bool fuel=fuelRig!=null&&fuelRig.ShowJetpackFuel;
            float sprint=value.MaxStamina>0?Mathf.Clamp01(Mathf.Max(0,value.Stamina)/value.MaxStamina):0;
            SetBar(staminaFill,fuel?fuelRig.JetpackFuel:sprint,.29f);
            if(staminaGroup==null)return;
            if(fuel&&(jetpackIcon==null||jetpackIcon.parent!=staminaGroup))BuildJetpackIcon();
            if(sprintIcon!=null)sprintIcon.gameObject.SetActive(!fuel);
            if(jetpackIcon!=null)jetpackIcon.gameObject.SetActive(fuel);
            if(fuel)staminaGroup.gameObject.SetActive(true);
        }

        void BuildJetpackIcon()
        {
            sprintIcon=staminaGroup.Find("Source icon sprint_r4");
            jetpackIcon=Child(staminaGroup,"Jetpack fuel icon");
            jetpackIcon.localPosition=new Vector3(-.177f,-.477f,.794f);
            Color shell=new Color(.95f,.98f,1),exhaust=new Color(.21f,.81f,1);
            JetFuelIconPart("Pack",0,.001f,.006f,.012f,shell);
            for(int side=-1;side<=1;side+=2){
                JetFuelIconPart("Thruster",side*.005f,.0008f,.003f,.008f,shell);
                JetFuelIconPart("Exhaust",side*.005f,-.0054f,.0022f,.0036f,exhaust).localRotation=Quaternion.Euler(0,0,-side*15);
            }
        }

        Transform JetFuelIconPart(string label,float x,float y,float width,float height,Color color)
        {
            var part=Quad(jetpackIcon,label,new Vector3(x,y,0),new Vector2(width,height),color);
            part.GetComponent<Renderer>().sortingOrder=30;
            return part;
        }
    }
}
#endif
