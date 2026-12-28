using System;
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Integration.Playable.Speed;
using UnityEngine;
using Ashfall.Modules.HealthStates;
using Ashfall.Modules.Modes;
namespace Ashfall.Integration.Playable.Match
{
    // Offline adapter to the existing round scorer, not a second scoring store.
    // Configured bot slots enter the round roster together, even when their avatars load on different frames.
    public sealed class R24LocalMatchScores : IModeRoster
    {
        sealed class Gate:IAuthorityGate
        {
            public RuleResult Validate(CommandContext c)
            {return c.IsAuthority&&c.SessionId=="r24-local-scores"&&c.ActorId=="director"&&c.AuthorityEpoch==0?RuleResult.Accept():RuleResult.Reject("local-score-owner");}
        }
        readonly RoundController scorer;
        readonly Func<HealthSnapshot> readHealth;
        readonly Func<string> readName;
        readonly Dictionary<string,ModeActor> bots=new Dictionary<string,ModeActor>();
        readonly Dictionary<string,int> botDeaths=new Dictionary<string,int>();
        public int BotDeaths(string id){int deaths;return botDeaths.TryGetValue(id,out deaths)?deaths:0;}
        int configuredBots;
        bool hadKnockdown;
        public void ConfigureBots(int count,int localTeam,int teams,double elapsed=0)
        {
            var assigned=new int[count<0?0:count];
            for(int i=0;i<assigned.Length;i++)assigned[i]=teams>0?(localTeam+i+1)%teams:-1;
            ConfigureBots(assigned,elapsed);
        }
        public void ConfigureBots(int[] botTeams,double elapsed=0)
        {
            int count=botTeams==null?0:botTeams.Length;
            bool changed=count!=configuredBots;
            if(!changed)
                for(int i=0;i<count;i++)
                    if(!bots.TryGetValue("botmove/"+i,out var existing)||existing.Team!=botTeams[i]){changed=true;break;}
            if(!changed)return;
            for(int i=count;i<configuredBots;i++)bots.Remove("botmove/"+i);
            for(int i=0;i<count;i++){
                string id="botmove/"+i;
                if(bots.TryGetValue(id,out var existing))
                    bots[id]=new ModeActor(id,existing.Name,botTeams[i],existing.Life,existing.Loaded,existing.Spectator);
                else
                    bots[id]=new ModeActor(id,BotMove.R26BotRuntime.BandName(i),botTeams[i],"alive",false,false);
            }
            bool removed=count<configuredBots;
            configuredBots=count;
            Revision++;
            if((removed||hadKnockdown)&&hadKnockdown&&!Finished)scorer.AdvanceClock(elapsed);
        }
        // Keep staggered deployments reserved. Once the map actually refuses a site, an
        // empty slot cannot keep a wiped team alive. A later successful spawn replaces it.
        public void ReportBlockedDeployment(int firstUnplaced,double elapsed)
        {
            bool changed=false;
            for(int i=firstUnplaced;i<configuredBots;i++){
                string id="botmove/"+i;
                if(!bots.TryGetValue(id,out var slot)||slot.Loaded||slot.Life!="alive")continue;
                bots[id]=new ModeActor(id,slot.Name,slot.Team,"deploying",false,false);
                changed=true;
            }
            if(!changed)return;
            Revision++;
            if(hadKnockdown&&!Finished)scorer.AdvanceClock(elapsed);
        }
        public int BotCount{get{return configuredBots;}}
        public void SetBot(ModeActor actor){bots[actor.Id]=actor;Revision++;}
        public int Kills(string id){return scorer.PersonalScore(id);}
        public string SurvivalOutcome(int localTeam)
        {
            if (scorer.EndReason != "last_side") return "";
            foreach (var actor in Snapshot())
                if (actor.Life == "alive") return actor.Team == localTeam && localTeam >= 0 || actor.Id == "player"
                    ? " | VICTORY" : " | DEFEAT";
            return " | DRAW";
        }
        public bool Finished{get{return scorer.Stage==RoundStage.Results;}}
        public void Knockdown(string victim,string killer,long life,double elapsed,Vector3 victimPosition=default,bool isHeadshot=false)
        {
            if(Finished)return;
            int previousKills=killer=="player"?PersonalKills:0;fallenAt=victimPosition;
            var result=scorer.RecordKnockdown(Context(),new Knockdown(victim,killer,life),elapsed);
            if(!result.Accepted)throw new InvalidOperationException("Offline match score refused: "+result.Reason);
            hadKnockdown=true;
            if(victim!="player")botDeaths[victim]=(int)life;
            SpeedHealthDrops.QueueOfflineDeath(victim,victimPosition);
            Revision++;
            if(killer=="player"&&PersonalKills>previousKills)
                SpeedModifierBus.RaiseKillConfirmed(killer,victim,victimPosition,isHeadshot);
        }
        /// <summary>Who took the player out last (null: the world).</summary>
        public string LastKiller{get;private set;}
        long sequence;int observedDeaths;
        public long Revision {get;private set;}
        CommandContext Context(){long next=++sequence;return new CommandContext("r24-local-scores","director","score-"+next,next,0,true);}
        public R24LocalMatchScores(R24PlayableMatchRules rules,Func<HealthSnapshot> actualPlayerHealth,Func<string> actualPlayerName=null)
        {
            if(rules==null||actualPlayerHealth==null||actualPlayerHealth()==null)throw new ArgumentException("Actual configured local match player required");
            readName=actualPlayerName;readHealth=actualPlayerHealth;observedDeaths=readHealth().Deaths;
            scorer=new RoundController(new ModeRules(rules.SessionMode,rules.Teams,(rules.Mode=="revive"||rules.Mode=="waves")?0:rules.ScoreLimit,rules.TimeLimit,1),this,"director","r24-local-scores",0,new Gate(),2048);
            scorer.Worth=KillWorth;
            if(!scorer.StartRound(Context(),0).Accepted)throw new InvalidOperationException("Local score round start refused");
        }
        public bool TryGet(string actorId,out ModeActor actor)
        {
            var p=readHealth();actor=new ModeActor();if(actorId!="player")return bots.TryGetValue(actorId,out actor);if(p==null)return false;
            actor=new ModeActor("player",readName==null?actorId:readName(),p.Team,p.Life==LifeState.Alive?"alive":p.Life==LifeState.Downed?"downed":"eliminated",true,false);return true;
        }
        public ModeActor[] Snapshot(){ModeActor player;var all=new List<ModeActor>(bots.Values);if(TryGet("player",out player))all.Add(player);return all.ToArray();}
        public void Observe(HealthSnapshot actualHealth,double elapsed,string killer=null)
        {
            if(actualHealth==null||actualHealth.Id!="player"||actualHealth.Deaths<=observedDeaths)return;
            // World damage has no killer. Bot hits supply their actor ID at the damage entry point.
            LastKiller=killer;Knockdown("player",killer,actualHealth.LifeGeneration,elapsed);
            observedDeaths=actualHealth.Deaths;
            SpeedModifierBus.RaisePlayerDeath("player");
        }
        /// <summary>0.3.0: kills count double in the last minute, and a gig may have its own idea (killer, victim, where the victim fell).</summary>
        public bool Rush;public Func<string,string,Vector3,int> Extra;Vector3 fallenAt;
        /// <summary>BOOTLEG: kills are worth nothing on the score sheet, the tape is.</summary>
        public bool TapeOnly;
        public bool Award(string id,int points,double elapsed){if(Finished)return false;bool ok=scorer.Award(Context(),id,points,elapsed).Accepted;if(ok)Revision++;return ok;}
        int KillWorth(string killer,string victim){if(TapeOnly)return 0;int n=Extra==null?1:Math.Max(1,Extra(killer,victim,fallenAt));return Rush?n*2:n;}
        /// <summary>What a player without a team stands at (kills, with the doubles).</summary>
        public int Points(string id){foreach(var row in scorer.CumulativeScores())if(row.Id==id)return row.Score;return 0;}
        public int PersonalKills {get{return scorer.PersonalScore("player");}}
        public int TeamKills(int team)
        {foreach(var row in scorer.Scores())if(row.Id=="team:"+team)return row.Score;return 0;}
    }
}
