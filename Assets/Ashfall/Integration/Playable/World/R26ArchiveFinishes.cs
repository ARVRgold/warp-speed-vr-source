using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.World
{
    public sealed partial class R23PlayableMap
    {
        [Serializable] sealed class ArchiveFinish
        {
            public string name="";
            public float metallic=0, smoothness=0;
            public string[] slots=null;
        }
        [Serializable] sealed class ArchiveFinishTable { public ArchiveFinish[] classes=null; }
        static Dictionary<string,ArchiveFinish> archiveFinishBySlot;

        void ApplyArchiveFinishes()
        {
            if (manifest.version != 1)
            {
                // Wet asphalt has a water film over a diffuse road. The source's .72 metal
                // suppressed that diffuse return when the bright default sky was replaced.
                if (MapId == R23MapCatalog.CyberBirdId)
                    foreach (var mat in materials)
                        if (mat.name == "road")
                        {
                            mat.SetFloat("_Metallic", .08f);
                            mat.SetColor("_BounceColor", new Color(.055f,.075f,.09f,1f));
                        }
                        else if (mat.name == "metal") mat.SetFloat("_DeckBounce", .48f);
                return;
            }
            if (archiveFinishBySlot == null)
            {
                var data = Resources.Load<TextAsset>("R26ArchiveFinishes");
                var finishes = JsonUtility.FromJson<ArchiveFinishTable>(data.text);
                var lookup = new Dictionary<string,ArchiveFinish>(StringComparer.Ordinal);
                foreach (var finish in finishes.classes)
                    foreach (var slot in finish.slots) lookup.Add(slot,finish);
                archiveFinishBySlot = lookup;
            }
            for (int i=0; i<materials.Length; i++)
            {
                var mat=materials[i];
                if (!mat.HasProperty("_Metallic") || !mat.HasProperty("_Roughness")) continue;
                var row=manifest.materials[i];
                ArchiveFinish finish;
                string slot = row.name.Length>1 && row.name[0]=='s' && char.IsDigit(row.name[1]) ? MapId+"/"+row.name : row.name;
                if (!archiveFinishBySlot.TryGetValue(slot,out finish)) finish=archiveFinishBySlot["vc"];
                if (row.metallic<=0) mat.SetFloat("_Metallic",finish.metallic);
                // The archive converter uses .72 for all ordinary GLB slots.
                if (Mathf.Abs(row.roughness-.72f)<.00001f || row.roughness>=1f)
                    mat.SetFloat("_Roughness",1f-finish.smoothness);
            }
        }
    }
}
