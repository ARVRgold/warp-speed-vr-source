#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.IO;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// The pictures of hands, weapons and grenades stay inside the Quest app. In the copy Unity makes for the build, each PNG is
    /// replaced by the same picture as the headset's graphics chip reads it, under the same name (tools/pack-pictures.py --app,
    /// Content/PackedPicture.cs). The project keeps its PNGs.
    /// </summary>
    public sealed class V052AppPictures : UnityEditor.Android.IPostGenerateGradleAndroidProject
    {
        public int callbackOrder { get { return 1020; } }
        public void OnPostGenerateGradleAndroidProject(string path)
        {
            if (R23PlayableBuild.Argument("-ashfallQuestBuild") == null) return; string from = R23PlayableBuild.Argument("-ashfallAppPictures"); if (from == null) return;
            string content = Path.Combine(path, "src", "main", "assets", "PlayableR23"); int done = 0; long was = 0, now = 0;
            foreach (string file in Directory.GetFiles(from, "*.png", SearchOption.AllDirectories))
            {
                string name = Path.GetRelativePath(from, file), target = Path.Combine(content, name); if (!File.Exists(target)) throw new FileNotFoundException("Not in the generated project: " + name);
                if ((File.GetAttributes(target) & FileAttributes.ReparsePoint) != 0) throw new IOException("Generated content is a link, not a copy: " + target);
                if (!Ashfall.Integration.Playable.PackedPicture.Is(File.ReadAllBytes(file))) throw new InvalidDataException(name + " is not a packed picture");
                was += new FileInfo(target).Length; now += new FileInfo(file).Length; File.Delete(target); File.Copy(file, target); done++; // delete first: a copy into a hard link would reach the project
            }
            if (done == 0) throw new DirectoryNotFoundException("No pictures in " + from); Debug.Log("Quest build: " + done + " pictures of hands and weapons as the graphics chip reads them (" + (was >> 20) + " MB of PNG, now " + (now >> 20) + " MB)");
        }
    }
}
#endif
