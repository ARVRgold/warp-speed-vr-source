#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;using Ashfall.Core;using Ashfall.Integration.Playable.HandsWeapons;using Ashfall.Integration.Playable.Networking;using UnityEngine;
namespace Ashfall.Integration.Playable.BotMove
{
    /// <summary>0.4.0: the stage weapons (AXE, SHIRT CANNON, RECORD SLINGER) and bots: what they do to them, and how bots use the two that throw.</summary>
    public sealed partial class R26BotRuntime
    {
        sealed partial class Bot { public float BlindUntil = -1f; }
        // ---- AXE
        /// <summary>One of the host's bots is held by a shock chord.</summary>
        internal void HoldByChord(string id,float seconds){foreach(var bot in bots)if(bot.Id==id&&!bot.Dead)bot.FrozenUntil=Mathf.Max(bot.FrozenUntil,runTime+seconds);}
        void HearChord(Vector3 at){FreezeNear(at,R33Chord.Radius,R33Chord.Seconds);}

        // ---- a shirt over the head: walks on, neither aims nor fires nor swings
        bool Blind(Bot bot){return runTime<bot.BlindUntil;}
        /// <summary>Tests: bots that cannot see now, what bots threw, and what of it met us.</summary>
        internal int BlindBots{get{int n=0;foreach(var b in bots)if(!b.Dead&&Blind(b))n++;return n;}}internal int StageThrown{get;private set;}internal int StageOnPlayer{get;private set;}internal int StageBattedBack{get;private set;}
        internal void WearShirt(string id,Vector3 push,bool covers){foreach(var bot in bots)if(bot.Id==id)Wear(bot,push,covers);}
        void Wear(Bot bot,Vector3 push,bool covers)
        {
            if(bot.Dead)return;bot.Body.Shove(R26BotWorldUnity.V(push));if(!covers||runTime<bot.BlindUntil+R33StageRound.Rest&&bot.BlindUntil>0)return;bot.BlindUntil=runTime+R33StageRound.WearSeconds;bot.BurstLeft=0;bot.PauseTimer=Mathf.Max(bot.PauseTimer,R33StageRound.WearSeconds);
            if(bot.Avatar!=null&&loop.Gameplay!=null)loop.Gameplay.StageKit.Dress("bot/"+bot.Index,bot.Avatar.Head,R33StageRound.WearSeconds);
        }
        /// <summary>Alone: our own shirt met this collider (the damage has been done already).</summary>
        void StageHitBot(string kind,Collider c,Vector3 push){Bot bot;if(kind==R33StageRound.Shirt&&c!=null&&owners.TryGetValue(c,out bot)&&(!Allied(bot)||loop.ActualMatchRules.FriendlyFire))Wear(bot,push,true);}

