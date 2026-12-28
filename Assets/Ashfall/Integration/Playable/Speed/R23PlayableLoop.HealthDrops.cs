#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Integration.Playable
{
    // Warp Speed playtest 1: health drops on death (SpeedHealthDrops). Offline: a bot's death drops a health banana
    // the local player heals from by touch; every peer marks health drops with a halo and beam. LAN drops and LAN
    // touch heals are host work (Networking/R26LanLobby.HealthDrops.cs); this file never heals in LAN.
    public sealed partial class R23PlayableLoop
    {
        const int HealthMarkerCount = 12;
        readonly string[] offlineHealthIds = new string[16];
        readonly double[] offlineHealthExpiry = new double[16];
        long offlineHealthSerial;
        Transform healthMarkerRoot;
        readonly Transform[] healthMarkers = new Transform[HealthMarkerCount];
        Vector3 healthPreviousBody;
        bool healthPreviousValid;

        bool HealthDropsLan(out R24LanLobby lobby)
        {
            lobby = LanSession != null ? LanSession.Lobby : null;
            return lobby != null && (lobby.State == R24LanLobbyState.Hosting || lobby.State == R24LanLobbyState.Connected);
        }

        void StepHealthDrops(bool hardware, bool blocked)
        {
            bool inMatch = Ready && roundStarted && !switchingMap && Consumables != null;
            R24LanLobby lobby;
            bool lan = HealthDropsLan(out lobby);
            if (!inMatch)
            {
                SpeedHealthDrops.ClearPendingOffline();
                ClearOfflineHealthDrops(true);
                HideHealthMarkers(0);
                healthPreviousValid = false;
                return;
            }

            // Offline: turn queued bot deaths into world bananas on the floor under the body.
            if (!lan && ActualMatchRules != null && ActualMatchRules.ItemEnabled(SpeedHealthDrops.Kind))
            {
                for (int i = 0; i < SpeedHealthDrops.PendingOfflineCount; i++)
                    SpawnOfflineHealthDrop(SpeedHealthDrops.PendingOffline(i));
            }
            SpeedHealthDrops.ClearPendingOffline();
            ExpireOfflineHealthDrops(lan);

            // Offline touch heal for the local player.
            Vector3 body = Rig != null ? Rig.transform.position + Vector3.up * .9f : Vector3.zero;
            if (!lan && hardware && !blocked && Rig != null && Rig.Head != null && MatchLocalAlive && Gameplay.Health < Ashfall.Modules.HealthStates.HealthService.MaxHealth - .5f)
            {
                Vector3 from = healthPreviousValid ? healthPreviousBody : body;
                Vector3 head = Rig.Head.transform.position;
                bool lt = Rig.LeftInput.Tracked && Rig.Left != null, rt = Rig.RightInput.Tracked && Rig.Right != null;
                Vector3 l = lt ? Rig.Left.position : Vector3.zero, r = rt ? Rig.Right.position : Vector3.zero;
                for (int i = 0; i < offlineHealthIds.Length; i++)
                {
                    string id = offlineHealthIds[i];
                    if (id == null) continue;
                    Vector3 at; Quaternion rotation; bool owned;
                    if (!Consumables.TryReadWorldItem(id, out at, out rotation, out owned) || owned) continue;
                    if (!SpeedHealthDrops.Touches(at, from, body, head, lt, l, rt, r)) continue;
                    if (!TryApplyGain(SpeedHealthDrops.HealAmount, 0f, false)) continue;
                    Consumables.RetireUnownedWorldItem(id);
                    offlineHealthIds[i] = null;
                    SpeedModifierBus.RaiseSfx("boost_pickup", at, .9f);
                    if (SpeedBoosts != null) SpeedBoosts.Sparks(at, SpeedPalette.Crimson, 22, Vector3.zero);
                }
            }
            healthPreviousBody = body;
            healthPreviousValid = Rig != null;

            StepHealthMarkers(lan, lobby);
        }

        void SpawnOfflineHealthDrop(Vector3 feet)
        {
            int slot = -1;
            for (int i = 0; i < offlineHealthIds.Length; i++) if (offlineHealthIds[i] == null) { slot = i; break; }
            if (slot < 0) return;
            Vector3 at;
            float depth = Map != null ? Mathf.Max(3f, Map.Bounds.size.y + 5f) : 50f;
            if (!TryDeathDropFloor(feet, depth, out at)) at = feet + Vector3.up * .3f;
            string id = "offline" + SpeedHealthDrops.IdTag + checked(++offlineHealthSerial).ToString(System.Globalization.CultureInfo.InvariantCulture);
            if (!Consumables.Spawn(id, SpeedHealthDrops.Kind, at, false)) return;
            offlineHealthIds[slot] = id;
            offlineHealthExpiry[slot] = Time.unscaledTimeAsDouble + R26DeathLootLayout.Lifetime;
        }

        void ExpireOfflineHealthDrops(bool lan)
        {
            double now = Time.unscaledTimeAsDouble;
            for (int i = 0; i < offlineHealthIds.Length; i++)
            {
                string id = offlineHealthIds[i];
                if (id == null) continue;
                Vector3 at; Quaternion rotation; bool owned;
                bool present = Consumables.TryReadWorldItem(id, out at, out rotation, out owned);
                if (present && owned) { offlineHealthIds[i] = null; continue; }   // gripped: it is a normal banana now
                if (!present) { offlineHealthIds[i] = null; continue; }
                if (lan || now >= offlineHealthExpiry[i]) { Consumables.RetireUnownedWorldItem(id); offlineHealthIds[i] = null; }
            }
        }

        void ClearOfflineHealthDrops(bool retire)
        {
            for (int i = 0; i < offlineHealthIds.Length; i++)
            {
                if (offlineHealthIds[i] != null && retire && Consumables != null) Consumables.RetireUnownedWorldItem(offlineHealthIds[i]);
                offlineHealthIds[i] = null;
            }
        }

        // ---------------------------------------------------------------- markers (every peer)

        void StepHealthMarkers(bool lan, R24LanLobby lobby)
        {
            int shown = 0;
            for (int i = SpeedHealthDrops.WorldCount - 1; i >= 0; i--)
            {
                string id = SpeedHealthDrops.WorldId(i);
                Vector3 at; Quaternion rotation; bool owned;
                bool present = Consumables.TryReadWorldItem(id, out at, out rotation, out owned);
                bool available = present && !owned;
                if (available && lan)
                {
                    R24LanFoodState food;
                    available = lobby.TryReadFood(id, out food) && food.Owner == "" && !food.Consumed;
                }
                if (!present || owned) { SpeedHealthDrops.ForgetWorld(i); continue; }
                if (!available || shown >= HealthMarkerCount) continue;
                var marker = HealthMarker(shown++);
                if (marker == null) continue;
                marker.position = at;
                if (!marker.gameObject.activeSelf) marker.gameObject.SetActive(true);
            }
            HideHealthMarkers(shown);
        }

        void HideHealthMarkers(int from)
        {
            for (int i = from; i < HealthMarkerCount; i++)
                if (healthMarkers[i] != null && healthMarkers[i].gameObject.activeSelf) healthMarkers[i].gameObject.SetActive(false);
            if (from == 0 && !Ready) SpeedHealthDrops.ClearWorld();
        }

        Transform HealthMarker(int index)
        {
            if (healthMarkers[index] != null) return healthMarkers[index];
            if (healthMarkerRoot == null)
            {
                healthMarkerRoot = new GameObject("Warp Speed health drop markers").transform;
                healthMarkerRoot.SetParent(transform, false);
            }
            var glow = SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive, false, .35f, 5f);
            var marker = new GameObject("Health drop marker " + index).transform;
            marker.SetParent(healthMarkerRoot, false);
            var halo = new GameObject("Halo");
            halo.transform.SetParent(marker, false);
            halo.transform.localPosition = Vector3.up * .12f;
            SpeedGlowMaterials.Attach(halo, SpeedHealthDrops.HaloMesh, glow);
            var beam = new GameObject("Beam");
            beam.transform.SetParent(marker, false);
            SpeedGlowMaterials.Attach(beam, SpeedHealthDrops.BeamMesh, glow);
            marker.gameObject.SetActive(false);
            healthMarkers[index] = marker;
            return marker;
        }
    }
}
#endif
