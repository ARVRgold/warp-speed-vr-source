#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using Ashfall.Core;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.Input;
using Ashfall.Integration.Playable.Appearance;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Modules.Player;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Editor.Playable
{
    // Finite checks of the latest human feedback, using the actual loaded Root.
    public static partial class R24Feedback6237Smoke
    {
        const BindingFlags Fields=BindingFlags.Instance|BindingFlags.Public|BindingFlags.NonPublic;
        static object Read(object value,string name){var f=value.GetType().GetField(name,Fields);if(f==null)throw new InvalidOperationException("Missing inspected field "+name);return f.GetValue(value);}
        static object Call(object value,string name,params object[] args){var m=value.GetType().GetMethod(name,Fields);if(m==null)throw new InvalidOperationException("Missing real callback "+name);return m.Invoke(value,args);}
        static void Need(bool yes,string message){if(!yes)throw new InvalidOperationException(message);}
        // 0.2.0 b3 item 12 (author): a map card loads the map but keeps the player in the menu city (LoadMapForLobby);
        // the warm-up entry (RequestMapLobby) then places them at the map's warm-up spawn. 0.2.1 integration.
        static IEnumerator LobbyFirstThenWarmup(R23PlayableLoop loop,string label)
        {
            float ready=Time.realtimeSinceStartup+60;while(!loop.Ready&&loop.Failure==null&&Time.realtimeSinceStartup<ready)yield return null;
            Need(loop.Ready&&loop.ActualMatchRules==null,label+": map card enters local lobby without active match: "+loop.Failure);
            Need(loop.Lobby.Visible&&Vector3.Distance((Vector3)Read(loop.Rig,"spawn"),loop.Lobby.Spawn)<10,label+": map card stays in the menu city (lobby-first; R26 menu slot offsets the feet from Lobby.Spawn)");
            Need(Vector3.Distance((Vector3)Read(loop,"activeSpawn"),loop.Map.WarmupSpawn)<.001f,label+": pending spawn is the map warm-up spawn");
            Need(loop.UI.RequestMapLobby(),label+": actual warm-up entry refused");
            float end=Time.realtimeSinceStartup+60;while((loop.UI.Page!=R23UiPage.Playing||loop.Lobby.Visible)&&loop.Failure==null&&Time.realtimeSinceStartup<end)yield return null;
            Need(loop.UI.Page==R23UiPage.Playing&&!loop.Lobby.Visible,label+": warm-up entry reaches play: "+loop.Failure);
            Need(Vector3.Distance((Vector3)Read(loop.Rig,"spawn"),loop.Map.WarmupSpawn)<.001f,label+": warm-up entry spawn");
        }
        // Holds the laser on a zine tear tab until the action fires (while-condition turns false) or 1.5 s pass.
        static IEnumerator HoldTear(R23PlayableLoop loop,string prefix,Func<bool> pending)
        {
            Func<Ashfall.Integration.Playable.UI.Zine.ZineControl> find=()=>{Ashfall.Integration.Playable.UI.Zine.ZineControl found=null;foreach(var c in loop.UI.ZineControls)if(c!=null&&c.name.StartsWith(prefix,StringComparison.Ordinal))found=c;return found;};
            var tear=find();Need(tear!=null,"Zine control "+prefix);
            Vector3 hand=loop.Rig.Head.transform.position+new Vector3(.18f,-.35f,.1f);Vector3 last=tear.transform.position;float until=Time.realtimeSinceStartup+1.5f;
            // Sheets rebuild while held; re-resolve the tab by name each frame (a rebuilt tab keeps its name and place).
            while(pending()&&Time.realtimeSinceStartup<until){if(tear==null)tear=find();if(tear==null)break;last=tear.transform.position;loop.UI.UpdatePointer(1,hand,last-hand,true);yield return null;}
            loop.UI.UpdatePointer(1,hand,last-hand,false);
        }
        static object Button(R23VrUI ui,string caption,string id=null)
        {foreach(var b in (IEnumerable)Read(ui,"buttons")){var text=(TextMesh)Read(b,"Caption");if(id!=null?(string)Read(b,"OwnedId")==id:text!=null&&text.text==caption)return b;}throw new InvalidOperationException("Actual button missing "+caption+" / "+id);}
        static void Pointer(R23VrUI ui,object button,bool grip)
        {
            var surface=(Transform)Read(button,"Surface");var origin=surface.TransformPoint(new Vector3(0,0,-.4f));var direction=surface.forward;
            ui.UpdateLoadoutPointer(1,origin,direction,false,false,true);
            ui.UpdateLoadoutPointer(1,origin,direction,!grip,grip,true);
            if(!grip)ui.UpdateLoadoutPointer(1,origin,direction,false,false,true);
        }
        public static IEnumerator Check(R23PlayableLoop loop,string group,Action<string> note)
        {
            loop.EndMatch();loop.UI.ClearMatchSelection();loop.RestartRound();loop.UI.SetPlaying();
            if(group=="6237BuildEmpty257")return BuildEmpty257(loop,note);
            if(group=="6237DtGrip257")return DtGrip257(loop,note);
            if(group=="6237PaddleReady257")return PaddleReady257(loop,note);
            if(group=="6237UiClutter257")return UiClutter257(loop,note);
            if(group=="6237SourcePadCue")return SourcePadCue(loop,note);
            if(group=="6237ZoneHumRemaining")return ZoneDangerHum(loop,note,true);
            if(group=="6237ZoneDangerHum")return ZoneDangerHum(loop,note);
            if(group=="6237ZoneAcceptedHurtVoices")return ZoneAcceptedHurtVoices(loop,note);
            if(group=="6237BackpackReleaseOwned")return BackpackReleaseOwned(loop,note);
            if(group=="6237BackpackDragCatalog")return BackpackDragCatalog(loop,note);
            if(group=="6237AwpCurrentGallery")return GalleryCurrentAwpRay(loop,note);
            if(group=="6237AwpCurrentCarried")return CarriedCurrentAwpRay(loop,note);
            if(group=="6237Dt11RemainingAudio")return Dt11RemainingAudioControls(loop,note);
            if(group=="6237Dt11SourceAudio")return Dt11SourceAudio(loop,note);
            if(group=="6237SourceDrinkStacks")return SourceDrinkStacks(loop,note);
            if(group=="6237GalleryFeedbackRightCX4")return GalleryFeedbackC1(loop,"cx4",note,1);
            if(group.StartsWith("6237GalleryFeedback/",StringComparison.Ordinal))return GalleryFeedbackC1(loop,group.Substring("6237GalleryFeedback/".Length),note);
            if(group.StartsWith("98254GalleryTracer/",StringComparison.Ordinal))return GalleryTracer98254(loop,group.Substring("98254GalleryTracer/".Length),note);
            if(group=="98254PaddleWheel")return PaddlesWheel98254(loop,note);
            if(group=="98254PaddleMeter")return PaddleMeter98254(loop,note);
            if(group=="98254TdmHud")return TdmHud98254(loop,note);
            if(group=="98254MeshSidesRepair")return MeshSidesRepair98254(loop,note);
            if(group=="98254MeshOverhangWalk")return MeshOverhangWalk98254(loop,note);
            if(group=="98254ContinuousCrouch")return ContinuousCrouch98254(loop,note);
            if(group=="98254ThinMeshObservation")return ThinMeshObservation98254(loop,note);
            if(group=="98254BuildOverlap")return BuildingPlacement98254(loop,note);
            if(group=="98254BuildBeam")return BuildingBeam98254(loop,note);
            if(group=="98254MaterialResponses")return SharedSheen98254(loop,note);
            if(group=="98254EitherHandTransfersRemaining")return EitherHandTransfers98254(loop,note,true);
            if(group=="98254EitherHandTransfers")return EitherHandTransfers98254(loop,note);
            if(group=="98254SupplyNeighbors")return SupplyNeighbors98254(loop,note);
            if(group=="6237Round2MapVitals")return Round2MapVitals(loop,note);
            if(group=="6237Round2Crouch")return Round2Crouch(loop,note);
            if(group=="6237Round2HudCapture")return Round2HudCapture(loop,note);
            if(group=="6237Round2Hud")return Round2Hud(loop,note);
            if(group=="6237NonmetalV8Bindings")return NonmetalV8Bindings(loop,note);
            if(group.StartsWith("6237NonmetalV8/",StringComparison.Ordinal))return NonmetalV8Preview(loop,group.Substring("6237NonmetalV8/".Length),note);
            if(group=="6237NonmetalV7Bindings")return NonmetalV7Bindings(loop,note);
            if(group.StartsWith("6237NonmetalV7/",StringComparison.Ordinal))return NonmetalV7Preview(loop,group.Substring("6237NonmetalV7/".Length),note);
            if(group=="6237SelectiveFinishC1")return SelectiveFinishC1(loop,note);
            if(group=="6237OrdinaryHurtVoices")return OrdinaryHurtVoices(loop,note);
            if(group=="6237HandedBackpackClose")return HandedBackpackClose(loop,note);
            if(group=="6237TacticalImageRange")return TacticalImage(loop,note,false);
            if(group=="6237TacticalImageAlpha")return TacticalImage(loop,note,true);
            if(group=="6237TacticalMap")return TacticalMap(loop,note);
            if(group=="6237CacheBackpacks")return CacheBackpacks(loop,note);
            if(group=="6237DrinkHandFit")return DrinkHandFit(loop,note);
            if(group=="6237GalleryHandCapture")return GalleryHandFits(loop,note,true);
            if(group=="6237GalleryHandFits")return GalleryHandFits(loop,note);
            if(group=="6237ZoneHum")return ZoneHum(loop,note);
            if(group=="6237ZoneMist")return ZoneMist(loop,note);
            if(group=="6237ClassicPads")return ClassicPads(loop,note);
            if(group=="6237Navigation")return Navigation(loop,note);
            if(group=="6237Handedness")return Handedness(loop,note);
            if(group=="6237BackpackPaddles")return BackpackPaddles(loop,note);
            if(group=="6237BackpackFullRefusal")return BackpackFullRefusal(loop,note);
            if(group=="6237DominantWorldPickups")return DominantWorldPickups(loop,note);
            if(group=="6237ReverseInclineObservation")return ReverseInclineProbe(loop,note);
            if(group=="6237CompactPod")return CompactPod(loop,note);
            if(group=="6237PodReach")return PodReach(loop,note);
            if(group=="6237MovingPointers")return MovingPointers(loop,note);
            if(group=="6237BackpackCapacity")return BackpackCapacity(loop,note);
            if(group=="6237Cloth")return Cloth(loop,note);
            throw new InvalidOperationException("Unknown declared feedback group "+group);
        }
        static IEnumerator Navigation(R23PlayableLoop loop,Action<string> note)
        {
            string map=loop.Map.MapId;
            loop.ReturnToLobby();loop.UI.OpenMaps();Need(loop.UI.ChooseMap(map),"Actual current map card");yield return null;{var w=LobbyFirstThenWarmup(loop,"Initial lobby");while(w.MoveNext())yield return w.Current;}
            loop.UI.OpenMatchRules();loop.UI.SelectMatchPreset("team_revive");Need(loop.UI.RequestMatchStart(),"Actual Start Match");
            float end=Time.realtimeSinceStartup+30;while(loop.ActualMatchRules==null&&loop.Failure==null&&Time.realtimeSinceStartup<end)yield return null;
            Need(loop.ActualMatchRules!=null,"Actual source team-revive rules active");
            // 0.2.1: END MATCH is a zine tear tab on the setlist sheet (V020VrUI.Setlist.cs), held with the laser like HOME.
            loop.UI.OpenMatchRules();yield return null;{var h=HoldTear(loop,"Tear tab END MATCH",()=>loop.ActualMatchRules!=null);while(h.MoveNext())yield return h.Current;}yield return null;
            // 0.2.0 step 8: END MATCH finishes the local match into the results poster (PLAY AGAIN / CHANGE MAP / HOME); its HOME chip is the real way out.
            var poster=loop.GetComponent<Ashfall.Integration.Playable.UI.R26MatchEndCelebration>();
            end=Time.realtimeSinceStartup+3;while((poster==null||!poster.Visible)&&Time.realtimeSinceStartup<end)yield return null;
            Need(!loop.MatchActive&&poster!=null&&poster.Visible&&poster.Actions.Count==3,"END MATCH opens the results poster (active="+loop.MatchActive+" poster="+(poster!=null&&poster.Visible)+" actions="+(poster==null?-1:poster.Actions.Count)+")");
            {var h=HoldTear(loop,"Chip HOME",()=>poster.Visible);while(h.MoveNext())yield return h.Current;}
            end=Time.realtimeSinceStartup+3;while(!loop.Lobby.Visible&&Time.realtimeSinceStartup<end)yield return null;
            Need(!poster.Visible&&loop.ActualMatchRules==null&&loop.UI.LocalMatchLifeState==null&&loop.Lobby.Visible,"Poster HOME clears the match and returns to the menu city (poster="+poster.Visible+" rules="+(loop.ActualMatchRules!=null)+" lobby="+loop.Lobby.Visible+")");
            loop.UI.OpenMaps();Need(loop.UI.ChooseMap(map),"Same map revisit card");yield return null;{float ready=Time.realtimeSinceStartup+60;while(!loop.Ready&&loop.Failure==null&&Time.realtimeSinceStartup<ready)yield return null;}
            Need(loop.ActualMatchRules==null&&loop.Gameplay.Health>0&&loop.UI.LocalMatchLifeState==null,"Same map revisit clears prior match/health modal");
            {var w=LobbyFirstThenWarmup(loop,"Same map revisit");while(w.MoveNext())yield return w.Current;}
            loop.Gameplay.ApplyPlayerDamage(1000);loop.SmokeUiUpdate();Need(loop.UI.Page==R23UiPage.Dead,"Actual local zero-health modal");
            // 0.2.1: the no-match YOU DIED modal is a zine sheet (V021VrUI.Results.cs); HOME is a hazard tear held with the laser.
            {var h=HoldTear(loop,"Tear tab HOME",()=>loop.UI.Page==R23UiPage.Dead);while(h.MoveNext())yield return h.Current;}yield return null;
            Need(loop.UI.Page!=R23UiPage.Dead,"Actual Home callback escapes dead modal");
            loop.UI.OpenMaps();Need(loop.UI.ChooseMap(map),"Map entry after Home escape");yield return null;{var w=LobbyFirstThenWarmup(loop,"After Home escape");while(w.MoveNext())yield return w.Current;}
            for(int i=0;i<2;i++){loop.RestartRound();loop.SmokeUiUpdate();Need(loop.Gameplay.Health>0&&loop.UI.Page!=R23UiPage.Dead&&loop.ActualMatchRules==null,"Local restart remains alive/lobby and not trapped");}
            note("Actual map card, team-revive start, Lobby pointer, same-map revisit, induced legacy death/Home and two restarts passed. Original intermittent human trap not reproduced.");
        }
        static IEnumerator Handedness(R23PlayableLoop loop,Action<string> note)
        {
            loop.Gameplay.HolsterCurrent();
            foreach(int primary in new[]{0,1})
            {
                Need(loop.Gameplay.SetPreferredHandWhenHolstered(primary),"Actual holstered preferred hand "+primary);
                var a=loop.Activities;a.ResetRound();var f=new InputFrame{Tracked=true,Tick=990000};
                a.TickConstruction(f,true,true,false,false,primary);
                f.TriggerLeft=primary==1;f.TriggerRight=primary==0;f.Tick++;a.TickConstruction(f,true,true,false,false,primary);
                Need(!a.BuildActive,"Support trigger does not independently build for hand "+primary);
                f.TriggerLeft=f.TriggerRight=false;f.Tick++;a.TickConstruction(f,true,true,false,false,primary);
                f.TriggerLeft=primary==0;f.TriggerRight=primary==1;f.Tick++;a.TickConstruction(f,true,true,false,false,primary);
                Need(a.BuildActive,"Selected dominant trigger admits gesture for hand "+primary);
                a.ResetRound();note("Actual builder primary="+primary+": support rejected, dominant gesture accepted; no controller transforms changed.");yield return null;
            }
            Need(loop.Gameplay.SetPreferredHandWhenHolstered(loop.UI.Settings.DominantHand),"Restore selected preference");
        }
        static IEnumerator BackpackPaddles(R23PlayableLoop loop,Action<string> note)
        {
            loop.ReturnToLobby();loop.UI.OpenMaps();Need(loop.UI.ChooseMap(RulesNeutralMap.Id),"Actual neutral map card for original checkpoint backpacks");
            float ready=Time.realtimeSinceStartup+45;while(!loop.Ready&&loop.Failure==null&&Time.realtimeSinceStartup<ready)yield return null;
            Need(loop.Ready&&loop.Map.MapId==RulesNeutralMap.Id,"Actual neutral map checkpoint loaded: "+loop.Failure);
            {var w=LobbyFirstThenWarmup(loop,"Neutral map backpacks");while(w.MoveNext())yield return w.Current;}
            loop.RestartRound();loop.Supplies.SetWorldVisible(true);loop.UI.SetCreativeCatalog(true);loop.UI.OpenLoadout();
            // Last catalog page contains all three utility cards, including backpack.
            for(int i=0;i<30;i++)loop.UI.ScrollBackpack(-1,.1f,true);
            loop.UI.RefreshTextLayout();
            object bagButton=Button(loop.UI,null,"catalog/item/backpack");var surface=(Transform)Read(bagButton,"Surface");
            bool icon=false;foreach(var renderer in surface.GetComponentsInChildren<MeshRenderer>(true))if(renderer.name.Contains("backpack_r23_backpack"))icon=true;
            Need(icon,"Genuine source backpack icon rendered on actual card");
            var footer=(TextMesh)Read(loop.UI,"loadoutStatusText");float top=Single.NegativeInfinity;
            foreach(var b in (IEnumerable)Read(loop.UI,"buttons"))
            {
                string id=(string)Read(b,"OwnedId");if(id==null||!id.StartsWith("catalog/",StringComparison.Ordinal))continue;
                var s=(Transform)Read(b,"Surface");var size=(Vector2)Read(b,"Size");
                float lower=s.localPosition.y-size.y*.5f;if(top==Single.NegativeInfinity||lower<top)top=lower;
            }
            Need(footer.transform.localPosition.y+.018f<top,"Actual creative footer clears bottom card bounds");
            {float settle=Time.realtimeSinceStartup+1;while(Time.realtimeSinceStartup<settle)yield return null;} // pickup culling sweeps 24 items per frame from the current viewer
            var rows=(IDictionary)Read(loop.Supplies,"boxes");var views=new List<GameObject>();
            for(int i=9;i<=11;i++){string id="r24-checkpoint/backpack/"+i;Need(rows.Contains(id),"Actual checkpoint bag "+id);views.Add((GameObject)Read(rows[id],"View"));}
            for(int i=0;i<views.Count;i++){object box=rows["r24-checkpoint/backpack/"+(9+i)];Need(views[i]!=null&&views[i].activeInHierarchy&&views[i].GetComponentsInChildren<MeshRenderer>().Length>0,"Actual uncollected checkpoint model "+i+" (view="+(views[i]!=null)+" self="+(views[i]!=null&&views[i].activeSelf)+" hier="+(views[i]!=null&&views[i].activeInHierarchy)+" boxVisible="+Read(box,"Visible")+" culled="+Read(box,"Culled")+" at="+((Vector3)Read(box,"Position")).ToString("F1")+" head="+loop.Rig.Head.transform.position.ToString("F1")+" viewer="+Ashfall.Integration.Playable.World.Loot.R26PickupCulling.Viewer.ToString("F1")+"/"+Ashfall.Integration.Playable.World.Loot.R26PickupCulling.HasViewer+")");}
            loop.UI.SetPlaying();
            // Stand the player on open floor beside the first bag with a clear head-to-bag line (the warm-up spawn is ~4 m away), then grip it.
            object first=rows["r24-checkpoint/backpack/9"];Vector3 bag=(Vector3)Read(first,"Position");bool placed=false;
            for(int k=0;k<8&&!placed;k++)
            {
                RaycastHit floor;Vector3 probe=bag+Quaternion.Euler(0,45*k,0)*Vector3.forward*.7f+Vector3.up*1.5f;
                if(!Physics.Raycast(probe,Vector3.down,out floor,4f,(1<<0)|(1<<8)|(1<<19),QueryTriggerInteraction.Ignore)||Mathf.Abs(floor.point.y-bag.y)>1.6f)continue;
                loop.Rig.SetSpawn(floor.point,bag);yield return null;Physics.SyncTransforms();
                placed=(bool)Call(loop.Supplies,"Clear",loop.Rig.Head.transform.position,bag);
            }
            Need(placed,"Clear standing spot beside checkpoint bag at "+bag.ToString("F1"));
            loop.Supplies.UpdateInputAvailability(new Ashfall.Integration.Playable.Consumables.R24SupplyInputFrame{Enabled=true,LeftEligible=true,RightEligible=true});
            loop.Rig.Right.position=bag;Physics.SyncTransforms();
            string gripId;Vector3 gripAt;float gripDistance;bool gripped=loop.Supplies.TryReadObjectiveGrip(2,out gripId,out gripAt,out gripDistance);
            Need(gripped&&gripId=="r24-checkpoint/backpack/9","Actual grip selects the first checkpoint bag (got "+gripId+" eligible="+Call(loop.Supplies,"Eligible",2)+" headClear="+Call(loop.Supplies,"Clear",loop.Rig.Head.transform.position,bag)+" boxVisible="+Read(first,"Visible")+" head="+loop.Rig.Head.transform.position.ToString("F2")+" bag="+bag.ToString("F2")+")");
            // Default host rules start every player at full capacity (3 slots + start_backpacks 3 = 6), where a bag is refused by design
            // (GrantWorldSupply; 6237BackpackFullRefusal). Use a 5-slot start so the grab can grant a slot.
            int before=loop.InventoryCapacity;if(before>=6){typeof(R23PlayableLoop).GetField("inventoryCapacity",Fields).SetValue(loop,5);Call(loop,"RefreshSlotBudget");before=5;}
            int took=loop.Supplies.TryCollect(gripId,2);
            Need(took==1&&loop.InventoryCapacity==before+1,"Actual first checkpoint bag collected (took="+took+" capacity "+before+"->"+loop.InventoryCapacity+" roundStarted="+Read(loop,"roundStarted")+" health="+loop.Gameplay.Health+")");
            Need(!views[0].activeSelf&&views[1].activeInHierarchy&&views[2].activeInHierarchy,"One collection hides only its actual model");
            note("Checkpoint bag actual views: first hidden; other two retain separate active renderers; capacity="+loop.InventoryCapacity+". This does not reproduce the human all-models disappearance.");
            loop.RestartRound();loop.UI.SetCreativeCatalog(true);loop.UI.OpenLoadout();for(int i=0;i<30;i++)loop.UI.ScrollBackpack(-1,.1f,true);
            Pointer(loop.UI,Button(loop.UI,null,"catalog/utility/revive"),true);Call(loop,"ApplyLoadoutRequests");
            note("Paddle Root callback: "+loop.LastCreativeResult+" active="+loop.Paddles.State.Active+" tracked="+loop.Rig.Tracking+" focused="+loop.Rig.SessionFocused);
            Need(loop.Paddles.State.Active,"Actual creative revive cross equips reusable paddle owner");
            loop.StowPaddles();loop.UI.SetCreativeCatalog(false);loop.UI.OpenLoadout();Pointer(loop.UI,Button(loop.UI,null,"utility/revive"),true);
            Need(loop.Paddles.State.Active,"Actual standard backpack revive button equips reusable paddle owner");
            loop.StowPaddles();loop.UI.SetCreativeCatalog(true);loop.UI.SetPlaying();yield return null;
        }
        static IEnumerator Cloth(R23PlayableLoop loop,Action<string> note)
        {
            var originals=new Dictionary<MeshRenderer,Material>();var controls=new List<Material>();var layers=new Dictionary<GameObject,int>();Camera camera=null;
            string output=Path.ChangeExtension(R23PlayableBuild.Argument("-ashfallVRSmoke"),null)+"-images";Directory.CreateDirectory(output);
            loop.ReturnToLobby();float rotation=loop.Preview.RotationMultiplier;loop.Preview.RotationMultiplier=0;
            try
            {
                var shader=Resources.Load<Shader>("R23AppearanceDoubleSided");var before=AssetDatabase.LoadAssetAtPath<Shader>("Assets/Ashfall/Editor/Playable/ArtControls/R23Appearance6237Before.shader");Need(shader!=null&&before!=null,"Current and exact6237 shader control");
                string[][] sets={new[]{"_EMISSION","_METALLICSPECGLOSSMAP","_NORMALMAP","_OCCLUSIONMAP","_SPECULAR_SETUP"},new[]{"_METALLICSPECGLOSSMAP","_NORMALMAP","_SPECULAR_SETUP"},new[]{"_SPECULAR_SETUP"}};
                var variants=new ShaderVariantCollection();try{foreach(var set in sets)variants.Add(new ShaderVariantCollection.ShaderVariant(shader,PassType.ScriptableRenderPipeline,set));variants.WarmUp();}finally{UnityEngine.Object.Destroy(variants);}
                camera=new GameObject("Owned6237 cloth comparison camera").AddComponent<Camera>();camera.enabled=false;camera.fieldOfView=40;camera.cullingMask=1<<30;camera.nearClipPlane=.03f;camera.farClipPlane=20;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=new Color(.035f,.045f,.055f,1);camera.allowHDR=false;
                // 0.2.1: the legacy Ashfall outfits (claude/astra/obsidian/pj_golden) left at the 0.1.0 fork (R23OriginalOutfits);
                // use one SPEED punk kit, the rigid OXBLOOD ACE kit and two original outfits. Affected counts are recorded, not legacy-named.
                var affectedByStyle=new List<string>();
                foreach(string style in new[]{"volt_mohawk","oxblood_ace","cinder_scout","paper_crane"})
                {
                    Need(loop.Preview.Show(style),"Actual preview style "+style);float end=Time.realtimeSinceStartup+40;while((loop.Preview.Loading||loop.Preview.SelectedStyleId!=style)&&loop.Preview.Failure==null&&Time.realtimeSinceStartup<end)yield return null;
                    Need(loop.Preview.Ready&&!loop.Preview.Loading&&loop.Preview.SelectedStyleId==style,"Actual committed style "+style+": "+loop.Preview.Failure);yield return null;
                    var appearance=(R23PlayerAppearance)Read(loop.Preview,"appearance");var avatar=(Transform)Read(loop.Preview,"avatar");
                    foreach(var root in new[]{avatar,appearance.CurrentVisualRoot})foreach(var t in root.GetComponentsInChildren<Transform>(true)){if(!layers.ContainsKey(t.gameObject))layers[t.gameObject]=t.gameObject.layer;t.gameObject.layer=30;}
                    int affected=0;foreach(var r in appearance.CurrentVisualRoot.GetComponentsInChildren<MeshRenderer>(true))
                    {
                        var m=r.sharedMaterial;originals[r]=m;var control=new Material(m);controls.Add(control);
                        if(m.shader==shader&&m.IsKeywordEnabled("_SPECULAR_SETUP")){control.shader=before;control.DisableKeyword("_SPECULAR_SETUP");affected++;}
                    }
                    affectedByStyle.Add(style+"="+affected);
                    var center=avatar.position+Vector3.up*.92f;var eye=avatar.position+avatar.forward*2.8f+avatar.right*.85f+Vector3.up*1.15f;camera.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(center-eye,Vector3.up));
                    for(int mode=0;mode<2;mode++)
                    {
                        int index=0;foreach(var pair in originals){pair.Key.sharedMaterial=mode==0?controls[index]:pair.Value;index++;}
                        string path=Path.Combine(output,style+(mode==0?"-6237-control.png":"-selective-cloth.png"));Capture(camera,path);
                        foreach(var pair in originals)foreach(var message in ShaderUtil.GetShaderMessages(pair.Key.sharedMaterial.shader))Need(message.severity.ToString()!="Error",message.message);
                        note("UNMATCHED Unity-only "+style+" "+(mode==0?"6237 control":"selective cloth")+" image="+path+" eye="+eye.ToString("F6")+" target="+center.ToString("F6")+" FOV40; identical camera/geometry/lighting.");
                    }
                    Restore(originals,controls,layers);
                }
                note("Three requested DX11 shader variants warmed; actual four current outfit images rendered; specular-setup cloth materials per style: "+string.Join(", ",affectedByStyle)+". Android stripping/HMD gloss remain unverified.");
            }
            finally{Restore(originals,controls,layers);if(camera!=null)UnityEngine.Object.Destroy(camera.gameObject);loop.Preview.RotationMultiplier=rotation;}
        }
        static void Restore(Dictionary<MeshRenderer,Material> originals,List<Material> controls,Dictionary<GameObject,int> layers)
        {foreach(var p in originals)if(p.Key!=null)p.Key.sharedMaterial=p.Value;originals.Clear();foreach(var m in controls)if(m!=null)UnityEngine.Object.Destroy(m);controls.Clear();foreach(var p in layers)if(p.Key!=null)p.Key.layer=p.Value;layers.Clear();}
        static void Capture(Camera camera,string path)
        {Need(!File.Exists(path),"Fresh image path");var target=RenderTexture.GetTemporary(640,800,24,RenderTextureFormat.ARGB32);var old=camera.targetTexture;var active=RenderTexture.active;Texture2D pixels=null;try{camera.targetTexture=target;camera.Render();RenderTexture.active=target;pixels=new Texture2D(640,800,TextureFormat.RGB24,false);pixels.ReadPixels(new Rect(0,0,640,800),0,0);pixels.Apply();File.WriteAllBytes(path,pixels.EncodeToPNG());}finally{camera.targetTexture=old;RenderTexture.active=active;if(pixels!=null)UnityEngine.Object.Destroy(pixels);RenderTexture.ReleaseTemporary(target);}}
    }
}
#endif
