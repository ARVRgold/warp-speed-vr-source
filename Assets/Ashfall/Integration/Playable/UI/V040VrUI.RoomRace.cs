#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Globalization;
using Ashfall.Integration.Playable.Input;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// Racing with friends, on the wall of the room (0.4.0). While a race runs without you, its card hangs where the flyer was: the
    /// track's map with everybody on it, and who is where. When it is over the same place shows the result, and the host starts
    /// the next one from there with one tap. And the page that says so when the host has closed the room.
    /// </summary>
    public sealed partial class R23VrUI
    {
        bool RaceCardUp { get { return InRoomUi && room.Stage == R26RoomStage.Lobby && !TapeCardUp && SpeedRoomRaces.OnTheWall != null; } }
        string RaceCardKey { get { var r = RaceCardUp ? SpeedRoomRaces.OnTheWall : null; return (r == null ? "-" : r.Id + (r.Ended ? "over" : "on")) + "/" + SpeedRoomRaces.Stamp; } }

        /// <summary>A race of the room began, ended or was put away, or somebody said which tracks they have.</summary>
        internal void RoomRaceChanged() { if (Page == R23UiPage.Ready && InRoomUi && room.Stage == R26RoomStage.Lobby && (!RoomSheetOpen || wallView == WallView.Records)) Build(); }

        void BuildRaceCard(Transform wall, float left, float width, float height)
        {
            var race = SpeedRoomRaces.OnTheWall; var size = new Vector2(width, height); var course = SkyjackCourses.Find(race.Track);
            var p = Poster("Room race card", new Vector3(left + width * .5f, height * .5f, 0), size, ZineTheme.PaperShown, 401);
            if (race.Ended) RaceResultCard(p, size, race, course); else RaceWatchCard(p, size, race, course);
        }
        static string RaceTitle(R28EncoreRace race, SkyjackCourse course) { return course != null ? course.Title : race.Track.Replace('-', ' ').ToUpperInvariant(); }
        static Color RacerInk(R28EncoreSlot s) { return s.Human ? SkyjackRun.PilotInk(s.Look) : SkyjackRacers.BandInk(s.Look); }
        static string RacerName(R28EncoreRace race, int slot) { return slot == race.OwnSlot ? "YOU" : SpeedRoom.Clean(race[slot].Name, 14).ToUpperInvariant(); }
        /// <summary>The name, and its first word for places it is too long for.</summary>
        static string[] CallNames(R28EncoreRace race, int slot, string after = "") { string n = RacerName(race, slot); int gap = n.IndexOf(' '); return gap > 0 ? new[] { n + after, n.Substring(0, gap) + after } : new[] { n + after }; }
        /// <summary>The winner in as many words as the poster has room for. A first name of ten letters or more stands alone; set with a verb it would be too small to read.</summary>
        static string[] WinnerCalls(R28EncoreRace race, int slot)
        {
            var calls = new List<string>(CallNames(race, slot, " TAKES IT")); calls.AddRange(CallNames(race, slot, " WINS")); var name = CallNames(race, slot); string first = name[name.Length - 1];
            if (first.Length > 9) calls.Add(first); return calls.ToArray();
        }
        static string HostOf(R28EncoreRace race) { return SpeedRoom.Clean(race[0].Name, 14).ToUpperInvariant(); }

        void FlyerChip(Transform p, Vector2 size, R28EncoreRace race, float width, float high)
        {
            var chip = Track(ZineChip.Create(p, "THE ROOM", new Vector2(width, high), ZineZone.Wall, 409)); chip.name = "Race card away"; FitCaption(chip, 1.7f, 1.15f);
            chip.Activated += delegate { SpeedRoomRaces.Closed = race.Id; Build(); }; Place(chip, size, size.x - SetlistPad - width, size.y - SetlistPad - high, chip.Size);
        }

        // ---------------------------------------------------------------- the race that runs without you

        void RaceWatchCard(Transform p, Vector2 size, R28EncoreRace race, SkyjackCourse course)
        {
            float pad = SetlistPad, inner = size.x - pad * 2f, y = pad, chipH = W(BottomDeg), line = Adv(1.4f), tableH = line * 4f;
            string reason = R24LanSession.WatchReason(race).ToUpperInvariant();
            PosterFit(p, size, course != null && course.Installed ? new[] { reason } : new[] { reason, "NOT ON YOUR HEADSET. YOU WATCH THIS ONE" }, ZineFont.BarlowBold, 1.25f, ZineTheme.Toner, pad, y, inner); y += Adv(1.25f);
            PosterFit(p, size, new[] { RaceTitle(race, course) }, ZineFont.Anton, 2.7f, ZineTheme.Toner, pad, y, inner); y += Adv(2.7f);

            float mapH = size.y - y - pad - chipH - W(.8f) - tableH - W(.6f), mapW = Mathf.Min(inner, mapH * 1.5f); mapH = mapW / 1.5f;
            var watch = p.gameObject.AddComponent<RaceWatch>(); watch.Race = race;
            RaceMap(p, size, (size.x - mapW) * .5f, y, new Vector2(mapW, mapH), race, course, watch); y += mapH + W(.6f);

            float col = inner * .5f, swatch = W(1.1f); watch.Names = new TextMeshPro[race.Count]; watch.Laps = new TextMeshPro[race.Count]; watch.Swatches = new Transform[race.Count]; watch.Spots = new Vector3[race.Count]; watch.Called = new string[race.Count];
            int rows = Mathf.Max(3, (race.Count + 1) / 2);
            for (int i = 0; i < race.Count; i++)
            {
                float x = pad + i / rows * col, ry = y + i % rows * line;
                watch.Spots[i] = new Vector3(-size.x * .5f + x + swatch * .5f, size.y * .5f - ry - W(.75f), -.0032f);
                float nameW = col * .71f - swatch - W(.5f); var t = watch.Names[i] = PosterText(p, size, "0", ZineFont.BarlowBold, 1.25f, ZineTheme.Toner, x + swatch + W(.5f), ry, nameW);
                foreach (string called in CallNames(race, i)) { watch.Called[i] = called; if (t.GetPreferredValues("8  " + called).x <= nameW) break; }
                while (watch.Called[i].Length > 3 && t.GetPreferredValues("8  " + watch.Called[i]).x > nameW) watch.Called[i] = watch.Called[i].Substring(0, watch.Called[i].Length - 1);
                watch.Laps[i] = PosterText(p, size, "0", ZineFont.BarlowSemiBold, 1.15f, ZineTheme.Toner, x + col * .70f, ry + W(.08f), col * .27f, TextAlignmentOptions.TopRight);
                watch.Swatches[i] = Dot(p, "Swatch " + i, swatch * .5f, RacerInk(race[i]), watch.Spots[i], 2);
            }
            float chipW = .37f, by = size.y - pad - chipH;
            watch.State = PosterText(p, size, "0", ZineFont.Anton, 1.9f, ZineTheme.Pink, pad, by + (chipH - W(1.9f)) * .5f, inner - chipW - W(1f));
            FlyerChip(p, size, race, chipW, chipH);
            watch.Show(true);
        }

        /// <summary>The track's map print (the one of the left-hand sheet) with its band, and a mark for everybody in the race.</summary>
        void RaceMap(Transform p, Vector2 size, float x, float y, Vector2 box, R28EncoreRace race, SkyjackCourse course, RaceWatch watch)
        {
            var root = Child(p, "Race map"); root.localPosition = new Vector3(-size.x * .5f + x + box.x * .5f, size.y * .5f - y - box.y * .5f, -.0012f);
            TornMesh.Attach(root, "Map edge", TornMesh.Get(box + Vector2.one * W(.5f), 402, ZineEdge.Torn, ZineTheme.Toner), ZineMaterials.World, 0, 1);
            V020MapPrints.Row row = null; string id = "track:" + race.Track; bool known = course != null && course.Installed && V020MapPrints.TryRead(id, out row) && row.pitch > 0;
            if (!known)
            {
                PosterWrap(root, box, course != null && course.Installed ? course.Tagline : "This track is not on your headset, so there is no map of it here. Who is ahead stands below.", ZineFont.Marker, 1.7f, ZineTheme.PaperShown, W(1.5f), box.y * .36f, box.x - W(3f), box.y * .5f, TextAlignmentOptions.Top);
                return;
            }
            ArtStrip(root, box, V020MapPrints.Load(id), 0, 0, box, course.Title, 403);
            // The band is made for a sheet in the hand; built small and blown up it is as wide, seen from here, as it is there.
            var look = Quaternion.Euler(row.pitch, row.yaw, 0); Vector3 right = look * Vector3.right, up = look * Vector3.up, ahead = look * Vector3.forward; var rect = row.Rect; const float Sheet = .24f; var sheet = new Vector2(Sheet, Sheet / 1.5f);
            Func<Vector3, Vector2, Vector3> to = (at, s) => new Vector3((Vector3.Dot(at, right) - rect.center.x) / rect.width * s.x, (Vector3.Dot(at, up) - rect.center.y) / rect.height * s.y, Vector3.Dot(at, ahead));
            SkyjackTrack.Load(course); if (course.Reversed) SkyjackTrack.Reverse();
            var hazards = new List<float>(); if (course.Data != null && course.Data.hazards != null) foreach (var h in course.Data.hazards) hazards.Add(h.s);
            var ribbon = SkyjackMapRibbon.Build(at => to(at, sheet), course.Id, hazards, sheet); ribbon.Light(-1); watch.Ribbon = ribbon.Mesh; watch.Length = SkyjackTrack.Length;
            var band = TornMesh.Attach(root, "Track band", ribbon.Mesh, ZineMaterials.World, -.0024f, 1); band.transform.localScale = new Vector3(box.x / sheet.x, box.x / sheet.x, 1);
            watch.Project = at => { var q = to(at, box); float mx = box.x * .5f - W(1f), my = box.y * .5f - W(1f); return new Vector2(Mathf.Clamp(q.x, -mx, mx), Mathf.Clamp(q.y, -my, my)); };
            watch.Marks = new Transform[race.Count]; watch.At = new Vector2[race.Count]; watch.Tags = new Transform[race.Count]; watch.TagHalf = new Vector2[race.Count]; watch.Box = box;
            // The band first, people on top of them, the host's own mark among them.
            for (int n = 0, i = race.Count - 1; i >= 0; i--, n++)
            {
                var s = race[i]; float r = W(s.Human ? 1.15f : .85f), z = -.0030f - n * .0003f; var mark = Child(root, "Mark " + s.Name); mark.localPosition = new Vector3(0, 0, z);
                Dot(mark, "Rim", r + W(.28f), ZineTheme.PaperShown, Vector3.zero, 0); Dot(mark, "Ink", r + W(.13f), ZineTheme.Toner, Vector3.back * .0001f, 1);
                if (s.Human)
                {
                    Dot(mark, "Color", r, Color.Lerp(RacerInk(s), Color.white, .15f), Vector3.back * .0002f, 2);
                    var name = CallNames(race, i); name[0] = name[name.Length - 1]; var tag = watch.Tags[i] = Child(mark, "Name tag");
                    var word = ZineText.Create(tag, "Name", name[0], ZineFont.BarlowBold, 1.25f, ZineTheme.WallDistance, ZineTheme.PaperShown, .5f, TextAlignmentOptions.Center); word.ForceMeshUpdate(); word.transform.localPosition = Vector3.back * .0001f; watch.TagHalf[i] = new Vector2(word.preferredWidth + W(.9f), W(1.8f)) * .5f;
                    TornMesh.Attach(tag, "Name tape", TornMesh.Get(new Vector2(word.preferredWidth + W(.9f), W(1.8f)), 404 + i, ZineEdge.Tape, ZineTheme.Toner), ZineMaterials.World, 0, 0);
                    var letter = ZineText.Create(mark, "Initial", name[0].Length > 0 ? name[0].Substring(0, 1) : "?", ZineFont.Anton, 1.35f, ZineTheme.WallDistance, ZineTheme.Toner, r * 2f, TextAlignmentOptions.Center); letter.transform.localPosition = Vector3.back * .0003f;
                }
                else
                {
                    var face = TornMesh.Attach(mark, "Face", FaceMesh(s.Look), FaceMaterial(), -.0002f, 2); face.transform.localScale = Vector3.one * (r * 2.1f);
                }
                mark.gameObject.SetActive(false); watch.Marks[i] = mark;
            }
        }

        static readonly Dictionary<int, Mesh> inkDots = new Dictionary<int, Mesh>(); static readonly Mesh[] racerFaces = new Mesh[SkyjackMap.Faces]; static Material racerFaceMaterial;
        static Transform Dot(Transform parent, string name, float radius, Color ink, Vector3 at, int order)
        {
            Color32 c = ink; int key = c.r << 16 | c.g << 8 | c.b; Mesh m;
            if (!inkDots.TryGetValue(key, out m) || m == null)
            {
                const int N = 24; var v = new Vector3[N + 1]; var k = new Color[N + 1]; var t = new int[N * 3]; k[N] = ink;
                for (int i = 0; i < N; i++) { float a = i * Mathf.PI * 2f / N; v[i] = new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0); k[i] = ink; t[i * 3] = N; t[i * 3 + 1] = (i + 1) % N; t[i * 3 + 2] = i; }
                m = new Mesh { name = "Dot", hideFlags = HideFlags.DontSave }; m.vertices = v; m.colors = k; m.triangles = t; m.RecalculateBounds(); inkDots[key] = m;
            }
            var r = TornMesh.Attach(parent, name, m, ZineMaterials.World, at.z, order); r.transform.localPosition = at; r.transform.localScale = new Vector3(radius, radius, 1); return r.transform;
        }
        static Mesh FaceMesh(int look)
        {
            look = Mathf.Clamp(look, 0, racerFaces.Length - 1); if (racerFaces[look] != null) return racerFaces[look]; float u = look % 4 * .25f, v = look < 4 ? .5f : 0;
            var m = new Mesh { name = "Racer face " + look, hideFlags = HideFlags.DontSave }; m.vertices = new[] { new Vector3(-.5f, -.5f), new Vector3(-.5f, .5f), new Vector3(.5f, .5f), new Vector3(.5f, -.5f) };
            m.uv = new[] { new Vector2(u, v), new Vector2(u, v + .5f), new Vector2(u + .25f, v + .5f), new Vector2(u + .25f, v) }; m.colors = new[] { Color.white, Color.white, Color.white, Color.white }; m.triangles = new[] { 0, 1, 2, 0, 2, 3 }; m.RecalculateBounds(); return racerFaces[look] = m;
        }
        static Material FaceMaterial()
        {
            if (racerFaceMaterial != null) return racerFaceMaterial; racerFaceMaterial = new Material(ZineMaterials.World) { name = "Wall racer faces", hideFlags = HideFlags.DontSave, mainTexture = Resources.Load<Texture2D>("V020MapPrints/race-faces"), renderQueue = 3000 };
            racerFaceMaterial.SetFloat("_ZWrite", 0); racerFaceMaterial.SetFloat("_SrcBlend", (float)UnityEngine.Rendering.BlendMode.SrcAlpha); racerFaceMaterial.SetFloat("_DstBlend", (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha); return racerFaceMaterial;
        }

        /// <summary>Moves the marks and keeps the list in order; the page itself is not drawn again while the race runs.</summary>
        sealed class RaceWatch : MonoBehaviour
        {
            internal R28EncoreRace Race; internal TextMeshPro State; internal TextMeshPro[] Names, Laps; internal string[] Called; internal Transform[] Swatches, Marks, Tags; internal Vector3[] Spots; internal Vector2[] At, TagHalf; internal Vector2 Box; internal Func<Vector3, Vector2> Project; internal Mesh Ribbon; internal float Length;
            readonly List<int> order = new List<int>(); float next; readonly float[] progress = new float[R28EncoreRace.MaxRacers], finish = new float[R28EncoreRace.MaxRacers];
            void Update() { Show(false); }
            void OnDestroy() { if (Ribbon != null) Destroy(Ribbon); }
            static void Say(TextMeshPro t, string s) { if (t != null && t.text != s) ZineText.Set(t, s); }

            internal void Show(bool now)
            {
                var lobby = SpeedRoom.Lobby; if (lobby == null || lobby.Encore != Race) return; double time = SpeedRoom.Clock - Race.StartAt;
                for (int i = 0; i < Race.Count; i++)
                {
                    R28EncoreState s; double at; bool here = lobby.TryReadEncoreState(i, out s, out at) && !Race.Departed(i); progress[i] = here ? s.Progress : -1000 - i; finish[i] = s.Finish > 0 ? s.Finish : -1;
                    if (Marks == null) continue; var m = Marks[i]; if (m.gameObject.activeSelf != here) { m.gameObject.SetActive(here); now |= here; } if (!here) continue;
                    var want = Project(new Vector3(s.Position.X, s.Position.Y, s.Position.Z)); At[i] = now ? want : Vector2.Lerp(At[i], want, 1f - Mathf.Exp(-Time.unscaledDeltaTime * 7f)); m.localPosition = new Vector3(At[i].x, At[i].y, m.localPosition.z);
                }
                if (!now && Time.unscaledTime < next) return; next = Time.unscaledTime + .5f;
                order.Clear(); for (int i = 0; i < Race.Count; i++) order.Add(i);
                order.Sort((a, b) => finish[a] >= 0 != finish[b] >= 0 ? finish[a] >= 0 ? -1 : 1 : finish[a] >= 0 ? finish[a].CompareTo(finish[b]) : progress[a] != progress[b] ? progress[b].CompareTo(progress[a]) : a.CompareTo(b));
                for (int n = 0; n < order.Count; n++)
                {
                    int i = order[n]; bool gone = Race.Departed(i); Say(Names[n], (gone ? "" : n + 1 + "  ") + Called[i]); Say(Laps[n], finish[i] >= 0 ? Clock(finish[i]) : gone ? "LEFT" : time < 0 || progress[i] < -500 ? "" : Lap(progress[i]));
                    Names[n].color = Race[i].Human ? ZineTheme.Toner : ZineTheme.Hex(0x5A544B); Swatches[i].localPosition = Spots[n];
                }
                bool home = finish[order[0]] >= 0; Say(State, time < 0 ? "STARTS IN " + Mathf.CeilToInt((float)-time) : home ? Called[order[0]] + " IS HOME" : Length > 0 ? Lap(progress[order[0]]) + " OF 3" : Clock(time)); Label();
            }
            /// <summary>Every name beside its own mark where nobody else is; no room there: the letter on the mark and the list have to do. Who leads chooses first.</summary>
            void Label()
            {
                if (Tags == null) return; placed.Clear();
                foreach (int i in order)
                {
                    var tag = Tags[i]; if (tag == null || !Marks[i].gameObject.activeSelf) continue; var half = TagHalf[i]; float off = W(1.43f) + W(.15f), r = W(1.43f); bool free = false; Vector2 at = Vector2.zero;
                    for (int k = 0; k < 4 && !free; k++)
                    {
                        at = At[i] + (k == 0 ? new Vector2(0, off + half.y) : k == 1 ? new Vector2(0, -off - half.y) : k == 2 ? new Vector2(off + half.x, 0) : new Vector2(-off - half.x, 0)); free = true;
                        if (k < 2) at.x = Mathf.Clamp(at.x, -Box.x * .5f + half.x, Box.x * .5f - half.x); if (Mathf.Abs(at.x) + half.x > Box.x * .5f + .001f || Mathf.Abs(at.y) + half.y > Box.y * .5f + W(1f)) { free = false; continue; }
                        for (int m = 0; free && m < Race.Count; m++) if (m != i && Marks[m].gameObject.activeSelf && Mathf.Abs(At[m].x - at.x) < half.x + r && Mathf.Abs(At[m].y - at.y) < half.y + r) free = false;
                        foreach (var o in placed) if (Mathf.Abs(o.x - at.x) < half.x + o.z && Mathf.Abs(o.y - at.y) < half.y * 2f) { free = false; break; }
                    }
                    tag.gameObject.SetActive(free); if (!free) continue; placed.Add(new Vector3(at.x, at.y, half.x)); tag.localPosition = new Vector3(at.x - At[i].x, at.y - At[i].y, -.0001f);
                }
            }
            readonly List<Vector3> placed = new List<Vector3>();
            string Lap(float p) { return Length > 0 ? "LAP " + Mathf.Clamp(1 + Mathf.FloorToInt(Mathf.Max(0, p) / Length), 1, 3) : Mathf.Max(0, Mathf.RoundToInt(p * .001f * 10f) * .1f).ToString("0.0", CultureInfo.InvariantCulture) + " KM"; }
        }

        // ---------------------------------------------------------------- how it ended, and what comes next

        void RaceResultCard(Transform p, Vector2 size, R28EncoreRace race, SkyjackCourse course)
        {
            float pad = SetlistPad, inner = size.x - pad * 2f, y = pad; bool host = RoomHost; var session = TeamAssignmentLobby != null ? RoomSession : null; var results = race.Results;
            string winner = results.Length > 0 && results[0].Place == 1 ? RacerName(race, results[0].Slot) : null; int own = 0; foreach (var r in results) if (r.Slot == race.OwnSlot) own = r.Place;
            PosterFit(p, size, new[] { SpeedRoomRaces.Read(race.Tonight) != null ? "TONIGHT, WITH THE WHOLE ROOM" : own > 0 ? "THE LAST RACE · YOU CAME " + Ordinal(own) : "THE LAST RACE" }, ZineFont.BarlowBold, 1.25f, ZineTheme.Toner, pad, y, inner); y += Adv(1.25f);
            PosterFit(p, size, new[] { RaceTitle(race, course) }, ZineFont.Anton, 2.7f, ZineTheme.Toner, pad, y, inner * .56f);
            if (winner != null) PosterFit(p, size, winner == "YOU" ? new[] { "YOU TAKE IT" } : WinnerCalls(race, results[0].Slot), ZineFont.Marker, 1.8f, ZineTheme.Pink, pad + inner * .57f, y + W(.6f), inner * .43f, TextAlignmentOptions.TopRight);
            y += Adv(2.7f) + W(.3f);

            float tabH = W(TearDeg), chipH = W(BottomDeg), low = size.y - pad - tabH - W(1f), listW = inner * .60f, rowH = Mathf.Min((low - y) / Mathf.Max(1, results.Length), Adv(1.9f)), cap = Mathf.Min(1.7f, rowH / Adv(1f) * .92f);
            for (int i = 0; i < results.Length; i++)
            {
                var r = results[i]; bool you = r.Slot == race.OwnSlot; float ry = y + i * rowH; var ink = r.Human ? ZineTheme.Toner : ZineTheme.Hex(0x5A544B);
                if (you) TornMesh.Attach(p, "Own row", TornMesh.Get(new Vector2(listW + W(.4f), rowH * .94f), 410, ZineEdge.Tape, ZineTheme.Lit(ZineTheme.Gold)), ZineMaterials.World, -.0012f, 1).transform.localPosition = new Vector3(-size.x * .5f + pad + listW * .5f, size.y * .5f - ry - W(cap) * .6f, -.0012f);
                if (r.Place > 0) PosterText(p, size, r.Place.ToString(CultureInfo.InvariantCulture), ZineFont.Anton, cap, ink, pad, ry, W(2.2f));
                Dot(p, "Swatch " + i, W(.55f), RacerInk(race[r.Slot]), new Vector3(-size.x * .5f + pad + W(2.6f), size.y * .5f - ry - W(cap) * .6f, -.0032f), 2);
                PosterFit(p, size, CallNames(race, r.Slot), ZineFont.BarlowBold, cap, ink, pad + W(3.6f), ry, listW * .70f - W(3.6f));
                PosterText(p, size, r.Finish >= 0 ? Clock(r.Finish) : r.Departed ? "LEFT" : "DNF", ZineFont.BarlowSemiBold, Mathf.Max(1.15f, cap * .85f), ink, pad + listW * .68f, ry, listW * .32f, TextAlignmentOptions.TopRight);
            }

            var next = host ? SpeedRoomRaces.After(course) : null; var shown = next ?? course; float sx = pad + listW + W(1.2f), sw = inner - listW - W(1.2f), art = sw * .72f, sy = y + W(1.4f);
            PosterFit(p, size, new[] { next != null ? "NEXT ON THE RECORD" : host ? "ONE MORE TIME?" : own > 0 ? "YOU FLEW THIS" : "THEY FLEW THIS" }, ZineFont.BarlowBold, 1.2f, ZineTheme.Toner, sx, y, sw, TextAlignmentOptions.Top); sy = y + Adv(1.2f) + W(.3f);
            if (shown != null) { ArtStrip(p, size, WarpArt.Art("tracks", shown.Id), sx, sy, new Vector2(sw, art), shown.Title, 411); if (next != null) NameScrap(p, size, new[] { next.Title, ShortTrack(next) }, sx + sw * .5f, sy + art - W(.2f), sw + W(1f), 412, -1.6f); } sy += art + W(1.6f);
            string lack = next == null ? null : SpeedRoomRaces.LackLine(next), aside = host ? lack != null ? lack + ". THEY WATCH." : next != null ? next.Tagline : "" : HostOf(race) + " picks the next race. You are in it.";
            PosterWrap(p, size, aside, lack != null ? ZineFont.BarlowBold : ZineFont.Marker, 1.4f, lack != null ? ZineTheme.StampRed : ZineTheme.Toner, sx, sy, sw, low - sy, TextAlignmentOptions.Top);

            float chipW = .29f, gap = W(.7f); FlyerChip(p, size, race, chipW, host ? tabH : chipH); if (!host || course == null) return;
            float tab = (inner - chipW - gap * 2f) * .5f; bool busy = room.Busy;
            var again = Track(ZineTearTab.Create(p, "AGAIN", new Vector2(tab * .8f, tabH), ZineZone.Wall, false, 413)); again.name = "Race again"; FitCaption(again, 2.0f, 1.3f); again.Activated += delegate { if (session != null) SpeedRoomRaces.Again(session, race); }; Place(again, size, pad, size.y - pad - tabH, again.Size);
            if (next != null) { var go = Track(ZineTearTab.Create(p, "NEXT TRACK", new Vector2(tab * 1.2f, tabH), ZineZone.Wall, false, 414)); go.name = "Race next"; FitCaption(go, 2.0f, 1.2f); go.Activated += delegate { if (session != null) SpeedRoomRaces.Next(session, race); }; Place(go, size, pad + tab * .8f + gap, size.y - pad - tabH, go.Size); if (busy) go.SetInteractable(false, "Wait for the room"); }
            if (busy) again.SetInteractable(false, "Wait for the room");
        }
        /// <summary>Set by the session: who starts races for the room.</summary>
        internal R24LanSession RoomSession;

        // ---------------------------------------------------------------- the host has left

        string shutBy, shutBoard;
        /// <summary>The room is gone because its host is. At home, in plain words, with the race as it stood.</summary>
        internal void ShowRoomClosed(string host, string board)
        {
            shutBy = host; shutBoard = board; friendsOpen = friendsBrowse = friendsKeypad = friendsOther = false; roomConfirm = false; wallView = WallView.RoomShut;
            if (Page != R23UiPage.Ready) SetPage(R23UiPage.Ready); else Build();
        }
        void BuildRoomClosed()
        {
            title.text = ""; HangSetlist("V040 room closed"); bool raced = !string.IsNullOrEmpty(shutBoard); var size = new Vector2(1.30f, raced ? SetlistHeight : W(3.2f) + Adv(3.4f) + Adv(1.6f) + W(1.8f) + Adv(1.3f) + W(.3f) + W(TearDeg)); var sheet = Poster("Room closed", new Vector3(0, size.y * .5f + (raced ? 0 : .2f), 0), size, ZineTheme.PaperShown, 421);
            float pad = W(1.6f), y = pad, inner = size.x - pad * 2f, tab = W(TearDeg);
            PosterFit(sheet, size, new[] { "THE ROOM IS CLOSED" }, ZineFont.Anton, 3.4f, ZineTheme.Toner, pad, y, inner); y += Adv(3.4f);
            PosterFit(sheet, size, new[] { shutBy + " LEFT, AND THE ROOM WAS THEIRS" }, ZineFont.Marker, 1.6f, ZineTheme.Pink, pad, y, inner); y += Adv(1.6f) + W(.6f);
            if (raced)
            {
                var rows = shutBoard.Split('\n'); PosterFit(sheet, size, new[] { rows[0].Replace("   ", " · ") }, ZineFont.BarlowBold, 1.4f, ZineTheme.Toner, pad, y, inner); y += Adv(1.4f) + W(.2f);
                float rowH = Mathf.Min(Adv(1.7f), (size.y - y - pad - tab - Adv(1.3f) - W(1.2f)) / Mathf.Max(1, rows.Length - 1)), cap = Mathf.Min(1.6f, rowH / Adv(1f) * .92f);
                for (int i = 1; i < rows.Length; i++)
                {
                    var c = rows[i].Split(new[] { "   " }, StringSplitOptions.None); if (c.Length < 3) continue; bool you = c[1] == "YOU"; var ink = you ? ZineTheme.Pink : ZineTheme.Toner;
                    PosterText(sheet, size, c[0], ZineFont.Anton, cap, ink, pad, y, W(2.2f)); PosterFit(sheet, size, new[] { c[1] }, ZineFont.BarlowBold, cap, ink, pad + W(2.8f), y, inner * .6f); PosterText(sheet, size, c[2], ZineFont.BarlowSemiBold, cap, ink, pad + inner * .68f, y, inner * .32f, TextAlignmentOptions.TopRight); y += rowH;
                }
            }
            float low = size.y - pad; PosterFit(sheet, size, raced ? new[] { "What you flew is in the book. Make a room and read them the code.", "What you flew is in the book." } : new[] { "Nothing is lost. Make a room and read them the code.", "Make a room and read them the code." }, ZineFont.BarlowSemiBold, 1.3f, ZineTheme.Toner, pad, low - tab - Adv(1.3f) - W(.3f), inner);
            var home = Track(ZineChip.Create(sheet, "HOME", new Vector2(inner * .34f, tab), ZineZone.Wall, 422)); home.name = "Room closed home"; home.Activated += WallHome; Place(home, size, pad, low - tab, home.Size);
            var make = Track(ZineTearTab.Create(sheet, "MAKE A ROOM", new Vector2(inner * .62f, tab), ZineZone.Wall, false, 423)); make.name = "Room closed host"; FitCaption(make, 2.0f, 1.3f);
            make.Activated += delegate { wallView = WallView.Wall; friendsOpen = true; if (titleRoot != null) titleRoot.gameObject.SetActive(false); MakeFriendRoom(); }; Place(make, size, pad + inner * .38f, low - tab, make.Size); LayerHomeWall();
        }
    }
}
#endif
