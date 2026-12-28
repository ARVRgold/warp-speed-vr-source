#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    // No InputManager, EventSystem or physics collider dependency. The rig supplies tracked rays.
    public sealed partial class R23VrUI : MonoBehaviour
    {
        sealed class Label { public TextMesh Text;public float Height,MaxWidth;public bool CenterGlyphY;public float TargetY; }
        sealed class Button { public Transform Surface;public Vector2 Size;public Action Action;public Renderer Renderer,Edge,Focus;public Transform Marker;public Renderer[] Frames;public bool Enabled,SelectionEdgeOnly;public string OwnedId,Help;public int SoundId;public Color Normal,Hover,Ink;public TextMesh Caption;public Action<float> SliderChanged; }
        sealed class NumericRow {public Func<string> Caption;public Func<float> Value;public float Min,Max;public TextMesh Text;public Transform Fill,Knob;public float Width;}
        sealed class LoadoutCard {public int Slot;public string Family;public TextMesh Title,Detail;public Button Button;}
        readonly List<Label> labels=new List<Label>();
        readonly List<Button> buttons=new List<Button>();
        readonly List<Material> materials=new List<Material>();
        readonly R23LoadoutGesture loadoutGesture=new R23LoadoutGesture{ThrowDrops=true}; // 0.2.0 step 10: grip takes, throw drops
        readonly R23MenuAudioEdges soundEdges=new R23MenuAudioEdges();
        R23MenuAudio menuAudio;
        readonly List<LoadoutCard> loadoutCards=new List<LoadoutCard>();
        R23OwnedLoadout ownedLoadout=new R23OwnedLoadout(null);
        TextMesh loadoutStatusText,paddlesStatusText;string loadoutStatus="";
        Func<Vector3> locomotionAnchorProvider;Vector3 lastLoadoutAnchor;bool haveLoadoutAnchor;
        readonly bool[] held=new bool[2],armed=new bool[2];
        readonly Button[] pressed=new Button[2],hovered=new Button[2];
        readonly Transform[] dots=new Transform[2];
        readonly LineRenderer[] beams=new LineRenderer[2];
        readonly Button[] sliderDrag=new Button[2];
        Button focusButton;
        readonly List<NumericRow> numericRows=new List<NumericRow>();
        readonly Dictionary<string,Material> iconMaterials=new Dictionary<string,Material>();
        readonly Dictionary<string,Texture2D> inventoryTextures=new Dictionary<string,Texture2D>();
        readonly Dictionary<string,R23BackpackResource> backpackResources=new Dictionary<string,R23BackpackResource>();
        readonly Dictionary<Transform,float> barOrigins=new Dictionary<Transform,float>();
        Transform shieldGroup,staminaGroup,buildGroup;
        Transform menuAnchor,staminaFill;readonly List<TextMesh> compass=new List<TextMesh>();
        bool preferenceDirty;float nextPreferenceSave;
        Camera view;Transform panel,hud,shroud;Font font;Material fontMaterial,flatMaterial;
        TextMesh title,detail,healthText,shieldText,staminaText,resourceText;
        Transform healthFill,progressFill,shieldFill;
        R23HudSnapshot snapshot;
        readonly List<R23WeaponOption> options=new List<R23WeaponOption>();
        readonly R23MapSelection mapSelection=new R23MapSelection();
        int mapPage;
        readonly List<R23AppearanceOption> appearanceOptions=new List<R23AppearanceOption>();
        int appearancePage,settingsPage=-1,weaponChoice;
        string appearanceStatus="",appearanceSelected="";
        string calibrationStatus="HOLD STILL TO NORMALIZE HEIGHT";
        string map="MAP",stage="LOADING MAP",failure="";
        string viewedWeaponId,viewedAppearanceId;
        float progress;
        R23UiPage returnPage=R23UiPage.Ready;
        bool initialized;
        public R23UiPage Page { get;private set; }
        public R23UiSettings Settings { get;private set; }
        public R23MenuAudio MenuAudio {get{return menuAudio;}}
        public bool BlocksGameplay { get { return Page!=R23UiPage.Playing; } }
        public bool PointerOverUi { get { return hovered[0]!=null||hovered[1]!=null; } }
        public event Action StartRequested,RestartRequested,ReloadRequested,RecalibrationRequested,MainMenuRequested,MapLobbyRequested;
        public event Action<string> WeaponSelected,AppearanceSelected;
        public event Action<string> WeaponViewed;
        bool ViewingGearStand {get{return Page==R23UiPage.Weapons||(Page==R23UiPage.Ready&&preMatchKitOpen);}}
        public string CurrentViewedWeaponId {get{return ViewingGearStand?viewedWeaponId:null;}}
        public event Action<string> AppearanceViewed;
        public string CurrentViewedAppearanceId {get{return Page==R23UiPage.Appearance?viewedAppearanceId:null;}}
        public event Action<string,bool> MapSelected;
        // 0.2.0 b3 item 12: an offline pick on the map page loads that map and leaves you in the lobby on it (menu wall,
        // map selected, no warm-up entry, no match). START MATCH starts the match. Falls back to MapSelected if unbound.
        public event Action<string> MapPicked;
        public event Action<string> MapChoiceChanged;
        public string SelectedMapId {get{return mapSelection.Selected==null?null:mapSelection.Selected.Id;}}
        public event Action<R23UiSettings> SettingsChanged;
        public event Action<string,int> EquipRequested;
        public event Action<string> DropRequested;
        public event Action<string> ResourceDropRequested;
        public event Action PaddlesRequested;
        string paddlesStatus="";
        public void SetPaddlesStatus(string value)
        {paddlesStatus=Clean(value,80);if(paddlesStatusText!=null){paddlesStatusText.text=paddlesStatus;paddlesStatusText.gameObject.SetActive(!String.IsNullOrEmpty(paddlesStatus));}}
        void RequestPaddles(){CloseBackpack();if(PaddlesRequested!=null)PaddlesRequested();}

        public void Initialize(Camera trackedCamera)
        {
            if(initialized)throw new InvalidOperationException("UI already initialized");
            if(trackedCamera==null)throw new ArgumentNullException("trackedCamera");
            initialized=true;view=trackedCamera;Progression.ProgressionRuntime.Awarded+=PickOnAward;Settings=R23UiPreferences.Load();
            menuAudio=Child(transform,"R23 owned source menu audio").gameObject.AddComponent<R23MenuAudio>();menuAudio.Initialize(Settings.SfxVolume);
            var shader=Resources.Load<Shader>("R23VrUi");
            if(shader==null)throw new InvalidOperationException("R23VrUi shader resource missing");
            flatMaterial=new Material(shader);materials.Add(flatMaterial);flatMaterial.renderQueue=4101;
            font=Resources.Load<Font>("R23InventoryUI");
            if(font==null)throw new InvalidOperationException("Original Godot UI font missing");
            fontMaterial=new Material(shader);materials.Add(fontMaterial);fontMaterial.SetFloat("_Font",1);fontMaterial.renderQueue=4102;RefreshFont(font);Font.textureRebuilt+=RefreshFont;
            panel=Child(transform,"R23 eye-level menu");
            hud=Child(view.transform,"R23 readable combat HUD");hud.localPosition=new Vector3(0,-.29f,1.1f);
            shroud=Quad(view.transform,"Opaque loading backdrop",new Vector3(0,0,.25f),new Vector2(8,8),Hex(R25Theme.Void));
            var shroudMaterial=new Material(flatMaterial);materials.Add(shroudMaterial);shroudMaterial.renderQueue=4100;shroud.GetComponent<Renderer>().sharedMaterial=shroudMaterial;
            var beamMaterial=new Material(flatMaterial);materials.Add(beamMaterial);beamMaterial.renderQueue=4104;
            for(int i=0;i<2;i++)
            {
                dots[i]=Quad(transform,"UI pointer "+i,Vector3.zero,new Vector2(.014f,.014f),Color.white);dots[i].GetComponent<Renderer>().sharedMaterial=beamMaterial;dots[i].GetComponent<Renderer>().sortingOrder=PointerOrder+1;dots[i].GetComponent<MeshFilter>().sharedMesh=LaserDot();dots[i].gameObject.SetActive(false);
                var beam=new GameObject("R23 interactive hand laser "+i);beam.transform.SetParent(transform,false);beams[i]=beam.AddComponent<LineRenderer>();beams[i].sharedMaterial=beamMaterial;
                beams[i].useWorldSpace=true;beams[i].positionCount=2;beams[i].startWidth=.002f;beams[i].endWidth=.001f;beams[i].startColor=Hex(R25Theme.Ember);beams[i].endColor=Hex(R25Theme.Ember);beams[i].sortingOrder=PointerOrder;beams[i].enabled=false;
            }
            BeginLoading("MAP");
        }
        // The sheets of the wall sort their paper layers with orders from 100 up to several hundred (LayerHomeWall); the laser at 126 went under all but the lowest of them.
        const int PointerOrder=30000;
        void RefreshFont(Font rebuilt) { if(rebuilt==font&&fontMaterial!=null)fontMaterial.mainTexture=font.material.mainTexture; }
        public void BeginLoading(string mapName) { Require();map=Clean(mapName,32);progress=0;stage="LOADING MAP";SetPage(R23UiPage.Loading); }
        public void SetLoadingProgress(string phase,float fraction)
        { if(Page!=R23UiPage.Loading)return;stage=Clean(phase,40);progress=Mathf.Clamp01(float.IsNaN(fraction)?0:fraction);if(detail!=null)detail.text=LoadingLine();SetBar(progressFill,progress,.98f); }
        public void ShowReady() { Require();if(Page==R23UiPage.Loading)SetPage(R23UiPage.Ready); }
        public void ShowFailure(string message) { Require();failure=Clean(message,76);SetPage(R23UiPage.Error); }
        public void SetPlaying() { Require();if(snapshot!=null&&snapshot.Health<=0)snapshot=null;SetPage(R23UiPage.Playing); }
        public void ToggleMenu()
        {
            Require();if(Page==R23UiPage.Playing)SetPage(R23UiPage.Pause);
            else if(Page==R23UiPage.Pause||Page==R23UiPage.Settings||Page==R23UiPage.Weapons||Page==R23UiPage.Appearance||Page==R23UiPage.Maps||Page==R23UiPage.Loadout||Page==R23UiPage.SpawnChoice||Page==R23UiPage.MatchRules||Page==R23UiPage.Credits)SetPage(returnPage==R23UiPage.Ready?R23UiPage.Ready:R23UiPage.Playing);
        }
        public void OpenSettings() { settingsPage=-1;OpenSubpage(R23UiPage.Settings); }
        public void OpenWeaponSettings(){settingsPage=2;OpenSubpage(R23UiPage.Settings);}
        // Actual item_catalog_ui_088 follows the locomotion anchor translation,
        // preserving the board's opened yaw/height instead of following tracked head motion.
        public void SetLocomotionAnchorProvider(Func<Vector3> provider)
        {Require();locomotionAnchorProvider=provider;SnapshotLoadoutAnchor();}
        void SnapshotLoadoutAnchor()
        {haveLoadoutAnchor=false;if(Page!=R23UiPage.Loadout||locomotionAnchorProvider==null)return;var at=locomotionAnchorProvider();if(Finite(at)){lastLoadoutAnchor=at;haveLoadoutAnchor=true;}}
        void FollowLoadoutAnchor()
        {
            if(Page!=R23UiPage.Loadout||locomotionAnchorProvider==null){haveLoadoutAnchor=false;return;}
            var at=locomotionAnchorProvider();if(!Finite(at)){haveLoadoutAnchor=false;return;}
            if(haveLoadoutAnchor)panel.position+=at-lastLoadoutAnchor;
            lastLoadoutAnchor=at;haveLoadoutAnchor=true;
        }
        public void SetMenuAnchor(Transform worldAnchor){Require();menuAnchor=worldAnchor;Recenter();}
        public void ClearMenuAnchor(){Require();menuAnchor=null;Recenter();}
        public void SetCalibrationStatus(string value)
        {Require();string status=Clean(value,48);if(status==calibrationStatus)return;calibrationStatus=status;if(Page==R23UiPage.Settings)Build();}
        public void OpenWeapons() { OpenGear(); } // 0.2.0: the GEAR clipboard sheet (V020VrUI.Gear.cs)
        // Browse only: the same inspected profile/caption as the arrows, with no equip request.
        public bool BrowseWeapon(string id)
        {
            Require();if(!ViewingGearStand)return false;
            for(int i=0;i<options.Count;i++)if(options[i].Id==id){ViewWeaponChoice(i);return true;}
            if(Array.IndexOf(Speed.SpeedStartingLoadout.Consumables,id)>=0||Array.IndexOf(Speed.SpeedStartingLoadout.Primaries,id)>=0||Array.IndexOf(Speed.SpeedStartingLoadout.Sidearms,id)>=0)
            {GearView(id);Build();return true;}
            return false;
        }
        // Legacy host request seam. Source gallery has no visible weapon grant button.
        public bool RequestWeaponSelection(string id)
        {
            Require();foreach(var option in options)if(option.Id==id&&option.Available){if(WeaponSelected!=null)WeaponSelected(id);return true;}return false;
        }
        // Retained input/test seam; gameplay HUD itself has no menu/reload buttons.
        public void RequestReload(){Require();if(Page==R23UiPage.Playing&&ReloadRequested!=null)ReloadRequested();}
        public void OpenLoadout(){loadoutStatus="";OpenSubpage(R23UiPage.Loadout);}
        public void SetBackpackResources(IEnumerable<R23BackpackResource> values)
        {Require();backpackResources.Clear();if(values!=null)foreach(var row in values)if(row!=null)backpackResources[row.Family]=row;if(Page==R23UiPage.Loadout)RefreshLoadoutCards();}
        public void SetOwnedLoadout(IEnumerable<R23LoadoutOption> values,int capacity=3)
        {
            Require();var next=new R23OwnedLoadout(values,capacity);bool changed=!ownedLoadout.SameIdentity(next);ownedLoadout=next;
            if(changed){loadoutGesture.Reset();if(Page==R23UiPage.Loadout)Build();}
            else if(Page==R23UiPage.Loadout)RefreshLoadoutCards();
        }
        public void SetLoadoutStatus(string value)
        {Require();loadoutStatus=Clean(value,55);if(loadoutStatusText!=null)loadoutStatusText.text=LoadoutLine();}
        public void OpenMaps(){RefreshMaps();ResetMapSearch();OpenSubpage(R23UiPage.Maps);}
        public void SetMapOptions(IEnumerable<R23MapOption> values)
        {
            Require();mapSelection.SetOptions(values);
            if(Page==R23UiPage.SpawnChoice&&!mapSelection.ChoosingSpawn)SetPage(R23UiPage.Ready);
            else if(Page==R23UiPage.Maps||Page==R23UiPage.Ready||Page==R23UiPage.SpawnChoice)Build();
        }
        // Host synchronization only: no choice, loading, entry or Start event is emitted.
        public bool SetSelectedMap(string id)
        {
            Require();if(!mapSelection.Select(id))return false;
            if(Page==R23UiPage.SpawnChoice)SetPage(R23UiPage.Ready);else if(Page==R23UiPage.Ready||Page==R23UiPage.Maps)Build();return true;
        }
        public bool ChooseMap(string id)
        {
            Require();if(Page!=R23UiPage.Maps||LanMapHostOnly)return false;
            if(!mapSelection.Select(id))return false;
            ApplyMapHostPreset(id);
            if(lanState!=Networking.R24LanLobbyState.Offline){SetPage(returnPage==R23UiPage.Ready?R23UiPage.Ready:R23UiPage.Pause);if(MapSelected!=null)MapSelected(SelectedMapId,false);return true;}
            R23UiPreferences.SaveMap(id);
            returnPage=R23UiPage.Ready;SetPage(R23UiPage.Ready);
            if(MapChoiceChanged!=null)MapChoiceChanged(SelectedMapId);
            // A map choice enters its lobby, never its game spawn or match rules.
            if(MapPicked!=null){MapPicked(SelectedMapId);return true;}
            if(MapSelected!=null)MapSelected(SelectedMapId,false);return true;
        }
        // Compatibility entry seam; no spawn-choice modal is shown anymore.
        public void OpenSpawnChoice(){RequestMapLobby();}
        public bool ConfirmMapSpawn(bool gameSpawn){return RequestMapLobby();}
        public bool RequestMapLobby()
        {
            Require();var request=mapSelection.LobbyEntry();
            if(request==null||LanMapHostOnly||Page==R23UiPage.Loading||Page==R23UiPage.Error||Page==R23UiPage.Dead||MapSelected==null)return false;
            SetPage(R23UiPage.Ready);if(MapChoiceChanged!=null&&lanState==Networking.R24LanLobbyState.Offline)MapChoiceChanged(request.Id);MapSelected(request.Id,false);return true;
        }
        // Pressing START MATCH opens the 3-slot pre-match loadout picker right before launching (not on the main menu).
        public void RequestStart()
        {
            Require();
            if (Page == R23UiPage.Ready && !preMatchKitOpen && ShouldShowPreMatchKit())
            {
                OpenPreMatchLoadout();
                return;
            }
            preMatchKitOpen = false;
            RequestMatchStart();
        }
        // Retained explicit legacy host API; it is not drawn by the new lobby flow.
        public void RequestLegacyStart(){Require();if(StartRequested!=null)StartRequested();}
        readonly R24BackpackCloseGesture backpackCloseGesture=new R24BackpackCloseGesture();
        public bool SampleBackpackClose(bool aHeld,bool eligible)
        {Require();bool consume=backpackCloseGesture.Sample(aHeld,eligible,Page==R23UiPage.Loadout);if(backpackCloseGesture.CloseRequested)CloseBackpack();return consume;}
        public void OpenAppearance() { ResetOutfitSearch();RefreshSkins();OpenSubpage(R23UiPage.Appearance); }
        void OpenSubpage(R23UiPage page)
        {
            Require();if(Page==R23UiPage.Loading||Page==R23UiPage.Error||Page==R23UiPage.Dead)return;
            if(Page==R23UiPage.Ready)returnPage=R23UiPage.Ready;
            else if(Page==R23UiPage.Playing||Page==R23UiPage.Pause)returnPage=R23UiPage.Pause;
            SetPage(page);
        }
        public void SetSettings(R23UiSettings value)
        { Require();if(value==null)throw new ArgumentNullException("value");FlushPreferences();Settings=value;menuAudio.SetSfxVolume(value.SfxVolume);if(Page==R23UiPage.Settings)Build(); }
        public void SetWeaponOptions(IEnumerable<R23WeaponOption> values)
        {
            Require();string previous=options.Count>0?options[Mathf.Clamp(weaponChoice,0,options.Count-1)].Id:null;options.Clear();if(values!=null)foreach(var option in values)if(option!=null)options.Add(option);
            weaponChoice=0;for(int i=0;i<options.Count;i++)if(options[i].Id==previous){weaponChoice=i;break;}
            if(Page==R23UiPage.Weapons)Build();
        }
        public void SetAppearanceOptions(IEnumerable<R23AppearanceOption> values)
        {
            Require();string previous=CurrentViewedAppearanceId??appearanceSelected;
            appearanceOptions.Clear();if(values!=null)foreach(var option in values)if(option!=null)appearanceOptions.Add(option);
            appearancePage=0;for(int i=0;i<appearanceOptions.Count;i++)if(appearanceOptions[i].Id==previous){appearancePage=i;break;}SyncOutfitListAfterOptionsChanged();
            if(Page==R23UiPage.Appearance)Build();
        }
        public bool BrowseAppearance(string id)
        {
            Require();if(Page!=R23UiPage.Appearance)return false;for(int i=0;i<appearanceOptions.Count;i++)if(appearanceOptions[i].Id==id&&appearanceOptions[i].Available){appearancePage=i;SyncOutfitScrollToViewed();Build();return true;}return false;
        }
        // Same inspected-card handler; changes the preview, not the worn style.
        public bool CycleAppearance(int direction)
        {
            Require();if(Page!=R23UiPage.Appearance||appearanceOptions.Count==0||direction==0)return false;
            if(filteredOutfits.Count>0)
            {
                int cur=IndexInFiltered(CurrentSelectedAppearanceId);
                int next=cur<0?(direction>0?0:filteredOutfits.Count-1):(cur+(direction>0?1:-1)+filteredOutfits.Count)%filteredOutfits.Count;
                return BrowseAppearance(filteredOutfits[next].Id);
            }
            return BrowseAppearance(appearanceOptions[(appearancePage+(direction>0?1:-1)+appearanceOptions.Count)%appearanceOptions.Count].Id);
        }
        // Coordinator-only callable check. Uses the real arrow path and host frame binding;
        // it never calls Preview.Show or changes the player's equipped appearance itself.
        public IEnumerator CheckAppearancePreviewChange(R23AppearancePreview preview,Action<string> report,float timeoutSeconds=30)
        {
            Require();if(preview==null)throw new ArgumentNullException("preview");
            if(appearanceOptions.Count<2)throw new InvalidOperationException("Preview change check requires two real styles");
            var savedPage=Page;int savedChoice=appearancePage;string firstMeshes=null,firstMaterials=null;
            try
            {
                OpenAppearance();if(Page!=R23UiPage.Appearance)throw new InvalidOperationException("Appearance menu unavailable");
                for(int step=0;step<2;step++)
                {
                    if(!CycleAppearance(step==0?1:-1))throw new InvalidOperationException("Outfit card selection rejected");
                    string expected=CurrentViewedAppearanceId;float deadline=Time.realtimeSinceStartup+Mathf.Clamp(timeoutSeconds,1,120);
                    yield return null;yield return null;
                    while(!preview.Ready||preview.Loading||preview.SelectedStyleId!=expected)
                    {
                        if(Page!=R23UiPage.Appearance)throw new InvalidOperationException("Appearance page closed during preview check");
                        if(preview.Failure!=null)throw new InvalidOperationException(preview.Failure);
                        if(Time.realtimeSinceStartup>deadline)throw new InvalidOperationException("Preview did not follow arrow "+expected+"; actual request="+preview.RequestedStyleId+" loaded="+preview.SelectedStyleId+". Check root CurrentViewedAppearanceId binding.");
                        yield return null;
                    }
                    yield return null;var receipt=preview.InspectPresentation();
                    if(receipt==null||receipt.ProfileId!=expected||receipt.RequestedId!=expected||receipt.VisibleRenderers<1||!receipt.HeadVisible)
                        throw new InvalidOperationException("Preview caption changed without a visible committed full-size source asset: "+expected);
                    if(step==0){firstMeshes=receipt.MeshNames;firstMaterials=receipt.MaterialNames;}
                    else if(firstMeshes==receipt.MeshNames&&firstMaterials==receipt.MaterialNames)throw new InvalidOperationException("Both arrow choices retained the same rendered mesh/material identities");
                    if(report!=null)report("PASS outfit selection "+expected+" actualProfile="+receipt.ProfileId+" visibleRenderers="+receipt.VisibleRenderers+" headVisible="+receipt.HeadVisible);
                }
            }
            finally
            {
                appearancePage=savedChoice;
                if(Page==R23UiPage.Appearance)SetPage(savedPage);
            }
        }
        public void SetAppearanceStatus(string selectedId,bool loading,string error=null)
        {
            Require();string status=!string.IsNullOrEmpty(error)?"LOAD FAILED / "+Clean(error,44):(loading?"LOADING APPEARANCE...":"");OutfitStatusSync(selectedId,loading,status);
            if(appearanceSelected==(selectedId??"")&&appearanceStatus==status)return;
            // Player load status must not rebuild the independent browsed preview or rearm its buttons.
            appearanceSelected=selectedId??"";appearanceStatus=status;
        }
        public void UpdateHud(R23HudSnapshot value)
        {
            Require();if(value==null)throw new ArgumentNullException("value");snapshot=value;
            if(R24MatchLifeText.UseLegacyDeathModal(value.Health<=0,localMatchLife,authoritativeHealthPending)&&Page!=R23UiPage.Loading&&Page!=R23UiPage.Error&&Page!=R23UiPage.Dead)SetPage(R23UiPage.Dead);
            if(healthText!=null)healthText.text=Mathf.CeilToInt(Mathf.Max(0,value.Health)).ToString();
            if(shieldText!=null)shieldText.text=value.Shield>=0?Mathf.CeilToInt(value.Shield).ToString():"";
            if(resourceText!=null)resourceText.text=value.BuildCharges>=999?"\u221e":value.BuildCharges.ToString();
            if(shieldGroup!=null)shieldGroup.gameObject.SetActive(value.Shield>=0);PositionCompactMatchHud();
            if(staminaGroup!=null)staminaGroup.gameObject.SetActive(value.Stamina>=0);
            if(buildGroup!=null)buildGroup.gameObject.SetActive(value.BuildCharges>=0);
            SetBar(healthFill,value.MaxHealth>0?Mathf.Clamp01(value.Health/value.MaxHealth):0,.29f);
            SetBar(shieldFill,value.MaxShield>0?Mathf.Clamp01(Mathf.Max(0,value.Shield)/value.MaxShield):0,.29f);
            UpdateSprintOrJetFuel(value);
            if(hudBand!=null)hudBand.SetVitals(value.Health,value.MaxHealth,value.Shield,value.MaxShield,value.Stamina,value.MaxStamina,value.BuildCharges);
        }
        // Call once per hand per frame, including tracked=false on tracking loss. Click activates on release.
        // Return true for a ray over a UI button, so the input owner can suppress firing/pickup.
        public bool UpdatePointer(Vector3 origin,Vector3 direction,bool selectHeld,bool tracked=true)
        { return UpdatePointer(0,origin,direction,selectHeld,tracked); }
        public bool UpdatePointer(int hand,Vector3 origin,Vector3 direction,bool selectHeld,bool tracked=true)
        { V030Peek.Aim(hand,origin,direction);return UpdatePointerCore(hand,origin,direction,selectHeld,false,tracked);}
        // Use this once per hand per frame instead of UpdatePointer when grip input is available.
        public bool UpdateLoadoutPointer(int hand,Vector3 origin,Vector3 direction,bool triggerHeld,bool gripHeld,bool tracked=true)
        {return UpdatePointerCore(hand,origin,direction,triggerHeld,gripHeld,tracked);}
        bool UpdatePointerCore(int hand,Vector3 origin,Vector3 direction,bool selectHeld,bool gripHeld,bool tracked)
        {
            Require();if(hand<0||hand>1)throw new ArgumentOutOfRangeException("hand");
            UpdateTitleMoment();
            FollowLoadoutAnchor();
            bool valid=tracked&&Finite(origin)&&Finite(direction)&&direction.sqrMagnitude>.0001f;
            UpdateSettingsHelpRay(hand,origin,direction,valid);
            Vector3 hitPoint;var hit=PointerHit(origin,direction,valid,out hitPoint);
            // 0.2.0: zine controls (home wall posters) share the analytic hit test; the nearer target wins.
            Vector3 zinePoint;float zineDistance;var zineHit=ZineHit(origin,direction,valid,out zinePoint,out zineDistance,hand);
            if(zineHit!=null&&hit!=null){if(Vector3.Distance(origin,hitPoint)<zineDistance)zineHit=null;else hit=null;}
            hovered[hand]=hit;
            if(soundEdges.Hover(hand,(int)Page,hit==null?-1:hit.SoundId,valid&&Application.isFocused&&MenuAudioActive()))menuAudio.Play(R23MenuCue.Hover);
            DrawPointer(hand,origin,direction,valid,hit,hitPoint);DrawZinePointer(hand,origin,direction,valid,zineHit,zinePoint);
            if(zineControls.Count>0)
            {
                if(ZineScrollPointer(hand,origin,direction,valid&&selectHeld)){RefreshSettingsHelp();return true;} // 0.2.0 b3: laser drag scrolls the zine window (V020VrUI.Scroll.cs)
                StepZinePointer(hand,zineHit,valid&&selectHeld,zinePoint);
                if(zineHit!=null){if(!selectHeld){armed[hand]=true;pressed[hand]=null;}held[hand]=selectHeld;if(selectHeld)titleInput=true;RefreshSettingsHelp();return true;}
            }
            if(hit!=null)focusButton=hit;
            foreach(var b in buttons)SetHovered(b,hovered[0]==b||hovered[1]==b||focusButton==b);

            if(UpdatePickerGesture(hand,origin,direction,selectHeld||((Page==R23UiPage.Weapons||Page==R23UiPage.Maps||Page==R23UiPage.Credits)&&gripHeld),valid,hit)){RefreshSettingsHelp();return true;}

            Vector2 backpackPoint;bool backpackPointValid=ReadBackpackPlane(origin,direction,out backpackPoint);float backpackDelta;
            var intent=loadoutGesture.Sample(hand,hit==null?null:hit.OwnedId,selectHeld,gripHeld,valid,Page==R23UiPage.Loadout,backpackPoint.x,backpackPoint.y,backpackPointValid,creativeCatalog&&backpackPoint.y>=CatalogBottom&&backpackPoint.y<=CatalogTop,out backpackDelta);
            if(backpackDelta!=0&&DragBackpack(backpackDelta)){RefreshSettingsHelp();return true;}
            Action action=null;bool click=intent!=null;
            if(!valid){sliderDrag[hand]=null;armed[hand]=false;pressed[hand]=null;held[hand]=selectHeld;RefreshSettingsHelp();return false;}
            if(selectHeld&&armed[hand]&&!held[hand]&&hit!=null&&hit.SliderChanged!=null)sliderDrag[hand]=hit;
            if(selectHeld&&sliderDrag[hand]!=null)
            {
                var target=sliderDrag[hand];var localOrigin=target.Surface.InverseTransformPoint(origin);var localDirection=target.Surface.InverseTransformDirection(direction.normalized);
                if(Mathf.Abs(localDirection.z)>.00001f){float travel=-localOrigin.z/localDirection.z;if(travel>=0){float x=(localOrigin+localDirection*travel).x;target.SliderChanged(Mathf.Clamp01(x/target.Size.x+.5f));}}
            }
            if(!selectHeld&&sliderDrag[hand]!=null){sliderDrag[hand]=null;FlushPreferences();click=true;}
            if(!selectHeld)
            {
                if(held[hand]&&armed[hand]&&hit!=null&&hit==pressed[hand]){action=(Page==R23UiPage.Loadout&&hit.OwnedId!=null)||pickerCards.ContainsKey(hit)?null:hit.Action;click|=action!=null;}
                armed[hand]=true;pressed[hand]=null;
            }
            else if(!held[hand]&&armed[hand])pressed[hand]=hit;
            if(selectHeld||gripHeld)titleInput=true;held[hand]=selectHeld;if(selectHeld)SetPressed(pressed[hand]);
            bool consumed=hit!=null;if(click&&Application.isFocused&&MenuAudioActive())menuAudio.Play(R23MenuCue.Click);if(action!=null)action();
            if(intent!=null)PublishLoadout(intent);RefreshSettingsHelp();return consumed;
        }
        // Presentation only: no held-edge sampling, hover sound, selection,
        // settings callback or item dispatch runs from the late render phase.
        public void RefreshPointerPresentation(int hand,Vector3 origin,Vector3 direction,bool tracked)
        {
            if(!initialized||!isActiveAndEnabled)return;
            if(hand<0||hand>1)throw new ArgumentOutOfRangeException("hand");
            UpdateTitleMoment();
            FollowLoadoutAnchor();bool valid=tracked&&Finite(origin)&&Finite(direction)&&direction.sqrMagnitude>.0001f;
            Vector3 point;var hit=PointerHit(origin,direction,valid,out point);
            Vector3 zinePoint;float zineDistance;var zineHit=ZineHit(origin,direction,valid,out zinePoint,out zineDistance,hand);
            if(zineHit!=null&&hit!=null){if(Vector3.Distance(origin,point)<zineDistance)zineHit=null;else hit=null;}
            DrawPointer(hand,origin,direction,valid,hit,point);DrawZinePointer(hand,origin,direction,valid,zineHit,zinePoint);
        }
        Button PointerHit(Vector3 origin,Vector3 direction,bool valid,out Vector3 hitPoint)
        {
            Button hit=null;hitPoint=Vector3.zero;float best=float.PositiveInfinity;
            if(valid)foreach(var b in buttons)
            {
                if(!b.Enabled||!b.Surface.gameObject.activeInHierarchy)continue;
                Vector3 localOrigin=b.Surface.InverseTransformPoint(origin),localDirection=b.Surface.InverseTransformDirection(direction.normalized);
                if(Mathf.Abs(localDirection.z)<.00001f)continue;
                float t=-localOrigin.z/localDirection.z;if(t<0||t>8||t>=best)continue;
                var at=localOrigin+localDirection*t;if(Mathf.Abs(at.x)>b.Size.x*.5f||Mathf.Abs(at.y)>b.Size.y*.5f)continue;
                var worldPoint=b.Surface.TransformPoint(new Vector3(at.x,at.y,-.004f));if(!BackpackCatalogPointVisible(b,worldPoint)||!PickerPointVisible(b,worldPoint))continue;best=t;hit=b;hitPoint=worldPoint;
            }
            return hit;
        }
        void DrawPointer(int hand,Vector3 origin,Vector3 direction,bool valid,Button hit,Vector3 hitPoint)
        {
            bool showBeam=valid&&Page!=R23UiPage.Playing&&Page!=R23UiPage.Loading&&Page!=R23UiPage.Error;
            dots[hand].gameObject.SetActive(showBeam&&hit!=null);
            beams[hand].enabled=showBeam;if(!showBeam)return;
            LaserTo(hand,origin,hit!=null?hitPoint:origin+direction.normalized*2.5f,hit!=null?hit.Surface.rotation:Quaternion.identity,hit!=null);
            if(hit==null)dots[hand].gameObject.SetActive(false);
        }
        void PublishLoadout(R23LoadoutIntent intent)
        {
            if(Page!=R23UiPage.Loadout)return;
            if(PublishCreative(intent))return;
            if(intent.Id=="backpack/drop-owned"){if(canDropOwnedBackpack&&BackpackDropRequested!=null)BackpackDropRequested();else SetLoadoutStatus(ownedBackpackCount==0?"NO EXTRA BACKPACK":"FREE ONE SLOT BEFORE DROPPING A BACKPACK");return;}
            if(intent.Id=="backpack/close"){CloseBackpack();return;}if(intent.Id=="utility/revive"){RequestPaddles();return;}
            if(intent.Id.StartsWith("reserve/",StringComparison.Ordinal))
            {R23BackpackResource row;if(backpackResources.TryGetValue(intent.Id.Substring(8),out row)&&row.CanDrop&&ResourceDropRequested!=null)ResourceDropRequested(row.Family);return;}
            R23LoadoutOption option=null;foreach(var entry in ownedLoadout.Options)if(entry.Id==intent.Id){option=entry;break;}
            if(option==null)return;
            if(intent.Action==R23LoadoutAction.Equip&&option.CanEquip){CloseBackpack();if(EquipRequested!=null)EquipRequested(option.Id,intent.Hand);}
            else if(intent.Action==R23LoadoutAction.Drop&&option.CanDrop){if(DropRequested!=null)DropRequested(option.Id);}
            else SetLoadoutStatus("UNAVAILABLE / COMPLETE CURRENT INTERACTION FIRST");
        }
        static bool Finite(Vector3 v) { return !(float.IsNaN(v.x)||float.IsInfinity(v.x)||float.IsNaN(v.y)||float.IsInfinity(v.y)||float.IsNaN(v.z)||float.IsInfinity(v.z)); }
        void Require() { if(!initialized)throw new InvalidOperationException("Initialize UI with the tracked camera first"); }
        void SetPage(R23UiPage page) { FlushPreferences();if(page!=R23UiPage.Pause&&page!=R23UiPage.Dead)homeConfirm=false;if(page!=R23UiPage.Dead)deathKitOpen=false;if(page!=R23UiPage.Pause)rackOpen=false;if(page!=R23UiPage.Ready){wallView=WallView.Wall;pickTaken=null;}if(page!=R23UiPage.SpawnChoice)mapSelection.CancelSpawn();Page=page;if(page==R23UiPage.Playing)returnPage=R23UiPage.Pause;Recenter();Build(); }
        public void Recenter()
        {
            Require();
            if(Page==R23UiPage.Loading){AnchorLoadingLogo();return;}
            if(panel.parent!=transform)panel.SetParent(transform,false);
            if(menuAnchor!=null&&(Page==R23UiPage.Ready||Page==R23UiPage.Weapons||Page==R23UiPage.Appearance||Page==R23UiPage.Maps||Page==R23UiPage.SpawnChoice||Page==R23UiPage.MatchRules||Page==R23UiPage.Credits)){panel.SetPositionAndRotation(menuAnchor.position,menuAnchor.rotation);panel.localScale=Vector3.one;return;}
            Vector3 forward=Vector3.ProjectOnPlane(view.transform.forward,Vector3.up);if(forward.sqrMagnitude<.0001f)forward=Vector3.forward;forward.Normalize();
            float away=ClearSpot.Find(view.transform.position,ref forward,.62f,.74f,1.6f,.6f,1.45f);away=BeforeFoes(view.transform.position,forward,away);panel.localScale=Vector3.one*(away/1.6f);
            panel.position=view.transform.position+forward*away;panel.rotation=Quaternion.LookRotation(forward,Vector3.up); // indoors: beside the wardrobe, not in it
            SnapshotLoadoutAnchor();
        }
        void BuildPage()
        {
            ResetPickerScroll();
            if(!ViewingGearStand&&!TryingNewGun){ReleaseSkinPhotos();PublishWeaponViewed(null);}ShowNewGun(TryingNewGun);
            if(Page!=R23UiPage.Appearance)PublishAppearanceViewed(null);
            foreach(var b in buttons)if(b.Surface!=null)b.Surface.gameObject.SetActive(false);
            ClearZineControls(); // 0.2.0 zine controls (home wall) are page content too
            ClearSettingsHelp();buttons.Clear();labels.Clear();numericRows.Clear();barOrigins.Clear();compass.Clear();loadoutCards.Clear();loadoutStatusText=paddlesStatusText=null;backpackCatalogSurfaces.Clear();if(!preserveBackpackGestureForScroll)loadoutGesture.Reset();focusButton=null;pressed[0]=pressed[1]=hovered[0]=hovered[1]=null;armed[0]=armed[1]=false;sliderDrag[0]=sliderDrag[1]=null;
            for(int i=0;i<2;i++){dots[i].gameObject.SetActive(false);beams[i].enabled=false;}
            Clear(panel);Clear(hud);ClearLocalMatchGhostHudReferences();ClearCompactMatchHudReferences();title=detail=healthText=shieldText=staminaText=resourceText=null;healthFill=progressFill=shieldFill=staminaFill=null;shieldGroup=staminaGroup=buildGroup=null;
            shroud.gameObject.SetActive(Page==R23UiPage.Loading||Page==R23UiPage.Error);
            panel.gameObject.SetActive(Page!=R23UiPage.Playing);hud.gameObject.SetActive(Page==R23UiPage.Playing);SetHudBandActive(Page==R23UiPage.Playing&&!InMenuCity);
            if(Page==R23UiPage.Playing){BuildHud();if(snapshot!=null)UpdateHud(snapshot);return;}
            if(Page==R23UiPage.Loading)
            {
                BuildLoadingLogo();return;
            }
            bool popup=Page==R23UiPage.Settings||Page==R23UiPage.Pause||Page==R23UiPage.Dead||Page==R23UiPage.Error;
            if(popup&&Page!=R23UiPage.Dead&&Page!=R23UiPage.Pause&&Page!=R23UiPage.Error&&!(Page==R23UiPage.Settings&&settingsPage!=NameKeyboardSettingsPage))Quad(panel,"SettingsBoard",Vector3.zero,new Vector2(PopupWidth,1.48f),Hex(R25Theme.Panel));
            if(Page==R23UiPage.Loadout)Quad(panel,"Backpack backdrop",Vector3.zero,new Vector2(1.2f,creativeCatalog?1.58f:.76f),Hex(R25Theme.Panel)); // 0.2.0 step 10: darker than the Raised cards so their edges show (audit: cards matched the backdrop)
            BuildThemePanel(popup);
            title=Text(panel,"",new Vector3(0,.61f,-.01f),Page==R23UiPage.Loadout?.0288f:.042f,1.16f,Hex(R25Theme.Text));
            if(Page==R23UiPage.Error){BuildErrorSheet();return;} // 0.2.1: zine sheet (V021VrUI.Results.cs); old R25 page:
            if(Page==R23UiPage.Error){title.text="COULD NOT LOAD";Text(panel,failure,new Vector3(0,.16f,-.01f),.03f,1.12f,Hex(R25Theme.Text));AddButton(panel,"BACK",0,-.5f,.6f,.08f,delegate{SetPage(R23UiPage.Ready);},.03f);return;} // 0.2.0: the error page had no button
            if(Page==R23UiPage.Credits){BuildCredits();return;}
            if(Page==R23UiPage.Settings){BuildSettings();return;}
            if(Page==R23UiPage.Weapons){BuildWeapons();return;}
            if(Page==R23UiPage.Loadout){BuildLoadout();return;}
            if(Page==R23UiPage.Appearance){BuildAppearance();return;}
            if(Page==R23UiPage.Maps){BuildMaps();return;}
            if(Page==R23UiPage.SpawnChoice){BuildReady();return;}
            if(Page==R23UiPage.MatchRules){BuildMatchRules();return;}
            if(Page==R23UiPage.Dead&&homeConfirm){BuildHomeConfirm();return;}
            if(Page==R23UiPage.Dead&&BuildDeathKitPage())return; // 0.2.0 b3: the death screen's KIT card (V020VrUI.DeathKit.cs)
            if(Page==R23UiPage.Dead&&localMatchLife!=null){BuildMatchLifePage();return;}
            if(Page==R23UiPage.Dead){BuildLegacyDeathSheet();return;} // 0.2.1: zine sheet (V021VrUI.Results.cs); old R25 modal:
            if(Page==R23UiPage.Dead){title.text="YOU DIED";MenuCard("RESTART",.40f,"pause0993_0",delegate{if(RestartRequested!=null)RestartRequested();});MenuCard(HomeCaption(),-.09f,"pause0993_3",RequestHome);return;}
            if(Page==StatsPage){BuildStats();return;} // STATS: R26VrUI.Stats.cs
            if(Page==R23UiPage.Ready){BuildReady();return;}
            BuildPause(); // R26VrUI.Rooms.cs: shared match actions, HOME confirmation, bottom BACK
        }
        void BuildReady()
        {
            if(BuildBuilderPage())return; // r24 BUILDER: hub and in-editor menu (R26VrUI.Builder.cs)
            if(RoomSheetOpen&&BuildWallView()){flyerKey=null;return;}if(friendsOpen||InRoomUi){BuildFriends();return;} // a room always shows its panel in the menu city
            if(BuildPreMatchLoadoutPage())return; // SPEED pre-match 3-slot starting loadout with backpack menus
            // 0.2.0 (PLAN step 4): the home page is the poster wall (R23VrUI.HomeWall.cs). The R23 front buttons it replaced:
            // MULTIPLAYER, MAP SELECT, START, SETTINGS, WEAPONS, OUTFITS, MATCH RULES, MODE, STATS, valley campaign, BUILDER.
            if(BuildWallView())return; // 0.3.0: picks, records, circuit, jacket, toybox, comfort (V030VrUI.Wall.cs)
            BuildHomeWall();
        }
        void BuildHud()
        {
            // 0.2.0 (PLAN step 2): the R23 combat HUD rows (health, shield, sprint, build, compass) are retired; the
            // CUT & PASTE band carries them (UI/Zine/ZineHudBand.cs). The compact score, ghost notice, Waves badge,
            // warm-up line and killstreak row feed the band through their existing setters.
            hud.localPosition=Vector3.zero;hud.localScale=Vector3.one;
            EnsureHudBand();SetHudBandActive(!InMenuCity); // 0.2.0: no band in the menu city (lobby); warm-up and matches only
            BuildLocalMatchGhostHud();
            BuildCompactMatchHud();
            RefreshWarmupHud();
            // Gameplay has meters/readouts only. Menu buttons are deliberately absent.
        }
        void BuildMaps(){BuildMapSheet();} // 0.2.1: zine MAP SELECT sheet (V021VrUI.Maps.cs); BuildMapSearchPicker is the old R25 picker
        void SetMapThumbnail(Transform picture,R23MapOption option)
        {
            var texture=string.IsNullOrEmpty(option.ThumbnailResource)?World.R27ForgeCatalog.Thumbnail(option.Id):Resources.Load<Texture2D>(option.ThumbnailResource);
            picture.gameObject.SetActive(texture!=null);if(texture==null)return;
            Material material;string key="map:"+option.Id;
            if(!iconMaterials.TryGetValue(key,out material))
            {material=new Material(Resources.Load<Shader>("R23SourceIcon"));material.SetTexture("_IconTex",texture);material.renderQueue=4102;materials.Add(material);iconMaterials.Add(key,material);}
            picture.name="Source map thumbnail "+option.Id;
            var filter=picture.GetComponent<MeshFilter>();var mesh=filter.sharedMesh;
            float aspect=(float)texture.width/texture.height,target=mesh.bounds.size.x/mesh.bounds.size.y;
            float u=aspect>target?target/aspect:1,v=aspect>target?1:aspect/target;
            mesh.uv=new[]{new Vector2((1-u)/2,(1-v)/2),new Vector2((1+u)/2,(1-v)/2),new Vector2((1+u)/2,(1+v)/2),new Vector2((1-u)/2,(1+v)/2)};
            var renderer=picture.GetComponent<Renderer>();renderer.sharedMaterial=material;renderer.sortingOrder=12;
        }
        void BuildWeapons()
        {
            // Verified R24 R5 front_menu1000._layout_skin_r9 weapon page.
            // 0.2.0 (PLAN step 6): the GEAR clipboard sheet (V020VrUI.Gear.cs) replaces the R23 weapon grid and skin list.
            title.text="";
            if(options.Count>0)weaponChoice=Mathf.Clamp(weaponChoice,0,options.Count-1);
            BuildGearSheet(false);
            PublishWeaponViewed(GearViewed());
        }
        void BuildGearFooter(string otherPage,Action openOtherPage)
        {
            FrontButton("BACK",24,742,152,48,delegate{SetPage(returnPage);},Hex(R25Theme.Raised),Hex(R25Theme.Text),22);
            FrontButton(otherPage,192,742,208,48,openOtherPage,Hex(R25Theme.Raised),Hex(R25Theme.Text),22);
        }
        void PublishWeaponViewed(string id)
        {if(viewedWeaponId==id)return;viewedWeaponId=id;if(WeaponViewed!=null)WeaponViewed(id);}
        void BuildLoadout()
        {
            // Actual non-testing item_catalog_ui_088:960x512 /1.2x.64m,
            // four columns, three pinned rows; inventory cells0/1/4/5/8/9.
            title.text="BACKPACK";title.transform.localPosition=new Vector3(-.03f,creativeCatalog?.67f:.27f,-.01f);
            var close=AddButton(panel,"X",.55f,creativeCatalog?.67f:.27f,.06f,.06f,CloseBackpack,.027f,ownedId:"backpack/close");SetButtonStyle(close,Hex(R25Theme.Raised),Hex(R25Theme.DangerText));close.SelectionEdgeOnly=true;SetHovered(close,false);
            var bag=AddButton(panel,"DROP BAG x"+ownedBackpackCount,-.455f,creativeCatalog?.67f:.27f,.25f,.0525f,null,.0144f,canDropOwnedBackpack,"backpack/drop-owned");
            bag.Caption.transform.localPosition=new Vector3(.021f,0,-.004f);bag.SelectionEdgeOnly=true;SetHovered(bag,false);
            Icon(bag.Surface,"backpack_r23_backpack",new Vector3(-.098f,0,-.005f),new Vector2(.042f,.028f));
            int[] inventoryCells={0,1,4,5,8,9};string[] families={"pistol","rifle","shells","sniper","smg","builds"};int[] resourceCells={2,3,6,7,10,11};
            for(int cell=0;cell<12;cell++)
            {
                int slot=Array.IndexOf(inventoryCells,cell),resource=Array.IndexOf(resourceCells,cell);var option=slot>=0&&slot<ownedLoadout.Capacity?ownedLoadout.Slot(slot):null;
                string family=resource>=0?families[resource]:null,key=family!=null?"supply/"+family:option==null?null:option.ProfileId;
                // GridContainer expands the source220px minimum to226px:
                // (960 - outer16*2 - gaps8*3)/4. Coordinates below retain
                // the actual child Control origins, not centered ink guesses.
                var card=AddButton(panel,"",-.43875f+cell%4*.2925f,(creativeCatalog?.495f:.1575f)-cell/4*.155f,.2825f,.145f,null,.0144f,false,family!=null?"reserve/"+family:option==null?null:option.Id);
                card.SelectionEdgeOnly=true;
                if(slot>=0){var number=Text(card.Surface,(slot+1).ToString(),new Vector3(-.13125f,.065f,-.005f),.0144f,.035f,Hex(R25Theme.TextDim));number.anchor=TextAnchor.UpperLeft;number.alignment=TextAlignment.Left;}
                // Source VBox: margins(6,5,6,4), picture75px, separation4px;
                // caption starts at y84. Its centered16px text is not a badge.
                if(!string.IsNullOrEmpty(key))InventoryIcon(card.Surface,key,new Vector3(0,.019375f,-.006f),.2675f,.09375f,option==null?1:option.Stars);
                var caption=Text(card.Surface,"",new Vector3(0,-.0325f,-.007f),.0144f,.2675f,Hex(R25Theme.Text));caption.anchor=TextAnchor.UpperCenter;
                // Label.position is its TOP-left source origin: slot(176,46),
                // reserve(9,75), font26. Preserve it without a line-box-center offset.
                var count=Text(card.Surface,"",new Vector3(family==null?.07875f:-.13f,family==null?.015f:-.02125f,-.009f),.0234f,family==null?.075f:.125f,Hex(R25Theme.Text));count.anchor=TextAnchor.UpperLeft;count.alignment=TextAlignment.Left;
                loadoutCards.Add(new LoadoutCard{Slot=slot,Family=family,Title=caption,Detail=count,Button=card});
            }
            if(!creativeCatalog){
            var revive=AddButton(panel,"REVIVE PADDLES",.455f,-.33f,.25f,.045f,RequestPaddles,.0144f,ownedId:"utility/revive");revive.Caption.transform.localPosition=new Vector3(.024f,0,-.004f);revive.SelectionEdgeOnly=true;SetHovered(revive,false);
            Icon(revive.Surface,"backpack_r23_revive",new Vector3(-.098f,0,-.005f),new Vector2(.042f,.028f));
            }
            BuildCreativeCatalog();
            RefreshLoadoutCards();loadoutStatusText=Text(panel,LoadoutLine(),new Vector3(0,creativeCatalog?-.735f:-.274f,-.01f),.0144f,1.16f,Hex(R25Theme.TextDim));
            paddlesStatusText=Text(panel,paddlesStatus,new Vector3(-.14f,creativeCatalog?-.765f:-.33f,-.01f),.0144f,.90f,Hex(R25Theme.TextDim));paddlesStatusText.gameObject.SetActive(!String.IsNullOrEmpty(paddlesStatus));
        }
        void CloseBackpack(){SetPage(returnPage==R23UiPage.Ready?R23UiPage.Ready:R23UiPage.Playing);}
        void RefreshLoadoutCards()
        {
            if(Page!=R23UiPage.Loadout)return;
            foreach(var card in loadoutCards)
            {
                if(card.Family!=null)
                {
                    R23BackpackResource row;backpackResources.TryGetValue(card.Family,out row);card.Title.text=card.Family=="rifle"?"ASSAULT":card.Family=="shells"?"SHOTGUN":card.Family.ToUpperInvariant();
                    card.Detail.text=row==null?"\u2014":row.Count>=(card.Family=="builds"?999:100000)?"\u221e":"x"+row.Count;card.Button.Enabled=row!=null&&row.CanDrop;continue;
                }
                var option=card.Slot<ownedLoadout.Capacity?ownedLoadout.Slot(card.Slot):null;
                card.Title.text=option==null?(card.Slot>=ownedLoadout.Capacity?"LOCKED":"EMPTY"):Ashfall.Integration.Playable.Input.R23InventoryPresentation.Caption(option.ProfileId,option.Label,option.Stars);
                card.Title.color=option!=null&&Ashfall.Integration.Playable.Input.R23InventoryPresentation.Tiered(option.ProfileId)?Hex(Ashfall.Integration.Playable.Input.R23InventoryPresentation.RarityColor(option.Stars)):Hex(R25Theme.Text);
                card.Detail.text=option!=null&&option.Count>1?"x"+option.Count:"";card.Button.Enabled=option!=null&&(option.CanEquip||option.CanDrop);
            }
            foreach(var card in loadoutCards)SetHovered(card.Button,hovered[0]==card.Button||hovered[1]==card.Button||focusButton==card.Button);
            if(title!=null)title.text="BACKPACK";
        }
        void InventoryIcon(Transform parent,string key,Vector3 at,float width,float height,int stars)
        {
            if(key=="backpack")
            {Icon(parent,"backpack_r23_backpack",at,new Vector2(Mathf.Min(width,height*1.5f),height));return;}
            Texture2D texture;if(!inventoryTextures.TryGetValue(key,out texture))
            {var bytes=Ashfall.Integration.Playable.Input.R23WeaponWheelIcons.Read(key);texture=null;if(bytes!=null){texture=new Texture2D(2,2,TextureFormat.RGBA32,false,false);if(!texture.LoadImage(bytes,true))throw new InvalidOperationException("Original inventory icon "+key);texture.filterMode=FilterMode.Bilinear;texture.wrapMode=TextureWrapMode.Clamp;}inventoryTextures[key]=texture;}
            if(texture==null)return;string materialKey="inventory/"+key+"/"+stars;Material material;
            if(!iconMaterials.TryGetValue(materialKey,out material)){material=new Material(Resources.Load<Shader>("R23SourceIcon"));material.SetTexture("_IconTex",texture);material.SetColor("_Tint",Ashfall.Integration.Playable.Input.R23InventoryPresentation.Tiered(key)&&!key.StartsWith("supply/",StringComparison.Ordinal)?Hex(Ashfall.Integration.Playable.Input.R23InventoryPresentation.RarityColor(stars)):Hex(R25Theme.Text));material.renderQueue=4102;materials.Add(material);iconMaterials[materialKey]=material;}
            float ratio=(float)texture.width/texture.height;var size=new Vector2(Mathf.Min(width,height*ratio),Mathf.Min(height,width/ratio));var icon=Quad(parent,"Original backpack picture "+key,at,size,Color.white);
            // These source pictures face down in the backpack. Rotate the
            // picture only; weapon wheels and held meshes keep their own frame.
            if(key=="knife"||key=="katana"||key=="excalibur"||key=="cyberblade")icon.transform.localRotation=Quaternion.Euler(0,0,180);
            var renderer=icon.GetComponent<Renderer>();renderer.sharedMaterial=material;renderer.sortingOrder=30;
        }
        void BindOutfitThumbnail(Transform picture,R23AppearanceOption option)
        {
            var texture=Resources.Load<Texture2D>("R24OutfitThumbnails/"+option.SourceIndex.ToString("D3"));
            var renderer=picture.GetComponent<Renderer>();
            renderer.enabled=texture!=null;if(texture==null)return;
            Material material;
            if(!iconMaterials.TryGetValue("outfit-card",out material))
            {
                material=new Material(Resources.Load<Shader>("R23SourceIcon"));material.renderQueue=4102;
                materials.Add(material);iconMaterials.Add("outfit-card",material);
            }
            renderer.sharedMaterial=material;renderer.sortingOrder=12;
            var block=new MaterialPropertyBlock();renderer.GetPropertyBlock(block);
            block.SetTexture("_IconTex",texture);renderer.SetPropertyBlock(block);
            var mesh=picture.GetComponent<MeshFilter>().sharedMesh;
            float aspect=(float)texture.width/texture.height;
            float target=mesh.bounds.size.x/mesh.bounds.size.y;
            picture.localScale=new Vector3(Mathf.Min(1,aspect/target),Mathf.Min(1,target/aspect),1);
        }
        void PublishAppearanceViewed(string id)
        {if(viewedAppearanceId==id)return;viewedAppearanceId=id;if(AppearanceViewed!=null)AppearanceViewed(id);}
        void RefreshMaps()
        {var rows=new List<R23MapOption>();foreach(var row in World.R23MapCatalog.AvailableMaps)rows.Add(new R23MapOption(row.Id,row.Label));SetMapOptions(rows);}
        void RefreshSkins()
        {var body=UnityEngine.Object.FindAnyObjectByType<Appearance.R23PlayerAppearance>();if(body==null)return;var rows=new List<R23AppearanceOption>();foreach(var row in body.AvailableStyles)rows.Add(new R23AppearanceOption(row.Id,row.Label,sourceIndex:row.SourceIndex));SetAppearanceOptions(rows);}
        bool graphicsReturnToMaps;
        void OpenGraphicsFromMaps(){graphicsReturnToMaps=true;settingsPage=5;Page=R23UiPage.Settings;Build();}
        void BuildGraphicsSettings()
        {
            title.text="WARP SPEED VR / GRAPHICS";
            AddGraphicsSlider(
                ()=>"MAP SHADOWS    "+FormatVisualPercent(World.R26MapVisualSettings.ShadowAmount),
                ()=>World.R26MapVisualSettings.ShadowToSlider(World.R26MapVisualSettings.ShadowAmount),
                f=>{World.R26MapVisualSettings.Set(shadows:World.R26MapVisualSettings.ShadowFromSlider(f),deferSave:true);RefreshSettingsRows();},.43f);
            AddGraphicsSlider(
                ()=>"MAP REFLECTIONS    "+FormatVisualPercent(World.R26MapVisualSettings.ReflectionAmount),
                ()=>World.R26MapVisualSettings.ReflectionToSlider(World.R26MapVisualSettings.ReflectionAmount),
                f=>{World.R26MapVisualSettings.Set(reflections:World.R26MapVisualSettings.ReflectionFromSlider(f),deferSave:true);RefreshSettingsRows();},.28f);
            AddGraphicsSlider(
                ()=>"SUN / MOON SPOT    "+FormatVisualPercent(World.R26MapVisualSettings.SunGlintAmount),
                ()=>World.R26MapVisualSettings.SunGlintToSlider(World.R26MapVisualSettings.SunGlintAmount),
                f=>{World.R26MapVisualSettings.Set(sunGlint:World.R26MapVisualSettings.SunGlintFromSlider(f),deferSave:true);RefreshSettingsRows();},.13f);
            AddGraphicsSlider(
                ()=>"AMBIENT REFLECTIONS    "+FormatVisualPercent(World.R26MapVisualSettings.AmbientReflectionAmount),
                ()=>World.R26MapVisualSettings.AmbientReflectionToSlider(World.R26MapVisualSettings.AmbientReflectionAmount),
                f=>{World.R26MapVisualSettings.Set(ambientReflection:World.R26MapVisualSettings.AmbientReflectionFromSlider(f),deferSave:true);RefreshSettingsRows();},-.02f);
            AddGraphicsSlider(
                ()=>"REFLECTION FOCUS    "+Mathf.RoundToInt(World.R26MapVisualSettings.ReflectionFocus*100f)+"%",
                ()=>World.R26MapVisualSettings.ReflectionFocusToSlider(World.R26MapVisualSettings.ReflectionFocus),
                f=>{World.R26MapVisualSettings.Set(reflectionFocusValue:World.R26MapVisualSettings.ReflectionFocusFromSlider(f),deferSave:true);RefreshSettingsRows();},-.17f);
            AddButton(panel,"RESET GRAPHICS DEFAULTS (100%)",0,-.35f,.90f,.072f,delegate{World.R26MapVisualSettings.ResetDefaults();RefreshSettingsRows();},.025f);
            Text(panel,"Tune shadows (OFF-300%), reflections (OFF-600%), sun/moon spot, ambient & focus.",new Vector3(0,-.525f,-.025f),.0185f,1.16f,Hex(R25Theme.TextDim));
            RefreshSettingsRows();
            AddButton(panel,graphicsReturnToMaps?"BACK TO SELECT MAP":"BACK TO SETTINGS",0,-.61f,.90f,.08f,delegate{if(graphicsReturnToMaps){graphicsReturnToMaps=false;settingsPage=-1;SetPage(R23UiPage.Maps);}else{settingsPage=-1;Build();}},.026f);
        }
        void AddGraphicsSlider(Func<string> caption,Func<float> readFraction,Action<float> writeFraction,float y)
        {
            var text=Text(panel,caption(),new Vector3(0,y+.026f,-.01f),.021f,.90f,Hex(R25Theme.Text));
            var button=AddButton(panel,"",0,y-.030f,.90f,.056f,null,.028f);
            Transform fill,knob;BuildSettingsSlider(button,.90f,true,out fill,out knob);
            button.SliderChanged=writeFraction;
            numericRows.Add(new NumericRow{Caption=caption,Value=readFraction,Min=0f,Max=1f,Text=text,Fill=fill,Knob=knob,Width=.90f});
        }
        void BuildSettings()
        {
            if(settingsPage==NameKeyboardSettingsPage){BuildNameKeyboard();return;} // NAMES: on-screen keyboard (R26VrUI.PlayerName.cs)
            if(settingsPage!=NameKeyboardSettingsPage){BuildSettingsSheet();return;} // 0.2.0 (PLAN step 7): the zine settings sheet (V020VrUI.Settings.cs); the R23 pages below are no longer reached
            if(settingsPage==5){BuildGraphicsSettings();return;}
            if(settingsPage==ControlsSettingsPage){BuildControlsSettings();return;}
            if(settingsPage==AwpSettingsPage){BuildAwpSettings();return;}
            title.text=settingsPage<0?"SETTINGS":settingsPage==0?"WARP SPEED VR / MOVEMENT":settingsPage==2?"WARP SPEED VR / WEAPONS":"WARP SPEED VR / GENERAL";
            if(settingsPage<0)
            {
                MenuCard("LOCOMOTION",.40f,"settings_0",delegate{settingsPage=0;Build();});
                MenuCard("SET HEIGHT",.155f,"settings_1",delegate{if(RecalibrationRequested!=null)RecalibrationRequested();});
                MenuCard("WEAPONS",-.09f,"settings_2",OpenWeaponSettings);
                MenuCard("GENERAL",-.335f,"settings_3",delegate{settingsPage=1;Build();});
                var ctrlBtn=AddButton(panel,"CONTROLS",-.235f,-.52f,.43f,.075f,delegate{settingsPage=ControlsSettingsPage;Build();},.028f);
                SetButtonStyle(ctrlBtn,Hex(R25Theme.RaisedSelected),Hex(R25Theme.Teal));
                AddButton(panel,"GRAPHICS",.235f,-.52f,.43f,.075f,delegate{graphicsReturnToMaps=false;settingsPage=5;Build();},.028f);
                BuildSettingsHelp(false,true,null);
                AddButton(panel,"BACK",-.235f,-.64f,.43f,.08f,delegate{SetPage(returnPage);},.026f);
                AddButton(panel,"CREDITS",.235f,-.64f,.43f,.08f,OpenCredits,.026f);return; // 0.2.0: credits had no caller
            }
            if(settingsPage==0)
            {
                var forward=AddButton(panel,"",0,.42f,.90f,.065f,delegate{ChangeMotion(1,3);},.03f);PreparePersonalChoice(forward,"forward");
                numericRows.Add(new NumericRow{Caption=delegate{return "FORWARD MOTION    "+(Settings.Forward==R23Forward.Head?"HEAD HEADING":"LEFT CONTROLLER HEADING");},Text=forward.Caption});
                var turn=AddButton(panel,"",0,.305f,.90f,.065f,delegate{Publish(Settings.With(turning:Settings.Turning==R23Turning.Smooth?R23Turning.Snap:R23Turning.Smooth));},.03f);PreparePersonalChoice(turn,"turning");
                numericRows.Add(new NumericRow{Caption=delegate{return "TURNING    "+Settings.Turning.ToString().ToUpperInvariant();},Text=turn.Caption});
                AddNumericRow(delegate{return "SNAP ANGLE    "+Mathf.RoundToInt(Settings.SnapDegrees)+" deg";},delegate{return Settings.SnapDegrees;},15,180,5,.19f,0);
                AddNumericRow(delegate{return "SMOOTH TURN    "+Mathf.RoundToInt(Settings.SmoothDegreesPerSecond)+" deg/s";},delegate{return Settings.SmoothDegreesPerSecond;},30,720,5,.075f,1);
                AddNumericRow(delegate{return "FLING POWER    "+Mathf.RoundToInt(Settings.FlingPower*100)+"%";},delegate{return Settings.FlingPower;},0,5,.05f,-.04f,8);
                AddNumericRow(delegate{return "WALK SPEED    "+Settings.WalkMultiplier.ToString("F2")+"x";},delegate{return Settings.WalkMultiplier;},.25f,5,.05f,-.155f,2);
                var dMode=AddButton(panel,"DRONE: "+(Speed.SpeedControlsConfig.DroneFlightMode==Speed.SpeedDroneFlightMode.Acro?"ACRO":"ANGLE"),-.235f,-.375f,.43f,.064f,delegate{Speed.SpeedControlsConfig.CycleDroneFlightMode();Build();},.022f);
                SetButtonStyle(dMode,Hex(R25Theme.RaisedSelected),Hex(R25Theme.Teal));
                var dCtrl=AddButton(panel,"DRONE: "+(Speed.SpeedControlsConfig.DroneControlMode==Speed.SpeedDroneControlMode.Thumbsticks?"STICKS":Speed.SpeedControlsConfig.DroneControlMode==Speed.SpeedDroneControlMode.BothGripsTilt?"2 GRIPS":"STICKS/GRIPS"),.235f,-.375f,.43f,.064f,delegate{Speed.SpeedControlsConfig.CycleDroneControlMode(1);Build();},.021f);
                SetButtonStyle(dCtrl,Hex(R25Theme.RaisedSelected),Hex(R25Theme.Teal));
                var mapBtn=AddButton(panel,"FLIGHT & DRONE CONTROLLER MAPPING  >",0,-.462f,.90f,.072f,delegate{settingsPage=ControlsSettingsPage;Build();},.024f);
                SetButtonStyle(mapBtn,Hex(R25Theme.RaisedSelected),Hex(R25Theme.EmberHot));
            }
            else if(settingsPage==2)
            {
                // 1.0.4: the AWP sliders moved to their own subpage (AWP SETTINGS).
                AddNumericRow(delegate{return "MOTION DAMPING   "+Mathf.RoundToInt(Settings.MotionDamping*100)+"%";},delegate{return Settings.MotionDamping;},0,2,.01f,.42f,9,-.235f,.43f);
                AddNumericRow(delegate{return "OFFHAND INFLUENCE   "+Mathf.RoundToInt(Settings.OffhandInfluence*100)+"%";},delegate{return Settings.OffhandInfluence;},0,1,.01f,.42f,10,.235f,.43f);
                var grip=AddButton(panel,"",-.235f,.295f,.43f,.065f,delegate{Publish(Settings.With(gripToggle:!Settings.GripToggle));},.026f);PreparePersonalChoice(grip,"grip_toggle");
                numericRows.Add(new NumericRow{Caption=delegate{return "GRIP TOGGLE   "+(Settings.GripToggle?"ON":"OFF");},Text=grip.Caption});
                var dominant=AddButton(panel,"",.235f,.295f,.43f,.065f,delegate{Publish(Settings.With(dominantHand:Settings.DominantHand==0?1:0));},.026f);PreparePersonalChoice(dominant,"dominant_hand");
                numericRows.Add(new NumericRow{Caption=delegate{return "DOMINANT HAND   "+(Settings.DominantHand==0?"LEFT":"RIGHT");},Text=dominant.Caption});
                var arrows=AddButton(panel,"",-.235f,.18f,.43f,.065f,delegate{Publish(Settings.With(reloadArrows:!Settings.ReloadArrows));},.026f);PreparePersonalChoice(arrows,"reload_arrows");
                numericRows.Add(new NumericRow{Caption=delegate{return "RELOAD ARROWS   "+(Settings.ReloadArrows?"ON":"OFF");},Text=arrows.Caption});
                var awp=AddButton(panel,"SOLOIST SETTINGS  >",.235f,.18f,.43f,.065f,delegate{settingsPage=AwpSettingsPage;Build();},.026f);PreparePersonalChoice(awp,"awp_settings");
                // Warp Speed playtest 1: health drops on death (local setting; in LAN the host's value decides).
                var healthDrops=AddButton(panel,"",0,.07f,.90f,.06f,delegate{Speed.SpeedHealthDrops.Enabled=!Speed.SpeedHealthDrops.Enabled;RefreshSettingsRows();},.024f);
                healthDrops.Help="Players and bots drop a glowing stitch roll when they die.\nTouch it to heal 50 at once, or grab it to use later.\nIn LAN the host's setting decides.";
                RegisterSettingsHelp(healthDrops.Surface,Vector3.zero,healthDrops.Size,healthDrops.Help);
                numericRows.Add(new NumericRow{Caption=delegate{return "HEALTH DROPS ON DEATH   "+(Speed.SpeedHealthDrops.Enabled?"ON (RECOMMENDED)":"OFF");},Text=healthDrops.Caption});
            }
            else
            {
                var names=new[]{"MASTER VOLUME","SFX VOLUME","MUSIC VOLUME","PLAYER VOICE VOLUME","AMBIENCE VOLUME"};
                for(int i=0;i<5;i++){int slot=i;AddNumericRow(delegate{return names[slot]+"    "+Mathf.RoundToInt(AudioValue(slot)*100)+"%";},delegate{return AudioValue(slot);},0,1,.01f,.450f-i*.098f,slot+3);}
                var voiceModeBtn=AddButton(panel,"",0,-.055f,.90f,.064f,delegate{Networking.R26VoiceSettings.CycleMode();RefreshSettingsRows();},.025f);SetButtonStyle(voiceModeBtn,Hex(R25Theme.RaisedSelected),Hex(R25Theme.Text));
                numericRows.Add(new NumericRow{Caption=delegate{return "VOICE CHAT    "+Networking.R26VoiceSettings.Label(Networking.R26VoiceSettings.Mode);},Text=voiceModeBtn.Caption});
                var proxText=Text(panel,"",new Vector3(0,-.125f,-.01f),.022f,.90f,Hex(R25Theme.Text));
                var proxBtn=AddButton(panel,"",0,-.180f,.90f,.056f,null,.028f);
                Transform proxFill,proxKnob;BuildSettingsSlider(proxBtn,.90f,true,out proxFill,out proxKnob);
                proxBtn.SliderChanged=delegate(float fraction){
                    float raw=Mathf.Lerp(Networking.R26VoiceSettings.MinRange,Networking.R26VoiceSettings.MaxRange,Mathf.Clamp01(fraction));
                    Networking.R26VoiceSettings.SetRange(Mathf.Round(raw/5f)*5f,true);
                    RefreshSettingsRows();
                };
                numericRows.Add(new NumericRow{Caption=delegate{return "VOICE PROXIMITY    "+Mathf.RoundToInt(Networking.R26VoiceSettings.ProximityRange)+" m";},Value=delegate{return Networking.R26VoiceSettings.ProximityRange;},Min=Networking.R26VoiceSettings.MinRange,Max=Networking.R26VoiceSettings.MaxRange,Text=proxText,Fill=proxFill,Knob=proxKnob,Width=.90f});
            }
            BuildPlayerRecoverySettings();BuildSettingsHelp(false,false,null);RefreshSettingsRows();AddButton(panel,settingsPage==2?"BACK TO SETTINGS":"BACK",0,settingsPage==2?-.38f:-.61f,.90f,.08f,delegate{settingsPage=-1;Build();},.026f);
        }
        float AudioValue(int field){return field==0?Settings.MasterVolume:field==1?Settings.SfxVolume:field==2?Settings.MusicVolume:field==3?Settings.VoiceVolume:Settings.AmbienceVolume;}
        void AddNumericRow(Func<string> caption,Func<float> value,float min,float max,float step,float y,int field,float x=0,float width=.90f)
        {
            var text=Text(panel,caption(),new Vector3(x,y+.028f,-.01f),.022f,width,Hex(R25Theme.Text));
            bool available=R24SettingsHelpCopy.PersonalAvailable(field);
            var button=AddButton(panel,"",x,y-.035f,width,.065f,null,.03f);button.Enabled=available;button.Help=R24SettingsHelpCopy.Personal(field);
            RegisterSettingsHelp(button.Surface,Vector3.zero,button.Size,button.Help);
            if(!available)text.color=Hex(R25Theme.TextDisabled);
            RegisterSettingsHelp(panel,new Vector3(x,y,0),new Vector2(width<.9f?width+.1f:1.14f,.10f),button.Help);
            Transform fill,knob;BuildSettingsSlider(button,width,available,out fill,out knob);
            button.SliderChanged=delegate(float fraction){float next=Mathf.Clamp(Mathf.Round(Mathf.Lerp(min,max,fraction)/step)*step,min,max);ApplyNumeric(field,next);};
            numericRows.Add(new NumericRow{Caption=caption,Value=value,Min=min,Max=max,Text=text,Fill=fill,Knob=knob,Width=width});
        }
        void ApplyNumeric(int field,float value)
        {
            Publish(Settings.With(snap:field==0?(float?)value:null,smooth:field==1?(float?)value:null,walk:field==2?(float?)value:null,master:field==3?(float?)value:null,sfx:field==4?(float?)value:null,music:field==5?(float?)value:null,ambience:field==7?(float?)value:null,voice:field==6?(float?)value:null,fling:field==8?(float?)value:null,damping:field==9?(float?)value:null,offhand:field==10?(float?)value:null,awpDamping:field==11?(float?)value:null,awpZoom:field==12?(float?)value:null,awpRotation:field==13?(float?)value:null,awpTranslation:field==14?(float?)value:null),true);
        }
        void RefreshSettingsRows()
        {
            foreach(var row in numericRows){row.Text.text=row.Caption();if(row.Fill==null)continue;float fraction=Mathf.InverseLerp(row.Min,row.Max,row.Value());SetBar(row.Fill,fraction,row.Width);var at=row.Knob.localPosition;at.x=-row.Width*.5f+row.Width*fraction;row.Knob.localPosition=at;}
        }
        void ChangeMotion(int direction,int field)
        {
            var s=Settings;Publish(s.With(forward:field==3?(s.Forward==R23Forward.Head?R23Forward.LeftController:R23Forward.Head):s.Forward,snap:s.SnapDegrees+(field==0?direction*5:0),smooth:s.SmoothDegreesPerSecond+(field==1?direction*5:0),walk:s.WalkMultiplier+(field==2?direction*.05f:0)));
        }
        void ChangeAudio(int field,int direction)
        {
            var s=Settings;float d=direction*.01f;Publish(s.With(master:s.MasterVolume+(field==0?d:0),sfx:s.SfxVolume+(field==1?d:0),music:s.MusicVolume+(field==2?d:0),ambience:s.AmbienceVolume+(field==4?d:0),voice:s.VoiceVolume+(field==3?d:0)));
        }
        void Publish(R23UiSettings value,bool dragging=false)
        {
            if(R23UiSettingsCodec.SameValue(Settings,value))return;Settings=value;menuAudio.SetSfxVolume(value.SfxVolume);
            if(dragging){preferenceDirty=true;if(Time.unscaledTime>=nextPreferenceSave){FlushPreferences();nextPreferenceSave=Time.unscaledTime+.1f;}}
            else R23UiPreferences.Save(value);
            if(Page==R23UiPage.MatchRules||Page==R23UiPage.Settings&&settingsPage>=0)RefreshSettingsRows();else Build();
            if(SettingsChanged!=null)SettingsChanged(value);
        }
        void FlushPreferences(){if(preferenceDirty){R23UiPreferences.Save(Settings);preferenceDirty=false;}World.R26MapVisualSettings.Flush();Networking.R26VoiceSettings.Flush();}
        void Back() { AddButton(panel,"BACK",0,-.51f,1.2f,.11f,delegate{SetPage(returnPage);},.033f); }
        static readonly Dictionary<string,Color> hexes=new Dictionary<string,Color>(StringComparer.Ordinal);
        static Color Hex(string value){Color color;if(hexes.TryGetValue(value,out color))return color;if(!ColorUtility.TryParseHtmlString("#"+value,out color))color=Hex(R25Theme.Text);hexes[value]=color;return color;}
        static Vector3 FrontPoint(float x,float y){return new Vector3((x/1280f-.5f)*2.2f,(.5f-y/800f)*1.375f,-.01f);}
        TextMesh FrontText(string value,float x,float y,float fontPixels,float widthPixels)
        {return Text(panel,value,FrontPoint(x,y),Mathf.Max(R25Theme.MinimumPixels,fontPixels)*1.375f/800*.72f,widthPixels*2.2f/1280,Hex(R25Theme.Text));}
        Button FrontButton(string caption,float x,float y,float width,float height,Action action,Color fill,Color ink,float fontPixels)
        {
            var at=FrontPoint(x+width*.5f,y+height*.5f);var button=AddButton(panel,caption,at.x,at.y,width*2.2f/1280,height*1.375f/800,action,Mathf.Max(R25Theme.MinimumPixels,fontPixels)*1.375f/800*.72f);
            SetButtonStyle(button,fill,ink);return button;
        }
        Button MenuCard(string caption,float y,string icon,Action action,float height=.21f)
        {
            var button=AddButton(panel,"",0,y,Page==R23UiPage.Settings?.90f:.94f,height,action,.027f);button.Caption.transform.localPosition=new Vector3(0,-.052f,-.004f);button.Caption.text=caption;
            button.Focus=Quad(button.Surface,"Menu focus bar",new Vector3(-button.Size.x*.5f+.003f,0,-.003f),new Vector2(.006f,button.Size.y),Hex(R25Theme.Ember)).GetComponent<Renderer>();button.Focus.sortingOrder=11;button.Focus.gameObject.SetActive(false);
            Icon(button.Surface,icon,new Vector3(0,.037f,-.005f),new Vector2(.074f,.074f));
            if(Page==R23UiPage.Settings&&settingsPage<0){button.Help=R24SettingsHelpCopy.PersonalMenu(icon);RegisterSettingsHelp(button.Surface,Vector3.zero,button.Size,button.Help);}
            if(focusButton==null){focusButton=button;SetHovered(button,true);}
            return button;
        }
        Transform Icon(Transform parent,string key,Vector3 at,Vector2 size)
        {
            Material material;
            if(!iconMaterials.TryGetValue(key,out material))
            {
                var texture=Resources.Load<Texture2D>("R23SourceUI/"+key);
                if(texture==null)throw new InvalidOperationException("Missing source UI icon "+key);
                var shader=Resources.Load<Shader>("R23SourceIcon");if(shader==null)throw new InvalidOperationException("Missing source RGBA icon shader");
                material=new Material(shader);material.name="R23 source RGBA icon / "+key;materials.Add(material);material.SetTexture("_IconTex",texture);material.renderQueue=4102;iconMaterials.Add(key,material);
            }
            var icon=Quad(parent,"Source icon "+key,at,size,Color.white);var renderer=icon.GetComponent<Renderer>();renderer.sharedMaterial=material;renderer.sortingOrder=30;return icon;
        }
        // Narrow native diagnostic: logs actual import format/binding without changing pixels.
        public string SourceIconBindingDiagnostics()
        {
            Require();var result=new System.Text.StringBuilder();
            foreach(var pair in iconMaterials)
            {
                var texture=pair.Value.GetTexture("_IconTex") as Texture2D;
                result.Append(pair.Key).Append(" shader=").Append(pair.Value.shader.name);
                if(texture!=null)
                {
                    result.Append(" texture=").Append(texture.name).Append(" format=").Append(texture.format).Append(" size=").Append(texture.width).Append('x').Append(texture.height).Append(" readable=").Append(texture.isReadable);
                    if(texture.isReadable)result.Append(" rgbaBody=").Append(texture.GetPixel(texture.width/2,texture.height/5)).Append(" rgbaVisor=").Append(texture.GetPixel(texture.width/2,texture.height*2/3));
                }
                else result.Append(" MISSING _IconTex");
                result.AppendLine();
            }
            return result.ToString();
        }
        void SetButtonStyle(Button button,Color normal,Color ink)
        {
            button.Normal=normal;button.Hover=normal==Hex(R25Theme.Primary)?Hex(R25Theme.PrimaryHover):Hex(R25Theme.RaisedHover);
            if(normal.a==0)button.Hover=normal;button.Ink=ink;SetHovered(button,false);
        }
        static void SetHovered(Button button,bool selected)
        {
            selected=selected&&button.Enabled;
            bool primary=button.Normal==Hex(R25Theme.Primary), chosen=button.Normal==Hex(R25Theme.RaisedSelected);
            Color fill=!button.Enabled?Hex(R25Theme.Disabled):selected?button.Hover:button.Normal;
            Tint(button,fill);
            if(button.Caption!=null)button.Caption.color=!button.Enabled?Hex(R25Theme.TextDisabled):primary?Hex(R25Theme.TextOnEmber):chosen?Hex(R25Theme.EmberHot):button.Ink;
            Color edge=selected?Hex(R25Theme.Ember):chosen||primary?Hex(R25Theme.EmberHot):Hex(R25Theme.Stroke);
            if(button.Edge!=null){button.Edge.gameObject.SetActive(button.Enabled&&(!button.SelectionEdgeOnly||selected));SetRendererColor(button.Edge,edge);}
            if(button.Focus!=null){button.Focus.gameObject.SetActive(selected&&button.Enabled);SetRendererColor(button.Focus,Hex(R25Theme.Ember));}
            if(button.Marker!=null)button.Marker.gameObject.SetActive(chosen&&button.Enabled);
            if(button.Frames!=null)foreach(var frame in button.Frames)SetRendererColor(frame,edge);
        }
        static void SetRendererColor(Renderer renderer,Color color)
        {var block=tint??(tint=new MaterialPropertyBlock());renderer.GetPropertyBlock(block);block.SetColor("_Color",color);renderer.SetPropertyBlock(block);}
        static MaterialPropertyBlock tint; // reading a renderer's own block replaces whatever was in it
        static void SetPressed(Button button)
        {
            if(button==null||!button.Enabled)return;
            bool primary=button.Normal==Hex(R25Theme.Primary);
            Tint(button,Hex(primary?R25Theme.Ember:R25Theme.Pressed));
            if(button.Edge!=null)SetRendererColor(button.Edge,Hex(primary?R25Theme.Text:R25Theme.EmberHot));
            if(button.Frames!=null)foreach(var frame in button.Frames)SetRendererColor(frame,Hex(R25Theme.EmberHot));
        }
        Button AddButton(Transform parent,string label,float x,float y,float width,float height,Action action,float textHeight=.039f,bool available=true,string ownedId=null)
        {
            Transform surface=Child(parent,label);surface.localPosition=new Vector3(x,y,-.012f);
            var visual=Quad(surface,"Button background",Vector3.zero,new Vector2(width,height),Color.white);
            var caption=Text(surface,label,new Vector3(0,0,-.004f),textHeight,width*.94f,Hex(R25Theme.Text));
            var edge=Quad(surface,"Button underline",new Vector3(0,-height*.5f+.003f,-.002f),new Vector2(width,.006f),Color.white);
            var button=new Button{Surface=surface,Size=new Vector2(width,height),Action=action,Renderer=visual.GetComponent<Renderer>(),Edge=edge.GetComponent<Renderer>(),Caption=caption,Enabled=available,OwnedId=ownedId,SoundId=buttons.Count};buttons.Add(button);
            SetButtonStyle(button,label=="START ROUND"||label=="RESTART ROUND"?Hex(R25Theme.Primary):Hex(R25Theme.Raised),Hex(R25Theme.Text));
            button.Marker=Quad(surface,"Selected diamond",new Vector3(-width*.5f+.0275f,0,-.006f),new Vector2(.010f,.010f),Hex(R25Theme.EmberHot));button.Marker.localRotation=Quaternion.Euler(0,0,45);button.Marker.gameObject.SetActive(false);button.Marker.GetComponent<Renderer>().sortingOrder=11;return button;
        }
        TextMesh Text(Transform parent,string value,Vector3 at,float height,float width,Color color)
        {
            Transform t=Child(parent,"Label");t.localPosition=at;t.localScale=Vector3.one;
            var text=t.gameObject.AddComponent<TextMesh>();text.font=font;text.fontSize=96;text.characterSize=1;text.anchor=TextAnchor.MiddleCenter;text.alignment=TextAlignment.Center;text.richText=false;text.color=color;text.text=value;
            var renderer=t.GetComponent<MeshRenderer>();renderer.sharedMaterial=fontMaterial;renderer.sortingOrder=20;var label=new Label{Text=text,Height=height,MaxWidth=width};labels.Add(label);FitText(label);return text;
        }
        static Transform Child(Transform parent,string name) { var t=new GameObject(name).transform;t.gameObject.layer=5;t.SetParent(parent,false);return t; }
        Transform Quad(Transform parent,string name,Vector3 at,Vector2 size,Color color)
        {
            Transform t=Child(parent,name);t.localPosition=at;
            var mesh=new Mesh();mesh.name="R23 UI quad";mesh.vertices=new[]{new Vector3(-size.x/2,-size.y/2,0),new Vector3(size.x/2,-size.y/2,0),new Vector3(size.x/2,size.y/2,0),new Vector3(-size.x/2,size.y/2,0)};mesh.uv=new[]{new Vector2(0,0),new Vector2(1,0),new Vector2(1,1),new Vector2(0,1)};mesh.colors=color==Hex(R25Theme.Panel)?new[]{Hex(R25Theme.PanelBottom),Hex(R25Theme.PanelBottom),Hex(R25Theme.PanelTop),Hex(R25Theme.PanelTop)}:new[]{color,color,color,color};mesh.triangles=new[]{0,2,1,0,3,2};mesh.RecalculateBounds();
            t.gameObject.AddComponent<MeshFilter>().sharedMesh=mesh;var renderer=t.gameObject.AddComponent<MeshRenderer>();renderer.sharedMaterial=flatMaterial;
            // Overlay bars must sort above their backdrop independent of the
            // renderer-centre distance at the left/right edges of the HUD.
            renderer.sortingOrder=name=="SettingsBoard"||name.IndexOf("backdrop",StringComparison.OrdinalIgnoreCase)>=0?0:name=="Button background"?10:name=="Button underline"?11:name.IndexOf("remaining",StringComparison.OrdinalIgnoreCase)>=0?3:name.IndexOf("track",StringComparison.OrdinalIgnoreCase)>=0?2:1;return t;
        }
        static void Tint(Button button,Color color) { SetRendererColor(button.Renderer,color); }
        void SetBar(Transform bar,float fraction,float width) { if(bar==null)return;float center;if(!barOrigins.TryGetValue(bar,out center)){center=bar.localPosition.x;barOrigins.Add(bar,center);}var scale=bar.localScale;scale.x=Mathf.Max(.0001f,fraction*width);bar.localScale=scale;var at=bar.localPosition;at.x=center-width*(1-fraction)/2;bar.localPosition=at; }
        static string Clean(string value,int max) { string s=(value??"").Replace('\n',' ').Replace('\r',' ').ToUpperInvariant();return s.Length>max?s.Substring(0,max-3)+"...":s; }
        void CenterHudGlyphs(TextMesh text,float centerY)
        {foreach(var label in labels)if(label.Text==text){label.CenterGlyphY=true;label.TargetY=centerY;FitText(label);return;}}
        void FitText(Label label)
        {
            string words=label.Text.text;if(string.IsNullOrEmpty(words))return;
            font.RequestCharactersInTexture(words,label.Text.fontSize,label.Text.fontStyle);
            var bounds=label.Text.GetComponent<MeshRenderer>().localBounds.size;
            // Source sizes are em pixels, not the generated TextMesh line box.
            // R23GodotUI at 96px has a 130.73px line box but ~70.55px capitals;
            // dividing by bounds.y shrank every caption to about half its source size.
            // TextMesh uses 0.1 local units per characterSize/em pixel. Callers
            // express their desired capital height as .72 of the nominal em.
            float em=label.Text.fontSize*label.Text.characterSize*.1f;
            if(em>.00001f&&bounds.x>.00001f)label.Text.transform.localScale=Vector3.one*Mathf.Min(label.Height/(.72f*em),label.MaxWidth/bounds.x);
            // TextMesh bounds include line spacing; lift bar digits 2.5 mm, tuned against the rendered 100/50/7 ink.
            if(label.CenterGlyphY){var p=label.Text.transform.localPosition;p.y=label.TargetY-label.Text.GetComponent<MeshRenderer>().localBounds.center.y*label.Text.transform.localScale.y+(label.Text==healthText||label.Text==shieldText?.0025f:0);label.Text.transform.localPosition=p;}
        }
        // Direct native Camera.Render may precede the first LateUpdate after changing pages.
        public void RefreshTextLayout(){Require();foreach(var label in labels)FitText(label);}
        bool MenuAudioActive(){return isActiveAndEnabled&&Page!=R23UiPage.Loading&&Page!=R23UiPage.Playing&&Page!=R23UiPage.Error;}
        static bool MenuHeadTracked()
        {
            if(!UnityEngine.XR.XRSettings.isDeviceActive)return true;
            bool tracked;return UnityEngine.XR.InputDevices.GetDeviceAtXRNode(UnityEngine.XR.XRNode.Head).TryGetFeatureValue(UnityEngine.XR.CommonUsages.isTracked,out tracked)&&tracked;
        }
        void LateUpdate()
        {
            if(!initialized)return;
            AnimateFriendsWaiting();
            SyncHudStart(); // 0.2.0 FEEDBACK-b3 item 7: START MATCH above the HUD (V020VrUI.HudStart.cs)
            foreach(var button in buttons)SetHovered(button,hovered[0]==button||hovered[1]==button||focusButton==button);for(int hand=0;hand<2;hand++)if(held[hand])SetPressed(pressed[hand]);
            UpdateTitleMoment();
            FollowLoadoutAnchor();
            if(soundEdges.Initialize(MenuAudioActive()&&returnPage==R23UiPage.Ready,MenuHeadTracked(),Application.isFocused,menuAudio.HasCue(R23MenuCue.Initialize)))menuAudio.Play(R23MenuCue.Initialize);
            // Retain nominal source em size, with actual generated width as an overflow guard.
            foreach(var label in labels)if(label.Text.gameObject.activeInHierarchy)FitText(label);
            if(Page==R23UiPage.Playing&&compass.Count==24)
            {
                float yaw=view.transform.eulerAngles.y;
                for(int i=0;i<24;i++){float difference=Mathf.DeltaAngle(yaw,i*15);compass[i].gameObject.SetActive(Mathf.Abs(difference)<=65);var at=compass[i].transform.localPosition;at.x=-.02f+difference*.0021f;compass[i].transform.localPosition=at;}
            }
        }
        static void Clear(Transform parent)
        {
            for(int i=parent.childCount-1;i>=0;i--){var child=parent.GetChild(i);child.gameObject.SetActive(false);var filters=child.GetComponentsInChildren<MeshFilter>(true);foreach(var f in filters)if(f.sharedMesh!=null&&f.sharedMesh.name=="R23 UI quad")Destroy(f.sharedMesh);Destroy(child.gameObject);}
        }
        void OnDestroy()
        {
            Progression.ProgressionRuntime.Awarded-=PickOnAward;FlushPreferences();DisposeTitleMoment();OnDestroyWeaponSkins();if(loadingTexture!=null)Destroy(loadingTexture);
            if(panel!=null&&panel.parent!=transform)Destroy(panel.gameObject);
            if(menuAudio!=null)Destroy(menuAudio.gameObject);
            Font.textureRebuilt-=RefreshFont;
            if(panel!=null)Clear(panel);if(hud!=null){Clear(hud);Destroy(hud.gameObject);}DestroyHudBand();if(shroud!=null){var mesh=shroud.GetComponent<MeshFilter>().sharedMesh;Destroy(mesh);Destroy(shroud.gameObject);}
            foreach(var dot in dots)if(dot!=null)Destroy(dot.GetComponent<MeshFilter>().sharedMesh);
            foreach(var material in materials)Destroy(material);
            foreach(var texture in inventoryTextures.Values)if(texture!=null)Destroy(texture);
        }
        void OnDisable(){if(titleRoot!=null)titleRoot.gameObject.SetActive(false);if(titleVoice!=null)titleVoice.Stop();ClearPointedSettingsHelp();FlushPreferences();soundEdges.ResetHover();if(menuAudio!=null)menuAudio.Stop();foreach(var beam in beams)if(beam!=null)beam.enabled=false;foreach(var dot in dots)if(dot!=null)dot.gameObject.SetActive(false);if(hud!=null)hud.gameObject.SetActive(false);}
        void OnApplicationFocus(bool focused){if(!focused){soundEdges.ResetHover();if(menuAudio!=null)menuAudio.Stop();}}
        void OnEnable(){if(initialized)Build();}
    }
}
#endif
