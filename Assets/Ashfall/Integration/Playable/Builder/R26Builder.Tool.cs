#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.UI;

namespace Ashfall.Integration.Playable.Builder
{
    // r24 BUILDER controls. The dominant hand points; what its trigger does depends on which buttons are held, the
    // way Population: One's builder works (left trigger = rotate, left grip = scale, right grip = copy, right
    // trigger = select, A = inventory, Y = builder menu, Y + stick = undo/redo, stick clicks = snap and fly).
    //
    //   tool trigger on a piece            hold and drag: MOVE (tool stick pushes it away or pulls it in)
    //   off trigger held + tool trigger    ROTATE with the wrist (tool stick flicks turn it one snap step)
    //   off grip held + tool trigger       SCALE: drag an edge (1 axis) or corner (2 axes) parallel to the grabbed face;
    //                                      grabbing dead-centre of the face pushes/pulls that face along its normal
    //   off trigger + off grip + trigger   RESIZE: scale everything grabbed evenly
    //   tool grip on a piece               COPY it and carry the copy; release to drop
    //   tool secondary (B) on a piece      DELETE (B during a drag cancels the drag)
    //   off primary (X) held + trigger     add or remove pieces from the selection; tap X alone to clear it
    //   tool primary (A)                   shapes (inventory)
    //   off secondary (Y)                  builder tools menu; hold Y and flick the tool stick left/right: undo/redo
    //   left controller menu button        builder pause / exit menu (save, play, exit to hub or main menu)
    //   off stick click / tool stick click snap on-off / fly-walk
    // Buttons are named for a right-handed player; a left-handed player gets the mirror image.
    public sealed partial class R26Builder
    {
        const float Reach = 60f, ScaleCornerThreshold = .52f, ScaleCenterThreshold = .30f;
        static readonly Color MoveColor = new Color(.22f, .78f, .72f), RotateColor = new Color(1f, .69f, .36f), ScaleColor = new Color(.24f, .61f, 1f), ResizeColor = new Color(.62f, .45f, .95f),
            CopyColor = new Color(.36f, .83f, .55f), DeleteColor = new Color(.9f, .28f, .3f), SelectionColor = new Color(1f, .85f, .3f), IdleColor = new Color(.93f, .91f, .87f);

        R26BuilderTool tool; R26BuilderAction action;
        int placeStock, brushStockMaterial, placeShape, brushColor, brushFinish; bool brushGhost; Vector3 placeSize = Vector3.one; Quaternion placeRotation = Quaternion.identity;
        readonly R26BuilderPiece placeTemplate = new R26BuilderPiece();
        List<R26BuilderPiece> stamp; Vector3 stampCentre, stampSize; float stampScale = 1; int stampIndex = -1;
        readonly List<int> selection = new List<int>(), dragIds = new List<int>(), scratchIds = new List<int>();
        readonly List<R26BuilderPiece> dragStart = new List<R26BuilderPiece>();
        readonly Dictionary<int, int> groupRemap = new Dictionary<int, int>();
        int hoverId, grabbedIndex, scaleAxis, scaleAxis2; float grabDistance, resizeDistance0, scaleSize0, scaleSize20, scaleTravel, scaleTravel2, resizeFactor = 1f;
        R26BuilderScaleTarget scaleTarget;
        Vector3 grabOffset, dragPivot, scaleFaceDir, scaleAxisLocal, scaleAxis2Local, scaleFacePoint; Quaternion grabToolRotation, dragExtra = Quaternion.identity;
        bool dragByGrip, dragOuterStep, dragIsCopy, dragEngaged, copyTookSelection, selectUsed, menuKeyUsed, flickArmed = true;
        Vector3 toolOrigin, toolDirection, grabWanted0, scaleOrigin0; readonly List<int> selectionBeforeCopy = new List<int>();
        readonly string[] legendKeys = new string[10], legendValues = new string[10]; int legendSignature = -1;

        public R26BuilderTool Tool { get { return tool; } }
        public R26BuilderAction Action { get { return action; } }
        public int PlaceStock { get { return placeStock; } }
        public int BrushStockMaterial { get { return brushStockMaterial; } }
        public int PlaceShape { get { return placeShape; } }
        public int BrushColor { get { return brushColor; } }
        public int BrushFinish { get { return brushFinish; } }
        public bool BrushGhost { get { return brushGhost; } }
        public Vector3 PlaceSize { get { return placeSize; } }
        public int SelectionCount { get { return selection.Count; } }
        public int HoverId { get { return hoverId; } }
        public int PlaceStamp { get { return tool == R26BuilderTool.Place && stamp != null ? stampIndex : -1; } }
        public IList<int> Selection { get { return selection; } }

        void ResetTool()
        {
            tool = R26BuilderTool.Hand; action = R26BuilderAction.None; selection.Clear(); dragIds.Clear(); dragStart.Clear(); hoverId = 0; legendSignature = -1;
            placeStock = 0; placeSize = R26BuilderMeshes.DefaultSize((R26BuilderShape)placeShape); placeRotation = Quaternion.identity;
        }

