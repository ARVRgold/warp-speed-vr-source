#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// The band learns from your races (0.3.1). Inside a race rivals follow the pace you show; between races this number moves
    /// by a percent or three, so somebody who wins by a street meets a faster band next time, and somebody who comes in last
    /// a kinder one. Only offline races count; saved on this headset.
    /// </summary>
    public static class RaceForm
    {
        const string Key = "speed.race.form";
        public const float Low = -.07f, High = .10f;
        static bool loaded; static float form;
        public static float Value { get { if (!loaded) { loaded = true; form = Mathf.Clamp(PlayerPrefs.GetFloat(Key, 0), Low, High); } return form; } }

        /// <summary>lead: metres to the best rival when you crossed the line (negative: how far they were ahead). Returns the change.</summary>
        public static float After(int place, float lead)
        {
            float step = place == 1 ? .004f + .026f * Mathf.Clamp01((lead - 40) / 260) : place == 2 ? -.002f : place == 3 ? -.008f : place == 4 ? -.016f : -.026f;
            // A close race is what we want: a photo finish changes nothing.
            if (Mathf.Abs(lead) < 40) step *= .25f;
            return step;
        }

        public static float Book(int place, float lead)
        {
            float before = Value; form = Mathf.Clamp(before + After(place, lead), Low, High);
            PlayerPrefs.SetFloat(Key, form); PlayerPrefs.Save();
            return form - before;
        }
#if UNITY_EDITOR
        /// <summary>Smokes: a fixed value, not saved.</summary>
        public static void Test(float value) { loaded = true; form = value; }
#endif
    }
}
#endif
