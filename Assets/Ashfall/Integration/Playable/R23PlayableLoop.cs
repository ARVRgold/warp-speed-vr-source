#if UNITY_6000_0_OR_NEWER

using System;

using Ashfall.Core;

using System.Collections;

using System.Collections.Generic;

using UnityEngine;

using UnityEngine.InputSystem;

using Ashfall.Integration.Playable.World;

using Ashfall.Integration.Playable.World.Loot;

using Ashfall.Integration.Playable.HandsWeapons;

using Ashfall.Integration.Playable.Activities;

using Ashfall.Integration.Playable.UI;

using Ashfall.Integration.Playable.Appearance;

using Ashfall.Integration.Playable.Climbing;

using Ashfall.Integration.Playable.Calibration;

using Ashfall.Integration.Playable.Consumables;

using Ashfall.Integration.Playable.Explosives;

using Ashfall.Integration.Playable.JumpPads;

using Ashfall.Integration.Playable.Lobby;

using Ashfall.Integration.Playable.Gallery;

using Ashfall.Integration.Playable.AudioTraversal;

using Ashfall.Integration.Playable.Input;

using Ashfall.Integration.Playable.Networking;

using Ashfall.Integration.Playable.PickupHints;

using Ashfall.Modules.Player;

namespace Ashfall.Integration.Playable

{

    [DefaultExecutionOrder(-100)]

    public sealed partial class R23PlayableLoop:MonoBehaviour,IR23ConsumableEffects,IR23ExplosiveEffects

    {

        public R23PlayableMap Map {get;private set;}

        public R23WorldLoot WorldLoot {get;private set;}

        public R23VRRig Rig {get;private set;}

        public R23HandsWeapons Gameplay {get;private set;}

        public R23VRActivities Activities {get;private set;}

        public R23VrUI UI {get;private set;}

        public R23PlayerAppearance Appearance {get;private set;}

        public R23VRClimbing Climbing {get;private set;}

        public R23VerticalCalibration Calibration {get;private set;}

        public R23AppearancePreview Preview {get;private set;}

        public R23VRConsumables Consumables {get;private set;}

        public R23VRExplosives Explosives {get;private set;}

        public R24VRSupplies Supplies {get;private set;}

        int inventoryCapacity=6;public int InventoryCapacity {get{return inventoryCapacity;}}

        readonly List<string> activeSupplyIds=new List<string>();string sourcePickupMap;Vector3 sourcePickupOrigin;bool sourcePickupLayoutPrepared;

        public R23JumpPads JumpPads {get;private set;}

        public R23HealthStations HealthStations {get;private set;}

        public R23Lobby Lobby {get;private set;}

        public R23LobbyWeaponGallery Gallery {get;private set;}

        public R23WeaponWheel WeaponWheel {get;private set;}

        public R23TraversalAudio TraversalAudio {get;private set;}

        public R24LanSession LanSession {get;private set;}

        public R23WorldPing WorldPing {get;private set;}

        public R23TeamMarks TeamMarks {get;private set;}

        public R23PickupHints PickupHints {get;private set;}

        bool BackpackOpen {get{return roundStarted&&UI!=null&&UI.Page==R23UiPage.Loadout;}}

        bool PageBlocksGameplay {get{return LanSession!=null&&LanSession.MapEntryBlocked||UI!=null&&UI.BlocksGameplay&&!BackpackOpen;}}

        bool PlayerMotionBlocked {get{return !roundStarted||PageBlocksGameplay||Rig!=null&&Rig.CarrierActive||(ActualMatchRules==null?Gameplay!=null&&Gameplay.Health<=0:!MatchLocalMotionAllowed);}}

        public bool Ready {get;private set;}

        public bool ExternalProbePump;

        public string Failure {get;private set;}

        bool reloadRequested,switchingMap,roundStarted;string selectedWeapon,queuedEquip,queuedDrop;int queuedHand,requestedDominantHand=-1;Vector3 activeSpawn;

        readonly R23ObjectiveGripArbiter objectiveGrips=new R23ObjectiveGripArbiter();

        R23GripObjective selectedObjective;bool routeObjectiveInput;

        public R23GripObjective SelectedGripObjective {get{return selectedObjective;}}

#if UNITY_EDITOR

        public bool ManualSmoke;

        bool smokeUiPump;

        public void SmokeUiUpdate()

        {

            if(UnityEngine.XR.XRSettings.isDeviceActive)throw new InvalidOperationException("UI smoke requires XR disabled");

            bool previous=smokeUiPump;try{smokeUiPump=true;Update();}finally{smokeUiPump=previous;}

        }

#endif

        IEnumerator Start()