        // ---- menu and demo entry points ----
        public void ChooseShape(int shape)
        {
            placeShape = Mathf.Clamp(shape, 0, R26BuilderRules.ShapeCount - 1); placeStock = 0; placeSize = R26BuilderMeshes.DefaultSize((R26BuilderShape)placeShape); placeRotation = Quaternion.identity;
            stamp = null; stampIndex = -1; tool = R26BuilderTool.Place; CloseMenu();
        }
        public void ChooseStock(int id)
        {
            var entry = R242Stock.Piece(id); if (entry == null) return;
            placeStock = id; placeShape = 0; stamp = null; stampIndex = -1; placeSize = entry.Size; placeRotation = Quaternion.identity;
            brushColor = R26BuilderRules.PaletteCount - 1; brushFinish = 0; brushStockMaterial = 0;
            tool = R26BuilderTool.Place; CloseMenu();
        }
        public void SetStockMaterial(int id)
        {
            if (R242Stock.Surface(id) == null) return;
            brushStockMaterial = id; brushColor = R26BuilderRules.PaletteCount - 1; brushFinish = 0;
            if (selection.Count > 0) Paint(selection);
            SetTool(R26BuilderTool.Paint); CloseMenu();
        }
        // A stamp is placed like one big piece (its bounding box is the preview) and lands as a group.
        public void ChooseStamp(int index)
        {
            if (index < 0 || index >= R26BuilderStamps.Count) return;
            var pieces = R26BuilderStamps.Build(index, brushColor, brushFinish); if (pieces == null) return;
            pieces.RemoveAll(delegate (R26BuilderPiece p) { return !R26BuilderRules.Sanitize(p); }); if (pieces.Count == 0) return;
            Vector3 min = Vector3.one * float.MaxValue, max = Vector3.one * float.MinValue;
            foreach (var p in pieces) { Vector3 half = p.WorldHalfExtents(), centre = p.Position; min = Vector3.Min(min, centre - half); max = Vector3.Max(max, centre + half); }
            placeStock = 0; stamp = pieces; stampIndex = index; stampCentre = (min + max) * .5f; stampSize = max - min; stampScale = 1; placeRotation = Quaternion.identity;
            tool = R26BuilderTool.Place; CloseMenu();
        }
        bool AddStamp(R26BuilderPiece box)
        {
            if (scene.Count + stamp.Count > R26BuilderRules.MaxPieces) { Status = "PIECE LIMIT REACHED (" + R26BuilderRules.MaxPieces + ")"; return false; }
            scene.BeginStep("STAMP"); int group = scene.NewGroup(); Quaternion turn = box.Rotation; Vector3 centre = box.Position;
            foreach (var source in stamp)
            {
                var p = source.Clone(); p.group = group; p.ghost = brushGhost; p.Size = source.Size * stampScale;
                p.Position = centre + turn * ((source.Position - stampCentre) * stampScale); p.Rotation = turn * source.Rotation; scene.Add(p);
            }
            scene.EndStep(); return true;
        }
        public void SetTool(R26BuilderTool value) { CancelDrag(); tool = value; if (tool != R26BuilderTool.Place && world != null) world.HideGhost(); }
        public void SetPlaceSize(Vector3 size) { placeSize = new Vector3(Mathf.Clamp(size.x, R26BuilderRules.MinSize, R26BuilderRules.MaxSize), Mathf.Clamp(size.y, R26BuilderRules.MinSize, R26BuilderRules.MaxSize), Mathf.Clamp(size.z, R26BuilderRules.MinSize, R26BuilderRules.MaxSize)); }
        public void SetBrush(int color, int finish)
        {
            brushStockMaterial = 0; brushColor = Mathf.Clamp(color, 0, R26BuilderRules.PaletteCount - 1); brushFinish = Mathf.Clamp(finish, 0, R26BuilderRules.FinishCount - 1);
            if (selection.Count > 0) Paint(selection);
        }
        public void SetBrushGhost(bool ghost)
        {
            brushGhost = ghost; if (selection.Count == 0) return;
            scene.BeginStep(ghost ? "NO COLLISION" : "SOLID");
            foreach (int id in selection) { var p = scene.Find(id); if (p == null) continue; scene.Edit(id); p.ghost = ghost; scene.Commit(p); }
            scene.EndStep();
        }
        public bool Undo() { CancelDrag(); bool done = scene.Undo(); if (done) { Status = "UNDO " + scene.RedoLabel; PruneSelection(); } return done; }
        public bool Redo() { CancelDrag(); bool done = scene.Redo(); if (done) { Status = "REDO " + scene.UndoLabel; PruneSelection(); } return done; }
        public void ClearSelection() { selection.Clear(); }
        public void SelectAll() { selection.Clear(); foreach (var p in scene.Pieces) selection.Add(p.id); }
        public void DeleteSelection() { if (selection.Count == 0) return; scratchIds.Clear(); scratchIds.AddRange(selection); Delete(scratchIds); }
        public void GroupSelection()
        {
            if (selection.Count < 2) return; int group = scene.NewGroup(); scene.BeginStep("GROUP");
            foreach (int id in selection) { var p = scene.Find(id); if (p == null) continue; scene.Edit(id); p.group = group; scene.Commit(p); }
            scene.EndStep(); Status = "GROUPED " + selection.Count;
        }
        public void UngroupSelection()
        {
            if (selection.Count == 0) return; scene.BeginStep("UNGROUP");
            foreach (int id in selection) { var p = scene.Find(id); if (p == null) continue; scene.Edit(id); p.group = 0; scene.Commit(p); }
            scene.EndStep(); Status = "UNGROUPED";
        }
        // Menu copy: the copies land one grid step (or half a metre) to the side and become the selection.
        public void DuplicateSelection()
        {
            if (selection.Count == 0) return; if (scene.Count + selection.Count > R26BuilderRules.MaxPieces) { Status = "PIECE LIMIT REACHED"; return; }
            scratchIds.Clear(); scratchIds.AddRange(selection); Vector3 offset = new Vector3(GridStep > 0 ? Mathf.Max(GridStep, .5f) : .5f, 0, 0);
            scene.BeginStep("COPY"); var copies = Copy(scratchIds, 0, out _);
            foreach (int id in copies) { var p = scene.Find(id); scene.Edit(id); p.Position += offset; scene.Commit(p); }
            scene.EndStep(); selection.Clear(); selection.AddRange(copies);
        }
        public void ClearAll() { CancelDrag(); selection.Clear(); scene.Clear(); Status = "CLEARED"; }
        // Adds a piece directly (demo and tests); respects the piece budget.
        public R26BuilderPiece AddPiece(R26BuilderPiece template) { scene.BeginStep("PLACE"); var added = scene.Add(template); scene.EndStep(); return added; }

        void PruneSelection() { for (int i = selection.Count - 1; i >= 0; i--) if (scene.Find(selection[i]) == null) selection.RemoveAt(i); if (hoverId != 0 && scene.Find(hoverId) == null) hoverId = 0; }
        // What an action on this piece applies to: the whole selection if it is part of it, else its group, else itself.
        void Targets(int id, List<int> into) { if (selection.Contains(id)) { into.Clear(); into.AddRange(selection); } else GroupOf(id, into); }
        void GroupOf(int id, List<int> into)
        {
            into.Clear(); var piece = scene.Find(id); if (piece == null) return;
            if (piece.group == 0) { into.Add(id); return; }
            foreach (var p in scene.Pieces) if (p.group == piece.group) into.Add(p.id);
        }
        // Adds or removes just the pointed piece (with its group), never the rest of the selection.
        void ToggleSelection(int id)
        {
            GroupOf(id, scratchIds); bool remove = selection.Contains(id);
            foreach (int member in scratchIds) { if (remove) selection.Remove(member); else if (!selection.Contains(member)) selection.Add(member); }
        }
        void Delete(List<int> ids)
        {
            if (ids.Count == 0) return; scene.BeginStep("DELETE"); foreach (int id in ids) scene.Remove(id); scene.EndStep();
            PruneSelection(); Status = ids.Count == 1 ? "DELETED" : "DELETED " + ids.Count; Click();
        }
        void Paint(IList<int> ids)
        {
            scene.BeginStep("PAINT");
            foreach (int id in ids) { var p = scene.Find(id); if (p == null) continue; scene.Edit(id); p.stockMaterial = brushStockMaterial; p.color = brushColor; p.finish = brushFinish; scene.Commit(p); }
            scene.EndStep();
        }
        // Copies pieces (grouped pieces get a fresh group). Returns the new ids; grabbedCopy is the copy of `grabbed`.
        List<int> Copy(List<int> ids, int grabbed, out int grabbedCopy)
        {
            var copies = new List<int>(); groupRemap.Clear(); grabbedCopy = 0;
            foreach (int id in ids)
            {
                var source = scene.Find(id); if (source == null) continue; var clone = source.Clone();
                if (clone.group != 0) { int group; if (!groupRemap.TryGetValue(clone.group, out group)) { group = scene.NewGroup(); groupRemap[clone.group] = group; } clone.group = group; }
                var added = scene.Add(clone); if (added == null) break; copies.Add(added.id); if (id == grabbed) grabbedCopy = added.id;
            }
            return copies;
        }
        void Click() { if (ui != null && ui.MenuAudio != null && InputOverride == null) ui.MenuAudio.Play(R23MenuCue.Click); }
        void Pulse(float amplitude, float seconds)
        {
            if (InputOverride != null) return;
            var device = UnityEngine.XR.InputDevices.GetDeviceAtXRNode(ToolHandIndex == 0 ? UnityEngine.XR.XRNode.LeftHand : UnityEngine.XR.XRNode.RightHand);
            if (device.isValid) device.SendHapticImpulse(0, amplitude, seconds);
        }

