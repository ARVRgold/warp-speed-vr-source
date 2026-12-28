#if UNITY_6000_0_OR_NEWER
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI.Zine
{
    /// <summary>Toner rubber stamp for state: DONE, IN, MVP, WEARING, ON. A double-ruled box with the word, rotated a few
    /// degrees, slightly uneven ink. Not pointable.</summary>
    public sealed class ZineStamp : MonoBehaviour
    {
        TextMeshPro word;
        Vector2 box;
        public Vector2 Box { get { return box; } }
        public string Text { get { return word == null ? "" : word.text; } }

        public static ZineStamp Create(Transform parent, string text, ZineZone zone, float capDegrees, int seed = 1, Color? ink = null)
        {
            return Build(parent, text, zone, capDegrees, seed, ink, false);
        }

        /// <summary>The same stamp on a torn scrap of bright paper: for words that lie across a picture.</summary>
        public static ZineStamp CreateScrap(Transform parent, string text, ZineZone zone, float capDegrees, int seed = 1, Color? ink = null)
        {
            var s = Build(parent, text, zone, capDegrees, seed, ink ?? ZineTheme.StampRed, false);
            float edge = ZineTheme.Deg(capDegrees * .42f, ZineTheme.Distance(zone));
            var paper = TornMesh.Attach(s.transform, "Scrap", TornMesh.Get(s.box + Vector2.one * edge * 2f, seed + 900, ZineEdge.Torn, ZineTheme.Paper), ZineMaterials.World, .0008f, 4);
            paper.transform.localPosition = new Vector3(0, 0, .0008f);
            return s;
        }

        /// <summary>Compact level stamp sized to fit inside a reserved card status gutter without overlapping adjacent art.</summary>
        public static ZineStamp CreateCompact(Transform parent, string text, ZineZone zone, float capDegrees, int seed = 1, Color? ink = null)
        {
            return Build(parent, text, zone, capDegrees, seed, ink, true);
        }

        static ZineStamp Build(Transform parent, string text, ZineZone zone, float capDegrees, int seed, Color? ink, bool compact)
        {
            var go = new GameObject("Stamp " + text);
            go.layer = parent.gameObject.layer;
            go.transform.SetParent(parent, false);
            var s = go.AddComponent<ZineStamp>();
            float d = ZineTheme.Distance(zone);
            Color colour = ink ?? ZineTheme.Toner;
            s.word = ZineText.Create(go.transform, "Word", text, ZineFont.Anton, capDegrees, d, colour, 1f);
            s.word.ForceMeshUpdate();
            float padX = ZineTheme.Deg(capDegrees * (compact ? .65f : .9f), d);
            float h = compact
                ? ZineTheme.Deg(capDegrees * 1.34f, d)
                : Mathf.Max(ZineTheme.Deg(capDegrees * 1.75f, d), s.word.rectTransform.sizeDelta.y);
            float w = s.word.preferredWidth + padX;
            if (compact)
            {
                s.word.overflowMode = TextOverflowModes.Overflow;
                s.word.rectTransform.sizeDelta = new Vector2(w, Mathf.Max(h, s.word.preferredHeight * 1.15f));
            }
            else s.word.rectTransform.sizeDelta = new Vector2(w, h);
            s.box = new Vector2(w, h);
            float rule = ZineTheme.Deg(capDegrees * .085f, d);
            // Two rules each side: the classic stamp box.
            Rule(go.transform, new Vector2(w, rule), new Vector3(0, h * .5f, 0), colour);
            Rule(go.transform, new Vector2(w, rule), new Vector3(0, -h * .5f, 0), colour);
            Rule(go.transform, new Vector2(rule, h), new Vector3(w * .5f, 0, 0), colour);
            Rule(go.transform, new Vector2(rule, h), new Vector3(-w * .5f, 0, 0), colour);
            if (!compact)
            {
                Rule(go.transform, new Vector2(w - rule * 4f, rule * .6f), new Vector3(0, h * .5f - rule * 2.2f, 0), colour);
                Rule(go.transform, new Vector2(w - rule * 4f, rule * .6f), new Vector3(0, -h * .5f + rule * 2.2f, 0), colour);
                var rng = new System.Random(seed);
                go.transform.localRotation = Quaternion.Euler(0, 0, -4f - (float)rng.NextDouble() * 5f);
            }
            return s;
        }

        static void Rule(Transform parent, Vector2 size, Vector3 at, Color colour)
        {
            var r = TornMesh.Attach(parent, "Rule", TornMesh.Get(size, 0, ZineEdge.Clean, colour), ZineMaterials.World, 0f, 5);
            r.transform.localPosition = at;
        }

        public void SetText(string value) { ZineText.Set(word, value); }
    }
}
#endif
