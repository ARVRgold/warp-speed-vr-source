#if UNITY_6000_0_OR_NEWER
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI.Zine
{
    /// <summary>A strip of tape with a word on it, stuck to a thing in the world (a handlebar, a hatch): it turns to whoever looks at it,
    /// and what stands in front of it hides it.</summary>
    public sealed class ZineTag : MonoBehaviour
    {
        const float Reading = 1.7f; TextMeshPro word; Transform tape; string said;

        public static ZineTag Create(Transform parent, Vector3 at, string text)
        {
            var t = new GameObject("Tag " + text).AddComponent<ZineTag>(); t.transform.SetParent(parent, false); t.transform.localPosition = at; t.Build(); t.Say(text); return t;
        }

        void Build()
        {
            tape = TornMesh.Attach(transform, "Tape", TornMesh.Get(new Vector2(.20f, .066f), 23, ZineEdge.Tape, ZineTheme.MaskTapeShown), ZineMaterials.World, 0f, 1).transform;
            word = ZineText.Create(transform, "Word", "", ZineFont.Anton, 1.15f, Reading, ZineTheme.Toner, 1.2f, TextAlignmentOptions.Center); word.transform.localPosition = new Vector3(0f, 0f, -.004f);
            foreach (var r in GetComponentsInChildren<Renderer>(true)) r.gameObject.layer = 0;
        }

        public void Say(string value)
        {
            if (value == said || value == null) return; said = value; ZineText.Set(word, value);
            tape.localScale = new Vector3(Mathf.Clamp((word.GetPreferredValues(value).x + .05f) / .20f, .4f, 5f), 1f, 1f);
        }

        void LateUpdate()
        {
            var camera = R26PhysicsScratch.MainCamera; if (camera == null) return;
            Vector3 d = transform.position - camera.transform.position; if (d.sqrMagnitude > .01f) transform.rotation = Quaternion.LookRotation(d, Vector3.up);
        }
    }
}
#endif
