#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Builder;
using Ashfall.Modules.Networking;
using UnityEngine;

namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanLobby
    {
        const string BuilderData = "playable.builder.data/1", BuilderAck = "playable.builder.ack/1";
        const int ChunkBytes = 512, BudgetFrames = 4;
        const double Interval = .1, AckTimeout = 75;
        sealed partial class Peer
        {
            internal long BuilderRevision, BuilderLoadedEpoch = -1;
            internal int BuilderFrame;
            internal bool BuilderAccepted;
            internal double BuilderUntil, BuilderRetryAt;
        }

        byte[][] builderFrames;
        byte[] builderDigest, builderRejectedDigest, builderBuffer, builderAckFrame;
        int builderOffset, builderStoreRevision = -1;
        long builderGeneration, builderEpoch = -1;
        double builderBudgetAt, builderRefreshAt;
        string builderMap, builderSelection;
        // Opt-in NetBot fixture can withhold a nonempty receipt to exercise the real host timeout.
        internal bool HoldBuilderReceiptForEvidence;
        internal int BuilderFramesSent { get; private set; }
        internal int BuilderFramesReceived { get; private set; }
        internal R26BuilderDocument BuilderDocument { get; private set; }
        internal string BuilderHash { get; private set; }
        internal bool BuilderReady { get { return !nativeMapLoading || builderEpoch != Epoch || builderDigest == null || BuilderHash != null; } }

        bool HasBuilderOffer()
        {
            if (!nativeMapLoading) return false;
            // Loaded reports and activation can run before the first scheduled send in this epoch.
            if (builderEpoch != Epoch) RefreshBuilderHost();
            return builderFrames != null;
        }
        bool BuilderEveryoneReady()
        {
            if (!HasBuilderOffer()) return true;
            foreach (var p in peers.Values) if (p.Admitted && (p.BuilderRevision != builderGeneration || !p.BuilderAccepted)) return false;
            return true;
        }
        bool DeferBuilderLoaded(string connection)
        {
            if (!HasBuilderOffer()) return false;
            var p = peers[connection];
            if (p.BuilderRevision == builderGeneration && p.BuilderAccepted) return false;
            p.BuilderLoadedEpoch = Epoch; return true;
        }
        void SetBuilderDocument(R26BuilderDocument doc, byte[] digest)
        {
            BuilderDocument = doc;
            BuilderHash = BitConverter.ToString(digest).Replace("-", "").ToLowerInvariant();
        }
        void BeginBuilderOffer(byte[] bytes, byte[] digest, R26BuilderDocument doc)
        {
            builderEpoch = Epoch; builderGeneration++; builderDigest = digest;
            SetBuilderDocument(doc, digest);
            builderFrames = new byte[1 + (bytes.Length + ChunkBytes - 1) / ChunkBytes][];
            // Manifest is distinguishable from data by position in the reliable sequence: a new generation always starts here.
            var header = new byte[35]; header[0] = 1; header[1] = (byte)bytes.Length; header[2] = (byte)(bytes.Length >> 8);
            Buffer.BlockCopy(digest, 0, header, 3, 32);
            builderFrames[0] = Packet(PacketKind.Snapshot, BuilderData, OwnActor, header, builderGeneration);
            for (int i = 1, offset = 0; i < builderFrames.Length; i++, offset += ChunkBytes)
            {
                byte[] chunk = new byte[Math.Min(ChunkBytes, bytes.Length - offset)];
                Buffer.BlockCopy(bytes, offset, chunk, 0, chunk.Length);
                builderFrames[i] = Packet(PacketKind.Snapshot, BuilderData, OwnActor, chunk, builderGeneration);
            }
        }

        void RefreshBuilderHost()
        {
            string map = RoomMapId, selection = R26BuilderStore.Settings.activeMap;
            bool newEpoch = builderEpoch != Epoch;
            bool newSelection = builderMap != map || selection != builderSelection;
            int revision = R26BuilderRoomWire.StoreRevision;
            if (!newEpoch && !newSelection && builderStoreRevision == revision) return;
            if (!newEpoch && clock.Now < builderRefreshAt) return;
            builderRefreshAt = clock.Now + .3;
            builderStoreRevision = revision; builderMap = map; builderSelection = selection;
            if (newSelection) builderRejectedDigest = null;
            var src = SelectedMap == null || SelectedMap.Cancelled || String.IsNullOrEmpty(selection) ? null : R26BuilderStore.Load(selection);
            byte[] bytes = R26BuilderRoomWire.Encode(src, map);
            byte[] digest = bytes.Length == 0 ? null : R26BuilderRoomWire.Digest(bytes);
            R26BuilderDocument doc = null;
            if (digest != null && (R26BuilderRoomWire.Equal(digest, builderRejectedDigest) ||
                !R26BuilderRoomWire.Decode(bytes, map, out doc) || doc == null || doc.pieces.Length == 0)) digest = null;
            if (!newEpoch && (digest == builderDigest || R26BuilderRoomWire.Equal(digest, builderDigest))) return;
            // Clearing an announced offer always needs a new map epoch, including during loading.
            if (!newEpoch && SelectedMap != null && (SelectedMap.Active || builderFrames != null && digest == null) &&
                !RestartBuilderMap()) { builderStoreRevision = -1; return; }
            if (digest != null) BeginBuilderOffer(bytes, digest, doc);
            else ClearBuilderOffer();
        }

        void ClearBuilderOffer()
        {
            builderEpoch = Epoch; builderDigest = builderBuffer = builderAckFrame = null;
            builderFrames = null; BuilderHash = null; BuilderDocument = null;
        }
        bool RestartBuilderMap()
        {
            // Preserve a pending match selection. Live geometry changes reopen warm-up.
            var loadingRules = SelectedMap.Active ? null : SelectedMap.Rules;
            return BeginMapCore(MapId, MapManifestHash, loadingRules, loadingRules == null ? 0 : roundSeed,
                loadingRules == null ? 0 : roundNumber, SelectedMap.SourceRules, restartLoading: true);
        }
        void BuilderTimeout()
        {
            if (!RestartBuilderMap()) return;
            Debug.LogWarning("Builder acknowledgement timed out. Reopening the base map without the creation.");
            builderRejectedDigest = builderDigest;
            ClearBuilderOffer();
        }

        partial void ReceiveBuilder(string connection, Peer sender, Packet packet, ref bool handled)
        {
            if (sender == null && packet.FeatureId == BuilderData) { handled = true; BuilderFramesReceived++; ReadBuilderData(packet); }
            if (sender != null && packet.FeatureId == BuilderAck) { handled = true; BuilderFramesReceived++; ReadBuilderAck(connection, sender, packet); }
        }

        partial void TickBuilderRoom()
        {
            if (!nativeMapLoading) return;
            if (State == R24LanLobbyState.Connected)
            {
                if (builderEpoch != Epoch) ClearBuilderOffer();
                if (builderAckFrame != null && !HoldBuilderReceiptForEvidence && Send(serverPeer, builderAckFrame))
                { BuilderFramesSent++; builderAckFrame = null; }
                return;
            }
            if (State != R24LanLobbyState.Hosting) return;
            RefreshBuilderHost();
            if (builderFrames == null || clock.Now < builderBudgetAt) return;
            builderBudgetAt = clock.Now + Interval;
            foreach (var entry in peers)
            {
                var p = entry.Value; if (!p.Admitted) continue;
                if (p.BuilderRevision != builderGeneration)
                {
                    p.BuilderRevision = builderGeneration; p.BuilderFrame = 0; p.BuilderAccepted = false;
                    p.BuilderUntil = clock.Now + AckTimeout;
                }
                if (!p.BuilderAccepted && clock.Now >= p.BuilderUntil) { BuilderTimeout(); return; }
            }
            // Send after gameplay, share the budget room-wide, and never overtake the map/roster frames on admission or epoch change.
            for (int slot = 0; slot < BudgetFrames; slot++)
            {
                Peer next = null; string address = null;
                foreach (var entry in peers)
                {
                    var p = entry.Value;
                    if (p.Admitted && p.BuilderRetryAt <= clock.Now && p.MapState == null && p.Roster == null && p.BuilderFrame < builderFrames.Length &&
                        (next == null || p.BuilderFrame < next.BuilderFrame))
                    { next = p; address = entry.Key; }
                }
                if (next == null) break;
                if (Send(address, builderFrames[next.BuilderFrame])) { next.BuilderFrame++; BuilderFramesSent++; }
                else next.BuilderRetryAt = builderBudgetAt;
            }
        }

        void ReadBuilderAck(string connection, Peer p, Packet packet)
        {
            if (!nativeMapLoading || builderFrames == null || builderEpoch != Epoch || packet.Sequence != builderGeneration || p.BuilderRevision != builderGeneration ||
                p.BuilderFrame != builderFrames.Length || !R26BuilderRoomWire.Equal(packet.Payload, builderDigest)) return;
            p.BuilderAccepted = true;
            if (p.BuilderLoadedEpoch == Epoch)
            {
                p.BuilderLoadedEpoch = -1; ApplyMapLoaded(connection, p.Actor, MapManifestHash);
            }
        }
        void ReadBuilderData(Packet p)
        {
            if (!nativeMapLoading || p.Sequence <= 0 || p.Sequence < builderGeneration) return;
            var data = p.Payload;
            if (p.Sequence > builderGeneration)
            {
                if (data.Length != 35 || data[0] != 1) return;
                int size = data[1] | (data[2] << 8);
                if (size == 0 || size > R26BuilderRoomWire.MaxBytes) return;
                ClearBuilderOffer();
                builderGeneration = p.Sequence; builderOffset = 0;
                builderDigest = new byte[32]; Buffer.BlockCopy(data, 3, builderDigest, 0, 32);
                builderBuffer = new byte[size];
            }
            else
            {
                if (builderBuffer == null || builderEpoch != Epoch) return;
                if (data.Length != Math.Min(ChunkBytes, builderBuffer.Length - builderOffset))
                { builderBuffer = null; return; }
                Buffer.BlockCopy(data, 0, builderBuffer, builderOffset, data.Length); builderOffset += data.Length;
            }
            if (builderOffset != builderBuffer.Length) return;
            var bytes = builderBuffer; builderBuffer = null;
            R26BuilderDocument doc;
            if (!R26BuilderRoomWire.Equal(R26BuilderRoomWire.Digest(bytes), builderDigest) ||
                !R26BuilderRoomWire.Decode(bytes, RoomMapId, out doc) || doc == null || doc.pieces.Length == 0) return;
            SetBuilderDocument(doc, builderDigest);
            builderAckFrame = Packet(PacketKind.Command, BuilderAck, OwnActor, builderDigest, builderGeneration);
        }
    }
}
#endif
