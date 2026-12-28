#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.HandsWeapons;
using R23MapCatalog = Ashfall.Integration.Playable.World.R23MapCatalog;

namespace Ashfall.Integration.Playable.Builder
{
    // One controller's state for a Builder frame. Tool = the dominant hand (the pointer), Off = the other hand
    // (the modifier buttons). Filled from the VR rig, or by the desktop demo driver.
    public struct R26BuilderHand
    {
        public bool Tracked, Trigger, Grip, Primary, Secondary, Click; public Vector2 Stick;
        public Vector3 Origin, Direction, Position; public Quaternion Rotation;
    }
    public struct R26BuilderFrame { public bool Valid; public R26BuilderHand Tool, Off; }

    public enum R26BuilderPhase { Off, Loading, Edit }
    public enum R26BuilderTool { Hand, Place, Paint, Brush }
    public enum R26BuilderAction { None, Move, Rotate, Scale, Resize }
    public enum R26BuilderScaleMode { Face = 0, Edge = 1, Corner = 2 }
    public struct R26BuilderScaleTarget
    {
        public R26BuilderScaleMode Mode;
        public int FaceAxis, Axis1, Axis2;
        public float FaceSign, Sign1, Sign2;
        public Vector3 HitOffsetLocal;
    }

    // r24 BUILDER: the Builder mode itself. Lives on the playable loop's object, created from the main menu.
    //   Off      the menu or a match. If a creation is switched on for the map being played (offline), its pieces
    //            are shown as static geometry.
    //   Loading  the base map of a creation is being loaded.
    //   Edit     the player flies around the base map and edits the creation with the controls in R26Builder.Tool.cs.
    // The loop keeps running untouched: the UI stays on its Ready page, so weapons, pickups and matches are idle,
    // and the rig is moved through its existing carrier seam (the one drop pods use) while flying.
    [DefaultExecutionOrder(-90)]
    public sealed partial class R26Builder : MonoBehaviour
    {
        public static R26Builder Instance { get; private set; }
        R23PlayableLoop loop; R23VrUI ui; R26BuilderWorld world; R26BuilderHud hud;
        readonly R26BuilderScene scene = new R26BuilderScene();
        Func<R23RigCarrierMotion?> priorCarrier; Action<Vector3> priorCarrierAccepted;
        R26BuilderDocument pending; string overlayLoaded = null; bool overlayStale = true, playAfterExit, overlayFromRoom; int roomRevision = -1;
        bool zoomActive,zoomOwnsCarrier;
        float zoomSpan;
        Vector3 zoomDirection;
        Vector3 pendingMove; float flyHeld, nextAutosave; bool turnArmed = true;
        // What "exit without saving" goes back to: the creation as it was at the last deliberate save (null = it had no file).
        R26BuilderDocument baseline; bool autosaved, hubOpenLastUpdate;
        R26BuilderFrame last; readonly bool[] triggerHeld = new bool[2], gripHeld = new bool[2];

        public R26BuilderPhase Phase { get; private set; }
        public R26BuilderScene Scene { get { return scene; } }
        public R26BuilderWorld World { get { return world; } }
        public string Status { get; private set; }               // last message for the menu ("SAVED", an error, ...)
        public bool MenuOpen { get; private set; }
        public bool ExitMenuOpen { get; private set; }
        public int MenuTab { get; private set; }
        public Vector3 MenuPosition { get; private set; }
        public Quaternion MenuRotation { get; private set; }
        // Scripted input for the desktop demo and tests. Null in the headset.
        public Func<R26BuilderFrame> InputOverride;
        public bool Fly { get { return R26BuilderStore.Settings.fly; } }
        public bool SnapOn { get { return R26BuilderStore.Settings.snap; } }
        public float GridStep { get { return SnapOn ? R26BuilderRules.GridSteps[R26BuilderStore.Settings.gridIndex] : 0; } }
        public float AngleStep { get { return SnapOn ? R26BuilderRules.AngleSteps[R26BuilderStore.Settings.angleIndex] : 0; } }
        public string ActiveMap { get { return R26BuilderStore.Settings.activeMap; } }

