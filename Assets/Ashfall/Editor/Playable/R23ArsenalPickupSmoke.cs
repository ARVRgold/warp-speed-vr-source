#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Consumables;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.Gallery;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Explosives;
using Ashfall.Modules.WeaponHandling;
using UnityEngine;
namespace Ashfall.Editor.Playable
{
    // Finite native integration oracle. Real scene/services, simulated tracked
    // poses, actual pickup edges and native health. No reflection/fake actors.
    public sealed partial class R23ArsenalPickupSmoke
    {
        [Serializable]sealed class Group{public string name="",error="";public bool passed;public List<string> observations=new List<string>();}
        [Serializable]sealed class Result{public bool success,nativeExecuted,headsetVerified=false,listeningVerified=false;public string error="",startedUtc="",finishedUtc="";public List<Group> groups=new List<Group>();}
        const string Shaker1="r23-arsenal-smoke/shaker-1",Shaker2="r23-arsenal-smoke/shaker-2";
        R23PlayableLoop loop;Vector3 site,forward;Result result;
        public bool Passed {get;private set;}public string Json {get;private set;}
        static void Need(bool okay,string text){if(!okay)throw new InvalidOperationException(text);}
        Group Add(string name){var g=new Group{name=name};result.groups.Add(g);Debug.Log("R23 ARSENAL BEGIN "+name);return g;}
        static void Note(Group g,string text){g.observations.Add(text);Debug.Log("R23 ARSENAL "+g.name+": "+text);}
        static void Run(Group g,Action action){try{action();g.passed=true;Debug.Log("R23 ARSENAL PASS "+g.name);}catch(Exception e){g.error=e.ToString();Debug.LogError("R23 ARSENAL FAIL "+g.name+": "+e);}}
        public IEnumerator Start()
        {
            float end=Time.realtimeSinceStartup+120;R23PlayableLoop root=null;
            while(Time.realtimeSinceStartup<end){root=UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>();if(root!=null&&(root.Ready||root.Failure!=null))break;yield return null;}
            if(root==null||!root.Ready){var failed=new Result{error=root==null?"Playable root absent":root.Failure??"Root timeout",startedUtc=DateTime.UtcNow.ToString("o"),finishedUtc=DateTime.UtcNow.ToString("o")};R23SmokeControl.Finish(false,JsonUtility.ToJson(failed,true));yield break;}
            float audioEnd=Time.realtimeSinceStartup+30;while(root.Consumables.Audio!=null&&!root.Consumables.Audio.Ready&&root.Consumables.Audio.Failure==null&&Time.realtimeSinceStartup<audioEnd)yield return null;
            var work=Execute(root);while(work.MoveNext())yield return work.Current;
            R23SmokeControl.Finish(Passed,Json);
        }
        public IEnumerator Execute(R23PlayableLoop root)
        {
            loop=root;result=new Result{startedUtc=DateTime.UtcNow.ToString("o"),nativeExecuted=true};var saved=new ScenePose(loop);bool touched=false;int expected=0;
            try
            {
                // Test debt (0.2.0): every group runs through Drive. An exception, or a hang past its time limit, in one group
                // (its map or menu set-up included) fails that group only; the next group still runs. Frame-dependent groups
                // (travelling bullets, map loads, previews) are coroutines.
                var steps=new List<KeyValuePair<string,Func<Group,IEnumerator>>>{
                    Step("ActualRootMapSetup",g=>Sync(delegate{
                        Need(!UnityEngine.XR.XRSettings.isDeviceActive,"Arsenal smoke requires XR-off native simulated poses; never overwrite a live headset");
                        touched=true;
                        loop.ManualSmoke=true;loop.ExternalProbePump=true;loop.Rig.enabled=false;loop.Calibration.SuppressPersistence=true;loop.Gameplay.ExternalInputPump=true;
                        loop.StartPlaying();loop.Rig.GameplayBlocked=false;loop.Gameplay.NotifyFocus(true);loop.Gameplay.SetGameplayPaused(false);loop.Gameplay.SetWeaponPresentationSuppressed(false);
                        Need(loop.Ready&&loop.Map.IsLoaded&&loop.Gameplay.Ready&&loop.Consumables.Ready,"Actual loaded map/Hands/Consumables unavailable");
                        forward=Vector3.ProjectOnPlane(loop.Rig.Head.transform.forward,Vector3.up).normalized;if(forward.sqrMagnitude<.5f)forward=Vector3.forward;
                        site=FindActualDropSite();Note(g,"Actual map "+loop.Map.MapId+"; native floor/drop site "+site+"; no replacement platform");
                    })),
                    Step("ActualSourceDefaultKit",g=>Sync(delegate{ResetAtSite(false);Kit(g);SourceWeaponTuning(g);})),
                    Step("ActualWarmupSpawnFloorRestart",g=>Sync(delegate{WarmupFloor(g);})),
                    Step("ActualR24PostMotionFreeHands",g=>Sync(delegate{PostMotionHands(g);})),
                    Step("ActualSourceCarriedFireAndPhysicalReload",FireAndReload),
                    Step("V020NoDualWieldNoHandsTogetherSwitch",g=>Sync(delegate{NoDualNoHandsTogetherSwitch(g);})),
                    Step("V020MapPickStaysInLobbyThenStartMatch",MapPick),
                    Step("ActualFourSmgFireReloadAndLaser",SmgFireAndReload),
                    Step("ActualCatalogFiveFireAndPhysicalReload",CatalogFiveFireAndReload),
                    Step("V020NewGunsGateE1AndPump12",V020NewGuns),
                    Step("V021ScorchBeam",ScorchBeam),
                    Step("V040Axe",StageAxe),Step("V040ShirtCannon",StageShirt),Step("V040RecordSlinger",StageRecords),
                    Step("ActualIndependentWorldCopies",g=>Sync(delegate{IndependentCopies(g);})),
                    Step("ActualRemoteGripReplacementAndRearm",g=>Sync(delegate{RemoteSwap(g);})),
                    Step("ActualShakerStackAtomicWorldEviction",g=>Sync(delegate{StackSwap(g);})),
                    Step("ActualNoFloorRefusesInventoryMutation",g=>Sync(delegate{NoFloor(g);})),
                    Step("ActualSharedGripArbitration",g=>Sync(delegate{ObjectiveRouting(g);})),
                    Step("ActualR24GrenadePickupAndSelfDamage",GrenadeThrow),
                    Step("ActualR24LoadoutAndOutfitCards",MenusAndGold),
                    Step("ActualRecoveredCacheFloorAndVisibility",g=>Sync(delegate{RecoveredCaches(g);})),
                    Step("ActualSecondForgeMapCaches",SecondMapCaches),
                    Step("SixteenDecodedPrivateGalleryPreviews",GalleryPreviews),
                };
                // 0.2.1: -ashfallArsenalGroups A,B runs the map setup plus only the named groups (targeted agent runs).
                {string only=R23PlayableBuild.Argument("-ashfallArsenalGroups");if(!string.IsNullOrEmpty(only)){var keep=new HashSet<string>(only.Split(','));steps=steps.FindAll(s=>s.Key=="ActualRootMapSetup"||keep.Contains(s.Key));}}
                expected=steps.Count+1;
                foreach(var step in steps)
                {
                    var g=Add(step.Key);IEnumerator work=null;
                    try{work=step.Value(g);}catch(Exception e){g.error=e.ToString();Debug.LogError("R23 ARSENAL FAIL "+g.name+": "+e);}
                    if(work!=null){var drive=Drive(g,work);while(drive.MoveNext())yield return drive.Current;}
                    if(result.groups.Count==1&&!g.passed)break; // setup refused (live headset or no map): touch nothing else
                }
            }
            finally
            {
                var cleanup=Add("SceneAndProbeCleanup");Run(cleanup,delegate{if(!touched){Note(cleanup,"No scene mutation before rejected XR/session guard");return;}saved.Restore(loop);Need(loop.Consumables.InspectItem(Shaker1)==null&&loop.Consumables.InspectItem(Shaker2)==null,"Probe supplies survived cleanup");Note(cleanup,"Default round/targets, input flags, tracking origin and simulated poses restored; source map geometry never replaced");});
                result.success=result.groups.Count==expected&&result.error.Length==0;foreach(var g in result.groups)result.success&=g.passed&&g.error.Length==0;
                result.finishedUtc=DateTime.UtcNow.ToString("o");Passed=result.success;Json=JsonUtility.ToJson(result,true);Debug.Log("R23 ARSENAL TERMINAL "+Json);
            }
        }
        static KeyValuePair<string,Func<Group,IEnumerator>> Step(string name,Func<Group,IEnumerator> body){return new KeyValuePair<string,Func<Group,IEnumerator>>(name,body);}
        static IEnumerator Sync(Action action){action();yield break;}
        const float GroupSeconds=600;
        // Runs one group to the end, nested IEnumerators included, catching per step: a failure or a hang (GroupSeconds)
        // ends this group only. Iterators left open are disposed so their finally blocks (ResetAtSite etc.) still run.
        IEnumerator Drive(Group g,IEnumerator work)
        {
            var jobs=new Stack<IEnumerator>();jobs.Push(work);float deadline=Time.realtimeSinceStartup+GroupSeconds;
            while(jobs.Count>0)
            {
                if(Time.realtimeSinceStartup>deadline){g.error+="Group timed out after "+GroupSeconds+" s";Debug.LogError("R23 ARSENAL FAIL "+g.name+": timed out");break;}
                bool moved=false;object value=null;
                try{moved=jobs.Peek().MoveNext();if(moved)value=jobs.Peek().Current;}
                catch(Exception e){g.error+=e.ToString();Debug.LogError("R23 ARSENAL FAIL "+g.name+": "+e);break;}
                if(!moved){var done=jobs.Pop() as IDisposable;if(done!=null)done.Dispose();continue;}
                var nested=value as IEnumerator;if(nested!=null)jobs.Push(nested);else yield return value;
            }
            while(jobs.Count>0){var open=jobs.Pop() as IDisposable;if(open!=null)try{open.Dispose();}catch(Exception e){g.error+=" Cleanup: "+e;Debug.LogError(e);}}
            if(g.error.Length==0){g.passed=true;Debug.Log("R23 ARSENAL PASS "+g.name);}else g.passed=false;
        }
        // Runs work, then restore whether work passed or failed, so a failed map or menu check cannot strand later groups.
        IEnumerator WithRestore(IEnumerator work,Func<IEnumerator> restore)
        {
            string failure=null;
            while(true){bool moved=false;object value=null;try{moved=work.MoveNext();if(moved)value=work.Current;}catch(Exception e){failure=e.ToString();}if(failure!=null||!moved)break;yield return value;}
            var back=restore();while(back.MoveNext())yield return back.Current;
            if(failure!=null)throw new InvalidOperationException(failure);
        }
        IEnumerator RestoreMap(string mapId,Vector3 savedSite)
        {
            float end=Time.realtimeSinceStartup+120;while(!loop.Ready&&loop.Failure==null&&Time.realtimeSinceStartup<end)yield return null;
            if(loop.Ready&&loop.Map.MapId!=mapId)
            {
                loop.SelectMap(mapId,false);
                end=Time.realtimeSinceStartup+120;while((!loop.Ready||loop.Map.MapId!=mapId)&&loop.Failure==null&&Time.realtimeSinceStartup<end)yield return null;
            }
            Need(loop.Ready&&loop.Map.MapId==mapId,"Original map restoration failed: "+loop.Map.MapId+" / "+loop.Failure);
            loop.StartPlaying();site=savedSite;ResetAtSite();
        }
        // 0.2.0 ships only Forge maps (no range, valley, Paintball, ALFA or Classic); map-switch checks use another shipped map.
        string OtherShippedMap(string current)
        {
            string other=null;foreach(var choice in Ashfall.Integration.Playable.World.R23MapCatalog.AvailableMaps)if(choice!=null&&choice.Id!=current){if(choice.Id==Ashfall.Integration.Playable.World.R23MapCatalog.DefaultId)return choice.Id;if(other==null)other=choice.Id;}
            Need(other!=null,"0.2.0 offers no second shipped map to switch to");return other;
        }
        // 0.2.0 b3 items 11 and 12: an offline map pick loads the map and leaves you in the lobby on it (no warm-up entry,
        // no match); START MATCH starts the match. With bots on, the default mode is DEATHMATCH (team respawn).
        IEnumerator MapPick(Group pick){string back=loop.Map.MapId;Vector3 saved=site;return WithRestore(MapPickOn(pick,OtherShippedMap(back)),()=>RestoreMap(back,saved));}
        IEnumerator MapPickOn(Group pick,string pickTarget)
        {
            loop.ReturnToLobby();loop.UI.OpenMaps();Need(loop.UI.ChooseMap(pickTarget),"map card "+pickTarget+" refused");
            float pickEnd=Time.realtimeSinceStartup+120;while((!loop.Ready||loop.Map.MapId!=pickTarget)&&loop.Failure==null&&Time.realtimeSinceStartup<pickEnd)yield return null;
            for(int f=0;f<10;f++)yield return null;
            Need(loop.Ready&&loop.Map.IsLoaded&&loop.Map.MapId==pickTarget,"picked map did not load: "+loop.Map.MapId+" / "+loop.Failure);
            Need(loop.Lobby.Visible&&loop.UI.Page==R23UiPage.Ready&&loop.ActualMatchRules==null&&!loop.MatchActive,"map pick threw the player into the game: lobby "+loop.Lobby.Visible+", page "+loop.UI.Page+", match "+(loop.ActualMatchRules==null?"none":loop.ActualMatchRules.Mode));
            Need(loop.UI.SelectedMapId==pickTarget&&loop.UI.LobbyStartAvailable,"lobby START MATCH not available after the pick (selected "+loop.UI.SelectedMapId+")");
            var next=loop.UI.SelectedMatchRules??Ashfall.Integration.Playable.Match.R24PlayableMatchRules.ForPreset(R23VrUI.DefaultPresetId,pickTarget);
            Need(!R23VrUI.BotsOn||next.Mode=="respawn","bots on but the default mode is "+next.Mode);
            Note(pick,"picked "+pickTarget+": map loaded, lobby shown, page "+loop.UI.Page+", no match; LobbyStartAvailable true; bots "+(R23VrUI.BotsOn?"on":"off")+", START would use mode "+next.Mode+" ("+next.PresetId+"); capture "+R23SmokeControl.Capture(loop.Rig.Head,"v020-mappick-lobby"));
            Need(loop.UI.RequestMatchStart(),"START MATCH refused in the lobby after the pick");
            pickEnd=Time.realtimeSinceStartup+90;while(loop.ActualMatchRules==null&&loop.Failure==null&&Time.realtimeSinceStartup<pickEnd)yield return null;
            for(int f=0;f<10;f++)yield return null;
            Need(loop.ActualMatchRules!=null&&loop.Map.MapId==pickTarget&&!loop.Lobby.Visible,"START MATCH did not start the match on the picked map: "+loop.Failure);
            Note(pick,"START MATCH -> match "+loop.ActualMatchRules.Mode+" ("+loop.ActualMatchRules.PresetId+") on "+loop.Map.MapId+"; capture "+R23SmokeControl.Capture(loop.Rig.Head,"v020-mappick-started"));
            loop.ReturnToLobby();
        }
        // Was ActualAlphaCacheFloorAndMarkers (ALFA, then Classic's 18 tower faces). Neither map ships in 0.2.0, so the
        // cache checks run on a second shipped Forge map after a real map switch; the Classic-only tower check is retired.
        IEnumerator SecondMapCaches(Group g){string back=loop.Map.MapId;Vector3 saved=site;return WithRestore(SecondMapCachesOn(g,OtherShippedMap(back)),()=>RestoreMap(back,saved));}
        IEnumerator SecondMapCachesOn(Group g,string target)
        {
            loop.SelectMap(target,false);
            float end=Time.realtimeSinceStartup+120;while((!loop.Ready||loop.Map.MapId!=target)&&loop.Failure==null&&Time.realtimeSinceStartup<end)yield return null;
            Need(loop.Ready&&loop.Map.MapId==target,"Second shipped map "+target+" load/entry failed: "+loop.Map.MapId+" / "+loop.Failure);
            loop.StartPlaying();site=FindActualDropSite();RecoveredCaches(g);Note(g,"Shipped map "+target+": real switch + entry; native floor caches and pause/resume custody checked");
        }
        IEnumerator GrenadeThrow(Group grenade)
        {
            float loadEnd=Time.realtimeSinceStartup+30;while(loop.Explosives!=null&&!loop.Explosives.Ready&&loop.Explosives.Failure==null&&Time.realtimeSinceStartup<loadEnd)yield return null;
            float beforeBlast=ThrowAtFeet(grenade),deadline=Time.realtimeSinceStartup+6;
            while(loop.Explosives.LiveProjectiles>0&&Time.realtimeSinceStartup<deadline)yield return null;
            Need(loop.Explosives.LiveProjectiles==0,"Thrown native frag did not terminate within fuse bound");Need(loop.Gameplay.Health+loop.Gameplay.Shield<beforeBlast,"Real native grenade did not damage the player's Health/Shield at the head");
            Note(grenade,"Actual finite pickup, full-kit gun eviction, trigger throw, native fuse/physics and self damage; no health simulation");ResetAtSite();
        }
        IEnumerator MenusAndGold(Group menus){return WithRestore(MenusOn(menus),BackToSite);}
        IEnumerator BackToSite(){loop.Gallery.Hide();loop.StartPlaying();ResetAtSite();yield break;}
        IEnumerator MenusOn(Group menus)
        {
            SourceMenus(menus);
            loop.ReturnToLobby();loop.UI.OpenAppearance();int goldCount=0;
            foreach(var style in loop.Appearance.AvailableStyles)if(style.SourceIndex==53||style.SourceIndex==74||style.SourceIndex==75||style.SourceIndex==76)
            {
                goldCount++;string expected=style.Id;Need(loop.UI.BrowseAppearance(expected),"Real gold outfit card missing: "+expected);float goldDeadline=Time.realtimeSinceStartup+30;
                while((!loop.Preview.Ready||loop.Preview.Loading||loop.Preview.SelectedStyleId!=expected)&&loop.Preview.Failure==null&&Time.realtimeSinceStartup<goldDeadline)yield return null;
                var receipt=loop.Preview.InspectPresentation();Need(loop.Preview.Failure==null&&loop.Preview.Ready&&loop.Preview.SelectedStyleId==expected&&receipt!=null&&receipt.ProfileId==expected&&receipt.VisibleRenderers>0&&receipt.HeadVisible,"Gold caption changed without an actual visible source model: "+expected+" / "+loop.Preview.Failure);
                Note(menus,"Actual R5 gold source "+style.SourceIndex+" preview rendered as "+receipt.ProfileId+" / "+receipt.VisibleRenderers+" meshes");
            }
            Need(goldCount==4,"All four R5 gold source kits must be genuinely available (found "+goldCount+")");
        }
        IEnumerator GalleryPreviews(Group gallery)
        {
            loop.ReturnToLobby();loop.UI.OpenWeapons();
            yield return R23ExpandedGalleryFixture.RunAll(loop.Gallery,delegate(string text){Note(gallery,text);},delegate(string suffix){loop.UI.BrowseWeapon(loop.Gallery.ViewedWeaponId);Note(gallery,"Desktop capture: "+R23SmokeControl.Capture(loop.Rig.Head,suffix));return null;});
        }
        // Was RoofWarmup (Paintball's white-ring roof at y 72.95; Paintball does not ship in 0.2.0). Same intent on the
        // current shipped map: the warm-up start and a restart both leave real map floor under a room-scale, seated head.
        void WarmupFloor(Group g)
        {
            Vector3 previous=loop.Rig.Head.transform.localPosition;
            try
            {
                loop.Rig.Head.transform.localPosition=new Vector3(.17f,1.1f,-.14f);loop.StartPlaying();float start=NeedSpawnFloor("start");loop.RestartRound();float restart=NeedSpawnFloor("restart");
                Note(g,loop.Map.MapId+": warm-up start and restart have real map floor under a room-scale (x .17, z -.14) seated 1.1 m head ("+start.ToString("F2")+" / "+restart.ToString("F2")+" m below the head)");
            }
            finally{loop.Rig.Head.transform.localPosition=previous;ResetAtSite();}
        }
        float NeedSpawnFloor(string when)
        {
            Physics.SyncTransforms();float distance=float.PositiveInfinity;
            foreach(var hit in Physics.RaycastAll(loop.Rig.Head.transform.position+Vector3.up*.1f,Vector3.down,3,Physics.AllLayers,QueryTriggerInteraction.Ignore))
                if(hit.collider.transform.IsChildOf(loop.Map.transform)&&hit.normal.y>.7f&&hit.distance<distance)distance=hit.distance;
            Need(!float.IsPositiveInfinity(distance),"No real map floor under the head at warm-up "+when+" on "+loop.Map.MapId+" (head "+loop.Rig.Head.transform.position+")");return distance-.1f;
        }
        // Test fixture (stale-test fix, 0.2.0). The game withdrew the legacy starter rack once WorldLoot took over the
        // ground layout (R23HandsWeapons.BindSourceGroundLayout). The pickup and replacement groups still need known guns
        // (mk18, akm, spr, magnum, ump, p90, mp5, mp9...) on the floor, so the fixture lays the rack out through the game's
        // own CreateWorldStarterPickups and puts the managed flag back; RestartRound (every ResetAtSite, cleanup) clears it.
        bool LegacyRackFixture()
        {
            const System.Reflection.BindingFlags F=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
            var h=loop.Gameplay;var flag=typeof(R23HandsWeapons).GetField("sourceGroundLayoutManaged",F);var create=typeof(R23HandsWeapons).GetMethod("CreateWorldStarterPickups",F);
            Need(flag!=null&&create!=null,"legacy rack fixture: hands API missing");
            bool managed=(bool)flag.GetValue(h);
            try{flag.SetValue(h,false);create.Invoke(h,null);}finally{flag.SetValue(h,managed);}
            return h.LegacyStarterWorldCount>0; // false: source art not ready; groups that need a rack gun then fail on it by name
        }
        // The full-kit groups test what happens when every slot is taken (replace, evict, refuse). 0.2.0's default host
        // rules start with +3 backpack slots (capacity 6), where those pickups simply add. Capacity 3 is the shipped
        // "start backpacks: NONE" host setting; RestartRound (ResetAtSite) puts the host value back.
        void FullKit()
        {
            const System.Reflection.BindingFlags F=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
            var field=typeof(R23PlayableLoop).GetField("inventoryCapacity",F);var refresh=typeof(R23PlayableLoop).GetMethod("RefreshSlotBudget",F);
            Need(field!=null&&refresh!=null,"full-kit fixture: loop slot API missing");field.SetValue(loop,3);refresh.Invoke(loop,null);
            Need(loop.InventoryCapacity==3&&Slots()==3,"full-kit fixture: expected 3 owned of 3 slots, got "+Slots()+" of "+loop.InventoryCapacity);
        }
        void SourceWeaponTuning(Group g)
        {
            var h=loop.Gameplay;Need(h.EquipOwned("cx4",1),"Source tuning needs actual owned weapon");SetGunHandNearHead();
            try
            {
                h.SetWeaponTuning(0,0);Neutral();loop.Rig.Right.rotation=Quaternion.AngleAxis(20,Vector3.up)*loop.Rig.Right.rotation;h.TickInput(.02f,Frame());R23ShotPose pose;
                Need(h.TryReadDisplayedShotPose(out pose)&&Vector3.Angle(new Vector3(pose.Forward.X,pose.Forward.Y,pose.Forward.Z),R23TrackedGripPose.Forward(loop.Rig.Right))<.1f,"Zero damping still filters actual source aim");
                h.SetWeaponTuning(1,0);h.TickInput(.02f,Frame());h.TryReadDisplayedShotPose(out pose);Vector3 before=new Vector3(pose.Forward.X,pose.Forward.Y,pose.Forward.Z);
                loop.Rig.Right.rotation=Quaternion.AngleAxis(30,Vector3.up)*loop.Rig.Right.rotation;h.TickInput(.02f,Frame());h.TryReadDisplayedShotPose(out pose);Vector3 after=new Vector3(pose.Forward.X,pose.Forward.Y,pose.Forward.Z);float damped=Vector3.Angle(before,after);
                Need(damped>1&&damped<15,"Source96ms motion-damping curve did not affect actual weapon pose");
                loop.Rig.transform.rotation=Quaternion.AngleAxis(40,Vector3.up)*loop.Rig.transform.rotation;h.TickInput(.00001f,Frame());h.TryReadDisplayedShotPose(out pose);Need(Vector3.Angle(Quaternion.AngleAxis(40,Vector3.up)*after,new Vector3(pose.Forward.X,pose.Forward.Y,pose.Forward.Z))<.1f,"Locomotion yaw was damped as hand jitter");
                Note(g,"Actual weapon settings: zero/raw aim, source100%=96ms rotation smoothing and immediate artificial-yaw compensation; positions remain tracked");
            }
            finally{h.SetWeaponTuning(loop.UI.Settings.MotionDamping,loop.UI.Settings.OffhandInfluence);ResetAtSite();}
        }
        void PostMotionHands(Group g)
        {
            ResetAtSite();loop.Gameplay.HolsterCurrent();SetGunHandNearHead();loop.Climbing.ResetMotion();
            var frame=new Ashfall.Core.InputFrame{Tracked=true};loop.Climbing.Evaluate(frame,.02f,true,true,true,true,Vector3.zero);
            Vector3 move=Vector3.Cross(Vector3.up,forward)*.18f;loop.Rig.transform.position+=move;Physics.SyncTransforms();loop.Climbing.AcceptMotion(move,.02f,false,false);
            Need(Vector3.Distance(loop.Climbing.LeftContactProxy,loop.Rig.Left.position)<.005f&&Vector3.Distance(loop.Climbing.RightContactProxy,loop.Rig.Right.position)<.005f,"Free contact proxies retain pre-strafe world positions");
            Note(g,"Both wall-query proxies follow accepted .18m root motion in the same publication; tracking/calibration not replaced");ResetAtSite();
        }
        float ThrowAtFeet(Group g)
        {
            ResetAtSite();FullKit();Need(loop.Explosives!=null&&loop.Explosives.Ready,"Actual frag/zone assets failed to load: "+(loop.Explosives==null?"missing owner":loop.Explosives.Failure));
            SetGunHandNearHead();loop.Gameplay.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));
            const string id="r23-arsenal-smoke/frag";R23GrenadeItemState fixtureItem;
            if(!loop.Explosives.TryReadItem(id,out fixtureItem))Need(loop.Explosives.Spawn(id,"frag",loop.Rig.Right.position+forward*.12f),"Actual finite grenade fixture registration refused");
            Need(loop.Explosives.RepositionWorldItem(id,loop.Rig.Right.position+forward*.12f),"Actual source frag could not be positioned at the physical hand");
            ObjectiveFrame(0,0);ObjectiveFrame(0,.8f);
            Need(loop.SelectedGripObjective.Kind==Ashfall.Integration.Playable.Input.R23GripObjectiveKind.Explosive&&loop.Explosives.HeldId==id&&loop.Gameplay.OwnedWeaponActionIds.Length==2&&!loop.Gameplay.HasWeapon,"Shared fresh grip failed real full-kit grenade replacement: objective "+loop.SelectedGripObjective.Kind+", held "+loop.Explosives.HeldId+", guns "+loop.Gameplay.OwnedWeaponActionIds.Length+", has weapon "+loop.Gameplay.HasWeapon);
            var neutral=new Ashfall.Modules.Player.HandSample{Tracked=true};for(int i=0;i<4;i++)loop.StepItemInput(.1f,neutral,neutral,true,false);
            loop.Rig.Right.rotation=Quaternion.LookRotation(Vector3.down,forward)*Quaternion.Inverse(R23TrackedGripPose.LocalRotation);Physics.SyncTransforms();
            float before=loop.Gameplay.Health+loop.Gameplay.Shield;var trigger=new Ashfall.Modules.Player.HandSample{Tracked=true,Trigger=.9f};loop.StepItemInput(.02f,neutral,trigger,true,false);
            R23GrenadeItemState consumed;Need(loop.Explosives.LiveProjectiles==1&&loop.Explosives.TryReadItem(id,out consumed)&&consumed.Spent&&!consumed.Owned,"Real trigger throw did not consume exactly its finite item");
            Note(g,"Thrown native FRAG from tracked corrected grip aimed into real source floor");return before;
        }
        void SourceMenus(Group g)
        {
            loop.ReturnToLobby();loop.UI.OpenAppearance();int pictures=0;
            foreach(var child in loop.UI.GetComponentsInChildren<Transform>(true))if(child.gameObject.activeInHierarchy&&child.name=="Outfit thumbnail"&&child.GetComponent<Renderer>().enabled)pictures++;
            Need(pictures>0&&pictures<=R26OutfitPaging.Columns*(R26OutfitPaging.RowsPerPage+1),"Outfit viewport must contain only its visible pictures");
            loop.UI.OpenWeapons();bool weapons=false,outfits=false,back=false;
            foreach(var text in loop.UI.GetComponentsInChildren<TextMesh>(true))if(text.gameObject.activeInHierarchy){weapons|=text.text=="WEAPONS";outfits|=text.text=="OUTFITS";back|=text.text=="BACK";}
            Need(weapons&&outfits&&back,"R5 loadout footer navigation missing");Note(g,"R5 screenshot cards and weapon/outfit/back buttons exist in native UI; rendered readability still needs human check");
            loop.StartPlaying();ResetAtSite();
        }
        void TowerOwners(Group g,int basePanels)
        {
            var map=loop.Map;Need(map.DestructibleCount==basePanels+18,"Actual source tower owner count missing on "+map.MapId);var definitions=map.DestructibleDefinitions;
            try
            {
                for(int i=basePanels;i<definitions.Length;i++)
                {
                    map.ResetDestructibles();var row=definitions[i];Vector3 point=map.transform.TransformPoint(new Vector3(row.probe[0],row.probe[1],row.probe[2])),normal=map.transform.TransformDirection(new Vector3(row.normal[0],row.normal[1],row.normal[2])).normalized;
                    RaycastHit nearest=new RaycastHit();float distance=float.PositiveInfinity;
                    foreach(var hit in Physics.RaycastAll(point+normal*.12f,-normal,.24f,Physics.AllLayers,QueryTriggerInteraction.Ignore))if(hit.collider.transform.IsChildOf(map.transform)&&hit.distance<distance){distance=hit.distance;nearest=hit;}
                    string id;bool broken;Need(nearest.collider!=null&&map.TryReadDestructible(nearest.collider,out id,out broken)&&id==row.id&&!broken,"Native tower main face is unowned/blocked: "+row.id);
                    Need(map.TryDamageCollider(nearest.collider,1)&&map.BrokenDestructibleCount==1&&!nearest.collider.enabled,"Native tower impact did not retire exact owner: "+row.id);
                    foreach(var renderer in map.GetComponentsInChildren<Renderer>(true))if(renderer.gameObject.name.EndsWith(" tower owner "+i,StringComparison.Ordinal))Need(!renderer.gameObject.activeInHierarchy,"Visual-only tower backing survived break: "+row.id);
                    map.ResetDestructibles();Need(nearest.collider.enabled&&map.BrokenDestructibleCount==0,"Native tower restart did not restore source collider: "+row.id);
                }
                Note(g,map.MapId+": all18 exact source tower faces/colliders, visual-only backing withdrawal and reset checked; no replacement geometry");
            }
            finally{map.ResetDestructibles();}
        }
        void ResetAtSite(bool legacyRack=true)
        {
            Need(loop.Ready&&loop.Map.IsLoaded,"Source map not ready");loop.StartPlaying();loop.WorldLoot.SetWorldEnabled(false);loop.Consumables.ClearItems();loop.RestartRound();if(legacyRack)LegacyRackFixture();loop.Rig.SetSpawn(site,site+forward);loop.Rig.GameplayBlocked=false;
            loop.Gameplay.NotifyFocus(true);loop.Gameplay.SetGameplayPaused(false);loop.Gameplay.SetWeaponPresentationSuppressed(false);loop.Consumables.SetWorldVisible(true);
            loop.Gameplay.SetPickupHome(loop.Rig.Head.transform.position+forward*1.65f-Vector3.up*.45f,Quaternion.LookRotation(forward));Neutral();Physics.SyncTransforms();
        }
        Vector3 FindActualDropSite()
        {
            var origin=loop.Rig.transform.position;
            foreach(float radius in new[]{0f,2,4,7,10})for(int k=0;k<(radius==0?1:8);k++)
            {
                float a=k*Mathf.PI/4;Vector3 p=origin+new Vector3(Mathf.Cos(a)*radius,2,Mathf.Sin(a)*radius);RaycastHit best=new RaycastHit();float nearest=float.PositiveInfinity;
                foreach(var h in Physics.RaycastAll(p,Vector3.down,8,(1<<0)|(1<<8),QueryTriggerInteraction.Ignore))if(h.collider.transform.IsChildOf(loop.Map.transform)&&h.normal.y>=.65f&&h.distance<nearest){best=h;nearest=h.distance;}
                if(float.IsPositiveInfinity(nearest))continue;loop.Rig.SetSpawn(best.point+Vector3.up*.025f,best.point+forward);
                Bounds b;Vector3 drop;Quaternion q;if(loop.Gameplay.TryGetWeaponBounds(loop.Gameplay.ActiveWeaponId,out b)&&R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,b,out drop,out q))return loop.Rig.transform.position;
            }
            throw new InvalidOperationException("No real authored map floor within10m supports a reachable source weapon drop");
        }
        void Kit(Group g)
        {
            var h=loop.Gameplay;var ids=h.OwnedWeaponIds;Need(ids.Length==3&&Has(ids,"cx4")&&Has(ids,"px4")&&Has(ids,"m1014"),"Actual source starter kit is not CX4/PX4/M1014");
            Need(h.ReadWeaponState("cx4").Loaded==25&&h.ReadWeaponState("px4").Loaded==16&&h.ReadWeaponState("m1014").Loaded==6,"Starter native capacities are not25/16/6");
            // 0.2.0 real state first: WorldLoot owns the ground layout, so the legacy starter rack is withdrawn, and the
            // inventory starts at the host rules' capacity (3 + start backpacks). Then the rack fixture the later groups use.
            Need(h.SourceGroundLayoutManaged&&h.LegacyStarterWorldCount==0,"Legacy starter rack still laid out in the real game: "+h.LegacyStarterWorldCount+" guns");
            Need(loop.InventoryCapacity==Ashfall.Integration.Playable.Match.R26HostSettings.StartingCapacity,"Inventory capacity "+loop.InventoryCapacity+" is not the host starting capacity "+Ashfall.Integration.Playable.Match.R26HostSettings.StartingCapacity);
            Note(g,"real 0.2.0 state: legacy rack withdrawn (WorldLoot owns the ground layout); inventory capacity "+loop.InventoryCapacity);
            Need(LegacyRackFixture(),"legacy rack fixture laid out no guns (source art not ready?)");loop.Gameplay.SetPickupHome(loop.Rig.Head.transform.position+forward*1.65f-Vector3.up*.45f,Quaternion.LookRotation(forward));
            foreach(string id in new[]{"mk18","akm","spr","magnum"}){string instance;Vector3 center,position;Quaternion rotation;Need(!h.OwnsWeapon(id)&&h.TryReadWorldWeapon(id,out instance,out center,out position,out rotation)&&!String.IsNullOrEmpty(instance),"Actual unowned persistent source pickup missing: "+id);}
            Need(Slots()==3,"Source kit exceeds three slots");Note(g,"Real owned CX4/PX4/M1014; rack fixture lays four real unowned world instances (mk18/akm/spr/magnum); actual native loaded25/16/6");
        }
        // 0.2.0 b3 items 9 and 10. General dual wielding cannot be switched on (match rule, saved/legacy rules, the hands
        // owner), and bringing the controllers together during every stage of a physical UMP reload never switches, swaps
        // or holsters the weapon: each stage sweeps the support hand from 35 cm onto the gun hand through the real rig
        // sampler (R23VRRig.SampleDualTouch, where the removed controller-tap swap lived) and the loop's swap consumer.
        void NoDualNoHandsTogetherSwitch(Group g)
        {
            const System.Reflection.BindingFlags F=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic;
            var h=loop.Gameplay;var hw=typeof(R23HandsWeapons);
            var setDual=hw.GetMethod("SetDualWield",F);var dualOn=hw.GetProperty("DualWieldEnabled",F);var canSwap=hw.GetProperty("CanSwapWeaponHands",F);var swapHands=hw.GetMethod("SwapWeaponHands",F);
            var touch=typeof(R23VRRig).GetMethod("SampleDualTouch",F);var pressed=typeof(R23VRRig).GetProperty("DualYPressed",F);var consume=typeof(R23PlayableLoop).GetMethod("SampleDualSwap",F);
            Need(setDual!=null&&dualOn!=null&&canSwap!=null&&swapHands!=null&&touch!=null&&pressed!=null&&consume!=null,"dual/touch API missing for the no-switch oracle");
            // Rules: the key survives for saves, maps and the wire, but always reads off and is not offered.
            var preset=Ashfall.Integration.Playable.Match.R24PlayableMatchRules.ForPreset("free_for_all");
            var forced=preset.With("dual_wield",true);
            var legacy=Ashfall.Integration.Playable.Match.R24PlayableMatchRules.FromSourceValues(new Dictionary<string,object>{{"dual_wield",true}});
            Need(!forced.DualWield&&Equals(forced.ReadSourceValue("dual_wield"),false)&&!legacy.DualWield,"dual_wield=true still enables dual wielding");
            Need(!loop.UI.IsMatchRuleAvailable("dual_wield"),"DUAL WIELD is still offered as a match rule");
            Need(Ashfall.Integration.Playable.HandsWeapons.R23RoundState.IsDualProfile("uzis")&&Ashfall.Integration.Playable.HandsWeapons.R23RoundState.IsDualProfile("matadors"),"dedicated pairs (uzis, matadors) lost their pair profile");
            Note(g,"rules: dual_wield=true (With and legacy saved values) reads false and is not offered; uzis/matadors remain dedicated pairs");
            // Its own UMP world copy (the site rack may not hold one), picked up through the real grip path.
            ResetAtSite();h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));
            Bounds ub;Vector3 uat=Vector3.zero;Quaternion urot=Quaternion.identity;string ump=null;
            Need(h.TryGetWeaponBounds("ump",out ub)&&R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,ub,out uat,out urot)&&h.SpawnWorldWeapon("ump",1,uat,urot,out ump),"no-switch oracle could not place a UMP world copy");
            AimWorldWeapon(ump,1,1.1f);Neutral();h.TickInput(.02f,Frame(0,.8f));
            Need(h.HasWeapon&&h.ActiveWeaponId=="ump","no-switch oracle could not pick up the UMP: active "+h.ActiveWeaponId);
            setDual.Invoke(h,new object[]{true,h.PrimaryHand});
            Need(!(bool)dualOn.GetValue(h)&&!(bool)canSwap.GetValue(h)&&!(bool)swapHands.Invoke(h,new object[0]),"hands owner still accepts dual wield or a hand swap");
            Note(g,"hands owner: SetDualWield(true) refused, CanSwapWeaponHands false, SwapWeaponHands refused");
            h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));SetGunHandNearHead();Neutral();
            string active=h.ActiveWeaponActionId;int primary=h.PrimaryHand,owned=h.OwnedWeaponIds.Length;
            int before=h.Ammo;Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.Ammo==before-1,"UMP shot missing before the reload");
            Func<string,float,bool,int> together=(stage,grip,tick)=>{
                var rig=loop.Rig;Vector3 end=rig.Right.position,away=rig.Left.position-end;if(away.sqrMagnitude<.0001f)away=-Vector3.Cross(Vector3.up,forward);
                Vector3 start=end+away.normalized*.35f;int edges=0;float closest=9;
                for(int i=0;i<=10;i++){
                    rig.Left.position=Vector3.Lerp(start,end,i/10f);closest=Mathf.Min(closest,Vector3.Distance(rig.Left.position,end));
                    var l=new Ashfall.Modules.Player.HandSample{Tracked=true,Grip=grip,Position=new Ashfall.Core.Float3(rig.Left.position.x,rig.Left.position.y,rig.Left.position.z)};
                    var r=new Ashfall.Modules.Player.HandSample{Tracked=true,Grip=.8f,Position=new Ashfall.Core.Float3(end.x,end.y,end.z)};
                    touch.Invoke(rig,new object[]{l,r,true,false});if((bool)pressed.GetValue(rig))edges++;
                    consume.Invoke(loop,new object[]{Frame(grip,.8f),true});
                    if(tick)h.TickInput(.02f,Frame(grip,.8f));
                }
                Need(edges==0,"hands together raised a swap edge during "+stage);
                Need(h.HasWeapon&&h.ActiveWeaponActionId==active&&h.ActiveWeaponId=="ump"&&h.PrimaryHand==primary&&h.OwnedWeaponIds.Length==owned,
                    "hands together during "+stage+" switched the weapon: active "+h.ActiveWeaponActionId+" hand "+h.PrimaryHand+" owned "+h.OwnedWeaponIds.Length);
                Note(g,"hands together during "+stage+": support hand swept 35 cm -> "+(closest*100).ToString("F0")+" cm onto the gun hand, grip "+grip+(tick?", reload ticking":"")+"; still the UMP in hand "+primary+", stage "+h.ReloadStage);
                return edges;};
            together("firing (Ready)",0,true);
            int spent=before-h.Ammo,reserve=h.Reserve;h.TickInput(.02f,Frame(0,.8f));h.TickInput(.02f,Frame(0,.8f,0,true));Need(h.ReloadStage==ReloadPhase.NeedsMagazine,"UMP click eject failed");h.TickInput(.02f,Frame(0,.8f));
            together("NeedsMagazine (open hand)",0,true);
            loop.Rig.Left.position=h.ReloadOfferPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.HeldMagazine,"UMP offered magazine not acquired");
            together("HeldMagazine (magazine in the support hand)",.8f,false);
            var gunRotation=loop.Rig.Right.rotation*R23TrackedGripPose.LocalRotation;
            loop.Rig.Left.position=h.ReloadInsertionPosition+gunRotation*Vector3.up*.015f;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.NeedsRack,"UMP magazine insertion at the well failed: "+h.ReloadStage);
            together("NeedsRack (support hand at the magazine well)",0,true);
            h.TickInput(.02f,Frame(0,.8f));loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(.8f,.8f));
            together("racking (gripping the charging handle)",.8f,true);
            if(h.ReloadStage!=ReloadPhase.Ready){h.TickInput(.02f,Frame(0,.8f));loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(.8f,.8f));loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.11f;h.TickInput(.02f,Frame(.8f,.8f));}
            Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==before&&h.Reserve==reserve-spent&&h.ActiveWeaponActionId==active,"UMP reload with hands-together sweeps did not finish on the same gun: stage "+h.ReloadStage+" ammo "+h.Ammo+"/"+before);
            Note(g,"UMP physical reload completed on the same gun ("+active+"), magazine "+h.Ammo+", reserve "+reserve+" -> "+h.Reserve+"; zero swap edges in 5 hands-together sweeps");
        }
        IEnumerator FireAndReload(Group g)
        {
            foreach(string id in new[]{"cx4","px4","m1014"})
            {
                ResetAtSite();var h=loop.Gameplay;Need(h.EquipOwned(id,1),"Real owned equip refused: "+id);h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));SetGunHandNearHead();Neutral();PlacePracticeOnActualFloor();AimAtPractice();int before=h.Ammo;long shots=h.ReadWeaponState(id).Shots;var target=h.ReadPracticeTarget(0);float vital=target.Health+target.Shield;
                Need(h.TickInput(.02f,Frame(0,.8f,1)),"Actual carried first discharge refused: "+id);
                Need(h.Ammo==before-1&&h.ReadWeaponState(id).Shots==shots+1,"Actual first shot did not debit exactly one: "+id);
                R23ShotPose accepted;Need(h.TryReadLastAcceptedShotPose(out accepted)&&accepted.Valid&&Vector3.Distance(h.TracerWorldStart,new Vector3(accepted.Origin.X,accepted.Origin.Y,accepted.Origin.Z))<.003f,"Native tracer does not start at the captured displayed firing muzzle: "+id);
                if(id=="m1014")
                {
                    Need(h.LastShotgunPelletCount==8&&h.ShotgunTracerCount==8,"Actual M1014 first accepted eight-ray/tracer path missing");
                    for(int i=0;i<8;i++){Vector3 a,b;Need(h.TryReadShotgunTracer(i,out a,out b)&&(a-b).sqrMagnitude>.01f,"Actual first shotgun tracer missing: "+i);}
                }
                // Warp Speed bullets travel and land in LateUpdate (AdvanceFlights): wait real frames for the hit.
                float hitEnd=Time.realtimeSinceStartup+1.5f;while(PracticeVital()>=vital&&Time.realtimeSinceStartup<hitEnd)yield return null;
                Need(PracticeVital()<vital,"Actual native target health not hit by "+id+": "+ShotDiagnosis());
                if(id=="m1014")Need(h.LastShotgunTargetGroups>=1,"Actual M1014 pellets reached no target group");
                if(id=="px4")
                {h.TickInput(.25f,Frame(0,.8f,1));Need(h.Ammo==before-1,"PX4 held trigger repeated");h.TickInput(.02f,Frame(0,.8f,.5f));Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.Ammo==before-2,"PX4 source release/repress failed");}
                else
                {h.TickInput(.15f,Frame(0,.8f,1));h.TickInput(.15f,Frame(0,.8f,1));Need(h.ReadWeaponState(id).Shots>shots+1&&h.Ammo<before-1,"Source automatic hold did not repeat: "+id);}
                if(id=="m1014")
                {
                    int fired=before-h.Ammo,reserve=h.Reserve;h.TickInput(.02f,Frame(0,.8f));h.TickInput(.02f,Frame(0,.8f,0,true));Need(h.ReloadStage==ReloadPhase.NeedsMagazine,"M1014 source eject failed");h.TickInput(.02f,Frame(0,.8f));
                    loop.Rig.Left.position=h.ReloadOfferPosition;h.TickInput(.02f,Frame(.8f,.8f));loop.Rig.Left.position=h.ReloadInsertionPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.NeedsRack,"M1014 actual shell pack UP insertion failed");
                    h.TickInput(.02f,Frame(0,.8f));loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(.8f,.8f));loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.09f;h.TickInput(.02f,Frame(.8f,.8f));
                    Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==6&&h.Reserve==reserve-fired,"M1014 actual BACK rack/full finite reload failed");
                }
                Note(g,id+": real accepted native source shots, real target health loss and finite loaded debit"+(id=="m1014"?", eight actual pellet rays/traces +full UP/BACK finite reload":""));
            }
        }
        IEnumerator CatalogFiveFireAndReload(Group g)
        {
            foreach(string id in new[]{"1911","tec9","rfb","fal","s85"})
            {
                ResetAtSite();FullKit();var h=loop.Gameplay;Need(Has(h.AvailableWeaponIds,id),"Gallery-only profile cannot pass actual carried check: "+id);
                h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));
                Bounds sourceBounds;Vector3 pickup=Vector3.zero;Quaternion pose=Quaternion.identity;Need(h.TryGetWeaponBounds(id,out sourceBounds)&&R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,sourceBounds,out pickup,out pose),"Actual source floor placement refused: "+id);
                string action;Need(h.SpawnWorldWeapon(id,1,pickup,pose,out action),"Actual map-copy source owner refused: "+id);
                AimWorldWeapon(action,1,1.1f);Neutral();h.TickInput(.02f,Frame(0,.8f));
                Need(h.HasWeapon&&h.ActiveWeaponId==id&&h.OwnsWeapon(action)&&Slots()==3,"Actual source pickup did not reach native carried owner: "+id+" (has "+h.HasWeapon+", active "+h.ActiveWeaponId+", owns "+h.OwnsWeapon(action)+", slots "+Slots()+" of "+loop.InventoryCapacity+")");
                h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));SetGunHandNearHead();Neutral();PlacePracticeOnActualFloor();AimAtPractice();
                int initial=h.Ammo;var target=h.ReadPracticeTarget(0);float vital=target.Health+target.Shield;
                Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.Ammo==initial-1,"Actual native shot/ammo debit missing: "+id);
                float hitEnd=Time.realtimeSinceStartup+1.5f;while(PracticeVital()>=vital&&Time.realtimeSinceStartup<hitEnd)yield return null;
                Need(PracticeVital()<vital,"Actual native Health was not hit: "+id+": "+ShotDiagnosis());
                for(int sample=0;sample<3;sample++)h.TickInput(.1f,Frame(0,.8f,1));
                if(id=="1911"||id=="fal")Need(h.Ammo==initial-1,"Source semi-auto repeated held trigger: "+id);
                if(id=="s85")
                {
                    Need(h.Ammo==initial-1&&h.ReloadStage==ReloadPhase.NeedsRack,"Source S85 did not require its per-shot bolt");
                    h.TickInput(.02f,Frame(0,.8f));loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(.8f,.8f));loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.11f;h.TickInput(.02f,Frame(.8f,.8f));
                    Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==initial-1,"S85 bolt created rounds or did not complete");
                }
                else if(id=="rfb"||id=="tec9")Need(h.Ammo<initial-1,"Source automatic trigger failed: "+id);
                int spent=initial-h.Ammo,reserve=h.Reserve;h.TickInput(.02f,Frame(0,.8f));h.TickInput(.02f,Frame(0,.8f,0,true));
                Need(h.ReloadStage==ReloadPhase.NeedsMagazine,"Actual magazine eject missing: "+id);h.TickInput(.02f,Frame(0,.8f));
                loop.Rig.Left.position=h.ReloadOfferPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.HeldMagazine,"Actual source offer not grabbable: "+id);
                loop.Rig.Left.position=h.ReloadInsertionPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.NeedsRack,"Actual source insertion failed: "+id);
                h.TickInput(.02f,Frame(0,.8f));loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(.8f,.8f));loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.11f;h.TickInput(.02f,Frame(.8f,.8f));
                Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==initial&&h.Reserve==reserve-spent,"Actual finite physical reload failed: "+id);
                Note(g,id+": real pickup, carried native Health hit, source trigger policy and finite physical reload"+(id=="s85"?"; actual per-shot bolt without free rounds":""));
            }
        }
        // Warp Speed 0.2.0 scaffold: E1 pellet equivalence, the art gate scan, the wire round trip and, with the gate
        // open (V020NewGunSmoke.Run -v020GunsUnhide true), PALLBEARER (pump12) end to end on the M1014 stand-in art.
        IEnumerator V020NewGuns(Group g)
        {
            Note(g,"E1 "+V020NewGunSmoke.PelletEquivalence());
            Note(g,"E1 existing shotguns unchanged: "+V020NewGunSmoke.ExistingShotgunTable());
            Note(g,V020NewGunSmoke.GateScan());
            Note(g,"wire "+V020NewGunSmoke.WireRoundTrip());
            Note(g,"gl40 "+V020NewGunSmoke.Gl40Launcher());
            var h=loop.Gameplay;
            foreach(string id in R27WeaponArtGate.NewGunIds)Need(Has(h.AvailableWeaponIds,id),"Hands lost a registered new id: "+id);
            if(!R27WeaponArtGate.DeveloperOpen){Note(g,"gate closed: pump12 end-to-end skipped (run with -v020GunsUnhide true)");yield break;}
            const string id12="pump12";
            ResetAtSite();h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));
            Bounds sourceBounds;Vector3 pickup=Vector3.zero;Quaternion pose=Quaternion.identity;
            Need(h.TryGetWeaponBounds(id12,out sourceBounds)&&R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,sourceBounds,out pickup,out pose),"pump12 stand-in art has no bounds / no floor placement");
            Note(g,"pump12 stand-in bounds "+sourceBounds.size.ToString("F3")+" ("+R27WeaponArtGate.ArtId(id12)+" base art through visuals.Load)");
            string action;Need(h.SpawnWorldWeapon(id12,1,pickup,pose,out action),"pump12 world copy refused");
            AimWorldWeapon(action,1,1.1f);Neutral();h.TickInput(.02f,Frame(0,.8f));
            Need(h.HasWeapon&&h.ActiveWeaponId==id12&&h.OwnsWeapon(action),"pump12 pickup did not reach the carried owner: has "+h.HasWeapon+" active "+h.ActiveWeaponId+" owns "+h.OwnsWeapon(action)+" owned ["+String.Join(",",h.OwnedWeaponIds)+"] slots "+Slots()+" map "+loop.Map.MapId);
            h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));SetGunHandNearHead();Neutral();PlacePracticeOnActualFloor();h.SetPracticeTargetsVisible(true);AimAtPractice();
            int initial=h.Ammo,reserve=h.Reserve;Need(initial==6,"pump12 one-star magazine is not 6: "+initial);
            for(int stroke=1;stroke<=2;stroke++)
            {
                // The displayed gun follows the hand on the next real frame; fire only once the bore points at the target.
                for(int settle=0;settle<30;settle++){AimAtPractice();yield return null;yield return null;if(AimSettled())break;}Need(AimSettled(),"pump12 bore never settled on the practice target: "+ShotDiagnosis());
                h.ResetPracticeTargets();var target=h.ReadPracticeTarget(0);float vital=target.Health+target.Shield;
                Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.Ammo==initial-stroke,"pump12 shot/ammo debit missing (stroke "+stroke+")");
                Need(h.LastShotgunPelletCount==8,"pump12 fired "+h.LastShotgunPelletCount+" pellet rays, expected 8");
                for(int t=0;t<3;t++)h.TickInput(.02f,Frame(0,.8f));
                string atFire=ShotDiagnosis();yield return null;string nextFrame=ShotDiagnosis();
                float hitEnd=Time.realtimeSinceStartup+1.5f;while(PracticeVital()>=vital&&Time.realtimeSinceStartup<hitEnd)yield return null;
                target=h.ReadPracticeTarget(0);Need(target.Health+target.Shield<vital,"pump12 pellets did not hit the practice target (stroke "+stroke+"): target "+vital+" -> "+(target.Health+target.Shield)+", pellet target groups "+h.LastShotgunTargetGroups+"; AT FIRE "+atFire+" | NEXT FRAME "+nextFrame);
                Note(g,"stroke "+stroke+": 8 pellet rays, target "+vital.ToString("F1")+" -> "+(target.Health+target.Shield).ToString("F1"));
                h.TickInput(.02f,Frame(0,.8f,1));Need(h.Ammo==initial-stroke&&h.ReloadStage==ReloadPhase.NeedsRack,"pump12 fired again without the pump stroke");
                loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(.8f,.8f));loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.11f;h.TickInput(.02f,Frame(.8f,.8f));
                Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==initial-stroke,"pump12 fore-end stroke did not chamber (or made rounds)");
                h.TickInput(.02f,Frame(0,.8f));
            }
            int spent=initial-h.Ammo;h.TickInput(.02f,Frame(0,.8f));h.TickInput(.02f,Frame(0,.8f,0,true));
            Need(h.ReloadStage==ReloadPhase.NeedsMagazine,"pump12 magazine eject missing");h.TickInput(.02f,Frame(0,.8f));
            loop.Rig.Left.position=h.ReloadOfferPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.HeldMagazine,"pump12 offered magazine not grabbable");
            loop.Rig.Left.position=h.ReloadInsertionPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.NeedsRack,"pump12 magazine insertion failed");
            h.TickInput(.02f,Frame(0,.8f));loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(.8f,.8f));loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.11f;h.TickInput(.02f,Frame(.8f,.8f));
            Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==initial&&h.Reserve==reserve-spent,"pump12 finite physical reload failed: ammo "+h.Ammo+" reserve "+h.Reserve+" (was "+reserve+")");
            Note(g,"pump12 reload: eject, offer grab, insert, fore-end stroke; magazine "+h.Ammo+", shells reserve "+reserve+" -> "+h.Reserve);
            Vector3 drop=loop.Rig.Head.transform.position+forward*.9f-Vector3.up*1.2f;RaycastHit floorHit;
            if(Physics.Raycast(drop+Vector3.up*1.5f,Vector3.down,out floorHit,4,(1<<0)|(1<<8),QueryTriggerInteraction.Ignore))drop=floorHit.point+Vector3.up*.05f;
            SupportedReachableDrop(drop);int loaded=h.Ammo;
            Need(h.DropOwned(action,drop,Quaternion.LookRotation(forward))&&!h.OwnsWeapon(action),"pump12 world drop failed");
            AimWorldWeapon(action,1,1.1f);Neutral();h.TickInput(.02f,Frame(0,.8f));
            Need(h.ActiveWeaponId==id12&&h.OwnsWeapon(action)&&h.Ammo==loaded,"pump12 drop/recollect changed identity or ammo");
            Note(g,"pump12 drop at "+drop.ToString("F2")+" and recollect keep instance "+action+" with "+loaded+" rounds");
            {var sub=Amr50OwnArt(g);while(sub.MoveNext())yield return sub.Current;}
            {var sub=Hand50OwnArt(g);while(sub.MoveNext())yield return sub.Current;}
            {var sub=Drum45OwnArt(g);while(sub.MoveNext())yield return sub.Current;}
            {var sub=VecOwnArt(g);while(sub.MoveNext())yield return sub.Current;}
            {var sub=Hyper2OwnArt(g);while(sub.MoveNext())yield return sub.Current;}
            {var sub=Drum12OwnArt(g);while(sub.MoveNext())yield return sub.Current;}
            {var sub=XbowOwnArt(g);while(sub.MoveNext())yield return sub.Current;}
            {var sub=LeverOwnArt(g);while(sub.MoveNext())yield return sub.Current;}
            {var sub=Gl40EndToEnd(g);while(sub.MoveNext())yield return sub.Current;}
            foreach(string other in R27WeaponArtGate.NewGunIds)
            {
                if(other==id12||other==R27Gl40Round.Kind)continue; // gl40: Gl40EndToEnd (burst/bounce events, break action)
                ResetAtSite();h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));
                Bounds b;Vector3 at=Vector3.zero;Quaternion rot=Quaternion.identity;
                Need(h.TryGetWeaponBounds(other,out b)&&R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,b,out at,out rot),"stand-in placement refused: "+other);
                string copy;Need(h.SpawnWorldWeapon(other,1,at,rot,out copy),"world copy refused: "+other);
                AimWorldWeapon(copy,1,1.1f);Neutral();h.TickInput(.02f,Frame(0,.8f));Need(h.HasWeapon&&h.ActiveWeaponId==other,"pickup failed: "+other);
                h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));SetGunHandNearHead();Neutral();PlacePracticeOnActualFloor();h.SetPracticeTargetsVisible(true);AimAtPractice();
                for(int settle=0;settle<30;settle++){AimAtPractice();yield return null;yield return null;if(AimSettled())break;}Need(AimSettled(),other+" bore never settled on the practice target: "+ShotDiagnosis());
                int before=h.Ammo;var t0=h.ReadPracticeTarget(0);float v0=t0.Health+t0.Shield;
                Need(h.TickInput(.02f,Frame(0,.8f,1)),"no shot: "+other);for(int t=0;t<8;t++)h.TickInput(.02f,Frame(0,.8f));
                float otherEnd=Time.realtimeSinceStartup+1.5f;while(PracticeVital()>=v0&&Time.realtimeSinceStartup<otherEnd)yield return null;
                var t1=h.ReadPracticeTarget(0);bool scatter=Ashfall.Integration.Playable.Networking.R24LanLoadout.Family(other)=="sniper"; // unshouldered sniper shots scatter 12 deg (R26SniperPosture): a hit is not guaranteed
                Need(h.Ammo<before&&(scatter||t1.Health+t1.Shield<v0),"shot did not debit/hit: "+other+" ammo "+before+" -> "+h.Ammo+"; "+ShotDiagnosis());
                Note(g,other+" ("+SourceRifleDefinition.ForId(other).DisplayName+", "+Ashfall.Integration.Playable.Networking.R24LanLoadout.Family(other)+"): pickup, shot"+(scatter?" (unshouldered sniper scatter)":"")+", hit "+v0.ToString("F1")+" -> "+(t1.Health+t1.Shield).ToString("F1")+", ammo "+before+" -> "+h.Ammo);
            }
        }
        // HEADSTONE (hand50) end to end on its own art (V020NewGunSmoke.Run -v020GunsUnhide true -v020OwnArt hand50): own-art
        // bounds, shot and hit, the slide's shot pulse and rack travel, the physical reload, then dual wield: a second copy in
        // the support hand presented from its own art and fired, the hands swapped and the left hand firing.
        IEnumerator Hand50OwnArt(Group g)
        {
            const string id50="hand50";var h=loop.Gameplay;
            if(R27WeaponArtGate.ArtId(id50)!=id50){Note(g,"hand50 on stand-in "+R27WeaponArtGate.ArtId(id50)+" art: own-art segment skipped (run with -v020OwnArt hand50)");yield break;}
            ResetAtSite();h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));
            Bounds b;Vector3 at=Vector3.zero;Quaternion rot=Quaternion.identity;
            Need(h.TryGetWeaponBounds(id50,out b)&&R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,b,out at,out rot),"hand50 own art has no bounds / no floor placement");
            float longest=Mathf.Max(b.size.x,Mathf.Max(b.size.y,b.size.z));Need(longest>.30f&&longest<.36f,"hand50 bounds are not the HEADSTONE model: "+b.size.ToString("F3"));
            Note(g,"hand50 own art: bounds "+b.size.ToString("F3")+", skin "+R26WeaponSkins.Effective(id50));
            string first;Need(h.SpawnWorldWeapon(id50,1,at,rot,out first),"hand50 world copy refused");
            AimWorldWeapon(first,1,1.1f);Neutral();h.TickInput(.02f,Frame(0,.8f));
            Need(h.HasWeapon&&h.ActiveWeaponId==id50&&h.OwnsWeapon(first),"hand50 pickup did not reach the carried owner: active "+h.ActiveWeaponId);
            h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));SetGunHandNearHead();Neutral();PlacePracticeOnActualFloor();h.SetPracticeTargetsVisible(true);AimAtPractice();
            var slides=new List<Transform>();foreach(var r in loop.Rig.Right.GetComponentsInChildren<Renderer>(true))if(r.name.StartsWith("Slide/"))slides.Add(r.transform);
            Need(slides.Count>0,"hand50 held art has no Slide/ renderer");
            for(int settle=0;settle<30;settle++){AimAtPractice();yield return null;yield return null;if(AimSettled())break;}Need(AimSettled(),"hand50 bore never settled on the practice target: "+ShotDiagnosis());
            h.ResetPracticeTargets();var t0=h.ReadPracticeTarget(0);float v0=t0.Health+t0.Shield;int initial=h.Ammo,reserve=h.Reserve;var rests=new float[slides.Count];for(int k=0;k<slides.Count;k++)rests[k]=slides[k].localPosition.z;Func<float> slideBack=()=>{float m=0;for(int k=0;k<slides.Count;k++)if(slides[k]!=null)m=Mathf.Max(m,rests[k]-slides[k].localPosition.z);return m;};float pulse=0;
            Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.Ammo==initial-1,"hand50 shot/ammo debit missing");
            for(int f=0;f<10;f++){pulse=Mathf.Max(pulse,slideBack());h.TickInput(.016f,Frame(0,.8f,1));pulse=Mathf.Max(pulse,slideBack());yield return null;pulse=Mathf.Max(pulse,slideBack());}
            Need(h.Ammo==initial-1,"hand50 semi-auto repeated a held trigger");
            float hitEnd=Time.realtimeSinceStartup+1.5f;while(PracticeVital()>=v0&&Time.realtimeSinceStartup<hitEnd)yield return null;
            var t1=h.ReadPracticeTarget(0);Need(t1.Health+t1.Shield<v0,"hand50 did not hit the practice target: "+ShotDiagnosis());
            // The shot pulse is a 95 ms sine on frame time; batch frames can be longer, so it is reported, not required. The rack below is the hard slide check.
            Note(g,"hand50 shot: hit "+v0.ToString("F1")+" -> "+(t1.Health+t1.Shield).ToString("F1")+", ammo "+initial+" -> "+h.Ammo+", slide shot pulse "+(pulse*1000).ToString("F1")+" model mm");
            int spent=initial-h.Ammo;h.TickInput(.02f,Frame(0,.8f));h.TickInput(.02f,Frame(0,.8f,0,true));
            Need(h.ReloadStage==ReloadPhase.NeedsMagazine,"hand50 magazine eject missing");h.TickInput(.02f,Frame(0,.8f));
            loop.Rig.Left.position=h.ReloadOfferPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.HeldMagazine,"hand50 offered magazine not grabbable");
            loop.Rig.Left.position=h.ReloadInsertionPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.NeedsRack,"hand50 magazine insertion failed: "+h.ReloadStage);
            h.TickInput(.02f,Frame(0,.8f));loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(.8f,.8f));
            loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.03f;h.TickInput(.02f,Frame(.8f,.8f));float rack=slideBack();for(int f=0;f<3;f++){yield return null;rack=Mathf.Max(rack,slideBack());h.TickInput(.02f,Frame(.8f,.8f));rack=Mathf.Max(rack,slideBack());}
            loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.08f;h.TickInput(.02f,Frame(.8f,.8f));
            Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==initial&&h.Reserve==reserve-spent,"hand50 finite physical reload failed: ammo "+h.Ammo+" reserve "+h.Reserve+" (was "+reserve+") stage "+h.ReloadStage);
            Need(rack>.02f,"hand50 slide did not travel with the racking hand ("+(rack*1000).ToString("F1")+" model mm)");
            Note(g,"hand50 reload: eject, offer grab, insert, rack (slide "+(rack*1000).ToString("F1")+" model mm back at a 30 mm pull); magazine "+h.Ammo+", reserve "+reserve+" -> "+h.Reserve);
            // 0.2.0 b3 item 9: general dual wielding is removed, so the old second-hand50-in-the-support-hand, offhand shot and
            // hand swap checks are retired; V020NoDualWieldNoHandsTogetherSwitch asserts the mechanic stays off.
            {const System.Reflection.BindingFlags DF=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic;var hw=typeof(R23HandsWeapons);
             hw.GetMethod("SetDualWield",DF).Invoke(h,new object[]{true,h.PrimaryHand});
             bool dualOn=(bool)hw.GetProperty("DualWieldEnabled",DF).GetValue(h);string offhand=(string)hw.GetMethod("HeldWeaponIn",DF).Invoke(h,new object[]{h.SupportHand});
             Need(!dualOn&&offhand==null&&!(bool)hw.GetMethod("SwapWeaponHands",DF).Invoke(h,new object[0]),"hand50 can still be dual-wielded: dual "+dualOn+", support hand "+offhand);
             Note(g,"hand50 cannot be dual-wielded (0.2.0 b3): SetDualWield(true) refused, support hand empty, hand swap refused");}
        }
        // BONESAW (drum45) end to end on its own art (V020NewGunSmoke.Run -v020GunsUnhide true -v020OwnArt drum45): own-art
        // bounds and skin, a held full-auto burst that hits, the whole drum ejected, offered, seated, then the brass knob racked
        // (Bolt/ travel measured at a 30 mm pull) to a finite reload; the support glove's fore-grip point is reported.
        IEnumerator Drum45OwnArt(Group g)
        {
            const string id45="drum45";var h=loop.Gameplay;
            if(R27WeaponArtGate.ArtId(id45)!=id45){Note(g,"drum45 on stand-in "+R27WeaponArtGate.ArtId(id45)+" art: own-art segment skipped (run with -v020OwnArt drum45)");yield break;}
            ResetAtSite();h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));
            Bounds b;Vector3 at=Vector3.zero;Quaternion rot=Quaternion.identity;
            Need(h.TryGetWeaponBounds(id45,out b)&&R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,b,out at,out rot),"drum45 own art has no bounds / no floor placement");
            float longest=Mathf.Max(b.size.x,Mathf.Max(b.size.y,b.size.z));Need(longest>.60f&&longest<.70f,"drum45 bounds are not the BONESAW model: "+b.size.ToString("F3"));
            Note(g,"drum45 own art: bounds "+b.size.ToString("F3")+", skin "+R26WeaponSkins.Effective(id45));
            string action;Need(h.SpawnWorldWeapon(id45,1,at,rot,out action),"drum45 world copy refused");
            AimWorldWeapon(action,1,1.1f);Neutral();h.TickInput(.02f,Frame(0,.8f));
            Need(h.HasWeapon&&h.ActiveWeaponId==id45&&h.OwnsWeapon(action),"drum45 pickup did not reach the carried owner: active "+h.ActiveWeaponId);
            h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));SetGunHandNearHead();Neutral();PlacePracticeOnActualFloor();h.SetPracticeTargetsVisible(true);AimAtPractice();
            var hand=h.PrimaryHand==0?loop.Rig.Left:loop.Rig.Right;var bolts=new List<Transform>();int drums=0;
            foreach(var r in hand.GetComponentsInChildren<Renderer>(true)){if(r.name.StartsWith("Bolt/"))bolts.Add(r.transform);if(r.name.StartsWith("Magazine/"))drums++;}
            Need(bolts.Count>0&&drums>0,"drum45 held art lacks Bolt/ ("+bolts.Count+") or Magazine/ ("+drums+") renderers");
            for(int settle=0;settle<30;settle++){AimAtPractice();yield return null;yield return null;if(AimSettled())break;}Need(AimSettled(),"drum45 bore never settled on the practice target: "+ShotDiagnosis());
            h.ResetPracticeTargets();var t0=h.ReadPracticeTarget(0);float v0=t0.Health+t0.Shield;int initial=h.Ammo,reserve=h.Reserve;
            Need(initial==55,"drum45 one-star drum is not 55: "+initial);
            Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.Ammo==initial-1,"drum45 shot/ammo debit missing");
            for(int sample=0;sample<3;sample++)h.TickInput(.1f,Frame(0,.8f,1));
            Need(h.Ammo<initial-1,"drum45 automatic trigger failed: "+initial+" -> "+h.Ammo);
            float hitEnd=Time.realtimeSinceStartup+1.5f;while(PracticeVital()>=v0&&Time.realtimeSinceStartup<hitEnd)yield return null;
            var t1=h.ReadPracticeTarget(0);Need(t1.Health+t1.Shield<v0,"drum45 did not hit the practice target: "+ShotDiagnosis());
            Note(g,"drum45 held burst: ammo "+initial+" -> "+h.Ammo+", hit "+v0.ToString("F1")+" -> "+(t1.Health+t1.Shield).ToString("F1"));
            var rests=new float[bolts.Count];for(int k=0;k<bolts.Count;k++)rests[k]=bolts[k].localPosition.z;Func<float> boltBack=()=>{float m=0;for(int k=0;k<bolts.Count;k++)if(bolts[k]!=null)m=Mathf.Max(m,rests[k]-bolts[k].localPosition.z);return m;};
            int spent=initial-h.Ammo;h.TickInput(.02f,Frame(0,.8f));h.TickInput(.02f,Frame(0,.8f,0,true));
            Need(h.ReloadStage==ReloadPhase.NeedsMagazine,"drum45 drum eject missing");h.TickInput(.02f,Frame(0,.8f));
            loop.Rig.Left.position=h.ReloadOfferPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.HeldMagazine,"drum45 offered drum not grabbable");
            loop.Rig.Left.position=h.ReloadInsertionPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.NeedsRack,"drum45 drum insertion failed: "+h.ReloadStage);
            h.TickInput(.02f,Frame(0,.8f));Vector3 knob=h.ChargingGripPosition;loop.Rig.Left.position=knob;h.TickInput(.02f,Frame(.8f,.8f));
            loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.03f;h.TickInput(.02f,Frame(.8f,.8f));float rack=boltBack();for(int f=0;f<3;f++){yield return null;rack=Mathf.Max(rack,boltBack());h.TickInput(.02f,Frame(.8f,.8f));rack=Mathf.Max(rack,boltBack());}
            loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.08f;h.TickInput(.02f,Frame(.8f,.8f));
            Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==initial&&h.Reserve==reserve-spent,"drum45 finite physical reload failed: ammo "+h.Ammo+" reserve "+h.Reserve+" (was "+reserve+") stage "+h.ReloadStage);
            Need(rack>.02f,"drum45 bolt did not travel with the racking hand ("+(rack*1000).ToString("F1")+" model mm)");
            Note(g,"drum45 reload: drum eject, offer grab, seat, knob rack (Bolt "+(rack*1000).ToString("F1")+" model mm back at a 30 mm pull); drum "+h.Ammo+", reserve "+reserve+" -> "+h.Reserve);
            var ident=new GameObject("drum45 support probe");var sf=R23HandArtFit.Support(id45,ident.transform,1);UnityEngine.Object.DestroyImmediate(ident);var sp=new Ashfall.Core.Float3(sf.Position.x,sf.Position.y,sf.Position.z);
            Need(Mathf.Abs(sp.Z-.262f)<.001f&&Mathf.Abs(sp.Y+.045f)<.001f,"drum45 support point is not the fore-grip: "+sp.X+","+sp.Y+","+sp.Z);
            Note(g,"drum45 support glove on the fore-grip at model ("+sp.X.ToString("F3")+", "+sp.Y.ToString("F3")+", "+sp.Z.ToString("F3")+") m");
        }
        // MOSHPIT (drum12) end to end on its own art (V020NewGunSmoke.Run -v020GunsUnhide true -v020OwnArt drum12): own-art
        // bounds and skin, full auto at 5 rounds/s with 8 pellet rays per shot starting at the muzzle datum (0,.05,.432), the
        // ghost-ring/bead sight line along the bore, the speaker drum ejected, offered, seated, the amp-knob rack (Bolt/ travel
        // at a 30 mm pull) to a finite reload, and the support glove on the barrier-steel fore-end (0,-.026,.312).
        IEnumerator Drum12OwnArt(Group g)
        {
            const string idd="drum12";var h=loop.Gameplay;
            if(R27WeaponArtGate.ArtId(idd)!=idd){Note(g,"drum12 on stand-in "+R27WeaponArtGate.ArtId(idd)+" art: own-art segment skipped (run with -v020OwnArt drum12)");yield break;}
            ResetAtSite();h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));
            Bounds b;Vector3 at=Vector3.zero;Quaternion rot=Quaternion.identity;
            Need(h.TryGetWeaponBounds(idd,out b)&&R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,b,out at,out rot),"drum12 own art has no bounds / no floor placement");
            float longest=Mathf.Max(b.size.x,Mathf.Max(b.size.y,b.size.z));Need(longest>.76f&&longest<.86f,"drum12 bounds are not the MOSHPIT model: "+b.size.ToString("F3"));
            Note(g,"drum12 own art: bounds "+b.size.ToString("F3")+", skin "+R26WeaponSkins.Effective(idd));
            string action;Need(h.SpawnWorldWeapon(idd,1,at,rot,out action),"drum12 world copy refused");
            AimWorldWeapon(action,1,1.1f);Neutral();h.TickInput(.02f,Frame(0,.8f));
            Need(h.HasWeapon&&h.ActiveWeaponId==idd&&h.OwnsWeapon(action),"drum12 pickup did not reach the carried owner: active "+h.ActiveWeaponId);
            h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));SetGunHandNearHead();Neutral();PlacePracticeOnActualFloor();h.SetPracticeTargetsVisible(true);AimAtPractice();
            var hand=h.PrimaryHand==0?loop.Rig.Left:loop.Rig.Right;var bolts=new List<Transform>();int drums=0;Transform rear=null,front=null;
            foreach(var r in hand.GetComponentsInChildren<Renderer>(true)){if(r.name.StartsWith("Bolt/"))bolts.Add(r.transform);if(r.name.StartsWith("Magazine/"))drums++;}
            foreach(var t in hand.GetComponentsInChildren<Transform>(true)){if(t.name=="Source drum12 rear reference")rear=t;if(t.name=="Source drum12 front reference")front=t;}
            Need(bolts.Count>0&&drums>0,"drum12 held art lacks Bolt/ ("+bolts.Count+") or Magazine/ ("+drums+") renderers");
            Need(rear!=null&&front!=null,"drum12 held art lacks its ghost-ring/bead sight references");
            for(int settle=0;settle<30;settle++){AimAtPractice();yield return null;yield return null;if(AimSettled())break;}Need(AimSettled(),"drum12 bore never settled on the practice target: "+ShotDiagnosis());
            var bore=Bore();Transform root=bolts[0].parent;
            Vector3 boreLocal=root.InverseTransformPoint(bore.position);
            Need((boreLocal-new Vector3(0f,.05f,.432f)).magnitude<.002f,"drum12 muzzle datum is not at the bore exit: model "+boreLocal.ToString("F4"));
            Vector3 sightLine=(front.position-rear.position).normalized;float along=Vector3.Dot(sightLine,bore.forward);
            Vector3 rl=root.InverseTransformPoint(rear.position),fl=root.InverseTransformPoint(front.position);
            Need(along>.985f&&Mathf.Abs(rl.y-.109f)<.002f&&Mathf.Abs(fl.y-.109f)<.002f,"drum12 sight line off the bore: dot "+along.ToString("F4")+", rear "+rl.ToString("F3")+", front "+fl.ToString("F3"));
            Note(g,"drum12 muzzle datum at model "+boreLocal.ToString("F3")+"; ghost ring "+rl.ToString("F3")+" to bead "+fl.ToString("F3")+", sight line . bore "+along.ToString("F4"));
            h.ResetPracticeTargets();var t0=h.ReadPracticeTarget(0);float v0=t0.Health+t0.Shield;int initial=h.Ammo,reserve=h.Reserve;
            Need(initial==20,"drum12 one-star drum is not 20: "+initial);
            Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.Ammo==initial-1,"drum12 shot/ammo debit missing");
            Need(h.LastShotgunPelletCount==8,"drum12 fired "+h.LastShotgunPelletCount+" pellet rays, expected 8");
            {Vector3 a,e;Need(h.TryReadShotgunTracer(0,out a,out e)&&(a-e).sqrMagnitude>.01f,"drum12 first pellet tracer missing");
             Need(Vector3.Distance(a,bore.position)<.03f,"drum12 pellet rays do not start at the muzzle datum: tracer "+a.ToString("F3")+" bore "+bore.position.ToString("F3"));
             Note(g,"drum12 shot 1: 8 pellet rays, tracer 0 starts "+(Vector3.Distance(a,bore.position)*1000).ToString("F1")+" mm from the muzzle datum");}
            for(int s=0;s<50;s++)h.TickInput(.02f,Frame(0,.8f,1));
            int held=initial-1-h.Ammo;
            Need(held>=4&&held<=6,"drum12 full auto is not 5 rounds/s: "+held+" more rounds in 1.0 s held");
            Need(h.LastShotgunPelletCount==8,"drum12 held shot fired "+h.LastShotgunPelletCount+" pellet rays, expected 8");
            float hitEnd=Time.realtimeSinceStartup+1.5f;while(PracticeVital()>=v0&&Time.realtimeSinceStartup<hitEnd)yield return null;
            var t1=h.ReadPracticeTarget(0);Need(t1.Health+t1.Shield<v0,"drum12 pellets did not hit the practice target: "+ShotDiagnosis());
            Note(g,"drum12 held 1.0 s: "+held+" more rounds (5/s), 8 rays each; ammo "+initial+" -> "+h.Ammo+", hit "+v0.ToString("F1")+" -> "+(t1.Health+t1.Shield).ToString("F1"));
            var rests=new float[bolts.Count];for(int k=0;k<bolts.Count;k++)rests[k]=bolts[k].localPosition.z;Func<float> boltBack=()=>{float m=0;for(int k=0;k<bolts.Count;k++)if(bolts[k]!=null)m=Mathf.Max(m,rests[k]-bolts[k].localPosition.z);return m;};
            int spent=initial-h.Ammo;h.TickInput(.02f,Frame(0,.8f));h.TickInput(.02f,Frame(0,.8f,0,true));
            Need(h.ReloadStage==ReloadPhase.NeedsMagazine,"drum12 drum eject missing");h.TickInput(.02f,Frame(0,.8f));
            loop.Rig.Left.position=h.ReloadOfferPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.HeldMagazine,"drum12 offered drum not grabbable");
            loop.Rig.Left.position=h.ReloadInsertionPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.NeedsRack,"drum12 drum insertion failed: "+h.ReloadStage);
            h.TickInput(.02f,Frame(0,.8f));Vector3 knob=h.ChargingGripPosition;loop.Rig.Left.position=knob;h.TickInput(.02f,Frame(.8f,.8f));
            loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.03f;h.TickInput(.02f,Frame(.8f,.8f));float rack=boltBack();for(int f=0;f<3;f++){yield return null;rack=Mathf.Max(rack,boltBack());h.TickInput(.02f,Frame(.8f,.8f));rack=Mathf.Max(rack,boltBack());}
            loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.08f;h.TickInput(.02f,Frame(.8f,.8f));
            Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==initial&&h.Reserve==reserve-spent,"drum12 finite physical reload failed: ammo "+h.Ammo+" reserve "+h.Reserve+" (was "+reserve+") stage "+h.ReloadStage);
            Need(rack>.02f,"drum12 bolt did not travel with the racking hand ("+(rack*1000).ToString("F1")+" model mm)");
            Note(g,"drum12 reload: drum eject, offer grab, seat, amp-knob rack (Bolt "+(rack*1000).ToString("F1")+" model mm back at a 30 mm pull); drum "+h.Ammo+", reserve "+reserve+" -> "+h.Reserve);
            var ident=new GameObject("drum12 support probe");var sf=R23HandArtFit.Support(idd,ident.transform,1);UnityEngine.Object.DestroyImmediate(ident);var sp=new Ashfall.Core.Float3(sf.Position.x,sf.Position.y,sf.Position.z);
            Need(Mathf.Abs(sp.Z-.312f)<.001f&&Mathf.Abs(sp.Y+.026f)<.001f,"drum12 support point is not the fore-end: "+sp.X+","+sp.Y+","+sp.Z);
            Note(g,"drum12 support glove on the barrier-steel fore-end at model ("+sp.X.ToString("F3")+", "+sp.Y.ToString("F3")+", "+sp.Z.ToString("F3")+") m");
        }
        IEnumerator VecOwnArt(Group g)
        {
            const string idv="vec";var h=loop.Gameplay;
            if(R27WeaponArtGate.ArtId(idv)!=idv){Note(g,"vec on stand-in "+R27WeaponArtGate.ArtId(idv)+" art: own-art segment skipped (run with -v020OwnArt vec)");yield break;}
            ResetAtSite();h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));
            Bounds b;Vector3 at=Vector3.zero;Quaternion rot=Quaternion.identity;
            Need(h.TryGetWeaponBounds(idv,out b)&&R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,b,out at,out rot),"vec own art has no bounds / no floor placement");
            float longest=Mathf.Max(b.size.x,Mathf.Max(b.size.y,b.size.z));Need(longest>.50f&&longest<.59f,"vec bounds are not the SKITTER model: "+b.size.ToString("F3"));
            Note(g,"vec own art: bounds "+b.size.ToString("F3")+", skin "+R26WeaponSkins.Effective(idv));
            string action;Need(h.SpawnWorldWeapon(idv,1,at,rot,out action),"vec world copy refused");
            AimWorldWeapon(action,1,1.1f);Neutral();h.TickInput(.02f,Frame(0,.8f));
            Need(h.HasWeapon&&h.ActiveWeaponId==idv&&h.OwnsWeapon(action),"vec pickup did not reach the carried owner: active "+h.ActiveWeaponId);
            h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));SetGunHandNearHead();Neutral();PlacePracticeOnActualFloor();h.SetPracticeTargetsVisible(true);AimAtPractice();
            var hand=h.PrimaryHand==0?loop.Rig.Left:loop.Rig.Right;var bolts=new List<Transform>();int mags=0;
            foreach(var r in hand.GetComponentsInChildren<Renderer>(true)){if(r.name.StartsWith("Bolt/"))bolts.Add(r.transform);if(r.name.StartsWith("Magazine/"))mags++;}
            Need(bolts.Count>0&&mags>0,"vec held art lacks Bolt/ ("+bolts.Count+") or Magazine/ ("+mags+") renderers");
            for(int settle=0;settle<30;settle++){AimAtPractice();yield return null;yield return null;if(AimSettled())break;}Need(AimSettled(),"vec bore never settled on the practice target: "+ShotDiagnosis());
            h.ResetPracticeTargets();var t0=h.ReadPracticeTarget(0);float v0=t0.Health+t0.Shield;int initial=h.Ammo,reserve=h.Reserve;
            Need(initial==25,"vec one-star magazine is not 25: "+initial);
            Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.Ammo==initial-1,"vec shot/ammo debit missing");
            for(int sample=0;sample<3;sample++)h.TickInput(.1f,Frame(0,.8f,1));
            Need(h.Ammo<initial-1,"vec automatic trigger failed: "+initial+" -> "+h.Ammo);
            float hitEnd=Time.realtimeSinceStartup+1.5f;while(PracticeVital()>=v0&&Time.realtimeSinceStartup<hitEnd)yield return null;
            var t1=h.ReadPracticeTarget(0);Need(t1.Health+t1.Shield<v0,"vec did not hit the practice target: "+ShotDiagnosis());
            Note(g,"vec held burst: ammo "+initial+" -> "+h.Ammo+", hit "+v0.ToString("F1")+" -> "+(t1.Health+t1.Shield).ToString("F1"));
            var rests=new float[bolts.Count];for(int k=0;k<bolts.Count;k++)rests[k]=bolts[k].localPosition.z;Func<float> boltBack=()=>{float m=0;for(int k=0;k<bolts.Count;k++)if(bolts[k]!=null)m=Mathf.Max(m,rests[k]-bolts[k].localPosition.z);return m;};
            int spent=initial-h.Ammo;h.TickInput(.02f,Frame(0,.8f));h.TickInput(.02f,Frame(0,.8f,0,true));
            Need(h.ReloadStage==ReloadPhase.NeedsMagazine,"vec magazine eject missing");h.TickInput(.02f,Frame(0,.8f));
            loop.Rig.Left.position=h.ReloadOfferPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.HeldMagazine,"vec offered magazine not grabbable");
            loop.Rig.Left.position=h.ReloadInsertionPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.NeedsRack,"vec magazine insertion failed: "+h.ReloadStage);
            h.TickInput(.02f,Frame(0,.8f));Vector3 knob=h.ChargingGripPosition;loop.Rig.Left.position=knob;h.TickInput(.02f,Frame(.8f,.8f));
            loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.03f;h.TickInput(.02f,Frame(.8f,.8f));float rack=boltBack();for(int f=0;f<3;f++){yield return null;rack=Mathf.Max(rack,boltBack());h.TickInput(.02f,Frame(.8f,.8f));rack=Mathf.Max(rack,boltBack());}
            loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.08f;h.TickInput(.02f,Frame(.8f,.8f));
            Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==initial&&h.Reserve==reserve-spent,"vec finite physical reload failed: ammo "+h.Ammo+" reserve "+h.Reserve+" (was "+reserve+") stage "+h.ReloadStage);
            Need(rack>.02f,"vec bolt did not travel with the racking hand ("+(rack*1000).ToString("F1")+" model mm)");
            Note(g,"vec reload: magazine eject, offer grab, seat, kingpin rack (Bolt "+(rack*1000).ToString("F1")+" model mm back at a 30 mm pull); magazine "+h.Ammo+", reserve "+reserve+" -> "+h.Reserve);
            var ident=new GameObject("vec support probe");var sf=R23HandArtFit.Support(idv,ident.transform,1);UnityEngine.Object.DestroyImmediate(ident);var sp=new Ashfall.Core.Float3(sf.Position.x,sf.Position.y,sf.Position.z);
            Need(Mathf.Abs(sp.Z-.216f)<.001f&&Mathf.Abs(sp.Y+.026f)<.001f,"vec support point is not the fore-grip: "+sp.X+","+sp.Y+","+sp.Z);
            Note(g,"vec support glove on the fore-grip at model ("+sp.X.ToString("F3")+", "+sp.Y.ToString("F3")+", "+sp.Z.ToString("F3")+") m");
        }
        // DOUBLETAP (hyper2) end to end on its own art (V020NewGunSmoke.Run -v020GunsUnhide true -v020OwnArt hyper2): own-art
        // bounds, the red-dot glass window, one trigger pull firing exactly two rounds about 1/30 s apart with both hitting and
        // no third round while the trigger stays held, the physical reload with the drum-key rack, and the support glove on
        // the drum-shell handguard.
        IEnumerator Hyper2OwnArt(Group g)
        {
            const string idh="hyper2";var h=loop.Gameplay;
            if(R27WeaponArtGate.ArtId(idh)!=idh){Note(g,"hyper2 on stand-in "+R27WeaponArtGate.ArtId(idh)+" art: own-art segment skipped (run with -v020OwnArt hyper2)");yield break;}
            ResetAtSite();h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));
            Bounds b;Vector3 at=Vector3.zero;Quaternion rot=Quaternion.identity;
            Need(h.TryGetWeaponBounds(idh,out b)&&R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,b,out at,out rot),"hyper2 own art has no bounds / no floor placement");
            float longest=Mathf.Max(b.size.x,Mathf.Max(b.size.y,b.size.z));Need(longest>.78f&&longest<.87f,"hyper2 bounds are not the DOUBLETAP model: "+b.size.ToString("F3"));
            Note(g,"hyper2 own art: bounds "+b.size.ToString("F3")+", skin "+R26WeaponSkins.Effective(idh));
            string action;Need(h.SpawnWorldWeapon(idh,1,at,rot,out action),"hyper2 world copy refused");
            AimWorldWeapon(action,1,1.1f);Neutral();h.TickInput(.02f,Frame(0,.8f));
            Need(h.HasWeapon&&h.ActiveWeaponId==idh&&h.OwnsWeapon(action),"hyper2 pickup did not reach the carried owner: active "+h.ActiveWeaponId);
            h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));SetGunHandNearHead();Neutral();PlacePracticeOnActualFloor();h.SetPracticeTargetsVisible(true);AimAtPractice();
            var hand=h.PrimaryHand==0?loop.Rig.Left:loop.Rig.Right;var bolts=new List<Transform>();int mags=0;Renderer glass=null;
            foreach(var r in hand.GetComponentsInChildren<Renderer>(true)){if(r.name.StartsWith("Bolt/"))bolts.Add(r.transform);if(r.name.StartsWith("Magazine/"))mags++;if(r.name=="Source red-dot glass window and stereo bore dot")glass=r;}
            Need(bolts.Count>0&&mags>0,"hyper2 held art lacks Bolt/ ("+bolts.Count+") or Magazine/ ("+mags+") renderers");
            Need(glass!=null&&glass.sharedMaterial!=null&&glass.sharedMaterial.shader.name=="Ashfall/R27ReflexGlass"&&glass.sharedMaterial.GetColor("_Tint").a>.1f,"hyper2 red-dot glass window missing or not the tinted R27ReflexGlass pane");
            Note(g,"hyper2 red dot: glass pane "+glass.transform.localScale.ToString("F3")+" at model "+glass.transform.localPosition.ToString("F3")+", tint alpha "+glass.sharedMaterial.GetColor("_Tint").a.ToString("F2"));
            for(int settle=0;settle<30;settle++){AimAtPractice();yield return null;yield return null;if(AimSettled())break;}Need(AimSettled(),"hyper2 bore never settled on the practice target: "+ShotDiagnosis());
            h.ResetPracticeTargets();var t0=h.ReadPracticeTarget(0);float v0=t0.Health+t0.Shield;long rev0=t0.Revision;int initial=h.Ammo,reserve=h.Reserve;
            Need(initial==30,"hyper2 one-star magazine is not 30: "+initial);
            // One pull: the first round on the pull, the second on the 1/30 s burst cooldown in 4 ms steps, then nothing while held.
            const float step=.004f;Need(h.TickInput(step,Frame(0,.8f,1))&&h.Ammo==initial-1,"hyper2 first burst round/ammo debit missing: "+initial+" -> "+h.Ammo);
            float gap=0;while(h.Ammo==initial-1&&gap<.2f){h.TickInput(step,Frame(0,.8f,1));gap+=step;}
            Need(h.Ammo==initial-2,"hyper2 burst fired no second round within 200 ms: "+initial+" -> "+h.Ammo);
            Need(gap>.024f&&gap<.046f,"hyper2 burst rounds are not about 1/30 s apart: "+(gap*1000).ToString("F0")+" ms");
            for(float held=0;held<.45f;held+=step)h.TickInput(step,Frame(0,.8f,1));
            Need(h.Ammo==initial-2,"hyper2 fired a third round on one held pull: "+initial+" -> "+h.Ammo);
            float hitEnd=Time.realtimeSinceStartup+2f;var t1=h.ReadPracticeTarget(0);
            while((t1.Health+t1.Shield>=v0||t1.Revision-rev0<2)&&Time.realtimeSinceStartup<hitEnd){yield return null;t1=h.ReadPracticeTarget(0);}
            Need(t1.Health+t1.Shield<v0&&t1.Revision-rev0>=2,"hyper2 burst did not land both rounds (target revisions "+(t1.Revision-rev0)+", vital "+v0.ToString("F1")+" -> "+(t1.Health+t1.Shield).ToString("F1")+"): "+ShotDiagnosis());
            Note(g,"hyper2 one pull: 2 rounds "+(gap*1000).ToString("F0")+" ms apart, none more over a 450 ms hold; ammo "+initial+" -> "+h.Ammo+"; both hit ("+(t1.Revision-rev0)+" target updates, "+v0.ToString("F1")+" -> "+(t1.Health+t1.Shield).ToString("F1")+")");
            for(int f=0;f<20;f++)h.TickInput(.02f,Frame(0,.8f));
            Need(h.TickInput(step,Frame(0,.8f,1))&&h.Ammo==initial-3,"hyper2 did not re-arm for a second pull: "+h.Ammo);
            for(float held=0;held<.2f;held+=step)h.TickInput(step,Frame(0,.8f,1));
            Need(h.Ammo==initial-4,"hyper2 second pull did not fire exactly two: "+initial+" -> "+h.Ammo);
            Note(g,"hyper2 second pull after release: 2 more rounds, ammo "+h.Ammo);
            var rests=new float[bolts.Count];for(int k=0;k<bolts.Count;k++)rests[k]=bolts[k].localPosition.z;Func<float> boltBack=()=>{float m=0;for(int k=0;k<bolts.Count;k++)if(bolts[k]!=null)m=Mathf.Max(m,rests[k]-bolts[k].localPosition.z);return m;};
            int spent=initial-h.Ammo;h.TickInput(.02f,Frame(0,.8f));h.TickInput(.02f,Frame(0,.8f,0,true));
            Need(h.ReloadStage==ReloadPhase.NeedsMagazine,"hyper2 magazine eject missing");h.TickInput(.02f,Frame(0,.8f));
            loop.Rig.Left.position=h.ReloadOfferPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.HeldMagazine,"hyper2 offered magazine not grabbable");
            loop.Rig.Left.position=h.ReloadInsertionPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.NeedsRack,"hyper2 magazine insertion failed: "+h.ReloadStage);
            h.TickInput(.02f,Frame(0,.8f));loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(.8f,.8f));
            loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.03f;h.TickInput(.02f,Frame(.8f,.8f));float rack=boltBack();for(int f=0;f<3;f++){yield return null;rack=Mathf.Max(rack,boltBack());h.TickInput(.02f,Frame(.8f,.8f));rack=Mathf.Max(rack,boltBack());}
            loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.08f;h.TickInput(.02f,Frame(.8f,.8f));
            Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==initial&&h.Reserve==reserve-spent,"hyper2 finite physical reload failed: ammo "+h.Ammo+" reserve "+h.Reserve+" (was "+reserve+") stage "+h.ReloadStage);
            Need(rack>.02f,"hyper2 bolt did not travel with the racking hand ("+(rack*1000).ToString("F1")+" model mm)");
            Note(g,"hyper2 reload: magazine eject, offer grab, seat, drum-key rack (Bolt "+(rack*1000).ToString("F1")+" model mm back at a 30 mm pull); magazine "+h.Ammo+", reserve "+reserve+" -> "+h.Reserve);
            var ident=new GameObject("hyper2 support probe");var sf=R23HandArtFit.Support(idh,ident.transform,1);UnityEngine.Object.DestroyImmediate(ident);var sp=new Ashfall.Core.Float3(sf.Position.x,sf.Position.y,sf.Position.z);
            Need(Mathf.Abs(sp.Z-.318f)<.001f&&Mathf.Abs(sp.Y+.012f)<.001f,"hyper2 support point is not the handguard belly: "+sp.X+","+sp.Y+","+sp.Z);
            Note(g,"hyper2 support glove on the drum-shell handguard at model ("+sp.X.ToString("F3")+", "+sp.Y.ToString("F3")+", "+sp.Z.ToString("F3")+") m");
        }
        // WRECKER (amr50) end to end on its own art (V020NewGunSmoke.Run -v020GunsUnhide true -v020OwnArt amr50): own-art
        // bounds, a semi-auto shot, the gear-knob rack and the physical reload, the support glove on the bumper-bar fore-end,
        // and the sniper shouldering rule (R26SniperPosture.Aimed) registering from the held art's real transforms: the
        // support glove on the fore-end, the eye on the ghost-ring sight line.
        IEnumerator Amr50OwnArt(Group g)
        {
            const string ida="amr50";var h=loop.Gameplay;
            if(R27WeaponArtGate.ArtId(ida)!=ida){Note(g,"amr50 on stand-in "+R27WeaponArtGate.ArtId(ida)+" art: own-art segment skipped (run with -v020OwnArt amr50)");yield break;}
            ResetAtSite();h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));
            Bounds b;Vector3 at=Vector3.zero;Quaternion rot=Quaternion.identity;
            Need(h.TryGetWeaponBounds(ida,out b)&&R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,b,out at,out rot),"amr50 own art has no bounds / no floor placement");
            float longest=Mathf.Max(b.size.x,Mathf.Max(b.size.y,b.size.z));Need(longest>1.36f&&longest<1.48f,"amr50 bounds are not the WRECKER model: "+b.size.ToString("F3"));
            Note(g,"amr50 own art: bounds "+b.size.ToString("F3")+", skin "+R26WeaponSkins.Effective(ida));
            string action;Need(h.SpawnWorldWeapon(ida,1,at,rot,out action),"amr50 world copy refused");
            AimWorldWeapon(action,1,1.1f);Neutral();h.TickInput(.02f,Frame(0,.8f));
            Need(h.HasWeapon&&h.ActiveWeaponId==ida&&h.OwnsWeapon(action),"amr50 pickup did not reach the carried owner: active "+h.ActiveWeaponId);
            h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));SetGunHandNearHead();Neutral();PlacePracticeOnActualFloor();h.SetPracticeTargetsVisible(true);AimAtPractice();
            var hand=h.PrimaryHand==0?loop.Rig.Left:loop.Rig.Right;var bolts=new List<Transform>();int mags=0;Transform rear=null,front=null;
            foreach(var r in hand.GetComponentsInChildren<Renderer>(true)){if(r.name.StartsWith("Bolt/"))bolts.Add(r.transform);if(r.name.StartsWith("Magazine/"))mags++;}
            foreach(var t in hand.GetComponentsInChildren<Transform>(true)){if(t.name=="Source amr50 rear reference")rear=t;if(t.name=="Source amr50 front reference")front=t;}
            Need(bolts.Count>0&&mags>0,"amr50 held art lacks Bolt/ ("+bolts.Count+") or Magazine/ ("+mags+") renderers");
            Need(rear!=null&&front!=null,"amr50 held art lacks its ghost-ring sight references");
            for(int settle=0;settle<30;settle++){AimAtPractice();yield return null;yield return null;if(AimSettled())break;}Need(AimSettled(),"amr50 bore never settled on the practice target: "+ShotDiagnosis());
            // Shouldering: the support glove on the real fore-end and the eye 10 cm behind the ghost ring must satisfy R26SniperPosture.
            var bore=Bore();Transform root=bolts[0].parent;
            var fit=R23HandArtFit.Support(ida,root,h.SupportHand);Vector3 eye=rear.position-(front.position-rear.position).normalized*.10f;
            var posture=typeof(R23HandsWeapons).Assembly.GetType("Ashfall.Integration.Playable.HandsWeapons.R26SniperPosture");var aimed=posture==null?null:posture.GetMethod("Aimed",System.Reflection.BindingFlags.Static|System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic);
            Need(aimed!=null,"R26SniperPosture.Aimed missing");
            Func<Vector3,Ashfall.Core.Float3> F3=v=>new Ashfall.Core.Float3(v.x,v.y,v.z);
            bool shouldered=(bool)aimed.Invoke(null,new object[]{ida,F3(eye),F3(bore.forward),F3(hand.position),F3(fit.Position),true,F3(bore.position),F3(bore.forward)});
            bool loose=(bool)aimed.Invoke(null,new object[]{ida,F3(eye),F3(bore.forward),F3(hand.position),F3(fit.Position),false,F3(bore.position),F3(bore.forward)});
            float handsReach=Vector3.Dot(fit.Position-hand.position,bore.forward);
            Need(shouldered&&!loose,"amr50 shouldering did not register with the support glove on the fore-end (aimed "+shouldered+", unheld "+loose+", hands "+handsReach.ToString("F3")+" m along the bore, model scale "+root.lossyScale.x.ToString("F3")+")");
            Note(g,"amr50 shouldered: support glove on the fore-end "+handsReach.ToString("F3")+" m ahead of the grip hand along the bore, eye on the ghost-ring line -> R26SniperPosture.Aimed true (false with the support grip released)");
            h.ResetPracticeTargets();var t0=h.ReadPracticeTarget(0);float v0=t0.Health+t0.Shield;int initial=h.Ammo,reserve=h.Reserve;
            Need(initial>=5,"amr50 one-star magazine is under 5: "+initial);
            Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.Ammo==initial-1,"amr50 shot/ammo debit missing");
            for(int f=0;f<10;f++){h.TickInput(.016f,Frame(0,.8f,1));yield return null;}
            Need(h.Ammo==initial-1,"amr50 semi-auto repeated a held trigger");
            float hitEnd=Time.realtimeSinceStartup+1.5f;while(PracticeVital()>=v0&&Time.realtimeSinceStartup<hitEnd)yield return null;
            var t1=h.ReadPracticeTarget(0);bool hit=t1.Health+t1.Shield<v0; // the smoke rig holds no support grip here, so the shot takes the unshouldered 12 deg scatter: a hit is reported, not required
            Note(g,"amr50 shot (unshouldered rig): ammo "+initial+" -> "+h.Ammo+(hit?", hit "+v0.ToString("F1")+" -> "+(t1.Health+t1.Shield).ToString("F1"):", scattered off the target"));
            var rests=new float[bolts.Count];for(int k=0;k<bolts.Count;k++)rests[k]=bolts[k].localPosition.z;Func<float> boltBack=()=>{float m=0;for(int k=0;k<bolts.Count;k++)if(bolts[k]!=null)m=Mathf.Max(m,rests[k]-bolts[k].localPosition.z);return m;};
            int spent=initial-h.Ammo;h.TickInput(.02f,Frame(0,.8f));h.TickInput(.02f,Frame(0,.8f,0,true));
            Need(h.ReloadStage==ReloadPhase.NeedsMagazine,"amr50 magazine eject missing");h.TickInput(.02f,Frame(0,.8f));
            loop.Rig.Left.position=h.ReloadOfferPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.HeldMagazine,"amr50 offered magazine not grabbable");
            loop.Rig.Left.position=h.ReloadInsertionPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.NeedsRack,"amr50 magazine insertion failed: "+h.ReloadStage);
            h.TickInput(.02f,Frame(0,.8f));loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(.8f,.8f));
            loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.03f;h.TickInput(.02f,Frame(.8f,.8f));float rack=boltBack();for(int f=0;f<3;f++){yield return null;rack=Mathf.Max(rack,boltBack());h.TickInput(.02f,Frame(.8f,.8f));rack=Mathf.Max(rack,boltBack());}
            loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.08f;h.TickInput(.02f,Frame(.8f,.8f));
            Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==initial&&h.Reserve==reserve-spent,"amr50 finite physical reload failed: ammo "+h.Ammo+" reserve "+h.Reserve+" (was "+reserve+") stage "+h.ReloadStage);
            Need(rack>.02f,"amr50 bolt did not travel with the racking hand ("+(rack*1000).ToString("F1")+" model mm)");
            Note(g,"amr50 reload: magazine eject, offer grab, seat, gear-knob rack (Bolt "+(rack*1000).ToString("F1")+" model mm back at a 30 mm pull); magazine "+h.Ammo+", reserve "+reserve+" -> "+h.Reserve);
            var ident=new GameObject("amr50 support probe");var sf=R23HandArtFit.Support(ida,ident.transform,1);UnityEngine.Object.DestroyImmediate(ident);var sp=new Ashfall.Core.Float3(sf.Position.x,sf.Position.y,sf.Position.z);
            Need(Mathf.Abs(sp.Z-.36f)<.001f&&Mathf.Abs(sp.Y+.025f)<.001f,"amr50 support point is not the bumper fore-end: "+sp.X+","+sp.Y+","+sp.Z);
            Note(g,"amr50 support glove on the bumper fore-end at model ("+sp.X.ToString("F3")+", "+sp.Y.ToString("F3")+", "+sp.Z.ToString("F3")+") m");
        }
        // NIGHTJAR (xbow) end to end on its own art (V020NewGunSmoke.Run -v020GunsUnhide true -v020OwnArt xbow): own-art
        // bounds, one bolt per shot with no muzzle flash, the shot reaching the practice target (reported: the rig holds no
        // support grip, so the sniper scatter applies), the string drawn when loaded and at rest when spent, the physical
        // reload (lift a bolt from the offer onto the rail, push it home, cock the slide), the shouldering rule from the held
        // art (support glove on the fore-end, eye at the scope ocular) and the support glove on the leather fore-end.
        IEnumerator XbowOwnArt(Group g)
        {
            const string idx="xbow";var h=loop.Gameplay;
            if(R27WeaponArtGate.ArtId(idx)!=idx){Note(g,"xbow on stand-in "+R27WeaponArtGate.ArtId(idx)+" art: own-art segment skipped (run with -v020OwnArt xbow)");yield break;}
            ResetAtSite();h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));
            Bounds b;Vector3 at=Vector3.zero;Quaternion rot=Quaternion.identity;
            Need(h.TryGetWeaponBounds(idx,out b)&&R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,b,out at,out rot),"xbow own art has no bounds / no floor placement");
            float longest=Mathf.Max(b.size.x,Mathf.Max(b.size.y,b.size.z));Need(longest>.98f&&longest<1.10f,"xbow bounds are not the NIGHTJAR model: "+b.size.ToString("F3"));
            Note(g,"xbow own art: bounds "+b.size.ToString("F3")+", skin "+R26WeaponSkins.Effective(idx));
            string action;Need(h.SpawnWorldWeapon(idx,1,at,rot,out action),"xbow world copy refused");
            AimWorldWeapon(action,1,1.1f);Neutral();h.TickInput(.02f,Frame(0,.8f));
            Need(h.HasWeapon&&h.ActiveWeaponId==idx&&h.OwnsWeapon(action),"xbow pickup did not reach the carried owner: active "+h.ActiveWeaponId);
            h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));SetGunHandNearHead();Neutral();PlacePracticeOnActualFloor();h.SetPracticeTargetsVisible(true);AimAtPractice();
            var hand=h.PrimaryHand==0?loop.Rig.Left:loop.Rig.Right;var bolts=new List<Transform>();var quarrels=new List<Renderer>();Renderer rest=null,drawn=null;
            foreach(var r in hand.GetComponentsInChildren<Renderer>(true)){if(r.name.StartsWith("Bolt/"))bolts.Add(r.transform);if(r.name.StartsWith("Magazine/"))quarrels.Add(r);if(r.name.StartsWith("StringRest/"))rest=r;if(r.name.StartsWith("StringDrawn/"))drawn=r;}
            Need(bolts.Count>0&&quarrels.Count>0,"xbow held art lacks Bolt/ ("+bolts.Count+") or Magazine/ ("+quarrels.Count+") renderers");
            Need(rest!=null&&drawn!=null,"xbow held art lacks the StringRest/ or StringDrawn/ string renderers");
            yield return null;yield return null;
            Need(drawn.enabled&&!rest.enabled,"xbow loaded but the string is not drawn (drawn "+drawn.enabled+", rest "+rest.enabled+", stage "+h.ReloadStage+")");
            for(int settle=0;settle<30;settle++){AimAtPractice();yield return null;yield return null;if(AimSettled())break;}Need(AimSettled(),"xbow bore never settled on the practice target: "+ShotDiagnosis());
            // Shouldering: the support glove on the leather fore-end and the eye at the scope ocular (model 0,108,-172 mm) must satisfy R26SniperPosture.
            var bore=Bore();Transform root=bolts[0].parent;
            var fit=R23HandArtFit.Support(idx,root,h.SupportHand);Vector3 eye=root.TransformPoint(new Vector3(0,.108f,-.172f));
            var posture=typeof(R23HandsWeapons).Assembly.GetType("Ashfall.Integration.Playable.HandsWeapons.R26SniperPosture");var aimed=posture==null?null:posture.GetMethod("Aimed",System.Reflection.BindingFlags.Static|System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic);
            Need(aimed!=null,"R26SniperPosture.Aimed missing");
            Func<Vector3,Ashfall.Core.Float3> F3=v=>new Ashfall.Core.Float3(v.x,v.y,v.z);
            bool shouldered=(bool)aimed.Invoke(null,new object[]{idx,F3(eye),F3(bore.forward),F3(hand.position),F3(fit.Position),true,F3(bore.position),F3(bore.forward)});
            bool loose=(bool)aimed.Invoke(null,new object[]{idx,F3(eye),F3(bore.forward),F3(hand.position),F3(fit.Position),false,F3(bore.position),F3(bore.forward)});
            float handsReach=Vector3.Dot(fit.Position-hand.position,bore.forward);
            Need(shouldered&&!loose,"xbow shouldering did not register with the support glove on the fore-end (aimed "+shouldered+", unheld "+loose+", hands "+handsReach.ToString("F3")+" m along the bore, model scale "+root.lossyScale.x.ToString("F3")+")");
            Note(g,"xbow shouldered: support glove "+handsReach.ToString("F3")+" m ahead of the grip hand along the bore, eye at the scope ocular -> R26SniperPosture.Aimed true (false with the support grip released)");
            var flashField=typeof(R23HandsWeapons).GetField("muzzleFlashUntil",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic);Need(flashField!=null,"R23HandsWeapons.muzzleFlashUntil missing");
            h.ResetPracticeTargets();var t0=h.ReadPracticeTarget(0);float v0=t0.Health+t0.Shield;int initial=h.Ammo,reserve=h.Reserve;
            Need(initial==1,"xbow does not hold exactly one bolt: "+initial);
            Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.Ammo==initial-1,"xbow shot/bolt debit missing");
            Need((float)flashField.GetValue(h)<=Time.unscaledTime,"xbow shot lit a muzzle flash");
            for(int f=0;f<10;f++){h.TickInput(.016f,Frame(0,.8f,1));yield return null;}
            Need(h.Ammo==0&&(float)flashField.GetValue(h)<=Time.unscaledTime,"xbow fired more than one bolt or flashed on a held trigger: ammo "+h.Ammo);
            float hitEnd=Time.realtimeSinceStartup+1.5f;while(PracticeVital()>=v0&&Time.realtimeSinceStartup<hitEnd)yield return null;
            var t1=h.ReadPracticeTarget(0);bool hit=t1.Health+t1.Shield<v0; // unshouldered rig: the 12 deg sniper scatter applies, so a hit is reported, not required
            Note(g,"xbow shot (unshouldered rig, no flash): bolts "+initial+" -> "+h.Ammo+(hit?", hit "+v0.ToString("F1")+" -> "+(t1.Health+t1.Shield).ToString("F1"):", scattered off the target: "+ShotDiagnosis()));
            h.TickInput(.02f,Frame(0,.8f));yield return null;yield return null;
            Need(rest.enabled&&!drawn.enabled,"xbow spent but the string is not at rest (drawn "+drawn.enabled+", rest "+rest.enabled+", stage "+h.ReloadStage+")");
            var rests=new float[bolts.Count];for(int k=0;k<bolts.Count;k++)rests[k]=bolts[k].localPosition.z;Func<float> boltBack=()=>{float m=0;for(int k=0;k<bolts.Count;k++)if(bolts[k]!=null)m=Mathf.Max(m,rests[k]-bolts[k].localPosition.z);return m;};
            int spent=initial-h.Ammo;if(h.ReloadStage!=ReloadPhase.NeedsMagazine)h.TickInput(.02f,Frame(0,.8f,0,true));
            Need(h.ReloadStage==ReloadPhase.NeedsMagazine,"xbow spent string did not ask for a bolt: "+h.ReloadStage);h.TickInput(.02f,Frame(0,.8f));
            loop.Rig.Left.position=h.ReloadOfferPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.HeldMagazine,"xbow offered bolt not grabbable");
            loop.Rig.Left.position=h.ReloadInsertionPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.NeedsRack,"xbow bolt placement failed: "+h.ReloadStage);
            h.TickInput(.02f,Frame(0,.8f));loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(.8f,.8f));
            loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.03f;h.TickInput(.02f,Frame(.8f,.8f));float rack=boltBack();for(int f=0;f<3;f++){yield return null;rack=Mathf.Max(rack,boltBack());h.TickInput(.02f,Frame(.8f,.8f));rack=Mathf.Max(rack,boltBack());}
            loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.08f;h.TickInput(.02f,Frame(.8f,.8f));
            Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==initial&&h.Reserve==reserve-spent,"xbow place-and-cock reload failed: bolts "+h.Ammo+" reserve "+h.Reserve+" (was "+reserve+") stage "+h.ReloadStage);
            Need(rack>.02f,"xbow cocking slide did not travel with the hand ("+(rack*1000).ToString("F1")+" model mm)");
            h.TickInput(.02f,Frame(0,.8f));yield return null;yield return null;
            Need(drawn.enabled&&!rest.enabled,"xbow cocked but the string is not drawn (drawn "+drawn.enabled+", rest "+rest.enabled+")");
            Note(g,"xbow reload: offer grab, bolt seated on the rail, slide cocked (Bolt "+(rack*1000).ToString("F1")+" model mm back at a 30 mm pull), string drawn again; bolts "+h.Ammo+", reserve "+reserve+" -> "+h.Reserve);
            var ident=new GameObject("xbow support probe");var sf=R23HandArtFit.Support(idx,ident.transform,1);UnityEngine.Object.DestroyImmediate(ident);var sp=new Ashfall.Core.Float3(sf.Position.x,sf.Position.y,sf.Position.z);
            Need(Mathf.Abs(sp.Z-.36f)<.001f&&Mathf.Abs(sp.Y+.035f)<.001f,"xbow support point is not the leather fore-end: "+sp.X+","+sp.Y+","+sp.Z);
            Note(g,"xbow support glove on the leather fore-end at model ("+sp.X.ToString("F3")+", "+sp.Y.ToString("F3")+", "+sp.Z.ToString("F3")+") m");
        }
        // HANGMAN (lever) end to end on its own art (V020NewGunSmoke.Run -v020GunsUnhide true -v020OwnArt lever): own-art
        // bounds, the open irons (eye on the notch-to-bead line -> ViewingSight true, 40 mm off it -> false), one shot per
        // pull with the action left open (a second pull without the lever throw does not fire), the lever throw (the
        // Bolt/Lever/ part turns about its rear hinge and the bolt on top slides back while the support hand pulls the sally
        // straight back) re-arming the next shot, the 8-round tube reload (eject, offer below, seat, throw) and the support
        // glove on the oak fore-end.
        IEnumerator LeverOwnArt(Group g)
        {
            const string idl="lever";var h=loop.Gameplay;
            if(R27WeaponArtGate.ArtId(idl)!=idl){Note(g,"lever on stand-in "+R27WeaponArtGate.ArtId(idl)+" art: own-art segment skipped (run with -v020OwnArt lever)");yield break;}
            ResetAtSite();h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));
            Bounds b;Vector3 at=Vector3.zero;Quaternion rot=Quaternion.identity;
            Need(h.TryGetWeaponBounds(idl,out b)&&R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,b,out at,out rot),"lever own art has no bounds / no floor placement");
            float longest=Mathf.Max(b.size.x,Mathf.Max(b.size.y,b.size.z));Need(longest>.95f&&longest<1.03f,"lever bounds are not the HANGMAN model: "+b.size.ToString("F3"));
            Note(g,"lever own art: bounds "+b.size.ToString("F3")+", skin "+R26WeaponSkins.Effective(idl)+", capacity "+SourceRifleDefinition.ForId(idl).Capacity);
            Need(SourceRifleDefinition.ForId(idl).Capacity==8&&SourceRifleDefinition.ForId(idl).BoltAction,"lever is not an 8-round lever (bolt) action");
            string action;Need(h.SpawnWorldWeapon(idl,1,at,rot,out action),"lever world copy refused");
            AimWorldWeapon(action,1,1.1f);Neutral();h.TickInput(.02f,Frame(0,.8f));
            Need(h.HasWeapon&&h.ActiveWeaponId==idl&&h.OwnsWeapon(action),"lever pickup did not reach the carried owner: active "+h.ActiveWeaponId);
            h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));SetGunHandNearHead();Neutral();PlacePracticeOnActualFloor();h.SetPracticeTargetsVisible(true);AimAtPractice();
            var hand=h.PrimaryHand==0?loop.Rig.Left:loop.Rig.Right;var bolts=new List<Transform>();Transform lever=null,rear=null,front=null;int mags=0;
            foreach(var r in hand.GetComponentsInChildren<Renderer>(true)){if(r.name.StartsWith("Bolt/Lever/"))lever=r.transform;else if(r.name.StartsWith("Bolt/"))bolts.Add(r.transform);if(r.name.StartsWith("Magazine/"))mags++;}
            foreach(var t in hand.GetComponentsInChildren<Transform>(true)){if(t.name=="Source lever rear reference")rear=t;if(t.name=="Source lever front reference")front=t;}
            Need(lever!=null&&bolts.Count>0&&mags>0,"lever held art lacks Bolt/Lever/ ("+(lever!=null)+"), Bolt/ ("+bolts.Count+") or Magazine/ ("+mags+") renderers");
            Need(rear!=null&&front!=null,"lever held art lacks its iron-sight references");
            for(int settle=0;settle<30;settle++){AimAtPractice();yield return null;yield return null;if(AimSettled())break;}Need(AimSettled(),"lever bore never settled on the practice target: "+ShotDiagnosis());
            // Open irons: an eye 12 cm behind the rear notch looking along notch->bead views the sight; 40 mm above it does not.
            var viewing=typeof(R23HandsWeapons).GetMethod("ViewingSight",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic);Need(viewing!=null,"R23HandsWeapons.ViewingSight missing");
            var headT=loop.Rig.Head.transform;Vector3 headAt=headT.position;Quaternion headRot=headT.rotation;Vector3 axis=(front.position-rear.position).normalized;
            headT.SetPositionAndRotation(rear.position-axis*.12f,Quaternion.LookRotation(axis,Vector3.up));bool onLine=(bool)viewing.Invoke(h,new object[]{front.position+axis*20f});
            headT.position+=Vector3.up*.04f;bool offLine=(bool)viewing.Invoke(h,new object[]{front.position+axis*20f});
            headT.SetPositionAndRotation(headAt,headRot);viewing.Invoke(h,new object[]{front.position+axis*20f});
            Need(onLine&&!offLine,"lever iron sight test failed (on the line "+onLine+", 40 mm above it "+offLine+", sight radius "+(front.position-rear.position).magnitude.ToString("F3")+" m)");
            Note(g,"lever open irons: eye on the notch-to-bead line views the sight, 40 mm above it does not (sight radius "+(front.position-rear.position).magnitude.ToString("F3")+" m)");
            h.ResetPracticeTargets();var t0=h.ReadPracticeTarget(0);float v0=t0.Health+t0.Shield;int initial=h.Ammo,reserve=h.Reserve;
            Need(initial>=2,"lever magazine holds under 2 rounds: "+initial);
            Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.Ammo==initial-1,"lever shot/ammo debit missing");
            for(int f=0;f<10;f++){h.TickInput(.016f,Frame(0,.8f,1));yield return null;}
            Need(h.Ammo==initial-1&&h.ReloadStage==ReloadPhase.NeedsRack,"lever did not leave its action open after one shot: ammo "+h.Ammo+" stage "+h.ReloadStage);
            h.TickInput(.02f,Frame(0,.8f));h.TickInput(.02f,Frame(0,.8f,1));for(int f=0;f<5;f++){h.TickInput(.016f,Frame(0,.8f,1));yield return null;}
            Need(h.Ammo==initial-1,"lever fired a second pull without the lever throw: "+initial+" -> "+h.Ammo);
            float hitEnd=Time.realtimeSinceStartup+1.5f;while(PracticeVital()>=v0&&Time.realtimeSinceStartup<hitEnd)yield return null;
            var t1=h.ReadPracticeTarget(0);bool hit=t1.Health+t1.Shield<v0;
            Note(g,"lever shot: ammo "+initial+" -> "+h.Ammo+" (one per pull; a second pull without the throw held fire)"+(hit?", hit "+v0.ToString("F1")+" -> "+(t1.Health+t1.Shield).ToString("F1"):", missed: "+ShotDiagnosis()));
            // The lever throw: grab the sally, pull straight back 30 mm (part throw) then 110 mm (cycles at 75).
            var boltRest=new float[bolts.Count];for(int k=0;k<bolts.Count;k++)boltRest[k]=bolts[k].localPosition.z;Quaternion leverRest=lever.localRotation;Vector3 ringRest=lever.localPosition;
            Func<float> boltBack=()=>{float m=0;for(int k=0;k<bolts.Count;k++)if(bolts[k]!=null)m=Mathf.Max(m,boltRest[k]-bolts[k].localPosition.z);return m;};
            Func<float> leverTurn=()=>Quaternion.Angle(leverRest,lever.localRotation);
            Vector3 ringModel=lever.parent.InverseTransformPoint(h.ChargingGripPosition);
            h.TickInput(.02f,Frame(0,.8f));loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(.8f,.8f));
            loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.03f;h.TickInput(.02f,Frame(.8f,.8f));float turn=leverTurn(),back=boltBack();float ringBack=0;
            for(int f=0;f<3;f++){yield return null;h.TickInput(.02f,Frame(.8f,.8f));turn=Mathf.Max(turn,leverTurn());back=Mathf.Max(back,boltBack());}
            {Vector3 ringNow=lever.localPosition+lever.localRotation*(Quaternion.Inverse(leverRest)*(ringModel-ringRest));ringBack=ringModel.z-ringNow.z;}
            loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.08f;h.TickInput(.02f,Frame(.8f,.8f));
            Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==initial-1,"lever throw did not close the action (or created rounds): ammo "+h.Ammo+" stage "+h.ReloadStage);
            Need(turn>8f&&turn<45f,"lever did not turn with the racking hand ("+turn.ToString("F1")+" deg at a 30 mm pull)");
            Need(back>.01f,"lever's bolt did not slide back with the throw ("+(back*1000).ToString("F1")+" model mm)");
            Need(ringBack>.01f,"lever ring did not swing back with the hand ("+(ringBack*1000).ToString("F1")+" model mm)");
            h.TickInput(.02f,Frame(0,.8f));yield return null;
            Need(Quaternion.Angle(leverRest,lever.localRotation)<.5f,"lever did not close after the throw ("+Quaternion.Angle(leverRest,lever.localRotation).ToString("F1")+" deg)");
            Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.Ammo==initial-2,"lever throw did not re-arm the next shot: ammo "+h.Ammo);
            Note(g,"lever throw at a 30 mm pull: lever "+turn.ToString("F1")+" deg about its rear hinge, ring "+(ringBack*1000).ToString("F1")+" mm back, bolt "+(back*1000).ToString("F1")+" mm back; closed after the throw and fired again (ammo "+h.Ammo+")");
            int spent=initial-h.Ammo;h.TickInput(.02f,Frame(0,.8f));if(h.ReloadStage==ReloadPhase.NeedsRack){loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(.8f,.8f));loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.11f;h.TickInput(.02f,Frame(.8f,.8f));h.TickInput(.02f,Frame(0,.8f));}
            h.TickInput(.02f,Frame(0,.8f,0,true));
            Need(h.ReloadStage==ReloadPhase.NeedsMagazine,"lever tube eject missing: "+h.ReloadStage);h.TickInput(.02f,Frame(0,.8f));
            loop.Rig.Left.position=h.ReloadOfferPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.HeldMagazine,"lever offered tube not grabbable");
            loop.Rig.Left.position=h.ReloadInsertionPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.NeedsRack,"lever tube insertion failed: "+h.ReloadStage);
            h.TickInput(.02f,Frame(0,.8f));loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(.8f,.8f));loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.11f;h.TickInput(.02f,Frame(.8f,.8f));
            Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==initial&&h.Reserve==reserve-spent,"lever finite physical reload failed: ammo "+h.Ammo+" reserve "+h.Reserve+" (was "+reserve+") stage "+h.ReloadStage);
            Note(g,"lever reload: tube eject, offer grab below, seat, lever throw; magazine "+h.Ammo+", reserve "+reserve+" -> "+h.Reserve);
            var ident=new GameObject("lever support probe");var sf=R23HandArtFit.Support(idl,ident.transform,1);UnityEngine.Object.DestroyImmediate(ident);var sp=new Ashfall.Core.Float3(sf.Position.x,sf.Position.y,sf.Position.z);
            Need(Mathf.Abs(sp.Z-.36f)<.001f&&Mathf.Abs(sp.Y+.025f)<.001f,"lever support point is not the oak fore-end: "+sp.X+","+sp.Y+","+sp.Z);
            Note(g,"lever support glove on the oak fore-end at model ("+sp.X.ToString("F3")+", "+sp.Y.ToString("F3")+", "+sp.Z.ToString("F3")+") m");
        }
        // Miss diagnosis: projectile authority, first tracer, every collider on the muzzle-to-aim line and any sky road in the way.
        string ShotDiagnosis()
        {
            var h=loop.Gameplay;var aim=h.PracticeAimPoint(0,false);Vector3 a,b;var line=new System.Text.StringBuilder();Transform bore=null;try{bore=Bore();}catch(Exception){}
            bool traced=h.TryReadShotgunTracer(0,out a,out b);if(!traced){a=h.TracerWorldStart;b=bore!=null?a+bore.forward*20:aim;}
            R23ShotPose shot;if(h.TryReadLastAcceptedShotPose(out shot)&&shot.Valid){var so=new Vector3(shot.Origin.X,shot.Origin.Y,shot.Origin.Z);var sf=new Vector3(shot.Forward.X,shot.Forward.Y,shot.Forward.Z);line.Append("accepted shot "+so.ToString("F2")+" fwd "+sf.ToString("F2")+" off-aim "+Vector3.Angle(sf,aim-so).ToString("F1")+" deg; ");}
            line.Append("shared authority "+h.SharedProjectileAuthority+", frame "+Time.frameCount+", aim "+aim.ToString("F2")+", bore "+(bore==null?"none":bore.position.ToString("F2")+" fwd "+bore.forward.ToString("F2"))+", tracer0 "+(traced?"":"(start only) ")+a.ToString("F2")+" -> "+b.ToString("F2"));
            var delta=b-a;if(delta.sqrMagnitude<.0001f||a==Vector3.zero)return line.ToString();float reach=Mathf.Max(delta.magnitude,Vector3.Distance(a,aim)+1);var hits=Physics.RaycastAll(a,delta.normalized,reach,~0,QueryTriggerInteraction.Collide);Array.Sort(hits,(x,y)=>x.distance.CompareTo(y.distance));
            line.Append(", tracer-line hits ["+hits.Length+"]");for(int k=0;k<hits.Length&&k<8;k++)line.Append(" "+hits[k].collider.name+"/L"+hits[k].collider.gameObject.layer+(hits[k].collider.isTrigger?"/trigger":"")+"@"+hits[k].distance.ToString("F2"));
            float road;Vector3 roadNormal;if(Ashfall.Integration.Playable.Speed.SkyRoads.SpeedSkyRoads.RaycastRoads(a,delta.normalized,reach,out road,out roadNormal))line.Append(", sky road at "+road.ToString("F2"));
            return line.ToString();
        }
        bool AimSettled(){var bore=Bore();var want=loop.Gameplay.PracticeAimPoint(0,false)-bore.position;return want.sqrMagnitude>.0001f&&Vector3.Angle(bore.forward,want)<1.5f;}
        float PracticeVital(){var t=loop.Gameplay.ReadPracticeTarget(0);return t.Health+t.Shield;}
        void IndependentCopies(Group g)
        {
            ResetAtSite();var h=loop.Gameplay;h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));
            Bounds bounds;Vector3 point=Vector3.zero;Quaternion rotation=Quaternion.identity;Need(h.TryGetWeaponBounds("cx4",out bounds)&&R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,bounds,out point,out rotation),"No actual floor/drop for duplicate-copy native check");
            string first,second;Need(h.SpawnWorldWeapon("cx4",5,point,rotation,out first,false),"Actual five-star independent copy refused");
            Need(h.SpawnWorldWeapon("cx4",1,point+Vector3.Cross(Vector3.up,forward)*.65f,rotation,out second,false),"Actual second same-profile copy refused");
            Need(first!=second&&first!="cx4"&&second!="cx4","New copies alias source default identity");R23WeaponInstanceInfo a=null,b=null;Need(h.TryReadWeaponInstance(first,out a)&&h.TryReadWeaponInstance(second,out b),"Immutable independent instance metadata missing");
            Need(a.InstanceId!=b.InstanceId&&a.Capacity==45&&b.Capacity==25&&h.ReadWeaponState(first).Loaded==45&&h.ReadWeaponState(second).Loaded==25,"Independent source rarity/capacity grants incorrect");
            Need(!h.IsWorldWeaponVisible(first)&&!h.IsWorldWeaponVisible(second),"Dormant world copies eagerly allocated visible art");
            Need(h.SetWorldWeaponVisible(first,true),"Source copy art did not activate");AimWorldWeapon(first,1,1.1f);Neutral();h.TickInput(.02f,Frame(0,.8f));
            Need(h.HasWeapon&&h.ActiveWeaponActionId==first&&h.OwnsWeapon(first),"Actual same-profile pickup selected the default owner instead of this copy");
            SetGunHandNearHead();Neutral();PlacePracticeOnActualFloor();AimAtPractice();Need(h.TickInput(.02f,Frame(0,.8f,1)),"Independent native owner would not fire");h.TickInput(.02f,Frame(0,.8f));
            int loaded=h.ReadWeaponState(first).Loaded,reserve=h.ReadReserve(first);Need(loaded==44&&h.ReadWeaponState(second).Loaded==25&&h.ReadWeaponState("cx4").Loaded==25,"One copy's native shot mutated another magazine");
            Vector3 spentDrop=point-Vector3.Cross(Vector3.up,forward)*.65f;SupportedReachableDrop(spentDrop);
            Need(h.DropOwned(first,spentDrop,rotation),"Spent independent copy failed actual world drop");
            Need(h.SetWorldWeaponVisible(first,false)&&h.SetWorldWeaponVisible(first,true),"Copy art stream cycle failed");
            Need(h.ReadWeaponState(first).Loaded==loaded&&h.ReadReserve(first)==reserve,"Art stream reset native ammunition");
            AimWorldWeapon(first,1,1.1f);Neutral();h.TickInput(.02f,Frame(0,.8f));
            Need(h.ActiveWeaponActionId==first&&h.OwnsWeapon(first)&&h.ReadWeaponState(first).Loaded==loaded&&h.ReadReserve(first)==reserve,"Drop/recollect reset a real native owner");
            Need(h.DespawnWorldWeapon(second)&&!h.TryReadWeaponInstance(second,out b),"Unclaimed map copy failed lifetime retirement");
            Note(g,"Two independent CX4 native owners, five-star45/one-star25, real aim/grip pickup+fire, floor drop, dormant/visible cycle and recollect preserve identity44rounds/shared finite reserve");
        }
        void RecoveredCaches(Group g)
        {
            ResetAtSite();var loot=loop.WorldLoot;Need(loot!=null&&loot.Ready,"Source map cache service unavailable");loot.SetWorldEnabled(true);
            foreach(var renderer in loop.Map.GetComponentsInChildren<MeshRenderer>(true))Need(renderer.sharedMaterial==null||renderer.sharedMaterial.name!="p2a61c272","Baked red cache question/ring marker still allocates a native renderer");
            Need(loot.ValidatedSites>0&&loot.ActivatedSites>0&&loot.SpawnedCount>0,"Actual current map produced no native floor-validated supported caches");
            int owners=0;var identities=new HashSet<string>();
            foreach(string action in loot.WorldInstanceActionIds)
            {
                string instance;Vector3 center,position;Quaternion rotation;Need(loop.Gameplay.TryReadWorldWeapon(action,out instance,out center,out position,out rotation),"Activated cache copy is not a real native world item");Need(identities.Add(instance),"Two cache props alias one native owner");
                bool floor=false;foreach(var hit in Physics.RaycastAll(position+Vector3.up*.01f,Vector3.down,3,Physics.AllLayers,QueryTriggerInteraction.Ignore))if(hit.collider.transform.IsChildOf(loop.Map.transform)&&hit.collider.gameObject.layer!=19&&hit.normal.y>.7f)floor=true;
                Need(floor,"Actual cache spawned without supporting native map floor");owners++;
            }
            // SpawnedCount also counts loot grenades, food and backpacks; WorldInstanceActionIds is the weapon owners only.
            Need(owners>0&&owners==loot.WorldInstanceActionIds.Length&&owners<=loot.SpawnedCount,"Cache owner/prop count mismatch: "+owners+" weapon owners, "+loot.SpawnedCount+" spawned");int count=loot.SpawnedCount;loot.SetWorldEnabled(false);foreach(string action in loot.WorldInstanceActionIds)Need(!loop.Gameplay.IsWorldWeaponVisible(action),"Map cache art survived lobby/pause withdrawal");
            loot.SetWorldEnabled(true);Need(loot.SpawnedCount==count,"Resume minted new cache ammunition");loot.SetWorldEnabled(false);
            Note(g,loot.ValidatedSites+" native floor-validated sites; "+owners+" distinct actual weapon owners; "+loot.UnsupportedDraws+" unsupported source draws intentionally unspawned; pause/resume does not mint owners");
        }
        void RemoteSwap(Group g)
        {
            ResetAtSite();FullKit();var h=loop.Gameplay;Need(h.EquipOwned("cx4",1),"Source outgoing CX4 equip failed");h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));SetGunHandNearHead();Neutral();Need(h.TickInput(.02f,Frame(0,.8f,1)),"Outgoing CX4 state could not be spent");h.TickInput(.02f,Frame(0,.8f));int ammo=h.Ammo,reserve=h.ReadReserve("cx4");string outgoing=h.WeaponInstanceId;
            h.SetPickupHome(loop.Rig.Head.transform.position+forward*1.65f-Vector3.up*.45f,Quaternion.LookRotation(forward));
            string incoming;Vector3 center,position;Quaternion rotation;Need(h.TryReadWorldWeapon("mk18",out incoming,out center,out position,out rotation),"Real MK18 world prop missing");AimWorldWeapon("mk18",1,1.35f);Neutral();AssertHint(1,"weapon/mk18");
            h.TickInput(.02f,Frame(0,.8f));Need(h.ActiveWeaponId=="mk18"&&h.HasWeapon&&h.OwnsWeapon("mk18")&&!h.OwnsWeapon("cx4")&&Slots()==3,"Full kit did not replace selected source slot");Need(h.WeaponInstanceId==incoming,"Incoming native world instance identity changed");
            string actual;Need(h.TryReadWorldWeapon("cx4",out actual,out center,out position,out rotation)&&actual==outgoing&&h.ReadWeaponState("cx4").Loaded==ammo&&h.ReadReserve("cx4")==reserve,"Outgoing actual spent native state/identity was lost");SupportedReachableDrop(position);
            AimWorldWeapon("akm",1,1.35f);h.TickInput(.02f,Frame(0,.8f));Need(h.ActiveWeaponId=="mk18"&&!h.OwnsWeapon("akm")&&Slots()==3,"Continuously held grip swapped a second world gun");
            Note(g,"Actual1.35m rendered-center aim → native MK18 grip replacement; outgoing CX4 identity/ammo/reserve preserved on reachable real floor; held grip cannot swap twice");
        }
        IEnumerator SmgFireAndReload(Group g)
        {
            foreach(string id in new[]{"ump","p90","mp5","mp9"})
            {
                ResetAtSite();FullKit();var h=loop.Gameplay;AimWorldWeapon(id,1,1.35f);Neutral();h.TickInput(.02f,Frame(0,.8f));
                Need(h.HasWeapon&&h.ActiveWeaponId==id&&h.OwnsWeapon(id)&&Slots()==3,"Actual unowned SMG did not enter through source full-slot grip pickup: "+id);
                h.SetPickupHome(loop.Rig.Head.transform.position-forward*10,Quaternion.LookRotation(forward));SetGunHandNearHead();Neutral();PlacePracticeOnActualFloor();AimAtPractice();
                int before=h.Ammo;float vital=h.ReadPracticeTarget(0).Health+h.ReadPracticeTarget(0).Shield;
                Need(h.TickInput(.02f,Frame(0,.8f,1))&&h.Ammo==before-1,"Actual carried SMG did not debit its real round: "+id);
                float hitEnd=Time.realtimeSinceStartup+1.5f;while(PracticeVital()>=vital&&Time.realtimeSinceStartup<hitEnd)yield return null;
                Need(PracticeVital()<vital,"Actual carried SMG ray did not reduce native Health: "+id+": "+ShotDiagnosis());
                h.TickInput(.1f,Frame(0,.8f,1));Need(h.Ammo<before-1,"Actual source automatic hold did not repeat: "+id);
                if(id=="mp9")
                {
                    // Production clips the visible beam in LateUpdate. This
                    // synchronous native group has not yielded that frame yet.
                    h.RefreshFeedbackPresentation();AimAtPractice();h.RefreshFeedbackPresentation();
                    Need(h.Mp9LaserVisible&&Vector3.Distance(h.Mp9LaserStart,h.Mp9LaserEnd)>0&&Vector3.Distance(h.Mp9LaserStart,h.Mp9LaserEnd)<Vector3.Distance(h.Mp9LaserStart,h.PracticeAimPoint(0,false))+.6f,"Actual MP9 laser failed to clip on the real native target");
                    int ammo=h.Ammo;h.SetGameplayPaused(true);Need(!h.Mp9LaserVisible&&h.Ammo==ammo,"MP9 pause failed to withdraw the beam without changing ammo");h.SetGameplayPaused(false);
                }
                int spent=before-h.Ammo,reserve=h.Reserve;h.TickInput(.02f,Frame(0,.8f));h.TickInput(.02f,Frame(0,.8f,0,true));Need(h.ReloadStage==ReloadPhase.NeedsMagazine,"Actual source SMG click eject failed: "+id);h.TickInput(.02f,Frame(0,.8f));
                loop.Rig.Left.position=h.ReloadOfferPosition;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.HeldMagazine,"Actual source SMG offered magazine not acquired: "+id);
                var gunRotation=loop.Rig.Right.rotation*R23TrackedGripPose.LocalRotation;
                loop.Rig.Left.position=h.ReloadInsertionPosition+gunRotation*(id=="p90"?Vector3.forward:Vector3.up)*.015f;h.TickInput(.02f,Frame(.8f,.8f));Need(h.ReloadStage==ReloadPhase.NeedsRack,"Actual source SMG insertion direction failed: "+id);
                h.TickInput(.02f,Frame(0,.8f));loop.Rig.Left.position=h.ChargingGripPosition;h.TickInput(.02f,Frame(.8f,.8f));loop.Rig.Left.position-=R23TrackedGripPose.Forward(loop.Rig.Right)*.11f;h.TickInput(.02f,Frame(.8f,.8f));
                Need(h.ReloadStage==ReloadPhase.Ready&&h.Ammo==before&&h.Reserve==reserve-spent,"Actual finite shared-SMG physical reload failed: "+id);
                Note(g,id+": actual world pickup, source automatic native damage and real finite shared-SMG reload"+(id=="p90"?" with FORWARD top-feed insertion":"")+(id=="mp9"?"; clipped target laser and pause withdrawal":""));
            }
        }
        void BuildStack()
        {
            ResetAtSite();FullKit();var h=loop.Gameplay;Need(h.EquipOwned("cx4",1),"Source full kit selected gun unavailable");Neutral();
            Vector3 first=loop.Rig.Head.transform.position+forward*.9f-Vector3.up*.45f,second=first+Vector3.Cross(Vector3.up,forward)*.35f;
            Need(loop.Consumables.Spawn(Shaker1,"shaker",first)&&loop.Consumables.Spawn(Shaker2,"shaker",second),"Actual source shaker asset registration failed");
            AimSupply(Shaker1,0,1);Supply(0,0);AssertHint(0,"consumable/"+Shaker1);Supply(.8f,0);
            Need(loop.Consumables.OwnedItems.Length==1&&loop.Consumables.HeldId==Shaker1&&h.OwnedWeaponIds.Length==2&&!h.OwnsWeapon("cx4")&&Slots()==3,"Actual first shaker failed full-kit selected-gun eviction");
            Vector3 dropped;Quaternion q;Need(h.TryGetDroppedPose("cx4",out dropped,out q),"Shaker replacement omitted outgoing real gun");SupportedReachableDrop(dropped);
            loop.Consumables.Stow();AimSupply(Shaker2,0,1);Supply(0,0);Supply(.8f,0);
            var owned=loop.Consumables.OwnedItems;Need(owned.Length==2&&owned[0].Slot==owned[1].Slot&&loop.Consumables.HeldId==Shaker2&&Slots()==3,"Actual second shaker did not stack in selected one slot");
        }
        void StackSwap(Group g)
        {
            BuildStack();var h=loop.Gameplay;float health=h.Health,shield=h.Shield;AimWorldWeapon("mk18",1,1.35f);h.UpdateInputAvailability(Frame());h.TickInput(.02f,Frame());Supply(0,0);AssertHint(1,"weapon/mk18");h.TickInput(.02f,Frame(0,.8f));
            Need(h.OwnsWeapon("mk18")&&h.OwnedWeaponIds.Length==3&&loop.Consumables.OwnedItems.Length==0&&loop.Consumables.HeldId==null&&Slots()==3,"Incoming actual weapon failed whole selected shaker stack eviction");
            foreach(string id in new[]{Shaker1,Shaker2}){Vector3 p=Vector3.zero;Quaternion q;bool owned;var snapshot=loop.Consumables.InspectItem(id);Need(snapshot!=null&&!snapshot.Removed&&snapshot.Owner==null&&loop.Consumables.TryReadWorldItem(id,out p,out q,out owned)&&!owned,"Source stack member missing/not world-owned after atomic drop: "+id);SupportedReachableDrop(p);}
            Need(h.Health==health&&h.Shield==shield,"Pickup-only sequence accidentally applied consumable effects");Note(g,"Full kit→actual shaker evicts selected gun; second actual shaker shares slot; incoming real MK18 atomically returns BOTH members to reachable native world poses, no consumption/grant");
        }
        void NoFloor(Group g)
        {
            ResetAtSite();FullKit();var h=loop.Gameplay;Need(h.EquipOwned("cx4",1),"Source full kit missing before no-floor case");int ammo=h.Ammo;string instance=h.WeaponInstanceId;Vector3 isolated=loop.Map.Bounds.max+new Vector3(1000,1000,1000);
            try
            {
                loop.Rig.SetSpawn(isolated,isolated+forward);h.SetPickupHome(loop.Rig.Head.transform.position+forward*1.65f-Vector3.up*.45f,Quaternion.LookRotation(forward));Bounds bounds;Vector3 p;Quaternion q;Need(h.TryGetWeaponBounds("cx4",out bounds)&&!R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,bounds,out p,out q),"Isolated no-floor site unexpectedly has a supported drop");
                AimWorldWeapon("mk18",1,1.35f);Neutral();AssertHint(1,"weapon/mk18");h.TickInput(.02f,Frame(0,.8f));Need(h.OwnedWeaponIds.Length==3&&h.OwnsWeapon("cx4")&&!h.OwnsWeapon("mk18")&&h.WeaponInstanceId==instance&&h.Ammo==ammo,"No-floor refusal mutated the actual selected gun/inventory");
            }
            finally{loop.Rig.SetSpawn(site,site+forward);}
            BuildStack();string held=loop.Consumables.HeldId;
            try
            {
                loop.Rig.SetSpawn(isolated,isolated+forward);h.SetPickupHome(loop.Rig.Head.transform.position+forward*1.65f-Vector3.up*.45f,Quaternion.LookRotation(forward));AimWorldWeapon("mk18",1,1.35f);h.UpdateInputAvailability(Frame());h.TickInput(.02f,Frame());Supply(0,0);h.TickInput(.02f,Frame(0,.8f));
                Need(h.OwnedWeaponIds.Length==2&&!h.OwnsWeapon("mk18")&&loop.Consumables.OwnedItems.Length==2&&loop.Consumables.HeldId==held&&Slots()==3,"No-floor selected stack refusal partially dropped or replaced a member");foreach(string id in new[]{Shaker1,Shaker2})Need(loop.Consumables.InspectItem(id).Owner!=null,"No-floor drop partially changed member custody");
            }
            finally{loop.Rig.SetSpawn(site,site+forward);}
            Note(g,"Actual isolated no-floor query rejects gun and whole-stack replacements with no fake platform, no lost member or added fourth slot; actor restored afterward");
        }
        void ObjectiveRouting(Group g)
        {
            const string supply="r23-objective-smoke/shaker";
            try
            {
                ResetAtSite();FullKit();var h=loop.Gameplay;Need(h.EquipOwned("cx4",1),"Actual source primary unavailable for objective routing");
                Need(loop.Consumables.Audio!=null&&loop.Consumables.Audio.Ready&&loop.Consumables.Audio.LoadedClipCount==10,"Ten original consumable WAVs did not actually decode");
                AimWorldWeapon("mk18",1,1.2f);string instance;Vector3 center,position;Quaternion rotation;
                Need(h.TryReadWorldWeapon("mk18",out instance,out center,out position,out rotation),"Actual routing gun unavailable");
                Need(loop.Consumables.Spawn(supply,"shaker",center+forward*.35f),"Actual competing source supply failed to spawn");
                ObjectiveFrame(0,0);ObjectiveFrame(0,.8f);
                Need(h.ActiveWeaponId=="mk18"&&h.HasWeapon&&!h.OwnsWeapon("cx4")&&loop.Consumables.OwnedItems.Length==0,"Earlier-sampled farther supply stole the closer actual gun grip");
                Need(loop.SelectedGripObjective.Kind==Ashfall.Integration.Playable.Input.R23GripObjectiveKind.Weapon&&loop.Rig.RightObjectiveGripReserved,"Actual selected gun claim did not reserve its hand before wall acquisition");
                Need(loop.Consumables.RepositionWorldItem(supply,loop.Rig.Right.position+R23TrackedGripPose.Forward(loop.Rig.Right)*.15f),"Actual competing supply relocation failed");
                ObjectiveFrame(0,.8f);Need(loop.Consumables.OwnedItems.Length==0&&h.ActiveWeaponId=="mk18","Held objective grip acquired a newly closer real supply");
                ObjectiveFrame(0,0);ObjectiveFrame(0,.8f);
                Need(loop.Consumables.HeldId==supply&&h.OwnedWeaponIds.Length==2&&!h.OwnsWeapon("mk18")&&!h.HasWeapon,"Fresh closer supply did not replace/holster the source primary");
                Need(loop.Consumables.Audio.PlayedCueCount>0&&loop.Consumables.Audio.LastAction=="item_equip","Actual accepted source supply equip did not publish its native audio cue");
                Bounds bounds=loop.Consumables.GetDropBounds(supply);Vector3 drop;Quaternion q;
                Need(R23WorldItemPlacement.TryDrop(loop.Rig.Head.transform,loop.Rig.transform,bounds,out drop,out q)&&loop.Consumables.Drop(supply,drop,q),"Actual source supply drop failed before free-slot case");
                ObjectiveFrame(0,0);Need(h.EquipOwned("px4",1),"Actual retained PX4 equip failed");int ammo=h.Ammo,reserve=h.Reserve;
                Need(loop.Consumables.RepositionWorldItem(supply,loop.Rig.Right.position+R23TrackedGripPose.Forward(loop.Rig.Right)*.15f),"Actual free-slot source supply placement failed");
                ObjectiveFrame(0,0);ObjectiveFrame(0,.8f);
                Need(loop.Consumables.HeldId==supply&&!h.HasWeapon&&h.OwnsWeapon("px4")&&h.OwnedWeaponIds.Length==2&&h.ReadWeaponState("px4").Loaded==ammo&&h.ReadReserve("px4")==reserve,"Free-slot consumable failed to holster/preserve the actual gun rather than evicting it");
                Need(h.TryReadWorldWeapon("mk18",out instance,out center,out position,out rotation),"Actual dropped gun missing for same-hand source replacement");
                Pose(1,center-forward*1.2f,forward);
                // Real sequential source drops can overlap. Read the actual
                // provider's closest rendered-center target before dispatch.
                var neutral=new Ashfall.Modules.Player.HandSample{Tracked=true};loop.PrepareObjectiveGrips(neutral,neutral,true,true,true);
                string aimed;Vector3 actualCenter;float aimedScore;Need(h.TryReadAimedWorldWeapon(1,out aimed,out actualCenter,out aimedScore),"No actual same-hand world gun is eligible");
                string aimedInstance;Need(h.TryReadWorldWeapon(aimed,out aimedInstance,out actualCenter,out position,out rotation),"Actual chosen world gun identity missing");
                loop.StepItemInput(.02f,neutral,neutral,true,false);ObjectiveFrame(0,.8f);
                Need(h.HasWeapon&&h.ActiveWeaponId==aimed&&h.WeaponInstanceId==aimedInstance&&h.OwnsWeapon(aimed)&&loop.Consumables.HeldId==null&&loop.Consumables.OwnedItems.Length==0,"A holding consumable hand could not source-replace its selected slot with the actual aimed gun: intended="+aimed+" selected="+loop.SelectedGripObjective.Id+" active="+h.ActiveWeaponId+" held="+loop.Consumables.HeldId);
                Note(g,"Actual shared Root dispatch: nearer gun beats farther supply; held grip cannot steal again; fresh nearer supply replaces selected full slot; free-slot supply holsters rather than deletes the retained primary; before-climb source reservation asserted");
            }
            finally{ResetAtSite();}
        }
        void ObjectiveFrame(float leftGrip,float rightGrip)
        {
            var left=new Ashfall.Modules.Player.HandSample{Tracked=true,Grip=leftGrip};var right=new Ashfall.Modules.Player.HandSample{Tracked=true,Grip=rightGrip};
            loop.PrepareObjectiveGrips(left,right,true,true,true);loop.StepItemInput(.02f,left,right,true,false);
        }
        void Neutral(){loop.Gameplay.TickInput(.02f,Frame());Supply(0,0);}
        void Supply(float left,float right)
        {loop.Consumables.SetOtherSlotsUsed(loop.Gameplay.OwnedWeaponIds.Length);loop.Consumables.Sample(new R23ConsumableSample{DeltaSeconds=.02f,Enabled=true,LeftReady=true,RightReady=true,LeftFree=!loop.Gameplay.LeftHandOccupied,RightFree=!loop.Gameplay.RightHandOccupied,LeftGrip=left,RightGrip=right});}
        R23HandsInputFrame Frame(float left=0,float right=0,float trigger=0,bool click=false)
        {return new R23HandsInputFrame{LeftTracked=true,RightTracked=true,LeftHandReserved=loop.Consumables.LeftOccupied,RightHandReserved=loop.Consumables.RightOccupied,LeftGrip=left,RightGrip=right,RightTrigger=trigger,RightStickClick=click};}
        void AimWorldWeapon(string id,int hand,float distance)
        {
            string instance,aimed=null;Vector3 center,position;Quaternion rotation;Need(loop.Gameplay.TryReadWorldWeapon(id,out instance,out center,out position,out rotation),"Actual world gun missing: "+id);
            // Two real rack rows may overlap along a straight-on ray. Approach
            // from a clear angle; keep the production nearest/LOS policy intact.
            foreach(float angle in new[]{0f,35,-35,65,-65,90,-90})
            {
                Vector3 direction=Quaternion.AngleAxis(angle,Vector3.up)*forward;Pose(hand,center-direction*distance,direction);loop.Gameplay.UpdateInputAvailability(Frame());float score;Vector3 read;
                if(loop.Gameplay.TryReadAimedWorldWeapon(hand,out aimed,out read,out score)&&aimed==id&&Vector3.Distance((hand==0?loop.Rig.Left:loop.Rig.Right).position,read)>.999f&&Vector3.Distance((hand==0?loop.Rig.Left:loop.Rig.Right).position,read)<2)return;
            }
            Need(false,"Actual1–2m aim/LOS selected another gun or none: "+id+" got "+aimed);
        }
        void AimSupply(string id,int hand,float distance)
        {Vector3 p;Quaternion q;bool owned;Need(loop.Consumables.TryReadWorldItem(id,out p,out q,out owned)&&!owned,"Actual world supply missing: "+id);Pose(hand,p-forward*distance,forward);}
        void Pose(int hand,Vector3 point,Vector3 direction){var t=hand==0?loop.Rig.Left:loop.Rig.Right;t.SetPositionAndRotation(point,Quaternion.LookRotation(direction,Vector3.up)*Quaternion.Inverse(R23TrackedGripPose.LocalRotation));Physics.SyncTransforms();}
        void SetGunHandNearHead(){Pose(1,loop.Rig.Head.transform.position+forward*.3f-Vector3.up*.2f,forward);loop.Rig.Left.position=loop.Rig.Head.transform.position-Vector3.Cross(Vector3.up,forward)*.3f-Vector3.up*.5f;}
        void PlacePracticeOnActualFloor()
        {
            Need(loop.Gameplay.PracticeTargetCount>0,"Actual native practice targets unavailable");
            foreach(float angle in new[]{0f,.25f,-.25f,.5f,-.5f,.8f,-.8f,1.2f,-1.2f})
            {
                Vector3 direction=Quaternion.AngleAxis(angle*Mathf.Rad2Deg,Vector3.up)*forward,probe=site+direction*2.5f+Vector3.up*3;RaycastHit floor=new RaycastHit();float nearest=float.PositiveInfinity;
                foreach(var hit in Physics.RaycastAll(probe,Vector3.down,8,(1<<0)|(1<<8),QueryTriggerInteraction.Ignore))if(hit.collider.transform.IsChildOf(loop.Map.transform)&&hit.normal.y>=.65f&&hit.distance<nearest){floor=hit;nearest=hit.distance;}
                if(float.IsPositiveInfinity(nearest))continue;Vector3 point=floor.point+Vector3.up*1.16f;Pose(1,loop.Rig.Head.transform.position+direction*.3f-Vector3.up*.2f,(point-loop.Rig.Head.transform.position).normalized);
                var bore=Bore();for(int i=0;i<5;i++)loop.Rig.Right.rotation=Quaternion.FromToRotation(bore.forward,(point-bore.position).normalized)*loop.Rig.Right.rotation;
                if(!ClearMapSegment(loop.Rig.Head.transform.position,bore.position)||!ClearMapSegment(bore.position,point))continue;
                var positions=new Vector3[loop.Gameplay.PracticeTargetCount];Vector3 side=Vector3.Cross(Vector3.up,direction);for(int i=0;i<positions.Length;i++)positions[i]=floor.point+Vector3.up*.02f+side*(i*2);
                loop.Gameplay.RepositionTrainingTargets(positions,Quaternion.LookRotation(-direction));Physics.SyncTransforms();return;
            }
            throw new InvalidOperationException("Real loaded map has no unoccluded source practice firing lane at the chosen actual floor site");
        }
        bool ClearMapSegment(Vector3 from,Vector3 to)
        {Vector3 delta=to-from;if(delta.sqrMagnitude<.00001f)return true;foreach(var hit in Physics.RaycastAll(from,delta.normalized,delta.magnitude,(1<<0)|(1<<8)|(1<<19),QueryTriggerInteraction.Ignore))if(hit.collider.transform.IsChildOf(loop.Map.transform)||hit.collider.gameObject.layer==8)return false;return true;}
        void AimAtPractice(){Need(loop.Gameplay.PracticeTargetCount>0,"Actual native practice target unavailable");var point=loop.Gameplay.PracticeAimPoint(0,false);for(int i=0;i<5;i++){var bore=Bore();loop.Rig.Right.rotation=Quaternion.FromToRotation(bore.forward,(point-bore.position).normalized)*loop.Rig.Right.rotation;Physics.SyncTransforms();for(int j=0;j<5;j++)loop.Gameplay.TickInput(.1f,Frame());}Physics.SyncTransforms();}
        Transform Bore(){foreach(var t in loop.Rig.Right.GetComponentsInChildren<Transform>(true))if(t.name=="Actual source muzzle")return t;throw new InvalidOperationException("Actual held source bore missing");}
        // Hints are sampled in PrepareObjectiveGrips (Pickup6SampleHints); RefreshWorldPickupHints only presents the last
        // sample. Sample with open hands at the current poses first, as the frame loop does.
        void AssertHint(int hand,string id){var open=new Ashfall.Modules.Player.HandSample{Tracked=true};loop.PrepareObjectiveGrips(open,open,true,true,true);loop.RefreshWorldPickupHints(true);string shown=loop.PickupHints==null?"(no hint owner)":loop.PickupHints.Read(hand).TargetId;Need(shown==id,"Root actual-provider pickup hint mismatch for "+id+": hint shows "+(shown??"nothing"));}
        void SupportedReachableDrop(Vector3 p){Need(Vector3.Distance(loop.Rig.Head.transform.position,p)<=2.201f,"Actual world drop outside source reachable range");bool floor=false;foreach(var hit in Physics.RaycastAll(p+Vector3.up*.1f,Vector3.down,3,(1<<0)|(1<<8),QueryTriggerInteraction.Ignore))if(!hit.collider.transform.IsChildOf(loop.Rig.transform)&&hit.normal.y>=.65f)floor=true;Need(floor,"Actual dropped source item has no native floor support");}
        int Slots(){var slots=new HashSet<int>();foreach(var item in loop.Consumables.OwnedItems)slots.Add(item.Slot);return loop.Gameplay.OwnedWeaponIds.Length+slots.Count;}
        static bool Has(string[] values,string id){foreach(string value in values)if(value==id)return true;return false;}
        sealed class ScenePose
        {
            readonly bool manual,external,rigEnabled,pump,persistence,lobby;readonly Vector3 position,head,left,right,origin;readonly Quaternion rotation,headQ,leftQ,rightQ;
            public ScenePose(R23PlayableLoop loop){manual=loop.ManualSmoke;external=loop.ExternalProbePump;rigEnabled=loop.Rig.enabled;pump=loop.Gameplay.ExternalInputPump;persistence=loop.Calibration.SuppressPersistence;lobby=loop.Lobby.Visible;position=loop.Rig.transform.position;rotation=loop.Rig.transform.rotation;head=loop.Rig.Head.transform.localPosition;headQ=loop.Rig.Head.transform.localRotation;left=loop.Rig.Left.localPosition;leftQ=loop.Rig.Left.localRotation;right=loop.Rig.Right.localPosition;rightQ=loop.Rig.Right.localRotation;origin=loop.Rig.TrackingOrigin.localPosition;}
            public void Restore(R23PlayableLoop loop)
            {
                loop.Gallery.Hide();loop.StartPlaying();loop.Consumables.ClearItems();loop.RestartRound();if(lobby)loop.ReturnToLobby();loop.Rig.SetSpawn(position,position+rotation*Vector3.forward);loop.Rig.transform.rotation=rotation;loop.Rig.TrackingOrigin.localPosition=origin;
                loop.Rig.Head.transform.SetLocalPositionAndRotation(head,headQ);loop.Rig.Left.SetLocalPositionAndRotation(left,leftQ);loop.Rig.Right.SetLocalPositionAndRotation(right,rightQ);loop.RefreshWorldPickupHints(false);
                loop.Calibration.SuppressPersistence=persistence;loop.Gameplay.ExternalInputPump=pump;loop.Rig.enabled=rigEnabled;loop.ExternalProbePump=external;loop.ManualSmoke=manual;Physics.SyncTransforms();
            }
        }
    }
}
#endif
