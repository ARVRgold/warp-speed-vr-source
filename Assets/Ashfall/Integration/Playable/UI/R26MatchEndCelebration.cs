#if UNITY_6000_0_OR_NEWER
using System;using System.Collections.Generic;using UnityEngine;using Ashfall.Integration.Playable.Networking;using TMPro;
namespace Ashfall.Integration.Playable.UI
{
    // One anchored panel and one 64-particle burst per local winner. No camera effects.
    public sealed partial class R26MatchEndCelebration:MonoBehaviour
    {
        R23PlayableLoop root;GameObject panel;TextMeshPro countdown;AudioSource voice;AudioClip victory,shortCue;Material flat,confettiMaterial;
        Mesh confetti;Vector3[] confettiVertices;Vector3[] confettiOrigins,confettiVelocities;float burstAt;
        R26MatchEndResults shown;long shownEpoch=-1;double localEnds;float shownAt;int lastSecond=-1;
        TextMeshPro seriesList,seriesPage;
        int shownPage=-1;
        // Warp Speed playtest 1 item 22: every player's and bot's kills, two columns of KillsPerColumn rows, paged over
        // the 10 s like the series standings. Rebuilt only on show, page change or a new board (no per-frame strings).
        // Offline: the ranked rows (player + bots). LAN: the host's retained name/kill board (existing layout-8 pages,
        // every member incl. host bots); until it arrives, the receipt rows this peer already holds.
        const int KillsPerColumn=8,KillsPerPage=KillsPerColumn*2,KillNameChars=16;
        const float KillTop=.118f,KillRowHeight=.031f,KillColumnWidth=.53f;
        readonly TextMeshPro[] killNames=new TextMeshPro[2],killCounts=new TextMeshPro[2];TextMeshPro killPageLabel;
        readonly List<KeyValuePair<string,int>> killRows=new List<KeyValuePair<string,int>>(R24LanLobby.Capacity);
        readonly System.Text.StringBuilder killNameText=new System.Text.StringBuilder(512),killCountText=new System.Text.StringBuilder(128);
        int killOwn=-1,killPageShown=-1;object killSource;
        public string FiveLevelsBoard{get;private set;}
        // Names on result sheets travel without their player: a blocked one reads BLOCKED PLAYER here too (0.3.2).
        string Seen(string name){var lobby=root==null||root.LanSession==null?null:root.LanSession.Lobby;return lobby==null?name:lobby.ShownName(name);}
        string ShortName(string name){name=Seen(name);return name.Length>20?name.Substring(0,19)+"…":name;}
        public bool Visible{get{return panel!=null;}}public R26MatchEndResults Results{get{return shown;}}
        public void Initialize(R23PlayableLoop owner){root=owner;voice=gameObject.AddComponent<AudioSource>();voice.playOnAwake=false;voice.spatialBlend=0;voice.priority=64;shortCue=MakeCue();victory=Resources.Load<AudioClip>("R26MatchVictory");if(victory==null)Debug.LogWarning("R26 victory cue unavailable: R26MatchVictory resource missing");}
        void LateUpdate()
        {
            if(root==null||!root.Ready||root.Lobby==null||Speed.SpeedMixtape.Holds){Clear();return;}
            var lobby=root.LanSession==null?null:root.LanSession.Lobby;R26MatchEndResults result=null;long epoch=root.MatchEpoch;double now=Time.unscaledTimeAsDouble;
            bool series=lobby!=null&&lobby.SelectedMap!=null&&lobby.SelectedMap.Results&&Match.R24ArchiveRoundPolicy.FiveLevels(lobby.SelectedMap.MapId);
            if(!series&&(root.Lobby.Visible||root.ActualMatchRules==null)){Clear();return;}
            if(series&&(lobby.CompletedLevels!=lobby.SelectedMap.Round||lobby.SeriesStandings==null)){Clear();return;}
            if(lobby!=null){epoch=lobby.Epoch;now=lobby.EstimatedHostTime;var selection=lobby.SelectedMap;if(selection!=null&&selection.Results)result=lobby.MatchEndResults;}
            else if(!root.MatchActive){if(shown==null||shownEpoch!=epoch){var world=root.ReadWorldScoreState();var rows=new List<R26MatchEndRow>();var teams=new Dictionary<int,int>();foreach(var p in world.Players)rows.Add(new R26MatchEndRow(p.Id,p.Name,p.Team,p.Kills??0,p.Deaths??0,p.Score??0,0,0));foreach(var t in world.Rows)if(t.Team>=0)teams[t.Team]=t.Score??0;localEnds=now+R26MatchEndResults.Duration;if(root.ActualMatchRules.Mode=="waves"){rows.Sort(delegate(R26MatchEndRow a,R26MatchEndRow b){int c=b.Kills.CompareTo(a.Kills);if(c==0)c=a.Deaths.CompareTo(b.Deaths);return c!=0?c:StringComparer.Ordinal.Compare(a.Actor,b.Actor);});int wave=Math.Max(1,root.WaveReached);int humanOutcome=root.WavesCleared>=1?1:-1;var ranked=new R26MatchEndRow[rows.Count];int rank=1;for(int i=0;i<ranked.Length;i++){var p=rows[i];if(i>0&&(p.Kills!=rows[i-1].Kills||p.Deaths!=rows[i-1].Deaths))rank=i+1;int outcome=p.Team==Match.R28WaveRules.HumanTeam?humanOutcome:-1;ranked[i]=new R26MatchEndRow(p.Actor,p.Name,p.Team,p.Kills,p.Deaths,p.Score,rank,outcome,p.AliveHealthRevision,wave);}result=new R26MatchEndResults(localEnds,true,ranked,-1,wave,false,null);}else result=R26MatchEndResults.Rank(localEnds,world.Teams>0,rows,teams,false,Match.R24ArchiveRoundPolicy.FiveLevels(root.ActualMatchRules.MapId));}else result=shown;}
            if(result==null){Clear();return;}
            if(shown==null||shown.EndsAt!=result.EndsAt||shownEpoch!=epoch){Clear();shown=result;shownEpoch=epoch;Show(result.ForActor(lobby==null?"player":lobby.OwnActor));}
            if(panel==null)return;if(series)UpdateSeriesPage(lobby,now);else UpdateKillList(lobby,now);StepConfetti();voice.volume=R23MenuAudioEdges.Gain(root.UI.Settings.SfxVolume);StepActions(now); // 0.2.0 step 8: buttons, fuse pause, lazy follow (V020MatchEndActions.cs)
            int seconds=Math.Max(0,(int)Math.Ceiling((lobby==null?localEnds:result.EndsAt)-now));if(seconds!=lastSecond||fusePaused!=fuseShownPaused){lastSecond=seconds;fuseShownPaused=fusePaused;countdown.text=FuseText(lobby==null,result.NextRound,seconds);}
            if(lobby==null&&now>=localEnds){var last=shown;Clear();if(!Speed.SpeedMixtape.MatchDone(last))root.ReturnToMapLobby();}
        }
        void Show(R26MatchEndRow row)
        {
            if(row==null)return;shownAt=Time.unscaledTime;lastSecond=-1;
            if(!root.Lobby.Visible){root.Gameplay.HolsterCurrent();root.Consumables.Stow();if(root.Explosives!=null&&root.Explosives.FlashSmoke!=null)root.Explosives.FlashSmoke.Release();}
            root.UI.SetPlaying();
            var shader=Resources.Load<Shader>("R23VrUi");
            flat=new Material(shader);flat.renderQueue=4110;flat.color=Hex(R25Theme.Panel);
            panel=new GameObject("R26 match results / fixed world anchor");var view=root.Rig.Head.transform;Vector3 forward=Vector3.ProjectOnPlane(view.forward,Vector3.up).normalized;if(forward.sqrMagnitude<.5f)forward=Vector3.forward;
            panel.transform.SetPositionAndRotation(view.position+forward*1.8f,Quaternion.LookRotation(forward,Vector3.up));
            PosterBacking(); // 0.2.0 step 8: torn paper poster in place of the navy quad (V020MatchEndPoster.cs)
            var lobby=root.LanSession==null?null:root.LanSession.Lobby;
            bool series=lobby!=null&&lobby.SeriesStandings!=null&&Match.R24ArchiveRoundPolicy.FiveLevels(lobby.MapId);
            var show=Speed.SpeedShow.Current;if(lobby!=null&&!(show is Speed.AllNighter.SpeedNight))show=null; // 0.3.0: a night in a room is everybody's
            bool celebrate=show!=null?show.Won:row.Outcome>0;
            if(series){
                var standings=lobby.SeriesStandings;int level=lobby.SelectedMap.Round;
                bool tied=standings.Count>1&&standings[0].Points==standings[1].Points;
                string leader=standings.Count==0?"NO SCORES":tied?"OVERALL DRAW":ShortName(standings[0].Name)+" WINS";
                string levelWinner=shown.Teams?(shown.WinningTeam<0?null:"TEAM "+(shown.WinningTeam+1)):shown.WinnerName;
                string levelLine=levelWinner==null?"LEVEL DRAW":"LEVEL WINNER   "+ShortName(levelWinner);
                string headline=shown.NextRound?levelLine:leader;
                SeriesLabel(shown.NextRound?"LEVEL "+level+" / 5 COMPLETE":"FIVE LEVELS  /  FINAL",.34f,.045f,Hex(R25Theme.TextDim));
                SeriesLabel(headline,.235f,.075f,Hex(R25Theme.EmberHot));
                SeriesLabel(shown.NextRound?"TOTAL SCORE":levelLine+"     •     TOTAL SCORE",.105f,.033f,Hex(R25Theme.TextDim));
                seriesList=Label("",-.075f,.039f,Hex(R25Theme.Text));seriesList.rectTransform.sizeDelta=new Vector2(WordRoom,.34f);Pitch(seriesList,.050f);
                seriesPage=Label("",-.255f,.025f,Hex(R25Theme.TextDim));
                if(!shown.NextRound)celebrate=standings.Count>0&&!tied&&standings[0].Id==R24LanLobby.SeriesId(shown.Teams,row.Team,row.Actor);
                FiveLevelsBoard=headline;
            }else{
                bool waves=root.ActualMatchRules!=null&&root.ActualMatchRules.Mode=="waves";
                string placement=R26MatchEndResults.Placement(row.Rank).ToUpperInvariant();
                int waveReached=Math.Max(1,shown.WinningScore);
                int wavesCleared=lobby==null?root.WavesCleared:lobby.State==R24LanLobbyState.Hosting?lobby.HostWavesCleared:Math.Max(0,waveReached-1);
                var night=show;if(night!=null)wavesCleared=root.WavesCleared;string title=night!=null?night.ResultTitle(root.WavesCleared):waves?"WAVE "+waveReached+" REACHED":shown.Teams?(row.Outcome>0?"VICTORY":row.Outcome==0?"DRAW":"DEFEAT"):placement+" PLACE";
                Label(title,.355f,.08f,celebrate?Hex(R25Theme.EmberHot):Hex(R25Theme.Text));
                bool levels=!waves&&Match.R24ArchiveRoundPolicy.FiveLevels(root.ActualMatchRules.MapId);
                string summary=night!=null?night.ResultLine(wavesCleared):waves?(wavesCleared==0?"WIPED ON WAVE 1":wavesCleared==1?"1 WAVE CLEARED":wavesCleared+" WAVES CLEARED"):shown.Teams?placement+" IN ROOM":"MATCH COMPLETE";
                if(levels&&night==null)summary=shown.Teams?(shown.WinningTeam<0?"TEAMS TIED AT "+shown.WinningScore:"TEAM "+(shown.WinningTeam+1)+" WINS"):
                    shown.WinnerName==null?"TIED FOR FIRST":"WINNER  "+ShortName(shown.WinnerName);
                bool own=BuildShow(night); // 0.3.0: stars of a gig, riffs of a night (V030MatchEndText.cs)
                Label(night!=null&&night.ResultStars!=null?night.Mode=="gig"?((Speed.SpeedGigRun)night).Gig.Title:"":summary,.268f,.040f,Hex(R25Theme.TextDim));
                if(own){if(row.Kills+row.Deaths>0)SeriesLabel("KILLS  "+row.Kills+"     DEATHS  "+row.Deaths,-.135f,.044f,Hex(R25Theme.Text));}
                else{
                SeriesLabel("KILLS  "+row.Kills+"     "+(levels?(shown.Teams?"TEAM SCORE  "+row.TeamScore:"SCORE  "+row.Score)+"     ":"")+"DEATHS  "+row.Deaths,.21f,.044f,Hex(R25Theme.Text));
                killPageLabel=Label("EVERY PLAYER  /  KILLS",.148f,.026f,Hex(R25Theme.TextDim));
                for(int c=0;c<2;c++){killNames[c]=Rows(0f,KillTop,KillRowHeight,false);killCounts[c]=Rows(0f,KillTop,KillRowHeight,true);}
                }
                killSource=null;killPageShown=-1;killOwn=-1;killRows.Clear();
                BuildStub(row,levels,shown.Teams); // 0.2.0 step 8: ticket stub (V020MatchEndPoster.cs)
            }
            bool localPoster=lobby==null&&!series,tape=localPoster&&Speed.SpeedMixtape.Runs(root.ActualMatchRules);if(tape)localEnds=Time.unscaledTimeAsDouble+TapeSeconds;BuildActions(localPoster&&!tape);StartFollow();
            countdown=Label(FuseText(lobby==null,shown.NextRound,(int)Math.Ceiling(R26MatchEndResults.Duration)),localPoster?FuseY:-.34f,localPoster?.032f:.034f,Hex(R25Theme.TextDim));
            voice.volume=R23MenuAudioEdges.Gain(root.UI.Settings.SfxVolume);voice.clip=celebrate&&victory!=null?victory:shortCue;if(voice.volume>0){voice.Play();if(R25NetBot.Requested)Debug.LogFormat("R26 MUSIC results clip={0} length={1:F3} channels={2} rate={3} load={4} playing={5} outcome={6} gain={7:F3}",voice.clip.name,voice.clip.length,voice.clip.channels,voice.clip.frequency,voice.clip.loadState,voice.isPlaying,row.Outcome,voice.volume);}if(celebrate)Burst();
            Debug.Log("R26 MATCHEND show epoch="+shownEpoch+" duration=10 actor="+row.Actor+" rank="+row.Rank+" kills="+row.Kills+" deaths="+row.Deaths+" outcome="+row.Outcome+" ends="+shown.EndsAt.ToString("F3",System.Globalization.CultureInfo.InvariantCulture));
            foreach(var p in shown.Rows)Debug.Log("R26 MATCHEND row actor="+p.Actor+" rank="+p.Rank+" kills="+p.Kills+" deaths="+p.Deaths+" outcome="+p.Outcome);
        }
        void SeriesLabel(string value,float y,float height,Color color)
        {
            var label=Label(value,y,height,color);
            Fit(label,WordRoom);
        }
        void UpdateSeriesPage(R24LanLobby lobby,double now)
        {
            var rows=lobby.SeriesStandings;const int perPage=5;
            int pages=Math.Max(1,(rows.Count+perPage-1)/perPage);
            double elapsed=R26MatchEndResults.Duration-Math.Max(0,shown.EndsAt-now);
            int page=Math.Max(0,Math.Min(pages-1,(int)(elapsed*pages/R26MatchEndResults.Duration)));
            if(page==shownPage)return;shownPage=page;
            var lines=new List<string>();for(int i=page*perPage;i<Math.Min(rows.Count,(page+1)*perPage);i++)
                lines.Add(ShortName(rows[i].Name)+"     "+rows[i].Points);
            seriesList.text=rows.Count==0?"NO SCORES":String.Join("\n",lines.ToArray());
            seriesPage.text=pages>1?(page+1)+" / "+pages:"";
        }
        // Called every frame while the non-series panel is up; returns before any allocation unless the
        // source board or the page changed.
        void UpdateKillList(R24LanLobby lobby,double now)
        {
            if(killNames[0]==null||shown==null)return;
            var board=lobby==null?null:lobby.RetainedScoreboard;object source=board!=null&&board.Count>0?(object)board:shown;
            if(!ReferenceEquals(source,killSource)){killSource=source;killPageShown=-1;FillKillRows(lobby,board!=null&&board.Count>0?board:null);}
            int pages=Math.Max(1,(killRows.Count+KillsPerPage-1)/KillsPerPage);
            double elapsed=R26MatchEndResults.Duration-Math.Max(0,shown.EndsAt-now);
            int page=Math.Max(0,Math.Min(pages-1,(int)(elapsed*pages/R26MatchEndResults.Duration)));
            if(page==killPageShown)return;killPageShown=page;
            int first=page*KillsPerPage,count=Math.Min(KillsPerPage,killRows.Count-first);bool single=pages==1&&count<=KillsPerColumn;
            float big=single?1.42f:1f; // a short list fills the sheet
            for(int c=0;c<2;c++){
                int from=first+c*KillsPerColumn,to=Math.Min(first+count,from+KillsPerColumn);
                killNameText.Length=0;killCountText.Length=0;
                for(int i=from;i<to;i++){
                    if(i>from){killNameText.Append('\n');killCountText.Append('\n');}
                    bool own=i==killOwn;if(own){killNameText.Append("<color=#").Append(OwnRowHex).Append('>');killCountText.Append("<color=#").Append(OwnRowHex).Append('>');}
                    int place=i;while(place>0&&killRows[place-1].Value==killRows[i].Value)place--; // equal scores share a place
                    killNameText.Append(place+1).Append(".  ").Append(killRows[i].Key);killCountText.Append(killRows[i].Value);
                    if(own){killNameText.Append("</color>");killCountText.Append("</color>");}
                }
                float left=single?-.43f:c==0?-.575f:.045f,width=single?.86f:KillColumnWidth;
                var names=killNames[c];names.text=killNameText.ToString();names.transform.localScale=killCounts[c].transform.localScale=new Vector3(big,big,1);names.transform.localPosition=new Vector3(left,KillTop,-.008f);
                killCounts[c].text=killCountText.ToString();killCounts[c].transform.localPosition=new Vector3(left+width,KillTop,-.008f);
                // Squeeze only horizontally so name lines stay level with their kill counts.
                float nameWidth=names.text.Length==0?0:names.GetPreferredValues(names.text).x,room=(width-.075f*big)/big;
                if(nameWidth>room)names.transform.localScale=new Vector3(big*room/nameWidth,big,1);
            }
            string what=TapeFight&&(board==null||board.Count==0)?"EVERY PLAYER  /  POINTS":"EVERY PLAYER  /  KILLS";killPageLabel.text=pages>1?what+"     "+(page+1)+" / "+pages:killRows.Count==0?"NO SCORES":what;
        }
        // Rows arrive ranked (most kills first). Rebuilt only when the source changes.
        void FillKillRows(R24LanLobby lobby,IReadOnlyList<KeyValuePair<string,int>> board)
        {
            killRows.Clear();killOwn=-1;
            if(board!=null){
                // The board carries names only: the own row is the first one with this peer's name and final kills.
                string ownName=null;var ownRow=shown.ForActor(lobby.OwnActor);
                foreach(var member in lobby.Members)if(member.Actor==lobby.OwnActor){ownName=member.Name;break;}
                for(int i=0;i<board.Count;i++){
                    killRows.Add(new KeyValuePair<string,int>(KillName(Seen(board[i].Key)),board[i].Value));
                    if(killOwn<0&&ownName!=null&&board[i].Key==ownName&&(ownRow==null||ownRow.Kills==board[i].Value))killOwn=i;
                }
                return;
            }
            // Offline rows hold the player and every bot. A LAN guest's receipt holds only its own row,
            // named by actor id, so the roster name is shown for it.
            var roster=lobby==null?null:lobby.Members;string own=lobby==null?"player":lobby.OwnActor;
            foreach(var row in shown.Rows){
                string name=row.Name;if(roster!=null)foreach(var member in roster)if(member.Actor==row.Actor){name=member.Name;break;}
                if(row.Actor==own)killOwn=killRows.Count;
                killRows.Add(new KeyValuePair<string,int>(KillName(Seen(name)),TapeFight?row.Score:row.Kills));
            }
        }
        // A BOOTLEG is won by carrying the tape: the sheet lists points there, not kills.
        bool TapeFight{get{return shown!=null&&!shown.Teams&&root.ActualMatchRules!=null&&root.ActualMatchRules.Bootleg;}}
        static string KillName(string name)
        {
            if(String.IsNullOrEmpty(name))return "?";
            if(name.IndexOf('<')>=0)name=name.Replace('<','(').Replace('>',')');
            return name.Length>KillNameChars?name.Substring(0,KillNameChars-1)+"…":name;
        }
        void Burst()
        {
            // The project deliberately excludes Unity's particle module. A single dynamic mesh
            // supplies 48 ballistic confetti particles, 96 triangles and one draw call.
            const int count=48;var go=new GameObject("Winner confetti / 48 mesh particles");go.layer=5;go.transform.SetParent(panel.transform,false);
            confetti=new Mesh();confetti.name="R26 bounded confetti";confetti.MarkDynamic();confettiVertices=new Vector3[count*4];confettiOrigins=new Vector3[count];confettiVelocities=new Vector3[count];var colors=new Color[count*4];var indices=new int[count*6];var random=new System.Random(26);
            for(int i=0;i<count;i++){confettiOrigins[i]=new Vector3((float)random.NextDouble()*1.4f-.7f,.3f+(float)random.NextDouble()*.35f,-.2f);confettiVelocities[i]=new Vector3((float)random.NextDouble()*.6f-.3f,.35f+(float)random.NextDouble()*.65f,0);for(int j=0;j<4;j++)colors[i*4+j]=Confetti(i);int v=i*4,k=i*6;indices[k]=v;indices[k+1]=v+1;indices[k+2]=v+2;indices[k+3]=v;indices[k+4]=v+2;indices[k+5]=v+3;}
            confetti.vertices=confettiVertices;confetti.colors=colors;confetti.triangles=indices;go.AddComponent<MeshFilter>().sharedMesh=confetti;var renderer=go.AddComponent<MeshRenderer>();confettiMaterial=new Material(flat);confettiMaterial.color=Color.white;confettiMaterial.renderQueue=4112;renderer.sharedMaterial=confettiMaterial;renderer.sortingOrder=ConfettiOrder;renderer.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;renderer.receiveShadows=false;burstAt=Time.unscaledTime;StepConfetti();
        }
        void StepConfetti(){if(confetti==null)return;float t=Time.unscaledTime-burstAt;if(t>2.8f){confetti.Clear();return;}for(int i=0;i<confettiOrigins.Length;i++){Vector3 at=confettiOrigins[i]+confettiVelocities[i]*t+Vector3.down*(.45f*t*t);float angle=i+t*(i%2==0?4:-4);Vector3 x=new Vector3(Mathf.Cos(angle),Mathf.Sin(angle),0)*.011f,y=new Vector3(-x.y,x.x,0)*.6f;int v=i*4;confettiVertices[v]=at-x-y;confettiVertices[v+1]=at+x-y;confettiVertices[v+2]=at+x+y;confettiVertices[v+3]=at-x+y;}confetti.vertices=confettiVertices;confetti.RecalculateBounds();}

