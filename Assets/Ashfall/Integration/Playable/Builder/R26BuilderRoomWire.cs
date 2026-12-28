#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using UnityEngine;

namespace Ashfall.Integration.Playable.Builder
{
    internal static class R26BuilderRoomWire
    {
        internal const int PieceBytes = 36, StockPieceBytes = 40, MaxBytes = 5 + 24 + 128 + StockPieceBytes * R26BuilderRules.MaxPieces;
        internal static readonly byte[] Empty = new byte[0];
        static readonly Encoding Text = new UTF8Encoding(false, true);
        internal static int StoreRevision { get; private set; }

        static R26BuilderRoomWire()
        {
            R26BuilderStore.MapsChanged += Changed;
            R26BuilderStore.SettingsChanged += Changed;
        }
        static void Changed() { StoreRevision++; }

        internal static byte[] Digest(byte[] bytes)
        {
            using (var sha = SHA256.Create()) return sha.ComputeHash(bytes);
        }
        internal static bool Equal(byte[] a, byte[] b)
        {
            if (a == null || b == null || a.Length != b.Length) return false;
            for (int i = 0; i < a.Length; i++) if (a[i] != b[i]) return false;
            return true;
        }
        static bool Valid(R26BuilderPiece p, HashSet<int> ids)
        {
            return p != null && p.id > 0 && p.id < Int32.MaxValue && ids.Add(p.id) && p.group >= 0 && p.group < Int32.MaxValue
                && p.shape >= 0 && p.shape < R26BuilderRules.ShapeCount && p.color >= 0 && p.color < R26BuilderRules.PaletteCount
                && (p.stock == 0 || p.shape == 0) && p.finish >= 0 && p.finish < R26BuilderRules.FinishCount
                && ValidSize(p.sx) && ValidSize(p.sy) && ValidSize(p.sz) && R26BuilderRules.Sanitize(p);
        }
        static bool ValidSize(float v) { return v >= R26BuilderRules.MinSize && v <= R26BuilderRules.MaxSize; }
        internal static byte[] Encode(R26BuilderDocument doc, string map)
        {
            if (doc == null || doc.version != 1 || doc.baseMap != map || doc.pieces == null ||
                doc.pieces.Length > R26BuilderRules.MaxPieces) return Empty;
            var name = Text.GetBytes(R26BuilderRules.CleanName(doc.name));
            var baseMap = Text.GetBytes(map);
            if (name.Length == 0 || baseMap.Length == 0 || baseMap.Length > 128) return Empty;
            var ids = new HashSet<int>();
            using (var stream = new MemoryStream())
            using (var w = new BinaryWriter(stream))
            {
                bool stock = Array.Exists(doc.pieces, p => p != null && (p.stock != 0 || p.stockMaterial != 0));
                w.Write((byte)(stock ? 2 : 1)); w.Write((byte)name.Length); w.Write(name); w.Write((byte)baseMap.Length); w.Write(baseMap);
                w.Write((ushort)doc.pieces.Length);
                foreach (var p in doc.pieces)
                {
                    if (!Valid(p, ids)) return Empty;
                    w.Write(p.id); w.Write(p.group);
                    w.Write((byte)(p.shape | (p.finish << 3) | (p.ghost ? 32 : 0))); w.Write((byte)p.color);
                    w.Write(Mathf.RoundToInt(p.px * 1000)); w.Write(Mathf.RoundToInt(p.py * 1000)); w.Write(Mathf.RoundToInt(p.pz * 1000));
                    w.Write((short)Mathf.RoundToInt(p.qx * 32767)); w.Write((short)Mathf.RoundToInt(p.qy * 32767));
                    w.Write((short)Mathf.RoundToInt(p.qz * 32767)); w.Write((short)Mathf.RoundToInt(p.qw * 32767));
                    w.Write((ushort)Mathf.RoundToInt(p.sx * 100)); w.Write((ushort)Mathf.RoundToInt(p.sy * 100)); w.Write((ushort)Mathf.RoundToInt(p.sz * 100));
                    if (stock) { w.Write((ushort)p.stock); w.Write((ushort)p.stockMaterial); }
                }
                return stream.ToArray();
            }
        }
        // Decode the exact same bytes on the host and on guests. Empty bytes represent a cleared room.
        internal static bool Decode(byte[] bytes, string map, out R26BuilderDocument doc)
        {
            doc = null;
            if (bytes.Length == 0) return true;
            if (bytes.Length > MaxBytes) return false;
            try
            {
                using (var s = new MemoryStream(bytes, false))
                using (var r = new BinaryReader(s))
                {
                    int version = r.ReadByte(); if (version != 1 && version != 2) return false;
                    string name = Text.GetString(r.ReadBytes(r.ReadByte()));
                    if (name.Length == 0 || name != R26BuilderRules.CleanName(name) || Text.GetString(r.ReadBytes(r.ReadByte())) != map) return false;
                    int n = r.ReadUInt16();
                    if (n > R26BuilderRules.MaxPieces || s.Length - s.Position != n * (version == 2 ? StockPieceBytes : PieceBytes)) return false;
                    var pieces = new R26BuilderPiece[n]; var ids = new HashSet<int>();
                    for (int i = 0; i < n; i++)
                    {
                        var p = new R26BuilderPiece { id = r.ReadInt32(), group = r.ReadInt32() };
                        int flags = r.ReadByte(); if (flags >= 64) return false;
                        p.shape = flags & 7; p.finish = (flags >> 3) & 3; p.ghost = (flags & 32) != 0; p.color = r.ReadByte();
                        p.px = r.ReadInt32() / 1000f; p.py = r.ReadInt32() / 1000f; p.pz = r.ReadInt32() / 1000f;
                        p.qx = r.ReadInt16() / 32767f; p.qy = r.ReadInt16() / 32767f; p.qz = r.ReadInt16() / 32767f; p.qw = r.ReadInt16() / 32767f;
                        float norm = p.qx*p.qx + p.qy*p.qy + p.qz*p.qz + p.qw*p.qw;
                        p.sx = r.ReadUInt16() / 100f; p.sy = r.ReadUInt16() / 100f; p.sz = r.ReadUInt16() / 100f;
                        if (version == 2) { p.stock = r.ReadUInt16(); p.stockMaterial = r.ReadUInt16(); }
                        if (Mathf.Abs(norm - 1f) > .001f || !Valid(p, ids)) return false;
                        pieces[i] = p;
                    }
                    doc = new R26BuilderDocument { name = name, baseMap = map, pieces = pieces }; return true;
                }
            }
            catch (IOException) { return false; }
            catch (ArgumentException) { return false; }
        }
    }
}
#endif