        static Vector3 UnitAxis(int index, float sign) { return index == 0 ? new Vector3(sign, 0, 0) : index == 1 ? new Vector3(0, sign, 0) : new Vector3(0, 0, sign); }
        // Maps a hit on a piece face to Corner (2 axes parallel to face), Edge (1 axis parallel to face), or Face
        // (tight dead-centre bullseye keeping normal push/pull for thickening slabs or pulling straight toward you).
        static R26BuilderScaleTarget ClassifyScaleTarget(R26BuilderPiece piece, Vector3 hitPoint, Vector3 hitNormal)
        {
            Quaternion inv = Quaternion.Inverse(piece.Rotation);
            Vector3 localN = inv * hitNormal;
            int faceAxis = Mathf.Abs(localN.x) >= Mathf.Abs(localN.y) && Mathf.Abs(localN.x) >= Mathf.Abs(localN.z) ? 0 : Mathf.Abs(localN.y) >= Mathf.Abs(localN.z) ? 1 : 2;
            float faceSign = localN[faceAxis] < 0 ? -1f : 1f;
            int uAxis = (faceAxis + 1) % 3, vAxis = (faceAxis + 2) % 3;
            Vector3 localHit = inv * (hitPoint - piece.Position);
            Vector3 half = piece.Size * .5f;
            float nu = Mathf.Clamp(localHit[uAxis] / Mathf.Max(half[uAxis], .001f), -1f, 1f);
            float nv = Mathf.Clamp(localHit[vAxis] / Mathf.Max(half[vAxis], .001f), -1f, 1f);
            float au = Mathf.Abs(nu), av = Mathf.Abs(nv);
            var target = new R26BuilderScaleTarget { FaceAxis = faceAxis, FaceSign = faceSign, HitOffsetLocal = localHit };
            if (au >= ScaleCornerThreshold && av >= ScaleCornerThreshold)
            {
                target.Mode = R26BuilderScaleMode.Corner;
                target.Axis1 = uAxis; target.Sign1 = nu < 0 ? -1f : 1f;
                target.Axis2 = vAxis; target.Sign2 = nv < 0 ? -1f : 1f;
            }
            else if (au < ScaleCenterThreshold && av < ScaleCenterThreshold)
            {
                target.Mode = R26BuilderScaleMode.Face;
                target.Axis1 = faceAxis; target.Sign1 = faceSign;
                target.Axis2 = -1; target.Sign2 = 0f;
            }
            else if (au >= av)
            {
                target.Mode = R26BuilderScaleMode.Edge;
                target.Axis1 = uAxis; target.Sign1 = nu < 0 ? -1f : 1f;
                target.Axis2 = vAxis; target.Sign2 = 0f;
            }
            else
            {
                target.Mode = R26BuilderScaleMode.Edge;
                target.Axis1 = vAxis; target.Sign1 = nv < 0 ? -1f : 1f;
                target.Axis2 = uAxis; target.Sign2 = 0f;
            }
            return target;
        }
        static Vector3 ScaleHandleLocal(R26BuilderPiece piece, R26BuilderScaleTarget target)
        {
            Vector3 half = piece.Size * .5f;
            Vector3 faceOffset = piece.Rotation * UnitAxis(target.FaceAxis, target.FaceSign) * half[target.FaceAxis];
            if (target.Mode == R26BuilderScaleMode.Face) return piece.Position + faceOffset;
            Vector3 axis1Offset = piece.Rotation * UnitAxis(target.Axis1, target.Sign1) * half[target.Axis1];
            if (target.Mode == R26BuilderScaleMode.Corner)
                return piece.Position + faceOffset + axis1Offset + piece.Rotation * UnitAxis(target.Axis2, target.Sign2) * half[target.Axis2];
            float halfAlong = half[target.Axis2];
            float margin = Mathf.Min(halfAlong * .2f, .35f);
            float along = halfAlong <= 1.75f ? 0f : Mathf.Clamp(target.HitOffsetLocal[target.Axis2], -(halfAlong - margin), halfAlong - margin);
            return piece.Position + faceOffset + axis1Offset + piece.Rotation * UnitAxis(target.Axis2, 1f) * along;
        }
        static string ScaleTitle(R26BuilderScaleMode mode)
        {
            return mode == R26BuilderScaleMode.Corner ? "SCALE CORNER" : mode == R26BuilderScaleMode.Edge ? "SCALE EDGE" : "SCALE FACE";
        }
        void TargetsBounds(IList<int> ids, out Vector3 center, out Quaternion rotation, out Vector3 halfExtents)
        {
            if (ids.Count == 1)
            {
                var single = scene.Find(ids[0]);
                if (single != null) { center = single.Position; rotation = single.Rotation; halfExtents = single.Size * .5f; return; }
            }
            Vector3 min = Vector3.one * float.MaxValue, max = Vector3.one * float.MinValue; bool any = false;
            for (int i = 0; i < ids.Count; i++)
            {
                var p = scene.Find(ids[i]); if (p == null) continue;
                Vector3 h = p.WorldHalfExtents();
                min = Vector3.Min(min, p.Position - h); max = Vector3.Max(max, p.Position + h); any = true;
            }
            if (!any) { center = Vector3.zero; rotation = Quaternion.identity; halfExtents = Vector3.one * .5f; return; }
            center = (min + max) * .5f; rotation = Quaternion.identity; halfExtents = Vector3.Max((max - min) * .5f, Vector3.one * .05f);
        }
        // ---- drags ----
        static string ActionName(R26BuilderAction kind) { return kind == R26BuilderAction.Move ? "MOVE" : kind == R26BuilderAction.Rotate ? "ROTATE" : kind == R26BuilderAction.Scale ? "SCALE" : kind == R26BuilderAction.Resize ? "RESIZE" : ""; }
        static Color ActionColor(R26BuilderAction kind) { return kind == R26BuilderAction.Rotate ? RotateColor : kind == R26BuilderAction.Scale ? ScaleColor : kind == R26BuilderAction.Resize ? ResizeColor : MoveColor; }
        void BeginDrag(int id, R26BuilderAction kind, bool byGrip, Quaternion toolRotation, Vector3 hitPoint, Vector3 hitNormal, float distance)
        {
            Targets(id, dragIds); var grabbed = scene.Find(id); if (grabbed == null || dragIds.Count == 0) { dragIds.Clear(); return; }
            if (kind == R26BuilderAction.Scale && dragIds.Count > 1) kind = R26BuilderAction.Resize;
            action = kind; dragByGrip = byGrip; grabDistance = Mathf.Clamp(distance, .3f, 80f); grabOffset = grabbed.Position - hitPoint; grabToolRotation = toolRotation; dragExtra = Quaternion.identity; flickArmed = false;
            dragEngaged = false; grabWanted0 = toolOrigin + toolDirection * grabDistance + grabOffset; scaleOrigin0 = toolOrigin;
            scene.BeginStep(dragIsCopy ? "COPY" : ActionName(kind)); dragStart.Clear(); dragPivot = Vector3.zero; grabbedIndex = 0;
            for (int i = 0; i < dragIds.Count; i++) { var p = scene.Find(dragIds[i]); scene.Edit(p.id); dragStart.Add(p.Clone()); dragPivot += p.Position; if (p.id == id) grabbedIndex = i; }
            dragPivot = dragIds.Count == 1 ? grabbed.Position : dragPivot / dragIds.Count;
            world.SetLive(dragIds, true);
            if (kind == R26BuilderAction.Scale)
            {
                // Classify the hit on the grabbed face into Edge (1 axis in plane), Corner (2 axes in plane), or Face centre.
                scaleTarget = ClassifyScaleTarget(grabbed, hitPoint, hitNormal);
                scaleFaceDir = grabbed.Rotation * UnitAxis(scaleTarget.FaceAxis, scaleTarget.FaceSign);
                scaleAxis = scaleTarget.Axis1;
                scaleAxisLocal = grabbed.Rotation * UnitAxis(scaleTarget.Axis1, scaleTarget.Sign1);
                scaleSize0 = grabbed.Size[scaleAxis]; scaleTravel = 0f;
                if (scaleTarget.Mode == R26BuilderScaleMode.Corner)
                {
                    scaleAxis2 = scaleTarget.Axis2;
                    scaleAxis2Local = grabbed.Rotation * UnitAxis(scaleTarget.Axis2, scaleTarget.Sign2);
                    scaleSize20 = grabbed.Size[scaleAxis2]; scaleTravel2 = 0f;
                }
                else { scaleAxis2 = -1; scaleAxis2Local = Vector3.zero; scaleSize20 = 0f; scaleTravel2 = 0f; }
                scaleFacePoint = hitPoint;
            }
            if (kind == R26BuilderAction.Resize) { resizeDistance0 = Mathf.Max(.05f, Vector3.Distance(dragPivot, hitPoint)); resizeFactor = 1f; }
            Pulse(.25f, .03f);
        }
        void EndDrag()
        {
            if (action == R26BuilderAction.None) return;
            bool moved = false; for (int i = 0; i < dragIds.Count && !moved; i++) { var p = scene.Find(dragIds[i]); moved = p != null && !p.SameAs(dragStart[i]); }
            if (dragIsCopy && (!dragEngaged || !moved)) { CancelDrag(); Status = "COPY CANCELLED (NOT MOVED)"; return; }   // a copy left inside its original is invisible clutter
            world.SetLive(dragIds, false); scene.EndStep(); if (dragOuterStep) scene.EndStep();
            action = R26BuilderAction.None; dragOuterStep = dragIsCopy = copyTookSelection = false; dragIds.Clear(); dragStart.Clear(); world.HideGrid(); world.HideScaleGizmo(); Pulse(.2f, .02f);
        }
        void CancelDrag()
        {
            if (tool == R26BuilderTool.Brush && R26PaintStudio.Instance != null) R26PaintStudio.Instance.End();
            if (action == R26BuilderAction.None) return;
            world.SetLive(dragIds, false); scene.CancelStep();
            if (copyTookSelection) { selection.Clear(); selection.AddRange(selectionBeforeCopy); }   // the originals stay selected when a copy is abandoned
            action = R26BuilderAction.None; dragOuterStep = dragIsCopy = copyTookSelection = false; dragIds.Clear(); dragStart.Clear(); PruneSelection(); world.HideGrid(); world.HideScaleGizmo();
        }
        // One stick flick turns by the chosen angle snap, or 15 degrees when snapping is off.
        float TurnStep { get { return AngleStep > 0 ? AngleStep : 15f; } }
        // +1 / -1 once per push of the stick past 70 %, re-armed below 30 %.
        int Flick(float value)
        {
            if (Mathf.Abs(value) < .3f) { flickArmed = true; return 0; }
            if (!flickArmed || Mathf.Abs(value) < .7f) return 0;
            flickArmed = false; return value > 0 ? 1 : -1;
        }
        void UpdateDrag(R26BuilderFrame frame, Vector3 origin, Vector3 direction, Quaternion toolRotation, float seconds, bool modRotate)
        {
            Vector2 stick = Dead(frame.Tool.Stick); float turnStep = TurnStep; var grabbed0 = dragStart[grabbedIndex];
            switch (action)
            {
                case R26BuilderAction.Move:
                {
                    if (modRotate)
                    {
                        // Turn what is carried about the grabbed piece, one step per flick.
                        int turn = Flick(stick.x);
                        if (turn != 0)
                        {
                            Quaternion yaw = Quaternion.AngleAxis(turn * turnStep, Vector3.up); Vector3 pivot = grabbed0.Position;
                            foreach (var start in dragStart) { start.Position = pivot + yaw * (start.Position - pivot); start.Rotation = R26BuilderSnap.Rotation(yaw * start.Rotation, AngleStep); }
                            Pulse(.15f, .02f); dragEngaged = true;
                        }
                    }
                    else if (Mathf.Abs(stick.y) > Mathf.Abs(stick.x)) grabDistance = Mathf.Clamp(grabDistance + stick.y * seconds * Mathf.Max(2f, grabDistance * 1.2f), .3f, 80f);
                    Vector3 wanted = origin + direction * grabDistance + grabOffset, snapped = wanted;
                    // Grabbing alone changes nothing: the piece follows once the pointer has moved it two centimetres.
                    if (!dragEngaged) { if ((wanted - grabWanted0).sqrMagnitude < .0004f) break; dragEngaged = true; }
                    if (GridStep > 0) snapped = R26BuilderSnap.AxisAligned(grabbed0.Rotation) ? R26BuilderSnap.Centre(wanted, grabbed0.WorldHalfExtents(), GridStep) : R26BuilderSnap.Point(wanted, GridStep);
                    Vector3 delta = snapped - grabbed0.Position;
                    for (int i = 0; i < dragIds.Count; i++) { var p = scene.Find(dragIds[i]); if (p == null) continue; p.Position = dragStart[i].Position + delta; p.Rotation = dragStart[i].Rotation; scene.Commit(p); }
                    break;
                }
                case R26BuilderAction.Rotate:
                {
                    // Wrist rotation, plus exact steps from the stick: left/right about the vertical, up/down about the horizontal axis you face.
                    int turn = Mathf.Abs(stick.x) >= Mathf.Abs(stick.y) ? Flick(stick.x) : 0, tip = turn == 0 && Mathf.Abs(stick.y) > Mathf.Abs(stick.x) ? Flick(stick.y) : 0;
                    if (turn != 0) dragExtra = Quaternion.AngleAxis(turn * turnStep, Vector3.up) * dragExtra;
                    if (tip != 0)
                    {
                        Vector3 right = world.Root.InverseTransformDirection(loop.Rig.Head.transform.right); Vector3 axis = Mathf.Abs(right.x) >= Mathf.Abs(right.z) ? new Vector3(Mathf.Sign(right.x), 0, 0) : new Vector3(0, 0, Mathf.Sign(right.z));
                        dragExtra = Quaternion.AngleAxis(-tip * turnStep, axis) * dragExtra;
                    }
                    Quaternion free = dragExtra * (toolRotation * Quaternion.Inverse(grabToolRotation));
                    Quaternion snapped = R26BuilderSnap.Rotation(free * grabbed0.Rotation, AngleStep), effective = snapped * Quaternion.Inverse(grabbed0.Rotation);
                    for (int i = 0; i < dragIds.Count; i++)
                    {
                        var p = scene.Find(dragIds[i]); if (p == null) continue;
                        p.Rotation = (effective * dragStart[i].Rotation).normalized; p.Position = dragPivot + effective * (dragStart[i].Position - dragPivot); scene.Commit(p);
                    }
                    break;
                }
                case R26BuilderAction.Scale:
                {
                    var p = scene.Find(dragIds[0]); if (p == null) break;
                    if (scaleTarget.Mode == R26BuilderScaleMode.Face)
                    {
                        // Face-centre fallback: closest point on the pull axis to the pointer ray gives how far the face has moved.
                        Vector3 r = scaleFacePoint - origin; float b = Vector3.Dot(scaleAxisLocal, direction), d = Vector3.Dot(scaleAxisLocal, r), e = Vector3.Dot(direction, r), denominator = 1 - b * b;
                        float handTravel = Vector3.Dot(origin - scaleOrigin0, scaleAxisLocal) * Mathf.Max(1f, grabDistance * 2f);
                        float rayTravel = denominator > .0004f ? (b * e - d) / denominator : handTravel;
                        scaleTravel = Mathf.Clamp(Mathf.Lerp(handTravel, rayTravel, Mathf.Clamp01((denominator - .0004f) / .03f)), -R26BuilderRules.MaxSize, R26BuilderRules.MaxSize);
                        scaleTravel2 = 0f;
                        float size = R26BuilderSnap.Size(scaleSize0 + scaleTravel, GridStep); Vector3 full = grabbed0.Size; full[scaleAxis] = size;
                        p.Size = full; p.Position = grabbed0.Position + scaleAxisLocal * ((size - scaleSize0) * .5f); scene.Commit(p);
                    }
                    else
                    {
                        // Edge or Corner: intersect the pointer ray with the grabbed face plane so dragging stays parallel to the face.
                        float denom = Vector3.Dot(direction, scaleFaceDir);
                        Vector3 fallbackDelta = Vector3.ProjectOnPlane(origin + direction * grabDistance - scaleFacePoint, scaleFaceDir);
                        Vector3 planeDelta = fallbackDelta;
                        if (Mathf.Abs(denom) > .08f)
                        {
                            float t = Vector3.Dot(scaleFacePoint - origin, scaleFaceDir) / denom;
                            if (t > .1f && t < 200f)
                            {
                                Vector3 rayDelta = origin + direction * t - scaleFacePoint;
                                float weight = Mathf.Clamp01((Mathf.Abs(denom) - .08f) / .14f);
                                planeDelta = Vector3.Lerp(fallbackDelta, rayDelta, weight);
                            }
                        }
                        scaleTravel = Mathf.Clamp(Vector3.Dot(planeDelta, scaleAxisLocal), -R26BuilderRules.MaxSize, R26BuilderRules.MaxSize);
                        float size1 = R26BuilderSnap.Size(scaleSize0 + scaleTravel, GridStep);
                        Vector3 full = grabbed0.Size; full[scaleAxis] = size1;
                        Vector3 pos = grabbed0.Position + scaleAxisLocal * ((size1 - scaleSize0) * .5f);
                        if (scaleTarget.Mode == R26BuilderScaleMode.Corner)
                        {
                            scaleTravel2 = Mathf.Clamp(Vector3.Dot(planeDelta, scaleAxis2Local), -R26BuilderRules.MaxSize, R26BuilderRules.MaxSize);
                            float size2 = R26BuilderSnap.Size(scaleSize20 + scaleTravel2, GridStep);
                            full[scaleAxis2] = size2;
                            pos += scaleAxis2Local * ((size2 - scaleSize20) * .5f);
                        }
                        else scaleTravel2 = 0f;
                        p.Size = full; p.Position = pos; scene.Commit(p);
                    }
                    break;
                }
                case R26BuilderAction.Resize:
                {
                    if (Mathf.Abs(stick.y) > Mathf.Abs(stick.x)) grabDistance = Mathf.Clamp(grabDistance + stick.y * seconds * Mathf.Max(2f, grabDistance * 1.2f), .3f, 80f);
                    float factor = Mathf.Clamp(Vector3.Distance(dragPivot, origin + direction * grabDistance) / resizeDistance0, .05f, 40f);
                    resizeFactor = factor;
                    for (int i = 0; i < dragIds.Count; i++)
                    {
                        var p = scene.Find(dragIds[i]); if (p == null) continue; Vector3 size = dragStart[i].Size * factor;
                        p.Size = new Vector3(R26BuilderSnap.Size(size.x, GridStep), R26BuilderSnap.Size(size.y, GridStep), R26BuilderSnap.Size(size.z, GridStep));
                        p.Position = dragPivot + (dragStart[i].Position - dragPivot) * factor; scene.Commit(p);
                    }
                    break;
                }
            }
        }

