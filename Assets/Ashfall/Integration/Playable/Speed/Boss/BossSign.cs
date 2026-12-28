#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Boss
{
    /// <summary>
    /// The name above a boss, on a strip of torn paper you can always see: how many openings it still has in it, and one short line
    /// that says what to do. It keeps the same size to the eye, near or far, and when the boss is behind you a second strip points there.
    /// Behind the boss itself turns a cut-paper sunburst in its ink, so a person-size figure still stands out across a whole map; it
    /// flashes gold while the boss can be hurt, and is gone close up, where it would only be in the way.
    /// </summary>
    public sealed class BossSign : MonoBehaviour
    {
        TextMeshPro title, hint; Transform hintTape, arrow; MeshRenderer[] pips; MeshRenderer paper, live; Color ink; string said; float width; int count;

        internal static BossSign Create(Transform parent, string name, int openings, Color ink)
        {
            var s = new GameObject("Boss sign").AddComponent<BossSign>(); s.transform.SetParent(parent, false); s.ink = ink; s.count = openings; s.Build(name); return s;
        }

        // Built for one meter away, so one degree is .0175 m; the transform scales it with distance.
        const float D = .01745f;
        void Build(string name)
        {
            width = (name.Length * 1.15f + 1.6f) * D * 1.15f; float w = Mathf.Max(width, (count * 1.7f + 1f) * D);
            paper = TornMesh.Attach(transform, "Strip", TornMesh.Get(new Vector2(w, 3.1f * D), name.Length * 7 + 3, ZineEdge.Torn, ZineTheme.PaperShown), ZineMaterials.HudTape, 0f, 1);
            title = ZineText.Create(transform, "Name", name, ZineFont.Anton, 1.75f, 1f, ZineTheme.Toner, w * 1.3f, TextAlignmentOptions.Center, false, 0f, true); title.transform.localPosition = new Vector3(0f, .05f * D, -.001f);
            pips = new MeshRenderer[count];
            for (int i = 0; i < count; i++)
            {
                float x = (i - (count - 1) * .5f) * 1.7f * D; Vector3 at = new Vector3(x, -2.35f * D, 0f);
                var back = TornMesh.Attach(transform, "Pip back", TornMesh.Get(new Vector2(1.5f * D, .82f * D), 60 + i, ZineEdge.Tape, ZineTheme.Toner), ZineMaterials.HudTape, 0f, 1); back.transform.localPosition = at;
                pips[i] = TornMesh.Attach(transform, "Pip", TornMesh.UnitQuad(), ZineMaterials.HudInk, 0f, 2); pips[i].transform.localPosition = at; pips[i].transform.localScale = new Vector3(1.28f * D, .56f * D, 1f);
            }
            var tape = TornMesh.Attach(transform, "Hint tape", TornMesh.Get(new Vector2(15f * D, 1.7f * D), 91, ZineEdge.Tape, ZineTheme.Toner), ZineMaterials.HudTape, 0f, 1); hintTape = tape.transform; hintTape.localPosition = new Vector3(0f, -4.0f * D, 0f);
            hint = ZineText.Create(transform, "Hint", "", ZineFont.BarlowBold, 1.0f, 1f, ZineTheme.Gold, 30f * D, TextAlignmentOptions.Center, false, 0f, true); hint.transform.localPosition = new Vector3(0f, -4.0f * D, -.001f);
            title.renderer.sortingOrder = hint.renderer.sortingOrder = 3; foreach (var r in GetComponentsInChildren<Renderer>(true)) r.gameObject.layer = 0;
        }

        MeshFilter burst; Mesh burstInk, burstGold; float burstOut;
        const float BurstNear = 9f, BurstDegrees = 3.4f;
        void Burst(Vector3 over, Vector3 d, bool open)
        {
            float far = d.magnitude; burstOut = Mathf.MoveTowards(burstOut, far > BurstNear ? 1f : 0f, Time.deltaTime * 4f);
            if (burst == null)
            {
                burstInk = BurstMesh(ink); burstGold = BurstMesh(ZineTheme.Gold);
                burst = TornMesh.Attach(transform.parent, "Boss sunburst", burstInk, ZineMaterials.World, 0f, 0).GetComponent<MeshFilter>(); burst.gameObject.layer = 0;
            }
            bool on = burstOut > .01f && gameObject.activeInHierarchy; if (burst.gameObject.activeSelf != on) burst.gameObject.SetActive(on); if (!on) return;
            Vector3 chest = over - Vector3.up * 1.15f, away = d.sqrMagnitude > .01f ? d / far : Vector3.forward; float beat = 1f + .06f * Mathf.Abs(Mathf.Sin(Time.time * 6f));
            float size = Mathf.Max(1.7f, far * Mathf.Tan(BurstDegrees * Mathf.Deg2Rad)) * burstOut * beat * (open ? 1.18f : 1f);
            burst.sharedMesh = open && Mathf.Repeat(Time.time * 5f, 1f) < .6f ? burstGold : burstInk;
            var t = burst.transform; t.position = chest + away * .9f; t.localScale = Vector3.one * size;
            t.rotation = Quaternion.LookRotation(away, Vector3.up) * Quaternion.Euler(0f, 0f, Mathf.Floor(Time.time * 7f) * 8f); // stop-motion, like a flip book
        }

        // Three paper stars on top of each other: toner, ink, and a pale middle that a dark figure reads against. Radius 1.
        static Mesh BurstMesh(Color ink)
        {
            const int spikes = 13; var v = new System.Collections.Generic.List<Vector3>(); var c = new System.Collections.Generic.List<Color>(); var uv = new System.Collections.Generic.List<Vector2>(); var t = new System.Collections.Generic.List<int>();
            for (int layer = 0; layer < 3; layer++)
            {
                float tip = layer == 0 ? 1f : layer == 1 ? .90f : .50f, dip = layer == 0 ? .70f : layer == 1 ? .59f : .36f; Color colour = layer == 0 ? ZineTheme.Toner : layer == 1 ? ink : ZineTheme.PaperShown; int b = v.Count;
                v.Add(new Vector3(0f, 0f, -.012f * layer)); c.Add(colour); uv.Add(new Vector2(.5f, .5f));
                for (int i = 0; i < spikes * 2; i++)
                {
                    float a = -i * Mathf.PI / spikes, r = (i % 2 == 0 ? tip * (.88f + .12f * ((i * 7 + 3) % 5) / 4f) : dip);
                    v.Add(new Vector3(Mathf.Cos(a) * r, Mathf.Sin(a) * r, -.012f * layer)); c.Add(colour); uv.Add(new Vector2(.5f + Mathf.Cos(a) * .5f, .5f + Mathf.Sin(a) * .5f)); t.Add(b); t.Add(b + 1 + i); t.Add(b + 1 + (i + 1) % (spikes * 2));
                }
            }
            var m = new Mesh { name = "Boss sunburst" }; m.SetVertices(v); m.SetColors(c); m.SetUVs(0, uv); m.SetTriangles(t, 0); m.RecalculateBounds(); return m;
        }

        void OnDisable() { if (burst != null) burst.gameObject.SetActive(false); }
        void OnDestroy() { if (burst != null) Destroy(burst.gameObject); if (burstInk != null) Destroy(burstInk); if (burstGold != null) Destroy(burstGold); }

        /// <summary>left: openings it still has, share: how much of the current one is left (0 to 1), open: it can be hurt now.</summary>
        internal void Step(Vector3 over, Transform eye, int left, float share, bool open, string line)
        {
            Vector3 d = over - eye.position; Burst(over, d, open); float far = Mathf.Max(1.2f, d.magnitude), scale = far * (far < 14f ? 1f : Mathf.Lerp(1f, .72f, (far - 14f) / 60f)); transform.position = over + Vector3.up * (scale * 4.8f * D);
            transform.rotation = Quaternion.LookRotation(d.sqrMagnitude > .01f ? d : Vector3.forward, Vector3.up); transform.localScale = Vector3.one * scale;
            for (int i = 0; i < pips.Length; i++)
            {
                bool here = i < left, current = i == left - 1; float s = !here ? 0f : current ? Mathf.Clamp01(share) : 1f; var t = pips[i].transform; pips[i].enabled = s > .01f; float x = (i - (count - 1) * .5f) * 1.7f * D;
                t.localScale = new Vector3(1.28f * D * Mathf.Max(.01f, s), .56f * D, 1f); t.localPosition = new Vector3(x - 1.28f * D * (1f - s) * .5f, t.localPosition.y, -.001f);
                Tint(pips[i], open && current ? (Mathf.Repeat(Time.time * 5f, 1f) < .5f ? ZineTheme.Gold : Color.white) : ink);
            }
            if (line != said) { said = line; ZineText.Set(hint, line ?? ""); hint.color = open ? ZineTheme.Gold : ZineTheme.PaperShown; bool on = !string.IsNullOrEmpty(line); hintTape.gameObject.SetActive(on); hint.gameObject.SetActive(on); if (on) hintTape.localScale = new Vector3(Mathf.Clamp((hint.GetPreferredValues(line).x / D + 1.4f) / 15f, .25f, 2f), 1f, 1f); }
            else hint.color = open ? ZineTheme.Gold : ZineTheme.PaperShown;
        }
        static readonly int ColourId = Shader.PropertyToID("_Color"); MaterialPropertyBlock block;
        void Tint(MeshRenderer r, Color c) { if (block == null) block = new MaterialPropertyBlock(); block.SetColor(ColourId, c); r.SetPropertyBlock(block); }
    }
}
#endif
