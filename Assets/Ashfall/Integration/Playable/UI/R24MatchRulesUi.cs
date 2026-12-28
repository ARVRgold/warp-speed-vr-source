#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.UI.Zine;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        R24PlayableMatchRules selectedMatchRules;
        int matchTab,matchRulePage;
        string localMatchStatus="";
        // Each enabled control has an actual local lifecycle/owner consumer. Root may
        // enable additional source controls only after wiring their production owners.
        readonly HashSet<string> availableMatchRules=new HashSet<string>(StringComparer.Ordinal){
            "max_players","teams","mode","time_limit","rounds","damage","headshots","build_damage","friendly_fire","enemy_revive","starting_health","starting_shield",
            "fists","parry","walk","fling","starting_builds","loadout","loot",
            "tanks","helicopters","vehicles","jetpack","grapple_gun","grapple_pull","grapple_pull_friends","flashbangs","smoke_grenades","catalog","respawn_delay","protection","downed_seconds","zone_enabled","zone_damage","zone_speed","zone_wait",
            "health_regen","shield_regen","start_backpacks","start_items","items_off"
            // 0.2.0: the FALLKEEPER leftovers catch / wake / chorus / props had no owner in this game; they stay in the rule set
            // (wire order, saved rules, lobby key unchanged) but are no longer offered.
            // 0.2.0 b3 item 9: dual_wield likewise (general dual wielding removed; the key always reads false).
        };
        TextMesh matchStatusText;
        Button matchStartButton;
        // 0.2.0: the nine-tab board (MatchTabs/MatchKeys) became the setlist and its MORE RULES strips (V020VrUI.Setlist.cs).
        static readonly string[] MatchPresetIds={"team_revive","team_respawn","free_for_all","bootleg","waves"};
        static readonly string[] MatchPresetLabels={"TEAM REVIVE","TEAM DEATHMATCH","FREE-FOR-ALL","BOOTLEG","ALL-NIGHTER"};
        public R24PlayableMatchRules SelectedMatchRules {get{return selectedMatchRules;}}
        public string LocalMatchStatus {get{return localMatchStatus;}}
        // Pending host data is not an actual Alive/Dead life state.
        bool pauseRoundActive;
        public void SetPauseRoundActive(bool active){if(pauseRoundActive==active)return;pauseRoundActive=active;if(Page==R23UiPage.Pause||Page==R23UiPage.MatchRules)Build();}
        bool authoritativeHealthPending;
        public bool AuthoritativeHealthPending{get{return authoritativeHealthPending;}}
        public void SetAuthoritativeHealthPending(bool pending){authoritativeHealthPending=pending;}
        string localMatchLife;float localMatchLifeRemaining;bool localMatchResults;TextMesh matchLifeNotice;
        public string LocalMatchLifeState {get{return localMatchLife;}}
        public string LocalMatchLifeCaption {get{return R24MatchLifeText.Notice(localMatchLife,localMatchLifeRemaining,localMatchResults);}}
        public void SetLocalMatchLifeState(string lifeName,float remainingSeconds,bool results=false)
        {
            Require();string state=R24MatchLifeText.Normalize(lifeName);
            if(float.IsNaN(remainingSeconds)||float.IsInfinity(remainingSeconds))throw new ArgumentOutOfRangeException("remainingSeconds");
            bool changed=state!=localMatchLife||results!=localMatchResults;
            localMatchLife=state;localMatchLifeRemaining=Mathf.Max(0,remainingSeconds);localMatchResults=state!=null&&results;
            // Source match_hud_r3 is a notice, not a field-menu page. Actual open
            // menus stay open; only an obsolete death modal is returned to HUD.
            if(state!=null&&(!localMatchResults||state=="alive")&&Page==R23UiPage.Dead&&!DeathKitAvailable){SetPlaying();return;}
            // 0.2.0 b3 (FEEDBACK item 4): in a local match with your own kit, dying shows the death screen with CHANGE KIT (V020VrUI.DeathKit.cs).
            if(changed&&Page==R23UiPage.Playing&&DeathKitAvailable){SetPage(R23UiPage.Dead);return;}
            if(localMatchResults&&state!="alive"&&Page==R23UiPage.Playing){
                var loop=GetComponentInParent<R23PlayableLoop>();
                // The poster (R26MatchEndCelebration) is the results page, dead or alive; this old sheet used to open on top of it.
                if(loop!=null&&loop.ActualMatchRules!=null&&loop.GetComponent<R26MatchEndCelebration>()!=null)return;
                SetPage(R23UiPage.Dead);return;
            }
            if(Page==R23UiPage.Dead&&changed)Build();
            else if(Page==R23UiPage.Dead&&matchLifeNotice!=null)matchLifeNotice.text=LocalMatchLifeCaption;
            else if(Page==R23UiPage.Dead)SyncZineLifeNotice(); // 0.2.1 zine death screen (V021VrUI.Confirm.cs)
            RefreshLocalMatchGhostHud();
        }
        void BuildMatchLifePage()
        {
            if(!localMatchResults){BuildMatchLifeSheet();return;} // 0.2.1: respawning/downed is a zine sheet (V021VrUI.Confirm.cs)
            if(localMatchResults){BuildMatchResultsSheet();return;} // 0.2.1: results are a zine sheet too (V021VrUI.Results.cs); the R25 lines below are no longer drawn
            title.text=R24MatchLifeText.Title(localMatchLife,localMatchResults);
            matchLifeNotice=Text(panel,LocalMatchLifeCaption,new Vector3(0,.22f,-.01f),.026f,1.16f,Hex(R25Theme.Text));
            if(localMatchResults)BuildSurvivalResults();
            // Results: the host (or offline player) restarts; guests wait for the host. HOME follows the room rules.
            if(localMatchResults&&!RoomGuest)MenuCard(RestartMatchLabel,-.07f,"pause0993_0",delegate{if(RestartRequested!=null)RestartRequested();});
            else if(localMatchResults)Text(panel,"THE HOST STARTS THE NEXT MATCH",new Vector3(0,-.07f,-.01f),.024f,1.16f,Hex(R25Theme.TextDim));
            else if(DeathKitOffered)MenuCard("CHANGE KIT",-.07f,"settings_2",OpenDeathKit); // 0.2.0 b3: applies on respawn (V020VrUI.DeathKit.cs)
            AddButton(panel,HomeCaption(),0,-.51f,1.2f,.11f,RequestHome,.033f);
        }
        public event Action<R24PlayableMatchRules> MatchRulesChanged;
        public event Action<R24PlayableMatchRules> MatchStartRequested;
        public void OpenMatchRules(){matchTab=0;OpenSubpage(R23UiPage.MatchRules);}
        public void SetLocalMatchStatus(string value)
        {
            localMatchStatus=Clean(value,140);
            if(Page==R23UiPage.MatchRules&&matchStatusText!=null)matchStatusText.text=MatchStatusCaption();
            if(Page==R23UiPage.MatchRules&&setlistStatus!=null)ZineText.Set(setlistStatus,SetlistStatusLine());
        }
        string MatchMapId(){return SelectedMapId??World.R23MapCatalog.DefaultId;}
        R24PlayableMatchRules DisplayMatchRules {get{return selectedMatchRules??R24PlayableMatchRules.ForPreset(DefaultPresetId,MatchMapId());}}
        // 0.2.0 b3 item 11 (author): "the default mode for bots should be deathmatch". With bots on, rules nobody picked a
        // mode for (no selection yet, or the map's host preset) start as DEATHMATCH (team respawn, the MODE sticker's
        // DEATHMATCH). A mode the player picks (MODE sticker, setlist stickers) is kept; with bots off the old default stays.
        public static bool BotsOn {get{var bots=BotMove.R26BotRuntime.Active;return bots!=null&&bots.SelectedMode!="off";}}
        public static string DefaultPresetId {get{return BotsOn||!Progression.ProgressionRuntime.IsUnlocked("mode:team_revive")?"team_respawn":"team_revive";}} // 0.3.0: TEAM REVIVE opens at level 8
        static R24PlayableMatchRules BotDefaultMode(R24PlayableMatchRules rules,R27MapHostPreset preset)
        {
            if(rules==null||!BotsOn||rules.Mode!="revive")return rules;
            var deathmatch=rules.WithGameMode("team_respawn");
            return preset==null?deathmatch:preset.ModeMovementRules(deathmatch);
        }
        internal void ApplyMapHostPreset(string id)
        {
            if(LanMapHostOnly)return;
            var preset=R27MapHostPreset.Find(id);
            if(preset!=null)PublishMatchRules(BotDefaultMode(preset.RulesFor(id,RoomHost?room.Members:0),preset));
        }
        public bool ResetMapHostPreset()
        {
            if(MatchRulesLocked||LanMapHostOnly||R27MapHostPreset.Find(SelectedMapId)==null)return false;
            ApplyMapHostPreset(SelectedMapId);
            if(Page==R23UiPage.MatchRules)Build();
            return true;
        }
        public void SelectMatchPreset(string presetId)
        {
            if(LanMapHostOnly||MatchRulesLocked)return;
            Require();var presetRules=R24PlayableMatchRules.ForPreset(presetId,MatchMapId());var mapPreset=R27MapHostPreset.Find(MatchMapId());if(mapPreset!=null)presetRules=mapPreset.KeepWeaponRules(presetRules);PublishMatchRules(presetRules);
            if(Page==R23UiPage.MatchRules)Build();
        }
        public void SetMatchRuleAvailable(string sourceKey,bool available)
        {
            Require();DisplayMatchRules.ReadSourceValue(sourceKey);
            if(available)availableMatchRules.Add(sourceKey);else availableMatchRules.Remove(sourceKey);
            if(Page==R23UiPage.MatchRules)Build();
        }
        public bool IsMatchRuleAvailable(string sourceKey){return !LanMapHostOnly&&!MatchRulesLocked&&!(sourceKey=="rounds"&&(R24ArchiveRoundPolicy.FiveLevels(MatchMapId())||DisplayMatchRules.Mode=="waves"))&&availableMatchRules.Contains(sourceKey)&&!(IsReviveVitalsRule(sourceKey)&&DisplayMatchRules.Mode!="revive")&&!(DisplayMatchRules.Mode!="revive"&&sourceKey.StartsWith("zone_",StringComparison.Ordinal))&&!(sourceKey=="teams"&&(DisplayMatchRules.Teams==0||DisplayMatchRules.Mode=="waves"))&&!(sourceKey=="time_limit"&&!DisplayMatchRules.HasTimeCap);}
        static bool IsReviveVitalsRule(string key){return key==R24PlayableMatchRules.ReviveHealthKey||key==R24PlayableMatchRules.ReviveShieldKey;}
        public bool SetMatchRule(string sourceKey,object value)
        {
            Require();if(!IsMatchRuleAvailable(sourceKey))return false;
            string mode=DisplayMatchRules.Mode;
            var next=DisplayMatchRules.With(sourceKey,value).WithMap(MatchMapId());
            if(sourceKey=="mode")next=R27MapHostPreset.Find(MatchMapId())?.ModeMovementRules(next)??next;
            PublishMatchRules(next);
            if(Page==R23UiPage.MatchRules){if(mode!=DisplayMatchRules.Mode)Build();else{RefreshSettingsRows();RefreshMatchActions();}}
            return true;
        }
        public void ClearMatchSelection()
        {
            if(LanMapHostOnly)return;
            Require();selectedMatchRules=null;if(MatchRulesChanged!=null)MatchRulesChanged(null);
            if(Page==R23UiPage.MatchRules)Build();
        }
        // 0.2.0 b3 item 12 / HUD item 7: true while START MATCH can start a match from here (no match running, this player
        // controls the match, a map is picked). The HUD's lobby START MATCH button shows on this and calls RequestMatchStart().
        public bool LobbyStartAvailable {get{return initialized&&!pauseRoundActive&&MayControlMatch&&CanStartSelectedMatch;}}
        public bool CanStartSelectedMatch {get{return !LanMapHostOnly&&SelectedMapId!=null&&MatchStartRequested!=null;}}
        public void ApplyLanMatchRules(R24PlayableMatchRules rules){if(rules==null)throw new ArgumentNullException("rules");selectedMatchRules=runningMatchRules=rules;if(Page==R23UiPage.MatchRules||Page==R23UiPage.Ready)Build();}
        public bool RequestMatchStart()
        {
            Require();
            if(!CanStartSelectedMatch||Page==R23UiPage.Loading||Page==R23UiPage.Error||Page==R23UiPage.Dead)return false;
            // A room that is loading, counting down or entering a world takes no second start.
            if(!MayControlMatch){SetRoomNotice("Wait for the room to finish loading");return false;}
            // 0.4.1 ("it never swapped the gun"): saved rules may still carry the kit you had before; you start with the one you have now.
            var request=Speed.SpeedStartingLoadout.Current(DisplayMatchRules).WithMap(SelectedMapId);PublishMatchRules(request);runningMatchRules=request;
            // Actual Root owns map loading, Health, countdown and match launch.
            // No SetPlaying, legacy StartRequested or exploration MapSelected here.
            if(MatchStartRequested==null)return false;
            MatchStartRequested(request);return true;
        }
        void PublishMatchRules(R24PlayableMatchRules value)
        {
            selectedMatchRules=value;
            if(MatchRulesChanged!=null)MatchRulesChanged(value);
        }
        string NextMatchCaption()
        {var rules=DisplayMatchRules;return "NEXT MATCH: "+MatchPresetLabels[Array.IndexOf(MatchPresetIds,rules.PresetId)]+" / CATALOG "+(rules.Catalog?"ON":"OFF");}
        string MatchStatusCaption()
        {
            // Line 1: what is running now, else what START MATCH would start. Line 2: the real session.
            string running=room.Preset.Length>0?PresetLabel(room.Preset):runningMatchRules!=null?PresetLabel(runningMatchRules.PresetId):"";
            string selection=pauseRoundActive?"MATCH RUNNING"+(running.Length>0?" / "+running:""):selectedMatchRules==null?"WARM-UP / START USES "+PresetLabel(DefaultPresetId):"NEXT MATCH / "+PresetLabel(selectedMatchRules.PresetId);
            // In a room the session line is read from the room itself, never from a local "offline" label.
            string detail=InRoomUi?Networking.R26RoomStatus.MatchDetail(localMatchStatus):localMatchStatus;
            string session=InRoomUi?RoomLine()+(detail.Length>0?"   |   "+detail:""):detail;
            return selection+(String.IsNullOrEmpty(session)?"":"\n"+session);
        }
        void CycleMatchRule(string key)
        {
            if(key=="mode")
            {
                // 0.3.0: modes progression has not opened are skipped.
                int at=Mathf.Max(0,Array.IndexOf(MatchPresetIds,DisplayMatchRules.PresetId)),next=-1;
                for(int n=1;n<MatchPresetIds.Length&&next<0;n++){int k=(at+n)%MatchPresetIds.Length;if(Progression.ProgressionRuntime.IsUnlocked("mode:"+MatchPresetIds[k]))next=k;}
                if(next<0)return;
                Progression.ProgressionRuntime.MarkSeen("mode:"+MatchPresetIds[next]);
                var rules=DisplayMatchRules.WithGameMode(MatchPresetIds[next]);
                rules=R27MapHostPreset.Find(MatchMapId())?.ModeMovementRules(rules)??rules;
                PublishHostRules(rules);
                return;
            }
            object current=DisplayMatchRules.ReadSourceValue(key);
            if(current is bool){SetMatchRule(key,!(bool)current);return;}
            var choices=R24PlayableMatchRules.Choices(key);if(choices.Length==0)return;
            SetMatchRule(key,choices[(Array.IndexOf(choices,(string)current)+1)%choices.Length]);
        }
        void RefreshMatchActions()
        {
            if(matchStatusText!=null)matchStatusText.text=MatchStatusCaption();
            if(setlistStatus!=null)ZineText.Set(setlistStatus,SetlistStatusLine());
            if(matchStartButton!=null)matchStartButton.Enabled=MayControlMatch&&CanStartSelectedMatch;
        }
    }
}
#endif
