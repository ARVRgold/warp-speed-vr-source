using System;
namespace Ashfall.Integration.Playable.Networking
{
    // VOICE (r23). Unity-free proximity voice codec after Godot voice_r4.gd: opt-in, ephemeral, 16 kHz mono, 20 ms frames,
    // no recordings and no third-party service. Godot sent raw PCM16 (640 bytes per 20 ms frame); the lobby Wire caps a payload
    // at 512 bytes, so each 20 ms frame is IMA ADPCM (4 bits per 16 kHz sample, 163 bytes, its own predictor so a lost packet
    // never corrupts the next one) and two frames ride one unreliable datagram (40 ms, 25 packets/s, about 110 kbit/s with the
    // Wire header while speaking; nothing is sent while silent).
    // Payload voice/1: byte version(1), byte flags(bit0 speaking), byte frames(1..2), then per frame: int16 predictor, byte step
    // index, 160 bytes of nibbles (low nibble first).
    public static class R26VoiceCodec
    {
        public const int Rate=16000,FrameSamples=320,FramesPerPacket=2,PacketSamples=FrameSamples*FramesPerPacket,FrameBytes=3+FrameSamples/2,Version=1;
        public const int MaxPayloadBytes=3+FrameBytes*FramesPerPacket;
        // Godot voice_r4: peak above .012 opens the gate, .3 s hangover; speaking indicators last .4 s after the last voiced packet.
        public const float GatePeak=.012f,Hangover=.3f,SpeakingSeconds=.4f,Range=42f;
        static readonly int[] IndexTable={-1,-1,-1,-1,2,4,6,8,-1,-1,-1,-1,2,4,6,8};
        static readonly int[] StepTable={7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767};
        public static short ToPcm(float v){if(Single.IsNaN(v))return 0;if(v>1)v=1;else if(v<-1)v=-1;return (short)Math.Round(v*32767);}
        // Encodes FrameSamples floats at samples[offset..] into output[at..at+FrameBytes). The predictor starts at the frame's first sample.
        public static void EncodeFrame(float[] samples,int offset,byte[] output,int at)
        {
            if(samples==null||output==null||offset<0||offset+FrameSamples>samples.Length||at<0||at+FrameBytes>output.Length)throw new ArgumentException("voice frame");
            int predictor=ToPcm(samples[offset]),index=InitialIndex(samples,offset,predictor);
            output[at]=(byte)(predictor&255);output[at+1]=(byte)((predictor>>8)&255);output[at+2]=(byte)index;
            for(int i=0;i<FrameSamples;i++)
            {
                int sample=ToPcm(samples[offset+i]),step=StepTable[index],diff=sample-predictor,nibble=0;
                if(diff<0){nibble=8;diff=-diff;}
                int delta=step>>3;
                if(diff>=step){nibble|=4;diff-=step;delta+=step;}step>>=1;
                if(diff>=step){nibble|=2;diff-=step;delta+=step;}step>>=1;
                if(diff>=step){nibble|=1;delta+=step;}
                predictor=Clamp16((nibble&8)!=0?predictor-delta:predictor+delta);
                index=Math.Max(0,Math.Min(88,index+IndexTable[nibble]));
                int b=at+3+(i>>1);if((i&1)==0)output[b]=(byte)nibble;else output[b]|=(byte)(nibble<<4);
            }
        }
        // A quiet frame starts with a fine step; a loud onset starts coarse so the first samples are not smeared.
        static int InitialIndex(float[] samples,int offset,int first)
        {int jump=0;for(int i=1;i<8;i++)jump=Math.Max(jump,Math.Abs(ToPcm(samples[offset+i])-ToPcm(samples[offset+i-1])));int index=0;while(index<88&&StepTable[index]<jump)index++;return Math.Max(0,index-4);}
        public static bool DecodeFrame(byte[] input,int at,float[] output,int offset)
        {
            if(input==null||output==null||at<0||at+FrameBytes>input.Length||offset<0||offset+FrameSamples>output.Length)return false;
            int predictor=(short)(input[at]|(input[at+1]<<8)),index=input[at+2];if(index>88)return false;
            for(int i=0;i<FrameSamples;i++)
            {
                int b=input[at+3+(i>>1)],nibble=(i&1)==0?b&15:b>>4,step=StepTable[index],delta=step>>3;
                if((nibble&4)!=0)delta+=step;if((nibble&2)!=0)delta+=step>>1;if((nibble&1)!=0)delta+=step>>2;
                predictor=Clamp16((nibble&8)!=0?predictor-delta:predictor+delta);
                index=Math.Max(0,Math.Min(88,index+IndexTable[nibble]));
                output[offset+i]=predictor/32768f;
            }
            return true;
        }
        static int Clamp16(int v){return v>32767?32767:v<-32768?-32768:v;}
        public static byte[] EncodePacket(float[] samples,int frames,bool speaking)
        {
            if(frames<1||frames>FramesPerPacket||samples==null||samples.Length<frames*FrameSamples)throw new ArgumentException("voice packet");
            var payload=new byte[3+frames*FrameBytes];payload[0]=Version;payload[1]=(byte)(speaking?1:0);payload[2]=(byte)frames;
            for(int f=0;f<frames;f++)EncodeFrame(samples,f*FrameSamples,payload,3+f*FrameBytes);return payload;
        }
        // Returns the decoded frame count (0 for a malformed payload). output must hold PacketSamples floats.
        public static int DecodePacket(byte[] payload,float[] output,out bool speaking)
        {
            speaking=false;if(payload==null||payload.Length<3+FrameBytes||payload.Length>MaxPayloadBytes||payload[0]!=Version||payload[1]>1)return 0;
            int frames=payload[2];if(frames<1||frames>FramesPerPacket||payload.Length!=3+frames*FrameBytes||output==null||output.Length<frames*FrameSamples)return 0;
            for(int f=0;f<frames;f++)if(!DecodeFrame(payload,3+f*FrameBytes,output,f*FrameSamples))return 0;
            speaking=payload[1]==1;return frames;
        }
        public static float Peak(float[] samples,int offset,int count){float peak=0;for(int i=0;i<count;i++){float v=Math.Abs(samples[offset+i]);if(v>peak&&!Single.IsNaN(v))peak=v;}return peak;}
        // Host routing (Godot: the server forwards only within 42 m of the speaker's head; it never trusts client positions).
        public static bool InRange(float ax,float ay,float az,float bx,float by,float bz){float x=ax-bx,y=ay-by,z=az-bz;return x*x+y*y+z*z<=Range*Range;}
    }
    // Streaming box-filter resampler from the microphone rate to 16 kHz (Godot encode(): box-filter downsampling at any mix rate).
    public sealed class R26VoiceResampler
    {
        readonly double ratio;double phase;float sum;int count;
        public readonly int InputRate;
        public R26VoiceResampler(int inputRate){if(inputRate<8000||inputRate>192000)throw new ArgumentOutOfRangeException("inputRate");InputRate=inputRate;ratio=inputRate/(double)R26VoiceCodec.Rate;}
        // Appends resampled samples to output at written (advancing it) and returns how many input samples it consumed; it stops
        // as soon as output is full, so the caller feeds the rest after draining output.
        public int Push(float[] input,int offset,int length,float[] output,ref int written)
        {
            if(InputRate==R26VoiceCodec.Rate){int n=Math.Min(length,output.Length-written);Array.Copy(input,offset,output,written,n);written+=n;return n;}
            int i=0;
            for(;i<length&&written<output.Length;i++)
            {
                float v=input[offset+i];if(Single.IsNaN(v)||Single.IsInfinity(v))v=0;sum+=v;count++;phase+=1;
                if(phase>=ratio){phase-=ratio;output[written++]=sum/count;sum=0;count=0;}
            }
            return i;
        }
        public void Reset(){phase=0;sum=0;count=0;}
    }
    // Sender gate: transmit while the gate is open (peak above GatePeak, then Hangover seconds).
    public sealed class R26VoiceGate
    {
        float hangover;
        public bool Open{get{return hangover>0;}}
        public bool Frame(float peak){hangover=Math.Max(0,hangover-FrameSeconds);if(peak>R26VoiceCodec.GatePeak)hangover=R26VoiceCodec.Hangover;return hangover>0;}
        public void Reset(){hangover=0;}
        const float FrameSeconds=R26VoiceCodec.FrameSamples/(float)R26VoiceCodec.Rate;
    }
    // Receiver write cursor for one speaker's looping 16 kHz clip, in absolute clip samples. Unity-free so the jitter rules can
    // be tested: a late or first packet starts Lead samples ahead of the playhead, a backlog beyond MaxLead snaps back to Lead
    // (latency never grows), a packet older than the last accepted one is dropped, and one or two lost packets leave a gap of
    // silence so the stream keeps time.
    public sealed class R26VoiceCursor
    {
        public const int Lead=1280,MinLead=320,MaxLead=6400,MaxGapPackets=2;
        long write=-1,lastSequence;
        public long Write{get{return write;}}
        public int Resets{get;private set;}public int Dropped{get;private set;}
        // Returns the absolute sample to write this packet at, or -1 to drop it.
        public long Place(long play,long sequence,int samples)
        {
            if(sequence<=lastSequence&&write>=0){Dropped++;return -1;}
            long gap=write<0?0:sequence-lastSequence-1;lastSequence=sequence;
            if(write>=0&&gap>0&&gap<=MaxGapPackets)write+=gap*R26VoiceCodec.PacketSamples;
            // Starts are frame-aligned: the 16000-sample ring holds whole 320-sample frames, so no write ever straddles its end.
            if(write<0||write<play+MinLead||write>play+MaxLead){write=(play+Lead+R26VoiceCodec.FrameSamples-1)/R26VoiceCodec.FrameSamples*R26VoiceCodec.FrameSamples;Resets++;}
            long at=write;write+=samples;return at;
        }
        public void Reset(){write=-1;lastSequence=0;}
    }
    public enum R26VoiceChatMode : byte
    {
        Proximity = 0,
        TeamGlobalOthersProximity = 1,
        TeamOnly = 2,
        Everyone = 3
    }
    // Unity-free voice mode & proximity range rules + config wire helpers (Unity PlayerPrefs persistence lives in R26VoiceMode.cs).
    public static partial class R26VoiceSettings
    {
        public const float MinRange = 10f;
        public const float MaxRange = 200f;
        public const float DefaultRange = R26VoiceCodec.Range;
        public const byte ConfigVersion = 2;

