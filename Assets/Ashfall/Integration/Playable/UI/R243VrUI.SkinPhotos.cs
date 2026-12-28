#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        int skinPhotoColumns;
        string photoProfile;
        Texture2D skinPhotoSheet;
        Material skinPhotoMaterial;
        readonly Dictionary<string, int> skinPhotoIndices = new Dictionary<string, int>(StringComparer.Ordinal);

        void LoadSkinPhotos(string profile)
        {
            if (photoProfile == profile) return;
            ReleaseSkinPhotos();
            photoProfile = profile;
            if (skinPhotoMaterial == null)
            {
                skinPhotoMaterial = new Material(Resources.Load<Shader>("R23SourceIcon")) { renderQueue = 4102 };
                skinPhotoMaterial.SetColor("_Tint", Color.white);
                materials.Add(skinPhotoMaterial);
            }

            string path = "R243SkinPreviews/" + profile;
            var indexFile = Resources.Load<TextAsset>(path);
            if (indexFile == null) return;
            try
            {
                var lines = indexFile.text.Split('\n');
                if (lines.Length < 2 || !int.TryParse(lines[0], out skinPhotoColumns) || skinPhotoColumns < 1)
                    return;

                skinPhotoSheet = Resources.Load<Texture2D>(path + "-sheet");
                if (skinPhotoSheet == null) return;
                for (int i = 1; i < lines.Length; i++)
                    skinPhotoIndices.Add(lines[i], i - 1);
                skinPhotoMaterial.SetTexture("_IconTex", skinPhotoSheet);
            }
            finally { Resources.UnloadAsset(indexFile); }
        }

        bool PlaceSkinPhoto(Mesh mesh, Vector2[] uv, string id)
        {
            if (skinPhotoSheet == null || !skinPhotoIndices.TryGetValue(id, out int index)) return false;
            int rows = (skinPhotoIndices.Count + skinPhotoColumns - 1) / skinPhotoColumns;
            int column = index % skinPhotoColumns;
            int row = index / skinPhotoColumns;
            float dx = .5f / skinPhotoSheet.width;
            float dy = .5f / skinPhotoSheet.height;
            float left = (float)column / skinPhotoColumns + dx, right = (float)(column + 1) / skinPhotoColumns - dx;
            float top = 1f - (float)row / rows - dy, bottom = 1f - (float)(row + 1) / rows + dy;
            uv[0] = new Vector2(left, bottom);
            uv[1] = new Vector2(right, bottom);
            uv[2] = new Vector2(right, top);
            uv[3] = new Vector2(left, top);
            mesh.uv = uv;
            return true;
        }

        void ReleaseSkinPhotos()
        {
            if (skinPhotoSheet != null)
            {
                skinPhotoMaterial.SetTexture("_IconTex", null);
                Resources.UnloadAsset(skinPhotoSheet);
            }
            skinPhotoSheet = null;
            skinPhotoIndices.Clear();
            photoProfile = null;
        }
    }
}
#endif