        // The piece the Place tool would add, resting on whatever the pointer hits.
        R26BuilderPiece PlaceTemplate(Vector3 origin, Vector3 direction, bool hit, Vector3 point, Vector3 normal)
        {
            var t = placeTemplate; t.stock = placeStock; t.stockMaterial = brushStockMaterial; t.shape = placeShape; t.color = brushColor; t.finish = brushFinish; t.ghost = brushGhost; t.group = 0; t.Size = placeSize; t.Rotation = placeRotation;
            if (stamp != null) { t.stock = t.stockMaterial = 0; t.shape = (int)R26BuilderShape.Cube; t.Size = stampSize * stampScale; }
            // How far the piece's own box reaches along the surface normal: exact for a tilted box, never short for the other shapes.
            Vector3 half = t.WorldHalfExtents(), own = Quaternion.Inverse(t.Rotation) * normal, reach = t.Size * .5f;
            Vector3 centre = hit ? point + normal * (Mathf.Abs(own.x) * reach.x + Mathf.Abs(own.y) * reach.y + Mathf.Abs(own.z) * reach.z) : origin + direction * 4f, snapped = centre;
            if (GridStep > 0)
            {
                snapped = R26BuilderSnap.AxisAligned(t.Rotation) ? R26BuilderSnap.Centre(centre, half, GridStep) : R26BuilderSnap.Point(centre, GridStep);
                if (hit) snapped = centre + Vector3.ProjectOnPlane(snapped - centre, normal);   // snap along the surface only, so it stays flush on floors, walls and slopes
            }
            t.Position = snapped; return t;
        }