        public static R26Builder Ensure(R23VrUI menu)
        {
            if (Instance != null) return Instance; if (startFailed || menu == null) return null;
            var root = menu.GetComponentInParent<R23PlayableLoop>();
            if (root == null || !root.Ready || root.Rig == null || root.Map == null || root.Lobby == null) return null;
            var builder = root.gameObject.AddComponent<R26Builder>();
            try { builder.Initialize(root, menu); }
            catch (Exception e)
            {
                // One failed start must not be retried on every menu redraw; the game carries on without Builder.
                startFailed = true; Debug.LogException(e); if (builder.world != null) Destroy(builder.world); if (builder.hud != null) Destroy(builder.hud); Destroy(builder); return null;
            }
            Instance = builder; return builder;
        }
        static bool startFailed;
        void Initialize(R23PlayableLoop root, R23VrUI menu)
        {
            loop = root; ui = menu;
            world = gameObject.AddComponent<R26BuilderWorld>(); world.Initialize(loop.Map.transform, scene);
            hud = gameObject.AddComponent<R26BuilderHud>(); hud.Initialize(ui.BuilderFont, ui.BuilderFontMaterial, world.LineMaterial, loop.Rig.Head.transform);
            priorCarrier = loop.Rig.ReadCarrierMotion; loop.Rig.ReadCarrierMotion = Carrier;
            priorCarrierAccepted = loop.Rig.CarrierMotionAccepted; loop.Rig.CarrierMotionAccepted = CarrierAccepted;
            loop.Rig.MenuPressed += OnRigMenu; R26BuilderStore.MapsChanged += MarkOverlayStale; R26BuilderStore.SettingsChanged += MarkOverlayStale;
            Application.onBeforeRender += BeforeRender;
            // Optional parts must never take the editor down with them.
            try { R26BuilderCosmeticsView.Ensure(loop); } catch (Exception e) { Debug.LogException(e); }
            R26PaintStudio.Init(this, loop);
            brushColor = 2; placeShape = (int)R26BuilderShape.Cube;
            Debug.LogFormat(LogType.Log, LogOption.NoStacktrace, this, "R26 BUILDER ready store={0} maps={1} active={2}", R26BuilderStore.Root, R26BuilderStore.Maps.Count, ActiveMap);
        }
        void OnDestroy()
        {
            if (Instance == this) Instance = null;
            Application.onBeforeRender -= BeforeRender; R26BuilderStore.MapsChanged -= MarkOverlayStale; R26BuilderStore.SettingsChanged -= MarkOverlayStale;
            if (loop != null && loop.Rig != null)
            {
                loop.Rig.MenuPressed -= OnRigMenu;
                if (loop.Rig.ReadCarrierMotion == Carrier) loop.Rig.ReadCarrierMotion = priorCarrier;
                if (loop.Rig.CarrierMotionAccepted == CarrierAccepted) loop.Rig.CarrierMotionAccepted = priorCarrierAccepted;
            }
        }
        void MarkOverlayStale() { overlayStale = true; }

