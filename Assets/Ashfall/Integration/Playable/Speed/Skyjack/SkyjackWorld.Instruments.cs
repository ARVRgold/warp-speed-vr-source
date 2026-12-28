#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    internal sealed partial class SkyjackWorld
    {
        // Shared helpers for every instrument file. Do not remove: several partial files use them.
        static Vector2 V2(float x, float y) => new Vector2(x, y);
        static readonly Quaternion Flat = Quaternion.LookRotation(Vector3.up, Vector3.forward); // XY plane -> horizontal

        void Beam(Vector3 a, Vector3 b, float thick, int colour, float tall = -1)
        {
            Vector3 d = b - a;
            if (d.sqrMagnitude < 1e-4f) return;
            Vector3 up = Mathf.Abs(Vector3.Dot(d.normalized, Y)) > .95f ? Z : Y;
            B.Box((a + b) * .5f, V(thick, tall < 0 ? thick : tall, d.magnitude + thick * .5f), colour, Quaternion.LookRotation(d, up));
        }

        // ---------------------------------------------------------------- glints: short flashes on played strings and keys
        readonly Transform[] glint = new Transform[14];
        readonly float[] glintLife = new float[14];
        readonly Vector3[] glintSize = new Vector3[14];
        int nextGlint;
        void Glints()
        {
            B.Carve = 0;
            B.Box(O, Vector3.one, 0x9ffcff);
            var shape = B.Bake("Glint", O);
            shape.gameObject.SetActive(false);
            glint[0] = shape;
            for (int i = 1; i < glint.Length; i++)
            {
                var g = Object.Instantiate(shape.gameObject, root, false);
                g.name = "Glint";
                glint[i] = g.transform;
            }
        }
        void Glint(Vector3 at, Quaternion q, Vector3 size, float life = .35f)
        {
            int i = nextGlint; nextGlint = (nextGlint + 1) % glint.Length;
            glint[i].localPosition = at; glint[i].localRotation = q; glint[i].localScale = size;
            glintSize[i] = size; glintLife[i] = life;
            glint[i].gameObject.SetActive(true);
        }
        void GlintBeam(Vector3 a, Vector3 b, float thick)
        {
            Vector3 d = b - a;
            Glint((a + b) * .5f, Quaternion.LookRotation(d, Mathf.Abs(Vector3.Dot(d.normalized, Y)) > .95f ? Z : Y), V(thick, thick, d.magnitude));
        }
    }
}
#endif
