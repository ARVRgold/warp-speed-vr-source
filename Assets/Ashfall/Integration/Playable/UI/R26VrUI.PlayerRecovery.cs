#if UNITY_6000_0_OR_NEWER
using UnityEngine;
namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        void BuildPlayerRecoverySettings()
        {
            if(settingsPage==0)AddButton(panel,Settings.GripSprint?"SPRINT    LEFT GRIP":"SPRINT    LEFT STICK CLICK",0,-.28f,.90f,.075f,
                delegate{Publish(Settings.With(gripSprint:!Settings.GripSprint));Build();},.026f);
            if(settingsPage!=GeneralSettingsPage)return;
            var loop=GetComponentInParent<R23PlayableLoop>();
            if(loop==null||!loop.CanRequestPlayerRecovery)return;
            float deadline=-1;Button confirm=null;
            confirm=AddButton(panel,"RESPAWN",0,-.475f,.90f,.076f,delegate{
                float now=Time.unscaledTime;
                if(now>deadline){deadline=now+3f;confirm.Caption.text="CONFIRM RESPAWN";StartCoroutine(ExpireRecoveryConfirm(confirm,now+3f));return;}
                deadline=-1;if(loop.RequestPlayerRecovery())SetPlaying();else confirm.Caption.text="RESPAWN";
            },.028f);
        }
        System.Collections.IEnumerator ExpireRecoveryConfirm(Button button,float deadline)
        {
            yield return new WaitForSecondsRealtime(Mathf.Max(0,deadline-Time.unscaledTime));
            if(button.Caption!=null)button.Caption.text="RESPAWN";
        }
    }
}
#endif
