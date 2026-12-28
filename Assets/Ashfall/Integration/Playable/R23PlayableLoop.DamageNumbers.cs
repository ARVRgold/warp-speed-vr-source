#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Bots;
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    public sealed partial class R23PlayableLoop
    {
        public R24DamageNumbers CombatDamageNumbers { get; private set; }

        void InitializeCombatFeedback()
        {
            InitializeCombatFx(); R24CombatLayers.Apply();
            CombatDamageNumbers = new R24DamageNumbers(Rig.Head.transform); Gameplay.TargetDamaged += PracticeTargetDamaged;
        }

        void StepCombatFeedback(float dt) { if (CombatDamageNumbers != null) CombatDamageNumbers.Advance(Mathf.Clamp(dt, 0f, .25f)); }

        void PracticeTargetDamaged(string id, bool headshot, float shieldLoss, float healthLoss)
        {
            if (CombatDamageNumbers == null || !Ready || !roundStarted || switchingMap || Lobby == null || Lobby.Visible) return;
            float loss = shieldLoss + healthLoss; if (!(shieldLoss >= 0f && healthLoss >= 0f) || float.IsInfinity(loss)) return;
            var blade = Gameplay.ActiveBladeDamagePoint; Vector3 anchor;
            if (blade.HasValue) CombatDamageNumbers.EmitBlade(loss, blade.Value, shieldLoss > 0f, headshot);
            else if (Gameplay.TryReadPracticeDamageAnchor(id, out anchor)) CombatDamageNumbers.Emit(loss, anchor, shieldLoss > 0f, headshot); // headshots print in enemy ink
        }

        void ClearCombatFeedback()
        {
            if (hitVignette != null) hitVignette.Clear(); if (IncomingDamageDirection != null) IncomingDamageDirection.Clear();
            if (CombatDamageNumbers != null) CombatDamageNumbers.Clear();
        }

        void DisposeCombatFeedback()
        {
            if (Gameplay != null) Gameplay.TargetDamaged -= PracticeTargetDamaged;
            if (CombatDamageNumbers != null) { CombatDamageNumbers.Dispose(); CombatDamageNumbers = null; }
        }

        Vector3 WarmupCheckpoint() { Vector3 marker; return Networking.R24LanSession.TryBuilderStart(this, true, out marker) ? marker : Map.WarmupSpawn; }
    }
}
#endif
