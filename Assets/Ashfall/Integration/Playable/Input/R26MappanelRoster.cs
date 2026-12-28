#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.UI.Zine;
using Ashfall.Modules.HealthStates;
using UnityEngine;

namespace Ashfall.Integration.Playable.Input
{
    // 0.2.0: the map sheet has no roster column (DESIGN §9). Players and bots are markers on the print, coloured relative to
    // you: crew (your team, or everyone outside a match) cyan, enemies red. Who is shown follows the same team visibility
    // policy as before (R26TeamVisibility); the voice buttons moved to a tape strip under the sheet (R26TacticalMap.Voice.cs).
    public sealed partial class R24TacticalMap
    {
        R24LanLobby rosterLobby;
        R24LanMember[] roster=System.Array.Empty<R24LanMember>();
        bool rosterDirty=true;
        string rosterOwnActor,ownName="YOU",presenceScene;
        int ownTeam=-1,rosterTeams;bool rosterMatch;
        // Kept for the remote avatar silhouettes (R26RemoteAvatar.TeamSilhouette), which tint by absolute team.
        static readonly Color[] TeamColors={Hex(R25Theme.Team2),Hex(R25Theme.Team1),Hex("54E39A"),Hex("D99CFF"),Hex("FFE16A"),Hex("5CE5EB"),Hex("FF89BB"),Hex("D4DCE6")};
        internal static Color TeamColor(int team){return team>=0&&team<TeamColors.Length?TeamColors[team]:Color.white;}
        void RosterChanged(){rosterDirty=true;nextDraw=0;}
        void UnbindRoster(){if(rosterLobby!=null)rosterLobby.Changed-=RosterChanged;rosterLobby=null;rosterDirty=true;}
        void ReadRoster()
        {
            var lobby=root.LanSession==null?null:root.LanSession.Lobby;
            if(lobby!=null&&lobby.State!=R24LanLobbyState.Hosting&&lobby.State!=R24LanLobbyState.Connected)lobby=null;
            if(!ReferenceEquals(lobby,rosterLobby)){UnbindRoster();rosterLobby=lobby;if(lobby!=null)lobby.Changed+=RosterChanged;}
            // Members returns a clone. Read it only after a lobby change, never per draw.
            if(rosterDirty){roster=lobby==null?System.Array.Empty<R24LanMember>():lobby.Members;rosterOwnActor=lobby==null?null:lobby.OwnActor;rosterDirty=false;}
            ownName="YOU";ownTeam=lobby==null?root.LocalMatchTeam:-1;
            for(int i=0;i<roster.Length;i++)if(roster[i].Actor==rosterOwnActor){ownName=roster[i].Name;ownTeam=roster[i].Team;break;}
            rosterMatch=rosterLobby!=null?R26TeamVisibility.Match(rosterLobby):root.ActualMatchRules!=null;
            rosterTeams=rosterLobby!=null&&rosterMatch?rosterLobby.SelectedMap.Rules.Teams:root.ActualMatchRules==null?0:root.ActualMatchRules.Teams;
        }
        // Updated by the actual draw path, also used by the opt-in runtime probe.
        readonly System.Collections.Generic.Dictionary<string,bool> teamVisMarkers=new System.Collections.Generic.Dictionary<string,bool>(System.StringComparer.Ordinal);
        public bool TryReadTeamMarker(string actor,out bool inactive){return teamVisMarkers.TryGetValue(actor,out inactive);}
        /// <summary>Markers drawn in the last refresh: crew, enemies, inactive crew.</summary>
        public int CrewMarkers{get;private set;}
        public int EnemyMarkers{get;private set;}
        public int AltitudeTags{get;private set;}
        LifeState RosterLife(string actor)
        {
            if(rosterLobby.TryReadHealth(actor,out var health))return health.Life;
            if(rosterLobby.TryReadSurvivalLife(actor,out var survival))
            {
                switch(survival)
                {
                    case "alive": return LifeState.Alive;
                    case "downed": return LifeState.Downed;
                    case "eliminated": return LifeState.Dead;
                    default: return LifeState.Spectator;
                }
            }
            return R26TeamVisibility.Match(rosterLobby) ? LifeState.Spectator : LifeState.Alive;
        }
        LifeState LocalLife()
        {
            if(root.Gameplay!=null&&root.Gameplay.LocalMatchHealth!=null)return root.Gameplay.LocalMatchHealth.Life;
            return root.Gameplay!=null&&root.Gameplay.Health<=0?LifeState.Dead:LifeState.Alive;
        }
        bool IsCrew(int team){return !rosterMatch||R26TeamVisibility.Teammate(rosterTeams,ownTeam,team);}
        void DrawMarkers()
        {
            ReadRoster();teamVisMarkers.Clear();CrewMarkers=EnemyMarkers=AltitudeTags=0;
            float ownY=root.Rig.transform.position.y;
            for(int i=0;i<roster.Length;i++)
            {
                var member=roster[i];if(member.Actor==rosterOwnActor)continue;
                R24LanPoseSnapshot snapshot=null;
                bool visible=R26TeamVisibility.Show(rosterMatch,rosterTeams,ownTeam,member.Team,false)&&rosterLobby.TryReadPresence(member.Actor,out snapshot)&&snapshot.Pose.Tracked&&snapshot.Pose.Scene==presenceScene&&Time.realtimeSinceStartupAsDouble-snapshot.ReceivedAt<=1;
                if(!visible)continue;
                LifeState life=RosterLife(member.Actor);var p=snapshot.Pose.Root.Position;
                Marker(member.Name,new Vector3(p.X,p.Y,p.Z),IsCrew(member.Team),life,ownY);
                teamVisMarkers[member.Actor]=R26TeamVisibility.Inactive(life);
            }
            var localBots=rosterLobby==null?BotMove.R26BotRuntime.Active:null;
            if(localBots!=null)
                for(int i=0;i<localBots.LiveCount;i++)
                {
                    localBots.ReadMarker(i,out int team,out Vector3 feet,out _);
                    LifeState life=localBots.ReadLife(i);
                    bool visible=R26TeamVisibility.Show(rosterMatch,rosterTeams,ownTeam,team,false)||(Speed.SpeedModifierBus.UavActive&&life==LifeState.Alive);
                    if(visible)Marker(BotMove.R26BotRuntime.BandName(i),feet,IsCrew(team),life,ownY);
                }
            LifeState ownLife=rosterLobby!=null?RosterLife(rosterOwnActor):LocalLife();
            You(root.Rig.transform.position,ownLife);
            if(rosterOwnActor!=null)teamVisMarkers[rosterOwnActor]=R26TeamVisibility.Inactive(ownLife);
        }
        void Marker(string name,Vector3 world,bool crew,LifeState life,float ownY)
        {
            var at=SheetOf(world);float r=D(.8f),rim=D(.18f);
            if(crew)
            {
                CrewMarkers++;Disc(at,r+rim,Toner);Disc(at,r,Crew,InkZ-.0002f);
                if(life!=LifeState.Alive)Cross(at,r*1.25f,D(.3f),Toner,InkZ-.0004f);
                // Name on a paper slip so it reads over every print tone.
                var slip=at+new Vector2(r+D(.45f),0);var label=Label(name,slip+new Vector2(D(.25f),0),ZineFont.BarlowBold,1.1f,Toner,D(8.5f));
                float w=Mathf.Min(D(8.5f),label.preferredWidth)+D(.5f);Box(slip+new Vector2(w*.5f,0),new Vector2(w,D(1.55f)),Paper);
            }
            else
            {
                // Downed or dead enemies are not shown (the old map's policy).
                if(life!=LifeState.Alive)return;
                EnemyMarkers++;Cross(at,r*2f,D(.62f),Toner);Cross(at,r*1.8f,D(.36f),Enemy,InkZ-.0002f);
            }
            Altitude(at,world.y-ownY,r);
        }
        void You(Vector3 world,LifeState life)
        {
            var uv=Uv(world);PlayerUv=uv;var at=Sheet(uv);
            var forward=plan!=null?root.Rig.Head.transform.forward:root.Map.transform.InverseTransformDirection(root.Rig.Head.transform.forward);var h=new Vector2(forward.x,forward.z);
            h=h.sqrMagnitude<1e-6f?Vector2.up:h.normalized;PlayerHeading=new Vector2(h.x,-h.y);
            var side=new Vector2(-h.y,h.x);float len=D(1.8f),wid=D(1.1f),o=D(.22f);
            Triangle(at+h*(len*.62f+o*1.6f),at-h*(len*.38f+o)+side*(wid*.5f+o),at-h*(len*.38f+o)-side*(wid*.5f+o),Toner,TopZ);
            Triangle(at+h*len*.62f,at-h*len*.38f-side*wid*.5f,at-h*len*.38f+side*wid*.5f,life==LifeState.Alive?Pink:ZineTheme.Faded,TopZ-.0002f);
        }
        void Altitude(Vector2 at,float dy,float r)
        {
            if(Mathf.Abs(dy)<=AltitudeFrom)return;AltitudeTags++;
            var c=at+new Vector2(-r-D(.9f),0);float s=D(.75f);
            if(dy>0)Triangle(c+new Vector2(0,s*.6f),c+new Vector2(s*.6f,-s*.45f),c+new Vector2(-s*.6f,-s*.45f),Toner);
            else Triangle(c+new Vector2(0,-s*.6f),c+new Vector2(-s*.6f,s*.45f),c+new Vector2(s*.6f,s*.45f),Toner);
            Label(Mathf.RoundToInt(Mathf.Abs(dy)).ToString(),c+new Vector2(-D(.6f),0),ZineFont.BarlowBold,1.0f,Toner,D(4f),TMPro.TextAlignmentOptions.Right);
        }
        static Color Hex(string s){uint value=uint.Parse(s,System.Globalization.NumberStyles.HexNumber,System.Globalization.CultureInfo.InvariantCulture);return new Color32((byte)(value>>16),(byte)(value>>8),(byte)value,255);}
    }
}
#endif