        // ---- entering and leaving the editor ----
        public bool CanEdit { get { return loop != null && loop.Ready && Phase == R26BuilderPhase.Off && ui.Page == R23UiPage.Ready && ui.BuilderOffline && loop.Lobby.Visible; } }
        public bool NewMap(string baseMap)
        {
            var choice = R23MapCatalog.ResolveSelection(baseMap ?? R26BuilderRules.DefaultBaseMap);
            if (choice == null) { Status = "NO FORGE MAPS ARE INSTALLED"; return false; }
            baseMap = choice.Id;
            return BeginEdit(new R26BuilderDocument { name = R26BuilderStore.FreeName("MAP"), baseMap = baseMap });
        }
        public bool EditMap(string name)
        {
            var doc = R26BuilderStore.Load(name); if (doc == null) { Status = "COULD NOT OPEN " + name; return false; }
            return BeginEdit(doc);
        }
        bool BeginEdit(R26BuilderDocument doc)
        {
            if (!CanEdit) { Status = ui != null && !ui.BuilderOffline ? "LEAVE THE ROOM TO BUILD" : "BUILDER IS BUSY"; return false; }
            if (!ResolveBase(doc)) { Status = "BASE MAP IS NOT INSTALLED"; return false; }
            pending = doc; Phase = R26BuilderPhase.Loading; Status = "";
            if (loop.MapNeedsReload(doc.baseMap)) loop.SelectMap(doc.baseMap, false);
            ui.BuilderRefresh(); return true;
        }
        // Existing creations need their authored base map to preserve placement and alignment.
        static bool ResolveBase(R26BuilderDocument doc)
        {
            var choice = doc == null ? null : R23MapCatalog.Find(String.IsNullOrEmpty(doc.baseMap) ? R26BuilderRules.DefaultBaseMap : doc.baseMap);
            if (choice == null) return false; doc.baseMap = choice.Id; return true;
        }
        void EnterEdit()
        {
            var doc = pending; pending = null; overlayLoaded = null; overlayStale = true; overlayFromRoom = false;
            scene.Load(doc); world.SetMode(R26BuilderWorldMode.Edit); baseline = R26BuilderStore.Exists(doc.name) ? scene.ToDocument() : null; autosaved = false;
            loop.Lobby.Hide(); loop.Map.SetWorldVisible(true);
            Vector3 spawn = loop.Map.WarmupSpawn; loop.Rig.SetSpawn(spawn, loop.Map.Bounds.center); if (loop.Calibration != null) loop.Calibration.NotifyRootPoseReset();
            var spawns = new List<Vector3> { spawn }; if ((loop.Map.GameSpawn - spawn).sqrMagnitude > 1) spawns.Add(loop.Map.GameSpawn); world.SetSpawnMarkers(spawns, new Color(.22f, .78f, .72f));
            Phase = R26BuilderPhase.Edit; MenuOpen = false; ExitMenuOpen = false; ResetTool(); needNeutral[0] = needNeutral[1] = true; pendingMove = Vector3.zero; flyHeld = 0; nextAutosave = Time.unscaledTime + 60; last = default(R26BuilderFrame);
            Status = scene.Count == 0 ? "PRESS " + ToolPrimaryName + " FOR SHAPES" : "";
            ui.BuilderRefresh();
            Debug.LogFormat(LogType.Log, LogOption.NoStacktrace, this, "R26 BUILDER edit name={0} base={1} pieces={2} spawn={3}", scene.Name, scene.BaseMap, scene.Count, spawn.ToString("F2"));
        }
        // True when leaving without saving would lose something (an autosave does not count as saved).
        public bool HasUnsavedChanges { get { return Phase == R26BuilderPhase.Edit && (scene.Dirty || autosaved); } }
        public bool Save() { return Save(false); }
        // automatic: a safety copy (timer, headset taken off, the game leaving the editor). It does not move the baseline.
        bool Save(bool automatic)
        {
            if (Phase != R26BuilderPhase.Edit) return false;
            if (scene.Name.Length == 0) scene.Name = R26BuilderStore.FreeName("MAP");
            var doc = scene.ToDocument(); bool saved = R26BuilderStore.Save(doc);
            if (saved) { scene.MarkSaved(); Status = (automatic ? "AUTOSAVED " : "SAVED ") + scene.Name; if (automatic) autosaved = true; else { baseline = doc; autosaved = false; } }
            else Status = "SAVE FAILED: " + (R26BuilderStore.LastError ?? "STORAGE");
            nextAutosave = Time.unscaledTime + 60; return saved;
        }
        // The headset coming off pauses the app; it may never resume.
        void OnApplicationPause(bool paused) { if (paused && Phase == R26BuilderPhase.Edit) { CancelDrag(); if (scene.Dirty) Save(true); } }
        public bool Rename(string name)
        {
            name = R26BuilderRules.CleanName(name); if (Phase != R26BuilderPhase.Edit || name.Length == 0) return false; if (name == scene.Name) return true;
            if (R26BuilderStore.Exists(name) && R26BuilderStore.Slug(name) != R26BuilderStore.Slug(scene.Name)) { Status = "THAT NAME IS TAKEN"; return false; }
            string old = scene.Name; bool hadFile = R26BuilderStore.Exists(old); scene.Name = name;
            if (!Save()) { scene.Name = old; return false; }
            if (hadFile && R26BuilderStore.Slug(old) != R26BuilderStore.Slug(name)) { bool active = ActiveMap == old; R26BuilderStore.Delete(old); if (active) SetActiveMap(name); }
            return true;
        }
        // Leaves the editor for the menu. play: start the base map with this creation switched on.
        // toMainMenu: land directly on the start screen instead of the Builder hub.
        // False (and the editor stays open, with the reason in Status) when storage refused the save or the discard.
        public bool ExitEdit(bool save, bool play = false, bool toMainMenu = false)
        {
            if (Phase != R26BuilderPhase.Edit) return false;
            CancelDrag();
            if (save || play) { if (!Save()) { ui.BuilderRefresh(); return false; } }
            else if (autosaved)
            {
                // Discard really discards: put back what was there at the last deliberate save.
                bool restored = baseline != null ? R26BuilderStore.Save(baseline) : R26BuilderStore.Delete(scene.Name);
                if (!restored) { Status = "COULD NOT DISCARD: " + (R26BuilderStore.LastError ?? "STORAGE"); ui.BuilderRefresh(); return false; }
            }
            string name = scene.Name, baseMap = scene.BaseMap; bool saved = R26BuilderStore.Exists(name);
            Phase = R26BuilderPhase.Off; MenuOpen = false; ExitMenuOpen = false; hud.HideAll(); world.SetMode(R26BuilderWorldMode.Hidden); overlayLoaded = null; overlayStale = true;
            loop.Map.SetWorldVisible(false); loop.Lobby.Show(); loop.Rig.SetSpawn(loop.Lobby.Spawn, loop.Lobby.Spawn + Vector3.forward); if (loop.Calibration != null) loop.Calibration.NotifyRootPoseReset();
            if (toMainMenu && !play) ui.BuilderShowMainMenu(); else ui.BuilderShowHub();
            if (play && saved) { SetActiveMap(name); playAfterExit = ui.BuilderPlay(baseMap); }
            Debug.LogFormat(LogType.Log, LogOption.NoStacktrace, this, "R26 BUILDER exit name={0} saved={1} play={2} mainMenu={3}", name, saved, play, toMainMenu);
            return true;
        }
        // Something else took the game away (a room, a map change): keep the work, drop the editor.
        void AbortEdit(string why)
        {
            CancelDrag(); if (scene.Dirty) Save(true);
            Phase = R26BuilderPhase.Off; MenuOpen = false; ExitMenuOpen = false; pending = null; hud.HideAll(); world.SetMode(R26BuilderWorldMode.Hidden); overlayLoaded = null; overlayStale = true;
            ui.BuilderHome();   // the panel may still be floating where the editor's menu was
            Debug.LogFormat(LogType.Log, LogOption.NoStacktrace, this, "R26 BUILDER edit ended: {0}", why);
        }
        // Menu: play a saved creation now (offline). It becomes the creation shown on its base map.
        public bool PlayMap(string name)
        {
            var doc = R26BuilderStore.Load(name); if (doc == null || !CanEdit) { Status = doc == null ? "COULD NOT OPEN " + name : "LEAVE THE ROOM TO PLAY A BUILT MAP"; return false; }
            if (!ResolveBase(doc)) { Status = "BASE MAP IS NOT INSTALLED"; return false; }
            SetActiveMap(doc.name); return ui.BuilderPlay(doc.baseMap);
        }
        public void SetActiveMap(string name)
        {
            name = R26BuilderRules.CleanName(name); if (R26BuilderStore.Settings.activeMap == name) return;
            R26BuilderStore.Settings.activeMap = name; R26BuilderStore.SaveSettings(); overlayStale = true;
        }

