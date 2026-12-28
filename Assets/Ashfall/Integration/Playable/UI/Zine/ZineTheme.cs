#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.UI.Zine
{
    /// <summary>Where a surface lives (DESIGN §2). Each zone has one viewing distance, so sizes given in degrees convert to metres.</summary>
    public enum ZineZone { Wall, Stand, Hand, Hud }

    /// <summary>Gun families for label chips. Colours come from the tracer table (R26TracerPalette), never a copy.</summary>
    public enum ZineFamily { Rifle, Smg, Pistol, Shotgun, Sniper, Heavy, Other }

    /// <summary>
    /// 0.2.0 CUT &amp; PASTE tokens (DESIGN §3-5): base materials, semantic inks, gun-family inks, zone distances and
    /// sizes in degrees of visual angle. Every size a component uses is given in degrees and converted with
    /// <see cref="Deg(float, ZineZone)"/>, so text keeps its legibility when a surface moves zone.
    /// Replaces the unused tokens of R25Theme; R25Theme stays until the old pages move over (PLAN steps 3-10).
    /// Colour space is gamma (ProjectSettings), so these hex values reach the screen as written.
    /// </summary>
    public static class ZineTheme
    {
        // ---- base materials (opaque unless noted) ----
        public static readonly Color Paper = Hex(0xDDD4BF);
        public static readonly Color PaperDark = Hex(0xCFC5AD);
        public static readonly Color Toner = Hex(0x151313);
        public static readonly Color MaskTape = Hex(0xD9C896);
        public static readonly Color Gaffer = Hex(0x2B2B2E);
        public static readonly Color Faded = Hex(0x8E877A);
        public static readonly Color Silver = Hex(0xB9BCC2);
        /// <summary>Drop shadows: one opaque offset mesh in toner at 60 % lightness, not blur.</summary>
        public static readonly Color Shadow = Hex(0x3B3735);

        // ---- semantic inks: each means one thing only ----
        /// <summary>Your pointer, hover, selection, objectives, "you are here".</summary>
        public static readonly Color Pink = Hex(0xFF2E93);
        /// <summary>Your powers: boost, streak rewards, MVP, countdown digits.</summary>
        public static readonly Color Gold = Hex(0xFFCC2E);
        /// <summary>Your crew, relative to you.</summary>
        public static readonly Color Crew = Hex(0x1AEBFF);
        /// <summary>Enemies and damage only.</summary>
        public static readonly Color Enemy = Hex(0xFF2A2A);
        /// <summary>The red of a rubber stamp and of small red words on paper: dark enough to read at a glance.</summary>
        public static readonly Color StampRed = Hex(0xBE0F1C);
        /// <summary>What is switched off or not yours yet: a cold gray photocopy, its words still in readable toner.</summary>
        public static readonly Color OffInk = Hex(0x26231F);
        public static Color OffShown { get { return Lit(Hex(0xA6A29A)); } }

        /// <summary>Paper is shown at about 80 % brightness in the headset to avoid glare (DESIGN §11, DECISION).</summary>
        public const float PaperBrightness = .8f;
        /// <summary>Head-locked HUD tape opacity (the one translucent layer allowed; it still reads clearly).</summary>
        public const float HudTapeOpacity = .92f;

        /// <summary>A paper-family colour as it is drawn (80 % brightness). Inks are drawn at full strength.</summary>
        public static Color Lit(Color paper)
        {
            return new Color(paper.r * PaperBrightness, paper.g * PaperBrightness, paper.b * PaperBrightness, paper.a);
        }

        public static Color PaperShown { get { return Lit(Paper); } }
        public static Color PaperDarkShown { get { return Lit(PaperDark); } }
        public static Color MaskTapeShown { get { return Lit(MaskTape); } }

        // ---- gun families (only ever on gun labels: chips, filters, ammo tag edge, kill-feed weapon marks) ----
        public static Color FamilyInk(ZineFamily family)
        {
            return HandsWeapons.R26TracerPalette.WarpFamilyHue(FamilyId(family));
        }

        /// <summary>The family of a weapon profile id, using the game's own family table.</summary>
        public static ZineFamily FamilyOf(string profile)
        {
            if (profile == "m60" || profile == "mg338") return ZineFamily.Heavy;
            switch (Networking.R24LanLoadout.Family(profile))
            {
                case "rifle": return ZineFamily.Rifle;
                case "smg": return ZineFamily.Smg;
                case "pistol": return ZineFamily.Pistol;
                case "shells": return ZineFamily.Shotgun;
                case "sniper": return ZineFamily.Sniper;
                default: return ZineFamily.Other;
            }
        }

        public static string FamilyId(ZineFamily family)
        {
            switch (family)
            {
                case ZineFamily.Rifle: return "rifle";
                case ZineFamily.Smg: return "smg";
                case ZineFamily.Pistol: return "pistol";
                case ZineFamily.Shotgun: return "shells";
                case ZineFamily.Sniper: return "sniper";
                case ZineFamily.Heavy: return "heavy";
                default: return "other";
            }
        }

        public static string FamilyLabel(ZineFamily family)
        {
            switch (family)
            {
                case ZineFamily.Rifle: return "RIFLE";
                case ZineFamily.Smg: return "SMG";
                case ZineFamily.Pistol: return "PISTOL";
                case ZineFamily.Shotgun: return "SHOTGUN";
                case ZineFamily.Sniper: return "SNIPER";
                case ZineFamily.Heavy: return "HEAVY";
                default: return "OTHER";
            }
        }

        // ---- zones (DESIGN §2) ----
        public const float WallDistance = 2.0f, StandDistance = .65f, HandDistance = .40f, HudDistance = 1.5f;
        /// <summary>HUD band centre, degrees below the view centre, and its span. FEEDBACK-b3 item 5: lower and slimmer
        /// (was −18°, −14°..−22°, 44°); the band is one 4.4° row and about 42° wide in a match.</summary>
        public const float HudBandCentre = -25f, HudBandTop = -22.8f, HudBandBottom = -27.2f, HudBandWidth = 42f;
        public const float HudSlamCentre = 9f, HudRadioCentre = -9f, HudCrosshairClear = 4f;
        /// <summary>Stand: 25 degrees below the eye line, tilted to face the eye.</summary>
        public const float StandDrop = 25f;

        public static float Distance(ZineZone zone)
        {
            switch (zone)
            {
                case ZineZone.Wall: return WallDistance;
                case ZineZone.Stand: return StandDistance;
                case ZineZone.Hand: return HandDistance;
                default: return HudDistance;
            }
        }

        // ---- sizes in degrees (DESIGN §5) ----
        public const float FloorText = 1.0f, MenuText = 1.3f, HudLabel = 1.5f, RadioText = 1.8f, RowTitle = 2.0f;
        public const float HudNumber = 2.4f, TargetHeight = 3.0f, TargetWidth = 6.0f, TearTabHeight = 4.0f, RansomMinimum = 4.0f, TargetGap = .5f;

        /// <summary>Metres subtended by <paramref name="degrees"/> at the zone's distance: h = 2 d tan(θ/2).</summary>
        public static float Deg(float degrees, ZineZone zone) { return Deg(degrees, Distance(zone)); }
        public static float Deg(float degrees, float distance) { return 2f * distance * Mathf.Tan(degrees * .5f * Mathf.Deg2Rad); }
        /// <summary>Visual angle in degrees of <paramref name="metres"/> seen from <paramref name="distance"/>.</summary>
        public static float Angle(float metres, float distance) { return distance <= 0f ? 180f : 2f * Mathf.Atan(metres * .5f / distance) * Mathf.Rad2Deg; }

        // ---- motion (DESIGN §7) ----
        public const float HoverLift = .008f, PressPush = .004f, HoverDraw = .12f, PressTime = .06f, TearHold = .35f, PageFlip = .18f, MaxMotion = .35f;

        public static Color Hex(int rgb, float alpha = 1f)
        {
            return new Color(((rgb >> 16) & 255) / 255f, ((rgb >> 8) & 255) / 255f, (rgb & 255) / 255f, alpha);
        }

        public static Color WithAlpha(Color c, float a) { c.a = a; return c; }
    }
}
#endif
