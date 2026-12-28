#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// A strip of tape over something you should go to: a word and how far it is, the same size near and far, seen through walls.
    /// It steps out of the way when you are close.
    /// </summary>
    public sealed class SpeedMark : MonoBehaviour
    {
        const float D = .01745f; TextMeshPro word, far; Transform tape, tick; int shown = -1; string said; float grow;
        internal static SpeedMark Create(Transform parent, string name, Color ink)
        {
            var m = new GameObject("Mark " + name).AddComponent<SpeedMark>(); m.transform.SetParent(parent, false); m.Build(ink); m.Say(name); return m;
        }
        void Build(Color ink)
        {
            tape = TornMesh.Attach(transform, "Tape", TornMesh.Get(new Vector2(6f * D, 2.0f * D), 17, ZineEdge.Tape, ink), ZineMaterials.HudTape, 0f, 1).transform;
            word = ZineText.Create(transform, "Word", "", ZineFont.Anton, 1.1f, 1f, ZineTheme.Toner, 12f * D, TextAlignmentOptions.Center, false, 0f, true); word.transform.localPosition = new Vector3(0f, 0f, -.001f);
            far = ZineText.Create(transform, "Far", "", ZineFont.BarlowBold, .95f, 1f, ZineTheme.PaperShown, 8f * D, TextAlignmentOptions.Center, false, 0f, true); far.transform.localPosition = new Vector3(0f, -1.85f * D, -.001f);
            tick = TornMesh.Attach(transform, "Tick", TornMesh.Get(new Vector2(.9f * D, .9f * D), 5, ZineEdge.Torn, ink), ZineMaterials.HudTape, 0f, 1).transform; tick.localPosition = new Vector3(0f, -3.2f * D, 0f); tick.localRotation = Quaternion.Euler(0f, 0f, 45f); word.renderer.sortingOrder = far.renderer.sortingOrder = 3; foreach (var r in GetComponentsInChildren<Renderer>(true)) r.gameObject.layer = 0;
        }
        internal void Say(string value) { if (value == said) return; said = value; ZineText.Set(word, value); tape.localScale = new Vector3(Mathf.Clamp((value.Length * .72f + 1.4f) / 6f, .35f, 2.4f), 1f, 1f); }
        /// <summary>Once a frame: over is the point it hangs above.</summary>
        internal void Step(Vector3 over, Transform eye, float hideWithin = 9f)
        {
            Vector3 d = over - eye.position; float m = d.magnitude; grow = Mathf.MoveTowards(grow, m > hideWithin && !ZineHudBand.SlamCovers(eye, d) ? 1f : 0f, Time.deltaTime * 5f); bool on = grow > .01f; for (int i = 0; i < transform.childCount; i++) { var c = transform.GetChild(i).gameObject; if (c.activeSelf != on) c.SetActive(on); } if (!on) return;
            // Far things are drawn at 60 m: beyond that only the angle matters.
            float at = Mathf.Clamp(m, 1.5f, 60f); transform.position = eye.position + d / Mathf.Max(.01f, m) * at + Vector3.up * (at * 3.6f * D); transform.rotation = Quaternion.LookRotation(d.sqrMagnitude > .01f ? d : Vector3.forward, Vector3.up); transform.localScale = Vector3.one * at * grow;
            int whole = m < 100f ? Mathf.RoundToInt(m) : Mathf.RoundToInt(m / 5f) * 5; if (whole != shown) { shown = whole; ZineText.Set(far, whole + " m"); }
        }
    }
}
#endif
