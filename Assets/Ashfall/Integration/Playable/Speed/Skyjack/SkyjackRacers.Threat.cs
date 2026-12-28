#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    // v0.2.6: make rival fire impossible to miss. Every sour note in flight drags a long crimson tracer, and while one is
    // charging or flying at you a small threat compass hangs low in your view with a red arrow turned toward it
    // (arrow at the bottom edge = behind you). The playtest showed "INCOMING!" text alone went unnoticed.
    internal sealed partial class SkyjackRacers
    {
        // Head pose in race-root space, set by SkyjackRun before Step.
        internal Quaternion HeadRotation = Quaternion.identity;
        internal bool ThreatShowing { get; private set; }
        internal int Whooshes { get; private set; }
        Transform threatCompass, threatArrow;
        const float TracerLength = 13;

        void ThreatBuild()
        {
            B.Carve = 0;
            B.Box(new Vector3(0, 0, -.5f), new Vector3(1, 1, 1), 0xff2244);
            B.Box(new Vector3(0, 0, -.05f), new Vector3(1.6f, 1.6f, .1f), 0xfff6db);
            var tracer = B.Bake("Sour tracer", Vector3.zero);
            tracer.gameObject.SetActive(false);
            for (int i = 0; i < shots.Count; i++)
                shots[i].Tracer = i == 0 ? tracer : Object.Instantiate(tracer.gameObject, root, false).transform;

            // Compass dial in its local XZ plane: dark ring, four white ticks.
            Quaternion flat = Quaternion.Euler(90, 0, 0);
            B.Ring(Vector3.zero, flat, .24f, .045f, .025f, 0x142138, 24);
            for (int k = 0; k < 4; k++)
            {
                Quaternion q = Quaternion.Euler(0, k * 90, 0);
                B.Box(q * new Vector3(0, .012f, .24f), new Vector3(.03f, .03f, .07f), 0xfff6db, q);
            }
            threatCompass = B.Bake("Threat compass", Vector3.zero);
            // Arrowhead pointing along +Z just outside the ring.
            for (int side = -1; side <= 1; side += 2)
                B.Box(new Vector3(side * .045f, .02f, .3f), new Vector3(.05f, .04f, .2f), 0xff2244, Quaternion.Euler(0, -side * 34, 0));
            B.Box(new Vector3(0, .02f, .2f), new Vector3(.05f, .04f, .14f), 0xff2244);
            threatArrow = B.Bake("Threat arrow", Vector3.zero, threatCompass);
            threatCompass.gameObject.SetActive(false);
        }

        void TracerStep(Shot s)
        {
            if (s.Tracer == null) return;
            bool show = s.Live && !s.Mine && s.Charge <= 0 && s.Vel.sqrMagnitude > 1;
            if (s.Tracer.gameObject.activeSelf != show) s.Tracer.gameObject.SetActive(show);
            if (!show) return;
            float flown = (ShotLife - s.Life) * ShotSpeed;
            s.Tracer.localPosition = s.Pos;
            s.Tracer.localRotation = Quaternion.LookRotation(s.Vel);
            s.Tracer.localScale = new Vector3(.42f, .42f, Mathf.Clamp(flown, .5f, TracerLength));
        }

        // The nearest note charging at you or still on its way to you points the compass.
        void ThreatStep(Vector3 eye)
        {
            if (threatCompass == null) return;
            Shot threat = null; float best = float.MaxValue;
            foreach (var s in shots)
            {
                if (!s.Live || s.Mine || s.Target >= 0 || s.Human != LocalHuman) continue;
                Vector3 d = eye - s.Pos;
                if (s.Charge <= 0 && Vector3.Dot(d, s.Vel) <= 0) continue; // already past you
                if (d.sqrMagnitude < best) { best = d.sqrMagnitude; threat = s; }
            }
            ThreatShowing = threat != null;
            if (threatCompass.gameObject.activeSelf != ThreatShowing) threatCompass.gameObject.SetActive(ThreatShowing);
            if (!ThreatShowing) return;
            threatCompass.localPosition = eye + HeadRotation * new Vector3(0, -.4f, 1.3f);
            threatCompass.localRotation = HeadRotation * Quaternion.Euler(-55, 0, 0);
            threatCompass.localScale = Vector3.one * (1 + .14f * Mathf.Sin(clock * 20));
            Vector3 local = Quaternion.Inverse(HeadRotation) * (threat.Pos - eye);
            threatArrow.localRotation = Quaternion.Euler(0, Mathf.Atan2(local.x, local.z) * Mathf.Rad2Deg, 0);
        }

        // Photo tool: one note in flight at the eye, with its tracer and the compass pointing at it.
        internal void PreviewThreat(Vector3 eye, Quaternion head, Vector3 shotAt, Vector3 velocity)
        {
            var s = shots[shots.Count - 1];
            s.Live = true; s.Mine = false; s.Target = -1; s.Human = LocalHuman; s.Charge = 0; s.From = 0;
            s.Life = ShotLife - .3f; s.Pos = shotAt; s.Vel = velocity;
            s.T.gameObject.SetActive(true);
            s.T.localPosition = shotAt; s.T.localScale = Vector3.one * 1.9f; s.T.localRotation = Quaternion.LookRotation(velocity);
            TracerStep(s);
            HeadRotation = head;
            ThreatStep(eye);
        }

        // Crimson notes spraying out in front of the player (hit by a note, or into a hazard).
        internal void BurstAt(Vector3 at, Vector3 carry) => Burst(All.Count, at, carry, 8, 7);

        void Whoosh(Shot s)
        {
            Whooshes++;
            music?.PlayAt(SkyjackVoice.Zap, 74, .7f, root.position + s.Pos);
        }
    }
}
#endif
