#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Reflection;
using UnityEngine;
using Ashfall.Core;
using Ashfall.Modules.Player;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI;

namespace Ashfall.Editor.Playable
{
    /// <summary>0.5.4, part "stick" of tools/speed-pit/menu.sh: the jetpack on a click of the left stick, on a real rig on a plate of its own, fed with made up controllers.</summary>
    public static partial class V040PitMenuCapture
    {
        const float StickDt = 1f / 72f;
        static void Drive(R23VRRig rig, float push, bool click, bool jump, float grip, float seconds)
        {
            for (float t = 0f; t < seconds - .0001f; t += StickDt)
            {
                var left = new HandSample { Tracked = true, Position = new Float3(-.2f, 1.2f, 0), StickY = push, Click = click, Primary = jump, Grip = grip }; var right = new HandSample { Tracked = true, Position = new Float3(.2f, 1.2f, 0) };
                rig.SmokeTrackedHands(left, right); bool gripSprint = (bool)typeof(R23VRRig).GetField("gripSprint", Hidden).GetValue(rig);
                typeof(R23VRRig).GetMethod("Advance", Hidden).Invoke(rig, new object[] { R23InputProjection.Sample(true, true, new Float3(0, 1.7f, 0), left, right, false, 1, false, gripSprint), StickDt });
            }
        }
        static IEnumerator StickJet()
        {
            var was = SpeedControlsConfig.JetpackTrigger; float volume = AudioListener.volume; var site = new Vector3(4000, 300, 4000); var plate = GameObject.CreatePrimitive(PrimitiveType.Cube); plate.transform.position = site + new Vector3(0, -.5f, 0); plate.transform.localScale = new Vector3(400, 1, 400);
            var body = new GameObject("Stick jet rig"); var rig = body.AddComponent<R23VRRig>(); rig.Initialize(site, site + Vector3.forward); rig.enabled = false; rig.Head.enabled = false; foreach (var l in rig.Head.GetComponents<AudioListener>()) l.enabled = false; rig.GameplayBlocked = false; Physics.SyncTransforms();
            Action stand = () => { rig.SetSpawn(site, site + Vector3.forward); Physics.SyncTransforms(); Drive(rig, 0, false, false, 0, 6f); }; Func<float> up = () => rig.transform.position.y - site.y;
            foreach (bool grip in new[] { false, true })
            {
                string how = grip ? "sprint on the grip" : "sprint on the click"; SpeedControlsConfig.JetpackTrigger = SpeedJetpackTrigger.JumpButton; rig.ApplySettings(new R23UiSettings(gripSprint: grip)); Need(SpeedControlsConfig.StickJets, how + ": the stick flies by default"); stand(); Need(rig.Supported && !rig.StickJetting, how + ": standing");
                Drive(rig, 1, false, false, 0, .3f); Drive(rig, 1, true, false, 0, .1f); Drive(rig, 1, false, false, 0, .7f);
                if (grip) Need(rig.Jetting && up() > 1f, how + ": a click on the ground lifts off (" + up().ToString("0.0") + " m)"); else Need(!rig.StickJetting && !rig.Jetting && up() < .1f && rig.SprintTier == 1, how + ": a click on the ground sprints (tier " + rig.SprintTier + ", " + up().ToString("0.00") + " m)");
                stand(); Drive(rig, 1, false, false, 0, .2f); Drive(rig, 1, false, true, 0, .1f); Drive(rig, 1, false, false, 0, .15f); bool jumped = !rig.Supported; Drive(rig, 1, true, false, 0, .1f); Need(jumped && rig.StickJetting, how + ": jump, then click"); Drive(rig, 1, false, false, 0, 1f); float high = up(); Need(rig.Jetting && high > 2f, how + ": it burns on with the stick pushed and nothing held (" + high.ToString("0.0") + " m)");
                Drive(rig, 0, false, false, 0, .1f); Need(!rig.StickJetting && !rig.Jetting, how + ": let the stick go and it stops"); Drive(rig, 1, true, false, 0, .1f); Drive(rig, 1, false, false, 0, .2f); Need(rig.Jetting, how + ": clicked again in the air"); Drive(rig, 1, true, false, 0, .1f); Need(!rig.Jetting, how + ": a click ends it too");
                Drive(rig, 1, false, false, 0, 6f); Need(rig.Supported && !rig.Jetting && up() < .1f, how + ": it lands and walks on (" + up().ToString("0.00") + " m)"); Drive(rig, 1, false, false, 0, 1f); Need(rig.Supported && !rig.StickJetting, how + ": and stays down");
                stand(); Drive(rig, 1, false, true, 0, .1f); Drive(rig, 1, false, false, 0, .15f); Drive(rig, 1, true, false, 0, .1f); float t = 0f; while (rig.StickJetting && t < 20f) { Drive(rig, 1, false, false, 0, .1f); t += .1f; } Need(t > .5f && t < 19f, how + ": an empty tank ends it, after " + t.ToString("0.0") + " s"); bool again = false; for (int i = 0; i < 80; i++) { Drive(rig, 1, false, false, 0, .1f); again |= rig.Jetting; } Need(!again, how + ": it does not start again by itself");
                stand(); Drive(rig, 0, false, true, 0, .05f); Drive(rig, 0, false, false, 0, .1f); Drive(rig, 0, false, true, 0, .8f); Need(rig.Jetting, how + ": X in the air flies as before"); Drive(rig, 0, false, false, 0, .1f); Need(!rig.Jetting, how + ": and stops when it is let go");
                rig.TraversalInputAllowed = false; stand(); Drive(rig, 1, false, true, 0, .1f); Drive(rig, 1, false, false, 0, .1f); Drive(rig, 1, true, false, 0, .1f); Drive(rig, 1, false, false, 0, .3f); Need(!rig.StickJetting && !rig.Jetting, how + ": no jetpack where there is none"); rig.TraversalInputAllowed = true; yield return null;
            }
            SpeedControlsConfig.JetpackTrigger = SpeedJetpackTrigger.LeftStickClick; rig.ApplySettings(new R23UiSettings(gripSprint: true)); stand(); Drive(rig, 1, true, false, 0, .1f); Drive(rig, 1, false, false, 0, 1f); Need(rig.Jetting && up() > 1f, "JETPACK on L-STICK CLICK alone: off the ground (" + up().ToString("0.0") + " m)"); Drive(rig, 0, false, false, 0, .1f); Need(!rig.Jetting, "and it ends with the stick");
            stand(); Drive(rig, 1, false, true, 0, .1f); Drive(rig, 1, false, false, 0, .1f); Drive(rig, 1, false, true, 0, .5f); Need(!rig.Jetting, "there X only jumps");
            SpeedControlsConfig.JetpackTrigger = was; AudioListener.volume = volume; UnityEngine.Object.Destroy(body); UnityEngine.Object.Destroy(plate);
        }
    }
}
#endif