        public static float ClampRange(float metres)
        {
            if (Single.IsNaN(metres) || Single.IsInfinity(metres)) return DefaultRange;
            return metres < MinRange ? MinRange : metres > MaxRange ? MaxRange : metres;
        }
        public static R26VoiceChatMode ClampMode(int value)
        {
            return value >= 0 && value <= 3 ? (R26VoiceChatMode)value : R26VoiceChatMode.Proximity;
        }
        public static R26VoiceChatMode NextMode(R26VoiceChatMode current)
        {
            return (R26VoiceChatMode)(((int)current + 1) % 4);
        }
        public static string Label(R26VoiceChatMode value)
        {
            switch (value)
            {
                case R26VoiceChatMode.TeamGlobalOthersProximity: return "TEAM + PROXIMITY";
                case R26VoiceChatMode.TeamOnly: return "TEAM ONLY";
                case R26VoiceChatMode.Everyone: return "EVERYONE";
                default: return "PROXIMITY";
            }
        }
        public static string ShortLabel(R26VoiceChatMode value, float rangeMetres)
        {
            switch (value)
            {
                case R26VoiceChatMode.TeamGlobalOthersProximity: return "TEAM+PROX";
                case R26VoiceChatMode.TeamOnly: return "TEAM ONLY";
                case R26VoiceChatMode.Everyone: return "EVERYONE";
                default: return "PROX " + (int)Math.Round(ClampRange(rangeMetres)) + "M";
            }
        }
        public static bool IsGlobalForListener(R26VoiceChatMode value, bool sameTeam)
        {
            if (value == R26VoiceChatMode.Everyone) return true;
            if (value == R26VoiceChatMode.TeamOnly) return true;
            if (value == R26VoiceChatMode.TeamGlobalOthersProximity) return sameTeam;
            return false;
        }
        public static bool ShouldDeliver(R26VoiceChatMode value, float rangeMetres, bool sameScene, bool sameTeam, bool hasDistance, float distanceSquared, out bool global2D)
        {
            float r = ClampRange(rangeMetres);
            switch (value)
            {
                case R26VoiceChatMode.Everyone:
                    global2D = true;
                    return true;
                case R26VoiceChatMode.TeamOnly:
                    global2D = true;
                    return sameTeam;
                case R26VoiceChatMode.TeamGlobalOthersProximity:
                    if (sameTeam) { global2D = true; return true; }
                    global2D = false;
                    return sameScene && hasDistance && distanceSquared <= r * r;
                default:
                    global2D = false;
                    return sameScene && hasDistance && distanceSquared <= r * r;
            }
        }
        public static byte[] EncodeConfig(R26VoiceChatMode value, float rangeMetres)
        {
            int r = (int)Math.Round(ClampRange(rangeMetres));
            return new byte[] { ConfigVersion, (byte)value, (byte)(r & 255), (byte)((r >> 8) & 255) };
        }
        public static bool TryDecodeConfig(byte[] payload, out R26VoiceChatMode value, out float rangeMetres)
        {
            value = R26VoiceChatMode.Proximity;
            rangeMetres = DefaultRange;
            if (payload == null || payload.Length != 4 || payload[0] != ConfigVersion || payload[1] > 3) return false;
            value = (R26VoiceChatMode)payload[1];
            int r = payload[2] | (payload[3] << 8);
            rangeMetres = ClampRange(r);
            return true;
        }
    }
}
