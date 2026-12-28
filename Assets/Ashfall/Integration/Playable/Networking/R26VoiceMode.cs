#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;

namespace Ashfall.Integration.Playable.Networking
{
    // Unity PlayerPrefs persistence for R26VoiceSettings (Unity-free core lives in R26VoiceCodec.cs).
    public static partial class R26VoiceSettings
    {
        const string ModeKey = "openpop.voice.mode.v2"; // v2, 0.5.3: EVERYONE is the default, a stored PROXIMITY from before does not count
        const string RangeKey = "openpop.voice.range.v1";

        static bool loaded;
        static R26VoiceChatMode mode = R26VoiceChatMode.Everyone;
        static float proximityRange = DefaultRange;
        static bool dirty;
        static float nextSaveTime;

        public static event Action Changed;

        public static R26VoiceChatMode Mode
        {
            get { EnsureLoaded(); return mode; }
        }

        public static float ProximityRange
        {
            get { EnsureLoaded(); return proximityRange; }
        }

        public static void SetMode(R26VoiceChatMode next)
        {
            EnsureLoaded();
            if (mode == next) return;
            mode = next;
            SaveNow();
            var handler = Changed;
            if (handler != null) handler();
        }

        public static void CycleMode()
        {
            SetMode(NextMode(Mode));
        }

        public static void SetRange(float metres, bool deferSave = false)
        {
            EnsureLoaded();
            float clamped = ClampRange(metres);
            if (Math.Abs(clamped - proximityRange) < 0.01f) return;
            proximityRange = clamped;
            if (deferSave)
            {
                dirty = true;
                if (Time.unscaledTime >= nextSaveTime)
                {
                    SaveNow();
                    nextSaveTime = Time.unscaledTime + 0.1f;
                }
            }
            else
            {
                SaveNow();
            }
            var handler = Changed;
            if (handler != null) handler();
        }

        public static void Flush()
        {
            if (dirty) SaveNow();
        }

        static void EnsureLoaded()
        {
            if (loaded) return;
            loaded = true;
            try
            {
                mode = ClampMode(PlayerPrefs.GetInt(ModeKey, (int)R26VoiceChatMode.Everyone));
                proximityRange = ClampRange(PlayerPrefs.GetFloat(RangeKey, DefaultRange));
            }
            catch (PlayerPrefsException)
            {
                mode = R26VoiceChatMode.Everyone;
                proximityRange = DefaultRange;
            }
        }

        static void SaveNow()
        {
            dirty = false;
            try
            {
                PlayerPrefs.SetInt(ModeKey, (int)mode);
                PlayerPrefs.SetFloat(RangeKey, proximityRange);
                PlayerPrefs.Save();
            }
            catch (PlayerPrefsException) { }
        }
    }
}
#endif