        {

            try

            {

                gameObject.AddComponent<R23XrStartupRecovery>();

                Rig=new GameObject("R23 VR player").AddComponent<R23VRRig>();Rig.transform.SetParent(transform,false);

                Rig.Initialize(Vector3.zero,Vector3.forward);Rig.GameplayBlocked=true;

                UI=new GameObject("R23 loading menus and HUD").AddComponent<R23VrUI>();UI.transform.SetParent(transform,false);UI.Initialize(Rig.Head);

                UI.SetLocomotionAnchorProvider(delegate{return Rig.LocomotionAnchorPosition;});

                UI.BeginLoading("WARP SPEED VR");

                UI.MapSelected+=EnterMap;UI.MapPicked+=LoadMapForLobby;UI.MapChoiceChanged+=MapChoiceChanged;

                Rig.MenuPressed+=ToggleMenu;

                BindHomeWall();UI.StartRequested+=StartPlaying;UI.RestartRequested+=RestartRound;UI.ReloadRequested+=QueueReload;

                UI.MainMenuRequested+=ReturnToLobby;UI.MapLobbyRequested+=ReturnToMapLobby;

                UI.WeaponSelected+=SelectWeapon;UI.SettingsChanged+=ApplySettings;Rig.ApplySettings(UI.Settings);

                UI.EquipRequested+=QueueEquip;UI.DropRequested+=QueueDrop;UI.CreativeItemRequested+=QueueCreativeItem;

                Lobby=new GameObject("Actual R23 menu map").AddComponent<R23Lobby>();Lobby.transform.SetParent(transform,false);Lobby.Initialize(Rig.transform,Rig.Head);Lobby.Load();Lobby.Show();Rig.SetSpawn(Lobby.Spawn,Lobby.Spawn+Vector3.forward);UI.SetMenuAnchor(Lobby.MenuAnchor);

            }

            catch(Exception e){Fail(e);}

            if(Failure==null&&ContentPacks.Problem!=null)Fail(new System.IO.InvalidDataException(ContentPacks.Problem));
            if(Failure!=null)yield break;

            // Android reads the Forge index and sidecars through asynchronous StreamingAssets requests.
            while(!R27ForgeCatalog.Pump())yield return null;
            // The home wall must know every race track, or it calls them missing; TONIGHT draws its track from the same list.
            yield return Speed.SkyjackCourses.Load();Speed.SpeedTonight.Forget();
            var bootMap=R23MapCatalog.ResolveSelection(R23UiPreferences.LoadMap());
            if(bootMap==null){Fail(new InvalidOperationException(R27ForgeCatalog.Failure??"No playable Forge maps are installed"));yield break;}
            var maps=new List<R23MapOption>();
            foreach(var choice in R23PlayableMap.AvailableMaps)maps.Add(new R23MapOption(choice.Id,choice.Label));
            UI.SetMapOptions(maps);
            UI.SetSelectedMap(bootMap.Id);
            UI.BeginLoading(bootMap.Label);

            // Present the loading screen before synchronous desktop mesh cooking.

            yield return null;

            try{UI.SetLoadingProgress("LOADING MAP",.1f);Map=new GameObject("R23 map").AddComponent<R23PlayableMap>();Map.transform.SetParent(transform,false);Map.BindViewCamera(Rig.Head);Map.SetWorldVisible(false);Map.Load(bootMap.Id);}

            catch(Exception e){Fail(e);}

            if(Failure!=null)yield break;

            while(Map.IsLoading)yield return null;

            if(!Map.IsLoaded){Fail(new Exception(Map.LoadError));yield break;}

            try

            {

                activeSpawn=Map.WarmupSpawn;Rig.Head.farClipPlane=Map.CameraFarDistance;UI.Recenter();UI.SetLoadingProgress("PREPARING EQUIPMENT",.65f);

                Calibration=new GameObject("R23 standing-height calibration").AddComponent<R23VerticalCalibration>();Calibration.transform.SetParent(transform,false);

                Calibration.Initialize(Rig.TrackingOrigin,Rig.Head,Rig.Body);Rig.Calibration=Calibration;Calibration.CalibrationChanged+=Calibrated;Calibration.SetSfxVolume(UI.Settings.SfxVolume);UI.RecalibrationRequested+=delegate{UI.ToggleMenu();Calibration.RequestRecalibration();};

                Gameplay=new GameObject("R23 hands and gameplay").AddComponent<R23HandsWeapons>();Gameplay.transform.SetParent(transform,false);Gameplay.ViewObstructed=Rig.ViewFullyObstructed;

                Gameplay.ExternalInputPump=true;Gameplay.Initialize(Rig.transform,Rig.Head,Rig.Left,Rig.Right);Gameplay.Restarted+=ResetRig;

                Gallery=new GameObject("R23 independent lobby weapon gallery").AddComponent<R23LobbyWeaponGallery>();Gallery.transform.SetParent(transform,false);Gallery.Initialize(Rig.Head,Rig.Left,Rig.Right,Rig.transform);Gallery.SetDockAnchor(Lobby.MenuAnchor);Gameplay.SetExternalHandArtReader(ReadExternalItemHandArt);UI.WeaponViewed+=ViewGalleryWeapon;

                Appearance=new GameObject("R23 selected player skin").AddComponent<R23PlayerAppearance>();Appearance.transform.SetParent(transform,false);

                Appearance.GloveMaterialChanged+=Gameplay.SetGloveMaterial;Appearance.SetHandArtPointReader(Gameplay.TryReadHandArtPoint);

                Appearance.Initialize(Rig.transform,Rig.Head.transform,Rig.Left,Rig.Right);

                var styles=new List<R23AppearanceOption>();foreach(var style in Appearance.AvailableStyles)styles.Add(new R23AppearanceOption(style.Id,style.Label,sourceIndex:style.SourceIndex));

                UI.SetAppearanceOptions(styles);UI.AppearanceSelected+=SelectAppearance;

                Preview=new GameObject("R23 single skin selector preview").AddComponent<R23AppearancePreview>();Preview.transform.SetParent(transform,false);Preview.Initialize(Rig.Head.transform);

                Preview.SetWorldAnchor(Lobby.PreviewAnchor,true);UI.AppearanceViewed+=ViewAppearance;

                Activities=new GameObject("R23 flight and construction").AddComponent<R23VRActivities>();Activities.transform.SetParent(transform,false);

                Activities.Initialize(Rig.transform,Rig.Head.transform,Rig.Left,Rig.Right,Rig.Body,Map.transform);Rig.Activities=Activities;
                // MATCH RULES HEADSHOTS / BUILD DAMAGE (offline): read the live match, else the pending warm-up selection.
                Activities.ReadBuildDamageMultiplier=delegate{return OfflineMatchRules.BuildDamage;};
                Gameplay.ReadHeadshotMultiplier=delegate{return OfflineMatchRules.Headshots;};
                Gameplay.WorldBulletHeadshot=delegate(Collider collider){return false;};

                Gameplay.WorldBulletActor=delegate(Collider collider){return false;};
                Gameplay.WorldHit+=DamageConstructedCover;

                Gameplay.MeleeWorldTargetId=MeleeWorldTargetId;

                Gameplay.MeleeWorldInputAllowed=delegate{return Ready&&roundStarted&&!PageBlocksGameplay&&Rig.HeadCollision!=null&&Rig.HeadCollision.Clear(Rig.Head.transform.position,Vector3.zero);};

                Rig.ReadItemMovementMultiplier=delegate{return Gameplay==null?1:Gameplay.ItemMovementMultiplier*PitPace;};

                ApplySettings(UI.Settings);

                Climbing=new GameObject("R23 free-hand wall climbing").AddComponent<R23VRClimbing>();Climbing.transform.SetParent(transform,false);if(Gameplay!=null){var climb=Climbing;Gameplay.HandGrabReady=delegate(int hand){return climb!=null&&climb.HandGrabReady(hand);};Gameplay.HandHoldsStrap=TapeHand;}

                Climbing.Initialize(Rig.transform,Rig.Head.transform,Rig.Left,Rig.Right,Rig.Body,Map.transform);Rig.Climbing=Climbing;

                Climbing.FlingPower=UI.Settings.FlingPower;

                Consumables=new GameObject("R23 source consumables").AddComponent<R23VRConsumables>();Consumables.transform.SetParent(transform,false);

                Consumables.Initialize(Rig.transform,Rig.Head.transform,Rig.Left,Rig.Right,this);Gallery.ConsumableSource=Consumables;Consumables.SetSfxVolume(UI.Settings.SfxVolume);

                Explosives=new GameObject("R23 finite frag and zone grenades").AddComponent<R23VRExplosives>();Explosives.transform.SetParent(transform,false);

                Explosives.Initialize(Rig.transform,Rig.Head.transform,Rig.Left,Rig.Right,this);Gallery.ThrowableSource=Explosives;Explosives.FlashSmoke.WorldAudioGain=SetFlashWorldAudio;Explosives.FlashSmoke.SfxGain=delegate{return UI.Settings.SfxVolume;};Explosives.KindAllowed=delegate(string k){var r=ActualMatchRules;return r==null||Ashfall.Integration.Playable.FlashSmoke.R25Throwables.Allowed(k,r.Flashbangs,r.SmokeGrenades);};Explosives.SetSfxVolume(UI.Settings.SfxVolume);

                Explosives.Haptic+=GrenadeHaptic;Gameplay.ConfigureSmawEffects(this);Gameplay.SmawDetonated+=delegate(R23GrenadeBlast blast){Explosives.PlaySourceVisual("smaw",new Vector3(blast.Center.X,blast.Center.Y,blast.Center.Z));};

                Supplies=new GameObject("R24 source ammo, build supplies and backpacks").AddComponent<R24VRSupplies>();Supplies.transform.SetParent(transform,false);

                Supplies.Initialize(Rig.transform,Rig.Head.transform,Rig.Left,Rig.Right,GrantWorldSupply);Supplies.WithdrawSupply=WithdrawWorldSupply;Supplies.SetSfxVolume(UI.Settings.SfxVolume);Gameplay.WorldPickupCollected=Consumables.WorldPickupCollected=Explosives.WorldPickupCollected=PlayOfflinePickupCue;InitializePaddles();

                Consumables.MakeRoomForWorldItem=delegate(string kind,int hand){return MakeRoomForPickup(kind,false);};Consumables.MakeRoomBeforeClaim=delegate(string id,string kind,int hand){return (!routeObjectiveInput||selectedObjective.Kind==R23GripObjectiveKind.Consumable&&selectedObjective.Id==id&&selectedObjective.Hand==hand-1)&&Pickup6MakeRoom(id,kind,false,false);};

                Consumables.EquipCollectedItem=delegate(string id,int hand){return TryEquipOwnedItem(id,hand-1);};

                Gameplay.CanCollectWorldWeapon=CanCollectWeapon;

                Gameplay.MakeRoomForWorldWeapon=PrepareWorldWeaponPickup;

                Gameplay.CanClaimDualCustody=CanClaimDualCustody;

                Gameplay.DualLocomotionAnchor=delegate{return Rig.LocomotionAnchorPosition;};

                Gameplay.PreferredPickupHand=WorldPickupHand;Gameplay.CanSelectWorldGrip=delegate(string id,int hand){return (WorldLoot==null||WorldLoot.AllowsWorldClaim(id))&&(MountedRacks==null||MountedRacks.AllowsWorldClaim(id))&&(!routeObjectiveInput||selectedObjective.Kind==R23GripObjectiveKind.Weapon&&selectedObjective.Id==id&&selectedObjective.Hand==hand);};Gameplay.CanClaimWorldGrip=delegate(string id,int hand){return Gameplay.CanSelectWorldGrip(id,hand)&&(LanSession==null||LanSession.AllowWeaponClaim(id,hand));};

                Consumables.CanClaimObjectiveGrip=delegate(string id,int hand){return (LanSession==null||LanSession.AllowFoodClaim(id,hand))&&(!routeObjectiveInput||selectedObjective.Hand==hand-1&&(selectedObjective.Kind==R23GripObjectiveKind.Open&&id=="open"||selectedObjective.Kind==R23GripObjectiveKind.Consumable&&id=="pickup:"+selectedObjective.Id));};

                Consumables.Equipped=delegate(int hand){StowPaddles();if(Gameplay.HasWeapon)Gameplay.HolsterCurrent();if(Explosives!=null)Explosives.Stow();};

                Rig.BeforeHandInteractions=PrepareTrackedObjectiveGrips;

                WeaponWheel=new GameObject("R23 source held-A inventory wheel").AddComponent<R23WeaponWheel>();WeaponWheel.transform.SetParent(transform,false);WeaponWheel.Initialize(Rig.Head.transform,(id,hand)=>TryEquipOwnedItem(id,OwnedMenuHand(id,hand)),OpenBackpack,ToggleHeldItem,EquipPaddles);ConfigureWheelDrop();if(!WeaponWheel.Ready)throw new Exception(WeaponWheel.Failure);

                JumpPads=new GameObject("R23 authored map jump pads").AddComponent<R23JumpPads>();JumpPads.transform.SetParent(transform,false);JumpPads.Initialize(Map.MapId,Rig.transform,Map.transform,Rig.TryLaunchPad);JumpPads.SetSfxVolume(UI.Settings.SfxVolume);

                HealthStations=new GameObject("R23 source map healing contacts").AddComponent<R23HealthStations>();HealthStations.transform.SetParent(transform,false);HealthStations.Initialize(Map.MapId,Rig.transform,Map.transform,ApplyStationHealth);HealthStations.SetSfxVolume(UI.Settings.SfxVolume);

                TraversalAudio=new GameObject("R23 source traversal audio").AddComponent<R23TraversalAudio>();TraversalAudio.transform.SetParent(transform,false);TraversalAudio.Initialize(Rig);TraversalAudio.SetSfxVolume(UI.Settings.SfxVolume);

                Gameplay.SurfaceImpact+=TraversalAudio.PlayImpact;

                LanSession=new GameObject("Unity LAN connection lobby").AddComponent<R24LanSession>();LanSession.transform.SetParent(transform,false);LanSession.Initialize(this);gameObject.AddComponent<R25NetDiagnostics>();if(R25NetBot.Requested)gameObject.AddComponent<R25NetBot>();

                WorldPing=new GameObject("R23 source local ping owner").AddComponent<R23WorldPing>();WorldPing.transform.SetParent(transform,false);WorldPing.Initialize(Rig.Head.transform,Rig.transform);Rig.PingPressed+=PingWorld;

                TeamMarks=new GameObject("R23 source primary B mark wheel").AddComponent<R23TeamMarks>();TeamMarks.transform.SetParent(transform,false);TeamMarks.Initialize(Rig.Head.transform,Rig.transform);TeamMarks.SetSfxVolume(UI.Settings.SfxVolume);

                PickupHints=new GameObject("R23 source aimed pickup rings").AddComponent<R23PickupHints>();PickupHints.transform.SetParent(transform,false);PickupHints.Initialize(Rig.Head.transform);

                WorldLoot=new GameObject("R23 source map weapon caches").AddComponent<R23WorldLoot>();WorldLoot.transform.SetParent(transform,false);WorldLoot.Initialize(Map,Gameplay,Explosives,Rig.transform);

                InitializeTeamLaunch();InitializeMatch();InitializeArchiveItems();InitializeSourceTraining();InitializeWorldScores();InitializeTacticalMap();InitializeCombatFeedback();InitializeSoundscape();InitializeSpeedSystems();

            }

            catch(Exception e){Fail(e);}

            if(Failure!=null)yield break;

            float until=Time.realtimeSinceStartup+90;

            while((!Gameplay.Ready||!Consumables.Ready||!Paddles.Ready||!Supplies.Ready||!JumpPads.Ready||!Lobby.Ready||!WorldLoot.Ready||!Explosives.Ready||!MountedRacks.Ready)&&Time.realtimeSinceStartup<until&&Consumables.Failure==null&&Paddles.Failure==null&&Supplies.Failure==null&&JumpPads.Failure==null&&Lobby.Failure==null&&WorldLoot.Failure==null&&Explosives.Failure==null&&MountedRacks.Failure==null)yield return null;

            if(!Gameplay.Ready){Fail(new Exception("Source hand and weapon loading timed out"));yield break;}

            if(!Consumables.Ready){Fail(new Exception(Consumables.Failure??"Source consumable loading timed out"));yield break;}

            if(!Paddles.Ready){Fail(new Exception(Paddles.Failure??"Source paddles loading timed out"));yield break;}

            if(!Supplies.Ready){Fail(new Exception(Supplies.Failure??"Source supply loading timed out"));yield break;}

            if(!JumpPads.Ready){Fail(new Exception(JumpPads.Failure??"Source authored pad loading timed out"));yield break;}

            if(!Lobby.Ready){Fail(new Exception(Lobby.Failure??"Source lobby loading timed out"));yield break;}

            if(!WorldLoot.Ready){Fail(new Exception(WorldLoot.Failure??"Source cache loading timed out"));yield break;}

            if(!MountedRacks.Ready){Fail(new Exception(MountedRacks.Failure??"Source mounted rack loading timed out"));yield break;}

            if(!Explosives.Ready){Fail(new Exception(Explosives.Failure??"Source grenade assets loading timed out"));yield break;}

            Gameplay.SetPracticeTargetsVisible(false);Gameplay.SetPickupHome(activeSpawn+Vector3.up*1.3f,Quaternion.identity);

            SpawnConsumables();Consumables.SetWorldVisible(false);if(Explosives!=null)Explosives.SetWorldVisible(false);if(Supplies!=null)Supplies.SetWorldVisible(false);RefreshLoadout();

            var catalog=new List<string>(Gallery.AvailableWeaponIds);catalog.Sort(delegate(string a,string b){return R23WeaponPickupRules.CatalogIndex(a).CompareTo(R23WeaponPickupRules.CatalogIndex(b));});

            var options=new List<R23WeaponOption>();foreach(string id in catalog)options.Add(new R23WeaponOption(id,R23VRConsumables.ValidGalleryKind(id)?V020ItemNames.Item(id):R23GrenadeState.ValidKind(id)?R23GrenadeState.KindLabel(id):R23HandsWeapons.WeaponDisplayName(id)));UI.SetWeaponOptions(options);

            UI.SetLoadingProgress("READY",1);Ready=true;UI.ShowReady();Debug.Log("R23 VR map loop ready; select START in headset menu");

        }

        void Fail(Exception error){Failure=error.ToString();Debug.LogException(error);if(UI!=null)UI.ShowFailure(error.Message);}

        void QueueReload(){reloadRequested=true;}

        bool ApplyStationHealth(){if(Gameplay==null||Gameplay.Health<=0)return false;float health=Gameplay.MaxHealth-Gameplay.Health,shield=Gameplay.MaxShield-Gameplay.Shield;if(health<=0&&shield<=0)return false;return Gameplay.ApplyPlayerGain(Mathf.Max(0,health),Mathf.Max(0,shield));}

        int ConsumableSlotCount {get{var slots=new HashSet<int>();if(Consumables!=null)foreach(var item in Consumables.OwnedItems)slots.Add(item.Slot);return slots.Count;}}

        int ExplosiveSlotCount {get{var slots=new HashSet<int>();if(Explosives!=null)foreach(var item in Explosives.OwnedItems)slots.Add(item.Slot);return slots.Count;}}

        void RefreshSlotBudget(){Gameplay.SlotCapacity=InventoryCapacity;Consumables.SlotCapacity=InventoryCapacity;Consumables.SetOtherSlotsUsed(Gameplay.OwnedWeaponActionIds.Length+ExplosiveSlotCount);if(Explosives!=null){Explosives.SlotCapacity=InventoryCapacity;Explosives.SetOtherSlotsUsed(Gameplay.OwnedWeaponActionIds.Length+ConsumableSlotCount);}}

        bool CanCollectWeapon(){return Networking.R26InventorySlots.HasRoom(InventoryCapacity,Gameplay.OwnedWeaponActionIds.Length,ConsumableSlotCount,ExplosiveSlotCount);}

        int GrantWorldSupply(string receipt,string family,int amount)

        {

            if(!Ready||!roundStarted||Gameplay.Health<=0)return 0;if(LanSession!=null&&!LanSession.AuthorizeSupply(receipt,family,amount,Supplies.CollectingHand-1))return 0;int accepted;

            // Host receipt retires the local box; SyncResources alone projects its balance.
            if(LanSession!=null&&LanSession.Lobby!=null){accepted=amount;}else if(family=="backpack"){if(InventoryCapacity>=6||amount!=1)return 0;inventoryCapacity++;RefreshSlotBudget();accepted=1;}

            else accepted=family=="builds"?Activities.GrantSupply(receipt,amount):Gameplay.ApplyReserveSupply(receipt,family,amount);

            if(accepted>0)RefreshLoadout();return accepted;

        }

        int WithdrawWorldSupply(string family,int amount){if(LanSession!=null&&LanSession.Lobby!=null)return 0;return family=="builds"?Activities.WithdrawSupply(amount):Gameplay.WithdrawReserveSupply(family,amount);}

        bool IncomingFits(string incoming,bool weapon,bool explosive){return weapon?CanCollectWeapon():explosive?Explosives.CanStore(incoming):Consumables.CanStore(incoming);}

        bool catalogPickup;
        bool MakeRoomForPickup(string incoming,bool weapon,bool explosive=false)

        {

            if(!Ready||!roundStarted||switchingMap||Gameplay.Health<=0||PageBlocksGameplay||BackpackOpen&&!catalogPickup)return false;

            RefreshSlotBudget();if(IncomingFits(incoming,weapon,explosive))return true;

            if(!Pickup6DropForRoom(Pickup6Victim(incoming,explosive)))return false;

            RefreshSlotBudget();RefreshLoadout();return IncomingFits(incoming,weapon,explosive);

        }