        // ---- menu ----
        void PositionMenu()
        {
            Transform head = loop.Rig.Head.transform; Vector3 forward = Vector3.ProjectOnPlane(head.forward, Vector3.up); if (forward.sqrMagnitude < .0001f) forward = loop.Rig.transform.forward; forward.Normalize();
            MenuPosition = head.position + forward * 1.45f; MenuRotation = Quaternion.LookRotation(forward, Vector3.up);
        }
        public void OpenMenu(int tab)
        {
            if (Phase != R26BuilderPhase.Edit) return; CancelDrag();
            if (!MenuOpen) PositionMenu();
            MenuOpen = true; ExitMenuOpen = false; MenuTab = Mathf.Clamp(tab, 0, 4); hud.HideAll(); world.HideGhost(); world.HideGrid(); world.HideScaleGizmo(); ui.BuilderRefresh();
        }
        // Dedicated Pause / Exit overlay opened by the left controller menu button or the header EXIT button.
        public void OpenExitMenu()
        {
            if (Phase != R26BuilderPhase.Edit) return; CancelDrag();
            if (!MenuOpen) PositionMenu();
            MenuOpen = true; ExitMenuOpen = true; hud.HideAll(); world.HideGhost(); world.HideGrid(); world.HideScaleGizmo(); ui.BuilderRefresh();
        }
        public void SetMenuTab(int tab) { ExitMenuOpen = false; MenuTab = Mathf.Clamp(tab, 0, 4); ui.BuilderRefresh(); }
        public void CloseMenu() { if (!MenuOpen) return; MenuOpen = false; ExitMenuOpen = false; ui.BuilderRefresh(); }
        // Left controller menu button: Pause / Exit in the editor (matching the rest of Ashfall), or Back from the hub.
        void OnRigMenu()
        {
            if (Phase == R26BuilderPhase.Edit) { if (MenuOpen && ExitMenuOpen) CloseMenu(); else OpenExitMenu(); return; }
            if (Phase == R26BuilderPhase.Off && ui != null && ui.BuilderHubOpen && hubOpenLastUpdate) ui.CloseBuilderHub();
        }
        // Test/demo entry point driving the exact same handler as the left controller menu button.
        internal void TriggerRigMenu() { OnRigMenu(); }

