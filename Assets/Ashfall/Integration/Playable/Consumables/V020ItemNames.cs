namespace Ashfall.Integration.Playable.Consumables
{
    // 0.2.0 ASSETS: the names players see for the replaced items. Internal ids (banana, soda, shaker, backpack and the
    // ammo families) are unchanged everywhere: saves, network messages, stats keys and host settings still use them.
    public static class V020ItemNames
    {
        public static string Item(string id)
        {
            switch (id)
            {
                case "banana": return "STITCH ROLL";
                case "soda": return "NERVE JAR";
                case "shaker": return "WAR PAINT";
                case "backpack": return "STASH PACK +1 SLOT";
                default: return string.IsNullOrEmpty(id) ? "-" : id.ToUpperInvariant();
            }
        }

        public static string Supply(string family)
        {
            switch (family)
            {
                case "backpack": return "STASH PACK +1 SLOT";
                case "rifle": return "RIFLE ROUNDS";
                case "shells": return "BUCKSHOT";
                case "builds": return "SCRAP BUNDLE";
                case "pistol": return "PISTOL ROUNDS";
                case "smg": return "SMG ROUNDS";
                default: return "SNIPER ROUNDS";
            }
        }
    }
}