        // ---- one frame of the tool. Returns true when the tool stick is free for turning and flying up/down. ----
        bool TickTool(R26BuilderFrame frame, float seconds)
        {
            bool toolOk = frame.Tool.Tracked, offOk = frame.Off.Tracked;
            // Builder menu and undo/redo on the off hand's secondary button.
            if (offOk && frame.Off.Secondary && !last.Off.Secondary) menuKeyUsed = false;
            bool menuKeyHeld = offOk && frame.Off.Secondary;
            bool chord = false;
            if (menuKeyHeld && toolOk && !MenuOpen) { int step = Flick(frame.Tool.Stick.x); if (step != 0) { menuKeyUsed = chord = true; if (step < 0) Undo(); else Redo(); Pulse(.2f, .03f); } }
            // A release only counts when the hand was tracked on both frames; losing tracking is not letting go.
            if (offOk && last.Off.Tracked && !frame.Off.Secondary && last.Off.Secondary && !menuKeyUsed) { if (MenuOpen && !ExitMenuOpen) CloseMenu(); else OpenMenu(MenuTab); }
            if (toolOk && frame.Tool.Primary && !last.Tool.Primary) { if (MenuOpen && !ExitMenuOpen && MenuTab == 0) CloseMenu(); else OpenMenu(0); }
            if (MenuOpen) { hud.HideAll(); world.HideGhost(); world.HideGrid(); world.HideScaleGizmo(); world.SetOutlines(selection, 0, SelectionColor, SelectionColor); return false; }
            if (offOk && frame.Off.Click && !last.Off.Click) { SetSnap(!SnapOn); Status = SnapOn ? "SNAP ON" : "SNAP OFF"; Pulse(.2f, .03f); }
            if (toolOk && frame.Tool.Click && !last.Tool.Click) { SetFly(!Fly); Status = Fly ? "FLYING" : "WALKING"; Pulse(.2f, .03f); }
            if (!frame.Valid)
            {
                if (tool == R26BuilderTool.Brush) R26PaintStudio.Instance.Step(default(R26BuilderHand),null,true);
                if (action != R26BuilderAction.None) CancelDrag();
                hud.HideAll(); world.HideGhost(); world.HideGrid(); world.HideScaleGizmo(); world.SetOutlines(selection, 0, SelectionColor, SelectionColor); hoverId = 0; return true;
            }

            Transform root = world.Root; Vector3 origin = root.InverseTransformPoint(frame.Tool.Origin), direction = root.InverseTransformDirection(frame.Tool.Direction).normalized;
            Quaternion toolRotation = Quaternion.Inverse(root.rotation) * frame.Tool.Rotation;
            bool modRotate = offOk && frame.Off.Trigger, modScale = offOk && frame.Off.Grip, modSelect = offOk && frame.Off.Primary;
            bool triggerDown = frame.Tool.Trigger && !last.Tool.Trigger, gripDown = frame.Tool.Grip && !last.Tool.Grip, secondaryDown = frame.Tool.Secondary && !last.Tool.Secondary;
            if (chord) triggerDown = gripDown = secondaryDown = false;   // the frame belonged to undo / redo
            toolOrigin = origin; toolDirection = direction;
            if (modSelect && !last.Off.Primary) selectUsed = false;
            if (offOk && last.Off.Tracked && !modSelect && last.Off.Primary && !selectUsed && action == R26BuilderAction.None) ClearSelection();

            bool stickFree = !menuKeyHeld; Vector3 laserEnd = frame.Tool.Origin + frame.Tool.Direction * 8f; Color laser = IdleColor; string title, detail = "";
            if (action != R26BuilderAction.None)
            {
                bool held = dragByGrip ? frame.Tool.Grip : frame.Tool.Trigger;
                if (secondaryDown) { CancelDrag(); Status = "CANCELLED"; }
                else if (!held) EndDrag();
                else UpdateDrag(frame, origin, direction, toolRotation, seconds, modRotate);
                stickFree = false; triggerDown = gripDown = secondaryDown = false;   // this frame's presses belonged to the drag
            }
            bool hit = false; Vector3 hitPoint = Vector3.zero, hitNormal = Vector3.up; float hitDistance = 0; hoverId = 0;
            if (action == R26BuilderAction.None)
            {
                Physics.SyncTransforms(); RaycastHit found;
                if (Physics.Raycast(frame.Tool.Origin, frame.Tool.Direction, out found, Reach, 1 << R26BuilderWorld.PieceLayer, QueryTriggerInteraction.Ignore))
                {
                    hit = true; hitPoint = root.InverseTransformPoint(found.point); hitNormal = root.InverseTransformDirection(found.normal).normalized; hitDistance = found.distance;
                    world.TryOwner(found.collider, out hoverId); laserEnd = found.point;
                }
            }

            if (action != R26BuilderAction.None)
            {
                var grabbed = dragIds.Count > grabbedIndex ? scene.Find(dragIds[grabbedIndex]) : null; laser = dragIsCopy ? CopyColor : ActionColor(action);
                title = dragIsCopy ? "COPY" : action == R26BuilderAction.Scale ? ScaleTitle(scaleTarget.Mode) : ActionName(action);
                if (grabbed != null)
                {
                    laserEnd = action == R26BuilderAction.Scale ? root.TransformPoint(ScaleHandleLocal(grabbed, scaleTarget)) : root.TransformPoint(grabbed.Position);
                    detail = action == R26BuilderAction.Rotate ? Detail(2, grabbed.Rotation.eulerAngles, 0) : action == R26BuilderAction.Move ? Detail(1, grabbed.Position, 0) : Detail(0, grabbed.Size, 0);
                    if (GridStep > 0 && action == R26BuilderAction.Move) world.ShowGrid(new Vector3(grabbed.Position.x, grabbed.Position.y - grabbed.WorldHalfExtents().y, grabbed.Position.z), GridStep, laser);
                    else world.HideGrid();
                    if (action == R26BuilderAction.Scale)
                    {
                        float deltaSize = grabbed.Size[scaleAxis] - scaleSize0;
                        int dir1 = deltaSize > .005f ? 1 : deltaSize < -.005f ? -1 : scaleTravel > .025f ? 1 : scaleTravel < -.025f ? -1 : 0;
                        int dir2 = 0;
                        if (scaleTarget.Mode == R26BuilderScaleMode.Corner)
                        {
                            float deltaSize2 = grabbed.Size[scaleAxis2] - scaleSize20;
                            dir2 = deltaSize2 > .005f ? 1 : deltaSize2 < -.005f ? -1 : scaleTravel2 > .025f ? 1 : scaleTravel2 < -.025f ? -1 : 0;
                        }
                        world.ShowScaleGizmo(grabbed, scaleTarget, true, dir1, dir2);
                    }
                    else if (action == R26BuilderAction.Resize)
                    {
                        Vector3 rc, rh; Quaternion rq; TargetsBounds(dragIds, out rc, out rq, out rh);
                        int dir = resizeFactor > 1.03f ? 1 : resizeFactor < .97f ? -1 : 0;
                        world.ShowResizeGizmo(rc, rq, rh, true, dir);
                    }
                    else world.HideScaleGizmo();
                }
                else world.HideScaleGizmo();
                world.HideGhost(); world.SetOutlines(dragIds, 0, laser, laser);
            }
            else if (tool == R26BuilderTool.Place)
            {
                world.HideScaleGizmo();
                Vector2 stick = Dead(frame.Tool.Stick);
                if (modRotate) { int turn = Flick(stick.x); if (turn != 0) { placeRotation = R26BuilderSnap.Rotation(Quaternion.AngleAxis(turn * TurnStep, Vector3.up) * placeRotation, AngleStep); Pulse(.15f, .02f); } stickFree = false; }
                else if (modScale) { int grow = Flick(stick.y); if (grow != 0) { if (stamp != null) stampScale = Mathf.Clamp(stampScale * (grow > 0 ? 2f : .5f), .25f, 4f); else SetPlaceSize(placeSize * (grow > 0 ? 2f : .5f)); Pulse(.15f, .02f); } stickFree = false; }
                bool fits = scene.Count + (stamp != null ? stamp.Count : 1) <= R26BuilderRules.MaxPieces;
                var ghost = PlaceTemplate(origin, direction, hit, hitPoint, hitNormal); world.ShowGhost(ghost, fits);
                if (GridStep > 0) world.ShowGrid(new Vector3(ghost.px, ghost.py - ghost.WorldHalfExtents().y, ghost.pz), GridStep, IdleColor); else world.HideGrid();
                laser = fits ? R26BuilderRules.PaletteColor(brushColor) : DeleteColor; laserEnd = root.TransformPoint(ghost.Position);
                title = fits ? (R242Stock.Piece(placeStock)?.name ?? Title(0, stamp != null ? 100 + stampIndex : placeShape)) : "PIECE LIMIT"; detail = Detail(0, ghost.Size, 0);
                if (triggerDown)
                {
                    if (!fits) Status = "PIECE LIMIT REACHED (" + R26BuilderRules.MaxPieces + ")";
                    else if (stamp != null ? AddStamp(ghost) : AddPiece(ghost) != null) { Click(); Pulse(.35f, .04f); }
                }
                else if (gripDown && hoverId != 0) { var source = scene.Find(hoverId); stamp = null; stampIndex = -1; placeStock = source.stock; placeShape = source.shape; placeSize = source.Size; placeRotation = source.Rotation; brushStockMaterial = source.stockMaterial; brushColor = source.color; brushFinish = source.finish; brushGhost = source.ghost; Status = "MATCHED PIECE"; Pulse(.2f, .03f); }
                else if (secondaryDown) { tool = R26BuilderTool.Hand; world.HideGhost(); world.HideGrid(); }
                world.SetOutlines(selection, 0, SelectionColor, SelectionColor);
            }
            else if (tool == R26BuilderTool.Brush)
            {
                world.HideGhost(); world.HideGrid(); world.HideScaleGizmo(); world.SetOutlines(null,0,SelectionColor,IdleColor);
                R26PaintStudio.Instance.Step(frame.Tool, world.PaintTarget(hoverId), true);
                title = R26PaintStudio.Erase ? "ERASE" : "FREEHAND"; detail = R26PaintStudio.Instance.Notice; laser = R26BuilderRules.PaletteColor(R26PaintStudio.ColorIndex);
                if (secondaryDown) SetTool(R26BuilderTool.Hand);
            }
            else if (tool == R26BuilderTool.Paint)
            {
                world.HideGhost(); world.HideGrid(); world.HideScaleGizmo(); laser = R26BuilderRules.PaletteColor(brushColor); title = "PAINT"; detail = R242Stock.Surface(brushStockMaterial)?.name ?? R26BuilderRules.FinishNames[brushFinish];
                if (hoverId != 0)
                {
                    if (triggerDown) { Targets(hoverId, scratchIds); Paint(scratchIds); Click(); Pulse(.3f, .03f); }
                    else if (gripDown) { var source = scene.Find(hoverId); brushStockMaterial = source.stockMaterial; brushColor = source.color; brushFinish = source.finish; Status = "PICKED COLOUR"; Pulse(.2f, .03f); }
                }
                if (secondaryDown) tool = R26BuilderTool.Hand;
                world.SetOutlines(selection, hoverId, SelectionColor, laser);
            }
            else
            {
                world.HideGhost(); world.HideGrid();
                R26BuilderAction pending = modRotate && modScale ? R26BuilderAction.Resize : modRotate ? R26BuilderAction.Rotate : modScale ? R26BuilderAction.Scale : R26BuilderAction.Move;
                if (hoverId != 0 && pending == R26BuilderAction.Scale) { Targets(hoverId, scratchIds); if (scratchIds.Count > 1) pending = R26BuilderAction.Resize; }
                laser = modSelect ? SelectionColor : hoverId != 0 ? ActionColor(pending) : IdleColor;
                title = modSelect ? "SELECT" : hoverId != 0 ? ActionName(pending) : selection.Count > 0 ? Title(1, selection.Count) : "BUILD"; detail = hoverId == 0 ? Status ?? "" : "";
                if (hoverId != 0)
                {
                    var piece = scene.Find(hoverId); detail = Detail(3, piece.Size, piece.shape);
                    if (modSelect) { if (triggerDown) { ToggleSelection(hoverId); selectUsed = true; Pulse(.2f, .02f); } }
                    else if (triggerDown) BeginDrag(hoverId, pending, false, toolRotation, hitPoint, hitNormal, hitDistance);
                    else if (gripDown)
                    {
                        Targets(hoverId, scratchIds);
                        if (scene.Count + scratchIds.Count > R26BuilderRules.MaxPieces) Status = "PIECE LIMIT REACHED (" + R26BuilderRules.MaxPieces + ")";
                        else
                        {
                            bool wasSelected = selection.Contains(hoverId); int grabbedCopy; scene.BeginStep("COPY"); var copies = Copy(scratchIds, hoverId, out grabbedCopy);
                            if (wasSelected && grabbedCopy != 0) { selectionBeforeCopy.Clear(); selectionBeforeCopy.AddRange(selection); selection.Clear(); selection.AddRange(copies); copyTookSelection = true; }
                            if (grabbedCopy == 0) scene.CancelStep();
                            else { dragOuterStep = dragIsCopy = true; BeginDrag(grabbedCopy, R26BuilderAction.Move, true, toolRotation, hitPoint, hitNormal, hitDistance); Click(); }
                        }
                    }
                    else if (secondaryDown) { Targets(hoverId, scratchIds); Delete(scratchIds); hoverId = 0; }
                }
                else if (triggerDown && !modSelect || secondaryDown) ClearSelection();

                if (action == R26BuilderAction.Scale && dragIds.Count > 0)
                {
                    var activePiece = scene.Find(dragIds[0]);
                    title = ScaleTitle(scaleTarget.Mode);
                    if (activePiece != null) world.ShowScaleGizmo(activePiece, scaleTarget, true, 0, 0);
                }
                else if (action == R26BuilderAction.Resize && dragIds.Count > 0)
                {
                    Vector3 rc, rh; Quaternion rq; TargetsBounds(dragIds, out rc, out rq, out rh);
                    world.ShowResizeGizmo(rc, rq, rh, true, 0);
                }
                else if (action == R26BuilderAction.None && hoverId != 0 && !modSelect && (pending == R26BuilderAction.Scale || pending == R26BuilderAction.Resize))
                {
                    if (pending == R26BuilderAction.Scale)
                    {
                        var piece = scene.Find(hoverId);
                        if (piece != null)
                        {
                            var hoverTarget = ClassifyScaleTarget(piece, hitPoint, hitNormal);
                            title = ScaleTitle(hoverTarget.Mode);
                            world.ShowScaleGizmo(piece, hoverTarget, false, 0, 0);
                        }
                        else world.HideScaleGizmo();
                    }
                    else
                    {
                        Targets(hoverId, scratchIds);
                        Vector3 rc, rh; Quaternion rq; TargetsBounds(scratchIds, out rc, out rq, out rh);
                        world.ShowResizeGizmo(rc, rq, rh, false, 0);
                    }
                }
                else world.HideScaleGizmo();
                world.SetOutlines(selection, action == R26BuilderAction.None ? hoverId : 0, SelectionColor, laser);
            }

            hud.SetLaser(true, frame.Tool.Origin, laserEnd, laser);
            hud.SetToolLabel(frame.Tool.Position, title, detail, laser);
            if (Hints && offOk) { int highlight = RefreshLegend(modRotate, modScale, modSelect, menuKeyHeld); hud.SetLegend(true, frame.Off.Position, legendKeys, legendValues, highlight); }
            else hud.SetLegend(false, Vector3.zero, legendKeys, legendValues, -1);
            return stickFree;
        }

