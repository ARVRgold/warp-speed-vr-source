using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.XR.OpenXR;
using UnityEngine.XR.OpenXR.Features;
using UnityEngine.XR.OpenXR.Features.Interactions;
namespace Ashfall.Editor.Playable
{
    // Windows x64 PCVR release player: OpenXR on the Meta Quest Link runtime (Link / Air Link) or SteamVR.
    // Same scene, StreamingAssets, version and lobby protocol (R24LanPeer.LobbyContent) as the Quest APK.
    // Invoke with -buildTarget Win64 -executeMethod Ashfall.Editor.Playable.R26WindowsBuild.BuildPcvr
    // -ashfallPcvrBuild <new absolute .exe> [-ashfallDevelopment true] [-ashfallXRDisabled true] [-ashfallVersion <v>].
    // Every player/OpenXR setting changed here is build-time only and restored afterwards; Android settings are untouched.
    public static class R26WindowsBuild
    {
        public const string ProductName=R23PlayableBuild.ProductName;
        // Standalone interaction profiles. Touch is the Quest-via-Link baseline; Touch Plus/Pro need a Meta extension and
        // are skipped by the runtime when absent (SteamVR). The game reads only generic usages (grip, trigger,
        // primary/secondary button, primary2DAxis, menu, pointer pose), which every profile here provides.
        static readonly Type[] Profiles={typeof(OculusTouchControllerProfile),typeof(MetaQuestTouchPlusControllerProfile),typeof(MetaQuestTouchProControllerProfile),
            typeof(ValveIndexControllerProfile),typeof(HPReverbG2ControllerProfile),typeof(HTCViveControllerProfile)};
        // The Quest build owns the version string; the PC player reports the same one.
        internal static string QuestVersion()
        {
            return R23PlayableBuild.Argument("-ashfallVersion",R23PlayableBuild.Version);
        }
        public static void BuildPcvr()
        {
            try
            {
                if(EditorUserBuildSettings.activeBuildTarget!=BuildTarget.StandaloneWindows64)throw new Exception("Start Editor with -buildTarget Win64");
                string output=R23PlayableBuild.Argument("-ashfallPcvrBuild");
                if(String.IsNullOrEmpty(output)||!Path.IsPathRooted(output)||!output.EndsWith(".exe",StringComparison.OrdinalIgnoreCase))throw new ArgumentException("New absolute -ashfallPcvrBuild .exe required");
                if(Directory.Exists(Path.GetDirectoryName(output)))throw new Exception("Preserve previous build: choose a new output directory");
                bool development=R23PlayableBuild.Argument("-ashfallDevelopment","false")=="true";bool xrDisabled=R23PlayableBuild.Argument("-ashfallXRDisabled","false")=="true";
                string version=QuestVersion();
                R23PlayableBuild.Prepare();var xr=R23PlayableBuild.Xr();
                var open=OpenXRSettings.GetSettingsForBuildTargetGroup(BuildTargetGroup.Standalone);if(open==null)throw new Exception("Standalone OpenXR settings missing");
                var restore=new List<OpenXRFeature>();
                foreach(var type in Profiles)
                {
                    var feature=open.GetFeature(type);if(feature==null)throw new Exception("Installed OpenXR profile missing: "+type.Name);
                    if(!feature.enabled){feature.enabled=true;restore.Add(feature);}EditorUtility.SetDirty(feature);Debug.Log("R26 PCVR interaction profile enabled: "+type.Name);
                }
                // The rig/editor platform may carry Quest-only features in the Standalone list; never ship them on PC.
                foreach(var feature in open.GetFeatures())if(feature!=null&&feature.enabled&&feature.GetType().FullName.IndexOf("MetaQuestSupport",StringComparison.Ordinal)>=0)throw new Exception("Quest-only OpenXR feature enabled for Standalone: "+feature.GetType().Name);
                xr.InitManagerOnStart=!xrDisabled;EditorUtility.SetDirty(xr);EditorUtility.SetDirty(open);AssetDatabase.SaveAssets();
                string product=PlayerSettings.productName,bundle=PlayerSettings.bundleVersion;bool resizable=PlayerSettings.resizableWindow;
                bool defaultApis=PlayerSettings.GetUseDefaultGraphicsAPIs(BuildTarget.StandaloneWindows64);var apis=PlayerSettings.GetGraphicsAPIs(BuildTarget.StandaloneWindows64);
                BuildReport report;
                try
                {
                    // D3D11 is the most widely supported OpenXR graphics binding on both Meta Quest Link and SteamVR.
                    PlayerSettings.SetUseDefaultGraphicsAPIs(BuildTarget.StandaloneWindows64,false);PlayerSettings.SetGraphicsAPIs(BuildTarget.StandaloneWindows64,new[]{GraphicsDeviceType.Direct3D11});
                    PlayerSettings.productName=ProductName;PlayerSettings.bundleVersion=version;PlayerSettings.resizableWindow=true;
                    R25BrandingSetup.Apply();Directory.CreateDirectory(Path.GetDirectoryName(output));
                    Debug.Log("R26 PCVR build: version "+version+" lobby "+Ashfall.Integration.Playable.Networking.R24LanPeer.LobbyContent+" xr "+(!xrDisabled)+" development "+development);
                    report=BuildPipeline.BuildPlayer(new BuildPlayerOptions{scenes=new[]{R23PlayableBuild.ScenePath},locationPathName=output,target=BuildTarget.StandaloneWindows64,options=development?BuildOptions.Development:BuildOptions.None});
                }
                finally
                {
                    PlayerSettings.SetGraphicsAPIs(BuildTarget.StandaloneWindows64,apis);PlayerSettings.SetUseDefaultGraphicsAPIs(BuildTarget.StandaloneWindows64,defaultApis);
                    PlayerSettings.productName=product;PlayerSettings.bundleVersion=bundle;PlayerSettings.resizableWindow=resizable;
                    foreach(var feature in restore){feature.enabled=false;EditorUtility.SetDirty(feature);}
                    xr.InitManagerOnStart=true;EditorUtility.SetDirty(xr);EditorUtility.SetDirty(open);AssetDatabase.SaveAssets();
                }
                if(report.summary.result!=BuildResult.Succeeded||report.summary.totalErrors!=0||!File.Exists(output))throw new Exception("PCVR build failed: "+report.summary.result+" errors="+report.summary.totalErrors);
                Debug.Log("R26 PCVR player built: "+output+" ("+report.summary.totalSize+" bytes)");EditorApplication.Exit(0);
            }catch(Exception e){Debug.LogException(e);EditorApplication.Exit(2);}
        }
    }
}
