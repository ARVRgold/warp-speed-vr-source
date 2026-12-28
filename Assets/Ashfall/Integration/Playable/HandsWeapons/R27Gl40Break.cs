using System;
using Ashfall.Core;
namespace Ashfall.Modules.WeaponHandling
{
    public sealed partial class SourceRifleDefinition
    {
        /// <summary>gl40 CALLIOPE breaks open instead of dropping a magazine and racking a handle (R27Gl40Break).</summary>
        public bool BreakAction { get { return Id == "gl40"; } }
    }
    public sealed partial class WeaponHandling
    {
        // Break action (gl40). The generic phases are kept; 'spent' marks "closed on a fired case".
        //  NeedsMagazine + spent : grab the barrel (Charging) and push it down HandlePull metres -> open (spent cleared).
        //  NeedsMagazine + open  : grab the offered round (Offer) -> HeldMagazine.
        //  HeldMagazine          : carry the round 5 cm or more into the breech (Insert) -> NeedsRack (round seated, gun open).
        //  NeedsRack             : grab the tipped barrel and lift it HandlePull metres -> Cycle (closed, Ready).
        // boltTravel carries the push/lift in metres so the hands can tip the barrel with the hand.
        void SourceBreakActionGesture(HandlingInput input, SourceRifleDefinition d, bool oldGrip)
        {
            if (releaseGrip) return; bool fresh = input.Grip && !oldGrip; float scale = d.ReloadScale;
            if (phase == ReloadPhase.NeedsMagazine && spent)
            {
                if (fresh && !contact && SourceRifleReach(input.SupportLocal, d.Charging, d.HandleReach, scale)) { contact = true; boltGrab = input.SupportLocal; }
                if (!input.Grip) { contact = false; boltTravel = 0; }
                if (contact && input.Grip)
                {
                    float push = (boltGrab.Y - input.SupportLocal.Y) * scale; boltTravel = Math.Max(0, Math.Min(.09f, push));
                    if (push >= d.HandlePull) { spent = false; contact = false; boltTravel = 0; releaseGrip = true; }
                }
            }
            else if (phase == ReloadPhase.NeedsMagazine)
            { if (fresh && SourceRifleReach(input.SupportLocal, d.Offer, d.OfferReach, scale)) Grab(input.SupportLocal); }
            else if (phase == ReloadPhase.HeldMagazine)
            {
                if (!input.Grip) SetStage(ReloadPhase.NeedsMagazine);
                else
                {
                    float x = input.SupportLocal.X - grab.X, y = input.SupportLocal.Y - grab.Y, z = input.SupportLocal.Z - grab.Z;
                    if ((float)Math.Sqrt(x * x + y * y + z * z) * scale >= .05f && SourceRifleReach(input.SupportLocal, d.Insert, d.InsertReach + MagazineSeatAllowance, scale)) Insert();
                }
            }
            else if (phase == ReloadPhase.NeedsRack)
            {
                var open = Ashfall.Integration.Playable.HandsWeapons.R27Gl40Break.OpenCharging(d);
                if (fresh && !contact && (SourceRifleReach(input.SupportLocal, open, d.HandleReach, scale) || SourceRifleReach(input.SupportLocal, d.Charging, d.HandleReach, scale))) { contact = true; boltGrab = input.SupportLocal; }
                if (!input.Grip) { contact = false; boltTravel = 0; }
                if (contact && input.Grip)
                {
                    float lift = (input.SupportLocal.Y - boltGrab.Y) * scale; boltTravel = Math.Max(0, Math.Min(.09f, lift));
                    if (lift >= d.HandlePull) Cycle();
                }
            }
            previousGrip = input.Grip;
        }
        // Called by ApplySourceRifle after the native step: the empty gun stays closed on its fired case, and the
        // opening control breaks a closed empty gun open.
        void SourceBreakActionAfter(SourceRifleDefinition d, bool fired, bool opening, ref RuleResult result)
        {
            if (fired && loaded == 0 && phase == ReloadPhase.NeedsMagazine) { spent = true; contact = false; boltTravel = 0; releaseGrip = true; }
            else if (opening && phase == ReloadPhase.NeedsMagazine && spent) { spent = false; contact = false; boltTravel = 0; result = RuleResult.Accept(); }
        }
    }
}
namespace Ashfall.Integration.Playable.HandsWeapons
{
    using Ashfall.Modules.WeaponHandling;
    /// <summary>gl40 break-action geometry shared by the gesture and the hands' presentation (model units, +Z forward).
    /// Parts named "Barrel/" (and the round while seated) turn about <see cref="Pivot"/> by up to <see cref="OpenDegrees"/>,
    /// muzzle down. The stand-in (SMAW art) datums sit on the SMAW tube; the art agent replaces the own-art ones.</summary>
    public static class R27Gl40Break
    {
        public const float OpenDegrees = 35f;
        public static bool StandIn { get { return R27WeaponArtGate.UsesStandIn("gl40"); } }
        public static Float3 Pivot { get { return StandIn ? new Float3(0f, -0.01f, 0.62f) : new Float3(0f, -0.01f, 0.17f); } }
        /// <summary>Opening angle in degrees for a handling snapshot (0 closed).</summary>
        public static float Angle(HandlingSnapshot s, SourceRifleDefinition d)
        {
            float pull = d == null || d.HandlePull <= 0 ? .06f : d.HandlePull; float t = Math.Max(0, Math.Min(1, s.BoltTravel / pull));
            switch (s.Phase)
            {
                case ReloadPhase.NeedsMagazine: return s.SpentChamber ? OpenDegrees * t : OpenDegrees;
                case ReloadPhase.HeldMagazine: return OpenDegrees;
                case ReloadPhase.NeedsRack: return OpenDegrees * (1 - t);
                default: return 0;
            }
        }
        /// <summary>Unity's left-handed turn about +X (positive tips +Z down) of a model point about the pivot.</summary>
        public static Float3 Turn(Float3 p, float degrees)
        {
            var o = Pivot; float r = degrees * (float)(Math.PI / 180), c = (float)Math.Cos(r), s = (float)Math.Sin(r);
            float y = p.Y - o.Y, z = p.Z - o.Z;
            return new Float3(p.X, o.Y + y * c - z * s, o.Z + y * s + z * c);
        }
        /// <summary>Where the barrel grab (Charging) is while the gun is fully open.</summary>
        public static Float3 OpenCharging(SourceRifleDefinition d) { return Turn(d.Charging, OpenDegrees); }
    }
}
