using System;
using System.Text;

namespace Ashfall.Integration.Playable.BotMove
{
    // BOTMOVE: the on-disk format of a player movement recording (.afmv). Unity-free and allocation-free
    // per sample, so the Quest recorder, the in-game bot tuner and the desktop tools share one codec.
    //
    // File = header, then records.
    //   header  "AFMV" | u16 version | u16 float count | u16 text bytes | utf8 text (field and flag names, one line each)
    //   sample  u8 1 | float32[Floats] little-endian | u32 flags | u8 flight mode | u8 sprint tier
    //   event   u8 2 | float32 time | u16 text bytes | utf8 text ("map=range", "weapon=ump", ...)
    // Positions are metres. Head and hands are in the rig root's space (yaw and position of the play space
    // removed), so a fling reads the same wherever it happened; root + yaw place them back in the world.
    public static class R26MoveLog
    {
        public const int Version = 1;
        public const byte SampleRecord = 1, EventRecord = 2;
        // Float slots of one sample.
        public const int Time = 0, Delta = 1, Root = 2, RootYaw = 5, Origin = 6,
            HeadPosition = 9, HeadRotation = 12, LeftPosition = 16, LeftRotation = 19, RightPosition = 23, RightRotation = 26,
            LeftStick = 30, RightStick = 32, LeftGrip = 34, RightGrip = 35, LeftTrigger = 36, RightTrigger = 37,
            Velocity = 38, JetFuel = 41, Stamina = 42, LeftGrapple = 43, RightGrapple = 46, Floats = 49;
        public const int SampleBytes = 1 + Floats * 4 + 4 + 2;
        public const string FloatNames = "t,dt,root.x,root.y,root.z,root.yaw,origin.x,origin.y,origin.z," +
            "head.x,head.y,head.z,head.qx,head.qy,head.qz,head.qw,left.x,left.y,left.z,left.qx,left.qy,left.qz,left.qw," +
            "right.x,right.y,right.z,right.qx,right.qy,right.qz,right.qw,lstick.x,lstick.y,rstick.x,rstick.y," +
            "lgrip,rgrip,ltrigger,rtrigger,vel.x,vel.y,vel.z,jetfuel,stamina,lgrapple.x,lgrapple.y,lgrapple.z,rgrapple.x,rgrapple.y,rgrapple.z";
        // Flag bits of one sample.
        public const uint Tracking = 1u, Focused = 1u << 1, Grounded = 1u << 2, LeftAnchored = 1u << 3, RightAnchored = 1u << 4, Mantling = 1u << 5,
            Jetting = 1u << 6, LeftGrappleAttached = 1u << 7, RightGrappleAttached = 1u << 8, Riding = 1u << 9, BeingGrappled = 1u << 10, Carrier = 1u << 11,
            Ghost = 1u << 12, Paused = 1u << 13, GameplayBlocked = 1u << 14, MenuLocomotion = 1u << 15, LeftTracked = 1u << 16, RightTracked = 1u << 17,
            LeftPrimary = 1u << 18, LeftSecondary = 1u << 19, LeftClick = 1u << 20, RightPrimary = 1u << 21, RightSecondary = 1u << 22, RightClick = 1u << 23,
            Jump = 1u << 24, Sprint = 1u << 25, MatchActive = 1u << 26, Alive = 1u << 27, LeftOccupied = 1u << 28, RightOccupied = 1u << 29, InputTracked = 1u << 30;
        public const string FlagNames = "tracking,focused,grounded,left_anchored,right_anchored,mantling,jetting,left_grapple,right_grapple,riding,being_grappled,carrier," +
            "ghost,paused,gameplay_blocked,menu_locomotion,left_tracked,right_tracked,left_primary,left_secondary,left_click,right_primary,right_secondary,right_click," +
            "jump,sprint,match_active,alive,left_occupied,right_occupied,input_tracked";
        // Flight mode byte: Ashfall.Modules.Flight.FlightMode (0 Ground, 1 Air, 2 Glide, 3 Dive, 4 Launch, 5 Suspended).
        public const string ModeNames = "ground,air,glide,dive,launch,suspended";