        // 0.2.0 step 8 (audit: one-colour confetti): every piece takes one of the seven tracer colours (the six gun families and
        // "other", R26TracerStyles via ZineTheme), fully opaque.
        static Color Confetti(int i){var c=Zine.ZineTheme.FamilyInk((Zine.ZineFamily)(i%7));c.a=1f;return c;}
        static Color Hex(string value){Color color;ColorUtility.TryParseHtmlString("#"+value,out color);return color;}
        // Short two-note cue for draws, defeats, and a missing victory asset.
        static AudioClip MakeCue(){const int rate=22050;var samples=new float[rate];for(int i=0;i<samples.Length;i++){float t=i/(float)rate,local=t% .5f;float hz=t<.5f?392:523.25f;float envelope=Mathf.Min(1,local/.015f)*Mathf.Exp(-local*8);samples[i]=.16f*envelope*Mathf.Sin(2*Mathf.PI*hz*t);}var clip=AudioClip.Create("R26 results short cue",samples.Length,1,rate,false);clip.SetData(samples,0);return clip;}
        void Clear(){ClearActions();ClearPoster();ClearPictures();if(panel!=null){Debug.Log("R26 MATCHEND hide elapsed="+(Time.unscaledTime-shownAt).ToString("F3",System.Globalization.CultureInfo.InvariantCulture));Destroy(panel);}panel=null;countdown=null;shown=null;seriesList=seriesPage=null;shownPage=-1;FiveLevelsBoard=null;for(int c=0;c<2;c++)killNames[c]=killCounts[c]=null;killPageLabel=null;killSource=null;killPageShown=-1;killOwn=-1;killRows.Clear();if(flat!=null)Destroy(flat);if(confettiMaterial!=null)Destroy(confettiMaterial);flat=confettiMaterial=null;if(confetti!=null)Destroy(confetti);confetti=null;if(voice!=null)voice.Stop();}
        void OnDisable(){Clear();}void OnDestroy(){Clear();if(shortCue!=null)Destroy(shortCue);if(voice!=null)Destroy(voice);}
    }
}
#endif
