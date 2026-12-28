#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    // Flattened pickup and remote models keep their own renderers after the held weapon changes.
    internal sealed class R243WeaponArtCopy : MonoBehaviour
    {
        struct Rim { public MeshFilter source, overlay; public MeshRenderer surface, renderer; }
        readonly List<MeshRenderer> fallbackHousings=new List<MeshRenderer>();
        readonly List<Rim> rims=new List<Rim>();
        string profile;
        bool physicalRight,useDefault,scalePack;
        internal static void BindRightHand(Transform copy,string profile)
        {
            if(profile!="uzis" && profile!="matadors")return;
            var state=For(copy,profile);state.physicalRight=true;state.Refresh();
        }

        internal static R243WeaponArtCopy For(Transform copy,string profile,bool useDefault=false,bool scalePack=false)
        {
            var state=copy.GetComponent<R243WeaponArtCopy>();
            if(state!=null){if(scalePack)state.scalePack=true;return state;}
            state=copy.gameObject.AddComponent<R243WeaponArtCopy>();
            state.profile=profile;state.useDefault=useDefault;state.scalePack=scalePack;
            R26WeaponSkins.Changed+=state.Refresh;
            R26WeaponSkins.ImportedArtReady+=state.ArtReady;
            return state;
        }
        internal void AddHousing(MeshRenderer part){fallbackHousings.Add(part);}
        internal void AddRim(MeshFilter source,MeshRenderer surface,MeshFilter overlay,MeshRenderer renderer)
        {rims.Add(new Rim{source=source,surface=surface,overlay=overlay,renderer=renderer});}
        void ArtReady(string id){if(id==profile)Refresh();}
        internal void Refresh()
        {
            if(physicalRight || scalePack){
                float s=scalePack?R26WeaponSkins.ActiveScaleMultiplier(profile,useDefault):1f;
                transform.localScale=new Vector3(s,s,s);
            }
            if(fallbackHousings.Count>0){
                bool hidden=R26WeaponSkins.ActiveImportedWindow(profile,out _,out _,useDefault) && !R26WeaponSkins.ImportedIronLine(profile,useDefault);
                foreach(var housing in fallbackHousings)housing.forceRenderingOff=hidden;
            }
            foreach(var rim in rims){
                rim.overlay.sharedMesh=rim.source.sharedMesh;
                rim.renderer.forceRenderingOff=rim.surface.forceRenderingOff;
            }
        }
        void OnDestroy(){R26WeaponSkins.Changed-=Refresh;R26WeaponSkins.ImportedArtReady-=ArtReady;}
    }
}
#endif