        void QueueEquip(string id,int hand){queuedEquip=id;queuedHand=hand;if(roundStarted)UI.SetPlaying();else UI.SetLoadoutStatus("SELECTED / RETURN AND PRESS START");}

        void QueueDrop(string id){if(!roundStarted){UI.SetLoadoutStatus("PRESS START BEFORE DROPPING INTO THE MAP");return;}queuedDrop=id;if(!id.StartsWith("reserve/",StringComparison.Ordinal))UI.SetPlaying();}

        // The rules offline damage multipliers read: the running match, else what the Match Rules page shows.
        internal Ashfall.Integration.Playable.Match.R24PlayableMatchRules OfflineMatchRules{get{return ActualMatchRules??UI.SelectedMatchRules??PresetRules(Map?.MapId??R23MapCatalog.DefaultId);}}
        // The house rules of a map never change; the bots ask for them five times a frame.
        Ashfall.Integration.Playable.Match.R24PlayableMatchRules presetRules;string presetRulesMap;
        Ashfall.Integration.Playable.Match.R24PlayableMatchRules PresetRules(string map){if(presetRules==null||presetRulesMap!=map){presetRules=Ashfall.Integration.Playable.Match.R24PlayableMatchRules.ForPreset(Ashfall.Integration.Playable.UI.R23VrUI.DefaultPresetId,map);presetRulesMap=map;}return presetRules;}
        public R23ConsumableVitals ReadVitals(){return new R23ConsumableVitals{Health=Gameplay==null?0:Gameplay.Health,Shield=Gameplay==null?0:Gameplay.Shield,Stamina=Rig==null?0:Rig.Stamina,MaxStamina=Rig==null?6:Rig.StaminaMaximum,Alive=Gameplay!=null&&Gameplay.Health>0};}

        public bool TryApplyGain(float health,float shield,bool refillStamina)

        {

            if(Gameplay==null||Gameplay.Health<=0||float.IsNaN(health)||float.IsInfinity(health)||float.IsNaN(shield)||float.IsInfinity(shield)||health<0||shield<0)return false;

            if(LanSession!=null&&LanSession.Lobby!=null)return false;
            bool gained=(health>0||shield>0)&&Gameplay.ApplyPlayerGain(health,shield);

            if(refillStamina&&Rig!=null&&Rig.Stamina<Rig.StaminaMaximum)gained|=Rig.RefillStamina()>0;

            return gained;

        }

        public R23ExplosiveTarget[] ReadDamageTargets()

        {

            var targets=new List<R23ExplosiveTarget>();if(Gameplay==null||!roundStarted)return targets.ToArray();

            for(int i=0;i<Gameplay.PracticeTargetCount;i++){string id;Vector3 at;if(Gameplay.TryReadPracticeDamageTarget(i,out id,out at))targets.Add(new R23ExplosiveTarget(id,new Ashfall.Core.Float3(at.x,at.y,at.z)));}

            if(Activities!=null)foreach(var panel in Activities.PanelSnapshot)targets.Add(new R23ExplosiveTarget("r23-build/"+panel.Id,panel.Shape.Center));return targets.ToArray();

        }

        public bool ApplyTargetDamage(string id,float amount,Ashfall.Core.Float3 origin)

        {

            if(!roundStarted||Gameplay==null||!origin.IsFinite)return false;

            if(id!=null&&id.StartsWith("r23-build/",StringComparison.Ordinal))return Activities!=null&&Activities.TryDamagePanel(id.Substring(10),amount);

            return Gameplay.ApplyTargetDamage(id,amount,new Vector3(origin.X,origin.Y,origin.Z));

        }

        public bool ApplyPlayerDamage(float amount,Ashfall.Core.Float3 origin)

        {

            if(!roundStarted||Gameplay==null||!origin.IsFinite||float.IsNaN(amount)||float.IsInfinity(amount)||amount<=0)return false;

            float before=Gameplay.Health+Gameplay.Shield;Gameplay.ApplyPlayerDamage(amount,new Vector3(origin.X,origin.Y,origin.Z));return Gameplay.Health+Gameplay.Shield<before;

        }

        void GrenadeHaptic(int hand,float amplitude,float seconds)

        {

            if(Rig==null||!Rig.Tracking||!Rig.SessionFocused||hand<1||hand>2)return;

            var device=UnityEngine.XR.InputDevices.GetDeviceAtXRNode(hand==1?UnityEngine.XR.XRNode.LeftHand:UnityEngine.XR.XRNode.RightHand);UnityEngine.XR.HapticCapabilities capabilities;

            if(device.isValid&&device.TryGetHapticCapabilities(out capabilities)&&capabilities.supportsImpulse&&capabilities.numChannels>0)device.SendHapticImpulse(0,amplitude,seconds);

        }

        void SpawnConsumables()

        {

            // A true checkpoint reset/map transition retires old dropped supply

            // displays. Ordinary return-to-menu/resume preserves those records.

            if(Supplies!=null){foreach(string id in activeSupplyIds)Supplies.SetWorldItemVisible(id,false);activeSupplyIds.Clear();}

            if(Gameplay!=null)Gameplay.ResetPracticeTargets();ResetSourceTrainingCheckpoint();

            EnsureCheckpointPickups(true);

        }

        void EnsureCheckpointPickups(bool force)

        {

            if(Map==null||!Map.IsLoaded||Consumables==null||Supplies==null)return;

            if(!force&&sourcePickupLayoutPrepared&&sourcePickupMap==Map.MapId&&sourcePickupOrigin==activeSpawn)return;

            if(ArchivePickups!=null)ArchivePickups.LeaveArchive();archivePickupReset=true;

            var capturedMap=Map;string mapId=Map.MapId;

            Func<bool> collisionReady=delegate{return this!=null&&capturedMap!=null&&Map==capturedMap&&Ready&&roundStarted&&!switchingMap&&capturedMap.IsLoaded&&capturedMap.MapId==mapId;};

            Consumables.EnsureSourceCheckpointLayout(activeSpawn,collisionReady);

            Supplies.EnsureSourceCheckpointLayout(activeSpawn,collisionReady);

            sourcePickupMap=mapId;sourcePickupOrigin=activeSpawn;sourcePickupLayoutPrepared=true;

        }

        // Runs twice a frame, and most frames nothing in the bag has changed: every row, slot and text is kept until it really differs (0.5.2; it made
        // new ones each time, about a third of all the garbage of a match).
        struct GunRow { public R23LoadoutOption Option; public int Loaded,Capacity,Reserve; }
        readonly Dictionary<string,GunRow> gunRows=new Dictionary<string,GunRow>(StringComparer.Ordinal);readonly Dictionary<string,R23LoadoutOption> itemRows=new Dictionary<string,R23LoadoutOption>(StringComparer.Ordinal);
        readonly List<string> loadoutGuns=new List<string>();readonly List<R23LoadoutOption> loadoutRows=new List<R23LoadoutOption>(),loadoutShown=new List<R23LoadoutOption>();readonly HashSet<int> loadoutStacks=new HashSet<int>();
        static readonly string[] loadoutFamilies={"pistol","smg","rifle","shells","sniper","builds"};readonly int[] loadoutAmmo={-1,-1,-1,-1,-1,-1};
        Comparison<string> loadoutOrder;int loadoutCapacity=-1;R23VrUI loadoutUi;R23WeaponWheelSlot[] wheelSlots=new R23WeaponWheelSlot[0];
        R23LoadoutOption KeepRow(string id,string label,string detail,int count,bool equipped,int hand,string profile,int stars=1)
        {
            R23LoadoutOption old;if(itemRows.TryGetValue(id,out old)&&old.Label==(label??id)&&old.Detail==(detail??"")&&old.Count==count&&old.Equipped==equipped&&old.EquippedHand==(equipped?hand:-1)&&old.ProfileId==(profile??"")&&old.Stars==stars)return old;
            if(itemRows.Count>64)itemRows.Clear();return itemRows[id]=new R23LoadoutOption(id,label,detail,count,equipped,hand,profileId:profile,stars:stars);
        }
        void RefreshLoadout()

        {

            var owned=loadoutGuns;owned.Clear();Gameplay.CopyOwnedWeapons(owned);owned.Sort(loadoutOrder??(loadoutOrder=CompareSourceOwnedWeapons));

            var options=loadoutRows;options.Clear();foreach(string id in owned){var state=Gameplay.ReadWeaponState(id);bool equipped=Gameplay.WeaponHeld(id);

                string profile=Gameplay.ResolveWeaponProfile(id);R23WeaponInstanceInfo instance;Gameplay.TryReadWeaponInstance(id,out instance);int capacity=instance==null?R23HandsWeapons.WeaponCapacity(profile):instance.Capacity,stars=instance==null?1:instance.Stars,reserve=Gameplay.ReadReserve(id),hand=id==Gameplay.DualSecondaryWeapon?Gameplay.SupportHand:Gameplay.PrimaryHand;

                GunRow row;if(!gunRows.TryGetValue(id,out row)||row.Loaded!=state.Loaded||row.Capacity!=capacity||row.Reserve!=reserve||row.Option.ProfileId!=(profile??"")||row.Option.Stars!=Mathf.Clamp(stars,1,5)||row.Option.Equipped!=equipped||row.Option.EquippedHand!=(equipped?hand:-1))
                {
                    string rarity=stars>1?" "+new string('\u2605',stars):"";if(gunRows.Count>64)gunRows.Clear();
                    gunRows[id]=row=new GunRow{Loaded=state.Loaded,Capacity=capacity,Reserve=reserve,Option=new R23LoadoutOption(id,R23HandsWeapons.WeaponDisplayName(profile)+rarity,state.Loaded+" / "+capacity+" | "+R23HandsWeapons.WeaponAmmoFamily(profile)+" reserve "+reserve,1,equipped,hand,profileId:profile,stars:stars)};
                }
                options.Add(row.Option);}

            if(Consumables!=null&&Pit==null){var slots=loadoutStacks;slots.Clear();foreach(var item in Consumables.OwnedItems){if(!slots.Add(item.Slot))continue;int count=0;foreach(var other in Consumables.OwnedItems)if(other.Slot==item.Slot)count++;

                bool equipped=Consumables.HeldId==item.Id;options.Add(KeepRow(item.Id,item.Kind.ToUpperInvariant(),equipped?Consumables.Status:"TAP: EQUIP / PULL OFF: DROP",count,equipped,equipped?Consumables.HeldHand-1:1,item.Kind));}}

            if(Explosives!=null&&Pit==null){var slots=loadoutStacks;slots.Clear();foreach(var item in Explosives.OwnedItems){if(!slots.Add(item.Slot))continue;int count=0;foreach(var other in Explosives.OwnedItems)if(other.Slot==item.Slot)count++;bool equipped=Explosives.HeldId==item.Id;options.Add(KeepRow(item.Id,item.Label,"",count,equipped,equipped?Explosives.HeldHand-1:1,item.Kind));}}

            PitOptions(options);var wheelSeats=Pit==null?null:PitSeats(options);if(options.Count>InventoryCapacity)options.RemoveRange(InventoryCapacity,options.Count-InventoryCapacity);UI.SetCreativeCatalog(CreativeCatalogAllowed);

            bool same=loadoutUi==UI&&loadoutCapacity==InventoryCapacity&&loadoutShown.Count==options.Count;for(int i=0;same&&i<options.Count;i++)if(!ReferenceEquals(options[i],loadoutShown[i]))same=false;
            bool open=UI.Page==R23UiPage.Loadout;if(!same||open){UI.SetOwnedLoadout(options,InventoryCapacity);loadoutCapacity=InventoryCapacity;loadoutShown.Clear();loadoutShown.AddRange(options);}

            UI.SetOwnedBackpacks(InventoryCapacity-3,CanCollectWeapon());

            bool counted=loadoutUi==UI;for(int i=0;i<loadoutFamilies.Length;i++){int have=i==loadoutFamilies.Length-1?Activities==null?0:Activities.Balance:Gameplay.ReadAmmoReserveFamily(loadoutFamilies[i]);if(have==loadoutAmmo[i])continue;loadoutAmmo[i]=have;counted=false;}
            if(!counted||open){var resources=new R23BackpackResource[loadoutFamilies.Length];for(int i=0;i<resources.Length;i++)resources[i]=new R23BackpackResource(loadoutFamilies[i],loadoutAmmo[i],true);UI.SetBackpackResources(resources);}
            loadoutUi=UI;

            if(WeaponWheel!=null)
            {
                WeaponWheel.Utilities=Pit==null;int seats=wheelSeats==null?options.Count:wheelSeats.Length;if(wheelSlots.Length!=seats)wheelSlots=new R23WeaponWheelSlot[seats];
                for(int i=0;i<seats;i++)
                {
                    var option=wheelSeats==null?options[i]:wheelSeats[i];if(option==null){wheelSlots[i]=null;continue;}
                    int reserve,rounds=WheelRounds(option.Id,option.ProfileId,out reserve);bool droppable=WheelItemDroppable(option.Id);var old=wheelSlots[i];
                    if(old!=null&&old.Id==option.Id&&old.Label==option.Label&&old.WeaponId==option.ProfileId&&old.Detail==option.Detail&&old.CanEquip==option.CanEquip&&old.Stars==option.Stars&&old.Count==option.Count&&old.CanDrop==droppable&&old.Rounds==rounds&&old.Reserve==reserve&&old.Equipped==option.Equipped)continue;
                    wheelSlots[i]=new R23WeaponWheelSlot(option.Id,option.Label,option.ProfileId,option.Detail,option.CanEquip,option.Stars,option.Count,droppable,rounds,reserve,option.Equipped);
                }
                WeaponWheel.SetInventorySlots(Pit==null?InventoryCapacity:R23WeaponWheelRules.MaximumSlots,wheelSlots);
            }

        }

