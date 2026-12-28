#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    // v0.2.6 race pace. Each rival has its own way of being fast, so the field spreads out and reshuffles:
    // TREBLE is quickest and holds speed through bends and tubes; BASS is a straight-line bully who brakes for corners;
    // ALTO coasts, then surges; TENOR is steady until you hit him, then hunts you; REED tows behind anyone and
    // slingshots, and saves a push for the final lap. All of it rides on par, the pace the player has shown.
    internal sealed partial class SkyjackRacers
    {
        // Rubber band: rivals more than ~25 m ahead ease off (up to 17% at 150 m, 9% on the final lap), and a pack that
        // has run away after one bad sector eases a further 17% between 180 and 400 m so you can still catch its tail.
        // Rivals more than 40 m behind push (up to 20% at 260 m, 30% at 560 m). Inside that window they simply race.
        const float AheadEase = .17f, AheadEaseFinal = .09f, FarEase = .17f, BehindPush = .2f, FarPush = .1f;
        // 0.3.1: later records still copy less of a slow flyer (the track asks for its own pace), but a fast one is followed on
        // every record: before, rivals stopped at 62 m/s and a 70 m/s flyer won SCRAPHEAP by a kilometre.
        const float FastAdapt = .9f;
        /// <summary>What the band has learned about you from the last races (RaceForm): a few percent up or down.</summary>
        internal float Form = 1;

        internal float Par => ParFor(Humans[LocalHuman].Pace);
        // Online each rival's par follows the pace its mark has shown (offline the mark is you).
        float ParFor(float shownPace)
        {
            float shown = Mathf.Clamp(shownPace, PaceFloor, PaceCeiling);
            return Mathf.Lerp(racePace, shown, shown > racePace ? Mathf.Max(adapt, FastAdapt) : adapt) * Form;
        }

        // Sharpest horizontal turn in the next ~50 m (rad per metre): rivals brake for it by their grip.
        static float CurveAhead(float w) =>
            Mathf.Max(Mathf.Abs(T.Turn(w + 8)), Mathf.Max(Mathf.Abs(T.Turn(w + 28)), Mathf.Abs(T.Turn(w + 48))));

        float PaceTarget(Racer r, float gap, float w, float dt)
        {
            float par = ParFor(Humans[r.Mark].Pace);
            if (r.Finish >= 0) return par * .75f;
            float f = r.Skill * (1 + r.FormAmp * (2 * Mathf.PerlinNoise(clock * .04f + r.Index * 7.3f, r.Index * 3.1f) - 1));
            float curve = CurveAhead(w);
            if (curve < .004f) f += r.Straight;
            r.Surge -= dt;
            switch (r.Persona)
            {
                case Persona.Ace:
                    if (InTube(w)) f += .03f;
                    if (finalLap) f += .015f;
                    break;
                case Persona.Trickster:
                    // Coast, then light it up for a few seconds.
                    if (r.Surge > 0) f += .17f;
                    else if ((r.SurgeCooldown -= dt) <= 0) { r.Surge = Rand(2.2f, 3.2f); r.SurgeCooldown = Rand(8, 14); }
                    break;
                case Persona.Grudge:
                    // Hit him and he hunts you down (but only while you are within reach).
                    if (r.Grudge > 0 && gap < 0 && gap > -160) f += .07f;
                    break;
                case Persona.Drafter:
                    if (finalLap) f += .03f;
                    break;
                case Persona.Conductor:
                case Persona.Frontman:
                    if (finalLap) f += .02f;
                    break;
            }
            if (finalLap) f += .01f;
            float wait = Mathf.Max(.7f, adapt / .85f); // later records: rivals wait less for you
            float band = gap > 0
                ? 1 - wait * ((finalLap ? AheadEaseFinal : AheadEase) * Mathf.SmoothStep(0, 1, (gap - 25) / 125)
                    + FarEase * Mathf.SmoothStep(0, 1, (gap - 180) / 220))
                : 1 + BehindPush * Mathf.SmoothStep(0, 1, (-gap - 40) / 220) + FarPush * Mathf.SmoothStep(0, 1, (-gap - 260) / 300);
            float target = par * f * band * (r.Slow > 0 ? .62f : 1) + (r.Boost > 0 ? 9 : 0) + r.Draft * (r.Persona == Persona.Drafter ? 5 : 2.5f);
            target += TrickPace(r);
            // Grip was tuned at 46 m/s; at a higher par the whole field brakes for the same bends as before, just later.
            float cap = curve > 1e-4f ? Mathf.Sqrt(r.Grip * (r.Warp > 0 ? 1.8f : 1) / curve) * Mathf.Max(1, par / 46) : 999;
            if (r.PlanPace > 0 && r.Warp <= 0) target = Mathf.Min(target, r.PlanPace); // letting a hazard go by
            return Mathf.Clamp(Mathf.Min(target, cap), 18, PaceCeiling + (r.Warp > 0 ? 24 : 14));
        }
    }
}
#endif
