using System;
using System.IO;
using Ashfall.Modules.Networking;
using Ashfall.Core;
namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanShot
    {
        internal long TrackingSequence;
        internal R24LanRawTracking FireTracking;
    }

    public sealed partial class R24LanLobby
    {
        const int DualFrameBytes=190; // Existing playable.tracking/2 body.
        const int DualEnvelopeHeaderBytes=1+2+8; // Marker, inner-shot length, tracking sequence.

        // Keep the ordinary tracking stream. The reliable shot can also carry the same raw frame,
        // so a late tracking datagram need not discard a legitimate shot during rapid locomotion.
        partial void AttachDualTracking(ref byte[] payload)
        {
            Packet frame;
            if(pendingRawTracking==null||!Wire.TryDecode(pendingRawTracking,out frame))return;
            using(var stream=new MemoryStream())using(var writer=new BinaryWriter(stream)){
                writer.Write((byte)3);writer.Write((ushort)payload.Length);writer.Write(payload);
                writer.Write(frame.Sequence);writer.Write(frame.Payload);payload=stream.ToArray();
            }
        }

        partial void ReadDualShot(byte[] payload,ref R24LanShot shot)
        {
            if(payload==null||payload.Length<=DualEnvelopeHeaderBytes+DualFrameBytes||payload.Length>Wire.MaxPayloadBytes||payload[0]!=3)return;
            using(var stream=new MemoryStream(payload,false))using(var reader=new BinaryReader(stream)){
                reader.ReadByte();int length=reader.ReadUInt16();
                if(length!=payload.Length-DualEnvelopeHeaderBytes-DualFrameBytes)return;
                R24LanShot inner;R24LanRawTracking raw;
                if(!R24LanShot.TryDecode(reader.ReadBytes(length),out inner)||inner.Side<2)return;
                long sequence=reader.ReadInt64();
                if(sequence<=0||!R24LanRawTracking.TryDecode(reader.ReadBytes(DualFrameBytes),out raw))return;
                inner.TrackingSequence=sequence;inner.FireTracking=raw;shot=inner;
            }
        }

        partial void ValidateDualShot(string actor,R24LanShot shot,EquippedWeapon held,ref string rejection)
        {
            int hand=shot.Side-2;
            if(hand<0||hand>1||!R24LanLoadout.SingleHand(shot.Profile)||held==null||held.Blocked||held.Suppressed
                ||clock.Now-held.At>.55||(held.Hand==hand?held.Id:held.Other)!=shot.Instance)return;
            R24LanRawTrackingSample sample;
            rejection="weapon-hand-tracking";
            if(!Fresh(actor,clock.Now,out sample))return;
            var history=(roundRules==null?inventoryTracking:rawTracking)[actor];
            sample=history.Latest;
            if(sample.Pose.Paddles||(sample.Pose.Flags&(hand==0?2:4))==0)return;
            // The host timestamps raw poses on arrival. A shot carries the shooter's estimated host time.
            // Try the latest admitted pose and the pose nearest the shot, bounding both by the same time window.
            var direction=Normalize(shot.Directions[0]);
            if(DualMuzzleMatches(sample,shot,hand,direction,ref rejection))return;
            R24LanRawTrackingSample prior;
            if(Fresh(actor,shot.Time,out prior)&&prior.Sequence!=sample.Sequence&&DualMuzzleMatches(prior,shot,hand,direction,ref rejection))return;
            if(shot.FireTracking==null||shot.TrackingSequence<=sample.Sequence||Math.Abs(clock.Now-shot.Time)>.30)return;
            // Admit a missing firing frame through the same host map, spawn, movement, hand sanitization
            // and world sweep as any raw update. Never roll back a newer frame or trust a bare client pose.
            if(StoreRawTracking(actor,shot.TrackingSequence,shot.FireTracking)&&history.Latest.Sequence==shot.TrackingSequence)
                DualMuzzleMatches(history.Latest,shot,hand,direction,ref rejection);
        }

        static bool DualMuzzleMatches(R24LanRawTrackingSample sample,R24LanShot shot,int hand,Float3 direction,ref string rejection)
        {
            if(Math.Abs(sample.Time-shot.Time)>.30||sample.Pose.Paddles||(sample.Pose.Flags&(hand==0?2:4))==0)return false;
            var controller=hand==0?sample.Pose.Left:sample.Pose.Right;
            if(Distance2(controller.Position,shot.Origin)>.65*.65){rejection="weapon-hand-origin";return false;}
            var forward=GripBasis(controller).Forward;
            if(forward.X*direction.X+forward.Y*direction.Y+forward.Z*direction.Z<.45){rejection="weapon-hand-direction";return false;}
            rejection=null;
            return true;
        }
    }
}
