#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.UI.Zine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.0 PLAN step 10 (DESIGN: "Vehicles catalog: photo cards as for guns"): vehicle cards in the test catalog carry a picture where
    /// gun cards carry theirs, with the caption in the same place. The pictures are R23SourceUI/vehicle_&lt;kind&gt;.png, rendered from the
    /// production vehicles by the editor tool V020VehiclePhotos; until a picture exists the card shows a printed "NO PHOTO YET" slip
    /// (paper with toner type), never a blank.
    /// </summary>
    public sealed partial class R23VrUI
    {
        readonly Dictionary<string, bool> vehiclePhotoExists = new Dictionary<string, bool>();

        /// <summary>True when the card got a photo; false when it got the printed NO PHOTO YET slip.</summary>
        bool VehiclePhoto(Transform parent, string kind, Vector3 at, float height)
        {
            string key = "vehicle_" + kind;
            bool exists;
            if (!vehiclePhotoExists.TryGetValue(key, out exists)) { exists = Resources.Load<Texture2D>("R23SourceUI/" + key) != null; vehiclePhotoExists[key] = exists; }
            if (exists) { Icon(parent, key, at, new Vector2(height * 1.5f, height)); return true; }
            var slip = Quad(parent, "No photo yet slip", at, new Vector2(height * 1.5f, height * .62f), ZineTheme.PaperShown);
            slip.localRotation = Quaternion.Euler(0, 0, -2f);
            slip.GetComponent<MeshRenderer>().sortingOrder = 25;
            var type = Text(parent, "NO PHOTO YET", at + new Vector3(0, 0, -.001f), height * .16f, height * 1.3f, ZineTheme.Toner);
            type.transform.localRotation = Quaternion.Euler(0, 0, -2f);
            type.GetComponent<MeshRenderer>().sortingOrder = 31;
            return false;
        }
    }
}
#endif
