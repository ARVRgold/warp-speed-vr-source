using System;
namespace Ashfall.Integration.Playable.UI
{
    // R26 CHARSELECT (playtest 2026-11-19 SKIN-LIST-NAV): paging rules for the outfit board.
    // Pure policy without Unity types so CPU checks can cover it.
    public static class R26OutfitPaging
    {
        public const int Columns=4,RowsPerPage=3,PerPage=Columns*RowsPerPage;
        // Page numbers up to this count get a clickable strip; more pages show "PAGE n / N".
        public const int StripLimit=6,JumpPages=4;
        public static int PageCount(int count){return count<=0?1:(count+PerPage-1)/PerPage;}
        public static int PageOf(int index){return index<0?0:index/PerPage;}
        // Prev/next wrap around so the far end of a long list is never more than half the pages away.
        public static int Wrap(int page,int count){int pages=PageCount(count);return ((page%pages)+pages)%pages;}
        // Stick flick: one page per push, re-armed once the stick returns near centre.
        // Returns the page step (-1 up, +1 down, 0 none) and the new armed state.
        public static int Flick(float axis,ref bool armed)
        {
            if(float.IsNaN(axis)||float.IsInfinity(axis)){armed=true;return 0;}
            float a=Math.Abs(axis);if(a<.35f){armed=true;return 0;}
            if(a<.7f||!armed)return 0;armed=false;return axis>0?-1:1;
        }
        // First launch with no saved choice: a stable outfit that is not the default kit (the "default bot" look).
        // pool is the catalogue ids in order; the default and special kits are filtered by the caller.
        public static string FirstRunStyle(int seed,string[] pool,string fallback)
        {
            if(pool==null||pool.Length==0)return fallback;
            return pool[(int)((uint)seed%(uint)pool.Length)];
        }
    }
}