        static string Metres(Vector3 v) { return v.x.ToString("0.##") + " x " + v.y.ToString("0.##") + " x " + v.z.ToString("0.##"); }
        // The hand label is refreshed every frame; its strings are rebuilt only when what they show changes.
        int detailKey, titleKey; string detailText = "", titleText = "";
        string Detail(int kind, Vector3 value, int shape)
        {
            int key = (kind * 397) ^ value.GetHashCode() ^ (shape << 20); if (key == detailKey && detailText != null) return detailText; detailKey = key;
            if (kind == 2) detailText = Mathf.RoundToInt(value.x) + "  " + Mathf.RoundToInt(value.y) + "  " + Mathf.RoundToInt(value.z) + " DEG";
            else if (kind == 3) detailText = R26BuilderRules.ShapeNames[shape] + "  " + Metres(value) + " M";
            else detailText = kind == 1 ? Metres(value) : Metres(value) + " M";
            return detailText;
        }
        string Title(int kind, int value)
        {
            int key = kind << 16 | (value & 0xffff); if (key == titleKey && titleText != null) return titleText; titleKey = key;
            titleText = kind == 0 ? "PLACE " + (value >= 100 ? R26BuilderStamps.Name(value - 100) : R26BuilderRules.ShapeNames[value]) : value + " SELECTED";
            return titleText;
        }

