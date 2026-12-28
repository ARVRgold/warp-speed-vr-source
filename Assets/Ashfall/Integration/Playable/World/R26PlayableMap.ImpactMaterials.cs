using System.Collections.Generic;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.World.Destructibles;
using UnityEngine;

namespace Ashfall.Integration.Playable.World
{
    public sealed partial class R23PlayableMap
    {
        readonly Dictionary<Collider,R26ImpactKind> impactMaterials=new Dictionary<Collider,R26ImpactKind>();

        void RegisterImpactMaterial(Collider collider,int material)
        {
            var row=manifest.materials[material];
            R23ArchivePanelDefinition panel;
            if(destructibles!=null&&destructibles.TryReadDefinition(collider,out panel)){
                if(panel.sound=="res://assets/audio/sfx/r18/metal_grate.wav"){
                    impactMaterials[collider]=R26ImpactKind.Metal;
                    return;
                }
                if(!panel.glass&&!string.IsNullOrEmpty(panel.sound)&&panel.sound.IndexOf("wood",System.StringComparison.OrdinalIgnoreCase)>=0){
                    impactMaterials[collider]=R26ImpactKind.Wood;
                    return;
                }
            }
            impactMaterials[collider]=MaterialKind(row);
        }
        static R26ImpactKind MaterialKind(MaterialRow row)
        {
            if(row.profile=="alpine")return R26ImpactKind.Soil;
            // Archive colour texture aliases checked against the per-map provenance manifests.
            switch(row.color){
                case "p3971bcce_c.jpg": case "pc8f052d1_c.jpg": case "p07125d04_c.jpg":
                case "p757cc03e_c.jpg": case "ped8b3a81_c.jpg": case "p785e2add_c.jpg":
                case "pc69a4a94_c.jpg": case "pc24e4054_c.jpg": case "p4e7a15ba_c.jpg":
                case "p4e83d400_c.jpg": case "pc31bfb81_c.jpg":
                    return R26ImpactKind.Wood;
                case "pdc94084b_c.jpg": case "p6b14dedd_c.jpg": case "pf5b8db29_c.jpg":
                case "pa060e2a7_c.jpg": case "p9e913eef_c.jpg": case "pff309334_c.jpg":
                case "p8ad59c41_c.jpg": case "p649d5925_c.jpg": case "pd959969c_c.jpg":
                case "p95447a31_c.jpg": case "pfd2df4db_c.jpg": case "p75b4e704_c.jpg":
                case "pa62f872f_c.jpg": case "p644d2219_c.jpg": case "p972cda12_c.jpg":
                case "p7352bf92_c.jpg": case "p7ced567b_c.jpg": case "p8efa202c_c.jpg":
                case "p6f6d6236_c.jpg":
                    return R26ImpactKind.Metal;
                default:
                    return R26ImpactParticles.Classify(row.name,row.color,row.metallic);
            }
        }
        void RegisterImpactMaterial(Collider collider,string name)
        {
            impactMaterials[collider]=R26ImpactParticles.Classify(name,null,0);
        }
        internal bool TryReadImpactMaterial(Collider collider,out R26ImpactKind kind)
        {
            return impactMaterials.TryGetValue(collider,out kind);
        }
    }
}