        static int SourceWeaponCategory(string id)

        {

            switch(R23WeaponPickupRules.CatalogIndex(id)){case 14:case 15:case 16:case 29:return 0;case 1:case 4:case 9:case 12:return 1;case 2:case 7:case 19:case 20:return 2;case 6:case 10:case 11:case 17:case 18:return 3;case 0:case 3:case 8:case 21:case 23:case 24:return 4;case 5:case 13:case 25:return 5;default:return 6;}

        }

        static float SourceWeaponSortDamage(string id)

        {

            if(id=="m1014")return R23M1014Definition.PelletDamage;

            if(id=="dt11")return R24Dt11Definition.PelletDamage;

            if(id=="magnum")return R23MagnumRuntime.BodyDamage;

            var profile=Ashfall.Modules.WeaponHandling.SourceRifleDefinition.ForId(id);return profile==null?0:profile.BodyDamage;

        }

        int CompareSourceOwnedWeapons(string a,string b)

        {

            string pa=Gameplay.ResolveWeaponProfile(a)??a,pb=Gameplay.ResolveWeaponProfile(b)??b;

            int category=SourceWeaponCategory(pa).CompareTo(SourceWeaponCategory(pb));if(category!=0)return category;

            R23WeaponInstanceInfo ia,ib;Gameplay.TryReadWeaponInstance(a,out ia);Gameplay.TryReadWeaponInstance(b,out ib);

            float da=ia==null?SourceWeaponSortDamage(pa):ia.BodyDamage/(pa=="m1014"||pa=="dt11"?8:1),db=ib==null?SourceWeaponSortDamage(pb):ib.BodyDamage/(pb=="m1014"||pb=="dt11"?8:1);

            if(Mathf.Approximately(da,db))return R23WeaponPickupRules.CatalogIndex(pa).CompareTo(R23WeaponPickupRules.CatalogIndex(pb));return db.CompareTo(da);

        }

        void ApplyLoadoutRequests()

        {

            ApplyBackpackDrop();ApplyCreativeItem();PumpWheelItemDrop();

            if(queuedEquip!=null){string id=queuedEquip;queuedEquip=null;bool okay=false;

                okay=TryEquipOwnedItem(id,OwnedMenuHand(id,Gameplay.PrimaryHand));

                UI.SetLoadoutStatus(okay?"EQUIPPED":"EQUIP REFUSED / FREE THE REQUESTED HAND");}

            if(queuedDrop!=null){string id=queuedDrop;queuedDrop=null;if(id.StartsWith("reserve/",StringComparison.Ordinal)){DropWorldReserve(id.Substring(8));return;}Bounds bounds=new Bounds();bool weapon=Gameplay.OwnsWeapon(id),explosive=OwnsExplosive(id);bool found=weapon?Gameplay.TryGetWeaponBounds(id,out bounds):explosive?Explosives.GetDropBounds(id,out bounds):true;if(!weapon&&!explosive)bounds=Consumables.GetDropBounds(id);

                Vector3 position;Quaternion rotation;bool okay=found&&R23WorldItemPlacement.TryDrop(Rig.Head.transform,Rig.transform,bounds,out position,out rotation)&&(weapon?Gameplay.DropOwned(id,position,rotation):explosive?Explosives.Drop(id,position,rotation):Consumables.Drop(id,position,rotation));

                UI.SetLoadoutStatus(okay?"DROPPED WITH AMMO PRESERVED":"DROP REFUSED / NO REACHABLE CLEAR GROUND");}

        }

        void DropWorldReserve(string family)

        {

            Vector3 position=Vector3.zero;Quaternion rotation=Quaternion.identity;string id;bool okay=Supplies!=null&&R23WorldItemPlacement.TryDrop(Rig.Head.transform,Rig.transform,Supplies.GetDropBounds(family),out position,out rotation);

            if(okay&&LanSession!=null&&LanSession.Lobby!=null){bool queued=LanSession.QueueReserveDrop(family,position);UI.SetLoadoutStatus(queued?"DROP REQUESTED / WAITING FOR HOST":"DROP REFUSED");return;}
            if(okay){Supplies.UpdateInputAvailability(SupplyInput(true,Rig.LeftInput,Rig.RightInput));okay=Supplies.TryDropReserve(family,position,rotation,out id);if(okay)activeSupplyIds.Add(id);}

            UI.SetLoadoutStatus(okay?"DROPPED":"DROP REFUSED / NO REACHABLE CLEAR GROUND");RefreshLoadout();

        }

        bool OwnsExplosive(string id){if(Explosives!=null)foreach(var item in Explosives.OwnedItems)if(item.Id==id)return true;return false;}

        bool PairedWeapon(string id){R23WeaponInstanceInfo info;return R23HandsWeapons.WeaponClaimsBothHands(Gameplay.TryReadWeaponInstance(id,out info)?info.ProfileId:id);}

        bool CanClaimDualCustody(){return Ready&&!HandsUnarmed&&roundStarted&&!switchingMap&&!PageBlocksGameplay&&Gameplay.Health>0&&!PaddleHands&&!Climbing.LeftAnchored&&!Climbing.RightAnchored;}

        bool PrepareWorldWeaponPickup(string id,int hand)

        {

            // Source make_room precedes _clear_consumable_selection. A refused

            // pickup must not stow another item; accepted paired guns need both

            // hands before their real owner is equipped.

            if(!MakeRoomForPickup(id,true))return false;

            ClearHeldItemsForWeaponPickup(id);

            return true;

        }

        R23HandsInputFrame AvailabilityFrame(){return new R23HandsInputFrame{LeftTracked=Rig.LeftInput.Tracked,RightTracked=Rig.RightInput.Tracked,LeftHandReserved=PaddleHands||TapeHand(0)||Climbing.LeftAnchored||Consumables.LeftOccupied||Explosives!=null&&Explosives.LeftOccupied,RightHandReserved=PaddleHands||TapeHand(1)||Climbing.RightAnchored||Consumables.RightOccupied||Explosives!=null&&Explosives.RightOccupied};}

        void SampleConsumableAvailability(){Consumables.Sample(new R23ConsumableSample{DeltaSeconds=.00001f,Enabled=true,LeftReady=Rig.LeftInput.Tracked,RightReady=Rig.RightInput.Tracked,LeftFree=!Gameplay.LeftHandOccupied&&!Climbing.LeftAnchored,RightFree=!Gameplay.RightHandOccupied&&!Climbing.RightAnchored});}

        bool TryEquipOwnedItem(string id,int hand)

        {
            if(Pit!=null)return PitEquip(id,hand);


            if(!Ready||!roundStarted||HandsUnarmed||switchingMap||Gameplay.Health<=0||hand<0||hand>1||!(hand==0?Rig.LeftInput.Tracked:Rig.RightInput.Tracked)||(hand==0?Climbing.LeftAnchored:Climbing.RightAnchored))return false;

            bool weapon=Gameplay.OwnsWeapon(id),explosive=OwnsExplosive(id),owned=weapon||explosive;foreach(var item in Consumables.OwnedItems)owned|=item.Id==id;if(!owned)return false;

            if(weapon&&PairedWeapon(id)&&(!Rig.LeftInput.Tracked||!Rig.RightInput.Tracked||Climbing.LeftAnchored||Climbing.RightAnchored))return false;

            bool previousPaddles=PaddleHands;StowPaddles();string previousSupply=Consumables.HeldId,previousGun=Gameplay.HasWeapon?Gameplay.ActiveWeaponActionId:null;int previousSupplyHand=Consumables.HeldHand,previousGunHand=Gameplay.PrimaryHand;

            string previousGrenade=Explosives==null?null:Explosives.HeldId;int previousGrenadeHand=Explosives==null?0:Explosives.HeldHand;

            Consumables.Stow();if(Explosives!=null)Explosives.Stow();if(!weapon&&Gameplay.HasWeapon)Gameplay.HolsterCurrent();Gameplay.UpdateInputAvailability(AvailabilityFrame());

            bool okay;if(weapon)okay=Gameplay.EquipOwned(id,hand);else if(explosive)okay=Explosives.TryEquip(id,hand+1,true);else{SampleConsumableAvailability();okay=Consumables.Equip(id,hand+1);}

            if(!okay){if(previousPaddles)Paddles.Equip(true);if(previousGun!=null){Gameplay.UpdateInputAvailability(AvailabilityFrame());Gameplay.EquipOwned(previousGun,previousGunHand);}if(previousSupply!=null){SampleConsumableAvailability();Consumables.Equip(previousSupply,previousSupplyHand);}if(previousGrenade!=null)Explosives.TryEquip(previousGrenade,previousGrenadeHand,true);}

            return okay;

        }

        void OpenBackpack(){if(Pit==null&&Heist==null&&Ready&&roundStarted&&!HandsUnarmed){UI.OpenLoadout();Rig.GameplayBlocked=false;}}

        void ToggleHeldItem(){if(!Ready||!roundStarted||HandsUnarmed)return;if(Pit!=null){Pit.Stage.You?.Tools.Tap();return;}if(Heist!=null){if(!Gameplay.HasWeapon)TryEquipOwnedItem(Gameplay.ActiveWeaponActionId,Gameplay.PrimaryHand);return;}/* a race: the sword stays in the hand (0.5.6) */if(PaddleHands)StowPaddles();else if(Explosives!=null&&Explosives.HeldId!=null)Explosives.Stow();else if(Consumables.HeldId!=null)Consumables.Stow();else if(Gameplay.HasWeapon)Gameplay.HolsterCurrent();else TryEquipOwnedItem(Gameplay.ActiveWeaponActionId,Gameplay.PrimaryHand);}

        void ViewAppearance(string id){if(Preview!=null&&Lobby!=null&&Lobby.Visible&&UI.Page==R23UiPage.Appearance&&id!=null)Preview.Show(id);}

        void PingWorld(){if(WorldPing==null||Heist!=null||!Ready||!roundStarted||PageBlocksGameplay||BackpackOpen||WeaponWheel!=null&&WeaponWheel.Active||!Rig.SessionFocused||!Rig.Tracking||Gameplay.Health<=0)return;var hand=ControlWeaponHand==0?Rig.Right:Rig.Left;var ray=new Ray(hand.position,R23TrackedGripPose.Forward(hand));if(TeamMarks!=null&&TeamMarks.Ready)TeamMarks.TryPlace(ray);else{WorldPing.Tick(0,true);WorldPing.TryPlace(ray);}}

        void ClearLocalEffects(){ClearCombatFeedback();if(TacticalMap!=null)TacticalMap.Close();queuedBackpackDrop=false;StowPaddles();objectiveGrips.Reset();selectedObjective=default(R23GripObjective);if(Rig!=null){Rig.LeftObjectiveGripReserved=Rig.RightObjectiveGripReserved=false;}if(PickupHints!=null)PickupHints.ClearAll();if(TeamMarks!=null)TeamMarks.ClearAll();if(Rig!=null)Rig.ReservePrimaryMarkTurn=false;if(WorldPing!=null)WorldPing.ClearAll();if(TraversalAudio!=null)TraversalAudio.ResetRound();if(Supplies!=null)Supplies.Suspend();if(Explosives!=null){Explosives.Suspend();Explosives.ClearProjectiles();}if(Gameplay!=null){Gameplay.ClearImpactMarks();Gameplay.ClearSmawProjectiles();Gameplay.SetFreeHandContactOffsets(Vector3.zero,Vector3.zero);}if(Appearance!=null)Appearance.SetFreeHandPresentationOffsets(Vector3.zero,Vector3.zero);}

        void PrepareTrackedObjectiveGrips()

        {

            bool enabled=Ready&&roundStarted&&!switchingMap&&!PageBlocksGameplay&&!BackpackOpen&&Gameplay.Health>0&&Rig.Tracking&&Rig.SessionFocused&&!Rig.Paused;

            if(WeaponWheel!=null)enabled&=!WeaponWheel.Active&&(Heist!=null||Activities.BuildActive||!R23InputProjection.WheelHeld(Rig.LeftInput,Rig.RightInput,ControlWeaponHand));

            if(TeamMarks!=null)enabled&=!TeamMarks.InputHeld;

            PrepareObjectiveGrips(Rig.LeftInput,Rig.RightInput,enabled,Rig.LeftInputReady,Rig.RightInputReady);

            Rig.GrappleHands=Gameplay;Rig.ReadTraversalRules=readTraversalRules??(readTraversalRules=()=>ActualMatchRules);Rig.TraversalInputAllowed=enabled;
            Rig.ConstructionInputAllowed=R23BuildInputRules.Eligible(enabled&&!TacticalMapOpen,Heist==null&&Gameplay.IsHolstered&&PitEmptyHand,

                Explosives!=null&&Explosives.HeldHand!=0,

                !Gameplay.ReloadHandOccupied,

                Climbing.Mantling,true);

        }