        // The card on the off hand: what every button does right now. Returns the row to highlight.
        int RefreshLegend(bool modRotate, bool modScale, bool modSelect, bool menuKeyHeld)
        {
            int state = action != R26BuilderAction.None ? 3 : (int)tool; int mods = (modRotate ? 1 : 0) | (modScale ? 2 : 0) | (modSelect ? 4 : 0) | (menuKeyHeld ? 8 : 0);
            int highlight = menuKeyHeld ? 7 : modSelect ? 6 : modRotate && modScale ? 0 : modRotate ? 4 : modScale ? 5 : 0;
            int signature = state | mods << 4 | (SnapOn ? 256 : 0) | (Fly ? 512 : 0) | ToolHandIndex << 10 | (dragIsCopy ? 2048 : 0) | (int)action << 12 | (action == R26BuilderAction.Scale ? ((int)scaleTarget.Mode + 1) << 16 : 0);
            if (signature == legendSignature) return highlight; legendSignature = signature;
            string t = ToolSideName[0] + " ", o = OffSideName[0] + " ";
            legendKeys[0] = t + "TRIGGER"; legendKeys[1] = t + "GRIP"; legendKeys[2] = ToolSecondaryName; legendKeys[3] = ToolPrimaryName;
            legendKeys[4] = o + "TRIGGER"; legendKeys[5] = o + "GRIP"; legendKeys[6] = OffPrimaryName; legendKeys[7] = OffSecondaryName; legendKeys[8] = "STICKS"; legendKeys[9] = "MENU BTN";
            legendValues[3] = "SHAPES"; legendValues[7] = menuKeyHeld ? "FLICK " + t + "STICK: UNDO / REDO" : "TOOLS   + STICK: UNDO"; legendValues[8] = "CLICK " + o.Trim() + ": SNAP " + (SnapOn ? "ON" : "OFF") + "   " + t.Trim() + ": " + (Fly ? "FLY" : "WALK"); legendValues[9] = "PAUSE / EXIT BUILDER";
            if (action != R26BuilderAction.None)
            {
                legendValues[0] = dragByGrip ? "" : "RELEASE: DROP"; legendValues[1] = dragByGrip ? "RELEASE: DROP" : ""; legendValues[2] = "CANCEL";
                legendValues[4] = action == R26BuilderAction.Move ? "+ STICK: TURN IT" : ""; legendValues[5] = ""; legendValues[6] = "";
                string scaleHint = scaleTarget.Mode == R26BuilderScaleMode.Corner ? "DRAG CORNER (2 AXES)" : scaleTarget.Mode == R26BuilderScaleMode.Edge ? "DRAG EDGE ALONG FACE" : "PULL / PUSH THE FACE";
                legendValues[8] = action == R26BuilderAction.Rotate ? t + "STICK: TURN ONE STEP" : action == R26BuilderAction.Scale ? scaleHint : t + "STICK: PUSH / PULL";
            }
            else if (tool == R26BuilderTool.Place)
            {
                legendValues[0] = "PLACE"; legendValues[1] = "MATCH A PIECE"; legendValues[2] = "DONE"; legendValues[4] = "+ STICK: TURN"; legendValues[5] = "+ STICK: SIZE"; legendValues[6] = "";
            }
            else if (tool == R26BuilderTool.Brush)
            { legendValues[0]="DRAW"; legendValues[1]=""; legendValues[2]="DONE"; legendValues[4]=legendValues[5]=legendValues[6]=""; }
            else if (tool == R26BuilderTool.Paint)
            {
                legendValues[0] = "PAINT"; legendValues[1] = "PICK COLOR"; legendValues[2] = "DONE"; legendValues[4] = ""; legendValues[5] = ""; legendValues[6] = "";
            }
            else
            {
                legendValues[0] = modSelect ? "SELECT" : modRotate && modScale ? "RESIZE" : modRotate ? "ROTATE" : modScale ? "SCALE EDGE / CORNER" : "MOVE";
                legendValues[1] = "COPY"; legendValues[2] = "DELETE"; legendValues[4] = "HOLD: ROTATE"; legendValues[5] = "HOLD: SCALE"; legendValues[6] = "HOLD: MULTI-SELECT";
            }
            return highlight;
        }
    }
}
#endif
