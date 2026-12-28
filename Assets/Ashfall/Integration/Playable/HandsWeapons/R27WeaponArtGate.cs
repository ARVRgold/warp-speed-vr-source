using System;
using System.Collections.Generic;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    // Warp Speed 0.2.0: new guns stay out of the game until their art is accepted.
    //
    // While an id is on AwaitingArt it appears in no pickup, loot table, start kit, loadout picker,
    // host item menu, Builder catalog, bot weapon cycle or gallery. It is still fully registered
    // (ballistics, rarity, catalog byte, hands arrays), so a guest that sees it from a developer
    // host decodes it instead of dropping the whole equipment packet.
    //
    // ONE SWITCH PER GUN: when a gun's art is accepted, delete its line from AwaitingArt.
    // When a gun's own base art (<id>.json/.meshbin) is installed, delete its StandInArt entry.
    //
    // Developer unhide (testing only): the marker file <persistentDataPath>/guns.unhide, or
    // R27WeaponArtGate.DeveloperOverride=true from an editor fixture. Read once at start-up.
    public static class R27WeaponArtGate
    {
        public const string MarkerFile="guns.unhide";
        // 0.3.0: empty. MOSHPIT, NIGHTJAR, HANGMAN and CALLIOPE were the last four, and all have their own art.
        static readonly string[] AwaitingArt=
        {
        };
        // 0.3.2: gone from the game for good, with their art. Both were models from another game. The ids stay registered,
        // because catalog bytes and the host's item bits are counted by position.
        static readonly string[] Retired={"mg338","wand"};
        // Base art borrowed until the gun's own <id>.json/.meshbin exists (loaded through the normal model path).
        static readonly Dictionary<string,string> StandInArt=new Dictionary<string,string>(StringComparer.Ordinal)
        {
        };
        // Every id this batch added, gated or not (smoke tests and the gate scan enumerate these).
        public static readonly string[] NewGunIds={"drum45","vec","hand50","amr50","hyper2","pump12","drum12","xbow","lever","gl40","shirtgun","records"};
        static bool? markerOpen;static bool? developerOverride;static int revision;
        /// <summary>Changes whenever the developer override flips, so cached filtered lists can rebuild.</summary>
        public static int Revision{get{return revision;}}
        public static bool? DeveloperOverride{get{return developerOverride;}set{if(developerOverride==value)return;developerOverride=value;revision++;}}
        public static bool DeveloperOpen{get{return developerOverride??MarkerOpen;}}
        static bool MarkerOpen
        {
            get
            {
                if(markerOpen.HasValue)return markerOpen.Value;
                bool open=false;
#if UNITY_6000_0_OR_NEWER
                try{open=System.IO.File.Exists(System.IO.Path.Combine(UnityEngine.Application.persistentDataPath,MarkerFile));}catch(Exception){open=false;}
#endif
                markerOpen=open;if(open)revision++;return open;
            }
        }
        public static bool RetiredFor(string id){return id!=null&&Array.IndexOf(Retired,id)>=0;}
        public static bool AwaitingArtFor(string id){return id!=null&&Array.IndexOf(AwaitingArt,id)>=0;}
        /// <summary>True while players must not see this id anywhere (its art is not accepted yet).</summary>
        public static bool Hidden(string id){return RetiredFor(id)||AwaitingArtFor(id)&&!DeveloperOpen;}
        /// <summary>True while the hands must not load this id's art.</summary>
        public static bool ArtHidden(string id){return Hidden(id);}
        public static string[] Visible(string[] ids)
        {
            if(ids==null)return null;bool any=false;foreach(string id in ids)if(Hidden(id)){any=true;break;}
            if(!any)return ids;var result=new List<string>(ids.Length);foreach(string id in ids)if(!Hidden(id))result.Add(id);return result.ToArray();
        }
        /// <summary>The art file name the hands load for this weapon id.</summary>
        public static string ArtId(string id){string donor;return id!=null&&!OwnArtOverride(id)&&StandInArt.TryGetValue(id,out donor)?donor:id;}
        public static bool UsesStandIn(string id){return id!=null&&!OwnArtOverride(id)&&StandInArt.ContainsKey(id);}
        /// <summary>Developer/testing only: comma-separated ids that load their own new art although StandInArt still lends
        /// them a donor (an art agent's smoke before the lead accepts the art). Null in the game. Set before the hands are
        /// built: the hands read datums once.</summary>
        public static string DeveloperOwnArt{get{return developerOwnArt;}set{if(developerOwnArt==value)return;developerOwnArt=value;revision++;}}
        static string developerOwnArt;
        static bool OwnArtOverride(string id){return developerOwnArt!=null&&Array.IndexOf(developerOwnArt.Split(','),id)>=0;}
    }
}