        public static int WriteHeader(byte[] buffer, int at, string info)
        {
            string text = "floats=" + FloatNames + "\nflags=" + FlagNames + "\nmodes=" + ModeNames + "\n" + (info ?? "");
            byte[] utf = Encoding.UTF8.GetBytes(text);
            if (utf.Length > 60000 || buffer == null || at < 0 || buffer.Length - at < 10 + utf.Length) throw new ArgumentException("header");
            buffer[at++] = (byte)'A'; buffer[at++] = (byte)'F'; buffer[at++] = (byte)'M'; buffer[at++] = (byte)'V';
            at = U16(buffer, at, Version); at = U16(buffer, at, Floats); at = U16(buffer, at, utf.Length);
            Buffer.BlockCopy(utf, 0, buffer, at, utf.Length); return at + utf.Length;
        }
        // values must hold Floats entries; the caller's buffer needs SampleBytes free. Returns the next offset.
        public static int WriteSample(byte[] buffer, int at, float[] values, uint flags, byte mode, byte sprintTier)
        {
            if (!BitConverter.IsLittleEndian) throw new NotSupportedException("little-endian only");
            buffer[at++] = SampleRecord;
            Buffer.BlockCopy(values, 0, buffer, at, Floats * 4); at += Floats * 4;
            buffer[at++] = (byte)flags; buffer[at++] = (byte)(flags >> 8); buffer[at++] = (byte)(flags >> 16); buffer[at++] = (byte)(flags >> 24);
            buffer[at++] = mode; buffer[at++] = sprintTier; return at;
        }
        public static int EventBytes(string text) { return 7 + Encoding.UTF8.GetByteCount(text ?? ""); }
        public static int WriteEvent(byte[] buffer, int at, float time, string text)
        {
            byte[] utf = Encoding.UTF8.GetBytes(text ?? "");
            if (utf.Length > 60000) throw new ArgumentException("event");
            if (!BitConverter.IsLittleEndian) throw new NotSupportedException("little-endian only");
            buffer[at++] = EventRecord;
            // Events are rare (map, weapon, settings changes), so this small allocation is fine.
            byte[] seconds = BitConverter.GetBytes(time); Buffer.BlockCopy(seconds, 0, buffer, at, 4);
            at += 4; at = U16(buffer, at, utf.Length);
            Buffer.BlockCopy(utf, 0, buffer, at, utf.Length); return at + utf.Length;
        }
        static int U16(byte[] buffer, int at, int value) { buffer[at] = (byte)value; buffer[at + 1] = (byte)(value >> 8); return at + 2; }

        // Reader. Returns false at a clean end of data; throws on a corrupt record. A torn final record
        // (the app was killed mid-write) reads as the end.
        public static bool ReadHeader(byte[] data, ref int at, out int version, out int floats, out string info)
        {
            version = floats = 0; info = null;
            if (data == null || data.Length - at < 10 || data[at] != 'A' || data[at + 1] != 'F' || data[at + 2] != 'M' || data[at + 3] != 'V') return false;
            version = data[at + 4] | data[at + 5] << 8; floats = data[at + 6] | data[at + 7] << 8; int length = data[at + 8] | data[at + 9] << 8;
            if (data.Length - at - 10 < length) return false;
            info = Encoding.UTF8.GetString(data, at + 10, length); at += 10 + length; return true;
        }
        public static bool ReadRecord(byte[] data, ref int at, int floats, float[] values, out byte kind, out uint flags, out byte mode, out byte sprintTier, out float eventTime, out string eventText)
        {
            kind = 0; flags = 0; mode = sprintTier = 0; eventTime = 0; eventText = null;
            if (data == null || at >= data.Length) return false;
            kind = data[at];
            if (kind == SampleRecord)
            {
                int size = 1 + floats * 4 + 6; if (data.Length - at < size) return false;
                Buffer.BlockCopy(data, at + 1, values, 0, Math.Min(floats, values.Length) * 4);
                int p = at + 1 + floats * 4;
                flags = (uint)(data[p] | data[p + 1] << 8 | data[p + 2] << 16 | data[p + 3] << 24); mode = data[p + 4]; sprintTier = data[p + 5];
                at += size; return true;
            }
            if (kind == EventRecord)
            {
                if (data.Length - at < 7) return false;
                int length = data[at + 5] | data[at + 6] << 8; if (data.Length - at - 7 < length) return false;
                eventTime = BitConverter.ToSingle(data, at + 1); eventText = Encoding.UTF8.GetString(data, at + 7, length);
                at += 7 + length; return true;
            }
            throw new FormatException("movement log record " + kind + " at " + at);
        }
    }
}
