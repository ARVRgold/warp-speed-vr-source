#if UNITY_6000_0_OR_NEWER
using System;using System.Collections.Generic;using System.Globalization;using UnityEngine;using Ashfall.Integration.Playable.Networking;using Ashfall.Integration.Playable.UI;using Ashfall.Modules.HealthStates;
namespace Ashfall.Integration.Playable
{
    // R26 CHARSELECT evidence (playtest 2026-11-19 OUTFIT-APPLY). Options (all optional):
    //  -ashfallNetBotOutfit <id>              pick this outfit on the outfit board (R23VrUI.PickAppearance, the card-tap handler) once in a room
    //  -ashfallNetBotOutfitSecond <id> -ashfallNetBotOutfitSecondAfter <s>   pick another one s seconds after play began (mid match)
    //  -ashfallNetBotOutfitExpect <id>        every peer logs what each REMOTE avatar wears; the checks below pass only if the remote wore this style
    //  -ashfallNetBotOutfitExpect2 <id>       the style to expect after the second pick
    //  -ashfallNetBotOutfitRequire a,b,c      phases that must be seen with the expected style: lobby warmup match respawn map2-warmup map2-match own
    //  -ashfallNetBotMapChange <map id> -ashfallNetBotMapChangeAfter <s>    host only: back to the room lobby, then open another map, s seconds into the match
    public sealed partial class R25NetBot
    {
        bool outfitArgs,outfitPicked,outfitSecondPicked,outfitChanged,outfitMapChangeStarted,outfitMapRequested;
        string outfitPick,outfitSecond,outfitExpect,outfitExpect2,outfitMapChange;float outfitSecondAfter=-1,outfitMapAfter=-1,outfitCloseAt=-1,outfitNextObserve,outfitMapStage=-1,outfitJoined=-1;
        string outfitLastOwn,outfitLastRemote="";string[] outfitRequire=new string[0];
        readonly HashSet<string> outfitSeen=new HashSet<string>();readonly Dictionary<string,int> outfitBaseDeaths=new Dictionary<string,int>();readonly HashSet<string> outfitDeathSeen=new HashSet<string>();
        // Host: wait this many extra seconds before the first map entry so a joiner can pick an outfit in the room lobby (-ashfallNetBotMapEntryDelay).
        float OutfitMapEntryDelay{get{float v;return Single.TryParse(Arg("-ashfallNetBotMapEntryDelay"),NumberStyles.Float,CultureInfo.InvariantCulture,out v)&&v>0&&v<300?v:0;}}
        string OutfitPhase()
        {
            var lobby=root.LanSession.Lobby;string scene=root.LanSession.PresenceScene;if(scene==null)return null;if(scene=="menu")return "lobby";
            var map=lobby==null?null:lobby.SelectedMap;if(map==null||!map.Active)return null;
            return map.Rules==null?"warmup":"match";
        }
        void ReadOutfitArgs()
        {
            outfitArgs=true;outfitPick=Arg("-ashfallNetBotOutfit");outfitSecond=Arg("-ashfallNetBotOutfitSecond");outfitExpect=Arg("-ashfallNetBotOutfitExpect");outfitExpect2=Arg("-ashfallNetBotOutfitExpect2");outfitMapChange=Arg("-ashfallNetBotMapChange");
            float v;if(Single.TryParse(Arg("-ashfallNetBotOutfitSecondAfter"),NumberStyles.Float,CultureInfo.InvariantCulture,out v))outfitSecondAfter=v;if(Single.TryParse(Arg("-ashfallNetBotMapChangeAfter"),NumberStyles.Float,CultureInfo.InvariantCulture,out v))outfitMapAfter=v;
            string req=Arg("-ashfallNetBotOutfitRequire");if(req.Length>0)outfitRequire=req.Split(',');
        }
        // Wears an outfit through the same code path as tapping a card, then leaves the board like BACK.
        bool PickOutfitThroughMenu(string id)
        {
            var ui=root.UI;if(ui.Page!=R23UiPage.Appearance)ui.OpenAppearance();if(ui.Page!=R23UiPage.Appearance)return false;
            bool ok=ui.PickAppearance(id);Write("outfit-pick","id="+id+" accepted="+ok+" page="+ui.OutfitPage+"/"+ui.OutfitPageCount+" worn="+ui.WornAppearanceId+" separateUseStep=none");
            if(ok)outfitCloseAt=Time.realtimeSinceStartup+1.5f;return ok;
        }
        void TickOutfitProof()
        {
            if(!outfitArgs)ReadOutfitArgs();var lobby=root.LanSession.Lobby;if(lobby==null||root.Appearance==null)return;
            float now=Time.realtimeSinceStartup;bool live=lobby.State==R24LanLobbyState.Hosting||lobby.State==R24LanLobbyState.Connected;
            if(outfitCloseAt>0&&now>=outfitCloseAt){outfitCloseAt=-1;root.UI.CloseAppearance();if(OutfitPhase()=="match"||OutfitPhase()=="warmup")root.UI.SetPlaying();}
            if(live&&lobby.Members.Length>1&&outfitJoined<0)outfitJoined=now;
            if(Arg("-ashfallNetBotOutfitShots")=="true"&&!outfitShotsDone&&outfitJoined>0&&now-outfitJoined>1.5f&&OutfitPhase()=="lobby")TickOutfitBoardShots(now);
            if(outfitPick.Length>0&&!outfitPicked&&outfitJoined>0&&now-outfitJoined>3&&(outfitShotsDone||Arg("-ashfallNetBotOutfitShots")!="true")&&OutfitPhase()=="lobby")outfitPicked=PickOutfitThroughMenu(outfitPick);
            if(outfitSecond.Length>0&&!outfitSecondPicked&&playBegan>=0&&outfitSecondAfter>=0&&now-playBegan>=outfitSecondAfter&&OutfitPhase()=="match"){outfitSecondPicked=PickOutfitThroughMenu(outfitSecond);if(outfitSecondPicked)outfitChanged=true;}
            if(mode=="host"&&outfitMapChange.Length>0&&outfitMapAfter>=0)TickOutfitMapChange(now,lobby);
            if(now<outfitNextObserve)return;outfitNextObserve=now+.5f;
            string own=root.Appearance.SelectedStyleId+"|pref="+root.Appearance.PreferredStyleId+"|loading="+root.Appearance.Loading;
            if(own!=outfitLastOwn){outfitLastOwn=own;Write("outfit-own","actor="+lobby.OwnActor+" loaded="+root.Appearance.SelectedStyleId+" preferred="+root.Appearance.PreferredStyleId+" loading="+root.Appearance.Loading+" phase="+OutfitPhase());
                if(outfitPick.Length>0&&root.Appearance.SelectedStyleId==outfitPick&&!root.Appearance.Loading)outfitSeen.Add("own");}
            string phase=OutfitPhase();if(phase==null||!live)return;string want=outfitChanged&&outfitExpect2.Length>0?outfitExpect2:outfitExpect;
            foreach(var member in lobby.Members)
            {
                if(member.Actor==lobby.OwnActor)continue;R24LanRemoteAvatar view;if(!root.LanSession.TryReadRemoteAvatar(member.Actor,out view))continue;
                string loaded=view.Appearance==null?null:view.Appearance.SelectedStyleId,requested=view.Appearance==null?null:view.Appearance.RequestedStyleId;
                R24LanHealthState health;bool haveHealth=lobby.TryReadHealth(member.Actor,out health);
                if(haveHealth){int baseline;if(!outfitBaseDeaths.TryGetValue(member.Actor,out baseline))outfitBaseDeaths[member.Actor]=health.Deaths;else if(health.Deaths>baseline)outfitDeathSeen.Add(member.Actor);}
                string key=(outfitMapRequested&&phase!="lobby"?"map2-":"")+phase;bool match=want.Length>0&&loaded==want&&view.Visible&&view.Appearance!=null&&!view.Appearance.Loading;
                string line=member.Actor+" scene="+phase+" loaded="+loaded+" requested="+requested+" visible="+view.Visible+" life="+(haveHealth?health.Life.ToString():"n/a")+" deaths="+(haveHealth?health.Deaths:-1)+" spawn="+(haveHealth?health.SpawnRevision:-1)+" map="+root.Map.MapId;
                if(line!=outfitLastRemote){outfitLastRemote=line;Write("outfit-remote",line+" expected="+want+" match="+match);}
                if(match){outfitSeen.Add(key);if(haveHealth&&health.Life==LifeState.Alive&&outfitDeathSeen.Contains(member.Actor)){if(outfitSeen.Add("respawn"))Write("outfit-proof","respawn: "+member.Actor+" wears "+loaded+" alive again after death count "+health.Deaths+" spawn="+health.SpawnRevision);}
                    if(outfitSeen.Contains(key)&&!outfitProofLogged.Contains(key)){outfitProofLogged.Add(key);Write("outfit-proof",key+": "+member.Actor+" wears "+loaded);}}
            }
        }
        bool outfitShotsDone;int outfitShotPage=-1;float outfitShotAt;
        // Evidence: open the board, flick the right stick through every page (the thumbstick path), capture each page and dump its layout.
        void TickOutfitBoardShots(float now)
        {
            var ui=root.UI;
            if(outfitShotPage<0){ui.OpenAppearance();if(ui.Page!=R23UiPage.Appearance)return;outfitShotPage=0;outfitShotAt=now+.8f;return;}
            if(now<outfitShotAt)return;
            Capture(300+outfitShotPage);Write("outfit-board","shot="+(300+outfitShotPage)+" "+ui.OutfitBoardDump());
            outfitShotPage++;if(outfitShotPage>=ui.OutfitPageCount){outfitShotsDone=true;return;}
            ui.ScrollOutfits(0,.016f,true);ui.ScrollOutfits(-1,.016f,true);outfitShotAt=now+.8f;
        }
        readonly HashSet<string> outfitProofLogged=new HashSet<string>();
        // Host: leave the match for the room lobby, then open another map (warm-up) and start its round again.
        void TickOutfitMapChange(float now,R24LanLobby lobby)
        {
            if(!outfitMapChangeStarted){if(playBegan>=0&&now-playBegan>=outfitMapAfter&&OutfitPhase()=="match"){outfitMapChangeStarted=true;bool ok=root.LanSession.RouteRoomLobby();Write("outfit-map-change","back to room lobby ok="+ok);outfitMapStage=now;}return;}
            if(!outfitMapRequested&&OutfitPhase()=="lobby"&&now-outfitMapStage>4&&!root.LanSession.MapEntryBlocked){outfitMapRequested=true;bool ok=root.LanSession.RouteMapEntry(outfitMapChange);startAfterWarmup=true;playBegan=-1;Write("outfit-map-change","open "+outfitMapChange+" ok="+ok);}
        }
        void OutfitChecks(List<string> pass,List<string> fail)
        {
            foreach(string phase in outfitRequire){if(phase.Length==0)continue;Check(pass,fail,"outfit-"+phase,outfitSeen.Contains(phase));}
        }
    }
}
#endif
