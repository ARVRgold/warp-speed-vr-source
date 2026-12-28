#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Builder
{
    public sealed partial class R26Builder
    {
        // Sites are collected only when a player or bot requests placement. Hosting and joining use
        // the selected room overlay, while solo uses the locally active creation.
        internal static bool HasSpawnOverlay(R23PlayableLoop root)
        {
            var b=Instance;
            return b!=null && b.loop==root && b.Phase==R26BuilderPhase.Off &&
                (R26BuilderRoom.Shared!=null || !string.IsNullOrEmpty(b.ActiveMap));
        }
        internal static void StockSpawnAnchors(R23PlayableLoop root, string map, bool warmup, int team, List<Vector3> points)
        {
            var builder = Instance;
            if (builder == null || builder.loop != root || builder.Phase != R26BuilderPhase.Off || root.Map.MapId != map) return;
            if (R26BuilderRoom.Shared == null && string.IsNullOrEmpty(builder.ActiveMap)) return;
            builder.TickOverlay(true);
            if (builder.scene.BaseMap != map) return;
            foreach (var piece in builder.scene.Pieces)
            {
                if (piece.stock == 0) continue;
                var entry = R242Stock.Piece(piece.stock);
                if (entry.team == 0 || (warmup ? entry.team != -1 : entry.team < 1 || team >= 0 && entry.team != team + 1)) continue;
                var floor = piece.Position - Vector3.up * piece.WorldHalfExtents().y;
                points.Add(root.Map.transform.TransformPoint(floor));
            }
        }
    }
}
#endif
