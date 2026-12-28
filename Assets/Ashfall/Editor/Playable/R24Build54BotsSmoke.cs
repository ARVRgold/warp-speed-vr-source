#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Input;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.World;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    public sealed class R24Build54BotsSmoke
    {
        const BindingFlags Members = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
        readonly List<string> evidence = new List<string>();

        static object Field(object instance, string name) => instance.GetType().GetField(name, Members).GetValue(instance);
        static object Call(object instance, string name, params object[] args) =>
            instance.GetType().GetMethod(name, Members).Invoke(instance, args);
        static void Set(object instance, string name, object value) =>
            instance.GetType().GetField(name, Members).SetValue(instance, value);

        void Check(bool condition, string label)
        {
            if (!condition) throw new InvalidOperationException(label);
            evidence.Add(label);
            Debug.Log("BUILD54 BOTS PASS " + label);
        }

        public IEnumerator Run()
        {
            string failure = null;
            IEnumerator checks = Scenarios();
            while (true)
            {
                try { if (!checks.MoveNext()) break; }
                catch (Exception e) { failure = e.ToString(); break; }
                yield return checks.Current;
            }
            R23SmokeControl.Finish(failure == null, string.Join("\n", evidence) + "\n" + failure);
        }

        // 0.2.0 ships Forge maps only (no Paintball): the scenarios run on the default shipped map.
        static string ShippedMap()
        {
            var all = R23MapCatalog.AvailableMaps;
            foreach (var choice in all) if (choice != null && choice.Id == R23MapCatalog.DefaultId) return choice.Id;
            return all.Length > 0 ? all[0].Id : R23MapCatalog.DefaultId;
        }
        IEnumerator Scenarios()
        {
            R23PlayableLoop loop = null;
            float limit = Time.realtimeSinceStartup + 85;
            while ((loop == null || !loop.Ready) && Time.realtimeSinceStartup < limit)
            {
                loop = UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>();
                yield return null;
            }
            Check(loop != null && loop.Ready, "XR-off Root ready");
            loop.ReturnToLobby();
            Check(loop.UI.SetSelectedMap(ShippedMap()), "Selected installed " + ShippedMap() + " from the map catalog");
            loop.UI.OpenMatchRules();
            loop.UI.SelectMatchPreset("team_revive");
            foreach (var setting in new Dictionary<string, object>
            {
                ["starting_health"] = 80, ["starting_shield"] = 65, ["protection"] = 0f, ["zone_damage"] = 50f,
                ["rounds"] = 1, ["damage"] = 1.5f
            }) Check(loop.UI.SetMatchRule(setting.Key, setting.Value), "Accepted option " + setting.Key);
            Check(loop.UI.RequestMatchStart(), "Started through actual match UI");
            var runtime = R26BotRuntime.Active;
            var bots = (IList)Field(runtime, "bots");
            limit = Time.realtimeSinceStartup + 85;
            while ((!loop.MatchActive || bots.Count != 7) && Time.realtimeSinceStartup < limit) yield return null;
            Check(loop.MatchActive && bots.Count == 7, "Seven deployed bots on " + loop.Map.MapId + " | " + loop.MatchStatus);
            var allies = new List<object>();
            var enemies = new List<object>();
            var player = loop.Gameplay.LocalMatchHealth;
            Check(player.Health == 100 && player.Shield == 100, "Player starts with full pools despite custom revive settings");
            for (int i = 0; i < bots.Count; i++)
            {
                runtime.ReadMarker(i, out int team, out Vector3 feet, out bool inactive);
                (team == loop.LocalMatchTeam ? allies : enemies).Add(bots[i]);
                Check(!inactive && !loop.Map.IsBelowFallFailsafe(feet.y) &&
                    (float)Field(bots[i], "Health") == player.Health &&
                    (float)Field(bots[i], "Shield") == player.Shield, "Bot " + (i + 1) + " shares player starting pools " + player.Health + "/" + player.Shield);
            }
            Check(allies.Count == 3 && enemies.Count == 4, "Six requested bots produce Four vs Four including player");
            Check((int)Field(bots[0], "Style") == 316, "First round uses Tower Head outfit");
            var probe = enemies[0];
            loop.Gameplay.ApplyPlayerDamage(20);
            Call(runtime, "Damage", probe, 20f, "player", false);
            Check((float)Field(probe, "Health") == loop.Gameplay.Health &&
                (float)Field(probe, "Shield") == loop.Gameplay.Shield && loop.Gameplay.Shield == 70, "Damage multiplier and shield absorption match the player");
            Call(runtime, "Damage", probe, 500f, "player", false);
            Call(runtime, "Present", probe);
            Check((bool)Field(probe, "Downed") && !(bool)Field(Field(probe, "Avatar"), "visible"), "Enemy downed avatar hidden");
            Check(loop.MatchActive, "Other opposing survivors keep round active");
            Check(!(bool)Call(runtime, "CompletePaddle", "botmove/" + Field(probe, "Index")), "Enemy rescue is refused by the default rule");
            Call(runtime, "Damage", allies[0], 500f, "player", false);
            Check((bool)Call(runtime, "CompletePaddle", "botmove/" + Field(allies[0], "Index")), "Actual bot paddle route revives a downed ally");
            Check((float)Field(allies[0], "Health") == 80 && (float)Field(allies[0], "Shield") == 65, "Revived bot receives custom pools");
            var map = loop.GetComponentInChildren<R24TacticalMap>(true);
            Check(map != null, "Actual tactical map owner found");
            map.Sample(true, true);
            Check(map.Opened && !map.TryReadTeamMarker("botmove/0", out _) && map.TryReadTeamMarker("botmove/1", out _), "Tactical map omits enemy ghost and retains ally marker");

            foreach (object enemy in enemies)
            {
                if (enemy == enemies[3]) break;
                var body = (R26BotBody)Field(enemy, "Body");
                body.Teleport(new R26Vec(body.Feet.X, -10000, body.Feet.Z), body.Yaw);
            }
            yield return null;
            yield return null;
            Check(!(bool)Field(probe, "Downed") && (int)Field(probe, "Deaths") == 1, "Downed fall eliminates without counting a second death");
            Check((bool)Field(enemies[1], "Dead") && !(bool)Field(enemies[1], "Downed"), "Living fall directly eliminates");
            Check(loop.MatchActive, "Last opposing survivor keeps Team Revive active");

            var last = enemies[3];
            var lastBody = (R26BotBody)Field(last, "Body");
            var outside = new R26Vec(10000, lastBody.Feet.Y, 10000);
            limit = Time.realtimeSinceStartup + 15;
            float shield = (float)Field(last, "Shield");
            while ((float)Field(last, "Health") == 100 && Time.realtimeSinceStartup < limit)
            {
                lastBody.Teleport(outside, lastBody.Yaw);
                yield return null;
            }
            Check((float)Field(last, "Health") < 100 && (float)Field(last, "Shield") == shield, "Actual zone consumes health through shield");
            while (loop.MatchActive && Time.realtimeSinceStartup < limit)
            {
                lastBody.Teleport(outside, lastBody.Yaw);
                yield return null;
            }
            Check(!loop.MatchActive && loop.MatchStatus.Contains("VICTORY") && (bool)Field(last, "Downed"),
                "Final opposing zone knockdown ends Team Revive with victory");

            loop.RestartMatch();
            limit = Time.realtimeSinceStartup + 20;
            while ((bots.Count != 7 || ReferenceEquals(bots[0], probe) || (int)Field(bots[0], "Style") == 316) &&
                Time.realtimeSinceStartup < limit) yield return null;
            Check(bots.Count == 7 && (int)Field(bots[0], "Style") == 328, "Next match rotates to Elite Tank");
            Call(runtime, "SetMode", "zombie");
            Check((int)Field(bots[0], "Style") == 293 && ((R26RemoteEquipment)Field(bots[0], "Equipment")).Profile == "katana",
                "Zombie mode equips a zombie outfit and katana on the running match");
            foreach (int style in new[] { 320, 321, 462, 600, 293 })
                Check((int)Call(runtime, "NextOutfit") == style, "Zombie mode rotates to catalog outfit " + style);
            foreach (string preset in new[] { "team_respawn", "free_for_all" })
            {
                loop.ReturnToLobby();
                loop.UI.OpenMatchRules();
                Check(loop.UI.SetSelectedMap(ShippedMap()), preset + " selected installed map " + ShippedMap());
                loop.UI.SelectMatchPreset(preset);
                Check(!loop.UI.SetMatchRule("starting_health", 80) && !loop.UI.SetMatchRule("starting_shield", 65),
                    preset + " disables revive pool configuration");
                Check(loop.UI.SetMatchRule("respawn_delay", 1f) && loop.UI.SetMatchRule("protection", 0f),
                    preset + " accepted respawn fixture controls");
                Call(runtime, "SetMode", "move");
                Check(loop.UI.RequestMatchStart(), preset + " started through actual match UI");
                limit = Time.realtimeSinceStartup + 85;
                while ((!loop.MatchActive || bots.Count == 0) && Time.realtimeSinceStartup < limit) yield return null;
                Check(loop.MatchActive && bots.Count > 0, preset + " loaded player and bots");
                var respawning = bots[0];
                Check(loop.Gameplay.Health == 100 && loop.Gameplay.Shield == 100 &&
                    (float)Field(respawning, "Health") == 100 && (float)Field(respawning, "Shield") == 100,
                    preset + " spawned player and bot at 100/100");
                Call(runtime, "Damage", respawning, 500f, "player", false);
                Check((bool)Field(respawning, "Dead"), preset + " actual bot damage produced death");
                Check(loop.Gameplay.ApplyDirectPlayerDamage(1000), preset + " actual player damage produced death");
                limit = Time.realtimeSinceStartup + 15;
                while (((bool)Field(respawning, "Dead") || loop.Gameplay.Health <= 0) &&
                    Time.realtimeSinceStartup < limit) yield return null;
                Check(!(bool)Field(respawning, "Dead") && loop.Gameplay.Health == 100 && loop.Gameplay.Shield == 100 &&
                    (float)Field(respawning, "Health") == 100 && (float)Field(respawning, "Shield") == 100,
                    preset + " restored player and bot to 100/100 after death");
            }
            loop.ReturnToLobby();
        }
    }
}
#endif
