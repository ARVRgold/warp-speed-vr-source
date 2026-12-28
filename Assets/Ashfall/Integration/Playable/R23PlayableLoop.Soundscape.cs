#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Soundscape;
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    public sealed partial class R23PlayableLoop
    {
        public R24SourceSoundscape Soundscape {get;private set;}
        void InitializeSoundscape()
        {
            gameObject.AddComponent<R26MatchStartAudio>().Initialize(this);
            gameObject.AddComponent<Ashfall.Integration.Playable.UI.R26MatchEndCelebration>().Initialize(this);
            Soundscape=new GameObject("Original music and environmental ambience").AddComponent<R24SourceSoundscape>();Soundscape.transform.SetParent(transform,false);Soundscape.Initialize(Rig);Soundscape.SetVolumes(UI.Settings.MusicVolume,UI.Settings.AmbienceVolume);
        }
        public void StepSoundscape(float dt,bool hardware)
        {
            if(Soundscape==null)return;
            bool world=Ready&&roundStarted&&!switchingMap&&Map!=null&&Map.IsLoaded&&Lobby!=null&&!Lobby.Visible;
            bool active=world&&hardware&&!PageBlocksGameplay&&!Rig.Paused&&Gameplay!=null&&Gameplay.Health>0;
            float detection=0;
            bool raceScore = StepPitScore(hardware && !PageBlocksGameplay && !Rig.Paused) || Heist != null && Heist.StepScore(Mathf.Clamp(dt,0,.25f),
                hardware && !PageBlocksGameplay && !Rig.Paused && Rig.SessionFocused && Rig.Tracking,
                Soundscape.MusicVolume, UI.Settings.SfxVolume * flashWorldGain);
            Soundscape.Step(Mathf.Clamp(dt,0,.25f),active,world?Map.MapId:null,world?Map.transform:null,detection,false,raceScore);
        }
    }
}
#endif