        // ---- settings shared with the menu ----
        public void SetSnap(bool on) { R26BuilderStore.Settings.snap = on; R26BuilderStore.SaveSettings(); }
        public void SetGridIndex(int index) { R26BuilderStore.Settings.gridIndex = Mathf.Clamp(index, 0, R26BuilderRules.GridSteps.Length - 1); R26BuilderStore.Settings.snap = true; R26BuilderStore.SaveSettings(); }
        public void SetAngleIndex(int index) { R26BuilderStore.Settings.angleIndex = Mathf.Clamp(index, 0, R26BuilderRules.AngleSteps.Length - 1); R26BuilderStore.Settings.snap = true; R26BuilderStore.SaveSettings(); }
        public void SetFly(bool on) { if (R26BuilderStore.Settings.fly == on) return; R26BuilderStore.Settings.fly = on; R26BuilderStore.SaveSettings(); pendingMove = Vector3.zero; flyHeld = 0; }
        public void SetHints(bool on) { R26BuilderStore.Settings.hints = on; R26BuilderStore.SaveSettings(); }
        public bool Hints { get { return R26BuilderStore.Settings.hints; } }

        // ---- input ----
        int ToolHandIndex { get { return ui.Settings.DominantHand == 0 ? 0 : 1; } }
        public string ToolPrimaryName { get { return ToolHandIndex == 1 ? "A" : "X"; } }
        public string ToolSecondaryName { get { return ToolHandIndex == 1 ? "B" : "Y"; } }
        public string OffPrimaryName { get { return ToolHandIndex == 1 ? "X" : "A"; } }
        public string OffSecondaryName { get { return ToolHandIndex == 1 ? "Y" : "B"; } }
        public string OffSideName { get { return ToolHandIndex == 1 ? "LEFT" : "RIGHT"; } }
        public string ToolSideName { get { return ToolHandIndex == 1 ? "RIGHT" : "LEFT"; } }

