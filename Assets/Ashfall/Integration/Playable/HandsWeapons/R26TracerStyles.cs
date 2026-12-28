#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    // IDs are saved locally under openpop.tracer_style.v1.
    // 1..4 were 1.0.2's removed styles (Spark, Wake, Slug, Pin); 5..8 are the 1.0.3 replacements
    // so any saved 1.0.2 selection outside Classic falls back cleanly to Classic (0).
    internal enum R26TracerStyle { Classic = 0, Halo = 5, Beam = 6, Team = 7, Ribbon = 8 }

    internal static class R26TracerSettings
    {
        const string Preference = "openpop.tracer_style.v1";
        internal const R26TracerStyle Default = R26TracerStyle.Classic;
        // 1.0.4: the author kept Classic only; any saved 1.0.3 style (5..8) falls back to Classic.
        static readonly R26TracerStyle[] Choices = { R26TracerStyle.Classic };
        static bool loaded;
        static R26TracerStyle choice;

        internal static R26TracerStyle Style
        {
            get
            {
                if (loaded) return choice;
                loaded = true;
                choice = Default;
                try
                {
                    var saved = (R26TracerStyle)PlayerPrefs.GetInt(Preference, (int)Default);
                    if (Array.IndexOf(Choices, saved) >= 0) choice = saved;
                }
                catch (PlayerPrefsException) { }
                return choice;
            }
        }

        internal static string Label => Style.ToString().ToUpperInvariant();

        internal static void Cycle() => Select(Choices[(Array.IndexOf(Choices, Style) + 1) % Choices.Length]);

        internal static void Select(R26TracerStyle value)
        {
            choice = Array.IndexOf(Choices, value) >= 0 ? value : Default;
            loaded = true;
            try
            {
                PlayerPrefs.SetInt(Preference, (int)choice);
                PlayerPrefs.Save();
            }
            catch (PlayerPrefsException) { }
        }
    }

    internal sealed class R26TracerPalette : IDisposable
    {
        const int ClassicSlot = 0, HaloSlot = 1, BeamSlot = 2, TeamSlot = 3, RibbonSlot = 4;
        const float MaxWidth = 1.5f;
        static readonly int[] SlotShapes = { 0, 5, 6, 7, 8 };

        readonly Material[] materials = new Material[SlotShapes.Length];
        internal R26TracerPalette()
        {
            var shader = Resources.Load<Shader>("R26FirearmTracer");
            for (int i = 0; i < materials.Length; i++)
            {
                var material = new Material(shader) { name = "Firearm tracer shape " + SlotShapes[i], enableInstancing = true };
                material.SetFloat("_Shape", SlotShapes[i]);
                materials[i] = material;
            }
            // Read PlayerPrefs during setup so the first shot only reads the cached value.
            _ = R26TracerSettings.Style;
        }

        internal static LineRenderer CreateLine(Transform parent, string name)
        {
            var node = new GameObject(name);
            node.transform.SetParent(parent, false);
            var line = node.AddComponent<LineRenderer>();
            line.enabled = false;
            line.useWorldSpace = true;
            line.positionCount = 2;
            line.textureMode = LineTextureMode.Stretch;
            line.shadowCastingMode = ShadowCastingMode.Off;
            line.receiveShadows = false;
            return line;
        }

        Material MaterialFor(R26TracerStyle style)
        {
            switch (style)
            {
                case R26TracerStyle.Halo: return materials[HaloSlot];
                case R26TracerStyle.Beam: return materials[BeamSlot];
                case R26TracerStyle.Team: return materials[TeamSlot];
                case R26TracerStyle.Ribbon: return materials[RibbonSlot];
                default: return materials[ClassicSlot];
            }
        }

        internal void Begin(LineRenderer line, R26TracerStyle style, Material arc, bool enemy = false, string profile = null)
        {
            line.sharedMaterial = arc != null ? arc : MaterialFor(style);
            line.numCapVertices = 4;
            line.alignment = LineAlignment.View;
            // Team encodes ally/enemy in vertex color R so both share one material and keep SetPass cost identical to Classic.
            // Warp Speed Classic carries its weapon colour in the vertex colour the same way (one material for every gun).
            Color baseColor = style == R26TracerStyle.Team ? (enemy ? Color.red : Color.cyan)
                : style == R26TracerStyle.Classic && arc == null ? WarpHue(profile) : Color.white;
            line.startColor = line.endColor = baseColor;
            // Incoming fire (bots, enemy players) draws a fifth wider so you can see where it comes from.
            line.widthMultiplier = style == R26TracerStyle.Classic && arc == null && enemy ? WarpEnemyWidth : 1f;
        }

        // ---- Warp Speed tracers (playtest 1: "bigger, more continuous, easier to see, have fun with the colour") ----
        // A long hot streak instead of a short dash: a white-hot core inside a glow in the gun family's punk colour,
        // about three times the old width, long enough that consecutive frames overlap into one continuous line, and
        // a short fade after impact. Still one pooled LineRenderer and one shared material per shot.
        internal const float WarpWidthPerMetre = .0062f, WarpMinimumWidth = .014f, WarpEnemyWidth = 1.2f;
        static readonly Color WarpRifle = new Color(.74f, 1f, .10f);    // acid volt
        static readonly Color WarpSmg = new Color(1f, .12f, .64f);      // hot pink
        static readonly Color WarpPistol = new Color(.62f, .30f, 1f);   // electric violet
        static readonly Color WarpShells = new Color(1f, .46f, .05f);   // blaze orange
        static readonly Color WarpSniper = new Color(.10f, .92f, 1f);   // ice cyan
        static readonly Color WarpHeavy = new Color(1f, .10f, .14f);    // blood crimson (M60, MG338)
        static readonly Color WarpOther = new Color(1f, .80f, .18f);    // gold

        internal static Color WarpHue(string profile)
        {
            if (profile == "m60" || profile == "mg338") return WarpHeavy;
            return WarpFamilyHue(Networking.R24LanLoadout.Family(profile));
        }

        /// <summary>0.2.0 UI: the tracer colour of a gun family ("rifle", "smg", "pistol", "shells", "sniper", "heavy",
        /// anything else = other). The zine theme reads its gun-label inks from here instead of keeping a copy.</summary>
        internal static Color WarpFamilyHue(string family)
        {
            switch (family)
            {
                case "rifle": return WarpRifle;
                case "smg": return WarpSmg;
                case "pistol": return WarpPistol;
                case "shells": return WarpShells;
                case "sniper": return WarpSniper;
                case "heavy": return WarpHeavy;
                default: return WarpOther;
            }
        }

        internal static float WarpLength(float speed, bool sniper)
        {
            // About 45 ms of flight: 38 m for a rifle, 18 m for buckshot, always longer than one frame of travel.
            return sniper ? 60f : Mathf.Clamp(speed * .045f, 16f, 40f);
        }

        static float WarpWidth(float distance)
        {
            return float.IsNaN(distance) || float.IsInfinity(distance) ? WarpMinimumWidth : Mathf.Max(WarpMinimumWidth, distance * WarpWidthPerMetre);
        }

        static void PresentWarp(LineRenderer line, Vector3 eye, float holdAge, bool sniper)
        {
            Color hue = line.endColor;
            float fade = 1f, expand = 1f;
            if (holdAge >= 0f)
            {
                float hold = HoldSeconds(R26TracerStyle.Classic, sniper);
                float progress = hold > 0f ? Mathf.Clamp01(holdAge / hold) : 0f;
                fade = 1f - progress * progress;
                expand = 1f + .4f * progress;
            }
            // The tail end (position 0) is dimmer and thinner, so the streak reads as a bolt flying toward its tip.
            line.startColor = new Color(hue.r, hue.g, hue.b, .5f * fade);
            line.endColor = new Color(hue.r, hue.g, hue.b, fade);
            line.startWidth = Mathf.Min(MaxWidth, WarpWidth(Vector3.Distance(eye, line.GetPosition(0))) * .7f * expand);
            line.endWidth = Mathf.Min(MaxWidth, WarpWidth(Vector3.Distance(eye, line.GetPosition(1))) * expand);
        }

        internal static float HoldSeconds(R26TracerStyle style, bool sniper)
        {
            switch (style)
            {
                case R26TracerStyle.Halo: return sniper ? .040f : .020f;
                case R26TracerStyle.Beam: return sniper ? .045f : .025f;
                case R26TracerStyle.Team: return sniper ? .045f : .025f;
                case R26TracerStyle.Ribbon: return sniper ? .160f : .120f;
                default: return sniper ? .035f : 0f; // 1.0.4 values; Wave 7's .22/.11 s hold left streaks behind a strafing gun
            }
        }

        internal static float Tail(R26TracerStyle style, ref R26TracerSweep sweep, float tip, float speed, bool sniper)
        {
            // Warp Speed 0.1.0 (playtest 2026-12-12): back to the 1.0.4 strafing fix. The Wave 7 long streak (16-40 m,
            // held 0.11 s) stayed on the world line where the muzzle WAS, so at 58 m/s strafe it no longer looked like it
            // came from the gun. A dash shorter than one frame of travel (5.3 m rifles, 6 m AWP) never overlaps the last
            // frame, and nothing lingers near the barrel. Hue and width stay Warp Speed's.
            return Mathf.Max(0f, tip - ClassicLength(speed, sniper));
        }

        internal static float ClassicLength(float speed, bool sniper)
        {
            return sniper ? 6f : Mathf.Clamp(speed * .0062f, 2.5f, 5.5f);
        }

        internal void Draw(LineRenderer line, R26TracerStyle style, Vector3 eye, float holdAge = -1f, bool sniper = false)
        {
            if (style == R26TracerStyle.Classic)
            {
                PresentWarp(line, eye, holdAge, sniper);
                return;
            }

            float startScale, endScale, minStart, minEnd;
            switch (style)
            {
                case R26TracerStyle.Halo:
                    startScale = endScale = .0058f; minStart = minEnd = .0065f; break;
                case R26TracerStyle.Beam:
                    startScale = .0032f; endScale = .0048f; minStart = .0038f; minEnd = .0056f; break;
                case R26TracerStyle.Team:
                    startScale = endScale = .0056f; minStart = minEnd = .0062f; break;
                case R26TracerStyle.Ribbon:
                    startScale = endScale = .0046f; minStart = minEnd = .0052f; break;
                default:
                    R26CombatFxTracer.Present(line, eye); return;
            }

            float expand = 1f;
            Color tint = style == R26TracerStyle.Team ? line.endColor : Color.white;
            if (holdAge >= 0f)
            {
                float hold = HoldSeconds(style, sniper);
                float progress = hold > 0f ? Mathf.Clamp01(holdAge / hold) : 1f;
                float fade = 1f - progress * progress * progress;
                if (style == R26TracerStyle.Ribbon)
                {
                    expand = Mathf.Lerp(1f, 1.35f, progress);
                    line.startColor = new Color(tint.r, tint.g, tint.b, fade * .78f);
                    line.endColor = new Color(tint.r, tint.g, tint.b, fade);
                }
                else
                {
                    line.startColor = line.endColor = new Color(tint.r, tint.g, tint.b, fade);
                }
            }
            else
            {
                line.startColor = line.endColor = new Color(tint.r, tint.g, tint.b, 1f);
            }

            float startDistance = Vector3.Distance(eye, line.GetPosition(0));
            float endDistance = Vector3.Distance(eye, line.GetPosition(1));
            line.startWidth = Mathf.Clamp(startDistance * startScale * expand, minStart, MaxWidth);
            line.endWidth = Mathf.Clamp(endDistance * endScale * expand, minEnd, MaxWidth);
        }

        public void Dispose()
        {
            foreach (var material in materials) UnityEngine.Object.Destroy(material);
        }
    }
}
#endif
