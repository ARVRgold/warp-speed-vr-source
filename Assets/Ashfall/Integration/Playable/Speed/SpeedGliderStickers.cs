#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.UI;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Grudges (0.3.0 spec 6.4): beat a member of the band one on one and their sticker goes on your wing, under it where you
    /// see it and on top where the people behind you do. The places come from tools/speed-models/glider_stickers.py.
    /// </summary>
    public static class SpeedGliderStickers
    {
        public static readonly string[] Band = { "TREBLE", "BASS", "ALTO", "TENOR", "REED" };
        static readonly string[] Pictures = { "treble", "bass", "alto", "tenor", "reed" };
        static readonly float[] Turns = { -14f, 11f, 19f, -9f, -23f };

        /// <summary>One flat place on a right wing: radius, position, which way it faces. The left wing mirrors it.</summary>
        struct Spot { public float R; public Vector3 At, Out; }
        static Spot S(float r, float x, float y, float z, float nx, float ny, float nz) { return new Spot { R = r, At = new Vector3(x, y, z), Out = new Vector3(nx, ny, nz).normalized }; }
        // Three under the wing, then three on top.
        static readonly Dictionary<string, Spot[]> Places = new Dictionary<string, Spot[]>
        {
            { "delta", new[] { S(.13f, .44f, .02f, -.14f, 0, -1, 0), S(.12f, .98f, .02f, -.30f, 0, -1, 0), S(.12f, .25f, .02f, .34f, 0, -1, 0), S(.13f, .44f, .02f, -.14f, 0, 1, 0), S(.12f, .98f, .02f, -.30f, 0, 1, 0), S(.12f, .25f, .02f, .34f, 0, 1, 0) } },
            { "switchblade", new[] { S(.13f, .411f, .072f, .088f, .38f, -.88f, .29f), S(.13f, .651f, .150f, -.062f, .41f, -.88f, .27f), S(.13f, .891f, .233f, -.182f, .46f, -.85f, .26f), S(.13f, .801f, .226f, -.152f, -.44f, .86f, -.26f), S(.13f, 1.041f, .314f, -.302f, -.48f, .85f, -.23f), S(.13f, .561f, .157f, -.002f, -.39f, .87f, -.28f) } },
            { "sledgehammer", new[] { S(.13f, .345f, -.027f, .337f, -.04f, -1, .04f), S(.13f, .615f, -.027f, .277f, -.03f, -1, .05f), S(.13f, .885f, -.038f, .187f, -.04f, -1, .02f), S(.13f, .675f, .120f, -.383f, .06f, 1, -.04f), S(.13f, .945f, .102f, -.413f, .06f, 1, -.03f), S(.13f, .225f, .148f, -.323f, .06f, 1, -.04f) } },
            { "baton", new[] { S(.13f, .189f, -.020f, -.020f, .03f, -.99f, .12f), S(.13f, .369f, -.036f, -.230f, .02f, -.99f, .12f), S(.13f, .579f, -.060f, -.410f, -.02f, -.99f, .12f), S(.13f, .369f, -.038f, -.380f, -.01f, .99f, -.14f), S(.13f, .699f, -.041f, -.470f, .02f, .99f, -.17f), S(.13f, .189f, -.015f, -.170f, -.02f, .99f, -.10f) } },
            { "amp_stack", new[] { S(.13f, .387f, -.110f, .194f, -.04f, -1, .04f), S(.13f, .807f, -.092f, .044f, 0, -1, .01f), S(.115f, 1.152f, -.092f, -.061f, 0, -1, .08f), S(.10f, .357f, .400f, .074f, -.03f, 1, -.06f), S(.085f, .912f, .299f, -.061f, .04f, 1, -.06f), S(.085f, 1.272f, .199f, -.181f, .01f, .99f, -.13f) } },
            { "flight_case", new[] { S(.13f, .483f, -.023f, .634f, 0, -1, .03f), S(.13f, 1.053f, -.023f, .634f, 0, -1, .03f), S(.13f, .753f, -.020f, .604f, 0, -1, 0), S(.13f, .363f, .080f, .244f, 0, 1, 0), S(.13f, .633f, .080f, .244f, 0, 1, 0), S(.13f, .903f, .080f, .244f, 0, 1, 0) } },
            { "silver_service", new[] { S(.115f, 1.033f, .196f, .310f, .05f, -.71f, .70f), S(.10f, 1.273f, .244f, .340f, .05f, -.71f, .70f), S(.10f, .793f, .149f, .280f, .04f, -.71f, .70f), S(.115f, 1.033f, .243f, .310f, -.05f, .72f, -.69f), S(.10f, .793f, .195f, .280f, -.06f, .71f, -.70f), S(.10f, 1.273f, .258f, .310f, -.05f, .71f, -.70f) } },
            // caught in the web like flies
            { "loud_web", new[] { S(.095f, .531f, .459f, .880f, -.71f, -.70f, -.11f), S(.095f, 1.019f, .325f, .543f, -.75f, -.46f, .47f), S(.095f, .599f, .562f, .403f, .41f, -.83f, .38f), S(.095f, .531f, .459f, .880f, .71f, .70f, .11f), S(.095f, 1.019f, .325f, .543f, .75f, .46f, -.47f), S(.095f, .599f, .562f, .403f, -.41f, .83f, -.38f) } },
            // in the frame of the outer umbrella (its mesh has one of its own), tools/speed-gliders/stickers.py
            { "umbrella_riot", new[] { S(.13f, -.234f, .535f, .036f, .37f, -.93f, -.07f), S(.13f, .216f, .549f, .006f, -.32f, -.95f, -.01f), S(.13f, .006f, .557f, -.204f, -.01f, -.95f, .30f), S(.13f, -.054f, .589f, -.234f, -.10f, .93f, -.36f), S(.13f, .186f, .593f, -.114f, .28f, .94f, -.17f), S(.13f, -.234f, .590f, -.024f, -.36f, .93f, -.04f) } },
            { "mic_stand", new[] { S(.13f, .178f, .056f, .223f, .21f, -.98f, -.04f), S(.13f, .298f, .093f, -.017f, .21f, -.98f, -.06f), S(.13f, .508f, .139f, -.197f, .10f, -.99f, -.13f), S(.13f, .448f, .162f, -.257f, -.23f, .97f, .02f), S(.13f, .568f, .190f, -.527f, -.29f, .94f, -.16f), S(.13f, .208f, .088f, -.377f, -.27f, .96f, -.05f) } },
        };

        /// <summary>For tests and captures: show these, whatever the save says (-1: the save decides).</summary>
        public static int TestMask = -1;
        static int mine; static float look = -10f;
        /// <summary>Whose stickers you have won: bit 0 TREBLE to bit 4 REED.</summary>
        public static int Mine
        {
            get
            {
                if (TestMask >= 0) return TestMask; if (Time.unscaledTime < look && look < Time.unscaledTime + 2f) return mine; look = Time.unscaledTime + 1f;
                int bits = 0; if (ProgressionRuntime.Ready) for (int i = 0; i < Band.Length; i++) if (ProgressionRuntime.Service.Profile.RivalSticker(Band[i])) bits |= 1 << i;
                return mine = bits;
            }
        }

        static readonly Material[] solid = new Material[5]; static Mesh quad; static Shader shader; static bool tried;
        static Material Skin(int i)
        {
            if (solid[i] != null) return solid[i]; if (!tried) { tried = true; shader = Resources.Load<Shader>("SpeedGliders/SpeedSticker"); }
            var picture = WarpArt.Art("icons", Pictures[i]); if (shader == null || !shader.isSupported || picture == null) return null;
            return solid[i] = new Material(shader) { name = "Sticker " + Band[i], mainTexture = picture, enableInstancing = true };
        }
        static Mesh Quad()
        {
            if (quad != null) return quad; quad = new Mesh { name = "Glider sticker", hideFlags = HideFlags.DontSave };
            quad.vertices = new[] { new Vector3(-1, -1, 0), new Vector3(1, -1, 0), new Vector3(1, 1, 0), new Vector3(-1, 1, 0) }; quad.uv = new[] { Vector2.zero, Vector2.right, Vector2.one, Vector2.up };
            quad.normals = new[] { Vector3.back, Vector3.back, Vector3.back, Vector3.back }; quad.triangles = new[] { 0, 2, 1, 0, 3, 2 }; quad.RecalculateBounds(); return quad;
        }

        /// <summary>Puts them on: TREBLE, ALTO and REED on the right wing, BASS and TENOR on the left. Returns what was made.</summary>
        public static List<MeshRenderer> Dress(string kind, int mask, Transform right, Transform left)
        {
            var made = new List<MeshRenderer>(); Spot[] spots; if (mask == 0 || right == null || left == null || !Places.TryGetValue(kind, out spots)) return made;
            for (int i = 0; i < Band.Length; i++)
            {
                if ((mask >> i & 1) == 0) continue; var skin = Skin(i); if (skin == null) continue; bool onLeft = i % 2 == 1;
                for (int face = 0; face < 2; face++)
                {
                    var s = spots[face * 3 + i / 2]; Vector3 at = s.At, up = s.Out; if (onLeft) { at.x = -at.x; up.x = -up.x; }
                    var go = new GameObject("Sticker " + Band[i]); var t = go.transform; t.SetParent(onLeft ? left : right, false); go.layer = t.parent.gameObject.layer;
                    // The top of the picture points along the nose, for whoever looks from behind and for you looking up at it.
                    t.localPosition = at + up * .006f; t.localRotation = Quaternion.LookRotation(-up, Vector3.forward) * Quaternion.Euler(0f, 0f, Turns[i]); t.localScale = Vector3.one * s.R;
                    go.AddComponent<MeshFilter>().sharedMesh = Quad(); var r = go.AddComponent<MeshRenderer>(); r.sharedMaterial = skin; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off; r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off; made.Add(r);
                }
            }
            return made;
        }
    }
}
#endif