        readonly List<R23GripObjective> gripTargets=new List<R23GripObjective>();static readonly R23GripObjective[] noTargets=new R23GripObjective[0];Func<Ashfall.Integration.Playable.Match.R24PlayableMatchRules> readTraversalRules;
        public void PrepareObjectiveGrips(HandSample left,HandSample right,bool enabled,bool leftReady,bool rightReady)

        {

            Pickup6Track();var targets=gripTargets;targets.Clear();

            if(enabled&&!PaddleHands&&Gameplay!=null&&Consumables!=null)

            {

                // The source objective transfer can replace the item in its own

                // holding hand. Keep real climb/reload ownership; ordinary held

                // items reserve firing/support only at the later dispatch.

                Gameplay.UpdateInputAvailability(new R23HandsInputFrame{LeftTracked=leftReady&&left.Tracked,RightTracked=rightReady&&right.Tracked,LeftGrip=left.Grip,RightGrip=right.Grip,LeftHandReserved=Climbing.LeftAnchored,RightHandReserved=Climbing.RightAnchored});

                Consumables.UpdateInputAvailability(ConsumableInput(.00001f,true,left,right,false,false));

                if(Explosives!=null)Explosives.UpdateInputAvailability(ExplosiveInput(enabled,left,right));

                if(Supplies!=null)Supplies.UpdateInputAvailability(SupplyInput(enabled,left,right));

                for(int hand=0;hand<2;hand++)

                {

                    string id;Vector3 center;float score;

                    // World pickups belong to the configured weapon hand. The

                    // support hand may still open a held cap/peel, reload or climb.

                    if(Pickup6Aim(0,hand,Gameplay.TryReadAimedWorldWeapon(hand,out id,out center,out score),id,center,score))targets.Add(new R23GripObjective(R23GripObjectiveKind.Weapon,id,hand,Vector3.Distance((hand==0?Rig.Left:Rig.Right).position,center)));

                    if(Consumables.TryReadObjectiveGrip(hand+1,out id,out center,out score))targets.Add(new R23GripObjective(id=="open"?R23GripObjectiveKind.Open:R23GripObjectiveKind.Consumable,id,hand,score));

                    if(Pickup6Aim(1,hand,Explosives!=null&&Explosives.TryReadAimedWorldItem(hand+1,out id,out center,out score),id,center,score))targets.Add(new R23GripObjective(R23GripObjectiveKind.Explosive,id,hand,score));

                    if(Pickup6Aim(2,hand,Supplies!=null&&Supplies.TryReadObjectiveGrip(hand+1,out id,out center,out score),id,center,score))targets.Add(new R23GripObjective(R23GripObjectiveKind.Supply,id,hand,score));


                }

            }

            Pickup6SampleHints(enabled&&!PaddleHands);

            selectedObjective=objectiveGrips.Step(enabled,leftReady&&left.Tracked,rightReady&&right.Tracked,left.Grip,right.Grip,targets.Count==0?noTargets:targets.ToArray());

            if(Rig!=null){Rig.LeftObjectiveGripReserved=objectiveGrips.Reserved(0)||enabled&&Gameplay.ReloadClaimsHand(0);Rig.RightObjectiveGripReserved=objectiveGrips.Reserved(1)||enabled&&Gameplay.ReloadClaimsHand(1);}


        }

        R23ConsumableSample ConsumableInput(float seconds,bool enabled,HandSample left,HandSample right,bool leftUi,bool rightUi)

        {

            return new R23ConsumableSample{DeltaSeconds=seconds,Enabled=enabled,LeftReady=left.Tracked,RightReady=right.Tracked,LeftFree=!leftUi&&Gameplay.WorldPickupHandEligible(0)&&!Climbing.LeftAnchored,RightFree=!rightUi&&Gameplay.WorldPickupHandEligible(1)&&!Climbing.RightAnchored,LeftGrip=left.Grip,RightGrip=right.Grip};

        }

        R24SupplyInputFrame SupplyInput(bool enabled,HandSample left,HandSample right)

        {return new R24SupplyInputFrame{Enabled=enabled&&Ready&&roundStarted,LeftEligible=left.Tracked&&!Climbing.LeftAnchored&&Gameplay.WorldPickupHandEligible(0),RightEligible=right.Tracked&&!Climbing.RightAnchored&&Gameplay.WorldPickupHandEligible(1)};}

        R23ExplosiveInputFrame ExplosiveInput(bool enabled,HandSample left,HandSample right,bool itemUi=false,bool leftUi=false,bool rightUi=false)

        {

            // The gun consumer reserves an equipped grenade's hand. That reservation

            // must not feed back and disable the grenade which owns the same hand.

            bool ownLeft=Explosives!=null&&Explosives.LeftOccupied,ownRight=Explosives!=null&&Explosives.RightOccupied;

            return new R23ExplosiveInputFrame{Enabled=enabled,LeftReady=left.Tracked&&!itemUi&&!leftUi&&!Climbing.LeftAnchored&&(ownLeft||Gameplay.WorldPickupHandEligible(0)),RightReady=right.Tracked&&!itemUi&&!rightUi&&!Climbing.RightAnchored&&(ownRight||Gameplay.WorldPickupHandEligible(1)),LeftTrigger=left.Trigger,RightTrigger=right.Trigger};

        }

        void ClaimSelectedGrenade()

        {

            if(Explosives==null||selectedObjective.Kind!=R23GripObjectiveKind.Explosive)return;

            string id;Vector3 center;float distance;R23GrenadeItemState item;

            if(!Explosives.TryReadAimedWorldItem(selectedObjective.Hand+1,out id,out center,out distance)||id!=selectedObjective.Id||!Explosives.TryReadItem(id,out item)||!Explosives.CanReceivePickup(GrenadeReceiver(selectedObjective.Hand)+1)||!Pickup6MakeRoom(id,item.Kind,false,true))return;

            if(Explosives.TryPickupToHand(id,selectedObjective.Hand+1,GrenadeReceiver(selectedObjective.Hand)+1,true)){Consumables.Stow();if(Gameplay.HasWeapon)Gameplay.HolsterCurrent();RefreshSlotBudget();}

        }

        public void RefreshWorldPickupHints(bool enabled)

        {

            if(PickupHints==null)return;

            if(!enabled||!Ready){PickupHints.ClearAll();return;}

            PickupHints.Present(true,Pickup6Hint(0),Pickup6Hint(1));

        }

        R23PickupHintTarget PickupHint(int hand)

        {

            var target=default(R23PickupHintTarget);Vector3 center;string id;float score;

            Transform pose=hand==0?Rig.Left:Rig.Right;float distance=float.PositiveInfinity;

            if(Pickup6Aimed(0,hand,out id,out center,out score)){string profile=Gameplay.ResolveWeaponProfile(id)??id;R23WeaponInstanceInfo instance;Gameplay.TryReadWeaponInstance(id,out instance);target=new R23PickupHintTarget("weapon/"+id,R23InventoryPresentation.Caption(profile,R23HandsWeapons.WeaponDisplayName(profile),instance==null?1:instance.Stars),center,profile);distance=Vector3.Distance(pose.position,center);}

            if(Consumables.TryReadAimedWorldItem(hand+1,out id,out center,out score)&&score<distance)

            {var item=Consumables.InspectItem(id);if(item!=null){target=new R23PickupHintTarget("consumable/"+id,global::Ashfall.Integration.Playable.Consumables.V020ItemNames.Item(item.Kind),center);distance=score;}}

            if(Explosives!=null&&Pickup6Aimed(1,hand,out id,out center,out score)&&score<distance){R23GrenadeItemState item;if(Explosives.TryReadItem(id,out item)){target=new R23PickupHintTarget("grenade/"+id,R23GrenadeState.KindLabel(item.Kind),center);distance=score;}}

            if(Supplies!=null&&Pickup6Aimed(2,hand,out id,out center,out score)&&score<distance){R24SupplyItem item;if(Supplies.TryReadItem(id,out item))target=new R23PickupHintTarget("supply/"+id,R24SupplyState.Label(item.Family),center);}

            return target;

        }

        void Calibrated(R23CalibrationReceipt receipt){Rig.AcceptCalibratedTrackingOrigin();}

        void PositionPracticeTargets()

        {

            // main._begin_chapter creates ONE reusable dummy at this authored

            // checkpoint offset. No camera yaw, floor projection or extra row.

            Gameplay.RepositionTrainingTargets(new[]{activeSpawn+Map.transform.TransformVector(new Vector3(-3,-1,6))},Map.transform.rotation);

        }

        void ApplySettings(R23UiSettings value)

        {

            Rig.ApplySettings(PitFeet(value));if(SpeedAudio!=null)SpeedAudio.MasterVolume=value.SfxVolume;if(Voices!=null)Voices.MasterVolume=value.SfxVolume;if(Soundscape!=null)Soundscape.SetVolumes(value.MusicVolume,value.AmbienceVolume);if(Climbing!=null)Climbing.FlingPower=value.FlingPower;

            if(Calibration!=null)Calibration.SetSfxVolume(value.SfxVolume);if(Map!=null)Map.SetSfxVolume(value.SfxVolume);if(TeamLaunch!=null)TeamLaunch.SetSfxVolume(value.SfxVolume);

            if(Activities!=null){Activities.SetWalkMultiplier(value.WalkMultiplier);Activities.SetSfxVolume(value.SfxVolume);}

            if(Gameplay!=null){Gameplay.SetSfxVolume(value.SfxVolume);Gameplay.SetGripToggle(value.GripToggle);if(!Gameplay.DualWieldEnabled||Gameplay.PreferredPickupHand!=value.DominantHand)requestedDominantHand=value.DominantHand;Gameplay.PreferredPickupHand=value.DominantHand;Gameplay.SetWeaponTuning(value.MotionDamping,value.OffhandInfluence);Gameplay.SetAwpMotionDamping(value.AwpMotionDamping);Gameplay.SetAwpSensitivity(value.AwpRotationSensitivity,value.AwpTranslationSensitivity);Gameplay.ReloadArrowsEnabled=value.ReloadArrows;}HandsWeapons.R24AwpMath.ZoomMultiplier=value.AwpZoom;

            if(Explosives!=null)Explosives.SetSfxVolume(value.SfxVolume);if(JumpPads!=null)JumpPads.SetSfxVolume(value.SfxVolume);

            if(Paddles!=null)Paddles.SetSfxVolume(value.SfxVolume);if(Supplies!=null)Supplies.SetSfxVolume(value.SfxVolume);if(Consumables!=null){Consumables.SetSfxVolume(value.SfxVolume);Consumables.PreferredHand=value.DominantHand+1;}if(Gallery!=null){Gallery.SetSfxVolume(value.SfxVolume);Gallery.AwpMotionDamping=value.AwpMotionDamping;}if(TraversalAudio!=null)TraversalAudio.SetSfxVolume(value.SfxVolume);if(TeamMarks!=null)TeamMarks.SetSfxVolume(value.SfxVolume);if(HealthStations!=null)HealthStations.SetSfxVolume(value.SfxVolume);ApplyMatchSettings(value);if(flashWorldGain<1){float duck=flashWorldGain;flashWorldGain=-1;SetFlashWorldAudio(duck);}

        }

        void ViewGalleryWeapon(string id){if(Gallery==null)return;if(id==null||!Lobby.Visible)Gallery.Hide();else if(!Gallery.Show(id))Gallery.Hide();}

        void DamageConstructedCover(Collider collider,float amount){if(!roundStarted)return;if(Map!=null)Map.TryDamageCollider(collider,amount);if(Activities!=null)Activities.TryDamageCollider(collider,amount);}

        string MeleeWorldTargetId(Collider collider)

        {

            string id;bool broken;if(Map!=null&&Map.TryReadDestructible(collider,out id,out broken)&&!broken)return "map/"+Map.MapId+"/"+id;

            Ashfall.Modules.Construction.PlacedPanel panel;if(Activities!=null&&Activities.TryReadPanel(collider,out panel))return "build/"+panel.Id;

            return null;

        }

        void SelectWeapon(string id){selectedWeapon=id;if(roundStarted)UI.SetPlaying();else UI.SetLoadoutStatus("SELECTED / RETURN AND PRESS START");}

        void SelectAppearance(string id){if(Appearance!=null)Appearance.SelectStyle(id);}

        public void SelectMap(string id,bool training)

        {
            if(!Ready||switchingMap||R23MapCatalog.Find(id)==null)return;
            if(UI.SelectedMapId!=id&&(LanSession==null||LanSession.Lobby==null||LanSession.Lobby.State==Networking.R24LanLobbyState.Offline))
                UI.ApplyMapHostPreset(id);
            StartCoroutine(ChangeMap(id,training));
        }

        void MapChoiceChanged(string id){if(roundStarted)ReturnToLobby();else EndMatch();}

        bool mapHealthResetPending=true;
        // r21.1: set when the player goes back to the menu; the next solo match entry reloads the map.
        bool mapReloadOnEntry=true;
        public bool MapNeedsReload(string id){return Map==null||Map.MapId!=id||!Map.IsLoaded;}

        // 0.2.0 b3 item 12 (author): "it doesn't make sense to immediately throw you into the game when you select the map".
        // An offline map pick loads (or switches to) the map and stays in the lobby on it; START MATCH starts the match.
        void LoadMapForLobby(string id)
        {
            if(LanSession!=null&&LanSession.RouteMapEntry(id))return;
            if(!Ready||switchingMap||R23MapCatalog.Find(id)==null)return;
            EndMatch();mapHealthResetPending=true;
            StartCoroutine(ChangeMap(id,false,false));
        }
        void EnterMap(string id,bool training)

