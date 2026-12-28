namespace Ashfall.Integration.Playable.World
{
    public sealed class R23MapChoice
    {
        public readonly string Id,Label,PayloadFolder;
        internal R23MapChoice(string id,string label,string folder){Id=id;Label=label;PayloadFolder=folder;}
    }
    public static class R23MapCatalog
    {
        public const string DefaultId="forge:amp-sky";

        // Source-specific policies and historical diagnostics still use these identifiers.
        // The playable catalog is supplied exclusively by Forge.
        public const string PaintballId="archive:legacy-map-014";
        public const string AlphaId="archive:legacy-map-007";
        public const string RangeId="range";
        public const string ValleyId="valley";
        public const string ClassicId="archive:legacy-map-025";
        public const string CyberBirdId="cyber_bird";

        public static R23MapChoice[] AvailableMaps => R27ForgeCatalog.Choices();
        public static R23MapChoice Find(string id) => R27ForgeCatalog.FindChoice(id);

        public static R23MapChoice ResolveSelection(string id)
        {
            var selected = Find(id);
            if (selected != null) return selected;
            var available = AvailableMaps;
            return available.Length == 0 ? null : available[0];
        }
    }
}
