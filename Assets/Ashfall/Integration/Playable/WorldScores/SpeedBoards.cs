#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.UI.Zine;
using Ashfall.Integration.Playable.World;
using TMPro;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Ashfall.Integration.Playable.WorldScores
{
    /// <summary>
    /// The boards of an arena (0.3.0), printed like everything else: your side pulls against theirs and the tear between them moves toward
    /// whoever is losing; free-for-all is a pile of torn strips; a night counts its waves on the moon. One canvas, painted once a second and
    /// only when something on it changed, shared by every board of the map.
    /// </summary>
    public sealed class SpeedBoards : MonoBehaviour
    {
        const int CanvasLayer = 30, Tall = 512, Side = 3, Strips = 4, Lives = 6;
        const float Units = 10f;

        R23PlayableMap map; Func<R24WorldScoreState> read; Func<bool> show;
        string bound; R27ForgeGameplay boundPlay; Transform faceRoot, canvas; Camera eye; RenderTexture texture; Material face, back; MeshRenderer backQuad;
        readonly List<Mesh> meshes = new List<Mesh>(); float aspect, next, lead = .5f, leadShown = -1f; string painted; bool again;

        public string Failure { get; private set; }
        public int FaceCount { get; private set; }
        public int Paintings { get; private set; }
        public RenderTexture Canvas { get { return texture; } }
        public string BoundMap { get { return bound; } }
        public bool Visible { get { return faceRoot != null && faceRoot.gameObject.activeSelf; } }

        public void Initialize(R23PlayableMap actualMap, Func<R24WorldScoreState> state, Func<bool> visible)
        {
            if (map != null || actualMap == null || state == null || visible == null) throw new ArgumentException();
            map = actualMap; read = state; show = visible;
        }

        void Update()
        {
            if (map == null || Failure != null) return;
            try { Present(); }
            catch (Exception e) { Failure = e.Message; Clear(); Debug.LogError("SPEED boards failed: " + e); }
        }

        void Present()
        {
            if (!map.IsLoaded) { if (faceRoot != null) faceRoot.gameObject.SetActive(false); return; }
            if (bound != map.MapId || boundPlay != map.ForgeGameplay) Bind();
            if (faceRoot == null) return;
            bool on = show(); if (faceRoot.gameObject.activeSelf != on) faceRoot.gameObject.SetActive(on);
            if (!on || Time.unscaledTime < next) return;
            next = Time.unscaledTime + 1f; Paint();
        }

        // ---------------------------------------------------------------- the boards on the map
        void Bind()
        {
            Clear(); bound = map.MapId; boundPlay = map.ForgeGameplay;
            var boards = map.ForgeGameplay == null ? null : map.ForgeGameplay.scoreboards; if (boards == null || boards.Length == 0) return;
            var shapes = new List<float>(); foreach (var b in boards) shapes.Add(b.width / b.height); shapes.Sort();
            aspect = Mathf.Clamp(shapes[shapes.Count / 2], 2f, 4.6f);
            Build(map.MapId);
            faceRoot = new GameObject("Boards").transform; faceRoot.SetParent(map.transform, false);
            for (int i = 0; i < boards.Length; i++)
            {
                var b = boards[i]; var turn = Quaternion.Euler(0, b.yaw, 0); var c = new Vector3(b.center[0], b.center[1], b.center[2]);
                // Facing local +Z, the viewer's right is the frame's local -X.
                Vector3 r = turn * Vector3.left * (b.width * .5f), u = Vector3.up * (b.height * .5f); float shape = b.width / b.height;
                var m = new Mesh { name = "Board " + (i + 1), vertices = new[] { c - r + u, c - r - u, c + r - u, c + r + u }, uv = new[] { new Vector2(0, 1), new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1) }, uv2 = new[] { new Vector2(shape, b.height), new Vector2(shape, b.height), new Vector2(shape, b.height), new Vector2(shape, b.height) }, triangles = new[] { 0, 2, 1, 0, 3, 2 } };
                m.RecalculateBounds(); meshes.Add(m); TornMesh.Attach(faceRoot, m.name, m, face);
            }
            FaceCount = boards.Length; next = 0f; painted = null;
        }

        void Clear()
        {
            if (faceRoot != null) Destroy(faceRoot.gameObject); faceRoot = null; FaceCount = 0; foreach (var m in meshes) if (m != null) Destroy(m); meshes.Clear();
            if (canvas != null) Destroy(canvas.gameObject); canvas = null; eye = null; versus = null; list = null; night = null; idle = null; ticket = null;
            if (texture != null) { texture.Release(); Destroy(texture); } texture = null; if (face != null) Destroy(face); if (back != null) Destroy(back); face = null; back = null;
        }
        void OnDestroy() { Clear(); }

        /// <summary>For pictures only: the canvas alone, for a board of this shape in this map's ink.</summary>
        public RenderTexture Preview(string mapId, float shape, R24WorldScoreState state)
        {
            if (canvas == null) { aspect = Mathf.Clamp(shape, 2f, 4.6f); Build(mapId); }
            read = () => state; painted = null; Paint(); painted = null; Paint(); return texture;
        }

        // ---------------------------------------------------------------- the canvas: one unit tall, aspect units wide, origin at the lower left
        sealed class Row { public Transform Root; public TextMeshPro Name, Score; public MeshRenderer Paper; }
        Transform versus, list, night, idle, ticket;
        TextMeshPro mode, clock, foot, usTitle, themTitle, us, them, wave, waveWord, left, leftWord, idleBig, idleSmall;
        readonly Row[] usRows = new Row[Side], themRows = new Row[Side], strips = new Row[Strips]; readonly MeshFilter[] hearts = new MeshFilter[Lives];
        float tagX, tagW;

        void Build(string mapId)
        {
            var faceShader = Resources.Load<Shader>("SpeedBoard"); var backShader = Resources.Load<Shader>("SpeedBoardBack"); if (faceShader == null || backShader == null) throw new InvalidOperationException("board shaders missing");
            texture = new RenderTexture(Mathf.RoundToInt(Tall * Mathf.Min(aspect, 4f)), Mathf.RoundToInt(Tall * Mathf.Min(1f, 4f / aspect)), 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Default) { name = "Boards", useMipMap = true, autoGenerateMips = true, filterMode = FilterMode.Trilinear, anisoLevel = 4, antiAliasing = 4 }; texture.Create();
            Color ink = Speed.SpeedPlayEdge.InkOf(mapId);
            face = new Material(faceShader) { name = "Board" }; face.mainTexture = texture; face.SetFloat("_Aspect", aspect); face.SetColor("_Ink", ink);
            back = new Material(backShader) { name = "Board back" }; back.SetFloat("_Aspect", aspect); back.SetColor("_Ink", ink); back.SetColor("_Us", ZineTheme.Crew); back.SetColor("_Them", ZineTheme.Enemy);

            canvas = new GameObject("Board canvas") { layer = CanvasLayer }.transform; canvas.SetParent(transform, false); canvas.position = new Vector3(0, -20000, 0); canvas.localScale = Vector3.one * Units;
            var cam = new GameObject("Board camera"); cam.transform.SetParent(canvas, false); cam.transform.localPosition = new Vector3(aspect * .5f, .5f, -2f);
            eye = cam.AddComponent<Camera>(); eye.enabled = false; eye.orthographic = true; eye.orthographicSize = Units * .5f; eye.aspect = aspect; eye.nearClipPlane = .1f; eye.farClipPlane = 60f; eye.cullingMask = 1 << CanvasLayer;
            eye.clearFlags = CameraClearFlags.SolidColor; eye.backgroundColor = ZineTheme.Toner; eye.allowHDR = false; eye.allowMSAA = true; eye.targetTexture = texture;
            var data = eye.GetUniversalAdditionalCameraData(); data.allowXRRendering = false; data.renderShadows = false; data.renderPostProcessing = false;

            var sheet = new Mesh { name = "Board back", vertices = new[] { new Vector3(0, 0), new Vector3(0, 1), new Vector3(aspect, 1), new Vector3(aspect, 0) }, uv = new[] { new Vector2(0, 0), new Vector2(0, 1), new Vector2(1, 1), new Vector2(1, 0) }, triangles = new[] { 0, 1, 2, 0, 2, 3 } }; sheet.RecalculateBounds(); meshes.Add(sheet);
            backQuad = TornMesh.Attach(canvas, "Back", sheet, back, .5f);

            // The tag with the clock: a torn sheet on tape, a little crooked.
            tagW = .72f; ticket = Group("Tag"); ticket.localRotation = Quaternion.Euler(0, 0, 1.6f);
            TornMesh.Sheet(ticket, "Tag paper", new Vector2(tagW, .56f), 41, ZineEdge.Torn, ZineTheme.PaperShown, ZineMaterials.World, .014f);
            var strap = TornMesh.Sheet(ticket, "Tag tape", new Vector2(tagW * 1.06f, .15f), 17, ZineEdge.Tape, ZineTheme.Toner, ZineMaterials.World, 0f); strap.transform.localPosition = new Vector3(0, .235f, -.01f); strap.transform.localRotation = Quaternion.Euler(0, 0, -2.4f);
            mode = Say(strap.transform, "Mode", ZineFont.Anton, .068f, 0, 0, tagW * 1.0f, TextAlignmentOptions.Center, ZineTheme.PaperShown);
            clock = Say(ticket, "Clock", ZineFont.Anton, .205f, 0, .005f, tagW, TextAlignmentOptions.Center, ZineTheme.Toner);
            foot = Say(ticket, "Foot", ZineFont.BarlowBold, .056f, 0, -.195f, tagW * .96f, TextAlignmentOptions.Center, ZineTheme.Toner);

            versus = Group("Versus"); bool names = aspect >= 3.36f;
            usTitle = Say(versus, "Us", ZineFont.Anton, .082f, 0, .865f, 1f, TextAlignmentOptions.Center, ZineTheme.Toner); usTitle.text = "YOUR SIDE";
            themTitle = Say(versus, "Them", ZineFont.Anton, .082f, 0, .865f, 1f, TextAlignmentOptions.Center, ZineTheme.Toner); themTitle.text = aspect >= 2.4f ? "THE OTHER SIDE" : "THEM";
            us = Say(versus, "Us score", ZineFont.Anton, .5f, 0, .43f, 1.2f, TextAlignmentOptions.Center, ZineTheme.Toner); them = Say(versus, "Them score", ZineFont.Anton, .5f, 0, .43f, 1.2f, TextAlignmentOptions.Center, ZineTheme.Toner);
            float col = Mathf.Min(.86f, aspect * .5f - tagW * .5f - .72f);
            if (names) for (int i = 0; i < Side; i++) { usRows[i] = Strip(versus, "Us " + i, col, .15f, 60 + i, .078f); themRows[i] = Strip(versus, "Them " + i, col, .15f, 70 + i, .078f); usRows[i].Root.localPosition = new Vector3(.06f + col * .5f, .70f - i * .2f, -.05f); themRows[i].Root.localPosition = new Vector3(aspect - .06f - col * .5f, .70f - i * .2f, -.05f); }
            else { Array.Clear(usRows, 0, Side); Array.Clear(themRows, 0, Side); }

            list = Group("List"); float x0 = tagW + .2f, w = aspect - x0 - .08f;
            for (int i = 0; i < Strips; i++) { bool first = i == 0; strips[i] = Strip(list, "Strip " + i, w - i * .05f, first ? .27f : .185f, 80 + i, first ? .15f : .098f, first ? ZineTheme.Gold : (Color?)null); strips[i].Root.localPosition = new Vector3(x0 + (w - i * .05f) * .5f, first ? .83f : .595f - (i - 1) * .215f, -.05f - i * .01f); strips[i].Root.localRotation = Quaternion.Euler(0, 0, first ? .7f : i % 2 == 0 ? .5f : -.6f); }

            night = Group("Night"); // the moon itself is painted by the back
            waveWord = Say(night, "Wave word", ZineFont.Anton, .1f, .52f, .775f, .8f, TextAlignmentOptions.Center, ZineTheme.Toner); wave = Say(night, "Wave", ZineFont.Anton, .42f, .52f, .43f, .95f, TextAlignmentOptions.Center, ZineTheme.Toner);
            float right = 1.08f, room = aspect - right - .08f;
            left = Say(night, "Left", ZineFont.Anton, .3f, right + room * .5f, .66f, room, TextAlignmentOptions.Center, ZineTheme.Gold); leftWord = Say(night, "Left word", ZineFont.Anton, .09f, right + room * .5f, .40f, room, TextAlignmentOptions.Center, ZineTheme.PaperShown);
            for (int i = 0; i < Lives; i++) { hearts[i] = TornMesh.Attach(night, "Life " + i, ZineHudBand.Heart(.15f, ZineTheme.Pink), ZineMaterials.World, -.05f).GetComponent<MeshFilter>(); hearts[i].transform.localPosition = new Vector3(0, .17f, -.05f); }

            idle = Group("Idle"); idleBig = Say(idle, "Big", ZineFont.Anton, .34f, aspect * .5f, .56f, aspect * .96f, TextAlignmentOptions.Center, ZineTheme.PaperShown); idleSmall = Say(idle, "Small", ZineFont.Marker, .085f, aspect * .5f, .17f, aspect * .9f, TextAlignmentOptions.Center, ZineTheme.Gold);
            painted = null; leadShown = -1f;
        }

        Transform Group(string name) { var t = new GameObject(name) { layer = CanvasLayer }.transform; t.SetParent(canvas, false); t.localPosition = Vector3.zero; return t; }

        // Text by its capital height in board heights, centered on (x, y) in a box of the given width.
        static TextMeshPro Say(Transform parent, string name, ZineFont font, float cap, float x, float y, float width, TextAlignmentOptions align, Color color)
        {
            var t = ZineText.Create(parent, name, "", font, 1f, 1f, color, width, align, false, cap * 2.4f); t.fontSize = cap / (.1f * ZineFonts.CapRatio(t.font)); t.overflowMode = TextOverflowModes.Overflow; t.transform.localPosition = new Vector3(x, y, -.06f); return t;
        }

        static Row Strip(Transform parent, string name, float width, float height, int seed, float cap, Color? paper = null)
        {
            var g = new GameObject(name) { layer = CanvasLayer }.transform; g.SetParent(parent, false); var row = new Row { Root = g };
            row.Paper = TornMesh.Sheet(g, "Paper", new Vector2(width, height), seed, ZineEdge.Torn, paper ?? ZineTheme.PaperShown, ZineMaterials.World, .01f);
            row.Name = Say(g, "Name", ZineFont.BarlowBold, cap, -width * .13f, 0, width * .66f, TextAlignmentOptions.Left, ZineTheme.Toner); row.Name.overflowMode = TextOverflowModes.Ellipsis;
            row.Score = Say(g, "Score", ZineFont.Anton, cap * 1.12f, width * .33f, 0, width * .26f, TextAlignmentOptions.Right, ZineTheme.Toner);
            return row;
        }

        // ---------------------------------------------------------------- painting
        void Paint()
        {
            var s = read(); if (s == null || eye == null) return;
            bool on = s.Active, waves = on && s.Waves, teams = on && !waves && s.Teams == 2, rows = on && !waves && !teams;
            versus.gameObject.SetActive(teams); list.gameObject.SetActive(rows); night.gameObject.SetActive(waves); idle.gameObject.SetActive(!on); ticket.gameObject.SetActive(teams || rows);
            again = false;
            if (teams) Versus(s); else if (rows) List(s); else if (waves) Night(s); else Idle(s);
            if (teams || rows)
            {
                bool over = s.Stage == "results"; Set(mode, Fit(s.Title ?? "MATCH", 16)); Set(clock, over ? "OVER" : s.TimeUnlimited ? "NO CLOCK" : s.Seconds / 60 + ":" + (s.Seconds % 60).ToString("00"));
                Shrink(clock, tagW * .92f, .205f); Shrink(mode, tagW * .98f, .068f); Color hurry = !over && !s.TimeUnlimited && s.Seconds <= 30 && s.Stage == "match" ? ZineTheme.Enemy : ZineTheme.Toner; if (clock.color != hurry) { clock.color = hurry; again = true; }
                Set(foot, s.TeamRevive ? "LAST SIDE STANDING" : s.ScoreUnlimited ? "MOST KILLS WINS" : "FIRST TO " + s.Cap);
                tagX = teams ? aspect * .5f : .1f + tagW * .5f; ticket.localPosition = new Vector3(tagX, .47f, -.2f);
            }
            float kind = teams ? 1f : waves ? 2f : 0f; if (back.GetFloat("_Kind") != kind) { back.SetFloat("_Kind", kind); again = true; }
            if (teams && Mathf.Abs(lead - leadShown) > .004f) { leadShown = lead; back.SetFloat("_Lead", lead); again = true; }
            if (!again && painted != null) return;
            painted = "yes"; Paintings++; eye.Render();
        }

        void Set(TextMeshPro t, string value) { if (t.text == value) return; t.text = value; again = true; }

        // Long numbers and names get smaller instead of leaving the board.
        static void Shrink(TextMeshPro t, float width, float cap)
        {
            float full = cap / (.1f * ZineFonts.CapRatio(t.font)); t.fontSize = full; float w = t.GetPreferredValues(t.text).x; if (w > width) t.fontSize = full * width / w;
        }
        static string Fit(string s, int most) { return s.Length <= most ? s : s.Substring(0, most); }

        void Versus(R24WorldScoreState s)
        {
            int mine = s.OwnTeam, a = 0, b = 0; foreach (var r in s.Rows) if (r.Team == mine) a = r.Score ?? 0; else b = r.Score ?? 0;
            Set(us, a.ToString()); Set(them, b.ToString());
            float span = s.TeamRevive || s.ScoreUnlimited ? Mathf.Max(6f, a + b) : Mathf.Max(8f, s.Cap); lead = .5f + Mathf.Clamp((a - b) / span * .55f, -1f, 1f) * Mathf.Min(.13f, .055f * (aspect - 1.4f));
            // Each side owns the space between the edge (or its names) and the clock.
            bool names = usRows[0] != null; float col = names ? .06f + ((RectWidth(usRows[0]))) : .02f, half = aspect * .5f - tagW * .5f - .03f, room = half - col, x = col + room * .5f;
            Place(us, x); Place(usTitle, x); Place(them, aspect - x); Place(themTitle, aspect - x); Shrink(us, room * .92f, .5f); Shrink(them, room * .92f, .5f); Shrink(usTitle, room * .96f, .082f); Shrink(themTitle, room * .96f, .082f);
            if (!names) return; int ia = 0, ib = 0;
            foreach (var p in s.Players)
            {
                if (p.Life == "spectator") continue; bool my = p.Team == mine; int i = my ? ia : ib; if (i >= Side) continue; Fill((my ? usRows : themRows)[i], p, p.Id == s.OwnId, p.Life == "eliminated"); if (my) ia++; else ib++;
            }
            for (; ia < Side; ia++) Empty(usRows[ia]); for (; ib < Side; ib++) Empty(themRows[ib]);
        }
        static float RectWidth(Row row) { return row.Name.rectTransform.sizeDelta.x / .66f; }
        void Place(TextMeshPro t, float x) { var p = t.transform.localPosition; if (Mathf.Abs(p.x - x) < .001f) return; p.x = x; t.transform.localPosition = p; again = true; }

        void Fill(Row row, R24WorldScoreRow p, bool you, bool gone)
        {
            if (!row.Root.gameObject.activeSelf) { row.Root.gameObject.SetActive(true); again = true; }
            Set(row.Name, (you ? "YOU" : String.IsNullOrEmpty(p.Name) ? "PLAYER" : p.Name).ToUpperInvariant()); Set(row.Score, (p.Kills ?? 0).ToString());
            Color c = gone ? ZineTheme.Faded : you ? new Color(.78f, 0f, .36f) : ZineTheme.Toner; if (row.Name.color != c) { row.Name.color = c; again = true; }
        }
        void Empty(Row row) { if (row != null && row.Root.gameObject.activeSelf) { row.Root.gameObject.SetActive(false); again = true; } }

        void List(R24WorldScoreState s)
        {
            // The top four; when you are further down, the last strip is yours.
            int own = -1; for (int i = 0; i < s.Players.Length; i++) if (s.Players[i].Id == s.OwnId) own = i;
            for (int i = 0; i < Strips; i++)
            {
                int at = i == Strips - 1 && own >= Strips ? own : i; if (at >= s.Players.Length) { Empty(strips[i]); continue; }
                var p = s.Players[at]; Fill(strips[i], p, at == own, false); Set(strips[i].Name, (at + 1) + "  " + strips[i].Name.text); Set(strips[i].Score, (p.Score ?? p.Kills ?? 0).ToString());
            }
        }

        void Night(R24WorldScoreState s)
        {
            bool calm = s.WaveInBreather; Set(waveWord, "WAVE"); Set(wave, Math.Max(1, s.WaveNumber).ToString()); Shrink(wave, .62f, .42f);
            Set(left, calm ? s.WaveBreatherSeconds.ToString() : s.WaveBotsAlive.ToString()); Set(leftWord, calm ? "SECONDS TO BREATHE" : s.WaveBotsAlive == 1 ? "LEFT. ONLY ONE." : "STILL OUT THERE"); Shrink(leftWord, aspect - 1.2f, .09f);
            int most = Mathf.Clamp(s.WaveMaxLives, 1, Lives); float step = .19f, x = 1.08f + (aspect - 1.16f) * .5f - (most - 1) * step * .5f;
            for (int i = 0; i < Lives; i++)
            {
                bool on = i < most; if (hearts[i].gameObject.activeSelf != on) { hearts[i].gameObject.SetActive(on); again = true; } if (!on) continue;
                hearts[i].transform.localPosition = new Vector3(x + i * step, .17f, -.05f); var m = ZineHudBand.Heart(.15f, i >= s.WaveLives ? ZineTheme.Faded : s.WaveLives == 1 ? ZineTheme.Enemy : ZineTheme.Pink); if (hearts[i].sharedMesh != m) { hearts[i].sharedMesh = m; again = true; }
            }
        }

        void Idle(R24WorldScoreState s)
        {
            // After a round the room's list stays up with the best of it; an empty arena just says what this is.
            string best = s.Players.Length > 0 && (s.Players[0].Kills ?? 0) > 0 ? s.Players[0].Name : null;
            Set(idleBig, best != null ? best.ToUpperInvariant() : "WARP SPEED VR"); Set(idleSmall, best != null ? "took the last one with " + s.Players[0].Kills : "somebody start something"); Shrink(idleBig, aspect * .9f, .34f);
        }
    }
}
#endif
