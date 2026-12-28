#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.UI.Zine;

namespace Ashfall.Editor.Playable
{
    // 0.3.1, MIDNIGHT MONSTERS: every gun that has one is drawn by the game itself (its own meshes, shader and textures) in its standard skin
    // and in the monster, then THE RACK with every monster worn and the skins page of a few guns.
    //   -executeMethod Ashfall.Editor.Playable.V020GearCapture.Run -gearMonsters yes -gearOutput <dir>
    public static partial class V020GearCapture
    {
        static IEnumerator Monsters(string output)
        {
            var guns = new List<string>(); var pairs = new List<string>(); var before = new Dictionary<string, string>(); var none = new List<string>();
            var every = new List<string>(SpeedStartingLoadout.Primaries); every.AddRange(SpeedStartingLoadout.Sidearms); // every gun with a card, the launchers too
            foreach (var id in every)
            {
                if (guns.Contains(id) || !R26WeaponSkins.IsSkinnable(id)) continue;
                R26WeaponSkinOption free = null; int at = -1; var options = R26WeaponSkins.Options(id); for (int i = 0; i < options.Count; i++) if (options[i].Free) { free = options[i]; at = i; }
                if (free == null) { none.Add(id); continue; }
                guns.Add(id); before[id] = R26WeaponSkins.Selected(id); pairs.Add(id + "|" + R26WeaponSkins.Standard(id)); pairs.Add(id + "|" + free.Id);
                Need(at == 0, id + ": " + free.Label + " is listed first (" + at + " of " + options.Count + ")");
            }
            report.AppendLine(guns.Count + " guns have a monster; still without: " + (none.Count == 0 ? "none" : string.Join(" ", none.ToArray())));
            int w = R26WeaponSkinThumbnails.Width, h = R26WeaponSkinThumbnails.Height, columns = 6, rows = (pairs.Count + columns - 1) / columns;
            var sheet = new Texture2D(columns * w, Mathf.Max(1, rows) * h, TextureFormat.RGB24, false); var got = new HashSet<string>(); float until = Time.realtimeSinceStartup + 240f;
            while (got.Count < pairs.Count && Time.realtimeSinceStartup < until)
            {
                for (int i = 0; i < pairs.Count; i++)
                {
                    if (got.Contains(pairs[i])) continue; int cut = pairs[i].IndexOf('|'); var picture = R26WeaponSkinThumbnails.Picture(pairs[i].Substring(0, cut), pairs[i].Substring(cut + 1)) as RenderTexture; if (picture == null) continue;
                    var was = RenderTexture.active; RenderTexture.active = picture; sheet.ReadPixels(new Rect(0, 0, w, h), i % columns * w, (rows - 1 - i / columns) * h); RenderTexture.active = was; got.Add(pairs[i]);
                }
                yield return null;
            }
            sheet.Apply(); File.WriteAllBytes(Path.Combine(output, "monsters-ingame.png"), sheet.EncodeToPNG());
            foreach (var p in pairs) if (!got.Contains(p)) Need(false, "no picture of " + p);
            Need(got.Count == pairs.Count, got.Count + " of " + pairs.Count + " skins drawn by the game"); report.AppendLine(R26WeaponSkins.TextureReport());

            Ashfall.Integration.Playable.Progression.ProgressionRuntime.Service.UnlockAll = true; SpeedStartingLoadout.SetPrimary("cx4"); SpeedStartingLoadout.Enabled = true;
            foreach (var id in guns) foreach (var o in R26WeaponSkins.Options(id)) if (o.Free) Need(R26WeaponSkins.Select(id, o.Id) && R26WeaponSkins.Effective(id) == o.Id, id + " wears " + o.Label);
            ui.OpenRackNow(); yield return Wait(.5f); Need(ui.RackOpen, "THE RACK opens"); Shot(output, "rack-monsters");
            foreach (var id in new[] { "cx4", "ump", "awp", "matadors" })
            {
                if (!guns.Contains(id)) continue;
                SpeedStartingLoadout.SetPrimary(id); ui.ShowReady(); ui.OpenWeapons(); yield return Wait(.5f); Shot(output, "gear-" + id);
                int open = 0, shown = 0; foreach (var c in ui.ZineWallRoot.GetComponentsInChildren<ZinePhotoCard>(false)) if (c.name.StartsWith("Skin card ", StringComparison.Ordinal)) { shown++; if (!c.Locked) open++; }
                Need(shown >= 2 && open >= 2, id + ": skins page shows " + shown + " cards, " + open + " open");
            }
            foreach (var p in before) R26WeaponSkins.Select(p.Key, p.Value);
        }
    }
}
#endif
