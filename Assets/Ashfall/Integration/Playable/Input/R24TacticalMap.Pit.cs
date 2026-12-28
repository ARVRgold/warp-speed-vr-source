#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.Speed.Pit;
using Ashfall.Integration.Playable.UI.Zine;
using Ashfall.Modules.HealthStates;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.Input
{
    // 0.5.1: the same sheet, opened the same way, in THE PIT: the plan of the room you are in and of what is next to it, the storey
    // you stand on (PitPlan prints it from the floor's own geometry). Ten times a second the marks: you, friends, foes that see you,
    // doors open and shut, what lies there to be taken, and where to go now, with the way there as dots.
    public sealed partial class R24TacticalMap
    {
        /// <summary>How often somebody on this machine has opened the map in THE PIT, and whether it is open now (the lesson of level 0 waits for it).</summary>
        public static int PitLooks {get;private set;}
        public static bool PitOpen {get;private set;}
        PitPlan plan;PitStage planStage;bool planHeld,planMine;
        /// <summary>The sheet shows a room of THE PIT.</summary>
        public bool PitBound {get{return plan!=null;}}
        public string PitRoomShown {get{return plan==null?null:plan.Slug+" "+planStage.Run.Floor.Rooms[plan.Room].Id;}}
        public int PitDoorsShown {get;private set;}
        public int PitItemsShown {get;private set;}
        public bool PitGoalShown {get;private set;}
        static readonly string[] PitLegend={"YOU","FRIEND","SEES YOU","HEALTH","TAKE IT","DOOR SHUT"};

        /// <summary>Whether this pull of the trigger is meant for the map: the yellow hook of level 8 has the same trigger, and as long as the hook is in the hand there is no map (0.5.5; the wheel puts the hook away).</summary>
        internal bool PitTrigger(PitStage stage,bool pressed)
        {
            if(!pressed){planHeld=planMine=false;return false;}
            if(!planHeld){planHeld=true;var you=stage.You;planMine=you==null||!you.HookReady;}
            return planMine;
        }
        bool BindPit(PitStage stage)
        {
            if(stage==null||!stage.Ready||!stage.Entered||stage.You==null||stage.Run.Floor==null||stage.Run.Floor.Nav==null)return false;
            if(!PitOpen)stage.PlanAsked();
            if(plan!=null&&planStage==stage&&plan.Good(stage.Run)&&plan.Fits(stage.Run.Floor.Slug,PitRoomOf(stage),stage.You.Feet))return true;
            var next=stage.Plan(stage.You.Feet);if(next==null)return false;if(plan==next&&planStage==stage)return true;
            ReleaseOverview();ReleaseRace();plan=next;planStage=stage;boundMap="pit:"+plan.Slug+":"+plan.Room;boundHash=null;presenceScene=null;printRect=plan.Area;printTexture=plan.Print;BakedPrint=false;ContentShare=1;
            float aspect=printRect.width/Mathf.Max(.001f,printRect.height);sheetSize=aspect>=1?new Vector2(LongSide,LongSide/aspect):new Vector2(LongSide*aspect,LongSide);
            BuildSheet();SortAbove(board);nextDraw=0;return true;
        }
        static int PitRoomOf(PitStage stage){int room=stage.Run.Floor.RoomAt(stage.You.Head);return room<0&&stage.Run.Script!=null?stage.Run.Script.RoomNow:room;}
        void ReleasePit(){if(plan==null)return;plan=null;planStage=null;printTexture=null;if(printMaterial!=null)printMaterial.mainTexture=null;boundMap=boundHash=null;}
        void PitCount(bool open,Speed.Pit.PitStage stage){if(open&&!PitOpen)PitLooks++;PitOpen=open;}

        string[] LegendNow {get{return plan!=null?PitLegend:LegendWords;}}
        float AltitudeFrom {get{return plan!=null?2.2f:AltitudeTagMetres;}}

        void DrawPit()
        {
            if(faceRenderer!=null&&faceRenderer.enabled)faceRenderer.enabled=false;
            var run=planStage.Run;var you=planStage.You;var floor=run.Floor;ReadRoster();CrewMarkers=EnemyMarkers=AltitudeTags=PitDoorsShown=PitItemsShown=0;
            DrawNorth();rimmed=true;float ownY=you.Feet.y;
            foreach(var d in floor.Doors)
            {
                if(!OnPlan(d.At)||Mathf.Abs(d.At.y-plan.Y)>PitPlan.Storey+1f)continue;PitDoorsShown++;var side=Quaternion.Euler(0,d.Yaw,0)*Vector3.right*Mathf.Max(.5f,d.Wide*.5f);Door(SheetOf(d.At-side),SheetOf(d.At+side),d.Open);
            }
            foreach(var i in run.Items.All)
            {
                if(i.Gone||i.Had.Contains(you.Index)||!OnPlan(i.At)||!floor.In(plan.Room,i.At+Vector3.up*.2f))continue;
                // A golden pick is a find: the map has it only once you could see it yourself.
                if(i.What=="pick"&&!floor.Clear(you.Head,run.Items.Center(i)))continue;
                PitItemsShown++;var at=SheetOf(i.At);if(i.Wide)Health(at,i.What=="ammo");else if(i.What=="pick")PickMark(at);else Diamond(at,D(1.25f));Altitude(at,i.At.y-ownY,D(.8f));
            }
            PitGoalShown=false;Vector3 goal;string word;bool go=planStage.Whither(out goal,out word);if(go)Dots(run,you.Feet,goal);
            foreach(var f in run.Foes)
            {
                if(f.Dead||f.Brain==null||f.Brain.Thing||f.Brain.Dozes||(f.Mood&PitMood.Hidden)!=0||!OnPlan(f.Pos)||!floor.Clear(you.Head,f.Middle))continue;
                bool big=f.Most>=400f;var at=SheetOf(f.Pos);EnemyMarkers++;float r=D(big?1.3f:.8f);Cross(at,r*2f,D(big?.85f:.62f),Toner);Cross(at,r*1.8f,D(big?.55f:.36f),Enemy,InkZ-.0002f);Altitude(at,f.Pos.y-ownY,r);
            }
            foreach(var b in run.Bodies)if(b!=you&&b.Here&&OnPlan(b.Feet))Marker(planStage.Link==null?"FRIEND":planStage.Link.NameOf(b.Index),b.Feet,true,b.Down?LifeState.Downed:LifeState.Alive,ownY);
            You(you.Feet,you.Down?LifeState.Downed:LifeState.Alive);rimmed=false;
            if(go){var way=goal-you.Feet;string storey=way.y>2.2f?" UP":way.y<-2.2f?" DOWN":"";DrawGoal(goal,word,PitNav.Flat(way).magnitude,storey);PitGoalShown=true;}else ObjectiveShown=false;
            DrawStrips();
        }
        bool OnPlan(Vector3 p){var a=plan.Area;return p.x>=a.xMin&&p.x<=a.xMax&&p.z>=a.yMin&&p.z<=a.yMax;}

        // A shut door is a black bar with a bolt, an open one a gap between two posts.
        void Door(Vector2 a,Vector2 b,bool open)
        {
            var way=(b-a).normalized;float w=D(.62f);if((b-a).magnitude<D(1.4f)){var m=(a+b)*.5f;a=m-way*D(.7f);b=m+way*D(.7f);}
            if(!open){Line(a,b,w,Toner,-.00098f);Line(Vector2.Lerp(a,b,.36f),Vector2.Lerp(a,b,.64f),w*.42f,Enemy,-.00104f);return;}
            bool was=rimmed;rimmed=false;Line(a,b,w*1.15f,Paper,-.00094f);rimmed=was;Box(a,new Vector2(w,w),Toner,-.00098f);Box(b,new Vector2(w,w),Toner,-.00098f);
        }
        void Health(Vector2 at,bool rounds)
        {
            Disc(at,D(.92f),Toner,InkZ+.00002f);Disc(at,D(.75f),Paper);
            if(rounds){for(int i=-1;i<=1;i++)Box(at+new Vector2(i*D(.36f),0),new Vector2(D(.2f),D(.8f)),Toner);return;}
            Box(at,new Vector2(D(1.0f),D(.28f)),Toner);Box(at,new Vector2(D(.28f),D(1.0f)),Toner);
        }
        void PickMark(Vector2 at){float s=D(1.0f);Triangle(at+new Vector2(0,-s),at+new Vector2(-s*.9f,s*.7f),at+new Vector2(s*.9f,s*.7f),Toner);Triangle(at+new Vector2(0,-s*.7f),at+new Vector2(-s*.62f,s*.5f),at+new Vector2(s*.62f,s*.5f),Gold,InkZ-.0002f);}

        // The way on foot, a dot every meter and a half, up to where the sheet ends.
        void Dots(PitRun run,Vector3 from,Vector3 goal)
        {
            var p=from;float left,since=0;for(int i=0;i<90;i++)
            {
                var way=run.Floor.Nav.Way(p,goal,false,out left);if(left<1f||way.sqrMagnitude<.01f)break;p+=way*.6f;float y;if(run.Floor.Nav.Floor(p,out y))p.y=y;if(!OnPlan(p))break;
                since+=.6f;if(since<1.5f)continue;since=0;var at=SheetOf(p);bool was=rimmed;rimmed=false;Disc(at,D(.34f),Toner,-.00096f,10);Disc(at,D(.24f),Gold,-.00099f,10);rimmed=was;
            }
        }

        void PitIcons()
        {
            if(legendIcons.Count!=PitLegend.Length)return;float r=D(.55f);var a=legendIcons[0];var up=Vector2.up;var side=Vector2.right;
            Triangle(a+up*r*1.1f,a-up*r*.8f+side*r*.75f,a-up*r*.8f-side*r*.75f,Pink,TopZ);
            Disc(legendIcons[1],r+D(.12f),Toner,TopZ);Disc(legendIcons[1],r,Crew,TopZ-.0002f);
            Cross(legendIcons[2],r*1.9f,D(.5f),Toner,TopZ);Cross(legendIcons[2],r*1.7f,D(.28f),Enemy,TopZ-.0002f);
            Box(legendIcons[3],new Vector2(r*1.8f,r*.5f),Toner,TopZ);Box(legendIcons[3],new Vector2(r*.5f,r*1.8f),Toner,TopZ);
            var b=legendIcons[4];Quad(b+new Vector2(0,-r),b+new Vector2(-r,0),b+new Vector2(0,r),b+new Vector2(r,0),Toner,TopZ);
            Box(legendIcons[5],new Vector2(r*2f,r*.75f),Toner,TopZ);Box(legendIcons[5],new Vector2(r*.7f,r*.3f),Enemy,TopZ-.0002f);
            ScaleBar();
        }
        string PitLine(){var floor=planStage.Run.Floor;string line=floor.Rooms[plan.Room].Name.ToUpperInvariant();return planStage.GoalNow.Length>0?line+" · "+planStage.GoalNow:line;}
    }
}
#endif
