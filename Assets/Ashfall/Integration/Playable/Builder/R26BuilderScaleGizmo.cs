#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Builder
{
    // r23.3 PICKERS / r23.4 BUILDER2: in-world 3D direction arrows for the Builder SCALE (edge, corner, face-centre)
    // and RESIZE tools. Built into a single dynamic mesh on one Overlay+90 material (1 draw call, zero per-frame
    // allocations) so it stays cheap on Quest 3 and clearly readable in VR against any piece colour or geometry.
    public sealed class R26BuilderScaleGizmo
    {
        const int Segments = 10;
        static readonly Color32 ScaleFaceIdle = new Color32(72, 182, 255, 238);
        static readonly Color32 ScaleFaceSubtle = new Color32(64, 152, 224, 132);
        static readonly Color32 ScaleEdgeIdle = new Color32(118, 226, 255, 255);
        static readonly Color32 CornerHubIdle = new Color32(190, 242, 255, 255);
        static readonly Color32 ScaleShaftColor = new Color32(108, 206, 255, 245);
        static readonly Color32 ScaleOutIdle = new Color32(150, 232, 255, 255);
        static readonly Color32 ScaleInIdle = new Color32(62, 154, 255, 238);
        static readonly Color32 ScaleAnchorColor = new Color32(84, 152, 218, 168);
        static readonly Color32 ActiveGold = new Color32(255, 214, 74, 255);
        static readonly Color32 ScaleShaftActive = new Color32(146, 220, 255, 250);
        static readonly Color32 ScaleMuted = new Color32(58, 126, 198, 175);
        static readonly Color32 ResizeShaftIdle = new Color32(162, 122, 245, 238);
        static readonly Color32 ResizeHeadIdle = new Color32(208, 178, 255, 255);
        static readonly Color32 ResizeShaftActive = new Color32(198, 156, 255, 248);

        readonly Transform root;
        readonly GameObject node;
        readonly Mesh mesh;
        readonly MeshRenderer renderer;
        readonly Material material;
        readonly List<Vector3> vertices = new List<Vector3>(768);
        readonly List<Vector3> normals = new List<Vector3>(768);
        readonly List<Color32> colors = new List<Color32>(768);
        readonly List<int> triangles = new List<int>(2048);

        // Cached request so RefreshView() can re-size cleanly when the camera moves (VR head or vantage capture).
        bool visible, isResize, dragging;
        Vector3 pieceCenter, pieceHalf;
        Quaternion pieceRotation = Quaternion.identity;
        R26BuilderScaleTarget scaleTarget;
        int directionSign, directionSign2, arrowCount;
        float lastUnit = -1f;
        bool geometryDirty;

        public bool Visible { get { return visible; } }
        public bool IsResize { get { return isResize; } }
        public R26BuilderScaleMode Mode { get { return scaleTarget.Mode; } }
        public int FaceAxis { get { return isResize ? -1 : scaleTarget.FaceAxis; } }
        public float FaceSign { get { return isResize ? 0f : scaleTarget.FaceSign; } }
        public int Axis { get { return isResize ? -1 : scaleTarget.Axis1; } }
        public float AxisSign { get { return isResize ? 0f : scaleTarget.Sign1; } }
        public int SecondaryAxis { get { return !isResize && scaleTarget.Mode == R26BuilderScaleMode.Corner ? scaleTarget.Axis2 : -1; } }
        public float SecondarySign { get { return !isResize && scaleTarget.Mode == R26BuilderScaleMode.Corner ? scaleTarget.Sign2 : 0f; } }
        public int DirectionSign { get { return directionSign; } }
        public int DirectionSign2 { get { return directionSign2; } }
        public int ArrowCount { get { return arrowCount; } }
        public int VertexCount { get { return visible && mesh != null ? mesh.vertexCount : 0; } }

        public R26BuilderScaleGizmo(Transform parentRoot)
        {
            if (parentRoot == null) throw new ArgumentNullException("parentRoot");
            root = parentRoot;
            var shader = Resources.Load<Shader>("R26BuilderGizmo");
            if (shader == null) throw new InvalidOperationException("Builder gizmo shader resource missing: R26BuilderGizmo");
            material = new Material(shader) { name = "R26 builder scale gizmo", hideFlags = HideFlags.DontSave };
            mesh = new Mesh { name = "R26 builder scale gizmo mesh", hideFlags = HideFlags.DontSave };
            mesh.MarkDynamic();
            node = new GameObject("R26 builder scale gizmo");
            node.layer = 2; // IgnoreRaycast so tool rays never collide with arrows
            node.transform.SetParent(root, false);
            node.AddComponent<MeshFilter>().sharedMesh = mesh;
            renderer = node.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = material;
            renderer.shadowCastingMode = ShadowCastingMode.Off;
            renderer.receiveShadows = false;
            renderer.sortingOrder = 115;
            node.SetActive(false);
        }

        // Edge / corner / face-centre SCALE gizmo: highlights the grabbed feature and draws 3D arrows in its allowed
        // drag directions (1 parallel axis for an edge, 2 orthogonal parallel axes for a corner, normal axis for centre).
        public void ShowScale(Vector3 center, Quaternion rotation, Vector3 size, R26BuilderScaleTarget target, bool isDragging, int dir1, int dir2 = 0)
        {
            target.FaceAxis = Mathf.Clamp(target.FaceAxis, 0, 2);
            target.FaceSign = target.FaceSign < 0 ? -1f : 1f;
            target.Axis1 = Mathf.Clamp(target.Axis1, 0, 2);
            target.Sign1 = target.Sign1 < 0 ? -1f : 1f;
            if (target.Mode == R26BuilderScaleMode.Corner)
            {
                target.Axis2 = Mathf.Clamp(target.Axis2, 0, 2);
                target.Sign2 = target.Sign2 < 0 ? -1f : 1f;
            }
            else if (target.Mode == R26BuilderScaleMode.Edge)
            {
                target.Axis2 = Mathf.Clamp(target.Axis2, 0, 2);
                target.Sign2 = 0f;
                dir2 = 0;
            }
            else
            {
                target.Axis2 = -1;
                target.Sign2 = 0f;
                dir2 = 0;
            }
            Vector3 half = size * .5f;
            bool changed = !visible || isResize || dragging != isDragging
                || scaleTarget.Mode != target.Mode || scaleTarget.FaceAxis != target.FaceAxis || scaleTarget.FaceSign != target.FaceSign
                || scaleTarget.Axis1 != target.Axis1 || scaleTarget.Sign1 != target.Sign1
                || scaleTarget.Axis2 != target.Axis2 || scaleTarget.Sign2 != target.Sign2
                || directionSign != dir1 || directionSign2 != dir2
                || (pieceCenter - center).sqrMagnitude > 1e-8f || (pieceHalf - half).sqrMagnitude > 1e-8f
                || (scaleTarget.HitOffsetLocal - target.HitOffsetLocal).sqrMagnitude > 1e-8f
                || Quaternion.Angle(pieceRotation, rotation) > .01f;
            visible = true; isResize = false; dragging = isDragging;
            pieceCenter = center; pieceRotation = rotation; pieceHalf = half;
            scaleTarget = target; directionSign = dir1; directionSign2 = dir2;
            arrowCount = target.Mode == R26BuilderScaleMode.Corner ? 4 : 2;
            if (!node.activeSelf) node.SetActive(true);
            if (changed) geometryDirty = true;
            RefreshView();
        }

        // Uniform RESIZE: draws 6 crisp 3D arrows on all six faces (+/-X, +/-Y, +/-Z), pointing outward when hovering
        // or growing and flipping inward toward the centre when shrinking.
        public void ShowResize(Vector3 center, Quaternion rotation, Vector3 halfExtents, bool isDragging, int resizeDirection)
        {
            bool changed = !visible || !isResize || dragging != isDragging || directionSign != resizeDirection
                || (pieceCenter - center).sqrMagnitude > 1e-8f || (pieceHalf - halfExtents).sqrMagnitude > 1e-8f
                || Quaternion.Angle(pieceRotation, rotation) > .01f;
            visible = true; isResize = true; dragging = isDragging;
            pieceCenter = center; pieceRotation = rotation; pieceHalf = halfExtents;
            scaleTarget = default(R26BuilderScaleTarget); directionSign = resizeDirection; directionSign2 = 0;
            arrowCount = 6;
            if (!node.activeSelf) node.SetActive(true);
            if (changed) geometryDirty = true;
            RefreshView();
        }

        public void Hide()
        {
            visible = false; geometryDirty = false; arrowCount = 0; directionSign = 0; directionSign2 = 0; lastUnit = -1f;
            if (node != null && node.activeSelf) node.SetActive(false);
        }

        public void RefreshView()
        {
            if (!visible || node == null) return;
            Vector3 focusLocal = isResize ? pieceCenter : ScaleFocusLocal();
            var mainCam = R26PhysicsScratch.MainCamera;
            float dist = mainCam == null ? 4f : Vector3.Distance(mainCam.transform.position, root.TransformPoint(focusLocal));
            float unit = isResize ? Mathf.Clamp(dist * .076f, .14f, .90f) : Mathf.Clamp(dist * .092f, .15f, 1.0f);
            if (!geometryDirty && Mathf.Abs(unit - lastUnit) < .004f) return;
            geometryDirty = false; lastUnit = unit;
            Rebuild(unit);
        }

        public void Dispose()
        {
            Hide();
            if (mesh != null) UnityEngine.Object.Destroy(mesh);
            if (material != null) UnityEngine.Object.Destroy(material);
            if (node != null) UnityEngine.Object.Destroy(node);
        }

        static Vector3 UnitAxis(int index, float sign)
        {
            return index == 0 ? new Vector3(sign, 0, 0) : index == 1 ? new Vector3(0, sign, 0) : new Vector3(0, 0, sign);
        }

        Vector3 ScaleFocusLocal()
        {
            Vector3 faceDir = pieceRotation * UnitAxis(scaleTarget.FaceAxis, scaleTarget.FaceSign);
            Vector3 faceCenter = pieceCenter + faceDir * pieceHalf[scaleTarget.FaceAxis];
            if (scaleTarget.Mode == R26BuilderScaleMode.Face)
            {
                int uIdx = (scaleTarget.FaceAxis + 1) % 3, vIdx = (scaleTarget.FaceAxis + 2) % 3;
                float halfU = pieceHalf[uIdx], halfV = pieceHalf[vIdx];
                if (Mathf.Max(halfU, halfV) <= 1.75f) return faceCenter;
                float marginU = Mathf.Min(halfU * .2f, .35f), marginV = Mathf.Min(halfV * .2f, .35f);
                float offU = Mathf.Clamp(scaleTarget.HitOffsetLocal[uIdx], -(halfU - marginU), halfU - marginU);
                float offV = Mathf.Clamp(scaleTarget.HitOffsetLocal[vIdx], -(halfV - marginV), halfV - marginV);
                return faceCenter + pieceRotation * UnitAxis(uIdx, 1f) * offU + pieceRotation * UnitAxis(vIdx, 1f) * offV;
            }
            Vector3 axis1Dir = pieceRotation * UnitAxis(scaleTarget.Axis1, scaleTarget.Sign1);
            if (scaleTarget.Mode == R26BuilderScaleMode.Corner)
            {
                Vector3 axis2Dir = pieceRotation * UnitAxis(scaleTarget.Axis2, scaleTarget.Sign2);
                return faceCenter + axis1Dir * pieceHalf[scaleTarget.Axis1] + axis2Dir * pieceHalf[scaleTarget.Axis2];
            }
            // Edge: midpoint of grabbed edge on normal pieces, or near aimed spot along very long edges.
            Vector3 alongDir = pieceRotation * UnitAxis(scaleTarget.Axis2, 1f);
            float halfAlong = pieceHalf[scaleTarget.Axis2];
            float offAlong = halfAlong <= 1.75f ? 0f : Mathf.Clamp(scaleTarget.HitOffsetLocal[scaleTarget.Axis2], -(halfAlong - Mathf.Min(halfAlong * .2f, .35f)), halfAlong - Mathf.Min(halfAlong * .2f, .35f));
            return faceCenter + axis1Dir * pieceHalf[scaleTarget.Axis1] + alongDir * offAlong;
        }

        void Rebuild(float unit)
        {
            vertices.Clear(); normals.Clear(); colors.Clear(); triangles.Clear();
            if (isResize) BuildResize(unit);
            else if (scaleTarget.Mode == R26BuilderScaleMode.Edge) BuildEdge(unit);
            else if (scaleTarget.Mode == R26BuilderScaleMode.Corner) BuildCorner(unit);
            else BuildFace(unit);
            mesh.Clear();
            if (vertices.Count == 0) return;
            mesh.SetVertices(vertices);
            mesh.SetNormals(normals);
            mesh.SetColors(colors);
            mesh.SetTriangles(triangles, 0, true);
        }

        void AddFaceFrame(Vector3 faceCenter, Vector3 uAxis, Vector3 vAxis, Vector3 faceDir, float halfU, float halfV, float thick, float depth, Color32 color)
        {
            Vector3 c = faceCenter + faceDir * (depth * .5f + .004f);
            AddBox(c + vAxis * halfV, uAxis, vAxis, faceDir, halfU * 2f + thick, thick, depth, color);
            AddBox(c - vAxis * halfV, uAxis, vAxis, faceDir, halfU * 2f + thick, thick, depth, color);
            AddBox(c + uAxis * halfU, uAxis, vAxis, faceDir, thick, Mathf.Max(.01f, halfV * 2f - thick), depth, color);
            AddBox(c - uAxis * halfU, uAxis, vAxis, faceDir, thick, Mathf.Max(.01f, halfV * 2f - thick), depth, color);
        }

        // Edge scaling: highlights the grabbed edge on the pointed face, pins the opposite edge, and draws a
        // bidirectional 3D arrow (<|====|>) parallel to the grabbed face and perpendicular to the edge.
        void BuildEdge(float unit)
        {
            Vector3 faceDir = pieceRotation * UnitAxis(scaleTarget.FaceAxis, scaleTarget.FaceSign);
            Vector3 moveDir = pieceRotation * UnitAxis(scaleTarget.Axis1, scaleTarget.Sign1);
            Vector3 alongDir = pieceRotation * UnitAxis(scaleTarget.Axis2, 1f);
            float halfFace = pieceHalf[scaleTarget.FaceAxis], halfMove = pieceHalf[scaleTarget.Axis1], halfAlong = pieceHalf[scaleTarget.Axis2];
            Vector3 faceCenter = pieceCenter + faceDir * halfFace;
            Vector3 edgeCenter = faceCenter + moveDir * halfMove;
            Vector3 anchorEdge = faceCenter - moveDir * halfMove;

            float borderThick = Mathf.Clamp(unit * .052f, .011f, .055f);
            float borderDepth = borderThick * .65f;
            // 1. Subtle frame around the grabbed face so the active plane is unmistakable.
            AddFaceFrame(faceCenter, moveDir, alongDir, faceDir, halfMove, halfAlong, borderThick * .6f, borderDepth * .7f, ScaleFaceSubtle);

            // 2. Opposite fixed edge anchor bar (stays put while dragging).
            float liftBar = borderDepth * .9f + .006f;
            AddBox(anchorEdge + faceDir * liftBar, moveDir, alongDir, faceDir, borderThick * 1.15f, halfAlong * 2f, borderDepth * .95f, ScaleAnchorColor);

            // 3. Bright highlighted bar along the grabbed edge.
            Color32 edgeCol = dragging && directionSign != 0 ? ActiveGold : ScaleEdgeIdle;
            AddBox(edgeCenter + faceDir * (liftBar + .004f), moveDir, alongDir, faceDir, borderThick * 2.4f, halfAlong * 2f + borderThick * 2f, borderDepth * 1.6f, edgeCol);

            // 4. Bidirectional 3D arrow lying parallel to the grabbed face, straddling the active edge along moveDir.
            Vector3 arrowSpot = ScaleFocusLocal() + faceDir * (liftBar + .085f * unit);
            float inScale = directionSign < 0 ? 1.24f : directionSign > 0 ? .84f : .96f;
            float outScale = directionSign > 0 ? 1.24f : directionSign < 0 ? .84f : 1.06f;
            float inHalf = Mathf.Min(.24f * unit, Mathf.Max(.05f * unit, halfMove * .45f));
            float outHalf = .34f * unit;
            float inLen = .33f * unit * inScale;
            float outLen = .39f * unit * outScale;
            float shaftR = .066f * unit;
            float inR = .162f * unit * inScale;
            float outR = .178f * unit * outScale;

            Vector3 pInBase = arrowSpot - moveDir * inHalf;
            Vector3 pInTip = pInBase - moveDir * inLen;
            Vector3 pOutBase = arrowSpot + moveDir * outHalf;
            Vector3 pOutTip = pOutBase + moveDir * outLen;

            Color32 shaftCol = dragging && directionSign != 0 ? ScaleShaftActive : ScaleShaftColor;
            Color32 outCol = directionSign > 0 ? ActiveGold : directionSign < 0 ? ScaleMuted : ScaleOutIdle;
            Color32 inCol = directionSign < 0 ? ActiveGold : directionSign > 0 ? ScaleMuted : ScaleInIdle;

            AddCylinder(pInBase, pOutBase, alongDir, faceDir, shaftR, shaftCol);
            AddCone(pInBase, pInTip, alongDir, faceDir, inR, inCol);
            AddCone(pOutBase, pOutTip, alongDir, faceDir, outR, outCol);
        }

        // Corner scaling: highlights the grabbed corner with an L-bracket + hub, pins the opposite corner, and draws
        // two orthogonal bidirectional 3D arrows in the grabbed face plane (each axis highlights independently).
        void BuildCorner(float unit)
        {
            Vector3 faceDir = pieceRotation * UnitAxis(scaleTarget.FaceAxis, scaleTarget.FaceSign);
            Vector3 uOut = pieceRotation * UnitAxis(scaleTarget.Axis1, scaleTarget.Sign1);
            Vector3 vOut = pieceRotation * UnitAxis(scaleTarget.Axis2, scaleTarget.Sign2);
            float halfFace = pieceHalf[scaleTarget.FaceAxis], halfU = pieceHalf[scaleTarget.Axis1], halfV = pieceHalf[scaleTarget.Axis2];
            Vector3 faceCenter = pieceCenter + faceDir * halfFace;
            Vector3 cornerPos = faceCenter + uOut * halfU + vOut * halfV;
            Vector3 anchorPos = faceCenter - uOut * halfU - vOut * halfV;

            float borderThick = Mathf.Clamp(unit * .052f, .011f, .055f);
            float borderDepth = borderThick * .65f;
            // 1. Subtle frame around the grabbed face.
            AddFaceFrame(faceCenter, uOut, vOut, faceDir, halfU, halfV, borderThick * .6f, borderDepth * .7f, ScaleFaceSubtle);

            // 2. Opposite fixed corner L-anchor (stays put while dragging).
            float liftBar = borderDepth * .9f + .006f;
            float anchorU = Mathf.Clamp(halfU * .45f, .06f, .32f * unit);
            float anchorV = Mathf.Clamp(halfV * .45f, .06f, .32f * unit);
            AddBox(anchorPos + uOut * (anchorU * .5f) + faceDir * liftBar, uOut, vOut, faceDir, anchorU, borderThick * 1.25f, borderDepth * .95f, ScaleAnchorColor);
            AddBox(anchorPos + vOut * (anchorV * .5f) + faceDir * liftBar, uOut, vOut, faceDir, borderThick * 1.25f, anchorV, borderDepth * .95f, ScaleAnchorColor);

            // 3. Active grabbed corner L-bracket along the two edges meeting at the corner.
            bool anyActive = dragging && (directionSign != 0 || directionSign2 != 0);
            Color32 bracketCol = anyActive ? ActiveGold : ScaleEdgeIdle;
            float armU = Mathf.Min(halfU * .95f, Mathf.Max(halfU * .48f, .36f * unit));
            float armV = Mathf.Min(halfV * .95f, Mathf.Max(halfV * .48f, .36f * unit));
            AddBox(cornerPos - uOut * (armU * .5f) + faceDir * (liftBar + .004f), uOut, vOut, faceDir, armU + borderThick * 1.2f, borderThick * 2.35f, borderDepth * 1.6f, bracketCol);
            AddBox(cornerPos - vOut * (armV * .5f) + faceDir * (liftBar + .004f), uOut, vOut, faceDir, borderThick * 2.35f, armV + borderThick * 1.2f, borderDepth * 1.6f, bracketCol);

            // 4. Two orthogonal bidirectional 3D arrows in the face plane meeting at a corner hub cube.
            Vector3 hub = cornerPos + faceDir * (liftBar + .085f * unit);
            float hubSize = .155f * unit;
            float hubPad = hubSize * .5f;
            float shaftR = .054f * unit;

            float inShaft1 = Mathf.Min(.24f * unit, Mathf.Max(.05f * unit, halfU * .42f));
            float inShaft2 = Mathf.Min(.24f * unit, Mathf.Max(.05f * unit, halfV * .42f));
            float outShaft = .30f * unit;

            float inScale1 = directionSign < 0 ? 1.24f : directionSign > 0 ? .84f : .95f;
            float outScale1 = directionSign > 0 ? 1.24f : directionSign < 0 ? .84f : 1.06f;
            float inScale2 = directionSign2 < 0 ? 1.24f : directionSign2 > 0 ? .84f : .95f;
            float outScale2 = directionSign2 > 0 ? 1.24f : directionSign2 < 0 ? .84f : 1.06f;

            Vector3 uInBase = hub - uOut * (hubPad + inShaft1), uInTip = uInBase - uOut * (.28f * unit * inScale1);
            Vector3 uOutBase = hub + uOut * (hubPad + outShaft), uOutTip = uOutBase + uOut * (.35f * unit * outScale1);
            Vector3 vInBase = hub - vOut * (hubPad + inShaft2), vInTip = vInBase - vOut * (.28f * unit * inScale2);
            Vector3 vOutBase = hub + vOut * (hubPad + outShaft), vOutTip = vOutBase + vOut * (.35f * unit * outScale2);

            Color32 shaft1Col = dragging && directionSign != 0 ? ScaleShaftActive : ScaleShaftColor;
            Color32 shaft2Col = dragging && directionSign2 != 0 ? ScaleShaftActive : ScaleShaftColor;
            Color32 uOutCol = directionSign > 0 ? ActiveGold : directionSign < 0 ? ScaleMuted : ScaleOutIdle;
            Color32 uInCol = directionSign < 0 ? ActiveGold : directionSign > 0 ? ScaleMuted : ScaleInIdle;
            Color32 vOutCol = directionSign2 > 0 ? ActiveGold : directionSign2 < 0 ? ScaleMuted : ScaleOutIdle;
            Color32 vInCol = directionSign2 < 0 ? ActiveGold : directionSign2 > 0 ? ScaleMuted : ScaleInIdle;

            // Shafts first, then corner hub, then all four arrowheads on top.
            AddCylinder(uInBase, uOutBase, vOut, faceDir, shaftR, shaft1Col);
            AddCylinder(vInBase, vOutBase, uOut, faceDir, shaftR, shaft2Col);
            AddBox(hub, uOut, vOut, faceDir, hubSize, hubSize, hubSize, anyActive ? ActiveGold : CornerHubIdle);
            AddCone(uInBase, uInTip, vOut, faceDir, .135f * unit * inScale1, uInCol);
            AddCone(uOutBase, uOutTip, vOut, faceDir, .152f * unit * outScale1, uOutCol);
            AddCone(vInBase, vInTip, uOut, faceDir, .135f * unit * inScale2, vInCol);
            AddCone(vOutBase, vOutTip, uOut, faceDir, .152f * unit * outScale2, vOutCol);
        }

        // Face-centre SCALE: keeps direct face push/pull when aimed squarely in the centre of a face.
        void BuildFace(float unit)
        {
            int axis = scaleTarget.FaceAxis;
            int uIdx = (axis + 1) % 3, vIdx = (axis + 2) % 3;
            Vector3 pullDir = pieceRotation * UnitAxis(axis, scaleTarget.FaceSign);
            Vector3 uAxis = pieceRotation * UnitAxis(uIdx, 1f), vAxis = pieceRotation * UnitAxis(vIdx, 1f);
            float halfPull = pieceHalf[axis], halfU = pieceHalf[uIdx], halfV = pieceHalf[vIdx];
            Vector3 faceCenter = pieceCenter + pullDir * halfPull;
            Vector3 anchorFace = pieceCenter - pullDir * halfPull;
            Vector3 origin = ScaleFocusLocal();

            Color32 borderColor = dragging && directionSign != 0 ? ActiveGold : ScaleFaceIdle;
            float borderThick = Mathf.Clamp(unit * .055f, .012f, .06f);
            float borderDepth = borderThick * .65f;
            AddFaceFrame(faceCenter, uAxis, vAxis, pullDir, halfU, halfV, borderThick, borderDepth, borderColor);

            float pad = Mathf.Clamp(Mathf.Min(halfU, halfV) * .6f, .06f, .24f * unit);
            AddBox(anchorFace - pullDir * (.006f + borderDepth * .4f), uAxis, vAxis, pullDir, pad, pad, borderDepth * .8f, ScaleAnchorColor);

            float inScale = directionSign < 0 ? 1.24f : directionSign > 0 ? .84f : .94f;
            float outScale = directionSign > 0 ? 1.24f : directionSign < 0 ? .84f : 1.06f;
            float gap = .05f * unit;
            float inLen = .36f * unit * inScale;
            float shaftLen = .62f * unit;
            float outLen = .42f * unit * outScale;
            float shaftR = .072f * unit;
            float inR = .175f * unit * inScale;
            float outR = .188f * unit * outScale;

            Vector3 pInTip = origin + pullDir * gap;
            Vector3 pInBase = pInTip + pullDir * inLen;
            Vector3 pOutBase = pInBase + pullDir * shaftLen;
            Vector3 pOutTip = pOutBase + pullDir * outLen;

            Color32 shaftCol = dragging && directionSign != 0 ? ScaleShaftActive : ScaleShaftColor;
            Color32 outCol = directionSign > 0 ? ActiveGold : directionSign < 0 ? ScaleMuted : ScaleOutIdle;
            Color32 inCol = directionSign < 0 ? ActiveGold : directionSign > 0 ? ScaleMuted : ScaleInIdle;

            AddCylinder(pInBase, pOutBase, uAxis, vAxis, shaftR, shaftCol);
            AddCone(pInBase, pInTip, uAxis, vAxis, inR, inCol);
            AddCone(pOutBase, pOutTip, uAxis, vAxis, outR, outCol);
        }

        void BuildResize(float unit)
        {
            float scale = directionSign != 0 ? 1.16f : 1f;
            float gap = .06f * unit;
            float shaftLen = .34f * unit * scale;
            float coneLen = .34f * unit * scale;
            float shaftR = .056f * unit * scale;
            float coneR = .152f * unit * scale;
            Color32 shaftCol = directionSign != 0 ? ResizeShaftActive : ResizeShaftIdle;
            Color32 headCol = directionSign != 0 ? ActiveGold : ResizeHeadIdle;

            // Draw all 6 shafts first, then all 6 cones so arrowheads never sit behind shafts.
            for (int pass = 0; pass < 2; pass++)
            {
                for (int axis = 0; axis < 3; axis++)
                {
                    int uIdx = (axis + 1) % 3, vIdx = (axis + 2) % 3;
                    Vector3 uAxis = pieceRotation * UnitAxis(uIdx, 1f), vAxis = pieceRotation * UnitAxis(vIdx, 1f);
                    for (int s = 0; s < 2; s++)
                    {
                        float sign = s == 0 ? 1f : -1f;
                        Vector3 dir = pieceRotation * UnitAxis(axis, sign);
                        Vector3 face = pieceCenter + dir * pieceHalf[axis];
                        if (directionSign >= 0)
                        {
                            Vector3 p0 = face + dir * gap;
                            Vector3 p1 = p0 + dir * shaftLen;
                            Vector3 p2 = p1 + dir * coneLen;
                            if (pass == 0) AddCylinder(p0, p1, uAxis, vAxis, shaftR, shaftCol);
                            else AddCone(p1, p2, uAxis, vAxis, coneR, headCol);
                        }
                        else
                        {
                            Vector3 pTip = face + dir * gap;
                            Vector3 pBase = pTip + dir * coneLen;
                            Vector3 pTail = pBase + dir * shaftLen;
                            if (pass == 0) AddCylinder(pBase, pTail, uAxis, vAxis, shaftR, shaftCol);
                            else AddCone(pBase, pTip, uAxis, vAxis, coneR, headCol);
                        }
                    }
                }
            }
        }

        // ---- solid primitive builders with outward-winding verification ----
        int Vertex(Vector3 p, Vector3 n, Color32 c)
        {
            vertices.Add(p); normals.Add(n.normalized); colors.Add(c);
            return vertices.Count - 1;
        }
        void Triangle(int a, int b, int c, Vector3 outward)
        {
            Vector3 cross = Vector3.Cross(vertices[b] - vertices[a], vertices[c] - vertices[a]);
            if (cross.sqrMagnitude < 1e-12f) return;
            triangles.Add(a);
            if (Vector3.Dot(cross, outward) >= 0) { triangles.Add(b); triangles.Add(c); }
            else { triangles.Add(c); triangles.Add(b); }
        }
        void QuadFace(Vector3 p0, Vector3 p1, Vector3 p2, Vector3 p3, Vector3 outward, Color32 c)
        {
            int a = Vertex(p0, outward, c), b = Vertex(p1, outward, c), d = Vertex(p2, outward, c), e = Vertex(p3, outward, c);
            Triangle(a, b, d, outward); Triangle(a, d, e, outward);
        }
        void AddBox(Vector3 center, Vector3 u, Vector3 v, Vector3 w, float sizeU, float sizeV, float sizeW, Color32 c)
        {
            Vector3 hu = u * (sizeU * .5f), hv = v * (sizeV * .5f), hw = w * (sizeW * .5f);
            Vector3 p000 = center - hu - hv - hw, p100 = center + hu - hv - hw, p110 = center + hu + hv - hw, p010 = center - hu + hv - hw;
            Vector3 p001 = center - hu - hv + hw, p101 = center + hu - hv + hw, p111 = center + hu + hv + hw, p011 = center - hu + hv + hw;
            QuadFace(p001, p101, p111, p011, w, c);
            QuadFace(p000, p010, p110, p100, -w, c);
            QuadFace(p100, p110, p111, p101, u, c);
            QuadFace(p000, p001, p011, p010, -u, c);
            QuadFace(p010, p011, p111, p110, v, c);
            QuadFace(p000, p100, p101, p001, -v, c);
        }
        void AddCylinder(Vector3 a, Vector3 b, Vector3 u, Vector3 v, float radius, Color32 c)
        {
            Vector3 axis = (b - a).normalized;
            int capA = Vertex(a, -axis, c), capB = Vertex(b, axis, c);
            for (int i = 0; i < Segments; i++)
            {
                float t0 = i * Mathf.PI * 2f / Segments, t1 = (i + 1) * Mathf.PI * 2f / Segments;
                Vector3 d0 = u * Mathf.Cos(t0) + v * Mathf.Sin(t0);
                Vector3 d1 = u * Mathf.Cos(t1) + v * Mathf.Sin(t1);
                Vector3 a0 = a + d0 * radius, a1 = a + d1 * radius, b0 = b + d0 * radius, b1 = b + d1 * radius;
                Vector3 outN = d0 + d1;
                int va0 = Vertex(a0, d0, c), va1 = Vertex(a1, d1, c), vb0 = Vertex(b0, d0, c), vb1 = Vertex(b1, d1, c);
                Triangle(va0, vb0, vb1, outN); Triangle(va0, vb1, va1, outN);
                int ca0 = Vertex(a0, -axis, c), ca1 = Vertex(a1, -axis, c);
                Triangle(capA, ca1, ca0, -axis);
                int cb0 = Vertex(b0, axis, c), cb1 = Vertex(b1, axis, c);
                Triangle(capB, cb0, cb1, axis);
            }
        }
        void AddCone(Vector3 baseCenter, Vector3 tip, Vector3 u, Vector3 v, float radius, Color32 c)
        {
            Vector3 diff = tip - baseCenter; float len = diff.magnitude; if (len < 1e-5f) return;
            Vector3 axis = diff / len; float slope = radius / len;
            int cap = Vertex(baseCenter, -axis, c);
            for (int i = 0; i < Segments; i++)
            {
                float t0 = i * Mathf.PI * 2f / Segments, t1 = (i + 1) * Mathf.PI * 2f / Segments;
                Vector3 d0 = u * Mathf.Cos(t0) + v * Mathf.Sin(t0);
                Vector3 d1 = u * Mathf.Cos(t1) + v * Mathf.Sin(t1);
                Vector3 b0 = baseCenter + d0 * radius, b1 = baseCenter + d1 * radius;
                Vector3 n0 = (d0 + axis * slope).normalized, n1 = (d1 + axis * slope).normalized, nMid = (n0 + n1).normalized;
                int v0 = Vertex(b0, n0, c), v1 = Vertex(b1, n1, c), vt = Vertex(tip, nMid, c);
                Triangle(v0, vt, v1, nMid);
                int c0 = Vertex(b0, -axis, c), c1 = Vertex(b1, -axis, c);
                Triangle(cap, c1, c0, -axis);
            }
        }
    }
}
#endif
