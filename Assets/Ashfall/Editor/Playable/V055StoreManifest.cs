#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.IO;
using System.Linq;
using System.Xml.Linq;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.5.5: what the Meta store asks of the manifest and Unity does not write by itself. Every Quest build: the starting activity stays
    /// out of the recent apps, and the headset's own loading screen shows our logo from the first moment (until our first picture; the store
    /// wants something to be seen within four seconds). The store build (tools/store-build.sh) also names the headsets it may be installed on.
    /// </summary>
    public sealed class V055StoreManifest : UnityEditor.Android.IPostGenerateGradleAndroidProject
    {
        public const string StoreDevices = "quest2|quest3|quest3s"; // Quest 2 since Dec 28, 2026, by the owner's wish: the game was never worn or measured on one
        const string LoadingPicture = "Assets/Ashfall/Branding/splash-logo.png";
        static readonly XNamespace A = "http://schemas.android.com/apk/res/android";
        public int callbackOrder { get { return 5000; } } // after the OpenXR package has written its own lines
        public void OnPostGenerateGradleAndroidProject(string path)
        {
            if (R23PlayableBuild.Argument("-ashfallQuestBuild") == null) return; int starts = 0, lists = 0, splashes = 0;
            foreach (string file in new[] { Path.Combine(path, "src", "main", "AndroidManifest.xml"), Path.Combine(path, "..", "launcher", "src", "main", "AndroidManifest.xml"), Path.Combine(path, "xrmanifest.androidlib", "AndroidManifest.xml") /* the headset list lies in there */ })
            {
                if (!File.Exists(file)) continue; var doc = XDocument.Load(file, LoadOptions.PreserveWhitespace); bool changed = false;
                foreach (var activity in doc.Descendants("activity").Where(a => a.Descendants("category").Any(c => (string)c.Attribute(A + "name") == "com.oculus.intent.category.VR")))
                { activity.SetAttributeValue(A + "excludeFromRecents", "true"); if (R23PlayableBuild.ForStore) activity.SetAttributeValue(A + "screenOrientation", "landscape"); /* the upload tool refuses anything else */ starts++; changed = true; }
                if (R23PlayableBuild.ForStore) foreach (var list in doc.Descendants("meta-data").Where(m => (string)m.Attribute(A + "name") == "com.oculus.supportedDevices"))
                { list.SetAttributeValue(A + "value", StoreDevices); lists++; changed = true; }
                var app = doc.Root == null ? null : doc.Root.Element("application");
                if (app != null && starts == 1 && splashes == 0)
                { app.Add(new XElement("meta-data", new XAttribute(A + "name", "com.oculus.ossplash"), new XAttribute(A + "value", "true"))); splashes++; changed = true; }
                if (changed) doc.Save(file, SaveOptions.DisableFormatting);
            }
            string assets = Path.Combine(path, "src", "main", "assets"); Directory.CreateDirectory(assets); File.Copy(LoadingPicture, Path.Combine(assets, "vr_splash.png"), true);
            if (starts != 1 || splashes != 1 || R23PlayableBuild.ForStore && lists != 1) throw new InvalidDataException("Manifest: " + starts + " VR activities, " + lists + " headset lists, " + splashes + " loading pictures");
            Debug.Log("Quest build: manifest ready for the store" + (R23PlayableBuild.ForStore ? ", headsets " + StoreDevices : ""));
        }
    }
}
#endif