        internal R26BuilderFrame PaintFrame() { return ReadFrame(); }
        R26BuilderFrame ReadFrame()
        {
            if (InputOverride != null) return InputOverride();
            var rig = loop.Rig; bool hardware = rig.DisplayRunning && rig.Tracking && rig.SessionFocused; int toolHand = ToolHandIndex;
            var frame = new R26BuilderFrame { Tool = ReadHand(toolHand, hardware), Off = ReadHand(1 - toolHand, hardware) };
            frame.Valid = hardware && frame.Tool.Tracked; return frame;
        }
        R26BuilderHand ReadHand(int index, bool hardware)
        {
            var rig = loop.Rig; var sample = index == 0 ? rig.LeftInput : rig.RightInput; Transform node = index == 0 ? rig.Left : rig.Right;
            var hand = new R26BuilderHand(); hand.Tracked = hardware && sample.Tracked && (index == 0 ? rig.LeftAimTracked : rig.RightAimTracked);
            if (!hand.Tracked) { triggerHeld[index] = gripHeld[index] = false; return hand; }
            // Hysteresis so a half-pulled trigger cannot flicker a drag on and off.
            triggerHeld[index] = sample.Trigger > (triggerHeld[index] ? .4f : .6f); gripHeld[index] = sample.Grip > (gripHeld[index] ? .4f : .6f);
            hand.Trigger = triggerHeld[index]; hand.Grip = gripHeld[index]; hand.Primary = sample.Primary; hand.Secondary = sample.Secondary; hand.Click = sample.Click;
            hand.Stick = new Vector2(sample.StickX, sample.StickY);
            hand.Origin = index == 0 ? rig.LeftAimPosition : rig.RightAimPosition; hand.Direction = R23TrackedGripPose.Forward(node); hand.Position = node.position; hand.Rotation = node.rotation;
            return hand;
        }
        // A hand that lost tracking, or the editor just opening, must show every button released once before its
        // buttons count again: a trigger still held when tracking returns must not place or grab anything.
        readonly bool[] needNeutral = { true, true };
        R26BuilderFrame Rearm(R26BuilderFrame frame) { frame.Tool = Rearm(frame.Tool, 0); frame.Off = Rearm(frame.Off, 1); return frame; }
        R26BuilderHand Rearm(R26BuilderHand hand, int slot)
        {
            if (!hand.Tracked) { needNeutral[slot] = true; return hand; }
            if (!needNeutral[slot]) return hand;
            if (!hand.Trigger && !hand.Grip && !hand.Primary && !hand.Secondary && !hand.Click) { needNeutral[slot] = false; return hand; }
            hand.Trigger = hand.Grip = hand.Primary = hand.Secondary = hand.Click = false; hand.Stick = Vector2.zero; return hand;
        }
        static Vector2 Dead(Vector2 stick) { float m = stick.magnitude; return m < .18f ? Vector2.zero : stick * ((m - .18f) / (.82f * m)); }

