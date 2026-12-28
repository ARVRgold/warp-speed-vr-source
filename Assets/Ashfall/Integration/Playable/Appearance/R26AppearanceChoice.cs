using System;
namespace Ashfall.Integration.Playable.Appearance
{
    // R26 (playtest 2026-11-15 ROOM-APPEARANCE): the local player's own outfit choice.
    // Pure policy without Unity types so CPU checks can cover it.
    public static class R26AppearanceChoicePolicy
    {
        public const int MaximumIdLength=64;
        // Stored values are catalog IDs only: lowercase ASCII letters, digits and '_'.
        public static bool WellFormed(string id)
        {
            if(string.IsNullOrEmpty(id)||id.Length>MaximumIdLength)return false;
            foreach(char c in id)if(!(c>='a'&&c<='z'||c>='0'&&c<='9'||c=='_'))return false;
            return true;
        }
        // The body the local player wears: the saved choice when it is installed and,
        // for a retired skin, Retired Skins is on; otherwise the fallback (default) kit.
        public static string Effective(string preferred,bool shipped,bool retired,bool retiredEnabled,string fallback)
        {return WellFormed(preferred)&&(shipped||retired&&retiredEnabled)?preferred:fallback;}
    }
#if UNITY_6000_0_OR_NEWER
    // Separate PlayerPrefs record: R23UiSettingsCodec rejects unknown keys, so the
    // outfit is not added to the settings record (older records stay valid).
    public static class R26AppearanceChoice
    {
        public const string PreferenceKey="ashfall.r26.appearance-style.v1";
        public static string Load()
        {
            try{string value=UnityEngine.PlayerPrefs.GetString(PreferenceKey,"");return R26AppearanceChoicePolicy.WellFormed(value)?value:null;}
            catch(UnityEngine.PlayerPrefsException error){UnityEngine.Debug.LogWarning("Could not load saved outfit: "+error.Message);return null;}
        }
        public static bool Save(string id)
        {
            if(!R26AppearanceChoicePolicy.WellFormed(id))return false;
            try{if(UnityEngine.PlayerPrefs.GetString(PreferenceKey,"")==id)return true;UnityEngine.PlayerPrefs.SetString(PreferenceKey,id);UnityEngine.PlayerPrefs.Save();return true;}
            catch(UnityEngine.PlayerPrefsException error){UnityEngine.Debug.LogWarning("Outfit applied for this session but could not be saved: "+error.Message);return false;}
        }
    }
    public sealed partial class R23PlayerAppearance
    {
        // Local body only. The chosen outfit survives app restarts, room create/join,
        // map changes and rounds. Remote and podium instances never store a choice.
        public string PreferredStyleId {get;private set;}
        void BeginPreferredStyle()
        {
            string saved = R26AppearanceChoice.Load();
            PreferredStyleId = HasStyle(saved) ? saved : DefaultStyleId;
            RequestStyle(PreferredStyleId);
        }

        void RememberChoice(string id)
        {
            PreferredStyleId = id;
            R26AppearanceChoice.Save(id);
        }

        void KeepPreferredStyle()
        {
            if(current==null&&!Loading&&Failure!=null&&RequestedStyleId!=DefaultStyleId)RequestStyle(DefaultStyleId);
        }

        public bool SelectSourceIndex(int sourceIndex){return SelectStyle(StyleIdForSourceIndex(sourceIndex));}

        public void InitializeRemote(UnityEngine.Transform playerRoot,UnityEngine.Transform headPose,UnityEngine.Transform leftArtPose,UnityEngine.Transform rightArtPose,int sourceIndex)
        {InitializeBindings(playerRoot,headPose,leftArtPose,rightArtPose);RemoteMode=true;SetBuilderOutfitTint(Builder.R26BuilderCosmeticsView.OutfitMultiplier(Builder.R26BuilderCosmeticsView.ReadRemoteOutfit(GetComponent<Networking.R24LanRemoteAvatar>())));SelectSourceIndex(sourceIndex);}

        static bool HasStyle(string id){return SourceIndexOf(id)>=0;}

        public static int SourceIndexOf(string id) => R23OriginalOutfits.IndexOf(id);
        public static string StyleIdForSourceIndex(int sourceIndex) => R23OriginalOutfits.IdAt(sourceIndex);
    }

