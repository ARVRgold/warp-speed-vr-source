#if UNITY_6000_0_OR_NEWER
using System;
using System.IO;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Networking;
using UnityEngine;

namespace Ashfall.Integration.Playable.Input
{
    // Opt-in rig evidence for TACMAP-MUTE / DISTANCE / LASER (-ashfallTacmapEvidence true; NetBot only, XR off). Scripted here: the two
    // hand positions, the dominant aim and trigger (through the NetBot rig hooks) and "hold the support trigger" (HoldMap). Opening,
    // the hand anchor, the laser hit, the trigger ownership, the button press and the mute run through the production map, laser and
    // R26ProximityVoice paths. Writes <netbot log>.tacmap.log and head-camera captures beside it.
    public sealed class R26TacmapEvidence : MonoBehaviour
    {
        public static bool HoldMap;
        R23PlayableLoop root;StreamWriter log;string folder,role;
        bool active;float trigger;Quaternion aim=Quaternion.identity;Vector3 target;bool haveTarget;int targetKind=-2,targetIndex=-1;float stepAt,steadySince=-1;
        float began=-1,armedWait=-1;int next;bool failed;
        int received0,played0,sent0;long shots0;int ammo0;string otherName,ownName;
        R23VRRig.NetBotPoseHook previousPose;R23VRRig.NetBotFireHook previousFire;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot(){if(R25NetBot.Requested&&R25NetBot.Arg("-ashfallTacmapEvidence")=="true")new GameObject("R26 TACMAP evidence").AddComponent<R26TacmapEvidence>();}
        void OnEnable(){previousPose=R23VRRig.NetBotPose;R23VRRig.NetBotPose=Pose;previousFire=R23VRRig.NetBotFire;R23VRRig.NetBotFire=Fire;}
        void OnDisable(){R23VRRig.NetBotPose=previousPose;R23VRRig.NetBotFire=previousFire;HoldMap=false;if(log!=null){log.Dispose();log=null;}}
        void Note(string message)
        {
            if(log==null){string path=R25NetBot.Arg("-ashfallNetBotLog")+".tacmap.log";folder=Path.GetDirectoryName(path);role=R25NetBot.Arg("-ashfallNetBot");log=new StreamWriter(path){AutoFlush=true};}
            string line=Time.realtimeSinceStartup.ToString("F3",System.Globalization.CultureInfo.InvariantCulture)+" "+message;log.WriteLine(line);Debug.Log("R26 TACMAP "+message);
        }
        void Pose(R23VRRig rig,ref Vector2 move,ref Vector3 left,ref Vector3 right,ref bool tracked)
        {
            if(previousPose!=null)previousPose(rig,ref move,ref left,ref right,ref tracked);if(!active)return;
            var head=rig.transform.position+Vector3.up*1.6f;var forward=Vector3.ProjectOnPlane(rig.transform.forward,Vector3.up).normalized;var side=Vector3.Cross(Vector3.up,forward);
            move=Vector2.zero;tracked=true;left=head+forward*.35f-Vector3.up*.32f-side*.06f;right=head+forward*.24f-Vector3.up*.3f+side*.2f;
        }
        void Fire(ref Quaternion rotation,ref float pull)
        {
            if(previousFire!=null)previousFire(ref rotation,ref pull);if(!active)return;rotation=aim;pull=trigger;
        }
        bool FindButton(int kind,out Vector3 world,out string name)
        {
            world=Vector3.zero;name=null;var map=root.TacticalMap;
            for(int i=0;i<map.VoiceButtonCount;i++){int k;string n;Vector3 w;if(map.TryReadVoiceButton(i,out w,out k,out n)&&k==kind){world=w;name=n;targetIndex=i;return true;}}
            return false;
        }
        void Aim(int kind)
        {
            var map=root.TacticalMap;string name;targetKind=kind;
            if(kind<0){targetIndex=-1;target=map.SheetPoint(new Vector2(.5f,.5f));haveTarget=true;return;}
            haveTarget=FindButton(kind,out target,out name);if(!haveTarget){Note("FAIL no voice button of kind "+kind+" buttons="+map.VoiceButtonCount);failed=true;}
        }
        // Closed loop on the production laser ray: rotate the grip so the ray from the muzzle (or hand) meets the target.
        void Steer()
        {
            if(!haveTarget)return;Vector3 origin,direction;int hand=root.Gameplay.PrimaryHand;var grip=hand==0?root.Rig.Left:root.Rig.Right;
            if(root.TryReadMapLaserRay(hand,out origin,out direction)&&direction.sqrMagnitude>.0001f)aim=Quaternion.Slerp(Quaternion.identity,Quaternion.FromToRotation(direction.normalized,(target-origin).normalized),.5f)*grip.rotation;
            else aim=Quaternion.LookRotation(target-grip.position,Vector3.up)*Quaternion.Inverse(R23TrackedGripPose.LocalRotation);
        }
        void Capture(string label)
        {
            var camera=root.Rig.Head;var previous=camera.targetTexture;var activeTexture=RenderTexture.active;var rt=RenderTexture.GetTemporary(1280,720,24);Texture2D pixels=null;
            try{camera.targetTexture=rt;camera.Render();RenderTexture.active=rt;pixels=new Texture2D(1280,720,TextureFormat.RGB24,false);pixels.ReadPixels(new Rect(0,0,1280,720),0,0);pixels.Apply();File.WriteAllBytes(Path.Combine(folder,role+"-tacmap-"+label+".png"),pixels.EncodeToPNG());}
            finally{camera.targetTexture=previous;RenderTexture.active=activeTexture;RenderTexture.ReleaseTemporary(rt);if(pixels!=null)Destroy(pixels);}
            var map=root.TacticalMap;var head=root.Rig.Head.transform.position;
            Note("CAPTURE "+label+" open="+map.Opened+" laser="+map.LaserVisible+" onBoard="+map.LaserOnBoard+" hover="+map.LaserHover+" origin="+map.LaserOrigin.ToString("F3")+" point="+map.LaserPoint.ToString("F3")+" boardDistance="+(map.Board.position-head).magnitude.ToString("F3")+" boardScale="+map.Board.localScale.x.ToString("F2")+" buttons="+map.VoiceButtonCount+" "+VoiceState());
        }
        string VoiceState()
        {
            var v=root.Voice;return "mic="+v.MicEnabled+" sent="+v.SentPackets+" received="+v.ReceivedPackets+" played="+v.PlayedFrames+" otherMuted="+(otherName!=null&&v.Muted(otherName))+" shots="+root.Gameplay.LastAcceptedNativeShot+" ammo="+root.Gameplay.Ammo+" weapon="+(root.Gameplay.HasWeapon?root.Gameplay.ActiveWeaponId:"none")+" lastPress="+root.TacticalMap.LastVoicePoke;
        }
        void Mark(){var v=root.Voice;received0=v.ReceivedPackets;played0=v.PlayedFrames;sent0=v.SentPackets;shots0=root.Gameplay.LastAcceptedNativeShot;ammo0=root.Gameplay.Ammo;}
        void Check(string what,bool pass){Note((pass?"PASS ":"FAIL ")+what+" | "+VoiceState());failed|=!pass;}
        void LateUpdate()
        {
            if(root==null)root=FindAnyObjectByType<R23PlayableLoop>();if(root==null||!root.Ready||root.TacticalMap==null||root.Voice==null||root.LanSession==null)return;
            var lobby=root.LanSession.Lobby;if(lobby==null||lobby.State!=R24LanLobbyState.Connected&&lobby.State!=R24LanLobbyState.Hosting)return;
            if(began<0)
            {
                if(lobby.Members.Length<2||root.Voice.ReceivedPackets<40||root.Map==null||!root.Map.IsLoaded)return;
                if(armedWait<0)armedWait=Time.unscaledTime;if(!root.Gameplay.HasWeapon&&Time.unscaledTime-armedWait<45)return;
                foreach(var m in lobby.Members){if(m.Actor==lobby.OwnActor)ownName=m.Name;else if(otherName==null)otherName=m.Name;}
                began=Time.unscaledTime;stepAt=began;active=true;Note("BEGIN role="+R25NetBot.Arg("-ashfallNetBot")+" primaryHand="+root.Gameplay.PrimaryHand+" own="+ownName+" other="+otherName+" "+VoiceState());
            }
            var map=root.TacticalMap;
            if(haveTarget&&map.Opened){if(targetKind>=0)Aim(targetKind);Steer();}
            var v=root.Voice;bool onTarget=map.LaserOnBoard&&(map.LaserPoint-target).magnitude<(targetIndex<0?.02f:.005f)&&map.LaserHover==targetIndex;
            if(!onTarget)steadySince=-1;else if(steadySince<0)steadySince=Time.unscaledTime;onTarget&=Time.unscaledTime-steadySince>=.25f;
            switch(next)
            {
                case 0:if(!Wait(.5f,true,""))return;HoldMap=true;break;
                case 1:if(!Wait(.3f,map.Opened,"map open"))return;Check("map opens on the held support trigger",map.Opened);Aim(-1);break;
                case 2:if(!Wait(.3f,onTarget,"laser on the map image"))return;Capture("1-open-laser-on-map");Check("laser shown on the board, no button under it",map.LaserVisible&&map.LaserOnBoard&&map.LaserHover<0);Check("board at the old head-anchor distance (.84 m) and scale (.48)",Mathf.Abs((map.Board.position-root.Rig.Head.transform.position).magnitude-R24TacticalMap.HandAnchorDistance)<.01f&&Mathf.Abs(map.Board.localScale.x-.48f)<.001f);Check("one mic button per player",map.VoiceButtonCount==lobby.Members.Length);Aim(R26TacmapButtonKind.Mute);break;
                case 3:if(!Wait(.3f,onTarget,"laser on the other player's button"))return;Capture("2-laser-on-unmuted-button");Check("laser on the other player's button, unmuted",map.LaserHover>=0&&!v.Muted(otherName));Mark();trigger=1;break;
                case 4:if(!Wait(.15f,true,""))return;trigger=0;break;
                case 5:if(!Wait(.4f,true,""))return;map.PressCard(R24TacticalMap.CardMute);map.Refresh();Capture("3-muted-icon");Check("trigger press opened the card and MUTE muted the other player and fired no shot",v.Muted(otherName)&&root.Gameplay.LastAcceptedNativeShot==shots0&&root.Gameplay.Ammo==ammo0);HoldMap=false;Mark();break;
                case 6:if(!Wait(12,true,""))return;Check("muted: packets still arrive, nothing plays (received +"+(v.ReceivedPackets-received0)+", played +"+(v.PlayedFrames-played0)+")",v.ReceivedPackets-received0>50&&v.PlayedFrames==played0);HoldMap=true;break;
                case 7:if(!Wait(.3f,map.Opened,"map reopen"))return;Aim(R26TacmapButtonKind.Mute);break;
                case 8:if(!Wait(.3f,onTarget,"laser on the other player's button"))return;Mark();trigger=1;break;
                case 9:if(!Wait(.15f,true,""))return;trigger=0;break;
                case 10:if(!Wait(.4f,true,""))return;map.PressCard(R24TacticalMap.CardMute);map.Refresh();Capture("4-unmuted-again");Check("second press unmuted, no shot",!v.Muted(otherName)&&root.Gameplay.LastAcceptedNativeShot==shots0&&root.Gameplay.Ammo==ammo0);HoldMap=false;Mark();break;
                case 11:if(!Wait(12,true,""))return;Check("unmuted: playback resumed (received +"+(v.ReceivedPackets-received0)+", played +"+(v.PlayedFrames-played0)+")",v.PlayedFrames-played0>50);HoldMap=true;break;
                case 12:if(!Wait(.3f,map.Opened,"map reopen"))return;Aim(R26TacmapButtonKind.Mic);break;
                case 13:if(!Wait(.3f,onTarget,"laser on your own button"))return;Mark();trigger=1;break;
                case 14:if(!Wait(.15f,true,""))return;trigger=0;break;
                case 15:if(!Wait(.4f,true,""))return;Capture("5-own-mic-off");Check("own row button turned the mic off, no shot",!v.MicEnabled&&root.Gameplay.LastAcceptedNativeShot==shots0);HoldMap=false;Mark();break;
                case 16:if(!Wait(12,true,""))return;Check("mic off: nothing sent (sent +"+(v.SentPackets-sent0)+")",v.SentPackets==sent0);HoldMap=true;break;
                case 17:if(!Wait(.3f,map.Opened,"map reopen"))return;Aim(R26TacmapButtonKind.Mic);break;
                case 18:if(!Wait(.3f,onTarget,"laser on your own button"))return;Mark();trigger=1;break;
                case 19:if(!Wait(.15f,true,""))return;trigger=0;break;
                case 20:if(!Wait(.4f,true,""))return;Capture("6-own-mic-on");Check("own row button turned the mic back on, no shot",v.MicEnabled&&root.Gameplay.LastAcceptedNativeShot==shots0);HoldMap=false;Mark();break;
                case 21:if(!Wait(12,true,""))return;Check("mic on: sending again (sent +"+(v.SentPackets-sent0)+")",v.SentPackets-sent0>50);active=false;haveTarget=false;Note(failed?"RESULT FAIL":"RESULT PASS");break;
                default:return;
            }
            next++;stepAt=Time.unscaledTime;
        }
        bool Wait(float delay,bool ready,string what){float since=Time.unscaledTime-stepAt;if(since<delay)return false;if(ready)return true;if(since<delay+8)return false;Note("FAIL timeout waiting for "+what);failed=true;return true;}
    }
    // Button kinds for the evidence driver (R26TacticalMap.Voice.cs: MicButton=0 for your own row, MuteButton=1 for everyone else).
    static class R26TacmapButtonKind {public const int Mic=0,Mute=1;}
}
#endif
