#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Speed.AllNighter;
using Ashfall.Modules.Flight;
using Ashfall.Modules.Player;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// What a LOUD RULE does to the world on this device: the pull of the ground, the dark, HEAT that never cools. The rules themselves
    /// (blades, one hit, tanks) live in the match rules. Everything goes back to normal the moment the match is over.
    /// </summary>
    public sealed class SpeedLoud : MonoBehaviour
    {
        static readonly int LightsOutId = Shader.PropertyToID("_SpeedLightsOut");
        R23VRRig rig; Light glow; World.R27ForgeEnvironment dark; SpeedNightFx fx; Vector3 gravity; bool pulled; float shade;

        public void Initialize(R23VRRig owner) { rig = owner; gravity = Physics.gravity; Shader.SetGlobalFloat(LightsOutId, 0f); }
        void OnDestroy() { LoudRules.Run(LoudRules.Kind.None); Pull(false); Dark(null); Shader.SetGlobalFloat(LightsOutId, 0f); }

        /// <summary>rules: the running match's, or null between matches.</summary>
        internal void Step(float dt, R24PlayableMatchRules rules, World.R23PlayableMap map, bool live)
        {
            LoudRules.Run(rules != null ? rules.Loud : LoudRules.Kind.None);
            Pull(LoudRules.On(LoudRules.Kind.LowGravity));
            SpeedHeat.FloorMod = LoudRules.On(LoudRules.Kind.WarpNight) ? 50f : 0f;
            bool night = LoudRules.On(LoudRules.Kind.LightsOut);
            Dark(night && map != null ? map.ForgeEnvironment : null);
            float to = night ? 1f : 0f; if (shade != to) { shade = Mathf.MoveTowards(shade, to, dt * 1.2f); Shader.SetGlobalFloat(LightsOutId, shade); }
            if (glow != null) { if (night && live) OwnGlow(); else glow.enabled = false; }
            else if (night && live && rig != null && rig.Head != null) MakeGlow();
            if (night) OtherGlows();
        }

        void Pull(bool low)
        {
            if (pulled == low) return; pulled = low; float share = low ? LoudRules.LowGravityShare : 1f;
            R26FreefallTuning.Pull = PlayerTuning.Pull = share; PlayerTuning.JumpGain = low ? 1.5f : 1f; Physics.gravity = gravity * share;
        }

        void Dark(World.R27ForgeEnvironment next)
        {
            if (ReferenceEquals(dark, next)) return;
            if (dark != null) dark.Blackout(false); dark = next; if (dark != null) dark.Blackout(true);
        }

        void MakeGlow()
        {
            var go = new GameObject("HEAT glow"); go.transform.SetParent(rig.Head.transform, false); go.transform.localPosition = new Vector3(0f, -.25f, .15f);
            glow = go.AddComponent<Light>(); glow.type = LightType.Point; glow.shadows = LightShadows.None; glow.renderMode = LightRenderMode.ForcePixel;
        }

        /// <summary>You carry your own light. The hotter you are, the farther you see, and the farther you are seen.</summary>
        void OwnGlow()
        {
            float heat = SpeedHeat.Meter != null ? Mathf.Clamp01(SpeedHeat.Meter.Value / 100f) : 0f; bool warp = SpeedHeat.Live;
            glow.enabled = true; glow.range = warp ? 34f : Mathf.Lerp(8f, 22f, heat); glow.intensity = warp ? 3.4f : Mathf.Lerp(.7f, 2f, heat);
            glow.color = warp ? new Color(1f, .82f, .35f) : Color.Lerp(new Color(.55f, .45f, 1f), new Color(1f, .42f, .12f), heat);
        }

        void OtherGlows()
        {
            if (rig == null || rig.Head == null) return;
            if (SpeedNightFx.Active == null) { fx = new GameObject("Lights out fx").AddComponent<SpeedNightFx>(); fx.transform.SetParent(transform, false); fx.Initialize(rig.Head.transform); }
            SpeedRoomRoads.Lanterns(SpeedNightFx.Active);
            var bots = R26BotRuntime.Active; if (bots == null) return; Vector3 at; float speed; bool friend;
            for (int i = 0; i < bots.BodyCount; i++)
            {
                if (!bots.ReadGlow(i, out at, out speed, out friend)) continue;
                float hot = Mathf.Clamp01((speed - 4f) / 30f); var colour = friend ? new Color(.35f, .75f, 1f) : Color.Lerp(new Color(1f, .25f, .10f), new Color(1f, .8f, .3f), hot); colour.a = .16f + .5f * hot;
                SpeedNightFx.Active.Glow(at, .55f + .75f * hot, colour);
            }
        }
    }
}
#endif
