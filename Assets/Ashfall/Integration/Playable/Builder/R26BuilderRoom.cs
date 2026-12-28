#if UNITY_6000_0_OR_NEWER
namespace Ashfall.Integration.Playable.Builder
{
    // r24 BUILDER: the creation every member of a room sees. Offline, R26Builder shows the player's own switched-on
    // creation; in a room it shows Shared instead (null = nothing), so host and guests always agree on the geometry.
    // (Seam file: the BUILDER-NET sub-workstream owns the transport that fills it in.)
    public static class R26BuilderRoom
    {
        // The creation for the room's current map, or null. Set a new document object and bump Revision to change it.
        public static R26BuilderDocument Shared { get; private set; }
        public static int Revision { get; private set; }
        internal static void Sync(Networking.R24LanLobby lobby)
        {
            var doc = lobby.BuilderReady ? lobby.BuilderDocument : null;
            if (doc == null) Clear();
            else if (doc != Shared) Publish(doc);
        }
        public static void Publish(R26BuilderDocument doc) { Shared = doc; Revision++; }
        public static void Clear() { if (Shared == null) return; Shared = null; Revision++; }
    }
}
#endif