        // ---- their own throws, alone (in a room the host's lobby flies them like anybody's)
        sealed class StageFlight{public Bot Owner;public bool Ours;public R33StageRound Round;public float Power;public R33StageView View;}
        readonly List<StageFlight> stageFlights=new List<StageFlight>();long stageSerial;StageFlight stageNow;Bot stageBot;bool stagePlayer;
        void StageShot(Bot bot,string kind,Vector3 muzzle,Vector3 at,Vector3 targetVel,float distance,R24LanBallisticProfile gun)
        {
            float interval=1f/Mathf.Max(.5f,gun.Rate)*Mathf.Lerp(1.5f,1.05f,Difficulty);bot.ShotTimer=interval;bot.BurstLeft-=1;if(bot.BurstLeft<1){bot.BurstLeft=0;bot.PauseTimer=bot.Random.Range(.9f,2.4f)*Mathf.Lerp(1.5f,.8f,Difficulty);}
            if(distance>(kind==R33StageRound.Shirt?46f:75f)||stageFlights.Count>=16)return;
            var aim=at+targetVel*(Mathf.Min(1.2f,distance/R33StageRound.Speed(kind))*Mathf.Lerp(.4f,.92f,Difficulty))-Vector3.up*bot.Random.Range(.15f,.6f);var way=kind==R33StageRound.Shirt?U3(R33StageRound.Lob(F(muzzle),F(aim))):(aim-muzzle).normalized;
            float spread=Mathf.Lerp(3.2f,1.1f,Difficulty)+bot.Body.Velocity.Length*.07f;way=(Quaternion.Euler(bot.Random.Signed*spread,bot.Random.Signed*spread,0)*way).normalized;
            if(onlineHost){if(ActiveHostLobby==null||!ActiveHostLobby.SubmitBotShot(bot.Id,kind,F(muzzle),F(way)))return;}
            else
            {
                var kit=loop.Gameplay.StageKit;kit.Muzzle(kind,muzzle,way);var r=new R33StageRound("botmove/stage/"+ ++stageSerial,kind,F(muzzle),F(way));stageFlights.Add(new StageFlight{Owner=bot,Round=r,Power=gun.Damage(1,false,0f),View=kit.Throw(kind,muzzle,U3(r.Velocity))});
                if(bot.Voice!=null)loop.Gameplay.PlayRemoteShot(kind,bot.Voice,"botmove-"+bot.Index);
            }
            StageThrown++;ShotsFired++;bot.Shots++;bot.LastShot=runTime;
        }
        void StepStage(float dt)
        {
            if(stageFlights.Count==0)return;var kit=loop.Gameplay.StageKit;
            for(int i=stageFlights.Count-1;i>=0;i--)
            {
                var f=stageFlights[i];stageNow=f;float left=dt;
                while(left>1e-5f&&!f.Round.Ended)
                {
                    float step=Mathf.Min(R33StageRound.Step,left);left-=step;var from=U3(f.Round.Position);stageBot=null;stagePlayer=false;var e=f.Round.Advance(step,SweepStage);var at=U3(f.Round.Position);var v=U3(f.Round.Velocity);
                    // Our own blade in its way: it goes back where it came from, and it is ours from then on.
                    if(!f.Ours&&e!=R33StageEvent.Stick&&f.Round.Kind==R33StageRound.Record&&loop.Gameplay.Health>0f&&kit.Bats(from,at)){f.Round.Ended=false;f.Round.Return(F(R26BotWorldUnity.U(f.Owner.Body.Feet)+Vector3.up*1.15f));f.Ours=true;StageBattedBack++;kit.Bounce(at,true);loop.Gameplay.StagePulse(0,.9f,.1f);loop.Gameplay.StagePulse(1,.9f,.1f);continue;}
                    if(e==R33StageEvent.Bounce)kit.Bounce(at,false);else if(e==R33StageEvent.Stick)kit.Land(f.View,at,v);else if(e==R33StageEvent.Hit){kit.Strike(f.Round.Kind,at,v,f.Round.Bounces);StageMeets(f,at);}
                }
                if(f.Round.Ended){kit.Drop(f.View);stageFlights.RemoveAt(i);}else kit.Fly(f.View,U3(f.Round.Position),U3(f.Round.Velocity),dt);
            }
        }
        R27Gl40Contact SweepStage(Float3 a,Float3 b,out float distance,out Float3 normal)
        {
            Vector3 from=U3(a),step=U3(b)-from;float length=step.magnitude;distance=length;normal=new Float3(0f,1f,0f);if(length<1e-6f)return R27Gl40Contact.None;var way=step/length;var touched=R27Gl40Contact.None;RaycastHit hit;float girth=R33StageRound.Girth(stageNow.Round.Kind);
            if(Physics.SphereCast(from,R33StageRound.Thin,way,out hit,length,R26BotWorldUnity.Mask,QueryTriggerInteraction.Ignore)){distance=hit.distance;normal=F(hit.normal);touched=R27Gl40Contact.World;}
            float road;Vector3 up;if(Speed.SkyRoads.SpeedSkyRoads.RaycastRoads(from,way,distance,out road,out up)&&road<distance){distance=road;normal=F(up);touched=R27Gl40Contact.World;}
            if(!stageNow.Ours&&loop.Gameplay.Health>0f&&(!Allied(stageNow.Owner)||loop.ActualMatchRules.FriendlyFire))
            {
                Vector3 head=loop.Rig.Head.transform.position;bool met=Touch(from,way,head,.16f+girth,ref distance);for(int k=1;k<=2;k++)met|=Touch(from,way,head+Vector3.down*(.42f*k),.27f+girth,ref distance);if(met){touched=R27Gl40Contact.Body;stagePlayer=true;}
            }
            foreach(var other in bots)
            {
                if(other.Dead||(stageNow.Ours?Allied(other):other==stageNow.Owner||SameSide(stageNow.Owner,other))&&!(loop.ActualMatchRules.FriendlyFire&&other!=stageNow.Owner))continue;var feet=R26BotWorldUnity.U(other.Body.Feet);
                bool met=Touch(from,way,feet+Vector3.up*.9f,.38f+girth,ref distance);met|=Touch(from,way,feet+Vector3.up*1.3f,.3f+girth,ref distance);met|=Touch(from,way,R26BotWorldUnity.U(other.Body.Head),.17f+girth,ref distance);if(met){touched=R27Gl40Contact.Body;stageBot=other;stagePlayer=false;}
            }
            return touched;
        }
        void StageMeets(StageFlight f,Vector3 at)
        {
            if(!BotAttacksAllowed)return;float hurt=f.Round.Damage(f.Power);var push=U3(f.Round.Shove);bool shirt=f.Round.Kind==R33StageRound.Shirt;
            if(stagePlayer){StageOnPlayer++;HitPlayer(f.Owner,hurt,at);if(shirt)loop.Gameplay.WearShirt(push,true);return;}
            var bot=stageBot;if(bot==null)return;if(f.Ours)BotHit(bot.HeadCollider,hurt);else Damage(bot,hurt*Mathf.Lerp(.7f,1f,Difficulty),f.Owner.Id);if(shirt)Wear(bot,push,true);
        }
#if UNITY_EDITOR
        /// <summary>Tests: every bot gets this gun from the next frame on; null gives back what the menu says.</summary>
        internal void StageMode(string gun){launchMode=gun==null?null:"guns:"+gun;}
#endif
        void DropStage(){if(stageFlights.Count==0)return;foreach(var f in stageFlights)if(f.View!=null&&f.View.Body!=null)Destroy(f.View.Body.gameObject);stageFlights.Clear();}
    }
}
#endif
