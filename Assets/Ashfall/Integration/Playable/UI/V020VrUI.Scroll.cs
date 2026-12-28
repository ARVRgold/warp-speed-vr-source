#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.UI.Zine;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.0 (author, build 3 item 3): laser drag for the page's zine scroll window (ZineScroll: KIT gun grid, OUTFITS wall).
    /// A press inside the window that travels more than <see cref="ZineScroll.DragThreshold"/> becomes a drag: the card under it
    /// is released without tapping and the rows follow the laser; on release they ease onto a whole row. A press that stays
    /// put is an ordinary tap. The right stick glides the same window (R26VrUI.Outfits.cs ScrollOutfits).
    /// </summary>
    public sealed partial class R23VrUI
    {
        ZineScroll zineScroll;
        int scrollHand = -1;
        float scrollStartY, scrollStartOffset;
        bool scrollMoved;
        readonly bool[] scrollPrevHeld = new bool[2];

        /// <summary>The current page's scroll window, or null (captures and tests).</summary>
        public ZineScroll ZineScrollWindow { get { return zineScroll; } }

        ZineScroll TrackScroll(ZineScroll scroll)
        {
            zineScroll = scroll;
            scroll.RowsChanged += LayerHomeWall;
            return scroll;
        }

        /// <summary>True while the laser is dragging the scroll window (the zine controls do not see the press).</summary>
        bool ZineScrollPointer(int hand, Vector3 origin, Vector3 direction, bool held)
        {
            bool edge = held && !scrollPrevHeld[hand];
            scrollPrevHeld[hand] = held;
            if (zineScroll == null) { if (scrollHand == hand) scrollHand = -1; return false; }
            float y;
            if (edge && scrollHand < 0)
            {
                if (zineScroll.Aim(origin, direction, out y)) { scrollHand = hand; scrollStartY = y; scrollStartOffset = zineScroll.Offset; scrollMoved = false; }
                return false;
            }
            if (hand != scrollHand) return false;
            if (!held)
            {
                scrollHand = -1;
                if (!scrollMoved) return false;
                scrollMoved = false; zineScroll.EndDrag();
                return true;
            }
            zineScroll.Aim(origin, direction, out y);
            if (float.IsNaN(y)) return scrollMoved;
            if (!scrollMoved && Mathf.Abs(y - scrollStartY) > ZineScroll.DragThreshold)
            {
                scrollMoved = true;
                foreach (var c in zineControls.ToArray()) if (c != null) c.PointerExit();
                zineScroll.BeginDrag();
            }
            if (scrollMoved) zineScroll.DragTo(scrollStartOffset + (y - scrollStartY));
            return scrollMoved;
        }
    }
}
#endif