        {

            if(LanSession!=null&&LanSession.RouteMapEntry(id))return;

            if(!Ready||switchingMap||R23MapCatalog.Find(id)==null)return;

            EndMatch();mapHealthResetPending=true;

            // r21.1: entering a map from the menu always reloads it, so a changed Original GLB Textures
            // setting (or any other load-time choice) takes effect without switching to another map first.
            StartCoroutine(ChangeMap(id,false,true));

        }

        public bool EnterLanWarmup(string id,string manifestHash)

        {if(!Ready||switchingMap||Map.MapId!=id||Map.ManifestSha256!=manifestHash||!Map.IsLoaded)return false;if(LanSession!=null&&LanSession.Lobby!=null&&!LanSession.PrepareLocalInventory(LanSession.Lobby.SelectedMap.SourceRules.StartingCatalog,LanSession.Lobby.SelectedMap.SourceRules.RetainInventory))return false;EndMatch();mapHealthResetPending=true;activeSpawn=Map.WarmupSpawn;StartPlaying();return roundStarted&&Lobby!=null&&!Lobby.Visible;}

        IEnumerator ChangeMap(string id,bool training,bool enterOnReady=false)

        {

            CancelSourceArchiveEntry();EndTeamLaunch();EndMatch();if(Soundscape!=null)Soundscape.SuspendEnvironment();ClearLocalEffects();if(Explosives!=null)Explosives.ResetRound();if(WorldLoot!=null)WorldLoot.WithdrawMap();WithdrawArchiveItems();

            if(WeaponWheel!=null)WeaponWheel.Cancel();switchingMap=true;roundStarted=false;Ready=false;if(Gallery!=null)Gallery.Hide();Rig.GameplayBlocked=true;Gameplay.SetGameplayPaused(true);Consumables.CancelGestures();Consumables.SetWorldVisible(false);if(Explosives!=null){Explosives.Stow();Explosives.SetWorldVisible(false);}if(Supplies!=null)Supplies.SetWorldVisible(false);if(Preview!=null)Preview.Hide();UI.BeginLoading(R23MapCatalog.Find(id).Label);

            Activities.ResetRound();Climbing.ResetMotion();yield return null;Map.Load(id);while(Map.IsLoading)yield return null;

            if(!Map.IsLoaded){switchingMap=false;Fail(new Exception(Map.LoadError));yield break;}
            mapReloadOnEntry=false;

            mapHealthResetPending=true;activeSpawn=training?Map.GameSpawn:Map.WarmupSpawn;Rig.Head.farClipPlane=Map.CameraFarDistance;Map.SetWorldVisible(false);Lobby.Show();Rig.SetSpawn(Lobby.Spawn,Lobby.Spawn+Vector3.forward);Calibration.NotifyRootPoseReset();UI.SetMenuAnchor(Lobby.MenuAnchor);UI.Recenter();

            Gameplay.SetPracticeTargetsVisible(false);Gameplay.SetPickupHome(activeSpawn+Vector3.up*1.3f,Quaternion.identity);

            switchingMap=false;Ready=true;UI.SetSelectedMap(id);UI.ShowReady();SpawnConsumables();Consumables.SetWorldVisible(false);if(Explosives!=null)Explosives.SetWorldVisible(false);if(Supplies!=null)Supplies.SetWorldVisible(false);JumpPads.SetMap(id);if(HealthStations!=null)HealthStations.SetMap(id,true);OnSpeedMapLoaded(id);if(enterOnReady)StartPlaying();

        }

        void ToggleMenu(){if(UI!=null){if(WeaponWheel!=null)WeaponWheel.Cancel();UI.ToggleMenu();if(Rig!=null)Rig.GameplayBlocked=PlayerMotionBlocked;}}

        public void StartPlaying(){if(BeginSourceArchiveEntry())return;StartPlayingCore();}
        void StartPlayingCore(){if(LanSession!=null&&LanSession.MapEntryBlocked)return;if(Ready){if(mapHealthResetPending&&ActualMatchRules==null){if(!Gameplay.ResetMapVitals())throw new InvalidOperationException("Fresh map Health reset refused");mapHealthResetPending=false;}ClearLocalEffects();if(Gallery!=null)Gallery.Hide();if(!Gameplay.PlayerHealthViewBound&&Gameplay.Health<=0){Gameplay.ResetRound();Consumables.ResetRound();}Gameplay.SetWeaponPresentationSuppressed(false);Lobby.Hide();Map.SetWorldVisible(true);if(pendingMatch==null&&ActualMatchRules==null&&!sourceArchiveCommitting)activeSpawn=WarmupCheckpoint();UI.ClearMenuAnchor();if(Preview!=null)Preview.Hide();Rig.SetSpawn(activeSpawn,Map.Bounds.center);Calibration.NotifyRootPoseReset();PositionPracticeTargets();Gameplay.SetPracticeTargetsVisible(false);Consumables.SetWorldVisible(true);if(Explosives!=null)Explosives.SetWorldVisible(true);if(Supplies!=null)Supplies.SetWorldVisible(true);Vector3 forward=Vector3.ProjectOnPlane(Rig.Head.transform.forward,Vector3.up).normalized;if(forward.sqrMagnitude<.5f)forward=Rig.transform.forward;Gameplay.SetPickupHome(Rig.Head.transform.position+forward*.5f+Rig.Head.transform.right*.2f-Vector3.up*.42f,Quaternion.LookRotation(forward,Vector3.up));roundStarted=true;EnsureCheckpointPickups(false);if(WorldLoot!=null)WorldLoot.SetWorldEnabled(true);UI.SetPlaying();if(BeginMatch())GrantSpeedStartKitInHand();Debug.LogFormat(LogType.Log,LogOption.NoStacktrace,this,"R23 START {0} root={1} rawHead={2} origin={3}",Map.MapId,Rig.transform.position,Rig.Head.transform.localPosition,Rig.TrackingOrigin.localPosition);}}

        // SPEED Wave 3B start kit: the CUSTOM loadout rule already granted primary + sidearm/grenade + consumable

        // through the real inventory owners. Offline, put the primary in hand and top up its reserve.

        long speedStartKitSerial;

        void GrantSpeedStartKitInHand(){if(!global::Ashfall.Integration.Playable.Speed.SpeedStartingLoadout.Matches(ActualMatchRules)||!global::Ashfall.Integration.Playable.Speed.SpeedStartingLoadout.Enabled||LanSession!=null&&LanSession.Lobby!=null)return;string primary=global::Ashfall.Integration.Playable.Speed.SpeedStartingLoadout.Primary;string family=R24LanLoadout.Family(primary);if(family!=null)Gameplay.ApplyReserveSupply("speed-start-kit/"+(++speedStartKitSerial).ToString(System.Globalization.CultureInfo.InvariantCulture),family,240);Gameplay.SelectWeapon(primary);}

        public void ReturnToMapLobby(){if(!Ready||switchingMap)return;if(LanSession!=null&&LanSession.RouteMapEntry(Map.MapId))return;EndMatch();activeSpawn=Map.WarmupSpawn;StartPlaying();}

        public void ReturnToLobby(){if(!Ready)return;lanHome.Home(delegate{return LanSession!=null&&LanSession.LeaveForHome();},ReturnToLobbyCore);}
        void ReturnToLobbyCore(){mapReloadOnEntry=true;CancelSourceArchiveEntry();if(Soundscape!=null)Soundscape.SuspendEnvironment();EndTeamLaunch();EndMatch();activeSpawn=Map.WarmupSpawn;ClearLocalEffects();ResetSpeedSystems(true);if(WeaponWheel!=null)WeaponWheel.Cancel();if(Gallery!=null)Gallery.Hide();roundStarted=false;PrepareArchiveWorld(false);if(MountedRacks!=null)MountedRacks.SetWorldEnabled(false,false);if(WorldLoot!=null)WorldLoot.SetWorldEnabled(false);Rig.GameplayBlocked=true;Gameplay.SetGameplayPaused(true);Gameplay.HolsterCurrent();Gameplay.SetPracticeTargetsVisible(false);Consumables.CancelGestures();Consumables.SetWorldVisible(false);if(Explosives!=null){Explosives.Stow();Explosives.SetWorldVisible(false);}if(Supplies!=null)Supplies.SetWorldVisible(false);Activities.ResetRound();Climbing.ResetMotion();Map.SetWorldVisible(false);Lobby.Show();Rig.SetSpawn(Lobby.Spawn,Lobby.Spawn+Vector3.forward);Calibration.NotifyRootPoseReset();UI.SetMenuAnchor(Lobby.MenuAnchor);UI.BeginLoading("MENU");UI.ShowReady();}

        // Same dispatch for live tracked input and focused native probes. Objective

        // selection occurs before root motion; both consumers revalidate its ID.

        public bool StepItemInput(float seconds,HandSample left,HandSample right,bool hardware,bool blocked,bool itemUi=false,bool inspecting=false,bool leftUi=false,bool rightUi=false)

        {

            RefreshSlotBudget();haveItemAvailability=true;itemHardware=hardware;itemLeftTracked=left.Tracked;itemRightTracked=right.Tracked;

            routeObjectiveInput=true;

            try{

            if(Explosives!=null)Explosives.UpdateInputAvailability(ExplosiveInput(hardware&&!blocked&&!inspecting,left,right,itemUi,leftUi,rightUi));

            if(Supplies!=null)Supplies.UpdateInputAvailability(SupplyInput(hardware&&!blocked&&!itemUi&&!inspecting,left,right));

            if(hardware&&!blocked&&!itemUi&&!inspecting){PrepareSameHandItemReplacement();ClaimSelectedGrenade();if(Supplies!=null&&selectedObjective.Kind==R23GripObjectiveKind.Supply)Supplies.TryCollect(selectedObjective.Id,selectedObjective.Hand+1);}

            var supplies=ConsumableInput(Mathf.Clamp(seconds,.00001f,.1f),hardware&&!blocked&&!itemUi&&!inspecting,left,right,leftUi,rightUi);Consumables.Sample(supplies);

            // F2: FPV drone piloting owns the triggers (Speed/R23PlayableLoop.Speed.cs FpvTriggersBlocked).
            bool fpvTriggers=FpvTriggersBlocked(left.Trigger,right.Trigger);
            var handsInput=new R23HandsInputFrame{

                LeftTracked=hardware&&left.Tracked,RightTracked=hardware&&right.Tracked,

                RightHandReserved=PaddleHands||TapeHand(1)||rightUi||Consumables.RightOccupied||Climbing.RightAnchored||Explosives!=null&&Explosives.RightOccupied,

                LeftHandReserved=PaddleHands||TapeHand(0)||leftUi||Consumables.LeftOccupied||Climbing.LeftAnchored||Explosives!=null&&Explosives.LeftOccupied,

                LeftGrip=leftUi||itemUi?0:left.Grip,LeftTrigger=leftUi||itemUi||fpvTriggers?0:left.Trigger,LeftPrimary=!itemUi&&left.Primary,LeftSecondary=left.Secondary,LeftStickClick=left.Click,LeftStickX=itemUi?0:left.StickX,LeftStickY=itemUi?0:left.StickY,

                RightGrip=rightUi||itemUi?0:right.Grip,RightTrigger=rightUi||itemUi||fpvTriggers?0:right.Trigger,RightPrimary=!itemUi&&right.Primary,RightSecondary=right.Secondary,RightStickClick=!itemUi&&right.Click,RightStickX=itemUi?0:right.StickX,RightStickY=itemUi?0:right.StickY,ReloadRequested=!itemUi&&reloadRequested,

                NextWeaponPressed=false,RestartPressed=false};

            if(inspecting){var galleryInput=handsInput;galleryInput.LeftPrimary=galleryInput.RightPrimary=false;galleryInput.ReloadRequested=reloadRequested||right.Click;Gallery.Sample(Mathf.Clamp(seconds,0,.1f),galleryInput,hardware,Gameplay.PrimaryHand);}

            SampleDualSwap(handsInput,hardware&&!blocked&&!itemUi&&!inspecting);
            bool shot=Gameplay.TickInput(Mathf.Clamp(seconds,0,.1f),handsInput);StepPaddles(Mathf.Clamp(seconds,0,.1f),hardware,blocked,itemUi,inspecting,left,right);if(Explosives!=null)Explosives.Tick(Mathf.Clamp(seconds,0,.1f),ExplosiveInput(hardware&&!blocked&&!inspecting,left,right,itemUi,leftUi,rightUi));reloadRequested=false;return shot;

            }finally{routeObjectiveInput=false;}

        }

        void PrepareSameHandItemReplacement()

