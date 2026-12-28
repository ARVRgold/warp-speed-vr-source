#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using UnityEngine.Networking;

namespace Ashfall.Integration.Playable.UI
{
    // Existing audio consumers use these helpers for the shipped clips.
    public static class R25LegacyPack
    {
        public static AudioClip Decoded(UnityWebRequest request) => DownloadHandlerAudioClip.GetContent(request);
        public static AudioClip Resolve(AudioClip clip) => clip;
    }
}
#endif
