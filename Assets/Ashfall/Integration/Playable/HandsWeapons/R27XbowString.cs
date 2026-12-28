#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using Ashfall.Modules.WeaponHandling;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    // Warp Speed 0.2.0 NIGHTJAR (xbow): the string reads drawn while the crossbow is cocked and at rest after the shot.
    // The own art carries two string parts: "StringRest/" (straight between the limb tips) and "StringDrawn/" (the V
    // back to the latch). Ready shows the drawn string; while the T-bar slide is pulled back (NeedsRack) the drawn string
    // is scaled in z about its front (the tip line) by BoltTravel / .09, so its apex rides back to the latch; otherwise
    // the rest string shows. The P90 stand-in art has neither part, so this does nothing until the own art is in.
    // Disabled renderers are skipped by the dropped-weapon copy, so a dropped crossbow keeps the string it had.
    public sealed partial class R23HandsWeapons
    {
        Transform xbowStringModel;MeshRenderer xbowStringRest,xbowStringDrawn;Vector3 xbowDrawnHome;float xbowDrawnFront,xbowStringScanAt;
        void PresentXbowString(int index,HandlingSnapshot state)
        {
            var model=weaponModels[index];
            if(model==null)return;
            if(xbowStringModel!=model||xbowStringRest==null||xbowStringDrawn==null)
            {
                if(xbowStringModel==model&&Time.unscaledTime<xbowStringScanAt)return;
                xbowStringModel=model;xbowStringRest=null;xbowStringDrawn=null;xbowStringScanAt=Time.unscaledTime+.5f;
                foreach(var renderer in model.GetComponentsInChildren<MeshRenderer>(true))
                {
                    if(renderer.name.StartsWith("StringRest/",System.StringComparison.Ordinal))xbowStringRest=renderer;
                    else if(renderer.name.StartsWith("StringDrawn/",System.StringComparison.Ordinal))xbowStringDrawn=renderer;
                }
                if(xbowStringRest==null||xbowStringDrawn==null)return;
                var mesh=xbowStringDrawn.GetComponent<MeshFilter>();
                xbowDrawnHome=xbowStringDrawn.transform.localPosition;
                xbowDrawnFront=mesh!=null&&mesh.sharedMesh!=null?mesh.sharedMesh.bounds.max.z:0f;
            }
            float f=state.Phase==ReloadPhase.Ready?1f:state.Phase==ReloadPhase.NeedsRack?Mathf.Clamp01(state.BoltTravel/.09f):0f;
            bool drawn=f>.02f;
            xbowStringRest.enabled=!drawn;xbowStringDrawn.enabled=drawn;
            var t=xbowStringDrawn.transform;
            t.localScale=new Vector3(1f,1f,drawn?f:1f);
            t.localPosition=xbowDrawnHome+new Vector3(0f,0f,drawn?(1f-f)*xbowDrawnFront:0f);
        }
    }
}
#endif