        // ---- flying: the rig's carrier seam moves the root; the rig keeps every tracked pose ----
        R23RigCarrierMotion? Carrier()
        {
            if (!zoomOwnsCarrier && (Phase != R26BuilderPhase.Edit || !Fly)) return priorCarrier == null ? null : priorCarrier();
            Vector3 target = loop.Rig.transform.position + pendingMove; pendingMove = Vector3.zero;
            return new R23RigCarrierMotion { Target = target, Flying = true };
        }
        void CarrierAccepted(Vector3 at) { if (!zoomOwnsCarrier && (Phase != R26BuilderPhase.Edit || !Fly) && priorCarrierAccepted != null) priorCarrierAccepted(at); }
        bool ZoomWithGrips(R26BuilderFrame frame,float seconds)
        {
            var a=frame.Tool;var b=frame.Off;
            if(!a.Tracked||!b.Tracked||!a.Grip||!b.Grip||a.Trigger||b.Trigger){
                zoomActive=false;return false;
            }
            float span=Vector3.Distance(a.Position,b.Position);
            if(!zoomActive){
                zoomSpan=span;zoomDirection=loop.Rig.Head.transform.forward;
                zoomActive=true;pendingMove=Vector3.zero;
            }
            float delta=span-zoomSpan;
            if(Mathf.Abs(delta)>.003f){
                pendingMove+=zoomDirection*Mathf.Clamp(delta*48f,-48f*seconds,48f*seconds);
                zoomSpan=span;
            }
            return true;
        }
        void TickFly(R26BuilderFrame frame, float seconds, bool toolStickFree)
        {
            if (MenuOpen || !Fly) { pendingMove = Vector3.zero; flyHeld = 0; return; }
            Transform head = loop.Rig.Head.transform; Vector2 move = frame.Off.Tracked ? Dead(frame.Off.Stick) : Vector2.zero, look = frame.Tool.Tracked && toolStickFree ? Dead(frame.Tool.Stick) : Vector2.zero;
            float amount = Mathf.Min(1, move.magnitude); flyHeld = amount > .6f ? flyHeld + seconds : 0;
            // Gentle at small deflection for lining things up; a long push speeds up for crossing a map.
            float speed = Mathf.Lerp(1.5f, 8f, amount) * (1 + 1.5f * Mathf.Clamp01((flyHeld - 1.5f) / 2f));
            Vector3 right = head.right; right.y = 0; if (right.sqrMagnitude < .0001f) right = loop.Rig.transform.right; right.Normalize();
            Vector3 velocity = (head.forward * move.y + right * move.x) * speed;
            if (Mathf.Abs(look.y) > .35f && Mathf.Abs(look.y) > Mathf.Abs(look.x)) velocity += Vector3.up * look.y * 5f;
            pendingMove += velocity * seconds;
            float degrees = 0;
            if (ui.Settings.Turning == R23Turning.Snap)
            {
                if (Mathf.Abs(look.x) < .3f) turnArmed = true;
                else if (turnArmed && Mathf.Abs(look.x) > .7f && Mathf.Abs(look.x) > Mathf.Abs(look.y)) { turnArmed = false; degrees = Mathf.Sign(look.x) * ui.Settings.SnapDegrees; }
            }
            else if (Mathf.Abs(look.x) > Mathf.Abs(look.y)) degrees = look.x * ui.Settings.SmoothDegreesPerSecond * .5f * seconds;
            if (degrees != 0) loop.Rig.transform.RotateAround(head.position, Vector3.up, degrees);
        }