        {

            // A handedness change between objective sampling and dispatch must

            // not consume the previous hand's stale world-pickup reservation.

            int receivingHand=(selectedObjective.Kind==R23GripObjectiveKind.Weapon?Gameplay.PickupReceiver(selectedObjective.Id,selectedObjective.Hand):WorldPickupHand)+1;if(!(receivingHand==1?Rig.LeftInput.Tracked:Rig.RightInput.Tracked))return;

            bool grenadeHeld=Explosives!=null&&Explosives.HeldHand==receivingHand;

            if(!selectedObjective.Valid||Consumables.HeldHand!=receivingHand&&!grenadeHeld||selectedObjective.Kind==R23GripObjectiveKind.Open||selectedObjective.Kind==R23GripObjectiveKind.Explosive||selectedObjective.Kind==R23GripObjectiveKind.Supply)return;

            string id;Vector3 point;float score;bool valid;

            if(selectedObjective.Kind==R23GripObjectiveKind.Weapon)valid=Gameplay.TryReadAimedWorldWeapon(selectedObjective.Hand,out id,out point,out score)&&id==selectedObjective.Id&&Pickup6MakeRoom(id,id,true,false);

            else

            {

                valid=Consumables.TryReadAimedWorldItem(selectedObjective.Hand+1,out id,out point,out score)&&id==selectedObjective.Id;

                var item=valid?Consumables.InspectItem(id):null;valid=valid&&item!=null&&Pickup6MakeRoom(id,item.Kind,false,false);

            }

            if(!valid){selectedObjective=default(R23GripObjective);return;}

            if(Consumables.HeldHand==receivingHand)Consumables.Stow();

            if(grenadeHeld)Explosives.Stow();

        }

        void Update()

        {

#if UNITY_EDITOR

            if(ExternalProbePump&&Ready&&!smokeUiPump)return;

            if(ManualSmoke&&Ready&&!smokeUiPump)return;

#else

            if(ExternalProbePump&&Ready)return;

#endif

            PrepareArchiveWorld(Heist==null&&Pit==null&&Ready&&(roundStarted||SourceArchiveEntryPending)&&!switchingMap&&Lobby!=null&&!Lobby.Visible);

            if(Rig==null||UI==null)return;

            if(Gameplay!=null)ApplyDualRule();
            Rig.MenuLocomotion=Ready&&!switchingMap&&Lobby!=null&&Lobby.Visible&&UI.Page!=R23UiPage.Loading&&!Rig.CarrierActive;

            TickSourceTraining();

            var left=Rig.LeftInput;var right=Rig.RightInput;bool hardware=Rig.DisplayRunning&&Rig.Tracking&&Rig.SessionFocused;

            UI.ScrollMaps(right.StickY,Time.unscaledDeltaTime,hardware&&right.Tracked);UI.ScrollOutfits(right.StickY,Time.unscaledDeltaTime,hardware&&right.Tracked);UI.ScrollBackpack(right.StickY,Time.unscaledDeltaTime,hardware&&right.Tracked);

#if UNITY_EDITOR

            if(ManualSmoke)hardware=true;

#endif

            UI.ScrollCredits(right.StickY,Time.unscaledDeltaTime,hardware&&right.Tracked);

            // Dominant A/X closes the open backpack; consume through release so this

            // same press cannot reopen the owned wheel or reach an item action.

            int backpackHand=Gameplay==null?UI.Settings.DominantHand:ControlWeaponHand;var backpackInput=backpackHand==0?left:right;

            bool backpackCloseA=UI.SampleBackpackClose(backpackInput.Primary,hardware&&backpackInput.Tracked);

            if(backpackCloseA){if(backpackHand==0)left.Primary=false;else right.Primary=false;if(WeaponWheel!=null)WeaponWheel.Cancel();}

            bool galleryHeld=Gallery!=null&&Lobby!=null&&Lobby.Visible&&Gallery.Active&&Gallery.HoldingHand>=0;

            bool galleryLeft=galleryHeld&&(Gallery.ClaimsBothHands||Gallery.HoldingHand==0),galleryRight=galleryHeld&&(Gallery.ClaimsBothHands||Gallery.HoldingHand==1);

            // A held preview gun owns its trigger. The other hand can still use

            // the board; shooting toward it must not click a menu or release custody.

            menuPointerLeftEligible=hardware&&Rig.LeftAimTracked&&!galleryLeft;menuPointerRightEligible=hardware&&Rig.RightAimTracked&&!galleryRight;
            // 0.2.0 b3 (FEEDBACK item 1): while the map is open, the hand holding it and the laser hand (while its laser rests on the
            // board or holds a press that began there) have no menu pointer, so the home-wall buttons behind the map neither take the press nor draw their beam over it.
            if(TacticalMap!=null){if(TacticalMap.ClaimsHand(0))menuPointerLeftEligible=false;if(TacticalMap.ClaimsHand(1))menuPointerRightEligible=false;}

            if(UI.Page==R23UiPage.Weapons&&menuPointerRightEligible)UI.ScrollWeapons(right.StickY,Time.unscaledDeltaTime,Rig.RightAimPosition,R23TrackedGripPose.Forward(Rig.Right));
            bool leftUi=UI.UpdateLoadoutPointer(0,Rig.LeftAimPosition,R23TrackedGripPose.Forward(Rig.Left),left.Trigger>.65f,left.Grip>.65f,menuPointerLeftEligible);

            bool rightUi=UI.UpdateLoadoutPointer(1,Rig.RightAimPosition,R23TrackedGripPose.Forward(Rig.Right),right.Trigger>.65f,right.Grip>.65f,menuPointerRightEligible);

            if(Appearance!=null){bool lobbyWalk=Rig.MenuLocomotion;Appearance.SetPresentationState(hardware,PageBlocksGameplay&&!lobbyWalk);Appearance.SetCrouchFloor(Rig.CrouchFloorValid,Rig.CrouchFloorY);Appearance.SetFlightTrailMode(Activities!=null&&!Rig.CarrierActive&&!Climbing.LeftAnchored&&!Climbing.RightAnchored&&!Climbing.Mantling?Activities.Mode:Ashfall.Modules.Flight.FlightMode.Air);Appearance.SetMotionState(Rig.Supported,

                Rig.Swimming||Activities!=null&&Activities.Mode==Ashfall.Modules.Flight.FlightMode.Glide&&!Rig.CarrierActive&&!Climbing.LeftAnchored&&!Climbing.RightAnchored&&!Climbing.Mantling,

                Rig.MotionVelocity,Ready&&!switchingMap&&((roundStarted&&Lobby!=null&&!Lobby.Visible)||lobbyWalk));UI.SetAppearanceStatus(Appearance.SelectedStyleId,Appearance.Loading,Appearance.Failure);}

            if(Calibration!=null)UI.SetCalibrationStatus(Calibration.Status);

            if(Preview!=null)

            {

                if(Lobby.Visible&&UI.Page!=R23UiPage.Loading){Preview.Show(UI.CurrentViewedAppearanceId??Appearance.RequestedStyleId??"cinder_scout");}

                else if(Preview.Visible)Preview.Hide();

            }

            StepSoundscape(Mathf.Min(Time.unscaledDeltaTime,.25f),hardware);

            if(!Ready){if(TacticalMap!=null)TacticalMap.Close();RefreshWorldPickupHints(false);Rig.GameplayBlocked=true;Rig.ReservePrimaryMarkTurn=false;if(TraversalAudio!=null)TraversalAudio.Suspend();if(WorldPing!=null)WorldPing.ClearAll();if(TeamMarks!=null){TeamMarks.CancelInput();TeamMarks.Tick(Mathf.Max(0,Time.unscaledDeltaTime));}return;}

            TickRoundZoneSettings();TickMatch(Mathf.Max(0,Time.unscaledDeltaTime),hardware);TickTeamLaunch(Mathf.Max(0,Time.unscaledDeltaTime),hardware); TickRoundFeedback(hardware);

            StepTacticalMap(ref left,ref right,hardware);

            bool inspecting=Gallery!=null&&Gallery.Active&&Lobby.Visible;

            bool blocked=!roundStarted||PageBlocksGameplay||Gameplay.Health<=0||Rig.CarrierActive||!MatchLocalInputAllowed;bool handsBlocked=blocked||Rig.PilotSeated; // Warp Speed review: a seated pilot's grips/sticks/triggers fly the ultralight, not items, builds or menus.

            TickArchiveItems();

            if(WorldLoot!=null)WorldLoot.SetWorldEnabled(Heist==null&&Pit==null&&(!blocked||MatchLocalGhost)&&MatchLootAllowed);

            if(MountedRacks!=null)MountedRacks.SetWorldEnabled(Heist==null&&Pit==null&&roundStarted&&!switchingMap,(!blocked||MatchLocalGhost)&&MatchLootAllowed);

            Rig.ReservePrimaryMarkTurn=Heist==null&&ControlWeaponHand==1&&TeamMarks!=null&&TeamMarks.Ready&&hardware&&!handsBlocked&&!BackpackOpen&&!inspecting;

            if(TeamMarks!=null){TeamMarks.Tick(Mathf.Max(0,Time.unscaledDeltaTime),TacticalMapOpen);if(Gameplay.Health<=0)TeamMarks.ClearAll();}

            if(WorldPing!=null)WorldPing.Tick(Mathf.Clamp(Time.unscaledDeltaTime,0,.1f),hardware&&!handsBlocked);

            Rig.GameplayBlocked=PlayerMotionBlocked;Rig.PrimaryHand=ControlWeaponHand;

            Rig.RightHandOccupied=PaddleHands||TapeHand(1)||Gameplay.RightHandOccupied||Consumables.RightOccupied||Explosives!=null&&Explosives.RightOccupied||rightUi||(inspecting&&(Gallery.ClaimsBothHands||Gallery.HoldingHand==1));Rig.LeftHandOccupied=PaddleHands||TapeHand(0)||leftUi||Gameplay.LeftHandOccupied||Consumables.LeftOccupied||Explosives!=null&&Explosives.LeftOccupied||(inspecting&&(Gallery.ClaimsBothHands||Gallery.HoldingHand==0));

            Gameplay.NotifyFocus(hardware);Gameplay.SetGameplayPaused(!hardware||handsBlocked);

            if(hardware&&!handsBlocked&&requestedDominantHand>=0){if(Gameplay.PrimaryHand==requestedDominantHand||(Gameplay.HasWeapon?TryEquipOwnedItem(Gameplay.ActiveWeaponActionId,requestedDominantHand):Gameplay.SetPreferredHandWhenHolstered(requestedDominantHand)))requestedDominantHand=-1;}

            Consumables.PreferredHand=UI.Settings.DominantHand+1;

            RefreshLoadout();int wheelHand=ControlWeaponHand;var wheelTransform=wheelHand==0?Rig.Left:Rig.Right;

            var aim=new Ray(wheelTransform.position,R23TrackedGripPose.Forward(wheelTransform));

            if(WeaponWheel!=null)WeaponWheel.Step(Mathf.Clamp(Time.unscaledDeltaTime,0,.1f),R23InputProjection.WheelHeld(left,right,wheelHand),Heist==null&&!Activities.BuildActive&&hardware&&!handsBlocked&&!TacticalMapOpen&&!BackpackOpen&&!inspecting&&(TeamMarks==null||!TeamMarks.InputHeld)&&(wheelHand==0?left.Tracked:right.Tracked),aim,Rig.LocomotionAnchorPosition,wheelHand);

            if(TeamMarks!=null){var primary=wheelHand==0?left:right;TeamMarks.Sample(Mathf.Clamp(Time.unscaledDeltaTime,0,.1f),wheelHand==1&&right.Secondary,new Vector2(primary.StickX,primary.StickY),aim,Heist==null&&!Activities.BuildActive&&hardware&&!handsBlocked&&!TacticalMapOpen&&!BackpackOpen&&!inspecting&&primary.Tracked&&(WeaponWheel==null||!WeaponWheel.Active),Rig.LocomotionAnchorPosition);}

            bool bothHandsUi=BackpackOpen||TeamMarks!=null&&TeamMarks.InputHeld;
            bool wheelOpen=WeaponWheel!=null&&WeaponWheel.Active,itemUi=bothHandsUi||wheelOpen;

            Rig.LeftHandOccupied|=bothHandsUi||wheelOpen&&wheelHand==0;Rig.RightHandOccupied|=bothHandsUi||wheelOpen&&wheelHand==1;

            bool leftWallContact=hardware&&!PlayerMotionBlocked&&!PaddleHands&&!leftUi&&!itemUi&&!inspecting&&!Consumables.LeftOccupied&&(Explosives==null||!Explosives.LeftOccupied);
            bool rightWallContact=hardware&&!PlayerMotionBlocked&&!PaddleHands&&!rightUi&&!itemUi&&!inspecting&&!Consumables.RightOccupied&&(Explosives==null||!Explosives.RightOccupied);
            Vector3 leftArt=leftWallContact?Climbing.LeftContactProxy-Rig.Left.position:Vector3.zero,rightArt=rightWallContact?Climbing.RightContactProxy-Rig.Right.position:Vector3.zero;
            Vector3 leftFreeArt=leftWallContact&&!Rig.LeftHandOccupied?leftArt:Vector3.zero,rightFreeArt=rightWallContact&&!Rig.RightHandOccupied?rightArt:Vector3.zero;

            Gameplay.SetFreeHandContactOffsets(leftArt,rightArt);if(Appearance!=null)Appearance.SetFreeHandPresentationOffsets(leftFreeArt,rightFreeArt);

            if(Rig.PilotSeated)DisarmPlatform();
            Gameplay.SetWeaponPresentationSuppressed(inspecting||!roundStarted||itemUi||HandsUnarmed);

            Activities.TickStructure(Mathf.Min(Time.unscaledDeltaTime,.1f),!hardware||handsBlocked);

            if(!handsBlocked&&selectedWeapon!=null)
            {
                if(R23GrenadeState.ValidKind(selectedWeapon))
                {
                    if(Explosives!=null)
                        foreach(var grenade in Explosives.OwnedItems)
                            if(grenade.Kind==selectedWeapon && TryEquipOwnedItem(grenade.Id,ControlWeaponHand))break;
                    selectedWeapon=null;
                }
                else {Consumables.Stow();if(Gameplay.SelectWeapon(selectedWeapon))selectedWeapon=null;}
            }

            RefreshSlotBudget();

            StepItemInput(Mathf.Min(Speed.Pit.PitTest.Dt>0?Speed.Pit.PitTest.Dt:Time.unscaledDeltaTime,.1f),left,right,hardware,handsBlocked,itemUi,inspecting,leftUi,rightUi);StepCombatFeedback(Mathf.Min(Time.unscaledDeltaTime,.25f));

            RefreshWorldPickupHints(hardware&&!blocked&&!itemUi&&!inspecting&&!Rig.PilotSeated);

            if(hardware&&!blocked&&!Rig.PilotSeated)ApplyLoadoutRequests();

            RefreshLoadout();

            JumpPads.Step(new Vector3(Rig.Head.transform.position.x,Rig.transform.position.y,Rig.Head.transform.position.z),Mathf.Clamp(Time.unscaledDeltaTime,.00001f,.1f),hardware&&!blocked&&!Rig.PilotSeated&&Rig.LastFrame.Tracked,Climbing.LeftAnchored||Climbing.RightAnchored,Climbing.Mantling);

            StepSpeedSystems(Mathf.Clamp(Time.unscaledDeltaTime,.00001f,.1f),hardware,blocked);
            StepHealthDrops(hardware,blocked);

            if(hardware&&!blocked)Map.ProcessPlayerTouch(Rig.transform.position,Rig.Head.transform.position);

            if(HealthStations!=null)HealthStations.Step(new Vector3(Rig.Head.transform.position.x,Rig.transform.position.y,Rig.Head.transform.position.z),Mathf.Clamp(Time.unscaledDeltaTime,.00001f,.1f),hardware&&!blocked&&Rig.LastFrame.Tracked);

            if(TraversalAudio!=null)TraversalAudio.Tick(Mathf.Clamp(Time.unscaledDeltaTime,.00001f,.1f),Rig.Supported&&Rig.SprintTier>0,Calibration.Calibrated&&Rig.Head.transform.localPosition.y<Calibration.Receipt.TrackedStandingEye*.75f,blocked);

            if(roundStarted)UI.UpdateHud(PitHud(new R23HudSnapshot(Gameplay.Health,Gameplay.MaxHealth,Gameplay.Ammo,Gameplay.Reserve,Gameplay.HasWeapon,Gameplay.Reloading,Gameplay.ActiveWeaponName,Gameplay.Hits,Gameplay.Shield,Gameplay.MaxShield,Rig.Stamina,Rig.StaminaMaximum,Activities.Balance,Climbing.LeftAnchored||Climbing.RightAnchored?"CLIMBING":Activities.Mode.ToString(),Gameplay.Reloading||Gameplay.Ammo==0?Gameplay.ReloadInstruction:"")));

            if(!Rig.DisplayRunning&&Keyboard.current!=null&&Keyboard.current.enterKey.wasPressedThisFrame)RestartRound();

            if(Pit!=null)TickPit();else if(Heist!=null)TickSkyjack();else TickLocalWarmupFallFailsafe();

        }

