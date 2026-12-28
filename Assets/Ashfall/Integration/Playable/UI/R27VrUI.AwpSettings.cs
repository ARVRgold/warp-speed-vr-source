#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    // 1.0.4: AWP sliders live on their own subpage of WEAPONS.
    public sealed partial class R23VrUI
    {
        const int AwpSettingsPage=7; // 0.2.0: was 6, the same id as CONTROLS, so AWP SETTINGS opened the controller mapping
        void BuildAwpSettings()
        {
            title.text="WARP SPEED VR / WEAPONS / SOLOIST";
            AddNumericRow(delegate{return "SOLOIST DAMPING    "+Mathf.RoundToInt(Settings.AwpMotionDamping*100)+"%";},delegate{return Settings.AwpMotionDamping;},0,R23UiSettings.MaxAwpMotionDamping,.05f,.42f,11);
            AddNumericRow(delegate{return "SOLOIST ROTATION    "+Mathf.RoundToInt(Settings.AwpRotationSensitivity*100)+"%";},delegate{return Settings.AwpRotationSensitivity;},R23UiSettings.MinAwpRotationSensitivity,R23UiSettings.MaxAwpRotationSensitivity,.05f,.24f,13);
            AddNumericRow(delegate{return "SOLOIST TRANSLATION    "+Mathf.RoundToInt(Settings.AwpTranslationSensitivity*100)+"%";},delegate{return Settings.AwpTranslationSensitivity;},R23UiSettings.MinAwpTranslationSensitivity,R23UiSettings.MaxAwpTranslationSensitivity,.05f,.06f,14);
            AddNumericRow(delegate{return "SOLOIST ZOOM    "+Mathf.RoundToInt(Settings.AwpZoom*100)+"%";},delegate{return Settings.AwpZoom;},R23UiSettings.MinAwpZoom,R23UiSettings.MaxAwpZoom,.05f,-.12f,12);
            BuildSettingsHelp(false,false,null);RefreshSettingsRows();
            AddButton(panel,"BACK TO WEAPONS",0,-.38f,.90f,.08f,delegate{settingsPage=2;Build();},.026f);
        }
    }
}
#endif
