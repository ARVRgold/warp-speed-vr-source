namespace Ashfall.Modules.WeaponHandling
{
    /// <summary>
    /// What the guns are called (0.5.6). Until then nineteen of them had the names of real guns; now every one has a name of ours, from the
    /// same band as BONESAW, MOSHPIT and the other new ones (SourceCatalog6Definitions). This is the only place where these are written: the
    /// wheel, the kit, the rack, the rules, the statistics and the lounge all ask here. The ids stay what they were: saved progress, the
    /// network and the files know a gun by its id and nobody reads it. The cards of the progression have their names in WarpSpeedProgression.json.
    /// </summary>
    public static class GunNames
    {
        /// <summary>The name, or null when this id is not one of the renamed guns.</summary>
        public static string Of(string id)
        {
            switch (id)
            {
                case "cx4": return "OPENER";           // the first act of every evening
                case "px4": return "SNARE";
                case "1911": return "GOLDEN OLDIE";
                case "tec9": return "KAZOO";
                case "magnum": return "BIG IRON";
                case "ump": return "BACKBEAT";
                case "mp5": return "SLOW JAM";
                case "mp9": return "SILENT DISCO";     // the quiet one
                case "p90": return "DRUMROLL";
                case "uzis": return "MARACAS";         // one in each hand
                case "matadors": return "CASTANETS";   // one in each hand
                case "mk18": return "TRIPLET";         // three at a time
                case "akm": return "GARAGE ROCK";
                case "rfb": return "CROSSFADER";
                case "fal": return "RIMSHOT";
                case "m60": return "HEAVY METAL";
                case "mg338": return "BLAST BEAT";
                case "dt11": return "SPLIT SINGLE";    // two barrels
                case "m1014": return "TINNITUS";
                case "awp": return "SOLOIST";
                case "spr": return "HIGH NOTE";
                case "s85": return "SWAN SONG";
                case "smaw": return "GRAND FINALE";
                default: return null;
            }
        }

        /// <summary>The name of any gun: a renamed one, or the one in its definition; anything else is its id in capitals.</summary>
        public static string Any(string id)
        {
            string name = Of(id); if (name != null || string.IsNullOrEmpty(id)) return name;
            var gun = SourceRifleDefinition.ForId(id); return gun != null ? gun.DisplayName : id.ToUpperInvariant();
        }
    }
}
