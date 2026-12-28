#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using Unity.Collections;
using UnityEngine;
using UnityEngine.Networking;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    public sealed class R26WeaponSkinOption
    {
        public readonly string Id, Label; public readonly bool PackModel;
        /// <summary>Comes with the gun: no mastery needed (0.3.1, MIDNIGHT MONSTERS).</summary>
        public readonly bool Free;
        public R26WeaponSkinOption(string id, string label, bool packModel, bool free = false) { Id = id; Label = label; PackModel = packModel; Free = free; }
    }

    // R26 weapon skins (r22). The asset-pack guns (Asset-Pack-v2 studio/pieces LootItem_*.glb) are fitted offline onto
    // every source gun and split into that gun's own parts (tools/gunskins). A skin is therefore a per-part mesh swap:
    // each R23Visuals part keeps its GameObject, name, transform and enabled state, so magazine removal, bolt and slide
    // travel, the M60 cover, the DT11 hinge and the Magnum cylinder all move the new geometry exactly as they moved the
    // old one. Copies of part meshes (offered/held magazines, ground pickups, rarity rims, remote players' guns) are
    // found by mesh identity and follow the same skin. Skins are local: each player sees their own choice.
    public static partial class R26WeaponSkins
    {
        public const string OriginalId = "original", DefaultPackId = "classic";
        const string OriginalLabel = "STANDARD";
        const string PrefsKey = "ashfall.r26.weapon_skins";

        /// <summary>"set" of a painted skin in index.json: these come with the gun.</summary>
        internal const string FreeSet = "monsters";
        sealed class Preset
        {
            public string Id, Label, Texture, Surface, Profile; public int Mode; public Color Paint; public float Scale = 3, Metallic, Smoothness = .35f, MetalKeep;
            public FineTextures Fine; public bool Free; // Mode 3 only
        }
        // Mode 0 = colours transferred from the original gun, 1 = flat paint, 2 = triplanar paint texture (pack textures),
        // 3 = a hand-built model with its own painted textures (tools/gunskins/fine): Texture = base colour + occlusion,
        // Surface = normal + smoothness. A preset with a Profile belongs to that gun alone, and a gun that has such
        // presets offers only those. The generic paints were made for the r22 pack geometry.
        // Mode 3 presets are not listed here: each gun's row in WeaponSkins/index.json names its painted skins
        // ("skins": id, label, albedo, surface), so a new painted skin is data only and needs no code change.
        static readonly List<Preset> Presets = new List<Preset>
        {
            new Preset { Id = "classic", Label = "NEW CLASSIC", Mode = 0 },
            new Preset { Id = "factory", Label = "NEW FACTORY", Mode = 1, Metallic = .25f, Smoothness = .38f, MetalKeep = .55f },
            new Preset { Id = "woodland", Label = "NEW WOODLAND", Mode = 2, Texture = "paint-woodland.png", Paint = Color.white, Scale = 2.2f, Smoothness = .3f, MetalKeep = .8f },
            new Preset { Id = "desert", Label = "NEW DESERT DIGITAL", Mode = 2, Texture = "paint-desert.png", Paint = Color.white, Scale = 2.6f, Smoothness = .28f, MetalKeep = .8f },
            new Preset { Id = "arctic", Label = "NEW ARCTIC", Mode = 1, Paint = new Color(.86f, .87f, .88f), Smoothness = .78f, MetalKeep = .7f },
            new Preset { Id = "crimson", Label = "NEW CRIMSON", Mode = 1, Paint = new Color(.71f, .082f, .082f), Smoothness = .8f, MetalKeep = .7f },
            new Preset { Id = "steel", Label = "NEW STEEL", Mode = 2, Texture = "paint-steel.png", Paint = Color.white, Scale = 4, Metallic = .95f, Smoothness = .62f },
            new Preset { Id = "gold", Label = "NEW GOLD", Mode = 1, Paint = new Color(1, .863f, .525f), Metallic = 1, Smoothness = .82f },
        };
        static readonly Dictionary<string,IList<R26WeaponSkinOption>> optionsByProfile = new Dictionary<string,IList<R26WeaponSkinOption>>(StringComparer.Ordinal);
        static readonly HashSet<string> OwnSkins = new HashSet<string>(StringComparer.Ordinal); // guns with painted skins of their own
        static bool Applies(Preset p, string profile)
        {
            return p != null && (p.Profile == null
                ? modelled.Contains(profile) && !OwnSkins.Contains(profile) && !CodeOnly.Contains(profile)
                : p.Profile == profile);
        }

        /// <summary>What a gun wears until somebody picks something else: its monster (0.4.0; they look like the rest of the game). A choice made earlier stays.</summary>
        static string DefaultFor(string profile)
        {
            if (profile != null && defaultNow.TryGetValue(profile, out var known)) return known;
            string id = DefaultNow(profile); if (Loaded && profile != null) defaultNow[profile] = id; return id;
        }
        static string DefaultNow(string profile)
        {
            if (IsSkinnable(profile)) foreach (var preset in Presets) if (preset.Profile == profile && preset.Free) return preset.Id;
            return Standard(profile);
        }
        /// <summary>The gun's first, sober look: what its inventory icon shows, and step 0 of the mastery ladder.</summary>
        // The fine models have individual authored names in the weapon skin index.
        public static string Standard(string profile)
        {
            if (!IsSkinnable(profile)) return OriginalId;
            var fine = Find(profile, "fine");
            if (fine?.Fine != null) return fine.Id;
            foreach (var preset in Presets)
                if (preset.Profile == profile && preset.Fine != null) return preset.Id;
            foreach (var preset in Presets)
                if (Applies(preset, profile)) return preset.Id;
            return OriginalId;
        }

        // Art names (R23Visuals.Load names) that belong to each skinnable gun profile; must match tools/gunskins/specs.py.
        // grapple is not an art file: that gun is built in code (see CodeArts), as is the MK18's slot 7.
        static readonly Dictionary<string, string> ArtProfile = new Dictionary<string, string>(StringComparer.Ordinal)
        {
            {"mk18","mk18"},{"akm","akm"},{"spr","spr"},{"spr-scope","spr"},{"magnum","magnum"},{"magnum-cylinder","magnum"},{"cx4","cx4"},{"px4","px4"},
            {"m1014","m1014"},{"m1014-bolt","m1014"},{"ump","ump"},{"p90","p90"},{"mp5","mp5"},{"mp9","mp9"},{"1911","1911"},{"tec9","tec9"},{"rfb","rfb"},
            {"fal","fal"},{"s85","s85"},{"smaw","smaw"},{"dt11","dt11"},{"dt11-barrels","dt11"},{"dt11-chambers","dt11"},{"dt11-pair","dt11"},{"awp","awp"},{"awp-chamber","awp"},
            {"shieldgrenade","shield"},{"frag","frag"},{"zone","zone"},{"knife","knife"},{"katana","katana"},{"cyberblade","cyberblade"},{"excalibur","excalibur"},
            {"m60-main","m60"},{"m60-donor","m60"},{"dual-uzis","uzis"},{"dual-matadors","matadors"},{"grapple","grapple"},{"pump12","pump12"},{"hand50","hand50"},{"drum45","drum45"},{"vec","vec"},{"amr50","amr50"},{"hyper2","hyper2"},{"drum12","drum12"},{"xbow","xbow"},{"lever","lever"},{"gl40","gl40"},
        };
        static readonly HashSet<string> Profiles = new HashSet<string>(ArtProfile.Values, StringComparer.Ordinal);

        // Parts the game builds in code instead of loading from an art file ("code arts"). A painted skin replaces them like
        // any part: the skinbin entry <art>#<index> holds the new mesh, authored in the gun's MODEL space (ART_OFFSET 0 in
        // the gun module), and the runtime maps it into the part's own rest frame (position, rotation and non-uniform
        // scale of the primitive the code made), so the geometry lands where it was modelled and moves as the code moves
        // the part. An empty mesh hides the part; a slot without an entry keeps the code's part; ORIGINAL restores it.
        //   mk18#7: the MK18 art has slots 0-6 and no bolt part, so R23HandsWeapons adds a steel cube ("Source authored
        //     charging handle", .032 x .012 x .022 at SourceRifleDefinition.Mk18.Charging) and moves it back with the bolt;
        //     the lobby gallery adds "Source authored mk18 preview handle". Slot 7 replaces that cube's mesh and material;
        //     the cube's transform stays the game's. Rest pose: the definition's, so a bolt held back does not shift it.
        //   grapple#0..14: the grapple gun (Traversal/R25GrappleArt.Build under "R23 source grapple"), in build order:
        //     0 housing, 1 grip, 2 grip heel, 3 hook shaft, 4 charge tube, then left side and right side: drum flange,
        //     insulated hub, hub light, hook jaw, hook tip. Nothing moves them; each rest pose is read from the part. The
        //     grapple has no r22 skin: it is offered in the menu only once its index row lists a painted skin.
        internal sealed class CodeArt
        {
            public readonly string Art, Profile, Host; public readonly int First; public readonly string[] Names, AltNames; readonly Func<int, Matrix4x4?> rest; readonly Action<Transform> build;
            public CodeArt(string art, int first, string profile, string host, string[] names, string[] altNames, Func<int, Matrix4x4?> rest, Action<Transform> build)
            { Art = art; First = first; Profile = profile; Host = host; Names = names; AltNames = altNames; this.rest = rest; this.build = build; }
            public bool Owns(string art, int index) { return art == Art && index >= First && index < First + Names.Length; }
            public Matrix4x4? FixedRest(int index) { return rest == null ? null : rest(index - First); }
            // Builds the code's parts under a menu-picture rig node, in the gun's model frame.
            internal void BuildForPicture(Transform node) { build(node); }
            // Which slot of this art a transform is: by name under the host (the n-th child named like a part), or by its
            // alternative name anywhere.
            public bool Match(Transform t, out int index)
            {
                index = -1; string name = t.name;
                if (AltNames != null) { int alt = Array.IndexOf(AltNames, name); if (alt >= 0) { index = First + alt; return true; } }
                var parent = t.parent; if (parent == null || parent.name != Host || Array.IndexOf(Names, name) < 0) return false;
                int n = 0; foreach (Transform sibling in parent) { if (sibling == t) break; if (Array.IndexOf(Names, sibling.name) >= 0) n++; }
                if (n >= Names.Length || Names[n] != name) return false; index = First + n; return true;
            }
        }
        static Matrix4x4 Mk18HandleRest() { var c = Ashfall.Modules.WeaponHandling.SourceRifleDefinition.ForId("mk18").Charging; return Matrix4x4.TRS(new Vector3(c.X, c.Y, c.Z), Quaternion.identity, new Vector3(.032f, .012f, .022f)); }
        static readonly string[] GrappleParts = { "Beveled launcher housing", "Raked grip", "Grip heel", "Hook shaft", "Charge tube", "Cable drum flange", "Insulated hub", "Hub status light", "Hook jaw", "Hook tip", "Cable drum flange", "Insulated hub", "Hub status light", "Hook jaw", "Hook tip" };
        static readonly CodeArt[] CodeArts =
        {
            new CodeArt("mk18", 7, "mk18", "R23 source mk18", new[] { "Source authored charging handle" }, new[] { "Source authored mk18 preview handle" }, i => Mk18HandleRest(),
                node => { var go = new GameObject("Source authored charging handle"); go.transform.SetParent(node, false); var m = Mk18HandleRest(); go.transform.localPosition = m.GetColumn(3); go.transform.localScale = m.lossyScale; go.AddComponent<MeshFilter>(); go.AddComponent<MeshRenderer>().enabled = false; }),
            new CodeArt("grapple", 0, "grapple", "R23 source grapple", GrappleParts, null, null, node => Ashfall.Integration.Playable.Traversal.R25GrappleArt.Build(node, false)),
        };
        static readonly HashSet<string> CodeOnly = new HashSet<string>(StringComparer.Ordinal) { "grapple" }; // guns with no art file and no r22 skin
        internal static IEnumerable<CodeArt> CodeArtsOf(string profile) { foreach (var a in CodeArts) if (a.Profile == profile) yield return a; }
        static CodeArt CodeArtFor(string art, int index) { foreach (var a in CodeArts) if (a.Owns(art, index)) return a; return null; }
        static bool MatchCode(Transform t, out CodeArt art, out int index) { foreach (var a in CodeArts) if (a.Match(t, out index)) { art = a; return true; } art = null; index = -1; return false; }
        static readonly Dictionary<string, Matrix4x4> codeRest = new Dictionary<string, Matrix4x4>(StringComparer.Ordinal);   // part key -> rest pose in the model frame
        static readonly Dictionary<string, Mesh> codeMeshes = new Dictionary<string, Mesh>(StringComparer.Ordinal);          // part key -> skin mesh in that rest frame

        [Serializable] sealed class IndexFile { public int version = 0; public IndexProfile[] profiles = null; }
        // turns: source art that keeps its own mesh but is turned while the skin is on (the DT11's offered shell pair).
        // skins: this gun's painted skins (hand-built geometry in a version 2 skinbin plus two textures).
        [Serializable] internal sealed class IndexProfile { public string id = null, pack = null, file = null; public float[] packColor = null; public int triangles = 0; public IndexArt[] arts = null; public IndexTurn[] turns = null; public IndexSkin[] skins = null; public IndexSwing[] swings = null; }
        // astc: both textures pre-compressed (fine/texpack.py, R26T), proxy: both at 64 x 64, crc: CRC-32 of the two PNGs
        // the R26T files were made from (a stale file is ignored and the PNGs are used). file: optional per-skin .skinbin.
        [Serializable] internal sealed class IndexSkin { public string id = null, label = null, file = null, albedo = null, surface = null, astc = null, proxy = null, set = null; public long[] crc = null; }
        [Serializable] internal sealed class IndexTurn { public string art = null; public float[] euler = null; }
        // swings: the game slides this art's node from its rest at the parent's origin (the Magnum cylinder: +/-100 mm sideways
        // when open). While the skin is on, the slide is shown as a turn about a line instead (the crane): point and axis
        // in the node's rest frame (metres), the turn is angle (degrees) times the slide's component along `along` divided
        // by `travel` (metres), so the left-handed gun's opposite slide turns the other way. Looks only, like pivots.
        [Serializable] internal sealed class IndexSwing { public string art = null; public float[] point = null, axis = null, along = null; public float angle = 0, travel = 0; }
        sealed class Swing { public Vector3 Point, Axis, Along; public float Angle, Travel; }
        // pivot: where this art's skin geometry hinges, in the frame of the node the game rotates (see ApplyPivots).
        [Serializable] internal sealed class IndexArt { public string name = null; public IndexPart[] parts = null; public float[] pivot = null; }
        [Serializable] internal sealed class IndexPart { public int index = 0; public string part = null; public float[] offset = null; }

        sealed class Entry { public MeshFilter Filter; public MeshRenderer Renderer; public string Key, Profile, Art; public Mesh Original; public Material OriginalMaterial; public bool Copy, UseDefault, Shifted, LooseMagazine; public Vector3 LooseRest;
            string meshSkin; bool meshHas; int meshRound = -1; // ApplyPivots asks for the same answer every frame
            public bool HasMesh(string skin) { if (meshRound != choiceRound || !ReferenceEquals(meshSkin, skin)) { meshRound = choiceRound; meshSkin = skin; meshHas = HasSkinMesh(skin, Key); } return meshHas; } }
        static readonly List<Entry> entries = new List<Entry>();
        static readonly Dictionary<MeshFilter, Entry> byFilter = new Dictionary<MeshFilter, Entry>();
        static readonly Dictionary<string, List<Entry>> byProfile = new Dictionary<string, List<Entry>>(StringComparer.Ordinal);
        static readonly Dictionary<Mesh, string> originalKeys = new Dictionary<Mesh, string>();
        static readonly Dictionary<Material, string> virtualMaterials = new Dictionary<Material, string>(); // a code part's own material identifies copies made while it was ORIGINAL (the MK18 cube)
        static readonly Dictionary<string, Mesh> skinMeshes = new Dictionary<string, Mesh>(StringComparer.Ordinal);
        static int detailed;
        static readonly Dictionary<Mesh, string> skinKeys = new Dictionary<Mesh, string>();
        static readonly Dictionary<string, Material> materials = new Dictionary<string, Material>(StringComparer.Ordinal);
        static readonly HashSet<Material> skinMaterials = new HashSet<Material>();
        static readonly Dictionary<string, Texture2D> paints = new Dictionary<string, Texture2D>(StringComparer.Ordinal);
        static readonly Dictionary<string, IndexProfile> index = new Dictionary<string, IndexProfile>(StringComparer.Ordinal);
        static readonly Dictionary<string, string> selection = new Dictionary<string, string>(StringComparer.Ordinal);
        static readonly Dictionary<string, Vector3> pivots = new Dictionary<string, Vector3>(StringComparer.Ordinal);
        static readonly Dictionary<string, Quaternion> turns = new Dictionary<string, Quaternion>(StringComparer.Ordinal);
        static readonly Dictionary<string, Swing> swings = new Dictionary<string, Swing>(StringComparer.Ordinal);
        static readonly HashSet<string> modelled = new HashSet<string>(StringComparer.Ordinal); // profiles whose skin geometry loaded
        static readonly List<Entry> hinged = new List<Entry>();
        static readonly List<KeyValuePair<Transform, float>> virtualHosts = new List<KeyValuePair<Transform, float>>(); // gun models whose code-built parts may appear
        static bool prefsLoaded, started;
        static Shader shader, fineShader;
        static Runner runner;
        static Mesh builtinCube; static float nextCodeSearch;

        public static bool Loaded { get; private set; }
        public static string Failure { get; private set; }
        public static event Action Changed;
        public static int RegisteredParts { get { return entries.Count; } }

        sealed class Runner : MonoBehaviour { void LateUpdate() { Tick(); V052FarGun.Tick(); } }
        internal static MonoBehaviour Host { get { EnsureStarted(); return runner; } }

        // ---------- selection ----------
        public static bool IsSkinnable(string profile) { return Loaded && profile != null && modelled.Contains(profile); }
        public static IList<R26WeaponSkinOption> Options(string profile)
        {
            if (!IsSkinnable(profile)) return Array.Empty<R26WeaponSkinOption>();
            if (Loaded && optionsByProfile.TryGetValue(profile, out var cached)) return cached;
            var list = new List<R26WeaponSkinOption>();
            int free = 0; // the monster is the default and comes first, then the standard look, then what mastery opens
            foreach (var preset in Presets)
                if (Applies(preset, profile))
                {
                    var option = new R26WeaponSkinOption(preset.Id, preset.Label, true, preset.Free);
                    if (preset.Free) list.Insert(free++, option); else list.Add(option);
                }
            if (Loaded) return optionsByProfile[profile] = list.AsReadOnly();
            return list;
        }

        // What every gun wears is asked for by every part, every frame. The answers are kept until a choice, the index or the geometry changes.
        static readonly Dictionary<string, string> selectedNow = new Dictionary<string, string>(StringComparer.Ordinal), defaultNow = new Dictionary<string, string>(StringComparer.Ordinal);
        static int choiceRound;
        static void ForgetChoices() { selectedNow.Clear(); defaultNow.Clear(); choiceRound++; }
        public static string Selected(string profile)
        {
            if (profile != null && selectedNow.TryGetValue(profile, out var known)) return known;
            string worn = SelectedNow(profile); if (Loaded && profile != null) selectedNow[profile] = worn; return worn;
        }
        static string SelectedNow(string profile)
        {
            LoadPrefs(); string id;
            if (!IsSkinnable(profile)) return OriginalId;
            if (selection.TryGetValue(profile, out id) && Applies(Find(profile, id), profile)) return id;
            return DefaultFor(profile);
        }
        /// <summary>For films and captures: the looks a new player sees, whatever this computer has saved. Nothing is written.</summary>
        public static void ForgetSaved() { LoadPrefs(); selection.Clear(); ForgetChoices(); }
        public static string Effective(string profile) => Selected(profile);
        internal static string Effective(string profile, bool useDefault) => useDefault ? DefaultFor(profile) : Selected(profile);

        public static string Label(string skin) { if (skin == OriginalId) return OriginalLabel; var p = Find(null, skin); return p == null ? skin : p.Label; }
        public static bool Select(string profile, string skin)
        {
            if (!IsSkinnable(profile) || skin == null) return false;
            if (skin == DefaultPackId && !Applies(Find(profile, skin), profile)) skin = DefaultFor(profile); // "the default new model", whatever this gun calls it
            if (!Applies(Find(profile, skin), profile)) return false;
            LoadPrefs();
            selection[profile] = skin; ForgetChoices(); SavePrefs(); Refresh(); return true;
        }
        // A gun's own painted skin wins over a generic paint of the same id; profile null finds any preset with that id.
        static Preset Find(string profile, string id)
        {
            Preset generic = null;
            foreach (var p in Presets) if (p.Id == id) { if (p.Profile == null) generic = p; else if (profile == null || p.Profile == profile) return p; }
            return generic;
        }

        static void LoadPrefs()
        {
            if (prefsLoaded) return; prefsLoaded = true; ForgetChoices();
            string record = "";
            try { record = PlayerPrefs.GetString(PrefsKey, ""); } catch (Exception error) { Debug.LogWarning("Weapon skin preferences unreadable: " + error.Message); }
            foreach (var field in record.Split(';'))
            {
                int eq = field.IndexOf('='); if (eq < 1) continue;
                string key = field.Substring(0, eq), value = field.Substring(eq + 1);
                if (Profiles.Contains(key) && value != OriginalId && !value.StartsWith("pop_", StringComparison.Ordinal)) selection[key] = value; // checked when read: painted skins are only known once the index has loaded
            }
        }
        static void SavePrefs()
        {
            var fields = new List<string>();
            foreach (var pair in selection) fields.Add(pair.Key + "=" + pair.Value);
            try { PlayerPrefs.SetString(PrefsKey, string.Join(";", fields.ToArray())); PlayerPrefs.Save(); }
            catch (Exception error) { Debug.LogWarning("Weapon skin preferences not saved: " + error.Message); }
        }

        // ---------- registration (called by R23Visuals for every part it creates) ----------
        internal static void Register(string art, int part, MeshFilter filter, MeshRenderer renderer)
        {
            string profile;
            if (filter == null || renderer == null || !TryBuilderArtProfile(art, out profile)) return;
            EnsureStarted();
            var entry = new Entry { Filter = filter, Renderer = renderer, Key = art + "#" + part, Profile = profile, Art = art, Original = filter.sharedMesh, OriginalMaterial = renderer.sharedMaterial };
            Add(entry); if (entry.Original != null) originalKeys[entry.Original] = entry.Key;
            if (Loaded) { Apply(entry); if (pivots.ContainsKey(art) || turns.ContainsKey(art) || swings.ContainsKey(art)) hinged.Add(entry); } else ApplyBuilderOriginal(entry);
            // The gun model this part hangs under may get a code-built part a little later (see CodeArts).
            var host = filter.transform.parent;
            if (host != null) foreach (var v in CodeArts) if (v.Profile == profile) { bool known = false; foreach (var h in virtualHosts) if (h.Key == host) known = true; if (!known) virtualHosts.Add(new KeyValuePair<Transform, float>(host, Time.realtimeSinceStartup)); }
        }
        internal static void BindLooseMagazine(MeshRenderer seated, GameObject prop, bool fallbackWhenEmpty = true)
        {
            var source = seated.GetComponent<MeshFilter>();
            var filter = prop.AddComponent<MeshFilter>();
            var renderer = prop.AddComponent<MeshRenderer>();
            filter.sharedMesh = source.sharedMesh;
            renderer.sharedMaterial = seated.sharedMaterial;
            if (!byFilter.TryGetValue(source, out var original)) return;
            var copy = new Entry { Filter = filter, Renderer = renderer, Key = original.Key,
                Profile = original.Profile, Copy = true, LooseMagazine = fallbackWhenEmpty, LooseRest = prop.transform.localPosition,
                Original = original.Original, OriginalMaterial = original.OriginalMaterial };
            Add(copy);
            if (Loaded) Apply(copy);
        }

        static void Add(Entry entry)
        {
            entries.Add(entry); byFilter[entry.Filter] = entry;
            List<Entry> list; if (!byProfile.TryGetValue(entry.Profile, out list)) byProfile[entry.Profile] = list = new List<Entry>(); list.Add(entry);
        }
        static void RegisterCode(CodeArt art, int index, MeshFilter filter, MeshRenderer renderer)
        {
            if (filter == null || renderer == null || byFilter.ContainsKey(filter) || filter.gameObject.layer == R26WeaponSkinThumbnails.PictureLayer) return;
            string key = art.Art + "#" + index; var t = filter.transform;
            if (!codeRest.ContainsKey(key)) codeRest[key] = art.FixedRest(index) ?? Matrix4x4.TRS(t.localPosition, t.localRotation, t.localScale);
            var entry = new Entry { Filter = filter, Renderer = renderer, Key = key, Profile = art.Profile, Art = art.Art, Original = filter.sharedMesh, OriginalMaterial = renderer.sharedMaterial };
            Add(entry);
            // Copies made while ORIGINAL are found by the part's own material (never by mesh: primitives are shared), and only
            // where that material belongs to this one part (the MK18 cube's steel); the grapple's parts share theirs.
            if (art.Names.Length == 1 && entry.OriginalMaterial != null) virtualMaterials[entry.OriginalMaterial] = key;
            if (Loaded) Apply(entry); else ApplyBuilderOriginal(entry);
        }
        // A code part's skin mesh, mapped from model space into the part's rest frame (made once per part).
        static string SkinMeshKey(string skin, string key) { return !string.IsNullOrEmpty(skin) && skinMeshes.ContainsKey(skin + "|" + key) ? skin + "|" + key : key; }
        static bool HasSkinMesh(string skin, string key) { return skinMeshes.ContainsKey(SkinMeshKey(skin, key)); }
        static bool SkinMeshOf(string skin, string key, out Mesh mesh)
        {
            string meshKey = SkinMeshKey(skin, key);
            if (!skinMeshes.TryGetValue(meshKey, out mesh)) return false;
            Matrix4x4 rest; if (!codeRest.TryGetValue(key, out rest)) return true;
            Mesh mapped; if (codeMeshes.TryGetValue(meshKey, out mapped) && mapped != null) { mesh = mapped; return true; }
            mapped = UnityEngine.Object.Instantiate(mesh); mapped.name = mesh.name; mapped.hideFlags = HideFlags.DontSave;
            var inverse = rest.inverse; var normalTo = rest.transpose; var v = mapped.vertices; var n = mapped.normals; var tg = mapped.tangents;
            for (int i = 0; i < v.Length; i++) v[i] = inverse.MultiplyPoint3x4(v[i]);
            for (int i = 0; i < n.Length; i++) n[i] = normalTo.MultiplyVector(n[i]).normalized;
            for (int i = 0; i < tg.Length; i++) { var d = inverse.MultiplyVector(new Vector3(tg[i].x, tg[i].y, tg[i].z)).normalized; tg[i] = new Vector4(d.x, d.y, d.z, tg[i].w); }
            mapped.vertices = v; if (n.Length > 0) mapped.normals = n; if (tg.Length > 0) mapped.tangents = tg; mapped.RecalculateBounds();
            codeMeshes[meshKey] = mapped; skinKeys[mapped] = key; mesh = mapped; return true;
        }
        // The grapple gun is built in code under its own root, which carries R25GrappleMaterials.
        static void FindCodeGuns()
        {
            foreach (var root in UnityEngine.Object.FindObjectsByType<Ashfall.Integration.Playable.Traversal.R25GrappleMaterials>(FindObjectsInactive.Include))
                foreach (Transform child in root.transform) { CodeArt art; int index; if (MatchCode(child, out art, out index)) RegisterCode(art, index, child.GetComponent<MeshFilter>(), child.GetComponent<MeshRenderer>()); }
        }
        static readonly List<Mesh> deadMeshes = new List<Mesh>(); static readonly List<Material> deadMaterials = new List<Material>();
        static void Prune()
        {
            var watch = System.Diagnostics.Stopwatch.StartNew(); try { PruneNow(); } finally { LastPruneMilliseconds = watch.Elapsed.TotalMilliseconds; }
        }
        static void PruneNow()
        {
            PruneBuilderWeaponPaints();
            bool removed = false;
            for (int i = entries.Count - 1; i >= 0; i--) if (entries[i].Filter == null || entries[i].Renderer == null) { byFilter.Remove(entries[i].Filter); entries.RemoveAt(i); removed = true; }
            if (removed) foreach (var list in byProfile.Values) list.RemoveAll(e => e.Filter == null || e.Renderer == null);
            foreach (var mesh in originalKeys.Keys) if (mesh == null) deadMeshes.Add(mesh); foreach (var mesh in deadMeshes) originalKeys.Remove(mesh); deadMeshes.Clear();
            foreach (var material in virtualMaterials.Keys) if (material == null) deadMaterials.Add(material); foreach (var material in deadMaterials) virtualMaterials.Remove(material); deadMaterials.Clear();
        }

        // Finds copies of part meshes made since the last look (ground pickups, remote players' guns, offered magazines) and
        // the code-built handle, registers them and gives them the current skin. Rig parts of the menu pictures (layer 29)
        // are left alone: the pictures set their own meshes.
        // The whole scene at once: at every Refresh and before maps are released.
        static void Discover(bool includeInactive)
        {
            var watch = System.Diagnostics.Stopwatch.StartNew();
            try { Prune(); foreach (var filter in UnityEngine.Object.FindObjectsByType<MeshFilter>(includeInactive ? FindObjectsInactive.Include : FindObjectsInactive.Exclude)) Consider(filter); }
            finally { LastDiscoveryMilliseconds = watch.Elapsed.TotalMilliseconds; }
        }
        static double sweepWorst;
        static void Sweep(float now)
        {
            if (sweep == null) { if (now < nextDiscovery) return; sweep = UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude); sweepAt = 0; sweepWorst = 0; Prune(); }
            var watch = System.Diagnostics.Stopwatch.StartNew();
            for (int end = Math.Min(sweep.Length, sweepAt + SweepPerFrame); sweepAt < end; sweepAt++) Consider(sweep[sweepAt]);
            sweepWorst = Math.Max(sweepWorst, watch.Elapsed.TotalMilliseconds);
            if (sweepAt >= sweep.Length) { sweep = null; nextDiscovery = now + DiscoveryInterval; LastSweepFrameMilliseconds = sweepWorst; }
        }
        // Cheapest tests first: most filters in a scene are map geometry that matches no key.
        static void Consider(MeshFilter filter)
        {
            if (builtinCube == null) builtinCube = Resources.GetBuiltinResource<Mesh>("Cube.fbx");
            {
                if (filter == null || byFilter.ContainsKey(filter)) return;
                var mesh = filter.sharedMesh; if (mesh == null) return;
                string key; bool original = originalKeys.TryGetValue(mesh, out key);
                if (!original && !skinKeys.ContainsKey(mesh) && !ReferenceEquals(mesh, builtinCube)) return;
                if (filter.gameObject.layer == R26WeaponSkinThumbnails.PictureLayer) return;
                MeshRenderer renderer = null;
                if (!original && !skinKeys.TryGetValue(mesh, out key))
                {
                    if (!ReferenceEquals(mesh, builtinCube)) return;
                    renderer = filter.GetComponent<MeshRenderer>(); if (renderer == null) return;
                    if (!virtualMaterials.TryGetValue(BuilderWeaponSource(renderer.sharedMaterial), out key))
                    {
                        CodeArt art; int index; if (MatchCode(filter.transform, out art, out index)) RegisterCode(art, index, filter, renderer);
                        return;
                    }
                    original = true;
                }
                if (renderer == null) renderer = filter.GetComponent<MeshRenderer>(); if (renderer == null) return;
                string profile; if (!TryBuilderArtProfile(key.Substring(0, key.LastIndexOf('#')), out profile)) return;
                var copy = new Entry { Filter = filter, Renderer = renderer, Key = key, Profile = profile, Copy = true, Original = original ? mesh : null };
                var material = BuilderWeaponSource(renderer.sharedMaterial);
                copy.OriginalMaterial = IsOriginalMaterial(key, material) ? material : null;
                Add(copy);
                if (Loaded) Apply(copy); else ApplyBuilderOriginal(copy);
            }
        }
        // The MK18 handle is created by the gun's loader after all its art; look among the children of the models whose
        // parts registered, four times a second for up to two minutes (copy discovery catches a later one when shown).
        static float nextVirtualLook;
        static void FindVirtualParts()
        {
            if (Time.realtimeSinceStartup < nextVirtualLook) return; nextVirtualLook = Time.realtimeSinceStartup + .25f;
            for (int i = virtualHosts.Count - 1; i >= 0; i--)
            {
                var host = virtualHosts[i].Key; bool found = false;
                if (host != null) foreach (Transform child in host)
                {
                    CodeArt art; int index;
                    if (MatchCode(child, out art, out index)) { RegisterCode(art, index, child.GetComponent<MeshFilter>(), child.GetComponent<MeshRenderer>()); found = true; }
                }
                if (host == null || found || Time.realtimeSinceStartup - virtualHosts[i].Value > 120) virtualHosts.RemoveAt(i);
            }
        }

        // Re-applies the current choice to every registered part and to any new copy of a part mesh.
        public static void Refresh()
        {
            Prune();
            if (Loaded)
            {
                Discover(true); FindCodeGuns();
                foreach (var entry in entries) Apply(entry);
                hinged.Clear(); foreach (var entry in entries) if (!entry.Copy && entry.Art != null && (pivots.ContainsKey(entry.Art) || turns.ContainsKey(entry.Art) || swings.ContainsKey(entry.Art))) hinged.Add(entry);
                UpdateTextures(false);
            }
            if (Changed != null) Changed();
        }
        // A skin may hinge about its own pivot. The game turns a node (the DT11 barrels node) about that node's origin,
        // which for the DT11 lies 17.5 cm below the bores, so opened barrels leave the receiver. A part that sits directly
        // under such a node is offset every frame by (R^-1 q - q), R being the node's local rotation and q the pivot in
        // the node's frame: the part then turns about q. Only the looks move; interaction code can opt in to the same offset via ActiveArtPivot.
        // Runs before every camera render (also manual Camera.Render), after all gameplay code has posed the node.
        // A skin may also turn source art it does not replace: the DT11's offered and held shell pair lies side by side
        // for the original side-by-side gun and is turned a quarter about the shell axis for the over/under skin.
        // Where the maps stream (the Quest), a load takes several frames whatever starts it, so the look in LateUpdate is enough.
        static void BeforeRender(ScriptableRenderContext context, List<Camera> cameras) { ApplyPivots(); if (SynchronousTextureLoads) UpdateTextures(true); }
        internal static Vector3 ActiveArtPivot(string profile, string art, int part)
        {
            Vector3 pivot; string skin = Effective(profile);
            return modelled.Contains(profile) && skin != OriginalId &&
                pivots.TryGetValue(art, out pivot) && HasSkinMesh(skin, art + "#" + part) ? pivot : Vector3.zero;
        }
        static void ApplyPivots()
        {
            for (int i = hinged.Count - 1; i >= 0; i--)
            {
                var entry = hinged[i]; if (entry.Filter == null) { hinged.RemoveAt(i); continue; }
                var part = entry.Filter.transform; var node = part.parent; Vector3 q = Vector3.zero; Quaternion turn = Quaternion.identity;
                string skin = Effective(entry.Profile);
                bool skinned = node != null && modelled.Contains(entry.Profile) && skin != OriginalId;
                bool pivoted = skinned && pivots.TryGetValue(entry.Art, out q) && entry.HasMesh(skin), turned = skinned && turns.TryGetValue(entry.Art, out turn);
                Swing swing = null; bool swung = skinned && swings.TryGetValue(entry.Art, out swing);
                if (!pivoted && !turned && !swung && !entry.Shifted) continue;
                Vector3 offset = pivoted ? Quaternion.Inverse(node.localRotation) * q - q : Vector3.zero; if (!turned) turn = Quaternion.identity;
                if (swung)
                {
                    // The game put the node at slide d; show it at rest turned about the swing line instead: in the node's
                    // frame the part sits at Rn^-1 (p - R p - d) turned by Rn^-1 R (Rn: the node's own rotation, normally none).
                    Vector3 d = node.localPosition; float f = swing.Travel > 0 ? Mathf.Clamp(Vector3.Dot(d, swing.Along) / swing.Travel, -1, 1) : 0;
                    var r = Quaternion.AngleAxis(swing.Angle * f, swing.Axis); var back = Quaternion.Inverse(node.localRotation);
                    offset = back * (swing.Point - r * swing.Point - d); turn = back * r;
                }
                if (part.localPosition != offset) part.localPosition = offset;
                if (part.localRotation != turn) part.localRotation = turn;
                entry.Shifted = pivoted || turned || swung;
            }
        }
        static bool IsOriginalMaterial(string key, Material material)
        {
            if (material == null) return false;
            foreach (var entry in entries) if (!entry.Copy && entry.Key == key && entry.OriginalMaterial == material) return true;
            return false;
        }
        static void ResolveOriginal(Entry entry)
        {
            if (entry.Original != null && entry.OriginalMaterial != null) return;
            foreach (var other in entries)
                if (!other.Copy && other.Key == entry.Key && other.Original != null && other.OriginalMaterial != null)
                { if (entry.Original == null) entry.Original = other.Original; if (entry.OriginalMaterial == null) entry.OriginalMaterial = other.OriginalMaterial; return; }
        }
        static void Apply(Entry entry)
        {
            if (entry.Filter == null || entry.Renderer == null) return;
            string skin = Effective(entry.Profile, entry.UseDefault); Mesh mesh; Material material;
            if (skin != OriginalId && SkinMeshOf(skin, entry.Key, out mesh))
            {
                material = MaterialFor(skin, entry.Profile, false);
            }
            else
            {
                if (!HasSkinMesh(skin, entry.Key) && entry.Filter.sharedMesh != null && !skinKeys.ContainsKey(entry.Filter.sharedMesh)) { ApplyBuilderOriginal(entry); return; } // a kept source part
                ResolveOriginal(entry); mesh = entry.Original; material = entry.OriginalMaterial;
                if (mesh == null) return;
            }
            if (entry.LooseMagazine)
                entry.Filter.transform.localPosition = mesh.vertexCount > 0 ? -mesh.bounds.center : entry.LooseRest;
            if (entry.Filter.sharedMesh != mesh) entry.Filter.sharedMesh = mesh;
            if (material == null) return;
            var current = entry.Renderer.sharedMaterial; var source = BuilderWeaponSource(current);
            if (source != entry.OriginalMaterial && !skinMaterials.Contains(source) && !(entry.Copy && entry.OriginalMaterial == null && IsOriginalMaterial(entry.Key, source))) return; // rarity rims and other overlays
            bool dim = R26PickupDimming.SourceOf(current) != current;
            var next = LacquerSurface(entry, material, dim) ?? BuilderWeaponSurface(entry.Profile, material, dim); // V030MasteryFinish.cs
            if (current != next) entry.Renderer.sharedMaterial = next;
        }

        // ---------- painted-skin textures: loaded while shown, released when not ----------
        // A painted skin's two 2048 maps cost 44.7 MB as RGBA32 with mipmaps, about 1 GB for 22 guns. So they are loaded
        // only while a renderer that wears the skin is active (the held gun, its offered magazine, a pickup on the ground,
        // a remote player's gun, the lobby gallery) or a menu picture is being made, and released ReleaseDelay seconds
        // after the last one goes. Where the GPU samples ASTC (Quest) they come pre-compressed from <gun>-<skin>.r26t
        // (fine/texpack.py: albedo ASTC 6x6, surface 5x5, 6.1 MB with mips, nothing to decode); elsewhere from the PNGs,
        // exactly as before. Every skin keeps a 64 x 64 proxy pair (44 KB) bound while the full maps are away, so a gun
        // that appears before its maps arrive is blurred for a few frames, never grey. Where StreamingAssets is a plain
        // folder (desktop, editor) the maps load synchronously before the frame renders, so no frame shows the proxy.
        sealed class FineTextures
        {
            public string Profile, Skin, AlbedoFile, SurfaceFile, AstcFile, ProxyFile; public long AlbedoCrc = -1, SurfaceCrc = -1;
            public Texture2D Albedo, Surface, ProxyAlbedo, ProxySurface; public Material Material, Studio;
            public long Bytes, ProxyBytes; public string Source; public int Holds, Generation, SeenRound; public bool Loading; public float LastShown = -1e6f, FailedAt = -1e6f;
        }
        static readonly List<FineTextures> fineSets = new List<FineTextures>();
        static readonly int AlbedoId = Shader.PropertyToID("_AlbedoTex"), SurfaceId = Shader.PropertyToID("_SurfaceTex");
        static float nextDiscovery; static MeshFilter[] sweep; static int sweepAt;
        static int astcSupport = -1;

        // Tuning and diagnostics (headset checks, harnesses).
        public static float TextureReleaseDelay = 5f;
        // New copies (pickups, remote players' guns) are looked for by one sweep of the scene's active mesh filters every
        // DiscoveryInterval seconds, SweepPerFrame filters a frame, so no frame pays for the whole scene.
        public static float DiscoveryInterval = 2f;
        public static int SweepPerFrame = 256;
        // Desktop: the maps of every painted skin that can be on screen (Wearable) are loaded once after start-up (one per frame) and kept.
        // A 2048 PNG pair takes 150-250 ms to decode, so loading on first sight would freeze the game when the starter
        // table appears; memory is not the constraint there. Elsewhere (the Quest) maps load lazily and are released.
        static bool? preload;
        public static bool PreloadPaintedTextures { get { if (preload == null) preload = SynchronousTextureLoads; return preload.Value; } set { preload = value; } }
        public static bool UseCompressedTextures = true;                 // false: always the PNGs (A/B in the headset)
        // Hard ceiling for full-resolution maps where they stream (the Quest). With ASTC every skin shown at once stays far
        // below it (about 6.1 MB a 2048 gun); it is there for the PNG fallback (44.7 MB a 2048 gun): a skin whose maps
        // would cross it keeps its 64 px proxy until others are released. Desktop (preloaded) has no ceiling.
        public static long StreamedTextureBudget = 192L * 1024 * 1024;
        static bool? synchronousLoads;
        public static bool SynchronousTextureLoads { get { if (synchronousLoads == null) synchronousLoads = !Application.streamingAssetsPath.Contains("://"); return synchronousLoads.Value; } set { synchronousLoads = value; } }
        public static bool CompressedTexturesSupported { get { if (astcSupport < 0) astcSupport = SystemInfo.SupportsTextureFormat(TextureFormat.ASTC_4x4) && SystemInfo.SupportsTextureFormat(TextureFormat.ASTC_6x6) ? 1 : 0; return astcSupport == 1; } set { astcSupport = value ? 1 : 0; } }
        public static double LastDiscoveryMilliseconds { get; private set; }
        public static double LastSweepFrameMilliseconds { get; private set; } // the dearest frame of the last sweep
        public static double LastPruneMilliseconds { get; private set; }
        // What the engine itself reports for the resident painted-skin maps and proxies (development builds and the editor).
        public static long MeasuredTextureBytes { get { long sum = 0; foreach (var s in fineSets) foreach (var t in new[] { s.Albedo, s.Surface, s.ProxyAlbedo, s.ProxySurface }) if (t != null) sum += UnityEngine.Profiling.Profiler.GetRuntimeMemorySizeLong(t); return sum; } }
        public static long PaintedTextureBytes { get { long sum = 0; foreach (var s in fineSets) sum += s.Bytes; return sum; } }
        public static long ProxyTextureBytes { get { long sum = 0; foreach (var s in fineSets) sum += s.ProxyBytes; return sum; } }
        public static int PaintedSkinsResident { get { int n = 0; foreach (var s in fineSets) if (s.Albedo != null) n++; return n; } }
        // "none", "loading", "ASTC" or "PNG" for the painted skin of this gun; null when the gun has no such skin.
        public static string PaintedTextureState(string profile, string skin)
        {
            var set = FineSet(profile, skin); if (set == null) return null;
            return set.Albedo != null ? set.Source : set.Loading ? "loading" : "none";
        }
        public static string TextureReport()
        {
            var parts = new List<string>();
            foreach (var s in fineSets) parts.Add(s.Profile + "/" + s.Skin + "=" + (s.Albedo != null ? s.Source + " " + Mb(s.Bytes) : s.Loading ? "loading" : "none"));
            return "R26 painted skin textures: " + PaintedSkinsResident + " of " + fineSets.Count + " resident, " + Mb(PaintedTextureBytes) + " + proxies " + Mb(ProxyTextureBytes) + " [" + string.Join(", ", parts.ToArray()) + "]";
        }
        static string Mb(long bytes) { return (bytes / 1048576f).ToString("0.0") + " MB"; }

        static FineTextures FineSet(string profile, string skin) { var p = Find(profile, skin); return p != null && p.Profile == profile ? p.Fine : null; }
        // Menu pictures: keep a skin's full maps while its picture is made.
        internal static void HoldTextures(string profile, string skin, bool hold)
        {
            var set = FineSet(profile, skin); if (set == null) return;
            set.Holds = Math.Max(0, set.Holds + (hold ? 1 : -1)); set.LastShown = Time.realtimeSinceStartup;
            if (hold && set.Albedo == null && !set.Loading) Load(set);
        }
        internal static bool PictureMapsAvailable(string profile, string skin, out bool failed)
        {
            failed = false;
            var set = FineSet(profile, skin);
            if (set == null) return true;
            failed = set.Albedo == null && !set.Loading && Time.realtimeSinceStartup - set.FailedAt < 30;
            return set.Albedo != null;
        }

        static void Tick()
        {
            if (!Loaded) return;
            if (virtualHosts.Count > 0) FindVirtualParts();
            float now = Time.realtimeSinceStartup;
            if (now >= nextCodeSearch) { nextCodeSearch = now + 2; foreach (var p in CodeOnly) if (OwnSkins.Contains(p)) { FindCodeGuns(); break; } }
            if (fineSets.Count == 0) return;
            if (PreloadPaintedTextures)
            {
                foreach (var set in fineSets) if (set.Albedo == null && !set.Loading && now - set.FailedAt > 30 && Wearable(set)) { Load(set); break; } // one per frame
                return;
            }
            Sweep(now);
            UpdateTextures(false);
        }
        // A gun in the scene wears its default skin or the one the player gave it, nothing else: with three painted skins a gun the rest would
        // only fill a PC's graphics memory (43 MB each). A new choice in the menu loads on the next frame, a menu picture when it is made.
        static bool Wearable(FineTextures set) { return set.Holds > 0 || set.Skin == Effective(set.Profile, false) || set.Skin == Effective(set.Profile, true); }
        // Loads what is shown; outside a render, also releases what has not been shown for ReleaseDelay seconds (after a
        // fresh look for copies that might still wear it).
        static void UpdateTextures(bool rendering)
        {
            if (!Loaded || fineSets.Count == 0) return;
            float now = Time.realtimeSinceStartup; List<FineTextures> idle = null; bool keep = PreloadPaintedTextures;
            if (!LookAtWorn(rendering || SynchronousTextureLoads)) return;
            foreach (var set in fineSets)
            {
                if (set.Holds > 0 || set.SeenRound == seenRound) { set.LastShown = now; if (set.Albedo == null && !set.Loading && now - set.FailedAt > 30) Load(set); }
                else if (!rendering && !keep && set.Albedo != null && !set.Loading && now - set.LastShown > TextureReleaseDelay) { if (idle == null) idle = new List<FineTextures>(); idle.Add(set); }
            }
            if (idle == null) return;
            Discover(false); sweep = null; nextDiscovery = now + DiscoveryInterval;
            foreach (var set in idle) if (Shown(set)) set.LastShown = now; else Release(set);
        }
        static bool Shown(FineTextures set) { return set.Holds > 0 || ShowingRenderer(set) != null; }
        // Every part in sight marks the one painted skin it wears: one walk over the parts, not one for each of the 130 skins.
        static readonly Dictionary<Material, FineTextures> fineByMaterial = new Dictionary<Material, FineTextures>(); static int seenRound;
        // Where the maps stream, a third of the parts each frame (the load itself takes several); true when the walk is complete.
        static int lookAt;
        static bool LookAtWorn(bool whole)
        {
            if (whole || lookAt >= entries.Count) lookAt = 0; if (lookAt == 0) seenRound++;
            int stop = whole ? entries.Count : Math.Min(entries.Count, lookAt + entries.Count / 3 + 1), from = lookAt; lookAt = stop >= entries.Count ? 0 : stop;
            for (int i = from; i < stop; i++)
            {
                var entry = entries[i]; var renderer = entry.Renderer; if (renderer == null || !renderer.enabled || !renderer.gameObject.activeInHierarchy) continue;
                var material = BuilderWeaponSource(renderer.sharedMaterial); if (material is null || !fineByMaterial.TryGetValue(material, out var set) || set.SeenRound == seenRound) continue;
                if (set.Profile == entry.Profile && Effective(set.Profile, entry.UseDefault) == set.Skin) set.SeenRound = seenRound;
            }
            return lookAt == 0;
        }
        static Renderer ShowingRenderer(FineTextures set)
        {
            if (set.Material == null) return null;
            List<Entry> list; if (!byProfile.TryGetValue(set.Profile, out list)) return null;
            for (int i = 0; i < list.Count; i++)
            {
                var entry = list[i];
                var renderer = entry.Renderer; if (renderer == null || !renderer.enabled || !renderer.gameObject.activeInHierarchy) continue;
                var material = renderer.sharedMaterial;
                if (ReferenceEquals(BuilderWeaponSource(material), set.Material) && Effective(set.Profile, entry.UseDefault) == set.Skin) return renderer;
            }
            return null;
        }
        // Why a painted skin's maps are resident: "menu picture", the path of one renderer that shows it, or null.
        public static Renderer ShownRenderer(string profile, string skin) { var set = FineSet(profile, skin); return set == null ? null : ShowingRenderer(set); }
        public static string ShownBy(string profile, string skin)
        {
            var set = FineSet(profile, skin); if (set == null) return null; if (set.Holds > 0) return "menu picture";
            var renderer = ShowingRenderer(set); if (renderer == null) return null;
            string path = renderer.name; for (var t = renderer.transform.parent; t != null; t = t.parent) path = t.name + "/" + path; return path;
        }
        // Streamed loads run one at a time, so a crowd of guns appearing together (the starter table, a full lobby) costs
        // one upload per frame or two instead of a long stall; each shows its proxy until its turn.
        static readonly Queue<FineTextures> streamQueue = new Queue<FineTextures>(); static bool streaming;
        static void Load(FineTextures set)
        {
            if (SynchronousTextureLoads) { LoadNow(set); return; }
            set.Loading = true; streamQueue.Enqueue(set); if (!streaming) { streaming = true; Host.StartCoroutine(Stream()); }
        }
        static IEnumerator Stream()
        {
            try { while (streamQueue.Count > 0) { var set = streamQueue.Dequeue(); yield return LoadLater(set); yield return null; } }
            finally { streaming = false; }
        }
        static bool WantCompressed(FineTextures set) { return UseCompressedTextures && set.AstcFile != null && CompressedTexturesSupported; }
        static void LoadNow(FineTextures set)
        {
            float start = Time.realtimeSinceStartup; Texture2D albedo = null, surface = null; string source = "PNG";
            try
            {
                if (WantCompressed(set))
                {
                    try { ReadCompressed(set, ContentPacks.ReadNow(SkinPath(set.AstcFile)), out albedo, out surface); source = "ASTC"; }
                    catch (Exception error) { Debug.LogWarning("Weapon skin " + set.AstcFile + " unusable, using the PNGs: " + error.Message); }
                }
                if (albedo == null)
                {
                    albedo = DecodePng(ContentPacks.ReadNow(SkinPath(set.AlbedoFile)), set.AlbedoFile, false);
                    surface = DecodePng(ContentPacks.ReadNow(SkinPath(set.SurfaceFile)), set.SurfaceFile, true);
                }
                Finish(set, albedo, surface, source, start);
            }
            catch (Exception error) { Destroy(albedo); Destroy(surface); set.FailedAt = Time.realtimeSinceStartup; Debug.LogWarning("Weapon skin textures " + set.Profile + "/" + set.Skin + " not loaded; the proxy stays: " + error.Message); }
        }
        static IEnumerator LoadLater(FineTextures set)
        {
            float start = Time.realtimeSinceStartup; int generation = set.Generation; Texture2D albedo = null, surface = null; string source = "PNG";
            byte[] a = null, s = null; string error = null;
            if (WantCompressed(set))
            {
                yield return FetchSoft(set.AstcFile, (bytes, e) => { a = bytes; error = e; });
                if (a != null && !WithinBudget(set, a.Length)) { set.Loading = false; yield break; }
                if (a != null) { try { ReadCompressed(set, a, out albedo, out surface); source = "ASTC"; } catch (Exception e) { error = e.Message; } }
                if (albedo == null) Debug.LogWarning("Weapon skin " + set.AstcFile + " unusable, using the PNGs: " + error);
                a = null; error = null;
            }
            if (albedo == null)
            {
                yield return FetchSoft(set.AlbedoFile, (bytes, e) => { a = bytes; error = error ?? e; });
                yield return FetchSoft(set.SurfaceFile, (bytes, e) => { s = bytes; error = error ?? e; });
                if (error == null && !WithinBudget(set, PngFootprint(a) + PngFootprint(s))) { set.Loading = false; yield break; }
                if (error == null) { try { albedo = DecodePng(a, set.AlbedoFile, false); surface = DecodePng(s, set.SurfaceFile, true); } catch (Exception e) { error = e.Message; } }
            }
            set.Loading = false;
            if (error != null || albedo == null || surface == null)
            { Destroy(albedo); Destroy(surface); set.FailedAt = Time.realtimeSinceStartup; Debug.LogWarning("Weapon skin textures " + set.Profile + "/" + set.Skin + " not loaded; the proxy stays: " + error); yield break; }
            if (generation != set.Generation || set.Albedo != null) { Destroy(albedo); Destroy(surface); yield break; }
            Finish(set, albedo, surface, source, start);
        }
        static bool WithinBudget(FineTextures set, long bytes)
        {
            if (PaintedTextureBytes + bytes <= StreamedTextureBudget) return true;
            set.FailedAt = Time.realtimeSinceStartup; // try again in 30 s, when other skins may have been released
            Debug.LogWarning("R26 weapon skin textures: " + set.Profile + "/" + set.Skin + " keeps its proxy: " + Mb(bytes) + " more would pass the " + Mb(StreamedTextureBudget) + " budget (resident " + Mb(PaintedTextureBytes) + ")");
            return false;
        }
        // RGBA32 with mips for a PNG of this size (width and height from its header), the cost of decoding it.
        static long PngFootprint(byte[] png)
        {
            if (png == null || png.Length < 24) return 0;
            long w = (png[16] << 24) | (png[17] << 16) | (png[18] << 8) | png[19], h = (png[20] << 24) | (png[21] << 16) | (png[22] << 8) | png[23];
            return w * h * 4 * 4 / 3;
        }
        static void Finish(FineTextures set, Texture2D albedo, Texture2D surface, string source, float start)
        {
            set.Albedo = albedo; set.Surface = surface; set.Source = source; set.Bytes = Footprint(albedo) + Footprint(surface); set.LastShown = Time.realtimeSinceStartup; Bind(set);
            Debug.Log("R26 weapon skin textures: " + set.Profile + "/" + set.Skin + " loaded (" + source + ", " + Mb(set.Bytes) + ", " + Mathf.RoundToInt((Time.realtimeSinceStartup - start) * 1000) + " ms); resident " + Mb(PaintedTextureBytes) + " in " + PaintedSkinsResident + " skins");
        }
        static void Release(FineTextures set)
        {
            set.Generation++; var albedo = set.Albedo; var surface = set.Surface; long bytes = set.Bytes;
            set.Albedo = set.Surface = null; set.Bytes = 0; set.Source = null; Bind(set); Destroy(albedo); Destroy(surface);
            Debug.Log("R26 weapon skin textures: " + set.Profile + "/" + set.Skin + " released (" + Mb(bytes) + "); resident " + Mb(PaintedTextureBytes) + " in " + PaintedSkinsResident + " skins");
        }
        // Puts the best maps the skin has on its materials, and on the pickups' dimmed copies of them.
        static void Bind(FineTextures set)
        {
            Texture albedo = set.Albedo != null ? set.Albedo : set.ProxyAlbedo, surface = set.Surface != null ? set.Surface : set.ProxySurface;
            foreach (var material in new[] { set.Material, set.Studio })
            {
                if (material == null) continue;
                material.SetTexture(AlbedoId, albedo); material.SetTexture(SurfaceId, surface);
                if (material == set.Material) { var dimmed = R26PickupDimming.DimmedOf(material); dimmed.SetTexture(AlbedoId, albedo); dimmed.SetTexture(SurfaceId, surface); BindBuilderWeaponTextures(set.Profile, material, albedo, surface); BindLacquer(material, albedo, surface); }
            }
        }
        static void Destroy(UnityEngine.Object value) { if (value != null) UnityEngine.Object.Destroy(value); }
        static long Footprint(Texture2D texture)
        {
            if (texture == null) return 0; long sum = 0; int w = texture.width, h = texture.height, block = AstcBlock(texture.format);
            for (int i = 0; i < texture.mipmapCount; i++, w = Math.Max(1, w / 2), h = Math.Max(1, h / 2)) sum += block > 0 ? (long)((w + block - 1) / block) * ((h + block - 1) / block) * 16 : (long)w * h * 4;
            return sum;
        }
        static int AstcBlock(TextureFormat format)
        {
            switch (format) { case TextureFormat.ASTC_4x4: return 4; case TextureFormat.ASTC_5x5: return 5; case TextureFormat.ASTC_6x6: return 6; case TextureFormat.ASTC_8x8: return 8; case TextureFormat.ASTC_10x10: return 10; case TextureFormat.ASTC_12x12: return 12; default: return 0; }
        }
        static Texture2D DecodePng(byte[] bytes, string name, bool linear)
        {
            // Painted skins: the surface map (normal + smoothness) is linear data; both maps are atlases, so they clamp.
            var texture = new Texture2D(2, 2, TextureFormat.RGBA32, true, linear) { name = "R26 weapon paint " + name, wrapMode = TextureWrapMode.Clamp, anisoLevel = 4, hideFlags = HideFlags.DontSave };
            texture.filterMode = FilterMode.Trilinear;
            if (!texture.LoadImage(bytes, true)) { UnityEngine.Object.Destroy(texture); throw new InvalidDataException(name); }
            return texture;
        }
        static void ReadCompressed(FineTextures set, byte[] data, out Texture2D albedo, out Texture2D surface)
        {
            int offset = 0; albedo = surface = null;
            try { albedo = ReadR26T(data, ref offset, 0, set.AlbedoCrc, set.AstcFile); surface = ReadR26T(data, ref offset, 1, set.SurfaceCrc, set.AstcFile); if (offset != data.Length) throw new InvalidDataException(set.AstcFile + ": trailing data"); }
            catch { Destroy(albedo); Destroy(surface); albedo = surface = null; throw; }
        }
        // One R26T record (tools/gunskins/fine/texpack.py): 48-byte header, then the mip levels in Unity's layout.
        static Texture2D ReadR26T(byte[] data, ref int offset, int kind, long crc, string name)
        {
            if (data.Length - offset < 48 || data[offset] != 'R' || data[offset + 1] != '2' || data[offset + 2] != '6' || data[offset + 3] != 'T') throw new InvalidDataException(name + ": not an R26T texture");
            int at = offset + 4;
            int version = BitConverter.ToInt32(data, at), format = BitConverter.ToInt32(data, at + 4), bx = BitConverter.ToInt32(data, at + 8), by = BitConverter.ToInt32(data, at + 12);
            int width = BitConverter.ToInt32(data, at + 16), height = BitConverter.ToInt32(data, at + 20), mips = BitConverter.ToInt32(data, at + 24), flags = BitConverter.ToInt32(data, at + 28);
            uint source = BitConverter.ToUInt32(data, at + 32); int recordKind = BitConverter.ToInt32(data, at + 36), bytes = BitConverter.ToInt32(data, at + 40);
            if (version != 1 || recordKind != kind) throw new InvalidDataException(name + ": R26T version " + version + " kind " + recordKind);
            if (crc >= 0 && source != (uint)crc) throw new InvalidDataException(name + " was made from other PNGs (stale)");
            TextureFormat textureFormat;
            if (format == 1 && bx == 1 && by == 1) textureFormat = TextureFormat.RGBA32;
            else if (format == 0 && bx == by && bx == 4) textureFormat = TextureFormat.ASTC_4x4;
            else if (format == 0 && bx == by && bx == 5) textureFormat = TextureFormat.ASTC_5x5;
            else if (format == 0 && bx == by && bx == 6) textureFormat = TextureFormat.ASTC_6x6;
            else if (format == 0 && bx == by && bx == 8) textureFormat = TextureFormat.ASTC_8x8;
            else throw new InvalidDataException(name + ": R26T format " + format + " " + bx + "x" + by);
            if (width < 1 || height < 1 || width > 8192 || height > 8192 || mips < 1 || mips > 14) throw new InvalidDataException(name + ": R26T size");
            long expect = 0;
            for (int i = 0, w = width, h = height; i < mips; i++, w = Math.Max(1, w / 2), h = Math.Max(1, h / 2)) expect += format == 1 ? (long)w * h * 4 : (long)((w + bx - 1) / bx) * ((h + by - 1) / by) * 16;
            if (expect != bytes || data.Length - offset - 48 < bytes) throw new InvalidDataException(name + ": R26T level sizes");
            var texture = new Texture2D(width, height, textureFormat, mips, (flags & 1) != 0, true) { name = "R26 weapon paint " + name + (kind == 0 ? " albedo" : " surface"), wrapMode = TextureWrapMode.Clamp, anisoLevel = 4, hideFlags = HideFlags.DontSave };
            texture.filterMode = FilterMode.Trilinear;
            try
            {
                var raw = texture.GetRawTextureData<byte>(); if (raw.Length != bytes) throw new InvalidDataException(name + ": texture holds " + raw.Length + " bytes, file " + bytes);
                NativeArray<byte>.Copy(data, offset + 48, raw, 0, bytes); texture.Apply(false, true);
            }
            catch { UnityEngine.Object.Destroy(texture); throw; }
            offset += 48 + bytes; return texture;
        }

        // ---------- data ----------
        internal static bool TryGetSkinMesh(string art, int part, out Mesh mesh) { return SkinMeshOf(null, art + "#" + part, out mesh); }
        // Menu pictures: a code part's rest pose may first be seen on the picture rig.
        internal static bool TryGetSkinMesh(string skin, string art, int part, Transform at, out Mesh mesh)
        {
            string key = art + "#" + part; var code = CodeArtFor(art, part);
            if (code != null && !codeRest.ContainsKey(key) && HasSkinMesh(skin, key)) codeRest[key] = code.FixedRest(part) ?? Matrix4x4.TRS(at.localPosition, at.localRotation, at.localScale);
            return SkinMeshOf(skin, key, out mesh);
        }
        internal static IndexProfile ProfileData(string profile) { IndexProfile row; return index.TryGetValue(profile, out row) ? row : null; }
        internal static Material MaterialFor(string skin, string profile, bool studio)
        {
            var preset = Find(profile, skin); if (preset == null || shader == null) return null;
            string key = skin + "|" + (preset.Mode == 3 || (preset.Mode == 1 && skin == "factory") ? profile : "") + (studio ? "|studio" : "");
            Material material; if (materials.TryGetValue(key, out material) && material != null) return material;
            if (preset.Mode == 3)
            {
                if (fineShader == null || preset.Fine == null) return null;
                material = new Material(fineShader) { name = "R26 weapon skin " + key, hideFlags = HideFlags.DontSave }; material.SetFloat("_Studio", studio ? 1 : 0);
                if (studio) preset.Fine.Studio = material; else { preset.Fine.Material = material; fineByMaterial[material] = preset.Fine; }
                materials[key] = material; skinMaterials.Add(material); Bind(preset.Fine); return material;
            }
            material = new Material(shader) { name = "R26 weapon skin " + key, hideFlags = HideFlags.DontSave };
            material.SetFloat("_Mode", preset.Mode); material.SetFloat("_PaintScale", preset.Scale); material.SetFloat("_PaintMetallic", preset.Metallic);
            material.SetFloat("_PaintSmoothness", preset.Smoothness); material.SetFloat("_MetalKeep", preset.MetalKeep); material.SetFloat("_Studio", studio ? 1 : 0);
            Color paint = preset.Paint;
            if (skin == "factory") { var row = ProfileData(profile); paint = row != null && row.packColor != null && row.packColor.Length >= 3 ? new Color(row.packColor[0], row.packColor[1], row.packColor[2]) : new Color(.25f, .21f, .2f); }
            material.SetColor("_PaintColor", QualitySettings.activeColorSpace == ColorSpace.Linear ? paint.linear : paint);
            Texture2D texture; if (preset.Texture != null && paints.TryGetValue(preset.Texture, out texture)) material.SetTexture("_PaintTex", texture);
            materials[key] = material; skinMaterials.Add(material); return material;
        }

        static void EnsureStarted()
        {
            if (started) return; started = true;
            var go = new GameObject("R26 weapon skins") { hideFlags = HideFlags.HideAndDontSave };
            UnityEngine.Object.DontDestroyOnLoad(go); runner = go.AddComponent<Runner>(); runner.StartCoroutine(LoadAll());
            RenderPipelineManager.beginContextRendering += BeforeRender;
        }
        static string SkinPath(string file) { return Application.streamingAssetsPath + "/PlayableR23/WeaponSkins/" + file; }
        static IEnumerator Fetch(string file, Action<byte[]> done)
        {
            string url = SkinPath(file); if (!url.Contains("://")) url = new Uri(url).AbsoluteUri;
            using (var request = ContentRequest.Get(url))
            {
                yield return request.SendWebRequest();
                if (request.result != UnityWebRequest.Result.Success) throw new IOException("Weapon skin " + file + ": " + request.error);
                done(request.downloadHandler.data);
            }
        }
        static IEnumerator FetchSoft(string file, Action<byte[], string> done)
        {
            string url = SkinPath(file); if (!url.Contains("://")) url = new Uri(url).AbsoluteUri;
            using (var request = ContentRequest.Get(url))
            {
                yield return request.SendWebRequest();
                if (request.result != UnityWebRequest.Result.Success) done(null, file + ": " + request.error); else done(request.downloadHandler.data, null);
            }
        }
        static IEnumerator LoadAll()
        {
            var work = new Stack<IEnumerator>(); work.Push(LoadCore());
            while (work.Count > 0)
            {
                object value; bool more;
                try { more = work.Peek().MoveNext(); value = more ? work.Peek().Current : null; }
                catch (Exception error) { Failure = error.Message; Debug.LogWarning("Weapon skins unavailable; guns keep their original look: " + error); yield break; }
                if (!more) { work.Pop(); continue; }
                var nested = value as IEnumerator; if (nested != null) work.Push(nested); else yield return value;
            }
            Loaded = true; ForgetChoices(); Refresh();
            int compressed = 0; foreach (var s in fineSets) if (s.AstcFile != null) compressed++;
            Debug.Log("R26 weapon skins loaded: " + index.Count + " guns, " + skinMeshes.Count + " part meshes (" + detailed + " with simpler versions), " + paints.Count + " paint textures, " + fineSets.Count + " painted skins (" + compressed + " with ASTC maps, "
                + (UseCompressedTextures && CompressedTexturesSupported ? "used here" : "PNG here") + ", " + (SynchronousTextureLoads ? "synchronous" : "streamed") + ", proxies " + Mb(ProxyTextureBytes) + "), "
                + pivots.Count + " hinged arts, " + turns.Count + " turned arts, " + swings.Count + " swung arts.");
        }
        static IEnumerator LoadCore()
        {
            shader = Resources.Load<Shader>("R26WeaponSkin");
            if (shader == null || !shader.isSupported) throw new InvalidOperationException("R26WeaponSkin shader unavailable");
            fineShader = Resources.Load<Shader>("R26WeaponSkinFine"); if (fineShader != null && !fineShader.isSupported) fineShader = null;
            byte[] bytes = null;
            yield return Fetch("index.json", b => bytes = b);
            var file = JsonUtility.FromJson<IndexFile>(System.Text.Encoding.UTF8.GetString(bytes));
            if (file == null || file.version != 1 || file.profiles == null) throw new InvalidDataException("Weapon skin index");
            foreach (var row in file.profiles)
            {
                if (row == null || row.id == null || !Profiles.Contains(row.id)) continue;
                index[row.id] = row;
                if (row.arts != null) foreach (var art in row.arts) if (art != null && art.pivot != null && art.pivot.Length == 3) pivots[art.name] = new Vector3(art.pivot[0], art.pivot[1], art.pivot[2]);
                if (row.swings != null) foreach (var w in row.swings)
                    if (w != null && w.art != null && w.point != null && w.point.Length == 3 && w.axis != null && w.axis.Length == 3 && w.along != null && w.along.Length == 3 && w.travel > 0)
                        swings[w.art] = new Swing { Point = new Vector3(w.point[0], w.point[1], w.point[2]), Axis = new Vector3(w.axis[0], w.axis[1], w.axis[2]).normalized, Along = new Vector3(w.along[0], w.along[1], w.along[2]).normalized, Angle = w.angle, Travel = w.travel };
                if (row.turns != null) foreach (var turn in row.turns) if (turn != null && turn.art != null && turn.euler != null && turn.euler.Length == 3) turns[turn.art] = Quaternion.Euler(turn.euler[0], turn.euler[1], turn.euler[2]);
                if (string.IsNullOrEmpty(row.file)) OwnSkins.Add(row.id);
                if (row.skins != null && fineShader != null) foreach (var skin in row.skins)
                {
                    if (skin == null || string.IsNullOrEmpty(skin.id) || skin.id == OriginalId || string.IsNullOrEmpty(skin.albedo) || string.IsNullOrEmpty(skin.surface) || Applies(Find(row.id, skin.id), row.id)) continue;
                    bool packed = skin.crc != null && skin.crc.Length == 2;
                    var set = new FineTextures { Profile = row.id, Skin = skin.id, AlbedoFile = skin.albedo, SurfaceFile = skin.surface, AstcFile = packed && !string.IsNullOrEmpty(skin.astc) ? skin.astc : null, ProxyFile = packed && !string.IsNullOrEmpty(skin.proxy) ? skin.proxy : null, AlbedoCrc = packed ? skin.crc[0] : -1, SurfaceCrc = packed ? skin.crc[1] : -1 };
                    Presets.Add(new Preset { Id = skin.id, Label = string.IsNullOrEmpty(skin.label) ? skin.id.ToUpperInvariant() : skin.label, Mode = 3, Profile = row.id, Texture = skin.albedo, Surface = skin.surface, Fine = set, Free = skin.set == FreeSet });
                    OwnSkins.Add(row.id); fineSets.Add(set);
                }
            }
            // The r22 paint textures serve only guns that still offer the generic paints.
            bool generic = false;
            foreach (var row in index.Values)
                if (!string.IsNullOrEmpty(row.file) && !OwnSkins.Contains(row.id) && !CodeOnly.Contains(row.id)) { generic = true; break; }
            foreach (var preset in Presets)
            {
                if (preset.Mode == 2 && !generic) continue;
                if (preset.Mode == 3)
                {
                    // Painted skins: only the 64 x 64 proxies now; the full maps load when the skin is first shown.
                    var set = preset.Fine; if (set == null || set.ProxyFile == null) continue;
                    byte[] proxy = null; string error = null;
                    yield return FetchSoft(set.ProxyFile, (b, e) => { proxy = b; error = e; });
                    try
                    {
                        if (proxy == null) throw new IOException(error);
                        int offset = 0; set.ProxyAlbedo = ReadR26T(proxy, ref offset, 0, set.AlbedoCrc, set.ProxyFile); set.ProxySurface = ReadR26T(proxy, ref offset, 1, set.SurfaceCrc, set.ProxyFile);
                        set.ProxyBytes = Footprint(set.ProxyAlbedo) + Footprint(set.ProxySurface);
                    }
                    catch (Exception e) { Destroy(set.ProxyAlbedo); Destroy(set.ProxySurface); set.ProxyAlbedo = set.ProxySurface = null; Debug.LogWarning("Weapon skin proxy " + set.ProxyFile + " unusable: " + e.Message); }
                    continue;
                }
                foreach (string name in new[] { preset.Texture, preset.Surface })
                {
                    if (name == null || paints.ContainsKey(name)) continue;
                    yield return Fetch(name, b => bytes = b);
                    var texture = new Texture2D(2, 2, TextureFormat.RGBA32, true, false) { name = "R26 weapon paint " + name, wrapMode = TextureWrapMode.Repeat, anisoLevel = 2, hideFlags = HideFlags.DontSave };
                    if (!texture.LoadImage(bytes, true)) { UnityEngine.Object.Destroy(texture); throw new InvalidDataException(name); }
                    paints[name] = texture;
                }
            }
            V052GunDetail detail = null; // 0.5.2: the simpler versions for guns that are small on screen
            byte[] levels = null; string noLevels = null; yield return FetchSoft(V052GunDetail.File, (b, e) => { levels = b; noLevels = e; });
            try { if (levels != null) detail = new V052GunDetail(levels); } catch (Exception e) { noLevels = e.Message; }
            if (detail == null) Debug.LogWarning("Guns are drawn in full at every distance: " + noLevels);
            levels = null;
            foreach (var row in index.Values)
            {
                if (!string.IsNullOrEmpty(row.file))
                {
                    yield return Fetch(row.file, b => bytes = b);
                    ReadSkin(bytes, row.id, null, detail);
                    yield return null;
                }
                if (row.skins != null) foreach (var skin in row.skins)
                {
                    if (skin == null || string.IsNullOrEmpty(skin.id) || string.IsNullOrEmpty(skin.file) || skin.file == row.file) continue;
                    yield return Fetch(skin.file, b => bytes = b);
                    ReadSkin(bytes, row.id, skin.id, detail);
                    yield return null;
                }
            }
        }
        static void ReadSkin(byte[] data, string profile, string skin = null, V052GunDetail detail = null)
        {
            using (var reader = new BinaryReader(new MemoryStream(data, false)))
            {
                // Version 1: r22 pack geometry with vertex colours. Version 2: hand-built geometry with UVs and tangents (painted skins).
                if (new string(reader.ReadChars(4)) != "R26S") throw new InvalidDataException("Weapon skin header " + profile);
                int version = reader.ReadInt32(); if (version != 1 && version != 2) throw new InvalidDataException("Weapon skin version " + profile);
                if (version == 2 && fineShader == null) { Debug.LogWarning("Weapon skin " + profile + " needs the R26WeaponSkinFine shader; the gun keeps its original look."); return; }
                int count = reader.ReadInt32(); if (count < 1 || count > 256) throw new InvalidDataException("Weapon skin entries " + profile);
                for (int e = 0; e < count; e++)
                {
                    int length = reader.ReadInt32(); if (length < 1 || length > 64) throw new InvalidDataException("Weapon skin art name " + profile);
                    string art = System.Text.Encoding.UTF8.GetString(reader.ReadBytes(length)); int part = reader.ReadInt32(), vertices = reader.ReadInt32(), indices = reader.ReadInt32();
                    string owner; if (!ArtProfile.TryGetValue(art, out owner) || owner != profile) throw new InvalidDataException("Weapon skin art " + art + " in " + profile);
                    if (vertices < 0 || vertices > 200000 || indices < 0 || indices % 3 != 0 || indices > 600000) throw new InvalidDataException("Weapon skin size " + art);
                    var position = new Vector3[vertices]; var normal = new Vector3[vertices]; var model = new Vector3[vertices]; var color = new Color32[vertices]; var surface = new Vector2[vertices];
                    var tangent = version == 2 ? new Vector4[vertices] : null;
                    for (int v = 0; v < vertices && version == 2; v++)
                    {
                        position[v] = new Vector3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                        normal[v] = new Vector3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                        tangent[v] = new Vector4(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                        surface[v] = new Vector2(reader.ReadSingle(), reader.ReadSingle()); // atlas UV
                        byte metal = reader.ReadByte(); reader.ReadByte(); reader.ReadByte(); reader.ReadByte(); color[v] = new Color32(metal, 0, 0, 255);
                    }
                    for (int v = 0; v < vertices && version == 1; v++)
                    {
                        position[v] = new Vector3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                        normal[v] = new Vector3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                        model[v] = new Vector3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                        color[v] = new Color32(reader.ReadByte(), reader.ReadByte(), reader.ReadByte(), reader.ReadByte());
                        byte metallic = reader.ReadByte(), smooth = reader.ReadByte(); reader.ReadByte(); reader.ReadByte();
                        surface[v] = new Vector2(metallic / 255f, smooth / 255f);
                    }
                    var triangles = new int[indices];
                    for (int i = 0; i < indices; i++) { triangles[i] = reader.ReadInt32(); if ((uint)triangles[i] >= (uint)vertices) throw new InvalidDataException("Weapon skin index " + art); }
                    var mesh = new Mesh { name = "R26 skin " + (string.IsNullOrEmpty(skin) ? "" : skin + " ") + art + "#" + part, hideFlags = HideFlags.DontSave };
                    if (vertices > 65000) mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
                    mesh.vertices = position; mesh.normals = normal; mesh.colors32 = color; mesh.SetUVs(0, surface);
                    if (version == 2) mesh.tangents = tangent; else mesh.SetUVs(1, model);
                    string key = art + "#" + part, meshKey = string.IsNullOrEmpty(skin) ? key : skin + "|" + key;
                    if (detail == null || !detail.Apply(mesh, meshKey, vertices, triangles)) mesh.triangles = triangles; else detailed++;
                    mesh.RecalculateBounds(); skinMeshes[meshKey] = mesh; skinKeys[mesh] = key; codeMeshes.Remove(meshKey);
                }
                if (reader.BaseStream.Position != data.Length) throw new InvalidDataException("Weapon skin trailing data " + profile);
                modelled.Add(profile); ForgetChoices();
            }
        }
    }
}
#endif