    internal static class R23OriginalOutfits
    {
        // New players start as the iguana; saved choices are kept.
        internal const string DefaultStyleId = "volt_mohawk";
        // 0.3.0: 31 sculpted mascots (tools/speed-models/build_v030_mascots.py) took the place of every model of 0.1 and 0.2.
        // Ids and numbers stayed, so saves and online play still fit. Order in the picker: by level, the bosses, by jacket.
        // Network/style identity is SourceIndex, never the array position.
        static readonly R23AppearanceStyle[] styles =
        {
            new R23AppearanceStyle(DefaultStyleId, "VOLT MOHAWK", 24),
            new R23AppearanceStyle("crimson_reaper", "CRIMSON REAPER", 25),
            new R23AppearanceStyle("turbo_ghost", "TURBO GHOST", 26),
            new R23AppearanceStyle("riot_spark", "RIOT SPARK", 27),
            new R23AppearanceStyle("nitro_fang", "NITRO FANG", 28),
            new R23AppearanceStyle("ash_drifter", "ASH DRIFTER", 29),
            new R23AppearanceStyle("oxblood_ace", "OXBLOOD ACE", 30),
            // 0.3.0: the four bosses of THE CIRCUIT. Beat one and the outfit is yours.
            new R23AppearanceStyle("riot", "RIOT", 31),
            new R23AppearanceStyle("splitlip", "SPLITLIP", 32),
            new R23AppearanceStyle("vandal", "VANDAL", 33),
            new R23AppearanceStyle("headliner", "THE HEADLINER", 34),
            // 0.4.0: earned in THE PIT (tools/speed-outfits/build_pit_outfits.py)
            new R23AppearanceStyle("roadie", "ROADIE", 35),
            new R23AppearanceStyle("sous_shark", "SOUS SHARK", 36),
            new R23AppearanceStyle("lost_property", "LOST PROPERTY", 37),
            new R23AppearanceStyle("encore_widow", "ENCORE WIDOW", 38),
            new R23AppearanceStyle("cinder_scout", "MATCHHEAD", 0),
            new R23AppearanceStyle("slag_warden", "OLD FURNACE", 1),
            new R23AppearanceStyle("ember_courier", "HATE MAIL", 2),
            new R23AppearanceStyle("kiln_duelist", "BONE ROOSTER", 3),
            new R23AppearanceStyle("glasswalker", "BLACK EYE", 4),
            new R23AppearanceStyle("tephra_diver", "YELLOW JACKET", 5),
            new R23AppearanceStyle("caldera_knight", "CALDERA KNIGHT", 6),
            new R23AppearanceStyle("soot_sparrow", "SOOT SPARROW", 7),
            new R23AppearanceStyle("pumice_monk", "WAX MONK", 8),
            new R23AppearanceStyle("verdant_reclaimer", "SNAPPER", 9),
            new R23AppearanceStyle("neon_smelter", "MELTDOWN", 10),
            new R23AppearanceStyle("frostline_surveyor", "COLD SNAP", 11),
            new R23AppearanceStyle("dune_signal", "SUNBURN", 12),
            new R23AppearanceStyle("tidewrecker", "TIDEWRECKER", 13),
            new R23AppearanceStyle("circuit_jester", "LAST LAUGH", 14),
            new R23AppearanceStyle("lantern_keeper", "LANTERN KEEPER", 15),
            new R23AppearanceStyle("rivet_bruiser", "JUNKYARD DOG", 16),
            new R23AppearanceStyle("aurora_medic", "HEARTBREAKER", 17),
            new R23AppearanceStyle("thunderhead", "THUNDERHEAD", 18),
            new R23AppearanceStyle("mirage_thief", "TRASH BANDIT", 19),
            new R23AppearanceStyle("koi_lancer", "KOI LANCER", 20),
            new R23AppearanceStyle("static_owl", "STATIC OWL", 21),
            new R23AppearanceStyle("magma_golem", "MAGMA GOLEM", 22),
            new R23AppearanceStyle("paper_crane", "PAPER WOLF", 23),
        };

        internal static R23AppearanceStyle[] Choices() => (R23AppearanceStyle[])styles.Clone();

        internal static int IndexOf(string id)
        {
            foreach (var style in styles)
                if (style.Id == id) return style.SourceIndex;
            return -1;
        }

        internal static string IdAt(int sourceIndex)
        {
            foreach (var style in styles)
                if (style.SourceIndex == sourceIndex) return style.Id;
            return DefaultStyleId;
        }
    }
#endif
}
