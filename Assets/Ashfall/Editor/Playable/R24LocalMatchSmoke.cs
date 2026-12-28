#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Modules.Player;
using Ashfall.Modules.HealthStates;
using Ashfall.Modules.WeaponHandling;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.TeamLaunch;
using Ashfall.Integration.Playable.MatchZone;
using Ashfall.Integration.Playable.UI;
using UnityEngine;
namespace Ashfall.Editor.Playable
{
    // Actual XR-off Root/UI/Health/zone/terrain/carrier integration. A compiled
    // fixture is not a native pass, a peer session or headset acceptance.
    public sealed class R24LocalMatchSmoke
    {
        readonly bool focusedFixes,equipmentOnly;
        public R24LocalMatchSmoke(bool focusedFixes=false,bool equipmentOnly=false){this.focusedFixes=focusedFixes;this.equipmentOnly=equipmentOnly;}
        [Serializable] sealed class Group {public string name="",error="";public bool passed;public List<string> notes=new List<string>();}
        [Serializable] sealed class Receipt {public bool success,nativeExecuted,headsetVerified=false;public string error="",startedUtc="",finishedUtc="";public List<Group> groups=new List<Group>();}
        R23PlayableLoop loop;Receipt receipt;Saved saved;float deadline;long buildTick=9000000;
        public bool AutoFinish=true;
        public bool Passed{get;private set;}public string Json{get;private set;}
        static Float3 F(Vector3 v){return new Float3(v.x,v.y,v.z);}static Vector3 V(Float3 p){return new Vector3(p.X,p.Y,p.Z);}
        static void Need(bool value,string why){if(!value)throw new InvalidOperationException(why);}
        void Bound(){Need(Time.realtimeSinceStartup<deadline,"Actual local-match fixture exceeded 300s active bound");}
        void Note(Group g,string text){g.notes.Add(text);Debug.Log("R24 LOCAL MATCH "+g.name+": "+text);}
        Group Add(string name){var g=new Group{name=name};receipt.groups.Add(g);return g;}
        public IEnumerator Run()
        {
            receipt=new Receipt{startedUtc=DateTime.UtcNow.ToString("o")};float readyEnd=Time.realtimeSinceStartup+120;
            while(Time.realtimeSinceStartup<readyEnd){loop=UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>();if(loop!=null&&(loop.Ready||loop.Failure!=null))break;yield return null;}
            if(loop==null||!loop.Ready||UnityEngine.XR.XRSettings.isDeviceActive){receipt.error="Actual ready XR-disabled playable scene required: "+(loop==null?"no Root":loop.Failure);Finish();yield break;}
            receipt.nativeExecuted=true;saved=new Saved(loop);deadline=Time.realtimeSinceStartup+300;
            try
            {
                loop.ManualSmoke=true;loop.ExternalProbePump=true;loop.Rig.enabled=false;loop.Gameplay.ExternalInputPump=true;loop.Calibration.SuppressPersistence=true;
                loop.Rig.TrackingOrigin.localPosition=Vector3.zero; // controlled XR-off source eye height; saved/restored below
                loop.Rig.Head.transform.SetLocalPositionAndRotation(new Vector3(0,1.7088f,0),Quaternion.identity);
                loop.Rig.Left.SetLocalPositionAndRotation(new Vector3(-.22f,1.16f,.24f),Quaternion.identity);
                loop.Rig.Right.SetLocalPositionAndRotation(new Vector3(.22f,1.16f,.24f),Quaternion.identity);
                foreach(string name in equipmentOnly?new[]{"ActualCustomDeathmatchInfiniteOwners"}:focusedFixes?new[]{"ActualCustomDeathmatchInfiniteOwners","ActualFfaNoZoneHealthRespawn"}:new[]{"ActualDefaultWarmup","ActualCustomDeathmatchInfiniteOwners","ActualFfaNoZoneHealthRespawn","ActualTeamReviveDeckConsoleCarrier","ActualForgeSoloVehicles"})
                {
                    var g=Add(name);IEnumerator routine=name=="ActualDefaultWarmup"?Warmup(g):name=="ActualCustomDeathmatchInfiniteOwners"?InfiniteEquipment(g):name=="ActualFfaNoZoneHealthRespawn"?Ffa(g):name=="ActualForgeSoloVehicles"?ForgeVehicles(g):Revive(g);
                    var work=Drive(g,routine);while(work.MoveNext())yield return work.Current;
                }
                var cleanup=Add("ActualSceneCleanup");var restore=Drive(cleanup,Restore(cleanup));while(restore.MoveNext())yield return restore.Current;
            }
            finally
            {
                // Also runs on cancellation/timeout; never leave a live source match,
                // altered tracking locals, saved preferences or a carrier behind.
                try{if(loop!=null&&loop.Ready)loop.ReturnToLobby();}catch(Exception e){receipt.error+=" Cleanup lobby: "+e;}
                saved.RestoreFlagsAndPoses(loop);Finish();
            }
        }
        IEnumerator Drive(Group group,IEnumerator routine)
        {
            var stack=new Stack<IEnumerator>();stack.Push(routine);
            try
            {
                while(stack.Count>0)
                {
                    bool moved=false;object value=null;try{Bound();moved=stack.Peek().MoveNext();if(moved)value=stack.Peek().Current;}catch(Exception e){group.error=e.ToString();Debug.LogError("R24 LOCAL MATCH FAIL "+group.name+": "+e);break;}
                    if(!moved){var done=stack.Pop() as IDisposable;if(done!=null)done.Dispose();continue;}
                    var nested=value as IEnumerator;if(nested!=null)stack.Push(nested);else yield return value;
                }
                group.passed=group.error.Length==0;
            }
            finally{while(stack.Count>0){var done=stack.Pop() as IDisposable;if(done!=null)done.Dispose();}}
        }
        void Finish()
        {
            receipt.success=receipt.nativeExecuted&&receipt.error.Length==0&&receipt.groups.Count==(equipmentOnly?2:focusedFixes?3:6); // 0.2.1: five groups + cleanup since v020 added ActualForgeSoloVehiclesforeach(var g in receipt.groups)receipt.success&=g.passed&&g.error.Length==0;
            receipt.finishedUtc=DateTime.UtcNow.ToString("o");Passed=receipt.success;Json=JsonUtility.ToJson(receipt,true);Debug.Log("R24 LOCAL MATCH TERMINAL "+Json);if(AutoFinish)R23SmokeControl.Finish(Passed,Json);
        }
        IEnumerator Warmup(Group g)
        {
            Note(g,"INITIAL actual defaults selected="+(loop.UI.SelectedMatchRules==null?"null":loop.UI.SelectedMatchRules.PresetId)+" active="+loop.MatchActive);
            Need(loop.UI.SelectedMatchRules==null&&loop.ActualMatchRules==null&&!loop.MatchActive,"Fresh Root auto-selected a local match; do not clear it to manufacture a default pass");
            loop.ReturnToLobby();Need(loop.UI.SetSelectedMap(RulesNeutralMap.Id),"Actual installed neutral map choice unavailable");loop.UI.OpenMatchRules();
            Note(g,"BEFORE default rules: selected="+(loop.UI.SelectedMatchRules==null?"null":loop.UI.SelectedMatchRules.PresetId)+" match="+loop.MatchActive+" actual="+(loop.ActualMatchRules!=null));
            Need(loop.UI.SelectedMatchRules==null&&loop.ActualMatchRules==null&&!loop.MatchActive,"Opening source rule page silently selected/started a match"); // 0.2.1: no explicit RequestMatchStart here: with nothing selected START uses the default preset by design (R24MatchRulesUi "WARM-UP / START USES ..."), so calling it started a real match and broke every later group
            loop.UI.ToggleMenu();Need(loop.UI.ConfirmMapSpawn(true),"Existing source warm-up GAME SPAWN route refused"); // 0.2.1: OpenSpawnChoice is now an alias of the same RequestMapLobby, so calling both refused the second (page already Loading)
            yield return Wait(delegate{return loop.Ready&&loop.Map.MapId==RulesNeutralMap.Id&&loop.UI.Page==R23UiPage.Playing;},65,"actual warm-up neutral map entry");Pump();
            Need(!loop.MatchActive&&loop.ActualMatchRules==null&&loop.MatchZoneOwner==null&&!loop.TeamLaunch.Eligible&&!loop.Rig.CarrierActive&&loop.UI.LocalMatchLifeState==null,"warm-up inherited local match/zone/deck/life policy");
            Need(FloorAt(loop.Rig.transform.position,loop.Map.transform,2)!=null,"Actual Range warm-up spawn has no native floor");
            Note(g,"Actual pre-existing UI GAME SPAWN callback loaded Range and entered warm-up; no match owner/zone/deck. No peer or scene stand-in.");
        }
        IEnumerator Begin(Group g,string preset,string map=null)
        {
            map=map??RulesNeutralMap.Id;Bound();Need(loop.Ready,"Previous actual map not ready");loop.ReturnToLobby();Need(loop.UI.SetSelectedMap(map),"Actual map catalog entry absent: "+map);loop.UI.OpenMatchRules();loop.UI.SelectMatchPreset(preset);yield return null;
            Note(g,"BEFORE selection "+preset+" actual="+(loop.ActualMatchRules!=null)+" pending="+loop.UI.SelectedMatchRules.PresetId+" map="+loop.UI.SelectedMapId);
            Need(!loop.MatchActive&&loop.ActualMatchRules==null,"Preset selection auto-started a match");
        }
        IEnumerator Start(Group g,string map=null)
        {
            Need(loop.UI.RequestMatchStart(),"Public actual UI START MATCH request refused");yield return Wait(delegate{return loop.Ready&&loop.MatchActive&&loop.UI.Page==R23UiPage.Playing;},65,"actual UI->Root match start: "+loop.MatchStatus);
            Pump();Need(loop.Gameplay.LocalMatchHealthConfigured&&loop.Map.MapId==(map??RulesNeutralMap.Id),"UI request did not configure actual loaded map/Health owner");State(g,"AFTER actual start");
        }
        // 0.2.0: solo matches on forge maps get the hosted vehicle placement (R24LanSession.PlaceLocalForgeVehicles): bikes beside
        // authored spawns, plus one tank and one helicopter on a map of 100 m or more. forge:sodium-knot is 760 x 760 m.
        IEnumerator ForgeVehicles(Group g)
        {
            const string map="forge:sodium-knot";
            yield return Begin(g,"free_for_all",map);
            foreach(var rule in new[]{"vehicles","tanks","helicopters"})Need(loop.UI.SetMatchRule(rule,true),"Actual vehicle rule unavailable: "+rule);
            yield return Start(g,map);
            Need(loop.LanSession!=null&&loop.LanSession.Lobby==null,"Forge vehicles fixture must be a solo (no peer) match");
            Need(Ashfall.Integration.Playable.Vehicles.R25VehicleKinds.LargeMap(map,loop.Map.Bounds.size.x,loop.Map.Bounds.size.z),"Sodium Knot no longer reads as a 100 m+ map: "+loop.Map.Bounds.size);
            int expected=0,bikes=0,tanks=0,helicopters=0;
            float until=Time.realtimeSinceStartup+8;
            while(true)
            {
                expected=loop.LanSession.LocalForgeBikeTarget;bikes=tanks=helicopters=0;var rows=loop.Rig.ReadVehicles==null?null:loop.Rig.ReadVehicles();
                if(rows!=null)foreach(var row in rows){if(row.Id.StartsWith("local/bike/",StringComparison.Ordinal))bikes++;else if(row.Id=="local/tank/0")tanks++;else if(row.Id=="local/helicopter/0")helicopters++;}
                if(expected>=2&&bikes>=expected&&tanks==1&&helicopters==1||Time.realtimeSinceStartup>until)break;
                yield return null;
            }
            Need(bikes==expected&&expected>=2,"Solo forge match placed "+bikes+" bikes, expected "+expected);
            Need(tanks==1&&helicopters==1,"Solo 100 m+ forge match lacks its tank/helicopter: tanks="+tanks+" helicopters="+helicopters);
            foreach(var row in loop.Rig.ReadVehicles())if(row.Id.StartsWith("local/",StringComparison.Ordinal))Need(row.Home.IsFinite&&!loop.Map.IsBelowFallFailsafe(row.Home.Y),"Vehicle placed outside the world: "+row.Id);
            Note(g,"PASS solo forge:sodium-knot placed "+bikes+" bikes (expected "+expected+"), 1 tank, 1 helicopter with vehicles/tanks/helicopters on.");
            loop.ReturnToLobby();
        }
        IEnumerator InfiniteEquipment(Group g)
        {
            yield return Begin(g,"team_respawn");foreach(var option in new[]{new KeyValuePair<string,object>("damage",0f),new KeyValuePair<string,object>("catalog",true),new KeyValuePair<string,object>("infinite_ammo",true),new KeyValuePair<string,object>("infinite_builds",true),new KeyValuePair<string,object>("time_limit",0),new KeyValuePair<string,object>("loadout","standard")})Need(loop.UI.SetMatchRule(option.Key,option.Value),"Custom match rule unavailable: "+option.Key);yield return Start(g);var h=loop.Gameplay;var r=loop.ActualMatchRules;
            Need(r.Mode=="respawn"&&r.Damage==0&&r.Catalog&&r.InfiniteAmmo&&r.InfiniteBuilds&&r.TimeLimit==0&&!r.ZoneEnabled,"Actual custom deathmatch lost source overrides");
            Need(loop.MatchZoneOwner.State==null&&!loop.TeamLaunch.Eligible,"Custom deathmatch unexpectedly created zone or team deck");
            Need(h.OwnedWeaponActionIds.Length==3&&h.OwnsWeapon("cx4")&&h.OwnsWeapon("px4")&&h.OwnsWeapon("m1014"),"Custom deathmatch actual source standard kit differs");
            h.NotifyFocus(true);h.SetGameplayPaused(false);
            Action<string> binding=stage=>{var active=h.ReadWeaponState(h.ActiveWeaponActionId);var expected=h.ReadWeaponState("m1014");string instance;Vector3 center,at;Quaternion rotation;bool oldMagnum=h.TryReadWorldWeapon("magnum",out instance,out center,out at,out rotation);Note(g,stage+": action="+h.ActiveWeaponActionId+" profile="+h.ActiveWeaponId+" held="+h.HasWeapon+" primary="+h.PrimaryHand+" activeLoaded="+h.Ammo+" phase="+active.Phase+" shots="+active.Shots+" m1014Loaded="+expected.Loaded+" m1014Seated="+expected.Seated+" m1014Phase="+expected.Phase+" owned="+string.Join(",",h.OwnedWeaponActionIds)+" worlds="+h.WorldWeaponActionIds.Length+" legacyMagnumGround="+oldMagnum+" shells="+h.ReadAmmoReserveFamily("shells")+" storedShells="+h.ReadStoredAmmoReserveFamily("shells"));};
            Action<string> reloadState=stage=>{binding(stage);HandlingInput controls;Vector3 local,origin;Quaternion rotation;float scale;bool sampled=h.TryReadReloadControls(out controls,out local,out origin,out rotation,out scale);Vector3 art;Quaternion artRotation;bool artVisible=h.TryReadHandArtPose(0,out art,out artRotation);var state=h.ReadWeaponState(h.ActiveWeaponActionId);Note(g,stage+" reload: bolt="+state.BoltTravel.ToString("F6")+" seated="+state.Seated+" nativeContact="+h.ReloadHandOccupied+" sampled="+sampled+" sampledLocal="+V(controls.SupportLocal).ToString("F6")+" currentLocal="+local.ToString("F6")+" frameOrigin="+origin.ToString("F6")+" frameEuler="+rotation.eulerAngles.ToString("F3")+" scale="+scale+" rawLeft="+loop.Rig.Left.position.ToString("F6")+" rawRight="+loop.Rig.Right.position.ToString("F6")+" leftArt="+art.ToString("F6")+" artVisible="+artVisible+" grip="+controls.Grip+" tracked="+controls.PrimaryTracked+"/"+controls.SupportTracked+" reserved="+controls.PrimaryClimbing+"/"+controls.SupportReserved+" inputEnabled="+controls.Enabled+" paused="+controls.Paused+" headBlocked="+controls.HeadObstructed);};
            binding("BEFORE actual custom deathmatch equip");Need(h.EquipOwned("m1014",1),"Actual source owned M1014 equip refused");binding("AFTER actual custom deathmatch equip");
            Vector3 forward=Vector3.ProjectOnPlane(loop.Rig.Head.transform.forward,Vector3.up).normalized;if(forward.sqrMagnitude<.5f)forward=Vector3.forward;
            loop.Rig.Right.SetPositionAndRotation(loop.Rig.Head.transform.position+forward*.24f-Vector3.up*.22f,Quaternion.LookRotation(forward)*Quaternion.Inverse(R23TrackedGripPose.LocalRotation));
            loop.Rig.Left.position=loop.Rig.Head.transform.position-forward*.15f-Vector3.up*.25f;Physics.SyncTransforms();
            h.TickInput(.02f,WeaponFrame());binding("AFTER actual custom deathmatch neutral grip");
            Need(h.ActiveWeaponActionId=="m1014"&&h.ActiveWeaponId=="m1014"&&h.HasWeapon,"Custom deathmatch neutral grip replaced the actual equipped M1014 instance");int stored=h.ReadStoredAmmoReserveFamily("shells"),before=h.Ammo;
            R23ShotPose bore;Need(h.TryReadDisplayedShotPose(out bore)&&MapClear(loop.Rig.Head.transform.position,V(bore.Origin)),"Actual custom deathmatch head-to-muzzle lane blocked");
            bool shot=h.TickInput(.02f,WeaponFrame(trigger:1));binding("AFTER actual custom deathmatch trigger");Note(g,"BEFORE unlimited reload acceptedShot="+shot+" loaded="+h.Ammo+" reserve="+h.ReadAmmoReserveFamily("shells")+" stored="+stored);
            Need(shot&&h.Ammo==before-1&&h.ReadAmmoReserveFamily("shells")==-1,"Actual native custom deathmatch shot/unlimited family policy failed");
            reloadState("BEFORE actual eject neutral");h.TickInput(.02f,WeaponFrame());reloadState("BEFORE actual stick-click eject");h.TickInput(.02f,WeaponFrame(click:true));reloadState("AFTER actual stick-click eject");Need(h.ReloadStage==ReloadPhase.NeedsMagazine,"Actual source M1014 stick-click eject refused");h.TickInput(.02f,WeaponFrame());reloadState("AFTER actual offer neutral");
            loop.Rig.Left.position=h.ReloadOfferPosition;reloadState("BEFORE actual offer grip");h.TickInput(.02f,WeaponFrame(left:.8f));reloadState("AFTER actual offer grip");
            loop.Rig.Left.position=h.ReloadInsertionPosition;reloadState("BEFORE actual UP insertion");h.TickInput(.02f,WeaponFrame(left:.8f));reloadState("AFTER actual UP insertion");Need(h.ReloadStage==ReloadPhase.NeedsRack,"Actual custom deathmatch UP shell-pack insertion refused");
            reloadState("BEFORE actual handle neutral");h.TickInput(.02f,WeaponFrame());reloadState("AFTER actual handle neutral");
            loop.Rig.Left.position=h.ChargingGripPosition;reloadState("BEFORE actual handle grip");
            string aimed;Vector3 aimedCenter;float aimedScore;
            Note(g,"BEFORE source handle priority: reloadClaimsLeft="+h.ReloadClaimsHand(0)+" worldEligible="+h.WorldPickupHandEligible(0)+" aimedWorld="+h.TryReadAimedWorldWeapon(0,out aimed,out aimedCenter,out aimedScore)+" aimedId="+aimed);
            Need(h.ReloadClaimsHand(0)&&!h.WorldPickupHandEligible(0),"Actual fresh handle proximity did not reserve support hand before world pickup");
            loop.PrepareObjectiveGrips(new HandSample{Tracked=true,Grip=.8f},new HandSample{Tracked=true,Grip=.8f},true,true,true);
            Note(g,"AFTER actual Root objective preparation: selectedKind="+loop.SelectedGripObjective.Kind+" selectedHand="+loop.SelectedGripObjective.Hand+" selectedId="+loop.SelectedGripObjective.Id+" reloadClaimsLeft="+h.ReloadClaimsHand(0));
            Need(loop.SelectedGripObjective.Kind==Ashfall.Integration.Playable.Input.R23GripObjectiveKind.None||loop.SelectedGripObjective.Hand!=0,"Root provider still offered a world objective in the actual reload hand");
            h.TickInput(.02f,WeaponFrame(left:.8f));reloadState("AFTER actual handle grip");Need(h.ActiveWeaponActionId=="m1014"&&h.ActiveWeaponId=="m1014"&&h.ReloadHandOccupied,"Fresh handle grip stole a world copy instead of acquiring the actual M1014 handle");
            Vector3 handleStart=loop.Rig.Left.position,pullAxis=R23TrackedGripPose.Forward(loop.Rig.Right);loop.Rig.Left.position=handleStart-pullAxis*.09f;reloadState("BEFORE actual BACK .09 stroke");h.TickInput(.02f,WeaponFrame(left:.8f));reloadState("AFTER actual BACK .09 stroke");
            // Continue the same tracked grip to the authored .10m full travel;
            // the native .085m acceptance threshold and all ammo rules stay intact.
            loop.Rig.Left.position=handleStart-pullAxis*.10f;reloadState("BEFORE actual BACK .10 full stroke");h.TickInput(.02f,WeaponFrame(left:.8f));reloadState("AFTER actual BACK .10 full stroke");
            Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==6&&h.ReadAmmoReserveFamily("shells")==-1&&h.ReadStoredAmmoReserveFamily("shells")==stored,"Actual unlimited UP/BACK reload changed stored finite source reserve or failed refill");
            h.HolsterCurrent();loop.Rig.Right.position=loop.Rig.transform.position+new Vector3(.3f,1.2f,.2f);loop.Rig.Right.rotation=Quaternion.Inverse(R23TrackedGripPose.LocalRotation);Physics.SyncTransforms();int panels=loop.Activities.PanelCount,balance=loop.Activities.Balance;
            Note(g,"Actual construction tracked pose corrected bore="+R23TrackedGripPose.Forward(loop.Rig.Right)+" hand="+loop.Rig.Right.position+" root="+loop.Rig.transform.position);
            Build(false);Build(true);Build(false);Note(g,"AFTER actual construction panels="+loop.Activities.PanelCount+" balance="+loop.Activities.Balance+" status="+loop.Activities.BuildStatus);
            Need(loop.Activities.PanelCount>panels&&loop.Activities.Balance==balance,"Source custom deathmatch real construction did not place without finite debit");
            AdvanceTo(loop.Gameplay.LocalMatchHealth.ProtectionUntil+.05);float vitality=h.Health+h.Shield;h.ApplyPlayerDamage(25);Need(h.Health+h.Shield==vitality,"Source custom deathmatch DAMAGE0 mutated actual Health after protection");
            Note(g,"PASS actual source kit, accepted native M1014 discharge and physical UP/BACK unlimited reload, stored reserve unchanged, actual native supported construction free, damage0 after protection.");
        }
        IEnumerator Ffa(Group g)
        {
            yield return Begin(g,"free_for_all");foreach(var pair in new[]{new KeyValuePair<string,object>("protection",10f),new KeyValuePair<string,object>("respawn_delay",1f),new KeyValuePair<string,object>("time_limit",60)})Need(loop.UI.SetMatchRule(pair.Key,pair.Value),"Actual supported rule unavailable: "+pair.Key);
            Need(!loop.UI.IsMatchRuleAvailable("zone_enabled"),"FFA still exposes the zone setting");
            yield return Start(g);Need(loop.LocalMatchTeam==-1&&loop.ActualMatchRules.Teams==0&&!loop.TeamLaunch.Eligible&&loop.MatchZoneOwner.State==null,"FFA created a zone, team or launch deck");
            AdvanceTo(loop.Gameplay.LocalMatchHealth.ProtectionUntil+.05);
            Need(loop.Gameplay.ApplyDirectPlayerDamage(1000),"Actual FFA lethal direct Health callback refused");loop.TickMatch(.01f,true);Pump();State(g,"AFTER actual solo FFA elimination");
            // 0.2.1: FFA is the "respawn" mode (R24PlayableMatchRules.ForPreset). Since v0.1.0 a solo death ends the round only in
            // revive mode (R23PlayableLoop.Match soloEliminated); in FFA the player respawns after respawn_delay and the clock or
            // score ends the round. The old "results on the last death" expectation came from the revive group.
            Need(loop.Gameplay.LocalMatchHealth.Life==LifeState.Dead&&loop.MatchActive&&!loop.MatchLocalInputAllowed&&loop.UI.LocalMatchLifeCaption!="ROUND COMPLETE"&&loop.UI.LocalMatchLifeCaption.Contains("RESPAWN"),"Solo FFA death did not enter the respawn countdown (respawn rules, round continues)");
            double died=loop.MatchClock;AdvanceTo(died+1.05);Pump();State(g,"AFTER actual solo FFA respawn delay");
            Need(loop.MatchActive&&loop.Gameplay.LocalMatchHealth.Life==LifeState.Alive&&loop.Gameplay.Health==100&&loop.MatchLocalInputAllowed&&loop.UI.Page==R23UiPage.Playing&&loop.UI.LocalMatchLifeCaption!="ROUND COMPLETE","Solo FFA did not respawn with full Health and input after the 1 s respawn delay");
            Need(loop.Gameplay.LocalMatchHealth.ProtectionUntil>loop.MatchClock&&!loop.Gameplay.ApplyDirectPlayerDamage(5)&&loop.Gameplay.Health==100,"Solo FFA respawn protection failed to reject direct damage");
            loop.RestartMatch();Pump();
            Need(loop.MatchActive&&loop.Gameplay.LocalMatchHealth.Life==LifeState.Alive&&loop.Gameplay.Health==100&&loop.Gameplay.Shield==100&&loop.MatchLocalInputAllowed&&loop.UI.Page==R23UiPage.Playing,"Solo restart did not restore life, inventory access and the playing HUD");
            Need(!loop.Gameplay.ApplyDirectPlayerDamage(5)&&loop.Gameplay.Health==100,"Restart protection failed to reject direct damage");
            AdvanceTo(60.01);State(g,"AFTER actual time cap");Need(!loop.MatchActive&&!loop.MatchLocalInputAllowed&&loop.UI.LocalMatchLifeCaption=="ROUND COMPLETE","Actual source clock did not end round and publish results");
            Note(g,"PASS zone-free solo FFA death, 1 s respawn with protection, restart with spawn protection, and 60-second results.");
        }
        // 0.2.1: "solo" Team Revive means no bots: with BOTMOVE bots on, a bot teammate can revive, so the knockdown correctly waits
        // (R23PlayableLoop.Match soloEliminated needs BotCount 0). The editor run had bots=1, so switch the runtime mode off for this
        // group through its own selector and put the saved mode back afterwards.
        IEnumerator Revive(Group g)
        {
            var bots=Ashfall.Integration.Playable.BotMove.R26BotRuntime.Active;string botMode=bots==null?null:bots.SelectedMode;
            try{if(bots!=null){for(int i=0;i<8&&bots.SelectedMode!="off";i++)bots.CycleMode();Need(bots.SelectedMode=="off","Bot runtime mode cannot be switched off");}Note(g,"bots mode "+(botMode??"none")+" -> off for solo revive");yield return ReviveSolo(g);}
            finally{if(bots!=null&&botMode!=null)for(int i=0;i<8&&bots.SelectedMode!=botMode;i++)bots.CycleMode();}
        }
        IEnumerator ReviveSolo(Group g)
        {
            // 0.2.1: Warp Speed retired the Pop-style launch decks and pods (R23PlayableLoop.TeamLaunch.cs SPEED Wave 3B,
            // SpeedLaunchPodsEnabled=false): revive teams start on the map's own spawns. The old deck/console/carrier checks tested
            // that retired hardware (first on Range, which no longer ships). This group now asserts the shipped rule on a map whose
            // data still says pods (forge:starwell), so a regression that brings decks back is caught, then keeps the solo results checks.
            const string podMap="forge:starwell";
            yield return Begin(g,"team_revive",podMap);Need(loop.UI.SetMatchRule("zone_enabled",false)&&loop.UI.SetMatchRule("protection",0f)&&loop.UI.SetMatchRule("downed_seconds",10f),"Actual source revive settings unavailable");yield return Start(g,podMap);
            Need(!R23PlayableLoop.SpeedLaunchPodsEnabled,"Launch pods were re-enabled: restore the deck/console/carrier checks (backup v021/matches/backup/R24LocalMatchSmoke.20261214_0720.bak)");
            Need(loop.ActualMatchRules.Mode=="revive"&&loop.ActualMatchRules.Teams>=2&&loop.LocalMatchTeam==0,"Actual two-team revive rules/assignment not active");
            Need(!loop.OnLaunchDeck&&!loop.TeamLaunch.Eligible&&!loop.TeamLaunch.Visible&&!loop.Rig.CarrierActive,"Speed revive match built a launch deck or carrier although pods are off");
            Physics.SyncTransforms();Need(FloorAt(loop.Rig.transform.position,loop.Map.transform,2)!=null,"Speed revive ground start lacks native map floor");
            Note(g,"Speed revive start on map floor, no deck/pod/carrier (pods retired), team "+loop.LocalMatchTeam+" of "+loop.ActualMatchRules.Teams);
            Need(loop.Gameplay.ApplyDirectPlayerDamage(1000),"Actual revive lethal direct Health callback refused");loop.TickMatch(.01f,true);Pump();State(g,"AFTER actual solo Team Revive elimination");
            Need(loop.Gameplay.LocalMatchHealth.Life==LifeState.Downed&&!loop.MatchActive&&!loop.MatchLocalInputAllowed&&loop.UI.LocalMatchLifeCaption=="ROUND COMPLETE","Solo Team Revive did not finish before bleedout");
            yield return null;R23SmokeControl.Capture(loop.Rig.Head,"local-match-actual-solo-results");
            Note(g,"PASS Speed ground start without pods, then immediate solo results on the last knockdown.");
            // 0.2.0 PLAN step 8: the local end poster carries PLAY AGAIN (tear tab) / CHANGE MAP / HOME, held in the UI pointer list,
            // a fuse line that says how to pause it, and a ray test that covers the poster but not the sky above it.
            var end=loop.GetComponent<Ashfall.Integration.Playable.UI.R26MatchEndCelebration>();yield return null;yield return null;
            Need(end!=null&&end.Visible&&end.Poster!=null,"0.2.0 step 8: end-of-match poster not shown after solo results");
            Need(end.Actions.Count==3&&end.Actions[0] is Ashfall.Integration.Playable.UI.Zine.ZineTearTab,"0.2.0 step 8: local poster lacks PLAY AGAIN / CHANGE MAP / HOME (count "+end.Actions.Count+")");
            foreach(var action in end.Actions){bool held=false;foreach(var c in loop.UI.ZineControls)if(c==action)held=true;Need(held,"0.2.0 step 8: poster button not in the UI pointer list: "+action.name);}
            Need(end.FuseLine.Contains("PAUSE"),"0.2.0 step 8: fuse line lacks the pause hint: "+end.FuseLine);
            var eye=loop.Rig.Head.transform.position;Need(end.PosterUnderRay(eye,end.Poster.position-eye)&&!end.PosterUnderRay(eye,Vector3.up),"0.2.0 step 8: poster ray test wrong");
            R23SmokeControl.Capture(loop.Rig.Head,"v020-matchend-actions");
            Note(g,"PASS 0.2.0 step 8: three poster buttons pointable, fuse '"+end.FuseLine+"', following="+end.Following);
        }
        IEnumerator Restore(Group g)
        {
            loop.ReturnToLobby();loop.UI.ClearMatchSelection();if(loop.Map.MapId!=saved.Map){loop.SelectMap(saved.Map,false);yield return Wait(delegate{return loop.Ready&&loop.Map.MapId==saved.Map;},60,"original actual map cleanup");loop.ReturnToLobby();}
            if(saved.SelectedMap!=null)Need(loop.UI.SetSelectedMap(saved.SelectedMap),"Original pending map selection cannot be restored");
            Need(!loop.MatchActive&&loop.ActualMatchRules==null&&loop.MatchZoneOwner==null&&!loop.Rig.CarrierActive&&!loop.TeamLaunch.Eligible&&loop.UI.LocalMatchLifeState==null,"Actual match/zone/carrier/life policy survived EndMatch");
            Note(g,"Actual local session ended, original map restored through real loader; round reset, no fake floor or colliders created; tracking/flags restored by outer finally.");
        }
        IEnumerator Wait(Func<bool> condition,float seconds,string why)
        {float end=Mathf.Min(deadline,Time.realtimeSinceStartup+seconds);while(!condition()&&loop.Failure==null&&Time.realtimeSinceStartup<end){Bound();yield return null;}Need(condition(),"Timed out: "+why+" / "+loop.Failure+" / "+loop.MatchStatus);}
        void Pump(float trigger=0,bool aimFlightConsole=false)
        {
            Bound();loop.Rig.SmokeXrMove(Vector2.zero,.02f);
            if(aimFlightConsole)
            {
                var ride=loop.TeamLaunch.Runtime.ReadRide("player");Need(ride!=null,"No actual ride for console intent");var frame=ride.Frame;
                // Root advances its actual host clock before sampling input. Simulate
                // the tracked hand at that frame's real console, not a stale dock.
                frame.Origin=ride.Position(loop.MatchClock+Mathf.Max(0,Time.unscaledDeltaTime));frame.Origin=R24LaunchMath.Add(frame.Origin,new Float3(0,-.12f,0));
                loop.Rig.Right.position=V(frame.Point(R24TeamLaunchRuntime.ControlLocalPoint))-V(frame.Forward)*.12f;loop.Rig.Right.rotation=Quaternion.LookRotation(V(frame.Forward));
            }
            loop.Rig.SmokeTrackedHands(new HandSample{Tracked=true,Position=F(loop.Rig.transform.InverseTransformPoint(loop.Rig.Left.position))},new HandSample{Tracked=true,Position=F(loop.Rig.transform.InverseTransformPoint(loop.Rig.Right.position)),Trigger=trigger});Physics.SyncTransforms();loop.SmokeUiUpdate();
        }
        static R23HandsInputFrame WeaponFrame(float left=0,float trigger=0,bool click=false){return new R23HandsInputFrame{LeftTracked=true,RightTracked=true,LeftGrip=left,RightGrip=.8f,RightTrigger=trigger,RightStickClick=click};}
        void Build(bool trigger){loop.Activities.TickConstruction(new InputFrame{Tick=++buildTick,Tracked=true,TriggerRight=trigger},true,true,false,false);}
        void AdvanceTo(double target){while(loop.MatchActive&&loop.MatchClock+1e-6<target){Bound();loop.TickMatch((float)Math.Min(.1,target-loop.MatchClock),true);}}
        void State(Group g,string stage){var h=loop.Gameplay.LocalMatchHealth;Note(g,stage+": active="+loop.MatchActive+" clock="+loop.MatchClock.ToString("F3")+" life="+(h==null?"null":h.Life.ToString())+" hp/shield="+loop.Gameplay.Health+"/"+loop.Gameplay.Shield+" protection="+(h==null?0:h.ProtectionUntil)+" root="+loop.Rig.transform.position+" deck="+loop.OnLaunchDeck+" carrier="+loop.Rig.CarrierActive+" page="+loop.UI.Page+" lifeCaption="+loop.UI.LocalMatchLifeCaption);}
        static Collider FloorAt(Vector3 foot,Transform owner,float distance){Physics.SyncTransforms();foreach(var hit in Physics.RaycastAll(foot+Vector3.up*.35f,Vector3.down,distance,1<<0,QueryTriggerInteraction.Ignore))if(hit.collider.transform.IsChildOf(owner)&&hit.normal.y>.7f)return hit.collider;return null;}
        bool MapClear(Vector3 a,Vector3 b){Vector3 delta=b-a;if(delta.sqrMagnitude<.000001f)return true;foreach(var hit in Physics.RaycastAll(a,delta.normalized,delta.magnitude,(1<<0)|(1<<19),QueryTriggerInteraction.Ignore))if(hit.collider.transform.IsChildOf(loop.Map.transform))return false;return true;}
        sealed class Saved
        {
            public readonly string Map,SelectedMap;readonly bool manual,external,enabled,pump,persist,blocked;readonly Vector3 root,origin,head,left,right;readonly Quaternion rootQ,headQ,leftQ,rightQ;
            public Saved(R23PlayableLoop l){var r=l.Rig;Map=l.Map.MapId;SelectedMap=l.UI.SelectedMapId;manual=l.ManualSmoke;external=l.ExternalProbePump;enabled=r.enabled;pump=l.Gameplay.ExternalInputPump;persist=l.Calibration.SuppressPersistence;blocked=r.GameplayBlocked;root=r.transform.position;rootQ=r.transform.rotation;origin=r.TrackingOrigin.localPosition;head=r.Head.transform.localPosition;headQ=r.Head.transform.localRotation;left=r.Left.localPosition;leftQ=r.Left.localRotation;right=r.Right.localPosition;rightQ=r.Right.localRotation;}
            public void RestoreFlagsAndPoses(R23PlayableLoop l){var r=l.Rig;r.transform.SetPositionAndRotation(root,rootQ);r.TrackingOrigin.localPosition=origin;r.Head.transform.SetLocalPositionAndRotation(head,headQ);r.Left.SetLocalPositionAndRotation(left,leftQ);r.Right.SetLocalPositionAndRotation(right,rightQ);r.ClearCarrierMotion();l.Gameplay.SetWeaponTuning(l.UI.Settings.MotionDamping,l.UI.Settings.OffhandInfluence);l.Calibration.SuppressPersistence=persist;l.Gameplay.ExternalInputPump=pump;r.GameplayBlocked=blocked;r.enabled=enabled;l.ExternalProbePump=external;l.ManualSmoke=manual;Physics.SyncTransforms();}
        }
    }
}
#endif
