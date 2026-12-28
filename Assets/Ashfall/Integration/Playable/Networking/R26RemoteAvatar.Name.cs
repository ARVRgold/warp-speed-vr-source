#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable.Networking
{
    // HOSTSET NAME-INSTANT: replace the name tag text in place. PresentRemoteLifeAndWeapon shows liveName.
    public sealed partial class R24LanRemoteAvatar
    {
        internal void SetDisplayName(string name)
        {
            if(string.IsNullOrEmpty(name)||nameTag==null)return;
            if(remoteName==null)remoteName=nameTag.GetComponent<TextMesh>();if(remoteName==null)return;
            liveName=name;if(!Away&&remoteName.text!=name)remoteName.text=name;
        }
    }
}
#endif
