#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System.Text;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI.Zine.Editor
{
    /// <summary>
    /// PLAN "How every step is verified" 3 and 4, for any built page or HUD: fails if any visible text has a capital
    /// height under 1.0° from the eye, any pointable zine control is under 3° tall or 6° wide, or any visible renderer
    /// is fully transparent (material tint, property-block tint or every vertex colour at alpha 0). Angles are measured
    /// from the real eye position to each element, so zone distance and parent scale are included.
    /// </summary>
    public static class ZineSizeCheck
    {
        public const float MinTextDegrees = 1.0f, MinTargetHeight = 3.0f, MinTargetWidth = 6.0f;

        /// <summary>Returns the number of failures and appends one line per element checked to <paramref name="report"/>.</summary>
        public static int Check(Transform root, Vector3 eye, StringBuilder report, bool verbose = true)
        {
            int failures = 0, texts = 0, targets = 0, renderers = 0;
            float smallest = float.MaxValue; string smallestName = "";
            foreach (var text in root.GetComponentsInChildren<TMP_Text>(false))
            {
                if (!text.isActiveAndEnabled || string.IsNullOrEmpty(text.text)) continue;
                texts++;
                text.ForceMeshUpdate();
                float d = Vector3.Distance(eye, text.bounds.size.sqrMagnitude > 0f ? text.transform.TransformPoint(text.bounds.center) : text.transform.position);
                float cap = ZineText.CapMetres(text);
                float deg = ZineTheme.Angle(cap, d);
                if (deg < smallest) { smallest = deg; smallestName = Path(text.transform, root); }
                bool bad = deg < MinTextDegrees - .005f;
                if (text.color.a <= 0f) { bad = true; report.AppendLine("FAIL invisible text (alpha 0): " + Path(text.transform, root)); }
                if (bad) failures++;
                if (bad || verbose) report.AppendLine((bad ? "FAIL " : "ok   ") + "text " + deg.ToString("F2") + "° cap " + (cap * 1000f).ToString("F1") + " mm at " + d.ToString("F2") + " m  \"" + Short(text.text) + "\"  " + Path(text.transform, root));
            }
            foreach (var control in root.GetComponentsInChildren<ZineControl>(false))
            {
                if (!control.isActiveAndEnabled) continue;
                targets++;
                var scale = control.transform.lossyScale;
                float d = Vector3.Distance(eye, control.transform.position);
                float h = ZineTheme.Angle(control.Size.y * Mathf.Abs(scale.y), d), w = ZineTheme.Angle(control.Size.x * Mathf.Abs(scale.x), d);
                bool bad = h < MinTargetHeight - .01f || w < MinTargetWidth - .01f;
                if (bad) failures++;
                if (bad || verbose) report.AppendLine((bad ? "FAIL " : "ok   ") + "target " + w.ToString("F1") + "° x " + h.ToString("F1") + "° at " + d.ToString("F2") + " m  " + Path(control.transform, root));
            }
            var block = new MaterialPropertyBlock();
            foreach (var r in root.GetComponentsInChildren<Renderer>(false))
            {
                if (!r.enabled || !r.gameObject.activeInHierarchy || r is ParticleSystemRenderer) continue;
                renderers++;
                string why = null;
                var m = r.sharedMaterial;
                if (m == null) why = "no material";
                else if (!(r.GetComponent<TMP_Text>() != null) && m.HasProperty("_Color") && m.color.a <= 0f) why = "material tint alpha 0";
                if (why == null && r.HasPropertyBlock())
                {
                    r.GetPropertyBlock(block);
                    if (m != null && m.HasProperty("_Color") && !block.isEmpty && block.GetColor("_Color").a <= 0f && block.GetVector("_Color") != Vector4.zero) why = "property-block alpha 0";
                }
                var filter = r.GetComponent<MeshFilter>();
                if (why == null && filter != null && filter.sharedMesh != null && r.GetComponent<TMP_Text>() == null)
                {
                    var colours = filter.sharedMesh.colors;
                    if (colours.Length > 0)
                    {
                        bool any = false;
                        foreach (var c in colours) if (c.a > 0f) { any = true; break; }
                        if (!any) why = "every vertex colour alpha 0";
                    }
                }
                if (why != null) { failures++; report.AppendLine("FAIL invisible geometry (" + why + "): " + Path(r.transform, root)); }
            }
            report.AppendLine("Size check " + root.name + ": " + texts + " texts (smallest " + (texts > 0 ? smallest.ToString("F2") + "° " + smallestName : "-") + "), " + targets + " targets, " + renderers + " renderers, " + failures + " failures -> " + (failures == 0 ? "PASS" : "FAIL"));
            return failures;
        }

        static string Short(string s) { s = s.Replace('\n', ' '); return s.Length > 40 ? s.Substring(0, 37) + "..." : s; }

        static string Path(Transform t, Transform root)
        {
            var b = new StringBuilder(t.name);
            for (var p = t.parent; p != null && p != root.parent; p = p.parent) b.Insert(0, p.name + "/");
            return b.ToString();
        }
    }
}
#endif
