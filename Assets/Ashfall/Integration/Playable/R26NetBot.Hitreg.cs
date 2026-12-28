#if UNITY_6000_0_OR_NEWER
using System;using System.Globalization;using UnityEngine;using Ashfall.Integration.Playable.Networking;using Ashfall.Integration.Playable.Match;
namespace Ashfall.Integration.Playable
{
    public sealed partial class R25NetBot
    {
        bool HitregEnabled{get{return Arg("-ashfallNetBotHitreg")=="true";}}
        R24LanLobby hitregLobby;
        int reviveProbeStage,reportedPaddleFrames;float nextPaddleReport;
        string reviveProbePatient;
        Ashfall.Modules.HealthStates.LifeState? observedReviveLife;
        bool ReviveProbe {get{return Arg("-ashfallNetBotReviveProbe")=="true";}}

        void RecordBotRevive(string rescuer,string patient)
        {
            if(!R24LanLobby.IsBotActor(rescuer))return;
            Write("revive-probe-completed","rescuer="+rescuer+" patient="+patient);
            if(patient==reviveProbePatient){reviveProbePatient=null;reviveProbeStage++;}
        }
        void ObserveReviveProbe(R24LanLobby lobby)
        {
            if(!ReviveProbe||!lobby.TryReadHealth(lobby.OwnActor,out var own)||lobby.SelectedMap?.Rules?.Mode!="revive")return;
            if(R24LanRemoteAvatar.PaddleFramesShown!=reportedPaddleFrames&&Time.realtimeSinceStartup>=nextPaddleReport)
            {
                reportedPaddleFrames=R24LanRemoteAvatar.PaddleFramesShown;nextPaddleReport=Time.realtimeSinceStartup+1;
                Write("revive-probe-paddles","frames="+reportedPaddleFrames+" charging="+R24LanRemoteAvatar.PaddleChargeFramesShown+" botHoldPoses="+Ashfall.Integration.Playable.BotMove.R26BotRuntime.PaddleSpinPoses);
            }
            if(observedReviveLife!=own.Life)
            {
                observedReviveLife=own.Life;
                Write("revive-probe-local","actor="+own.Actor+" life="+own.Life+" health="+own.Health+" shield="+own.Shield+" spawn="+own.SpawnRevision);
            }
            if(lobby.State!=R24LanLobbyState.Hosting||lobby.HostBotCount<4||lobby.RoundCountdown>0||lobby.SelectedMap.Results||reviveProbeStage>=3||reviveProbePatient!=null)return;
            foreach(var member in lobby.Members)
            {
                bool bot=R24LanLobby.IsBotActor(member.Actor);
                if(reviveProbeStage==0&&(member.Host||bot)||reviveProbeStage==1&&!member.Host||reviveProbeStage==2&&!bot)continue;
                if(!lobby.TryReadHealth(member.Actor,out var patient)||patient.Life!=Ashfall.Modules.HealthStates.LifeState.Alive||!lobby.TryReadBotRescuePatient(member.Actor,out var feet))continue;
                foreach(var ally in lobby.Members)
                {
                    if(ally.Actor==member.Actor||ally.Team!=member.Team||!R24LanLobby.IsBotActor(ally.Actor)||
                       !lobby.TryReadHealth(ally.Actor,out var health)||health.Life!=Ashfall.Modules.HealthStates.LifeState.Alive||
                       !lobby.TryReadBotRescuePatient(ally.Actor,out var allyFeet))continue;
                    float distance=Vector3.Distance(V(feet),V(allyFeet));
                    if(distance>12||distance<1.25f||!AiClear(V(feet)+Vector3.up,V(allyFeet)+Vector3.up))continue;
                    var down=lobby.ApplyHostHealthLoss(patient.Actor,patient.Revision,patient.Health,patient.Shield,true);
                    if(!down.Accepted||!lobby.TryReadHealth(patient.Actor,out var result)||result.Life!=Ashfall.Modules.HealthStates.LifeState.Downed)continue;
                    reviveProbePatient=patient.Actor;
                    Write("revive-probe-down","patient="+patient.Actor+" alliedBot="+ally.Actor+" initialRange="+distance.ToString("F2",CultureInfo.InvariantCulture)+" bots="+lobby.HostBotCount+" team="+member.Team);
                    return;
                }
            }
        }
        System.Collections.Generic.IEnumerable<System.Collections.Generic.KeyValuePair<string,object>> NetBotRuleOverrides()
        {
            foreach(string pair in Arg("-ashfallNetBotRules").Split(new[]{';'},StringSplitOptions.RemoveEmptyEntries)){
                int eq=pair.IndexOf('=');if(eq<=0)continue;
                string key=pair.Substring(0,eq).Trim(),value=pair.Substring(eq+1).Trim();
                int integer;float number;object parsed;
                if(value=="true"||value=="false")parsed=value=="true";
                else if(value.IndexOf('.')<0&&Int32.TryParse(value,NumberStyles.Integer,CultureInfo.InvariantCulture,out integer))parsed=integer;
                else if(Single.TryParse(value,NumberStyles.Float,CultureInfo.InvariantCulture,out number))parsed=number;
                else parsed=value;
                yield return new System.Collections.Generic.KeyValuePair<string,object>(key,parsed);
            }
        }
        R24PlayableMatchRules HitregRoundRules()
        {
            string preset=Arg("-ashfallNetBotMatch");if(preset.Length==0)preset="free_for_all";
            float damage=0f,value;
            string requested=Arg("-ashfallNetBotDamage");if(requested.Length>0){if(!Single.TryParse(requested,NumberStyles.Float,CultureInfo.InvariantCulture,out value)||Single.IsNaN(value)||Single.IsInfinity(value)||value<0)throw new ArgumentException("Invalid NetBot damage");damage=value;}
            var rules=R24PlayableMatchRules.ForPreset(preset,root.Map.MapId).With("zone_enabled",false).With("damage",damage);
            if(Arg("-ashfallNetBotUnlimitedMatch")=="true")rules=rules.With("time_limit",0).With("score_limit",0);
            foreach(var rule in NetBotRuleOverrides())rules=rules.With(rule.Key,rule.Value);
            if(HitregEnabled)rules=rules.With("protection",0f);
            Write("requested-rules","preset="+preset+" teams="+rules.Teams+" damage="+rules.Damage+" hitreg="+HitregEnabled);return rules;
        }
        void AimHitreg(R24LanPoseSnapshot targetPose,ref Vector2 move,ref float height,ref Vector3 left,ref Vector3 right,ref Quaternion aim,ref float trigger,ref float grip)
        {
            if(!HitregEnabled)return;BindHitreg();
            if(root.LanSession.Lobby!=null&&Arg("-ashfallNetBotFire")=="false"){trigger=0;return;}
            if(targetPose==null||!root.Gameplay.HasWeapon)return;
            Vector3 point=V(targetPose.Pose.Head.Position)-Vector3.up*.45f;
            aim=Quaternion.LookRotation(point-right)*Quaternion.Inverse(Ashfall.Integration.Playable.HandsWeapons.R23TrackedGripPose.LocalRotation);
            trigger=(Time.realtimeSinceStartup-playBegan)%2<.35f?1:0;
            // Keep the normal swept motor, tracked sampling, custody, shot publication and host authority.
        }
        void BindHitreg()
        {
            var lobby=root.LanSession.Lobby;if(hitregLobby==lobby)return;if(hitregLobby!=null){hitregLobby.ShotDiagnostics-=LogShotAdmission;hitregLobby.NearbyRescued-=RecordBotRevive;}hitregLobby=lobby;
            if(lobby!=null){lobby.ShotDiagnostics+=LogShotAdmission;if(ReviveProbe)lobby.NearbyRescued+=RecordBotRevive;}
        }
        void LogShotAdmission(string detail){Write("shot-admission",detail);}
        void ObserveHitreg()
        {
            if(!HitregEnabled)return;BindHitreg();var lobby=root.LanSession.Lobby;if(lobby==null)return;
            ObserveReviveProbe(lobby);
            if (lobby.State == R24LanLobbyState.Hosting && lobby.SelectedMap?.Rules != null)
            {
                int kills = 0, botKills = 0;
                foreach (var member in lobby.Members)
                {
                    if (!lobby.TryReadScore(member.Actor, out var score)) continue;
                    kills += score.Kills;
                    if (R24LanLobby.IsBotActor(member.Actor)) botKills += score.Kills;
                }
                Write("match-combat", "epoch=" + lobby.Epoch + " kills=" + kills + " hostBotKills=" + botKills + " revives=" + lobby.Revives);
            }
            foreach(var member in lobby.Members){R24LanHealthState health;R24LanRawTrackingSample raw;bool fresh=lobby.TryReadRawTracking(member.Actor,lobby.EstimatedHostTime,out raw);
                Write("hitreg-member","actor="+member.Actor+" host="+member.Host+" rosterTeam="+member.Team+" healthTeam="+(lobby.TryReadHealth(member.Actor,out health)?health.Team.ToString():"missing")+" rawFresh="+fresh+" rawTime="+(raw==null?"none":raw.Time.ToString("F3",CultureInfo.InvariantCulture))+" rawRejection="+lobby.LastRawTrackingRejection);
            }
        }
    }
}
#endif
