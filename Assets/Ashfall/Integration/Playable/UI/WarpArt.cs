#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.Input;
using Ashfall.Integration.Playable.UI.Zine;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// A picture for anything progression can hand you (0.3.0): guns, blades and grenades are their inventory icon, maps their
    /// postcard, vehicles and killstreaks a poster of the toy, gliders, tracks, modes, riffs and patches their Warp030 art. One cache; nothing here is per frame.
    /// </summary>
    public static class WarpArt
    {
        struct Icon { public Texture2D Texture; public Rect Uv; }
        static readonly Dictionary<string, Icon> icons = new Dictionary<string, Icon>();
        static readonly Dictionary<string, Texture2D> art = new Dictionary<string, Texture2D>();

        /// <summary>Resources/Warp030/&lt;group&gt;/&lt;id&gt;.png, or null when it is not drawn yet.</summary>
        public static Texture2D Art(string group, string id)
        {
            if (string.IsNullOrEmpty(id)) return null;
            string key = group + "/" + id.Replace('-', '_'); Texture2D t;
            if (!art.TryGetValue(key, out t)) art[key] = t = Resources.Load<Texture2D>("Warp030/" + key);
            return t;
        }

        /// <summary>The postcard of a map: the color picture that ships in its folder. A map without one shows its plan print.</summary>
        public static Texture Map(string id) { Texture t = World.R27ForgeCatalog.Thumbnail(id); return t != null ? t : V020MapPrints.Load(id); }

        /// <summary>The picture of an unlock id. icon: it is a cut-out on nothing (fit it inside), otherwise a print (fill the frame).</summary>
        public static Texture Of(string unlock, out Rect uv, out bool icon)
        {
            uv = new Rect(0, 0, 1, 1); icon = false;
            if (string.IsNullOrEmpty(unlock)) return null;
            int cut = unlock.IndexOf(':'); if (cut < 0) return null;
            string kind = unlock.Substring(0, cut), item = unlock.Substring(cut + 1);
            switch (kind)
            {
                case "gun": case "melee": case "grenade": icon = true; return Weapon(item, out uv);
                case "map": return Map("forge:" + item);
                case "glider": return Art("gliders", item);
                case "riff": return Art("riffs", item);
                case "track": return Art("tracks", item);
                case "mode": { var mode = Art("modes", item == "waves" ? "all_nighter" : item); return mode != null ? mode : Art("toys", item); }
                case "vehicle": case "streak": case "feature": case "trail-color": return Art("toys", item);
                case "circuit": return Art("bosses", item == "2" ? "splitlip" : item == "3" ? "vandal" : "headliner");
                case "record": return Art("records", item == "2" ? "loud" : item == "4" ? "big_ideas" : "souvenirs");
                case "rule": { var bill = Art("toys", item); if (bill != null) return bill; icon = true; return Art("icons", item); }
                default: return null;
            }
        }

        static Texture Weapon(string id, out Rect uv)
        {
            Icon found;
            if (!icons.TryGetValue(id, out found) || found.Texture == null)
            {
                found = new Icon { Uv = new Rect(0, 0, 1, 1) };
                var bytes = R23WeaponWheelIcons.Read(id);
                if (bytes != null)
                {
                    var t = new Texture2D(2, 2, TextureFormat.RGBA32, false, false) { name = "Warp art " + id };
                    if (t.LoadImage(bytes)) { found.Uv = R23VrUI.InkBounds(t); t.filterMode = FilterMode.Bilinear; t.wrapMode = TextureWrapMode.Clamp; t.Apply(false, true); found.Texture = t; }
                    else Object.Destroy(t);
                }
                icons[id] = found;
            }
            uv = found.Uv; return found.Texture;
        }
    }

    /// <summary>Rubber-stamped stars: gold when won, an empty outline when not.</summary>
    public static class ZineStars
    {
        static readonly Dictionary<long, Mesh> cache = new Dictionary<long, Mesh>();

        public static float Step(float size) { return size * 1.12f; }

        /// <summary>A row of stars whose top left is at x, y on the poster (size = star height). bits: which of them are won.</summary>
        public static void Row(Transform poster, Vector2 poly, float x, float y, float size, int bits, int count = 3, bool onDark = false)
        {
            for (int i = 0; i < count; i++)
            {
                var r = TornMesh.Attach(poster, "Star " + i, Get(size, (bits & 1 << i) != 0, onDark, i), ZineMaterials.World, -.0035f, 3);
                r.transform.localPosition = new Vector3(-poly.x * .5f + x + size * .5f + i * Step(size), poly.y * .5f - y - size * .5f, -.0035f);
                r.transform.localRotation = Quaternion.Euler(0, 0, (i * 53 % 17) - 8);
            }
        }

        /// <summary>One star on paper, for boards that do their own layering.</summary>
        internal static Mesh Shape(float size, bool won, int seed) { return Get(size, won, false, seed); }
        static Mesh Get(float size, bool won, bool onDark, int seed)
        {
            long key = Mathf.RoundToInt(size * 10000f) * 64L + (won ? 1 : 0) + (onDark ? 2 : 0) + (seed & 7) * 4; Mesh m;
            if (cache.TryGetValue(key, out m) && m != null) return m;
            Color ink = onDark ? ZineTheme.Lit(ZineTheme.Faded) : ZineTheme.Toner, fill = won ? ZineTheme.Gold : onDark ? ZineTheme.Lit(ZineTheme.Gaffer) : ZineTheme.PaperDarkShown;
            if (won && onDark) ink = ZineTheme.Toner;
            var v = new List<Vector3>(); var c = new List<Color>(); var uv = new List<Vector2>(); var t = new List<int>();
            Star(v, c, uv, t, size * .5f, ink, 0f, seed); Star(v, c, uv, t, size * (won ? .40f : .37f), fill, -.0002f, seed);
            m = new Mesh { name = "Zine star" }; m.SetVertices(v); m.SetColors(c); m.SetUVs(0, uv); m.SetTriangles(t, 0); m.RecalculateBounds();
            cache[key] = m; return m;
        }

        static void Star(List<Vector3> v, List<Color> c, List<Vector2> uv, List<int> t, float r, Color colour, float z, int seed)
        {
            int b = v.Count; v.Add(new Vector3(0, 0, z)); c.Add(colour); uv.Add(new Vector2(.5f, .5f));
            var rng = new System.Random(911 + seed);
            for (int i = 0; i < 10; i++)
            {
                float a = Mathf.PI * (.5f - i * .2f), l = r * (i % 2 == 0 ? 1f : .46f) * (.95f + .09f * (float)rng.NextDouble()); // cut by hand
                v.Add(new Vector3(Mathf.Cos(a) * l, Mathf.Sin(a) * l, z)); c.Add(colour); uv.Add(new Vector2(.5f + Mathf.Cos(a) * .5f, .5f + Mathf.Sin(a) * .5f));
            }
            for (int i = 0; i < 10; i++) { t.Add(b); t.Add(b + 1 + i); t.Add(b + 1 + (i + 1) % 10); }
        }
    }

    /// <summary>Slaps a card onto the paper: it comes at the wall from your side, big and quick, and lands with a small bounce.</summary>
    sealed class ZineSlap : MonoBehaviour
    {
        float delay, age; Vector3 at, scale; Quaternion turn; string sound; bool landed;
        public static void On(Transform t, float delay, string sound)
        {
            if (t == null || ZineFeedback.ReduceMotion) return;
            var s = t.gameObject.AddComponent<ZineSlap>();
            s.delay = delay; s.at = t.localPosition; s.scale = t.localScale; s.turn = t.localRotation; s.sound = sound; s.Apply(-1f);
        }
        void Update() { age += Mathf.Min(.05f, Time.unscaledDeltaTime); Apply(age - delay); }
        void Apply(float t)
        {
            const float fly = .13f;
            if (t < 0f) { transform.localScale = Vector3.zero; return; }
            float k = Mathf.Clamp01(t / fly), away = (1f - k) * (1f - k);
            float ring = t > fly ? .035f * Mathf.Exp(-(t - fly) * 18f) * Mathf.Cos((t - fly) * 55f) : 0f;
            transform.localPosition = at + new Vector3(0f, .05f * away, -.34f * away);
            transform.localScale = scale * (1f + .55f * away - ring);
            transform.localRotation = turn * Quaternion.Euler(0f, 0f, 16f * away);
            if (k >= 1f && !landed) { landed = true; if (sound != null) Speed.SpeedModifierBus.RaiseSfx(sound, Vector3.zero, .7f); }
            if (t > .55f) { transform.localPosition = at; transform.localScale = scale; transform.localRotation = turn; Destroy(this); }
        }
    }
}
#endif
