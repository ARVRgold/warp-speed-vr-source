#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Networking
{
    // VOICE (r23): ephemeral voice after Godot voice_r4.gd. 0.5.3: on by default and for the whole room. 16 kHz mono, 20 ms frames, no recordings, no local
    // monitoring and no third-party voice service. The microphone opens only while MIC is ON (room page, settings, tactical map)
    // and somebody else is in the room; Android asks for RECORD_AUDIO in the first room. Each remote speaker plays from one looping 16 kHz 3D clip at
    // their replicated head. Mute (by lasting player id, 0.3.2) and volume (by name) last for this app session only; a blocked
    // player's packets never get here (R32LanLobby.Safety.cs).
    public sealed class R26ProximityVoice : MonoBehaviour
    {
        const int ClipSamples=R26VoiceCodec.Rate,Frame=R26VoiceCodec.FrameSamples;
        const string MicPreference="ashfall.voice.mic.v053"; // on unless the player turned it off since 0.5.3
        static readonly float[] VolumeSteps={1,1.5f,2,.5f};
        static readonly Color Talking=new Color(.41f,.97f,.71f);
        sealed class Speaker
        {
            internal string Actor;internal GameObject Node;internal AudioSource Source;internal AudioClip Clip;internal TextMesh Indicator;
            internal readonly R26VoiceCursor Cursor=new R26VoiceCursor();internal long Wraps,Zeroed;internal int LastTime;internal float LastPacket,LastArrival;internal long LastSequence;internal bool Playing;
        }
        R23PlayableLoop root;R24LanLobby lobby;
        readonly Dictionary<string,Speaker> speakers=new Dictionary<string,Speaker>(StringComparer.Ordinal);
        readonly Dictionary<string,string> names=new Dictionary<string,string>(StringComparer.Ordinal);
        readonly Dictionary<string,int> teams=new Dictionary<string,int>(StringComparer.Ordinal);
        readonly Dictionary<string,float> speakingUntil=new Dictionary<string,float>(StringComparer.Ordinal);
        readonly Dictionary<string,string> muteKeys=new Dictionary<string,string>(StringComparer.Ordinal); // actor -> lasting id
        readonly HashSet<string> muted=new HashSet<string>(StringComparer.Ordinal);
        readonly Dictionary<string,int> volumes=new Dictionary<string,int>(StringComparer.Ordinal);
        readonly List<string> retired=new List<string>();
        readonly float[] decoded=new float[R26VoiceCodec.PacketSamples],frameBuffer=new float[Frame],playBuffer=new float[Frame],zeros=new float[Frame],packet=new float[R26VoiceCodec.PacketSamples];
        float[] micChunk;AudioClip micClip;string micDevice;int micRead,micChunkSize;R26VoiceResampler resampler;
        int frameFill,packetFrames;bool packetVoiced,paused,namesDirty=true,tone;double toneClock,tonePhase;float nextLog,nextMicTry,gapSum,gapMax;int gapCount,lostPackets;
        readonly R26VoiceGate gate=new R26VoiceGate();
        Font font;
        public bool MicEnabled {get;private set;}
        bool PermissionAsked {get;set;}
        public bool PermissionDenied {get;private set;}
        public bool Capturing {get{return micClip!=null||tone&&MicEnabled&&Active;}}
        public bool LocalSpeaking {get{return Capturing&&gate.Open;}}
        public bool Active {get{return lobby!=null&&lobby.VoiceAvailable;}}
        public int SentPackets {get;private set;}public int ReceivedPackets {get;private set;}public int PlayedFrames {get;private set;}public int Underruns {get;private set;}
        public string MicStatus
        {
            get
            {
                if(lobby!=null&&!R24LanLobby.VoiceTransportWired)return "VOICE OFF IN THIS BUILD";
                if(!MicEnabled)return "MIC OFF";if(PermissionDenied)return "MIC BLOCKED";
                if(!Capturing)return Active?(Microphone.devices.Length==0&&!tone?"NO MICROPHONE":"MIC STARTING"):"MIC ON";
                return LocalSpeaking?"MIC ON  SPEAKING":"MIC ON";
            }
        }
        public void Initialize(R23PlayableLoop owner)
        {
            if(root!=null||owner==null)throw new ArgumentException("Voice owner");root=owner;font=Resources.Load<Font>("R23InventoryUI");
            tone=Array.IndexOf(Environment.GetCommandLineArgs(),"-ashfallVoiceTone")>=0;
            try{MicEnabled=tone||PlayerPrefs.GetInt(MicPreference,1)==1;}catch(Exception){MicEnabled=true;}
        }
        // The first room on Android asks for the microphone; a refusal leaves MIC BLOCKED until the next toggle asks again.
        public void ToggleMic()
        {
            MicEnabled=!MicEnabled;PermissionDenied=false;PermissionAsked=false;if(!MicEnabled)StopMic();
            try{PlayerPrefs.SetInt(MicPreference,MicEnabled?1:0);PlayerPrefs.Save();}catch(Exception){}
        }
        // A name can change and two players can share one, so the mute holds on to the lasting id. A twin of the own id falls back to its actor.
        string MuteKey(string actor){RefreshNames();string key;return actor!=null&&muteKeys.TryGetValue(actor,out key)?key:null;}
        public bool MutedActor(string actor){string key=MuteKey(actor);return key!=null&&muted.Contains(key);}
        public void ToggleMuteActor(string actor){string key=MuteKey(actor);if(key==null)return;if(!muted.Remove(key))muted.Add(key);foreach(var s in speakers.Values)if(MuteKey(s.Actor)==key)Pause(s);}
        string ActorNamed(string name){RefreshNames();foreach(var pair in names)if(pair.Value==name&&(lobby==null||pair.Key!=lobby.OwnActor))return pair.Key;return null;}
        public bool Muted(string name){return MutedActor(ActorNamed(name));}
        public void ToggleMute(string name){ToggleMuteActor(ActorNamed(name));}
        public float Volume(string name){int i;return name!=null&&volumes.TryGetValue(name,out i)?VolumeSteps[i]:1;}
        public void CycleVolume(string name){if(name==null)return;int i;volumes.TryGetValue(name,out i);volumes[name]=(i+1)%VolumeSteps.Length;}
        public bool Speaking(string actor){float until;return actor!=null&&speakingUntil.TryGetValue(actor,out until)&&Time.unscaledTime<until;}
        string NameOf(string actor){string name;return names.TryGetValue(actor,out name)?name:null;}
        void Bind()
        {
            var next=root.LanSession==null?null:root.LanSession.Lobby;
            if(next!=null&&next.State!=R24LanLobbyState.Hosting&&next.State!=R24LanLobbyState.Connected)next=null;
            if(ReferenceEquals(next,lobby))return;
            if(lobby!=null){lobby.VoiceReceived-=Receive;lobby.Changed-=RosterChanged;}
            ClearSpeakers();lobby=next;namesDirty=true;
            if(lobby!=null){lobby.VoiceReceived+=Receive;lobby.Changed+=RosterChanged;}
        }
        public R26VoiceChatMode EffectiveMode { get { return lobby!=null?lobby.ActiveVoiceMode:R26VoiceSettings.Mode; } }
        public float EffectiveRange { get { return lobby!=null?lobby.ActiveVoiceRange:R26VoiceSettings.ProximityRange; } }
        public void CycleMode()
        {
            R26VoiceSettings.CycleMode();
            if(lobby!=null&&lobby.State==R24LanLobbyState.Hosting)
                lobby.SyncHostVoiceConfig(R26VoiceSettings.Mode,R26VoiceSettings.ProximityRange,true);
        }
        bool SameTeamAsLocal(string actor)
        {
            if(lobby==null||actor==null)return false;
            int ownTeam,otherTeam;
            if(!teams.TryGetValue(lobby.OwnActor,out ownTeam)||!teams.TryGetValue(actor,out otherTeam))return false;
            return ownTeam>=0&&ownTeam==otherTeam;
        }
        void RosterChanged(){namesDirty=true;}
        // Somebody to talk to: another person in the room, not a bot.
        bool Company(){if(lobby!=null)foreach(var actor in names.Keys)if(actor!=lobby.OwnActor&&!R24LanLobby.IsBotActor(actor))return true;return false;}
        void RefreshNames()
        {
            if(!namesDirty)return;namesDirty=false;names.Clear();teams.Clear();muteKeys.Clear();if(lobby==null)return;
            foreach(var m in lobby.Members){names[m.Actor]=m.Name;teams[m.Actor]=m.Team;muteKeys[m.Actor]=m.PlayerId.Length==0||m.PlayerId==lobby.OwnPlayerId?m.Actor:m.PlayerId;}
            retired.Clear();foreach(var actor in speakers.Keys)if(!names.ContainsKey(actor)||lobby.ActorBlocked(actor))retired.Add(actor);
            foreach(var actor in retired)RemoveSpeaker(actor);
        }
        void Update()
        {
            if(root==null)return;Bind();RefreshNames();
            if(lobby!=null&&lobby.State==R24LanLobbyState.Hosting)
                lobby.SyncHostVoiceConfig(R26VoiceSettings.Mode,R26VoiceSettings.ProximityRange);
            bool capture=MicEnabled&&Active&&(!paused||tone),company=Company();
            if(capture&&!company&&!tone){if(!PermissionDenied)MicPermitted();capture=false;} // alone in the room: ask once, but do not listen
            if(capture&&!tone)StartMic();else StopMic();
            if(capture)Capture();else{gate.Reset();frameFill=packetFrames=0;packetVoiced=false;}
            float volume=root.UI==null?1:Mathf.Clamp01(root.UI.Settings.VoiceVolume);
            var activeMode=EffectiveMode;
            float activeRange=EffectiveRange;
            float master=root.UI==null?1:Mathf.Clamp01(root.UI.Settings.MasterVolume);bool somebody=false; // the voices do not listen to the listener: the game under them does (VoiceDuck)
            var head=root.Rig==null?null:root.Rig.Head;
            retired.Clear();
            foreach(var pair in speakers)
            {
                var s=pair.Value;
                if(s.Playing&&Time.unscaledTime-s.LastPacket>1.5f)Pause(s);
                if(!s.Playing){if(Time.unscaledTime-s.LastPacket>30)retired.Add(pair.Key);continue;}
                R24LanPoseSnapshot pose;
                if(lobby.TryReadPresence(s.Actor,out pose)&&pose.Pose!=null){var p=pose.Pose.Head.Position;var at=new Vector3(p.X,p.Y,p.Z);s.Node.transform.position=(at-s.Node.transform.position).sqrMagnitude>4?at:Vector3.Lerp(s.Node.transform.position,at,.5f);}
                bool global2D=R26VoiceSettings.IsGlobalForListener(activeMode,SameTeamAsLocal(s.Actor));
                s.Source.spatialBlend=global2D?0f:1f;
                s.Source.maxDistance=activeRange;
                s.Source.volume=volume*master;ZeroPlayed(s);
                bool talking=Speaking(s.Actor);somebody|=talking&&s.Playing;if(s.Indicator.gameObject.activeSelf!=talking)s.Indicator.gameObject.SetActive(talking);
                if(talking&&head!=null){var t=s.Indicator.transform;t.position=s.Node.transform.position+Vector3.up*.5f;t.rotation=Quaternion.LookRotation(t.position-head.transform.position,Vector3.up);}
            }
            foreach(var actor in retired)RemoveSpeaker(actor);
            VoiceDuck.Step(somebody&&volume>0,master,Time.unscaledDeltaTime);
            if(tone&&Time.unscaledTime>=nextLog){nextLog=Time.unscaledTime+10;Debug.Log("R26 voice mic="+MicStatus+" sent="+SentPackets+" received="+ReceivedPackets+" played="+PlayedFrames+" underruns="+Underruns+" lostSeq="+lostPackets+" gapMs(mean/max)="+(gapCount==0?0:gapSum/gapCount).ToString("F1")+"/"+gapMax.ToString("F1")+" "+SpeakerReport()+(lobby==null?"":" lobbySent="+lobby.VoiceSent+" forwarded="+lobby.VoiceForwarded+" delivered="+lobby.VoiceDelivered+" rejected="+lobby.VoiceRejected));}
        }
        // Rig evidence only (-ashfallVoiceTone): per speaker, distance from this head, cursor resets and dropped packets.
        string SpeakerReport()
        {
            var b=new System.Text.StringBuilder("speakers=");var head=root.Rig==null?null:root.Rig.Head;
            foreach(var s in speakers.Values)b.Append(s.Actor.Length>6?s.Actor.Substring(0,6):s.Actor).Append(":d=").Append(head==null?-1:Vector3.Distance(head.transform.position,s.Node.transform.position)).Append(",resets=").Append(s.Cursor.Resets).Append(",dropped=").Append(s.Cursor.Dropped).Append(s.Playing?",playing ":",idle ");
            return b.ToString();
        }
        void OnApplicationPause(bool value){paused=value;if(value)StopMic();}
        void OnApplicationFocus(bool focus){if(!focus)StopMic();paused=!focus;}
        bool MicPermitted()
        {
#if UNITY_ANDROID && !UNITY_EDITOR
            if(UnityEngine.Android.Permission.HasUserAuthorizedPermission(UnityEngine.Android.Permission.Microphone))return true;
            if(!PermissionAsked)
            {
                PermissionAsked=true;var callbacks=new UnityEngine.Android.PermissionCallbacks();
                callbacks.PermissionDenied+=delegate(string name){PermissionDenied=true;};
                callbacks.PermissionGranted+=delegate(string name){PermissionDenied=false;};
                UnityEngine.Android.Permission.RequestUserPermission(UnityEngine.Android.Permission.Microphone,callbacks);
            }
            return false;
#else
            return true;
#endif
        }
        void StartMic()
        {
            if(micClip!=null||PermissionDenied||Time.unscaledTime<nextMicTry)return;nextMicTry=Time.unscaledTime+1;if(!MicPermitted()||Microphone.devices.Length==0)return;
            micDevice=null;int min,max;Microphone.GetDeviceCaps(micDevice,out min,out max);
            int rate=min==0&&max==0?R26VoiceCodec.Rate:Mathf.Clamp(R26VoiceCodec.Rate,min,max);
            var clip=Microphone.Start(micDevice,true,1,rate);if(clip==null)return;
            micClip=clip;rate=clip.frequency;resampler=new R26VoiceResampler(rate);micChunkSize=Math.Max(1,rate/100);while(micChunkSize>1&&clip.samples%micChunkSize!=0)micChunkSize--;
            if(micChunk==null||micChunk.Length!=micChunkSize)micChunk=new float[micChunkSize];micRead=-1;frameFill=packetFrames=0;gate.Reset();
        }
        void StopMic()
        {
            if(micClip==null)return;try{Microphone.End(micDevice);}catch(Exception){}
            Destroy(micClip);micClip=null;resampler=null;micRead=-1;
        }
        void Capture()
        {
            if(tone){CaptureTone();return;}
            if(micClip==null)return;int position=Microphone.GetPosition(micDevice);if(position<=0&&micRead<0)return;
            int length=micClip.samples;int aligned=position-position%micChunkSize;
            // Discard stale input after a stall (more than 100 ms behind): never transmit a growing backlog.
            if(micRead<0||(position-micRead+length)%length>micChunkSize*10){micRead=aligned;resampler.Reset();return;}
            // The 1 s ring is whole 10 ms chunks, so a chunk never straddles its end.
            while((position-micRead+length)%length>=micChunkSize){micClip.GetData(micChunk,micRead);micRead=(micRead+micChunkSize)%length;Feed(micChunk,micChunkSize);}
        }
        // -ashfallVoiceTone: rig evidence without a microphone. A 440 Hz tone, 1 s on and 1 s off, at real time.
        void CaptureTone()
        {
            toneClock+=Time.unscaledDeltaTime;int samples=Math.Min(R26VoiceCodec.PacketSamples*4,(int)(toneClock*R26VoiceCodec.Rate));toneClock-=samples/(double)R26VoiceCodec.Rate;
            var chunk=new float[samples];for(int i=0;i<samples;i++){tonePhase+=1.0/R26VoiceCodec.Rate;chunk[i]=(tonePhase%2)<1?(float)(.3*Math.Sin(2*Math.PI*440*tonePhase)):0;}
            Feed16k(chunk,samples);
        }
        void Feed(float[] input,int count)
        {
            int offset=0;
            while(offset<count)
            {
                int used=resampler.Push(input,offset,count-offset,frameBuffer,ref frameFill);offset+=used;
                if(frameFill==Frame)FrameReady();else if(used==0)break;
            }
        }
        void Feed16k(float[] input,int count)
        {for(int i=0;i<count;i++){frameBuffer[frameFill++]=input[i];if(frameFill==Frame)FrameReady();}}
        void FrameReady()
        {
            frameFill=0;float peak=R26VoiceCodec.Peak(frameBuffer,0,Frame);bool open=gate.Frame(peak);
            if(open){Array.Copy(frameBuffer,0,packet,packetFrames*Frame,Frame);packetFrames++;packetVoiced|=peak>R26VoiceCodec.GatePeak;}
            if(packetFrames==R26VoiceCodec.FramesPerPacket||!open&&packetFrames>0)Send();
        }
        void Send()
        {
            if(lobby!=null&&lobby.PublishVoice(R26VoiceCodec.EncodePacket(packet,packetFrames,packetVoiced)))SentPackets++;
            packetFrames=0;packetVoiced=false;
        }
        void Receive(string actor,long sequence,byte[] payload)
        {
            bool voiced;int frames=R26VoiceCodec.DecodePacket(payload,decoded,out voiced);if(frames==0)return;ReceivedPackets++;
            if(voiced)speakingUntil[actor]=Time.unscaledTime+R26VoiceCodec.SpeakingSeconds;
            RefreshNames();string name=NameOf(actor);if(name==null||MutedActor(actor))return;
            Speaker s;if(!speakers.TryGetValue(actor,out s)){s=CreateSpeaker(actor);speakers[actor]=s;}
            if(!s.Playing){s.Cursor.Reset();s.Source.Play();s.Playing=true;s.LastTime=s.Source.timeSamples;s.Wraps=0;s.Zeroed=s.LastTime-s.LastTime%Frame;}
            // A talk spurt: consecutive packets less than .5 s apart (the sender sends nothing while silent).
            float since=Time.realtimeSinceStartup-s.LastArrival;bool spurt=s.LastSequence>0&&since<.5f;
            if(tone&&spurt&&sequence==s.LastSequence+1){gapSum+=since*1000;gapCount++;if(since*1000>gapMax)gapMax=since*1000;}
            if(sequence>s.LastSequence+1&&s.LastSequence>0)lostPackets+=(int)Math.Min(1000,sequence-s.LastSequence-1);s.LastSequence=Math.Max(s.LastSequence,sequence);s.LastArrival=Time.realtimeSinceStartup;
            s.LastPacket=Time.unscaledTime;
            long play=PlayPosition(s);int resets=s.Cursor.Resets;bool first=s.Cursor.Write<0;long at=s.Cursor.Place(play,sequence,frames*Frame);if(at<0)return;
            if(!first&&spurt&&s.Cursor.Resets>resets)Underruns++;
            float gain=Volume(name);
            for(int f=0;f<frames;f++)
            {
                // Own buffer: frameBuffer is the microphone frame being filled (sharing it re-sent received voice as an echo).
                for(int i=0;i<Frame;i++){float v=decoded[f*Frame+i]*gain;playBuffer[i]=v>1?1:v<-1?-1:v;}
                s.Clip.SetData(playBuffer,(int)((at+f*Frame)%ClipSamples));PlayedFrames++;
            }
        }
        long PlayPosition(Speaker s)
        {int time=s.Source.timeSamples;if(time<s.LastTime)s.Wraps++;s.LastTime=time;return s.Wraps*ClipSamples+time;}
        // Played frames go back to silence, so an underrun plays nothing instead of the last second again. Never zero more than
        // the ring minus the write window, so a stall (wrap miscount) cannot erase audio that is queued ahead of the playhead.
        void ZeroPlayed(Speaker s)
        {
            long play=PlayPosition(s);long floor=play-(ClipSamples-R26VoiceCursor.MaxLead-R26VoiceCodec.PacketSamples);
            if(s.Zeroed<floor)s.Zeroed=floor-floor%Frame;
            while(s.Zeroed+Frame<=play){s.Clip.SetData(zeros,(int)(((s.Zeroed%ClipSamples)+ClipSamples)%ClipSamples));s.Zeroed+=Frame;}
        }
        Speaker CreateSpeaker(string actor)
        {
            var s=new Speaker{Actor=actor};s.Node=new GameObject("R26 voice "+actor);s.Node.transform.SetParent(transform,false);
            s.Clip=AudioClip.Create("R26 voice "+actor,ClipSamples,1,R26VoiceCodec.Rate,false);s.Clip.SetData(new float[ClipSamples],0);
            var a=s.Source=s.Node.AddComponent<AudioSource>();a.clip=s.Clip;a.loop=true;a.playOnAwake=false;a.ignoreListenerVolume=true;a.spatialBlend=1;a.dopplerLevel=0;a.spread=0;
            a.rolloffMode=AudioRolloffMode.Logarithmic;a.minDistance=4;a.maxDistance=R26VoiceCodec.Range;a.priority=8;a.bypassReverbZones=true;
            R24LanPoseSnapshot pose;if(lobby!=null&&lobby.TryReadPresence(actor,out pose)&&pose.Pose!=null){var p=pose.Pose.Head.Position;s.Node.transform.position=new Vector3(p.X,p.Y,p.Z);}
            var label=new GameObject("Speaking indicator").AddComponent<TextMesh>();label.transform.SetParent(s.Node.transform,false);
            label.text="((o))";label.richText=false;label.font=font;label.fontSize=64;label.characterSize=.02f;label.anchor=TextAnchor.MiddleCenter;label.alignment=TextAlignment.Center;label.color=Talking;
            R26WorldText.Bind(label);label.gameObject.SetActive(false);s.Indicator=label;return s;
        }
        void Pause(Speaker s){if(!s.Playing)return;s.Source.Stop();s.Clip.SetData(new float[ClipSamples],0);s.Playing=false;s.Indicator.gameObject.SetActive(false);s.Cursor.Reset();}
        void RemoveSpeaker(string actor)
        {Speaker s;if(!speakers.TryGetValue(actor,out s))return;speakers.Remove(actor);speakingUntil.Remove(actor);if(s.Node!=null)Destroy(s.Node);if(s.Clip!=null)Destroy(s.Clip);}
        void ClearSpeakers(){retired.Clear();retired.AddRange(speakers.Keys);foreach(var actor in retired)RemoveSpeaker(actor);speakingUntil.Clear();}
        void OnDisable(){StopMic();ClearSpeakers();}
        void OnDestroy(){if(lobby!=null){lobby.VoiceReceived-=Receive;lobby.Changed-=RosterChanged;lobby=null;}StopMic();ClearSpeakers();}
    }
}
#endif
