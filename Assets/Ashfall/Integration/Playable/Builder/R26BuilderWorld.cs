#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Builder
{
    public enum R26BuilderWorldMode { Hidden, Play, Edit }

    // r24 BUILDER: what a scene looks like in the world.
    //   Drawing: pieces are baked into one mesh per 24 m cell, all on one material, so a few hundred pieces cost a
    //   handful of draw calls on Quest. A piece being dragged stays in its cell; that cell is re-baked each frame it changes.
    //   Collision: one static collider per piece on the map's own layer (0), under the map root, so walking,
    //   climbing, bullets and grenades treat pieces exactly like map geometry.
    public sealed class R26BuilderWorld : MonoBehaviour
    {
        public const int PieceLayer = 0;
        const float CellSize = 12f; const int MaxOutlines = 24;
        static readonly int[] BoxPath = { 0, 1, 3, 2, 0, 4, 5, 7, 6, 4, 5, 1, 3, 7, 6, 2 };
        static readonly int BaseColorId = Shader.PropertyToID("_BaseColor"), SurfaceId = Shader.PropertyToID("_Surface"), ColorId = Shader.PropertyToID("_Color"),
            StepId = Shader.PropertyToID("_Step"), CentreId = Shader.PropertyToID("_Centre"), RadiusId = Shader.PropertyToID("_Radius");

        sealed class View
        {
            public R26BuilderPiece Piece; public GameObject Node; public Collider Collider; public int Shape = -1, Stock = -1;
            public R242StockInstance Shared;
            public long Cell; public bool HasCell, Live;   // Live: being dragged (only counted, to pace re-bakes of huge drags)
            public R26BuilderPiece Baked;                  // the values last sent to the mesh and collider
        }
        sealed class Chunk { public GameObject Node; public MeshFilter Filter; public Mesh Mesh, StockMesh; public MeshRenderer StockRenderer; public bool Dirty; public Vector3 Origin; public readonly List<int> Ids = new List<int>(); }

        R26BuilderScene scene; Transform root; R26BuilderWorldMode mode = R26BuilderWorldMode.Hidden;
        readonly Dictionary<int, View> views = new Dictionary<int, View>();
        readonly Dictionary<long, Chunk> chunks = new Dictionary<long, Chunk>();
        readonly Dictionary<Collider, int> owners = new Dictionary<Collider, int>();   // collider -> piece id
        readonly List<Vector3> bufferVertices = new List<Vector3>(), bufferNormals = new List<Vector3>(); readonly List<Color32> bufferColors = new List<Color32>();
        readonly R242StockBatch stockBatch = new R242StockBatch();
        readonly List<Vector2> bufferUv = new List<Vector2>(); readonly List<int> bufferTriangles = new List<int>();
        readonly List<LineRenderer> outlines = new List<LineRenderer>(); readonly List<int> outlineIds = new List<int>();
        readonly Vector3[] corners = new Vector3[8]; readonly List<GameObject> markers = new List<GameObject>();
        Material surface, thumbnailMaterial, ghostMaterial, lineMaterial, gridMaterial; MaterialPropertyBlock block;
        GameObject ghost; MeshFilter ghostFilter; MeshRenderer ghostRenderer; Transform grid; LineRenderer hoverOutline; int hoverId; bool anyDirty;
        R26BuilderScaleGizmo scaleGizmo;
        int liveCount;

        public Material SurfaceMaterial { get { return surface; } }
        public Material LineMaterial { get { return lineMaterial; } }
        public Transform Root { get { return root; } }
        public R26BuilderWorldMode Mode { get { return mode; } }
        public R26BuilderScaleGizmo ScaleGizmo { get { return scaleGizmo; } }
        public int ChunkCount { get { int n = 0; foreach (var c in chunks.Values) if (c.Node.activeSelf) n++; return n; } }
        public int BakedVertices { get { int n = 0; foreach (var c in chunks.Values) if (c.Node.activeSelf) n += c.Mesh.vertexCount + (c.StockMesh != null ? c.StockMesh.vertexCount : 0); return n; } }

        public void Initialize(Transform mapRoot, R26BuilderScene boundScene)
        {
            if (mapRoot == null || boundScene == null) throw new ArgumentNullException("mapRoot");
            if (root != null) throw new InvalidOperationException("Builder world already initialized");
            root = new GameObject("R26 builder pieces").transform; root.SetParent(mapRoot, false); root.gameObject.SetActive(false);
            surface = Create("R26BuilderSurface", "R26 builder surface");
            // Menu thumbnails sit in front of an always-on-top panel, so they must draw after it.
            thumbnailMaterial = new Material(surface) { name = "R26 builder menu thumbnail", hideFlags = HideFlags.DontSave, renderQueue = 4110 }; thumbnailMaterial.SetFloat("_GridStrength", 0);
            ghostMaterial = Create("R26BuilderGhost", "R26 builder ghost"); gridMaterial = Create("R26BuilderGrid", "R26 builder grid");
            lineMaterial = Create("R23VrUi", "R26 builder lines"); lineMaterial.renderQueue = 4099;
            block = new MaterialPropertyBlock();
            ghost = new GameObject("R26 builder placement preview"); ghost.transform.SetParent(root, false); ghost.layer = 2;
            ghostFilter = ghost.AddComponent<MeshFilter>(); ghostRenderer = ghost.AddComponent<MeshRenderer>(); ghostRenderer.sharedMaterial = ghostMaterial;
            ghostRenderer.shadowCastingMode = ShadowCastingMode.Off; ghostRenderer.receiveShadows = false; ghost.SetActive(false);
            var gridNode = GameObject.CreatePrimitive(PrimitiveType.Quad); gridNode.name = "R26 builder snap grid"; gridNode.layer = 2;
            var gridCollider = gridNode.GetComponent<Collider>(); if (gridCollider != null) Destroy(gridCollider);
            grid = gridNode.transform; grid.SetParent(root, false); grid.localRotation = Quaternion.Euler(90, 0, 0);
            var gridRenderer = gridNode.GetComponent<MeshRenderer>(); gridRenderer.sharedMaterial = gridMaterial; gridRenderer.shadowCastingMode = ShadowCastingMode.Off; gridRenderer.receiveShadows = false; gridNode.SetActive(false);
            hoverOutline = NewOutline("R26 builder hover outline"); hoverId = 0;
            scaleGizmo = new R26BuilderScaleGizmo(root);
            scene = boundScene; scene.Added += OnAdded; scene.Changed += OnChanged; scene.Removed += OnRemoved; scene.Reset += OnReset; OnReset();
        }
        static Material Create(string shaderResource, string name)
        {
            var shader = Resources.Load<Shader>(shaderResource); if (shader == null) throw new InvalidOperationException("Builder shader resource missing: " + shaderResource);
            return new Material(shader) { name = name, hideFlags = HideFlags.DontSave };
        }

        public void SetMode(R26BuilderWorldMode value)
        {
            if (root == null || mode == value) return; mode = value;
            root.gameObject.SetActive(mode != R26BuilderWorldMode.Hidden);
            foreach (var view in views.Values) { ApplyNodeState(view); if (view.HasCell && R242Stock.Piece(view.Piece.stock)?.Marker == true) { chunks[view.Cell].Dirty = true; anyDirty = true; } }
            if (mode != R26BuilderWorldMode.Edit) { HideGhost(); HideGrid(); HideScaleGizmo(); SetOutlines(null, 0, Color.white, Color.white); foreach (var view in views.Values) view.Live = false; liveCount = 0; foreach (var marker in markers) marker.SetActive(false); }
            if (mode != R26BuilderWorldMode.Hidden) Physics.SyncTransforms();
        }
        void ApplyNodeState(View view) { if (view.Node == null) return;
            var marker = R242Stock.Piece(view.Piece.stock);
            bool edit = mode == R26BuilderWorldMode.Edit;
            view.Node.SetActive(edit || (view.Shared != null || !view.Piece.ghost) && (marker == null || marker.team == 0));
            if (view.Collider != null) view.Collider.enabled = edit || !view.Piece.ghost;
            if (marker != null && marker.trigger && view.Collider != null) view.Collider.isTrigger = !edit; }

        internal R26PaintTarget PaintTarget(int id) { return views.TryGetValue(id,out var v) ? new R26PaintTarget(v.Node.transform,R242Stock.Template(v.Piece).Mesh,v.Piece) : null; }
        public bool TryOwner(Collider collider, out int id) { id = 0; return collider != null && owners.TryGetValue(collider, out id); }

        // ---- scene events ----
        void OnReset()
        {
            foreach (var view in views.Values) if (view.Node != null) { view.Node.SetActive(false); Destroy(view.Node); }
            views.Clear(); owners.Clear(); liveCount = 0;
            foreach (var chunk in chunks.Values) { chunk.Ids.Clear(); chunk.Dirty = true; }
            anyDirty = true;
            foreach (var piece in scene.Pieces) OnAdded(piece);
            foreach (var piece in scene.Pieces) OnChanged(piece);
        }
        void OnAdded(R26BuilderPiece piece)
        {
            if (views.ContainsKey(piece.id)) return;
            var view = new View { Piece = piece, Node = new GameObject("R26 builder piece " + piece.id) };
            view.Node.layer = PieceLayer; view.Node.transform.SetParent(root, false); views[piece.id] = view;
        }
        void OnChanged(R26BuilderPiece piece)
        {
            View view; if (!views.TryGetValue(piece.id, out view)) return;
            view.Piece = piece;
            R26PaintLayer.Bind(view.Node, R242Stock.Template(piece).Mesh, null, piece.paint);
            // A drag commits every frame; a piece that did not actually change costs nothing.
            if (view.Baked != null && view.Baked.SameAs(piece)) return;
            if (view.Baked == null) view.Baked = piece.Clone(); else CopyInto(view.Baked, piece);
            if (view.Shape != piece.shape || view.Stock != piece.stock)
            {
                if (view.Collider != null) { owners.Remove(view.Collider); view.Collider.enabled=false; Destroy(view.Collider); }
                if (piece.Shape == R26BuilderShape.Cube && R242Stock.Piece(piece.stock)?.model != true) view.Collider = view.Node.AddComponent<BoxCollider>();
                else { var hull = view.Node.AddComponent<MeshCollider>(); hull.convex = R242Stock.Piece(piece.stock) == null; hull.sharedMesh = R242Stock.Template(piece).Collision; view.Collider = hull; }
                owners[view.Collider] = piece.id; view.Shape = piece.shape; view.Stock = piece.stock;
            }
            if (R242StockInstance.ShouldShare(piece))
            {
                if (view.Shared == null) { var child = new GameObject("Stock model"); child.transform.SetParent(view.Node.transform,false); view.Shared=child.AddComponent<R242StockInstance>(); }
                view.Shared.Bind(piece);
            }
            else if(view.Shared!=null){Destroy(view.Shared.gameObject);view.Shared=null;}
            var t = view.Node.transform; t.localPosition = piece.Position; t.localRotation = piece.Rotation; t.localScale = piece.Size; ApplyNodeState(view);
            long cell = Cell(piece.Position);
            if (!view.HasCell || view.Cell != cell)
            {
                if (view.HasCell) { Chunk old; if (chunks.TryGetValue(view.Cell, out old)) { old.Ids.Remove(piece.id); old.Dirty = true; anyDirty = true; } }
                var chunk = ChunkAt(cell); chunk.Ids.Add(piece.id); view.Cell = cell; view.HasCell = true;
            }
            chunks[view.Cell].Dirty = true; anyDirty = true;
        }
        static void CopyInto(R26BuilderPiece to, R26BuilderPiece from)
        {
            to.stock = from.stock; to.stockMaterial = from.stockMaterial; to.paint = from.paint; to.id = from.id; to.shape = from.shape; to.color = from.color; to.finish = from.finish; to.group = from.group; to.ghost = from.ghost;
            to.px = from.px; to.py = from.py; to.pz = from.pz; to.qx = from.qx; to.qy = from.qy; to.qz = from.qz; to.qw = from.qw; to.sx = from.sx; to.sy = from.sy; to.sz = from.sz;
        }
        void OnRemoved(int id)
        {
            View view; if (!views.TryGetValue(id, out view)) return;
            if (view.Collider != null) owners.Remove(view.Collider);
            if (view.Node != null) { view.Node.SetActive(false); Destroy(view.Node); } if (view.Live) liveCount--;
            if (view.HasCell) { Chunk chunk; if (chunks.TryGetValue(view.Cell, out chunk)) { chunk.Ids.Remove(id); chunk.Dirty = true; anyDirty = true; } }
            views.Remove(id);
        }

        // ---- baked chunks ----
        static long Cell(Vector3 p) { long x = Mathf.FloorToInt(p.x / CellSize), z = Mathf.FloorToInt(p.z / CellSize); return (x << 32) ^ (z & 0xffffffffL); }
        Chunk ChunkAt(long key)
        {
            Chunk chunk; if (chunks.TryGetValue(key, out chunk)) return chunk;
            int x = (int)(key >> 32), z = (int)(key & 0xffffffffL);
            chunk = new Chunk { Origin = new Vector3(x * CellSize, 0, z * CellSize), Node = new GameObject("R26 builder chunk " + x + "," + z), Mesh = new Mesh { name = "R26 builder chunk", hideFlags = HideFlags.DontSave } };
            chunk.Node.layer = PieceLayer; chunk.Node.transform.SetParent(root, false); chunk.Node.transform.localPosition = chunk.Origin; chunk.Mesh.MarkDynamic();
            chunk.Filter = chunk.Node.AddComponent<MeshFilter>(); chunk.Filter.sharedMesh = chunk.Mesh;
            var renderer = chunk.Node.AddComponent<MeshRenderer>(); renderer.sharedMaterial = surface; renderer.shadowCastingMode = ShadowCastingMode.On; renderer.receiveShadows = true;
            chunk.Node.SetActive(false); chunks[key] = chunk; return chunk;
        }
        void Rebuild(Chunk chunk)
        {
            chunk.Dirty = false; bufferVertices.Clear(); bufferNormals.Clear(); bufferColors.Clear(); bufferUv.Clear(); bufferTriangles.Clear();
            stockBatch.Clear();
            foreach (int id in chunk.Ids)
            {
                if (!views.TryGetValue(id, out var view)) continue;
                var p = view.Piece;
                if (p.stock == 0 && p.stockMaterial == 0) R26BuilderMeshes.Append(p, chunk.Origin, bufferVertices, bufferNormals, bufferColors, bufferUv, bufferTriangles);
                else if (view.Shared == null && (mode == R26BuilderWorldMode.Edit || R242Stock.Piece(p.stock)?.Marker != true)) stockBatch.Add(p, chunk.Origin);
            }
            if (stockBatch.VertexCount > 0)
            {
                if (chunk.StockMesh == null)
                {
                    var node = new GameObject("Stock surfaces"); node.transform.SetParent(chunk.Node.transform,false);
                    chunk.StockMesh = new Mesh { name="Builder stock cell", hideFlags=HideFlags.DontSave }; chunk.StockMesh.MarkDynamic();
                    node.AddComponent<MeshFilter>().sharedMesh = chunk.StockMesh; chunk.StockRenderer = node.AddComponent<MeshRenderer>();
                }
                stockBatch.Bake(chunk.StockMesh,chunk.StockRenderer,false); chunk.StockRenderer.enabled = true;
            }
            else if (chunk.StockMesh != null) { chunk.StockMesh.Clear(); chunk.StockRenderer.enabled = false; }
            chunk.Mesh.Clear();
            if (bufferVertices.Count == 0) { chunk.Node.SetActive(stockBatch.VertexCount > 0); return; }
            chunk.Mesh.indexFormat = bufferVertices.Count > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16;
            chunk.Mesh.SetVertices(bufferVertices); chunk.Mesh.SetNormals(bufferNormals); chunk.Mesh.SetColors(bufferColors); chunk.Mesh.SetUVs(0, bufferUv); chunk.Mesh.SetTriangles(bufferTriangles, 0, true);
            chunk.Node.SetActive(true);
        }
        readonly List<long> emptyCells = new List<long>();
        public void Flush()
        {
            if (scaleGizmo != null) scaleGizmo.RefreshView();
            if (!anyDirty) return; anyDirty = false; emptyCells.Clear();
            foreach (var entry in chunks) { if (entry.Value.Dirty) Rebuild(entry.Value); if (entry.Value.Ids.Count == 0) emptyCells.Add(entry.Key); }
            // Cells nothing lives in any more are released, so a long session does not keep every cell it ever touched.
            foreach (long key in emptyCells) { var chunk = chunks[key]; chunks.Remove(key); if (chunk.StockMesh != null) Destroy(chunk.StockMesh); if (chunk.Mesh != null) Destroy(chunk.Mesh); if (chunk.Node != null) Destroy(chunk.Node); }
        }

        // ---- pieces being dragged ----
        public void SetLive(IList<int> ids, bool live)
        {
            if (ids == null) return;
            foreach (int id in ids) { View view; if (views.TryGetValue(id, out view) && view.Live != live) { view.Live = live; liveCount += live ? 1 : -1; } }
        }
        public int LiveCount { get { return liveCount; } }

        // ---- placement preview, grid, outlines ----
        public void ShowGhost(R26BuilderPiece template, bool allowed)
        {
            if (template == null) { HideGhost(); return; }
            ghostFilter.sharedMesh = R242Stock.Template(template).Mesh;
            var t = ghost.transform; t.localPosition = template.Position; t.localRotation = template.Rotation; t.localScale = template.Size;
            Color color = allowed ? R26BuilderRules.PaletteColor(template.color) : new Color(.9f, .2f, .2f); color.a = .5f;
            ghostRenderer.GetPropertyBlock(block); block.SetColor(ColorId, color); ghostRenderer.SetPropertyBlock(block);
            if (!ghost.activeSelf) ghost.SetActive(true);
        }
        public void HideGhost() { if (ghost != null && ghost.activeSelf) ghost.SetActive(false); }
        // A horizontal grid at local height y, centred near the point the player is working at.
        public void ShowGrid(Vector3 localCentre, float step, Color color)
        {
            if (grid == null) return; float size = Mathf.Clamp(step * 48, 6, 40);
            grid.localPosition = localCentre + Vector3.up * .004f; grid.localScale = new Vector3(size, size, 1);
            gridMaterial.SetFloat(StepId, step); gridMaterial.SetVector(CentreId, root.TransformPoint(localCentre)); gridMaterial.SetFloat(RadiusId, size * .5f); gridMaterial.SetColor(ColorId, color);
            if (!grid.gameObject.activeSelf) grid.gameObject.SetActive(true);
        }
        public void HideGrid() { if (grid != null && grid.gameObject.activeSelf) grid.gameObject.SetActive(false); }
        public void ShowScaleGizmo(R26BuilderPiece piece, R26BuilderScaleTarget target, bool dragging, int direction1, int direction2 = 0)
        {
            if (scaleGizmo != null && piece != null) scaleGizmo.ShowScale(piece.Position, piece.Rotation, piece.Size, target, dragging, direction1, direction2);
        }
        public void ShowResizeGizmo(Vector3 center, Quaternion rotation, Vector3 halfExtents, bool dragging, int directionSign)
        {
            if (scaleGizmo != null) scaleGizmo.ShowResize(center, rotation, halfExtents, dragging, directionSign);
        }
        public void HideScaleGizmo() { if (scaleGizmo != null) scaleGizmo.Hide(); }

        // See-through player-sized figures where the base map spawns players, so a builder does not wall them in.
        public void SetSpawnMarkers(IList<Vector3> worldFeet, Color color)
        {
            int count = worldFeet == null ? 0 : worldFeet.Count; color.a = .3f;
            for (int i = 0; i < count; i++)
            {
                if (i >= markers.Count)
                {
                    var node = new GameObject("R26 builder spawn marker"); node.layer = 2; node.transform.SetParent(root, false);
                    node.AddComponent<MeshFilter>().sharedMesh = R26BuilderMeshes.Get(R26BuilderShape.Cylinder).Mesh; var renderer = node.AddComponent<MeshRenderer>(); renderer.sharedMaterial = ghostMaterial;
                    renderer.shadowCastingMode = ShadowCastingMode.Off; renderer.receiveShadows = false; markers.Add(node);
                }
                var marker = markers[i]; marker.transform.localPosition = root.InverseTransformPoint(worldFeet[i]) + Vector3.up * .875f; marker.transform.localScale = new Vector3(.5f, 1.75f, .5f);
                var body = marker.GetComponent<MeshRenderer>(); body.GetPropertyBlock(block); block.SetColor(ColorId, color); body.SetPropertyBlock(block); marker.SetActive(mode == R26BuilderWorldMode.Edit);
            }
            for (int i = count; i < markers.Count; i++) markers[i].SetActive(false);
        }

        LineRenderer NewOutline(string name)
        {
            var node = new GameObject(name); node.layer = 2; node.transform.SetParent(root, false);
            var line = node.AddComponent<LineRenderer>(); line.sharedMaterial = lineMaterial; line.useWorldSpace = true; line.positionCount = BoxPath.Length;
            line.startWidth = line.endWidth = .012f; line.numCornerVertices = 0; line.shadowCastingMode = ShadowCastingMode.Off; line.receiveShadows = false; line.sortingOrder = 120; line.enabled = false;
            return line;
        }
        // The selection (first 24 pieces) and the hovered piece get a box outline that is visible through geometry.
        public void SetOutlines(IList<int> selected, int hover, Color selectedColor, Color hoverColor)
        {
            outlineIds.Clear();
            if (selected != null) for (int i = 0; i < selected.Count && outlineIds.Count < MaxOutlines; i++) if (views.ContainsKey(selected[i])) outlineIds.Add(selected[i]);
            while (outlines.Count < outlineIds.Count) outlines.Add(NewOutline("R26 builder selection outline"));
            for (int i = 0; i < outlines.Count; i++)
            {
                bool on = i < outlineIds.Count; outlines[i].enabled = on;
                if (on) { outlines[i].startColor = outlines[i].endColor = selectedColor; Trace(outlines[i], views[outlineIds[i]].Piece, 0); }
            }
            hoverId = hover != 0 && views.ContainsKey(hover) ? hover : 0; hoverOutline.enabled = hoverId != 0;
            if (hoverId != 0) { hoverOutline.startColor = hoverOutline.endColor = hoverColor; Trace(hoverOutline, views[hoverId].Piece, .012f); }
        }
        void Trace(LineRenderer line, R26BuilderPiece piece, float grow)
        {
            Vector3 half = piece.Size * .5f + Vector3.one * grow; Quaternion rotation = piece.Rotation; Vector3 centre = piece.Position;
            for (int i = 0; i < 8; i++) corners[i] = root.TransformPoint(centre + rotation * new Vector3((i & 1) == 0 ? -half.x : half.x, (i & 2) == 0 ? -half.y : half.y, (i & 4) == 0 ? -half.z : half.z));
            for (int i = 0; i < BoxPath.Length; i++) line.SetPosition(i, corners[BoxPath[i]]);
            var mainCam = R26PhysicsScratch.MainCamera;
            float distance = mainCam == null ? 3 : Vector3.Distance(mainCam.transform.position, root.TransformPoint(centre));
            line.startWidth = line.endWidth = Mathf.Clamp(distance * .004f, .006f, .08f);
        }

        // A small display copy of a shape for menus (parented by the caller, destroyed with its parent).
        public GameObject MakeThumbnail(R26BuilderShape shape, int color, int finish, int layer)
        {
            var node = new GameObject("R26 builder shape thumbnail"); node.layer = layer;
            node.AddComponent<MeshFilter>().sharedMesh = R26BuilderMeshes.Get(shape).Mesh; var renderer = node.AddComponent<MeshRenderer>(); renderer.sharedMaterial = thumbnailMaterial;
            renderer.shadowCastingMode = ShadowCastingMode.Off; renderer.receiveShadows = false; renderer.sortingOrder = 40; Vector3 surfaceValues = R26BuilderRules.FinishSurface(finish);   // menu quads sort by order first, up to 30
            renderer.GetPropertyBlock(block); block.SetColor(BaseColorId, R26BuilderRules.PaletteColor(color)); block.SetVector(SurfaceId, new Vector4(surfaceValues.x, surfaceValues.y, surfaceValues.z, 0)); renderer.SetPropertyBlock(block);
            return node;
        }

        // A small display copy of a whole stamp, scaled to fit `fit` metres.
        public GameObject MakeStampThumbnail(IList<R26BuilderPiece> pieces, float fit, int layer)
        {
            var node = new GameObject("R26 builder stamp thumbnail"); node.layer = layer; if (pieces == null || pieces.Count == 0) return node;
            Vector3 min = Vector3.one * float.MaxValue, max = Vector3.one * float.MinValue;
            foreach (var p in pieces) { Vector3 half = p.WorldHalfExtents(); min = Vector3.Min(min, p.Position - half); max = Vector3.Max(max, p.Position + half); }
            Vector3 centre = (min + max) * .5f, size = max - min; float scale = fit / Mathf.Max(.01f, Mathf.Max(size.x, Mathf.Max(size.y, size.z)));
            for (int i = 0; i < pieces.Count && i < 48; i++)
            {
                var p = pieces[i]; var part = MakeThumbnail(p.Shape, p.color, p.finish, layer); part.transform.SetParent(node.transform, false);
                part.transform.localPosition = (p.Position - centre) * scale; part.transform.localRotation = p.Rotation; part.transform.localScale = p.Size * scale;
            }
            return node;
        }

        void LateUpdate()
        {
            if (root == null || mode == R26BuilderWorldMode.Hidden) return;
            // Dragging a very large selection re-bakes every third frame; the outlines still follow every frame.
            if (liveCount <= 80 || Time.frameCount % 3 == 0) Flush();
            if (mode != R26BuilderWorldMode.Edit) return;
            for (int i = 0; i < outlineIds.Count; i++) { View view; if (views.TryGetValue(outlineIds[i], out view)) Trace(outlines[i], view.Piece, 0); else outlines[i].enabled = false; }
            if (hoverId != 0) { View view; if (views.TryGetValue(hoverId, out view)) Trace(hoverOutline, view.Piece, .012f); else { hoverOutline.enabled = false; hoverId = 0; } }
            if (scaleGizmo != null) scaleGizmo.RefreshView();
        }
        void OnDestroy()
        {
            if (scene != null) { scene.Added -= OnAdded; scene.Changed -= OnChanged; scene.Removed -= OnRemoved; scene.Reset -= OnReset; }
            if (scaleGizmo != null) scaleGizmo.Dispose();
            foreach (var chunk in chunks.Values) { if (chunk.StockMesh != null) Destroy(chunk.StockMesh); if (chunk.Mesh != null) Destroy(chunk.Mesh); }
            foreach (var material in new[] { surface, thumbnailMaterial, ghostMaterial, lineMaterial, gridMaterial }) if (material != null) Destroy(material);
            if (root != null) Destroy(root.gameObject);
        }
    }
}
#endif
