#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Networking;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.UI.Zine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>What a trip starts with.</summary>
    internal sealed class PitTrip { internal string Slug = PitFloors.First; internal int Level = 1, Beat, Falls; internal float Seconds; internal List<string> Bag; }

    /// <summary>The floors in the order one plays them: the place in this list is the number a player reads, LEVEL 0 (where one learns to play) to LEVEL 9. Named here one by one so nothing is stripped from the app.</summary>
    internal static class PitFloors
    {
        /// <summary>Learn: level 0. First: level 1, where the story in the cellar begins (also what a trip without a name means).</summary>
        internal const string Learn = "on-air", First = "lost-and-found"; internal static readonly string[] All = { "on-air", "lost-and-found", "death-by-catering", "dead-air", "deep-cuts", "space-bar", "dead-on-tour", "heavy-medieval", "block-party", "home-sweet-home" };
        internal static readonly string[] Titles = { "ON AIR", "LOST AND FOUND", "DEATH BY CATERING", "DEAD AIR", "DEEP CUTS", "SPACE BAR", "DEAD ON TOUR", "HEAVY MEDIEVAL", "BLOCK PARTY", "HOME SWEET HOME" };
        internal static readonly Dictionary<string, Func<PitScript>> Scripts = new Dictionary<string, Func<PitScript>>(StringComparer.Ordinal);
        static PitFloors() { Scripts["yard"] = () => new Floors.Yard(); PitFloorsAll.Add(Scripts); }
        internal static PitScript Make(string slug) { Func<PitScript> make; return Scripts.TryGetValue(slug, out make) ? make() : null; }
        internal static string Next(string slug) { int i = Array.IndexOf(All, slug); return i >= 0 && i + 1 < All.Length ? All[i + 1] : null; }
        /// <summary>The floor the lift takes you to by itself: from 1 to 2 and from 2 to 3. Level 0 ends at home (the wall shows what is next), and after level 3 the song is yours: from there on every stop is a trip of its own.</summary>
        internal static string Lift(string slug) { int i = Array.IndexOf(All, slug); return i == 1 || i == 2 ? All[i + 1] : null; }
        /// <summary>Level 0 and the three cellar floors belong together; from here on it is the WORLD TOUR (0.5.0), every stop a trip of its own.</summary>
        internal const int Tour = 4;
        /// <summary>What the tab says, and what one reads while it loads.</summary>
        internal static string Way(string slug) { switch (slug) { case "on-air": return "GO UP"; case "deep-cuts": return "DIVE IN"; case "space-bar": return "TAKE OFF"; case "dead-on-tour": return "DIG IN"; case "heavy-medieval": return "RIDE OUT"; case "block-party": return "HIT TOWN"; case "home-sweet-home": return "GO HOME"; default: return "GO DOWN"; } }
        internal static string Underway(string slug) { switch (slug) { case "on-air": return "GOING UP"; case "deep-cuts": return "DIVING"; case "space-bar": return "TAKING OFF"; case "dead-on-tour": return "DIGGING"; case "heavy-medieval": return "RIDING OUT"; case "block-party": return "GOING TO TOWN"; case "home-sweet-home": return "GOING HOME"; default: return "GOING DOWN"; } }
    }
    internal static partial class PitFloorsAll { internal static void Add(Dictionary<string, Func<PitScript>> table) { Floor1(table); Floor2(table); Floor3(table); Floor4(table); Floor5(table); Floor6(table); Floor7(table); Floor8(table); Floor9(table); Floor10(table); AfterParty(table); } static partial void Floor8(Dictionary<string, Func<PitScript>> table); static partial void Floor6(Dictionary<string, Func<PitScript>> table); static partial void Floor7(Dictionary<string, Func<PitScript>> table); static partial void AfterParty(Dictionary<string, Func<PitScript>> table); static partial void Floor1(Dictionary<string, Func<PitScript>> table); static partial void Floor2(Dictionary<string, Func<PitScript>> table); static partial void Floor3(Dictionary<string, Func<PitScript>> table); static partial void Floor4(Dictionary<string, Func<PitScript>> table); static partial void Floor5(Dictionary<string, Func<PitScript>> table); }

    /// <summary>The spoken lines: one at a time, the music steps back, the words stand on the radio strip.</summary>
    internal sealed class PitRadio
    {
        sealed class Line { public string Key, Who, Text; public AudioClip Clip; public bool Asked, Loaded; public float Since = -1f; }
        readonly Dictionary<string, Line> lines = new Dictionary<string, Line>(StringComparer.Ordinal); readonly Queue<Line> queue = new Queue<Line>(); readonly AudioSource mouth; readonly MonoBehaviour host; Line now; float until; internal float Volume = 1f; internal Action<string, string> Shown; internal readonly HashSet<string> Missing = new HashSet<string>(); /* for the tests: lines shown, and how many of them had a voice */ internal int Shows, Voiced;
        internal PitRadio(MonoBehaviour host, Transform parent, bool silent) { this.host = host; if (silent) return; var go = new GameObject("Pit radio"); go.transform.SetParent(parent, false); mouth = go.AddComponent<AudioSource>(); mouth.playOnAwake = false; mouth.spatialBlend = 0f; mouth.priority = 8; }
        internal IEnumerator Load()
        {
            using (var request = ContentRequest.Get(PitFiles.Url("Voice/lines.json"))) { yield return request.SendWebRequest(); if (request.result != UnityWebRequest.Result.Success) { Debug.Log("PIT no voices"); yield break; } try { foreach (var p in PitNode.Parse(request.downloadHandler.text).Pairs) lines[p.Key] = new Line { Key = p.Key, Who = p.Value["who"].S("roadie"), Text = p.Value["text"].S() }; } catch (Exception e) { Debug.LogWarning("PIT lines.json: " + e.Message); } }
        }
        internal bool Has(string key) { return lines.ContainsKey(key); }
        internal bool Talking { get { return now != null; } }
        internal void Prepare(string key) { Line l; if (mouth == null || !lines.TryGetValue(key, out l) || l.Asked) return; l.Asked = true; host.StartCoroutine(PitSound.Fetch("Voice/" + key + ".ogg", c => { l.Clip = c; l.Loaded = true; })); }
        /// <summary>A key from lines.json, or plain words ("ROADIE: ...") while a line has no voice yet.</summary>
        internal void Say(string key, bool now_ = false)
        {
            Line l; if (!lines.TryGetValue(key, out l)) { if (Missing.Add(key)) Debug.Log("PIT no line " + key); int cut = key.IndexOf(':'); if (cut < 0) return; l = new Line { Key = key, Who = key.Substring(0, cut).ToLowerInvariant(), Text = key.Substring(cut + 1).Trim(), Asked = true }; }
            Prepare(key); if (now_) { queue.Clear(); if (mouth != null) mouth.Stop(); now = null; } if (queue.Count > 3) queue.Dequeue(); queue.Enqueue(l);
        }
        /// <summary>Whatever still waits for its turn is old news (level 0: somebody is quicker than ROADIE talks).</summary>
        internal void Forget() { queue.Clear(); }
        internal void Hush() { queue.Clear(); now = null; if (mouth != null) mouth.Stop(); }
        internal void Step(float clock)
        {
            if (now != null && clock >= until) now = null; if (now != null || queue.Count == 0) { if (mouth != null) mouth.volume = Mathf.Clamp01(Volume); return; } var first = queue.Peek(); if (mouth != null && first.Asked && !first.Loaded && lines.ContainsKey(first.Key)) { if (first.Since < 0f) first.Since = clock; if (clock - first.Since < 1.5f) return; /* its voice is still on the way */ } now = queue.Dequeue(); Shows++; if (now.Clip != null) Voiced++; float read = Mathf.Max(1.6f, now.Text.Length * .06f); if (mouth != null && now.Clip != null) { mouth.clip = now.Clip; mouth.volume = Mathf.Clamp01(Volume); mouth.Play(); read = now.Clip.length; } until = clock + read + .25f; Shown?.Invoke(now.Who, now.Text);
        }
        internal void Pause(bool on) { if (mouth == null) return; if (on) mouth.Pause(); else mouth.UnPause(); }
        internal void Dispose() { foreach (var l in lines.Values) if (l.Clip != null) UnityEngine.Object.Destroy(l.Clip); lines.Clear(); if (mouth != null) UnityEngine.Object.Destroy(mouth.gameObject); }
    }

    /// <summary>A floor on the stage: loads it, runs it, and speaks to the headset, the guns and the paper strips on your visor.</summary>
    internal sealed partial class PitStage : MonoBehaviour
    {
        internal static readonly Vector3 Home = new Vector3(0, 600, 0);
        internal PitRun Run; internal PitSelf You; internal PitRadio Radio; internal PitTrip Trip; internal bool Ready, Entered, Over; internal string Failure; internal float Progress, LoadSeconds; internal PitScript Script { get { return Run == null ? null : Run.Script; } }
        internal PitPanels Panels; internal PitLink Link; internal bool Waiting, Left; float waited, spoke; /// <summary>A friend's machine: standing at the start until the host lets us in.</summary>
        internal bool Outside { get { return Link != null && !Link.Host && !You.Here; } }
        internal R23PlayableLoop Loop; readonly HashSet<string> lost = new HashSet<string>(); static HashSet<string> haveProps, haveFoes; static readonly Dictionary<string, int> skins = new Dictionary<string, int>(StringComparer.Ordinal), floors = new Dictionary<string, int>(StringComparer.Ordinal); Texture2D atlas; float ended; internal bool Silent; internal Action<PitStage> Won;
        internal static readonly string[] Common = { "soda", "tape", "ammo", "pick", "pedestal", "door" };
        internal static PitStage Create(R23PlayableLoop loop, Transform parent) { var s = new GameObject("Pit stage").AddComponent<PitStage>(); s.transform.SetParent(parent, false); s.transform.position = Home; s.Loop = loop; return s; }

        // ---------------------------------------------------------------- loading

        internal IEnumerator Prepare(PitTrip trip, bool quiet, bool mute = false)
        {
            float began = Time.realtimeSinceStartup; Trip = trip; Silent = quiet; Run = new PitRun(transform, quiet) { Level = PitLevel.All[Mathf.Clamp(trip.Level, 0, 3)] }; var script = PitFloors.Make(trip.Slug); if (script == null) { Failure = "no floor " + trip.Slug; yield break; } script.Run = Run; script.Brought(trip); Run.Script = script; script.Performed = Said;
            if (haveProps == null) using (var request = ContentRequest.Get(PitFiles.Url("index.json"))) { yield return request.SendWebRequest(); if (request.result != UnityWebRequest.Result.Success) { Failure = "THE PIT is not installed"; yield break; } var index = PitNode.Parse(request.downloadHandler.text); haveProps = new HashSet<string>(StringComparer.Ordinal); haveFoes = new HashSet<string>(StringComparer.Ordinal); foreach (var r in index["props"].Rows) haveProps.Add(r.S()); foreach (var r in index["foes"].Rows) haveFoes.Add(r.S()); foreach (var p in index["skins"].Pairs) skins[p.Key] = p.Value.I(); foreach (var p in index["only"].Pairs) floors[p.Key] = p.Value.I(); }
            using (var request = ContentRequest.Get(PitFiles.Url("Fx/atlas.png"))) { yield return request.SendWebRequest(); if (request.result == UnityWebRequest.Result.Success) { atlas = new Texture2D(2, 2, TextureFormat.RGBA32, true, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Trilinear, name = "Pit fx" }; PackedPicture.Load(atlas, request.downloadHandler.data, true); } }
            Run.Fx = new PitFx(transform, atlas); Run.Surface = new PitSurface(transform); Run.Fx.Extra = DrawMore; mute |= quiet; Run.Sound = new PitSound(this, transform, mute); Run.Score = new PitScore(transform, mute); Radio = new PitRadio(this, transform, mute); Progress = .02f;
            var want = new List<string>(Common); want.AddRange(PitTool.Kinds); want.Add("michead"); want.AddRange(script.Things); foreach (string id in haveProps) { int only; if (floors.TryGetValue(id, out only) && (only == 0 || only == script.Number)) want.Add(id); } int open = 0, done = 0, all = 0; var seen = new HashSet<string>(); var cast = new List<string>(script.Cast);
            foreach (string id in want) { if (!seen.Add(id)) continue; if (!haveProps.Contains(id)) { lost.Add("prop " + id); continue; } while (open >= 5) yield return null; open++; all++; string name = id; StartCoroutine(PitModel.Load("Props", id, m => { open--; done++; if (m != null) Run.PropModels[name] = m; })); }
            foreach (string id in cast) { if (!haveFoes.Contains(id)) { lost.Add("foe " + id); continue; } while (open >= 5) { Progress = .02f + .28f * done / Mathf.Max(1f, cast.Count + want.Count); yield return null; } open++; all++; string name = id; int looks; if (!skins.TryGetValue(id, out looks)) looks = 1; StartCoroutine(PitModel.Load("Foes", id, m => { open--; done++; if (m != null) Run.FoeModels[name] = m; }, looks)); }
            while (open > 0) yield return null; yield return PitCrowd.Load(Run); Progress = .3f;
            Run.Floor = new PitFloor(transform); if (script.Floor == "") Run.Floor.Plain(Run, Floors.Yard.Wide, Floors.Yard.Deep); else StartCoroutine(Run.Floor.Load(script.Floor, script.Title, Loop != null ? Loop.Rig.Head : null, Run)); while (!Run.Floor.Ready && Run.Floor.Failure == null) { Progress = .3f + .5f * Run.Floor.Progress; yield return null; } if (Run.Floor.Failure != null) { Failure = Run.Floor.Failure; yield break; }
            yield return Radio.Load(); yield return Run.Sound.Load(haveFoes, new HashSet<string>(script.Cast), p => Progress = .8f + .1f * p); if (script.Tunes != "") yield return Run.Score.Load(script.Tunes); if (script.Song != "") yield return Run.Score.LoadSong(script.Song); Run.Score.Shouted = Shout;
            foreach (string id in lost) Debug.LogWarning("PIT missing " + id); Progress = 1f; Ready = true; LoadSeconds = Time.realtimeSinceStartup - began; Debug.Log("PIT STAGE " + trip.Slug + " ready in " + LoadSeconds.ToString("0.0") + " s: " + Run.FoeModels.Count + " kinds of foe, " + Run.PropModels.Count + " things, " + Run.Sound.Loaded + " sounds" + (lost.Count > 0 ? ", missing " + string.Join(", ", new List<string>(lost).ToArray()) : ""));
        }
        internal ICollection<string> Lost { get { return lost; } }

        // ---------------------------------------------------------------- you

        internal void Enter(IPitWire wire = null)
        {
            Application.onBeforeRender -= Late; Application.onBeforeRender += Late; Entered = true; if (Run.Floor.Scene != null) Run.Floor.Scene.SetWorldVisible(true); You = new PitSelf(Loop); if (wire == null) Run.Add(You); else Join(wire); Hook(); Run.Items.Present = ShowGun; Run.Items.Moved = i => { if (i.World != null) Loop.Gameplay.RepositionNetworkWorldWeapon(i.World, Run.Items.Center(i)); }; World.Loot.R26PickupCulling.Behind = Behind; Run.Grabbed = Held; Run.Shown = (at, amount, weak) => Loop.CombatDamageNumbers?.Emit(amount, at, weak); Run.Sound.Ear = Loop.Rig.Head.transform; You.Tools.Changed = what => Loop.PitLoadoutChanged();
            if (Loop.Activities != null) Panels = new PitPanels(Run, Loop, You, Link);
        }
        void Join(IPitWire wire)
        {
            Link = new PitLink(Run, wire, You); PitLink.Wake(Run.Script.Cast); Link.Tool = () => You.Tools.Tool; Link.Holding = () => { var h = You.Tools.Held; return h == null ? "" : h.IsGun ? h.What + "~" + (Loop.Rig.PrimaryHand == 0 ? 0 : 1) : h.What; }; Link.Volleyed = (slot, gun, hand, from, ways) => Loop.LanSession?.PresentPitVolley(slot, gun, hand, from, ways);
            Link.Came = slot => { PitCareer.TellLevel(this); if (slot != Link.Own) Loop.UI.HudBand?.Slam(Link.NameOf(slot).ToUpperInvariant(), "IS HERE", ZineTheme.Gold, ZineTheme.Toner, 2f); }; Link.Left = slot => { if (slot != Link.Own) Loop.UI.HudBand?.Slam(Link.NameOf(slot).ToUpperInvariant(), "WENT HOME", ZineTheme.Silver, ZineTheme.Toner, 2f); };
        }
        /// <summary>With friends the story waits until everybody has the floor (the slowest headset gets 40 seconds; after that it comes in at the next door).</summary>
        void Gather(float dt)
        {
            if (Link == null) return; var band = Loop.UI.HudBand; if (Link.Host) { if (!Waiting) return; waited += dt; if (Link.AllLoaded || waited > 40f) { Waiting = false; band?.SetObjective(""); Run.Script.Begin(Trip.Beat); return; } if ((spoke -= dt) <= 0f) { spoke = 1f; band?.SetObjective("WAITING FOR " + Link.Loading + (Link.Loading == 1 ? " FRIEND" : " FRIENDS")); } return; }
            if (You.Here) { if (Waiting) { Waiting = false; band?.SetObjective(""); } return; } Waiting = true; waited += dt; if ((spoke -= dt) <= 0f) { spoke = 1f; band?.SetObjective(waited < 6f ? "WAITING FOR THE OTHERS" : "YOU ARE IN AT THE NEXT DOOR"); }
        }
        internal void Go()
        {
            if (Link != null) { Waiting = true; Run.Script.Wait(Trip.Beat); Carry(); You.Save(); Link.Loaded(); return; } Run.Script.Begin(Trip.Beat); Carry();
        }
        /// <summary>What the trip brings along: from the checkpoint it goes on from.</summary>
        void Carry() { if (Trip.Bag == null) return; foreach (string w in Trip.Bag) if (!You.Tools.Take(w, null)) You.Tools.Owe(w); if (You.Tools.Held == null && You.Tools.Bag.Count > 0) You.Tools.Hold(You.Tools.Bag[You.Tools.Bag.Count - 1]); You.Save(); }

        float blind, blindTick, heldFor = 9f; bool letGo; internal int LetGo, Unwalled;
        /// <summary>Hanging with the head in something solid for two seconds: the hands let go (seen once by lane T, under a platform, all black). Nobody would know why he sees nothing. Whoever is still in there a second later is set beside it.</summary>
        void Unblind(float dt)
        {
            blind += dt; if ((blindTick -= dt) > 0f) return; blindTick = .2f; var climb = Loop.Climbing; heldFor = climb != null && (climb.LeftAnchored || climb.RightAnchored) ? 0f : heldFor + .2f; /* somebody who grips again and again counts as holding on */ if (heldFor > 1f && !letGo || You.Down || You.Grip != null || !Enclosed(Run.Eye)) { blind = 0f; letGo = false; return; }
            if (!letGo) { if (blind < 2f) return; letGo = true; blind = 0f; LetGo++; You.Slips9 = Mathf.Max(You.Slips9, 1.4f); climb.ResetMotion(); Debug.Log("PIT hands let go: the head was in something solid for 2 s at " + (You.Head - Home).ToString("0.00")); return; }
            if (blind < 1f) return; blind = 0f; letGo = false; int room = Run.Script == null ? -1 : Run.Script.RoomNow, node = room < 0 ? -1 : Run.Floor.Nav.NearestHere(You.Feet, 5f, true, room); if (node < 0) return; Unwalled++; var look = You.Look; You.Place(Run.Floor.Nav.Place(node), Mathf.Atan2(look.x, look.z) * Mathf.Rad2Deg); Debug.Log("PIT set beside the wall it was in: " + (You.Feet - Home).ToString("0.00"));
        }
        float dark; Vector3 darkAt; internal int Lightened; internal float Darkest;
        /// <summary>The view is black because the head is in something solid, hanging or not (0.5.1: seen on level 0, flying up beside a ledge). After two and a half seconds one is set on the nearest floor; whoever comes out alone before that is left alone.</summary>
        void Lighten(float dt)
        {
            if (You.Down || !Loop.Rig.ViewFullyObstructed()) { if (dark > .5f) Debug.Log("PIT view was black for " + dark.ToString("0.0") + " s from " + darkAt.ToString("0.00") + " to " + (Run.Eye - Home).ToString("0.00")); dark = 0f; return; }
            if (dark <= 0f) darkAt = Run.Eye - Home; dark += dt; Darkest = Mathf.Max(Darkest, dark); if (dark < 2.5f) return; dark = .01f; int room = Run.Script == null ? -1 : Run.Script.RoomNow; if (room < 0) return;
            int node = Run.Floor.Nav.NearestHere(You.Feet, 5f, true, room); if (node < 0) node = Run.Floor.Nav.NearestHere(You.Feet, 14f, true, room); if (node < 0) return;
            Lightened++; var look = You.Look; You.Place(Run.Floor.Nav.Place(node), Mathf.Atan2(look.x, look.z) * Mathf.Rad2Deg); Debug.Log("PIT out of the black: set from " + darkAt.ToString("0.00") + " to " + (You.Feet - Home).ToString("0.00"));
        }
        /// <summary>In the middle of a solid thing: on two opposite sides there are faces that can only be seen from out there.</summary>
        internal bool Enclosed(Vector3 eye)
        {
            for (int i = 0; i < 3; i++) { var d = i == 0 ? Vector3.up : i == 1 ? Vector3.right : Vector3.forward; if (Shell(eye, d) && Shell(eye, -d)) return true; } return false;
        }
        bool Shell(Vector3 eye, Vector3 d) { const float Far = 1.2f; return Physics.Raycast(eye + d * Far, -d, Far, Run.Floor.Mask, QueryTriggerInteraction.Ignore) && !Physics.Raycast(eye, d, Far, Run.Floor.Mask, QueryTriggerInteraction.Ignore); }
        internal void Step(float dt, bool playing)
        {
            if (!Ready || !Entered) return; Run.Eye = Loop.Rig.Head.transform.position; Run.Gaze = Loop.Rig.Head.transform.rotation; dt = Mathf.Min(dt, .25f); float whole = dt; if (!playing) { if (You.Grip != null) Run.LetGo(You, false); You.SafeFor = Mathf.Max(You.SafeFor, 1.5f); } /* 0.5.5: in a menu, or the headset is off, while friends play on: nobody hits, grabs or holds who cannot look, and there is a breath after coming back */ Gather(dt); PitCareer.StepLevel(this); while (dt > .0001f) { float s = Mathf.Min(dt, .034f); dt -= s; Run.Step(s); Helping(s); } HighFives(whole); Caught(); Run.Floor.Cull(Run.Eye); Sight(); Radio.Step(Run.Clock); Picks(whole); Stride = Mathf.MoveTowards(Stride, You.Tools.Held != null && PitTools.Shoots(You.Tools.Held.What) ? Armed : Free, whole * .9f); Loop.Rig.PitLoosens = true; Loop.Rig.JetLocked = !Run.Script.Has(PitPowers.Jet) || You.Down; Loop.Rig.GlideLocked = !Run.Script.Has(PitPowers.Glide) || You.Down; if (Run.Script.Has(PitPowers.Jet)) Loop.Rig.PitRefuel(Time.unscaledDeltaTime); if (You.Slips9 > 0f) You.Slips9 -= Time.unscaledDeltaTime; Unblind(whole); Lighten(whole); Loop.PitHands(You.Down || You.Slips9 > 0f ? Run.Script.Powers & ~PitPowers.Climb : Run.Script.Powers);
            Panels?.Step(Time.unscaledDeltaTime);
            if (Run.Rattle > .05f) { PitSelf.Buzz(0, Run.Rattle * .8f, .05f); PitSelf.Buzz(1, Run.Rattle * .8f, .05f); } if (Run.Script.Done) ended += Time.unscaledDeltaTime;
            var band = Loop.UI.HudBand; if (band != null) band.SetLife(You.Down ? Run.Players > 1 ? "downed" : "fallen" : null, You.Down ? Mathf.Max(0f, 25f - You.DownFor) : 0f); var tool = You.Tools.Tool; int left = tool == null || You.Down ? -1 : tool.Count; if (band != null) band.SetRaceClock(left < 0 ? null : left.ToString(), left < 0 ? null : tool.Detail, left < 0 ? "SKYJACK" : tool.Label);
        }
        /// <summary>0.5.4: everybody walks a little faster down here, and clearly faster with no gun in the hand (playtest of Dec 27, 2026).</summary>
        internal const float Armed = 1.15f, Free = 1.4f; internal float Stride = Armed;
        int views = -1, sightTurn;
        /// <summary>Everything that stands around follows the rooms: all of it when other rooms open up, otherwise an eighth a frame for what moves.</summary>
        void Sight() { bool all = views != Run.Floor.Views; views = Run.Floor.Views; sightTurn = (sightTurn + 1) & 7; Run.Items.Sight(Run.Floor, all, sightTurn); Run.Script.Sight(Run.Floor, all, sightTurn); }
        bool Behind(Vector3 at) { return Run != null && Run.Floor != null && !Run.Floor.Seen(new Bounds(at, Vector3.one)); }
        void Late() { if (Entered && You != null && !You.Down) You.Tools.Late(); }
        void LateUpdate() { if (Ready && Entered && !Silent) Run.Draw(Mathf.Min(PitTest.Dt > 0f ? PitTest.Dt : Time.unscaledDeltaTime, .05f) * (paused ? 0f : 1f)); }
        bool paused; internal void Pause(bool on) { if (paused == on) return; paused = on; Run.Score?.Pause(on); Radio?.Pause(on); if (on) Run.Sound?.Hush(); }
        internal bool Finished { get { return Run.Script.Done && ended > 7f; } }

        PitGrip caught; int caughtSaid;
        /// <summary>0.5.5: something has hold of a friend. Whoever stands near is told what helps, twice in a level at most.</summary>
        void Caught()
        {
            if (caughtSaid >= 2 || Run.Quiet || !You.Standing || You.Grip != null) return;
            foreach (var b in Run.Bodies) { var g = b.Grip; if (b == You || !b.Here || g == null || g == caught || g.By == null || g.By.Dead || (b.Feet - You.Feet).sqrMagnitude > 400f) continue; caught = g; caughtSaid++; You.Tools.Tell9("A FRIEND IS CAUGHT", "HIT WHAT HOLDS THEM"); return; }
        }
        /// <summary>A friend who is down: hold on to them for two and a half seconds.</summary>
        void Helping(float dt)
        {
            foreach (var b in Run.Bodies)
            {
                if (b == You || !b.Here || !b.Down || !You.Standing) continue; bool on = false; for (int i = 0; i < 2; i++) if (You.Hands[i].Grip > .6f && Vector3.Distance(You.Hands[i].At, b.Chest) < .75f) on = true; if (!on) { b.HelpFor = Mathf.Max(0f, b.HelpFor - dt); continue; }
                float was = b.HelpFor; b.HelpFor += dt; if ((int)(was * 4f) != (int)(b.HelpFor * 4f)) { Run.Fx.Flat(PitBit.Ring, b.Feet, .4f, .9f + b.HelpFor * .2f, .3f, new Color(.4f, 1f, .5f)); PitSelf.Buzz(0, .3f, .05f); PitSelf.Buzz(1, .3f, .05f); } if (b.HelpFor >= 2.5f) { b.HelpFor = 0f; if (b.Owned) b.Rise(50f); else Run.Net?.Ask("rise", b.Index, b.Feet, ""); Run.Sound.Play("revive", b.Chest, 1f); }
            }
        }

        // ---------------------------------------------------------------- what the script says on every machine

        void Said(string word, int a, int b, Vector3 v, string text)
        {
            if (word == PitCareer.LevelWord) PitCareer.Levelled(this, a); else if (word == "back" && Entered) PitCareer.StepLevel(this, true); if (Silent || Loop == null) return; var band = Loop.UI.HudBand; switch (word)
            {
                case "say": Radio.Say(text); break;
                case "unsay": Radio.Forget(); break;
                case "goal": GoalNow = Run.Script.Keys(text); ShowGoal(); break;
                case "waits": waiters = a; ShowGoal(); break; /* 0.5.4, PitWaits.cs */
                case "slam": { bool jets = SpeedControlsConfig.StickJets && text.StartsWith("JETPACK|", StringComparison.Ordinal); text = jets ? "JETPACK|" + Run.Script.Keys(Loop.UI != null && Loop.UI.Settings.GripSprint ? "{jet}, OR CLICK THE LEFT STICK" : "{jet}, OR JUMP AND CLICK THE STICK") : Run.Script.Keys(text); int cut = text.IndexOf('|'); band?.Slam(text.Substring(0, cut), text.Substring(cut + 1), a != 0 ? ZineTheme.Gold : ZineTheme.Enemy, ZineTheme.Toner, 2.6f); break; }
                case "loot": { var f = Run.Find(a); if (f != null) f.Loot = text; break; }
                case "back": waiters = 0; Panels?.Back(); Radio.Hush(); Run.Sound.Hush(); if (Run.Script.Deaths > 0) band?.Slam("AGAIN", Run.Floor.Rooms[Run.Script.RoomNow].Name, ZineTheme.Pink, ZineTheme.Toner, 1.6f); break;
                case "done": Won?.Invoke(this); break;
                case "panel": case "unpanel": Panels?.Hear(word, a, b, v, text); break;
            }
        }
        int grips; /// <summary>The first three times somebody has hold of you, a card says how to get free.</summary>
        void Held(PitBody b, PitGrip g)
        {
            if (b != You || Silent || Loop == null || g.By == null || ++grips > 3) return; bool egg = g.By.Kind == "sunnyside"; if (g.By.Kind == "butterflies") { Loop.UI.HudBand?.Slam("SHAKE IT!", "THEY SIT ON YOUR HAND. SHAKE THEM OFF", ZineTheme.Pink, ZineTheme.Toner, 1.5f); return; } Loop.UI.HudBand?.Slam(egg ? "GRAB IT" : "HIT IT!", egg ? Run.Script.Keys("{grip}, PULL IT OFF YOUR FACE") : "IT HAS GOT YOU. USE YOUR FISTS", ZineTheme.Pink, ZineTheme.Toner, 1.5f); if (!egg && !Radio.Talking) Radio.Say("r_grab");
        }
        /// <summary>The gang shouts and the words hit the visor on the beat.</summary>
        void Shout(int word) { if (Silent || Loop == null) return; Loop.UI.HudBand?.Slam(word == 0 ? "TAKE" : word == 1 ? "TAKE IT" : "TAKE IT BACK!", "", word == 1 ? ZineTheme.Gold : ZineTheme.Pink, ZineTheme.Toner, word == 2 ? 1.1f : .5f); Run.Rattle = Mathf.Max(Run.Rattle, .25f); }
        internal void Speaks(string who, string text)
        {
            var band = Loop.UI.HudBand; if (band == null) return; if (Run != null && Run.Script != null) text = Run.Script.Keys(text); Color ink = who == "roadie" ? ZineTheme.Gold : who == "hush" ? ZineTheme.Silver : ZineTheme.Pink; PitModel body; band.SayNow(who == "hush" ? "MISTER HUSH" : Run != null && Run.FoeModels.TryGetValue(who, out body) && body != null ? body.Title : who.ToUpperInvariant().Replace('_', ' '), ink, text);
        }

        // ---------------------------------------------------------------- drawing that is not a model

        // The room is clear and the door is open: arrows on the floor run ahead of the player to the next room.
        readonly Vector3[] trail = new Vector3[5]; int trailed; float trailAt = -1f;
        /// <summary>What stands there to be taken stands in a column of light, to be seen from the other end of the room.</summary>
        void DrawBeams(PitFx fx)
        {
            foreach (var i in Run.Items.All) { bool here = You.Supply.HasValue && i.What == "ammo" && (i.At - You.Supply.Value).sqrMagnitude < .5f; if (i.Gone || !i.Stand && !i.Kept && !here || i.Had.Contains(You.Index) || Behind(i.At)) continue; var side = Vector3.Cross(Vector3.up, PitNav.Flat(Run.Eye - i.At)).normalized; float beat = .75f + .25f * Mathf.Sin(Run.Clock * 4f), tall = i.Kept ? 2.3f : 3.4f, thin = i.Kept ? .7f : 1f; var ink = i.Kept ? new Color(1f, .42f, .78f) : new Color(1f, .84f, .3f); /* pink: your own, left or lost here */ for (int k = 0; k < 2; k++) { float w = (k == 0 ? .42f : .16f) * thin; var low = i.At + Vector3.up * .05f; var top = low + Vector3.up * tall; ink.a = (k == 0 ? .20f : .34f) * beat; fx.Quad(low - side * w, top - side * w, top + side * w, low + side * w, PitBit.Streak, ink); } if (here) Point(fx, i.At + Vector3.up * 1.05f); }
        }
        Vector3? hiding; float unseen, seekAt; int soughtIn = -1;
        /// <summary>One or two are left and for ten seconds none of them was to be seen: the arrows on the floor lead to the nearest, and once a room the visor says so.</summary>
        void Seek(float dt)
        {
            if (paused || Run.Script == null || You.Down) return; if (Run.Alive == 0 || Run.Alive > 2 || Run.Script.Bound >= 0) { unseen = 0f; hiding = null; return; } unseen += dt; if ((seekAt -= dt) > 0f) return; seekAt = .25f; PitFoe near = null; float least = 1e9f;
            foreach (var f in Run.Foes) { if (f.Dead) continue; float far = Vector3.Distance(f.Middle, Run.Eye); if (far < least) { least = far; near = f; } if (far < 30f && Vector3.Angle(Run.Gaze * Vector3.forward, f.Middle - Run.Eye) < 48f && Run.Floor.Clear(Run.Eye, f.Middle)) unseen = 0f; }
            if (near == null || unseen < 10f) { hiding = null; return; } hiding = Run.OnFloor(near.Pos); if (soughtIn == Run.Script.RoomNow) return; soughtIn = Run.Script.RoomNow; Loop.UI.HudBand?.Slam(Run.Alive == 1 ? "ONE LEFT" : "TWO LEFT", "FOLLOW THE ARROWS", ZineTheme.Gold, ZineTheme.Toner, 2f);
        }
        /// <summary>Two big printed arrows that hop over a thing and point down at it: seen in a bright room too, and above the words on the visor.</summary>
        void Point(PitFx fx, Vector3 at)
        {
            var look = Run.Eye - at; float big = Mathf.Clamp(look.magnitude * .055f, .13f, .34f); var side = Vector3.Cross(Vector3.up, look).normalized; at += Vector3.up * (.12f * Mathf.Abs(Mathf.Sin(Run.Clock * 5f)));
            for (int k = 0; k < 4; k++) { float s = big * (k < 2 ? 1.32f : 1f); var p = at + Vector3.up * (big * 1.05f * (k & 1)) + look.normalized * (k < 2 ? 0f : .02f); Vector3 r = side * s, d = Vector3.down * s; fx.Quad(p - r - d, p - r + d, p + r + d, p + r - d, PitBit.Chevron, k < 2 ? new Color(.08f, .06f, .1f, .95f) : (k & 1) == 0 ? new Color(1f, .84f, .2f, 1f) : new Color(1f, .35f, .7f, 1f)); }
        }
        void DrawWay(PitFx fx)
        {
            Seek(Time.unscaledDeltaTime); int to = Run.Script == null ? -1 : Run.Script.Bound; var errand = to < 0 && Run.Script != null && Run.Alive == 0 && Run.Clock - Run.Script.ErrandAt > 2f ? Run.Script.Errand : null; /* nobody left to fight and still not there */ if (!errand.HasValue && to < 0) errand = hiding; if (You.Supply.HasValue) { errand = You.Supply; to = -1; } if (to < 0 && !errand.HasValue || You.Down) { trailed = 0; return; } if (Run.Clock >= trailAt)
            {
                trailAt = Run.Clock + .2f; trailed = 0; Vector3 goal; float yaw, left; if (errand.HasValue) goal = errand.Value; else if (!Run.Floor.Mark(to, "start1", out goal, out yaw)) goal = Run.OnFloor(Run.Floor.Rooms[to].Middle); var p = You.Feet; for (int i = 0; i < trail.Length; i++) { if (You.Swims) { /* 0.5.0: arrows through the water, straight there */ var line = goal + Vector3.up * .9f - p; if (i == 0) { line = goal + Vector3.up * .9f - You.Chest; p = You.Chest + line.normalized * Mathf.Min(1.6f, line.magnitude) + Vector3.down * (Run.Water.Space ? .3f : .35f); } else p += line.normalized * .75f; if (line.magnitude < 1.6f || i > 0 && Physics.CheckSphere(p, .15f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) break; trail[trailed++] = p; continue; } var way = Run.Floor.Nav.Way(p, goal, false, out left); if (left < 1.2f || way.sqrMagnitude < .01f) break; p += way * (i == 0 ? 1.3f : .75f); float y; if (Run.Floor.Nav.Floor(p, out y)) p.y = y; trail[trailed++] = p; }
            }
            for (int i = 1; i < trailed; i++) { var a = trail[i - 1]; var d = trail[i] - a; if (!You.Swims) d = PitNav.Flat(d); if (d.sqrMagnitude < .01f) continue; d.Normalize(); var r = (You.Swims ? Vector3.Cross(Run.Eye - a, d).normalized : Vector3.Cross(Vector3.up, d)) * .24f; d *= .24f; float wave = Mathf.Repeat(Run.Clock * 1.6f - i * .22f, 1f), lit = Mathf.Clamp01(1f - wave * 1.6f); var at = a + Vector3.up * .045f; var ink = Color.Lerp(new Color(1f, .3f, .72f, .55f), new Color(1f, .95f, .3f, 1f), lit); if (You.Swims) ink.a *= Mathf.Clamp01((Vector3.Distance(at, Run.Eye) - 1.2f) / .5f); /* never through a floating face */ fx.Quad(at - r - d, at - r + d, at + r + d, at + r - d, PitBit.Chevron, ink); }
        }
        void DrawMore(PitFx fx)
        {
            Run.Hazards.Draw(fx); if (You == null) return; if (You.Blink > 0f) { Vector3 r = Run.Gaze * Vector3.right * 1.3f, u = Run.Gaze * Vector3.up * 1.3f, c = Run.Eye + Run.Gaze * Vector3.forward * .26f; fx.Quad(c - r - u, c - r + u, c + r + u, c + r - u, PitBit.Disc, new Color(0f, 0f, 0f, Mathf.Clamp01(You.Blink))); } You.Tools.Tool?.Draw(fx); Run.Archery.Draw(fx); Run.Script?.Drums?.Draw(fx); DrawBeams(fx); DrawWay(fx); if (Link != null) foreach (var b in Run.Bodies)
            {
                // A friend who is down: a ring on the floor that fills while somebody holds on, and an arrow over it you see from across the hall.
                if (b == You || !b.Here || !b.Down) continue; float beat = .5f + .5f * Mathf.Sin(Run.Clock * 7f), got = Mathf.Clamp01(b.HelpFor / 2.5f), wide = .62f + .08f * beat; var at = b.Feet + Vector3.up * .04f; var ink = Color.Lerp(new Color(1f, .3f, .5f, .95f), new Color(.4f, 1f, .5f, .95f), got); fx.Quad(at + new Vector3(-wide, 0, -wide), at + new Vector3(-wide, 0, wide), at + new Vector3(wide, 0, wide), at + new Vector3(wide, 0, -wide), PitBit.Ring, ink); if (got > 0f) { float g = wide * got; fx.Quad(at + new Vector3(-g, .01f, -g), at + new Vector3(-g, .01f, g), at + new Vector3(g, .01f, g), at + new Vector3(g, .01f, -g), PitBit.Disc, new Color(.4f, 1f, .5f, .6f)); }
                float far = Vector3.Distance(Run.Eye, b.Feet), tall = Mathf.Clamp(far * .05f, .16f, .8f); var top = b.Feet + Vector3.up * (1.55f + .12f * beat + tall); Vector3 side = Run.Gaze * Vector3.right * tall; fx.Quad(top - side + Vector3.up * tall, top - side - Vector3.up * tall, top + side - Vector3.up * tall, top + side + Vector3.up * tall, PitBit.Heart, ink);
            } if (You.InkFor > 0f)
            {
                // Ink on the visor: big drops that run down.
                float left = You.InkFor, a = Mathf.Clamp01(left * .8f); Vector3 r = Run.Gaze * Vector3.right, u = Run.Gaze * Vector3.up, f = Run.Gaze * Vector3.forward; for (int i = 0; i < 6; i++) { float x = ((i * 37 + 11) % 60 - 30) * .011f, y = ((i * 53 + 7) % 44 - 14) * .009f - (2f - Mathf.Min(2f, left)) * .05f * (1 + i % 3), s = .09f + .035f * (i % 3); x = (x < 0f ? -1f : 1f) * (.25f + Mathf.Abs(x) * .5f); /* the middle stays clear */ var c = Run.Eye + f * .46f + r * x + u * y; fx.Quad(c - r * s - u * s * 1.3f, c - r * s + u * s * 1.3f, c + r * s + u * s * 1.3f, c + r * s - u * s * 1.3f, i % 2 == 0 ? PitBit.Drop : PitBit.Puff, new Color(.05f, .03f, .1f, .93f * a)); }
            }
        }

        // ---------------------------------------------------------------- real guns: their bullets and blades find our foes

        Func<Collider, bool> priorActor, priorHead; Func<Collider, string> priorMelee; R23HandsWeapons hooked;
        void Hook() { var g = Loop.Gameplay; hooked = g; priorActor = g.WorldBulletActor; priorHead = g.WorldBulletHeadshot; priorMelee = g.MeleeWorldTargetId; g.WorldBulletActor = IsFoe; g.WorldBulletHeadshot = NoHead; g.MeleeWorldTargetId = FoeId; g.WorldHit += GunHit; }
        void Unhook() { if (hooked == null) return; var g = hooked; hooked = null; if (g.WorldBulletActor == (Func<Collider, bool>)IsFoe) g.WorldBulletActor = priorActor; if (g.WorldBulletHeadshot == (Func<Collider, bool>)NoHead) g.WorldBulletHeadshot = priorHead; if (g.MeleeWorldTargetId == (Func<Collider, string>)FoeId) g.MeleeWorldTargetId = priorMelee; g.WorldHit -= GunHit; }
        bool IsFoe(Collider c) { return c != null && Run.Owners.ContainsKey(c); }
        static bool NoHead(Collider c) { return false; }
        // "botmove/": the grenade launcher and the rocket ask for that word before they look at splash.
        string FoeId(Collider c) { PitRun.Shape s; return c != null && Run.Owners.TryGetValue(c, out s) ? s.Foe.Dead ? null : "botmove/pit" + s.Foe.Id : null; }
        void GunHit(Collider c, float amount)
        {
            PitRun.Shape s; if (c == null || !Run.Owners.TryGetValue(c, out s) || s.Foe.Dead || !(amount > 0f) || float.IsInfinity(amount)) return; var g = Loop.Gameplay; var blade = g.ActiveBladeDamagePoint; Vector3 at = blade ?? (g.ActorBulletContact ? g.ActorBulletPoint : c.bounds.center), way = g.ActorBulletContact ? (g.ActorBulletPoint - g.ActorBulletOrigin).normalized : (s.Foe.Middle - You.Chest).normalized; GunHits++;
            if (!blade.HasValue) amount *= You.Tools.Loudness * Softer(You.Tools.Held) * Run.Level.Guns; float did = Run.Strike(s.Foe, s.Index, amount, at, way, You, blade.HasValue ? 2.5f : Mathf.Min(4f, amount * .03f), blade.HasValue ? PitPain.Cut : PitPain.Shot, blade.HasValue ? .3f : 0f); if (g.ActorBulletContact) g.RoadImpact(g.ActorBulletPoint, g.ActorBulletNormal, way); if (did > 0f) g.PlayConfirmedHitCue();
        }
        /// <summary>The shotguns cleared the meat locker by themselves: down here they hit a little softer than upstairs.</summary>
        static float Softer(PitTools.Carried c) { switch (c == null ? null : c.Gun == null ? null : c.Name) { case "drum12": return .72f; case "dt11": case "matadors": return .85f; default: return 1f; } }
        internal int GunHits;
        void ShowGun(PitItem i, bool on)
        {
            if (!i.Gun) return; var g = Loop.Gameplay; if (on) { string id; if (g.SpawnWorldWeapon(i.Name, 1, Run.Items.Center(i), Quaternion.Euler(0, i.Yaw + 90f, 0), out id)) { i.World = id; if (i.Loaded >= 0) g.PitRounds(id, i.Loaded); } else Debug.LogWarning("PIT no gun " + i.Name); } else if (i.World != null) { if (Array.IndexOf(g.OwnedWeaponActionIds, i.World) < 0) g.DespawnWorldWeapon(i.World); i.World = null; }
        }

        internal void Close() { Application.onBeforeRender -= Late; if (Run == null) return; Run.Surface?.Dispose(); Run.Surface = null; NoPlans(); Loop?.TacticalMap?.Close(); if (Loop != null && Loop.Rig != null) Loop.Rig.PitLoosens = false; Panels?.Close(); Panels = null; Unhook(); World.Loot.R26PickupCulling.Behind = null; Entered = false; if (You != null) { You.Loop.Rig.PitCarried = false; You.Tools.Dispose(); } if (Loop != null && Loop.UI != null) { var band = Loop.UI.HudBand; if (band != null) { band.SetLife(null, 0f); band.ClearCampaign(); } } }
        void OnDestroy() { Close(); Radio?.Dispose(); Run?.Dispose(); if (atlas != null) Destroy(atlas); }
    }
}
#endif