        public void RestartRound(){if(!Ready||!roundStarted)return;if(Pit!=null){RestartPit();return;}if(Heist!=null){if(Heist.NoSecondTake)return;if(skyjackNet==null)AgainSkyjack();else StartSkyjack();return;}if(LanRoundBound){RestartMatch();return;}if(ActualMatchRules==null||!MatchActive){EndMatch();activeSpawn=WarmupCheckpoint();}if(WeaponWheel!=null)WeaponWheel.Cancel();queuedEquip=queuedDrop=selectedWeapon=null;Gameplay.ResetRound();Consumables.ResetRound();ResetRig();Rig.SetSpawn(activeSpawn,Map.Bounds.center);Calibration.NotifyRootPoseReset();SpawnConsumables();RefreshLoadout();roundStarted=true;UI.SetPlaying();RestartMatch();}

        void ResetRig(){ClearLocalEffects();ResetSpeedSystems(true);ResetArchiveItems();if(Paddles!=null)Paddles.Restart();inventoryCapacity=Match.R26HostSettings.StartingCapacity;RefreshSlotBudget();if(Supplies!=null)Supplies.ResetRound();if(Explosives!=null)Explosives.ResetRound();if(WorldLoot!=null)WorldLoot.ResetMapLoot();if(Rig!=null)Rig.ResetPose();if(Map!=null)Map.ResetDestructibles();if(Activities!=null)Activities.ResetRound();if(Climbing!=null)Climbing.ResetMotion();if(JumpPads!=null)JumpPads.ResetContacts();if(Calibration!=null)Calibration.NotifyRootPoseReset();}

#if !UNITY_ANDROID || UNITY_EDITOR // there is no flat screen on the headset, and one OnGUI costs a pass of its own every frame
        void OnGUI(){if(Failure!=null)GUI.Label(new Rect(12,12,1000,160),"Warp Speed VR could not load:\n"+Failure);else if(Ready&&!Rig.DisplayRunning)GUI.Label(new Rect(12,12,1000,70),"Connect Quest Link / OpenXR. VR menu: point and release trigger. Left Menu opens settings. Hold A/X: owned wheel; B/Y: mark wheel; support B/Y: quick ping.");}
#endif

        bool menuPointerLeftEligible,menuPointerRightEligible;

        [BeforeRenderOrder(1300)]

        void RefreshMenuPointerPresentation()

        {

            if(!isActiveAndEnabled||UI==null||Rig==null)return;

            bool focused=Rig.Tracking&&Rig.SessionFocused;

            UI.RefreshPointerPresentation(0,Rig.LeftAimPosition,R23TrackedGripPose.Forward(Rig.Left),focused&&menuPointerLeftEligible);

            UI.RefreshPointerPresentation(1,Rig.RightAimPosition,R23TrackedGripPose.Forward(Rig.Right),focused&&menuPointerRightEligible);

        }

        void OnEnable(){Application.onBeforeRender+=RefreshMenuPointerPresentation;}

        void OnDisable()

        {

            Application.onBeforeRender-=RefreshMenuPointerPresentation;ClearCombatFeedback();

            if(UI!=null){UI.RefreshPointerPresentation(0,Vector3.zero,Vector3.forward,false);UI.RefreshPointerPresentation(1,Vector3.zero,Vector3.forward,false);}

        }

        void OnDestroy(){CancelSourceArchiveEntry();Application.onBeforeRender-=RefreshMenuPointerPresentation;DisposeCombatFeedback();DisposeSpeedSystems();if(LanSession!=null)LanSession.Shutdown();DisposeMatch();if(TeamLaunch!=null)TeamLaunch.Dispose();if(UI!=null){UI.MapLobbyRequested-=ReturnToMapLobby;UI.PaddlesRequested-=TogglePaddles;UI.BackpackDropRequested-=QueueBackpackDrop;UI.WeaponViewed-=ViewGalleryWeapon;UI.AppearanceViewed-=ViewAppearance;}if(WeaponWheel!=null)WeaponWheel.Cancel();if(Gameplay!=null){Gameplay.WorldHit-=DamageConstructedCover;if(TraversalAudio!=null)Gameplay.SurfaceImpact-=TraversalAudio.PlayImpact;Gameplay.Restarted-=ResetRig;if(Appearance!=null)Appearance.GloveMaterialChanged-=Gameplay.SetGloveMaterial;}if(Rig!=null){Rig.MenuPressed-=ToggleMenu;Rig.PingPressed-=PingWorld;}if(UI!=null){}if(Soundscape!=null)Soundscape.Shutdown();if(Map!=null)Map.DisposeMap();}

        public R24VRRevivePaddles Paddles{get;private set;}

        // Mode/network owners can supply actual eligible allies and completed

        // authoritative revival. The local FFA default never fabricates a target.

        public Func<R24ReviveTarget[]> ReviveTargetProvider;

        public Func<string,bool> CompleteRevive;

        bool haveItemAvailability,itemHardware,itemLeftTracked,itemRightTracked;

        bool PaddleHands{get{return Paddles!=null&&Paddles.State.Active;}}

        R24ReviveTarget[] ActualReviveTargets(){return ReadActualTrainingAndAllies();}

        bool CompleteActualRevive(string id){if(!CompleteTrainingOrAllyRevive(id))return false;if(!LanRoundBound&&roundStarted)Speed.FlightLog.NoteRevive();return true;}

        bool ReviveLineClear(Float3 from,Float3 to){var a=new Vector3(from.X,from.Y,from.Z);var b=new Vector3(to.X,to.Y,to.Z);return Rig.HeadCollision!=null&&!Rig.HeadCollision.Ray(a,b,out reviveRay);}

        RaycastHit reviveRay;

        void InitializePaddles(){Paddles=new GameObject("R24 actual reusable revive gear").AddComponent<R24VRRevivePaddles>();Paddles.transform.SetParent(transform,false);Paddles.Initialize(ActualReviveTargets,ReviveLineClear,CompleteActualRevive);Paddles.SetSfxVolume(UI.Settings.SfxVolume);UI.PaddlesRequested+=TogglePaddles;UI.BackpackDropRequested+=QueueBackpackDrop;}

        bool PaddleAllowed(bool tracked){return Pit==null&&Heist==null&&Ready&&!HandsUnarmed&&roundStarted&&!switchingMap&&tracked&&Gameplay.Health>0&&!PageBlocksGameplay&&!BackpackOpen&&!Climbing.Mantling&&!Climbing.LeftAnchored&&!Climbing.RightAnchored&&Rig.HeadCollision!=null&&Rig.HeadCollision.Clear(Rig.Head.transform.position,Vector3.zero);}

        public bool EquipPaddles(){bool tracked=haveItemAvailability?itemHardware&&itemLeftTracked&&itemRightTracked:Rig!=null&&Rig.SessionFocused&&Rig.Tracking&&Rig.LeftInput.Tracked&&Rig.RightInput.Tracked;if(Paddles==null||!Paddles.Ready||!PaddleAllowed(tracked))return false;Consumables.Stow();if(Explosives!=null)Explosives.Stow();if(Gameplay.HasWeapon)Gameplay.HolsterCurrent();bool accepted=Paddles.Equip(true);if(accepted)UI.SetPaddlesStatus("REVIVE PADDLES");return accepted;}

        public void StowPaddles(){if(Paddles!=null)Paddles.Stow();if(Gameplay!=null)Gameplay.SamplePaddleAuthority(0,false,false,false,false,new Float3(),new Float3(),new Float3(),new Float3());if(UI!=null)UI.SetPaddlesStatus("");}

        void TogglePaddles(){if(PaddleHands)StowPaddles();else if(!EquipPaddles())UI.SetLoadoutStatus("FREE BOTH TRACKED HANDS TO EQUIP PADDLES");}

        static Float3 PF(Vector3 p){return new Float3(p.x,p.y,p.z);}

        static R23ShotPose Pose(Transform t,bool corrected=false){var q=corrected?t.rotation*R23TrackedGripPose.LocalRotation:t.rotation;return new R23ShotPose(PF(t.position),PF(q*Vector3.right),PF(q*Vector3.up),PF(q*Vector3.forward));}

        void StepPaddles(float dt,bool hardware,bool blocked,bool itemUi,bool inspecting,HandSample leftInput,HandSample rightInput){if(Paddles==null||!Paddles.Ready)return;bool active=PaddleHands;bool tracked=hardware&&leftInput.Tracked&&rightInput.Tracked;bool allowed=PaddleAllowed(tracked)&&!itemUi&&!inspecting&&!blocked;bool paused=!hardware||blocked;var leftPose=R24VRRevivePaddles.FromCorrectedGrip(Pose(Rig.Left,true));var rightPose=R24VRRevivePaddles.FromCorrectedGrip(Pose(Rig.Right,true));Paddles.SharedTouch=LanRoundBound&&ActualMatchRules!=null&&ActualMatchRules.Mode=="revive";Paddles.Step(dt,allowed,paused,Pose(Rig.transform),leftPose,rightPose,Rig.Head);if(active){Gameplay.SamplePaddleAuthority(dt,true,allowed,paused,Paddles.State.Facing,leftPose.Origin,rightPose.Origin,PF(Rig.transform.InverseTransformPoint(new Vector3(leftPose.Origin.X,leftPose.Origin.Y,leftPose.Origin.Z))),PF(Rig.transform.InverseTransformPoint(new Vector3(rightPose.Origin.X,rightPose.Origin.Y,rightPose.Origin.Z))));UI.SetPaddlesStatus(Paddles.PresentedRemaining>0?"PADDLES READY "+Paddles.PresentedRemaining.ToString("F1")+"s":"PADDLES CHARGE "+Mathf.RoundToInt(Paddles.PresentedCharge*100)+"%");}}

    }

}

#endif

