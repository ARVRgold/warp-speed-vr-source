#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Builder
{
    // r24 BUILDER: what the player sees on their hands while editing.
    //   - the pointer beam, coloured by what the trigger will do;
    //   - a two-line label over the pointing hand (the action, then a size / angle / status read-out);
    //   - a card over the other hand listing what every button does right now, with the held modifier lit.
    // The menu font and its always-on-top material are reused, so the text matches the rest of the game.
    public sealed class R26BuilderHud : MonoBehaviour
    {
        const int Rows = 10; const float RowPitch = .0128f, CardWidth = .215f;
        // 0.2.0 PLAN step 10 (DESIGN: "current tool in the HAND zone"): the tool name sits on a masking-tape tag over the pointing hand, in toner,
        // with a chip in the beam's colour at its left (colour confirms, the words carry it); the button card is paper with toner type and the
        // held modifier's row in pink. Opaque everywhere (no see-through card).
        static readonly Color Ink = UI.Zine.ZineTheme.Toner, Dim = Color.Lerp(UI.Zine.ZineTheme.Toner, UI.Zine.ZineTheme.PaperShown, .45f), Lit = UI.Zine.ZineTheme.Pink, Card = UI.Zine.ZineTheme.PaperShown, Tape = UI.Zine.ZineTheme.MaskTapeShown;
        Transform toolTag, toolChip; Mesh tagMesh, chipMesh; string tagFor; Color chipColor = Color.clear;

        Transform head, toolAnchor, offAnchor, root, toolLabel, legend; Font font; Material fontMaterial, lineMaterial; Mesh cardMesh;
        LineRenderer laser; TextMesh toolTitle, toolDetail; readonly TextMesh[] keys = new TextMesh[Rows], values = new TextMesh[Rows];
        Vector3 laserLocalStart; bool laserOn, labelOn, legendOn; int litRow = -2;

        public void Initialize(Font menuFont, Material menuFontMaterial, Material lines, Transform headPose)
        {
            if (menuFont == null || menuFontMaterial == null || lines == null || headPose == null) throw new ArgumentNullException("menuFont");
            font = menuFont; fontMaterial = menuFontMaterial; lineMaterial = lines; head = headPose;
            root = new GameObject("R26 builder hand HUD").transform; root.SetParent(transform, false);
            var beam = new GameObject("R26 builder pointer beam"); beam.layer = 5; beam.transform.SetParent(root, false);
            laser = beam.AddComponent<LineRenderer>(); laser.sharedMaterial = lineMaterial; laser.useWorldSpace = true; laser.positionCount = 2; laser.startWidth = .004f; laser.endWidth = .0022f;
            laser.shadowCastingMode = ShadowCastingMode.Off; laser.receiveShadows = false; laser.sortingOrder = 121; laser.enabled = false;
            toolLabel = Node("R26 builder tool label", root);
            toolTitle = Text(toolLabel, new Vector3(0, .012f, 0), .0125f, TextAnchor.MiddleCenter); toolDetail = Text(toolLabel, new Vector3(0, -.006f, 0), .0068f, TextAnchor.MiddleCenter); toolDetail.color = Ink;
            toolTag = Flat("Tool tag", toolLabel, Tape, out tagMesh, 100, .002f); toolChip = Flat("Tool colour chip", toolLabel, Color.white, out chipMesh, 101, .001f);
            legend = Node("R26 builder button card", root); float height = Rows * RowPitch + .012f;
            cardMesh = new Mesh { name = "R26 builder card", hideFlags = HideFlags.DontSave };
            cardMesh.vertices = new[] { new Vector3(-CardWidth * .5f, -height * .5f, 0), new Vector3(CardWidth * .5f, -height * .5f, 0), new Vector3(CardWidth * .5f, height * .5f, 0), new Vector3(-CardWidth * .5f, height * .5f, 0) };
            cardMesh.uv = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) }; cardMesh.colors = new[] { Card, Card, Card, Card }; cardMesh.triangles = new[] { 0, 2, 1, 0, 3, 2 };
            var back = Node("Card", legend); back.localPosition = new Vector3(0, 0, .002f); back.gameObject.AddComponent<MeshFilter>().sharedMesh = cardMesh;
            var backRenderer = back.gameObject.AddComponent<MeshRenderer>(); backRenderer.sharedMaterial = lineMaterial; backRenderer.sortingOrder = 100; backRenderer.shadowCastingMode = ShadowCastingMode.Off; backRenderer.receiveShadows = false;
            for (int i = 0; i < Rows; i++)
            {
                float y = height * .5f - .006f - RowPitch * (i + .5f);
                keys[i] = Text(legend, new Vector3(-CardWidth * .5f + .008f, y, 0), .0066f, TextAnchor.MiddleLeft); values[i] = Text(legend, new Vector3(-CardWidth * .5f + .062f, y, 0), .0066f, TextAnchor.MiddleLeft);
            }
            HideAll(); Application.onBeforeRender += Reposition;
        }
        // A unit quad scaled to size later, vertex-coloured, drawn with the beam's material just under the text.
        Transform Flat(string name, Transform parent, Color colour, out Mesh mesh, int order, float z)
        {
            mesh = new Mesh { name = "R26 builder " + name, hideFlags = HideFlags.DontSave };
            mesh.vertices = new[] { new Vector3(-.5f, -.5f, 0), new Vector3(.5f, -.5f, 0), new Vector3(.5f, .5f, 0), new Vector3(-.5f, .5f, 0) };
            mesh.uv = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) }; mesh.colors = new[] { colour, colour, colour, colour }; mesh.triangles = new[] { 0, 2, 1, 0, 3, 2 };
            var node = Node(name, parent); node.localPosition = new Vector3(0, 0, z); node.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = node.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = lineMaterial; r.sortingOrder = order; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false;
            return node;
        }
        static Transform Node(string name, Transform parent) { var t = new GameObject(name).transform; t.gameObject.layer = 5; t.SetParent(parent, false); return t; }
        TextMesh Text(Transform parent, Vector3 at, float capitalHeight, TextAnchor anchor)
        {
            var t = Node("Label", parent); t.localPosition = at; var text = t.gameObject.AddComponent<TextMesh>();
            text.font = font; text.fontSize = 96; text.characterSize = 1; text.anchor = anchor; text.alignment = anchor == TextAnchor.MiddleCenter ? TextAlignment.Center : TextAlignment.Left; text.richText = false; text.color = Ink; text.text = "";
            // TextMesh draws 0.1 units per font pixel; capitals are about 0.72 of the em.
            t.localScale = Vector3.one * (capitalHeight / (.72f * 9.6f));
            var renderer = t.GetComponent<MeshRenderer>(); renderer.sharedMaterial = fontMaterial; renderer.sortingOrder = 122; renderer.shadowCastingMode = ShadowCastingMode.Off; renderer.receiveShadows = false;
            return text;
        }
        static void Put(TextMesh text, string value) { if (value == null) value = ""; if (text.text != value) text.text = value; }

        // The tracked controllers, so the HUD can follow the fresh render-time poses.
        public void SetAnchors(Transform tool, Transform off) { toolAnchor = tool; offAnchor = off; }
        public void SetLaser(bool on, Vector3 from, Vector3 to, Color color)
        {
            laserOn = on; laser.enabled = on; if (!on) return;
            laserLocalStart = toolAnchor == null ? from : toolAnchor.InverseTransformPoint(from);
            laser.startColor = color; laser.endColor = new Color(color.r, color.g, color.b, .55f); laser.SetPosition(0, from); laser.SetPosition(1, to);
        }
        public void SetToolLabel(Vector3 at, string title, string detail, Color color)
        {
            labelOn = true; if (!toolLabel.gameObject.activeSelf) toolLabel.gameObject.SetActive(true);
            Put(toolTitle, title); Put(toolDetail, detail); toolTitle.color = Ink; Face(toolLabel, at + Vector3.up * .085f);
            string key = title + "\n" + detail;
            if (key != tagFor)
            {
                // Width from the text lengths (capitals .0125 / .0068 high), plus room for the chip on the left.
                tagFor = key; float w = Mathf.Max((title ?? "").Length * .0098f, (detail ?? "").Length * .0055f, .06f) + .04f;
                toolTag.localPosition = new Vector3(0, .005f, .002f); toolTag.localScale = new Vector3(w, .040f, 1);
                toolChip.localPosition = new Vector3(-w * .5f + .011f, .012f, .001f); toolChip.localScale = new Vector3(.012f, .012f, 1);
            }
            if (color != chipColor) { chipColor = color; var c = new Color(color.r, color.g, color.b, 1); chipMesh.colors = new[] { c, c, c, c }; }
        }
        public void SetLegend(bool on, Vector3 at, string[] keyText, string[] valueText, int highlight)
        {
            legendOn = on; if (legend.gameObject.activeSelf != on) legend.gameObject.SetActive(on); if (!on) return;
            for (int i = 0; i < Rows; i++) { Put(keys[i], keyText[i]); Put(values[i], valueText[i]); }
            if (highlight != litRow) { litRow = highlight; for (int i = 0; i < Rows; i++) { keys[i].color = i == highlight ? Lit : Dim; values[i].color = i == highlight ? Lit : Ink; } }
            Face(legend, at + Vector3.up * .13f);
        }
        void Face(Transform node, Vector3 at)
        {
            Vector3 away = at - head.position; if (away.sqrMagnitude < .0001f) away = head.forward;
            node.SetPositionAndRotation(at, Quaternion.LookRotation(away, head.up));   // upright in the player's view, wherever they look
        }
        public void HideAll()
        {
            laserOn = labelOn = legendOn = false; if (laser != null) laser.enabled = false;
            if (toolLabel != null) toolLabel.gameObject.SetActive(false); if (legend != null) legend.gameObject.SetActive(false);
        }
        // Controllers are re-posed just before rendering; keep the beam and the labels on them.
        void Reposition()
        {
            if (!isActiveAndEnabled || head == null) return;
            if (laserOn && toolAnchor != null) laser.SetPosition(0, toolAnchor.TransformPoint(laserLocalStart));
            if (labelOn && toolAnchor != null) Face(toolLabel, toolAnchor.position + Vector3.up * .085f);
            if (legendOn && offAnchor != null) Face(legend, offAnchor.position + Vector3.up * .13f);
        }
        void OnDestroy()
        {
            Application.onBeforeRender -= Reposition; if (cardMesh != null) Destroy(cardMesh); if (tagMesh != null) Destroy(tagMesh); if (chipMesh != null) Destroy(chipMesh); if (root != null) Destroy(root.gameObject);
        }
    }
}
#endif
