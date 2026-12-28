#if UNITY_6000_0_OR_NEWER
using System;using Ashfall.Core;using UnityEngine;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    // 0.4.0, the stage weapons from THE PIT: AXE, SHIRT CANNON, RECORD SLINGER. What they share: cartoon bits and sounds (R33StageKit).
    public sealed partial class R23HandsWeapons
    {
        R33StageKit stageKit;internal R33StageKit StageKit{get{if(stageKit==null&&this!=null)stageKit=R33StageKit.Attach(this);return stageKit;}}
        /// <summary>Loads the bits, sounds and pictures as soon as somebody holds one of these weapons, us, a friend or a bot. Until 0.5.6 the first shot did that: it was silent and flew as a plain ball.</summary>
        internal void WarmStage(string profile){if(stageKit==null&&(profile=="axe"||R33StageRound.Is(profile)))stageKit=R33StageKit.Attach(this);}
        internal bool StageWarm{get{return stageKit!=null;}}
        internal float StageVolume{get{return sfxVolume;}}internal Transform StageRoot{get{return content!=null?content:transform;}}internal Camera StageHead{get{return head;}}
        // ---- AXE
        /// <summary>Offline: a chord rang here (bots nearby stand still).</summary>
        public event Action<Vector3> ChordRang;
        float chordHeldUntil=-1;R33ChordCount axeBeat;
        /// <summary>Held by somebody's shock chord: neither trigger nor blade does anything.</summary>
        public bool ChordHolds{get{return Time.unscaledTime<chordHeldUntil;}}
        internal void HoldByChord(float seconds){seconds=Mathf.Clamp(seconds,0,R33Chord.Seconds);chordHeldUntil=Mathf.Max(chordHeldUntil,Time.unscaledTime+seconds);NetworkMeleeStaggerUntil=Mathf.Max(NetworkMeleeStaggerUntil,chordHeldUntil);Pulse(0,.8f,.12f);Pulse(1,.8f,.12f);StageKit.Dizzy(seconds);}
        void RingChordLocal(Vector3 at){ShowChord(at);if(ChordRang!=null)ChordRang(at);}
        internal void ShowChord(Vector3 at){StageKit.Chord(at);if(ActiveWeaponId=="axe"){Pulse(primaryHand,1,.16f);Pulse(1-primaryHand,.6f,.16f);}}
        /// <summary>Our blade landed (offline at once, in a room when the host says so). The guitar sounds, and one, two notes show the rhythm.</summary>
        internal void StageBladeLanded(Vector3 at){if(ActiveWeaponId!="axe")return;axeBeat.Hit(Time.unscaledTime,R24MeleeProfiles.Axe.ChordEvery);int beats=axeBeat.Beats(Time.unscaledTime);axeBeat.Rang=false;StageKit.AxeHit(at,beats);}
    }
}
#endif