        // ---- frame ----
        void Update()
        {
            if (loop == null || ui == null) return;
            float seconds = Mathf.Min(Time.unscaledDeltaTime, .1f);
            bool wasZooming=zoomOwnsCarrier;
            zoomOwnsCarrier=false;
            if(wasZooming)pendingMove=Vector3.zero;
            if (Phase == R26BuilderPhase.Loading)
            {
                if (pending == null) { Phase = R26BuilderPhase.Off; return; }
                if (loop.Failure != null) { AbortEdit("map load failed"); ui.BuilderRefresh(); return; }
                if (loop.Ready && loop.Map.IsLoaded && loop.Map.MapId == pending.baseMap && ui.Page == R23UiPage.Ready && loop.Lobby.Visible) EnterEdit();
                return;
            }
            if (Phase == R26BuilderPhase.Edit)
            {
                if (!loop.Ready || loop.Lobby.Visible || ui.Page != R23UiPage.Ready || !ui.BuilderOffline || !loop.Map.IsLoaded || loop.Map.MapId != scene.BaseMap) { AbortEdit("the game left the editor"); return; }
                var frame = Rearm(ReadFrame()); hud.SetAnchors(ToolHandIndex == 1 ? loop.Rig.Right : loop.Rig.Left, ToolHandIndex == 1 ? loop.Rig.Left : loop.Rig.Right);
                bool navigationAllowed=!MenuOpen && (action==R26BuilderAction.None || dragIsCopy&&!dragEngaged);
                zoomOwnsCarrier=navigationAllowed && ZoomWithGrips(frame,seconds);
                if(!navigationAllowed)zoomActive=false;
                if(zoomOwnsCarrier){
                    if(dragIsCopy)CancelDrag();
                    R26PaintStudio.Instance.End();hud.HideAll();world.HideGhost();world.HideGrid();world.HideScaleGizmo();
                    loop.Rig.MenuLocomotion=false;last=frame;return;
                }
                bool toolStickFree = TickTool(frame, seconds);
                // Walking uses the menu's walk/turn with collisions. It stands still while the tool is using a stick
                // (a drag, an undo flick), so an edit never steers the player.
                loop.Rig.MenuLocomotion = !Fly && !MenuOpen && toolStickFree;
                TickFly(frame, seconds, toolStickFree);
                if (!MenuOpen) ui.BuilderHidePointers();
                last = frame;
                if (scene.Dirty && Time.unscaledTime >= nextAutosave && action == R26BuilderAction.None) Save(true);
                return;
            }
            if(loop.SpectatorZoomAllowed)zoomOwnsCarrier=ZoomWithGrips(ReadFrame(),seconds);
            else zoomActive=false;
            TickOverlay();
            hubOpenLastUpdate = ui.BuilderHubOpen;
        }
        [BeforeRenderOrder(1400)]   // after the loop's menu pointer refresh at 1300, which would draw its beams again
        void BeforeRender() { if (Phase == R26BuilderPhase.Edit && !MenuOpen && ui != null) ui.BuilderHidePointers(); }

        // Off: show the switched-on creation while its base map is being played offline.
        void TickOverlay(bool preparingSpawn = false)
        {
            if (playAfterExit && ui.Page == R23UiPage.Playing) playAfterExit = false;
            bool room = !ui.BuilderOffline;
            if (room)
            {
                // In a room everyone shows the creation the room shares (R26BuilderRoom), never a private one.
                if (!overlayFromRoom || roomRevision != R26BuilderRoom.Revision)
                {
                    overlayFromRoom = true; roomRevision = R26BuilderRoom.Revision; overlayLoaded = null;
                    scene.Load(R26BuilderRoom.Shared ?? new R26BuilderDocument { name = "", pieces = new R26BuilderPiece[0] });
                }
            }
            else
            {
                string wanted = ActiveMap;
                if (overlayFromRoom || overlayStale || overlayLoaded != wanted)
                {
                    overlayFromRoom = false; overlayStale = false; overlayLoaded = wanted; var doc = wanted.Length == 0 ? null : R26BuilderStore.Load(wanted);
                    if (doc != null && !ResolveBase(doc)) doc = null;   // its base map is not installed here: nothing to show
                if (doc == null && wanted.Length > 0) { R26BuilderStore.Settings.activeMap = ""; overlayLoaded = ""; }
                    scene.Load(doc ?? new R26BuilderDocument { name = "", pieces = new R26BuilderPiece[0] });
                }
            }
            bool show = scene.Count > 0 && loop.Ready && loop.Map.IsLoaded && loop.Map.MapId == scene.BaseMap && (preparingSpawn || !loop.Lobby.Visible && ui.Page != R23UiPage.Loading);
            world.SetMode(show ? R26BuilderWorldMode.Play : R26BuilderWorldMode.Hidden);
        }
        // True while the switched-on creation is part of the map being played.
        public bool OverlayShown { get { return Phase == R26BuilderPhase.Off && world != null && world.Mode == R26BuilderWorldMode.Play; } }
    }
}
#endif
