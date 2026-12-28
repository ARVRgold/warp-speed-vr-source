#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.Input
{
    // 0.3.1: in a race (and a lap run) the sheet shows the course. The backdrop is a print of the scenery seen at a slant, like a
    // park map (tools/map-prints, V020MapPrints row "track:<id>" with yaw and pitch); the course itself is a band drawn once per
    // track from its line (SkyjackMapRibbon), so it can never disagree with the race. Ten times a second only the marks move:
    //   you = the big pink arrow; rivals = a dot in their color on the band, their face beside it; other people = their initial;
    //   the leader = a crown; gold rings still to collect; hazards = warning signs on the band; the stretch ahead is lit.
    // Under the sheet one tape: place, lap, and the gap to the one ahead.
    public sealed partial class R24TacticalMap
    {
        /// <summary>A waiting room can name the course it is waiting for: the sheet then shows that track, without marks. Null in a race.</summary>
        public static Func<string> LoungeCourse;
        /// <summary>The course on the sheet, or null for a combat map.</summary>
        public string RaceCourse {get;private set;}
        public string RacePlate {get;private set;}
        public int RaceFaces {get;private set;}
        /// <summary>Milliseconds the last redraw took on this machine (evidence).</summary>
        public float DrawMilliseconds {get;private set;}
        SkyjackMapRibbon ribbon;Material ribbonMaterial,faceMaterial;Mesh faces;MeshRenderer faceRenderer;
        Vector3 viewRight,viewUp,viewAhead;
        TextMeshPro placeText,lapText,gapText;Color raceInk=Color.white;
        readonly List<SkyjackRun.MapRacer> racers=new List<SkyjackRun.MapRacer>(16);
        readonly Dictionary<string,Vector2> facesAt=new Dictionary<string,Vector2>(StringComparer.Ordinal);
        readonly List<Vector2> spots=new List<Vector2>(16);
        readonly List<Vector3> faceVertices=new List<Vector3>(64);readonly List<Vector2> faceUvs=new List<Vector2>(64);readonly List<Color> faceColors=new List<Color>(64);readonly List<int> faceIndices=new List<int>(96);

        string WantedCourse()
        {
            if(root.Heist!=null)return root.Heist.MapCourse;
            return LoungeCourse==null||root.RaceLoading?null:LoungeCourse();
        }

        void BindRace(string course)
        {
            ReleaseOverview();ReleaseRace();ReleasePit();RaceCourse=course;boundMap="track:"+course;boundHash=null;presenceScene=null;
            var data=SkyjackCourses.Find(course);
            if(root.Heist==null&&data!=null){SkyjackTrack.Load(data);if(data.Reversed)SkyjackTrack.Reverse();}
            V020MapPrints.Row row;float yaw=120,pitch=50;bool known=V020MapPrints.TryRead(boundMap,out row)&&row.pitch>0;if(known){yaw=row.yaw;pitch=row.pitch;}
            var look=Quaternion.Euler(pitch,yaw,0);viewRight=look*Vector3.right;viewUp=look*Vector3.up;viewAhead=look*Vector3.forward;
            if(known)printRect=row.Rect;
            else
            {
                float x0=float.MaxValue,x1=float.MinValue,y0=float.MaxValue,y1=float.MinValue;
                for(float s=0;s<SkyjackTrack.Length;s+=8){var p=SkyjackTrack.At(s);float x=Vector3.Dot(p,viewRight),y=Vector3.Dot(p,viewUp);x0=Mathf.Min(x0,x);x1=Mathf.Max(x1,x);y0=Mathf.Min(y0,y);y1=Mathf.Max(y1,y);}
                float w=Mathf.Max((x1-x0)/.88f,(y1-y0)/.8f*1.5f),h=w/1.5f;printRect=new Rect((x0+x1-w)*.5f,(y0+y1-h)*.5f,w,h);
            }
            printTexture=known?V020MapPrints.Load(boundMap):null;BakedPrint=printTexture!=null;ContentShare=1;
            float aspect=printRect.width/Mathf.Max(.001f,printRect.height);sheetSize=aspect>=1?new Vector2(LongSide,LongSide/aspect):new Vector2(LongSide*aspect,LongSide);
            var hazards=new List<float>();if(root.Heist!=null)hazards.AddRange(root.Heist.MapHazards());else if(data!=null&&data.Data!=null&&data.Data.hazards!=null)foreach(var h in data.Data.hazards)hazards.Add(h.s);
            ribbon=SkyjackMapRibbon.Build(Project,course,hazards,sheetSize);
            Color low;SkyjackMap.Inks(course,out low,out raceInk);
            BuildSheet();
            if(ribbonMaterial==null){ribbonMaterial=Queued(ZineMaterials.World,QueueRibbon,"Map sheet track");ribbonMaterial.SetFloat("_ZWrite",0);}
            Plain(TornMesh.Attach(printLayer,"Track "+course,ribbon.Mesh,ribbonMaterial,-.0005f));
            Title(data==null?course:data.Title);
            SortAbove(board);nextDraw=0;
        }
        void ReleaseRace()
        {
            RaceCourse=null;RacePlate=null;facesAt.Clear();placeText=lapText=gapText=null;
            if(ribbon!=null&&ribbon.Mesh!=null)Destroy(ribbon.Mesh);ribbon=null;if(faces!=null)faces.Clear();
        }

        /// <summary>Course space to the sheet: x, y in sheet meters, z the distance from the viewer in course meters.</summary>
        Vector3 Project(Vector3 p){return new Vector3((Vector3.Dot(p,viewRight)-printRect.center.x)/printRect.width*sheetSize.x,(Vector3.Dot(p,viewUp)-printRect.center.y)/printRect.height*sheetSize.y,Vector3.Dot(p,viewAhead));}
        Vector2 OnSheet(Vector3 p)
        {
            var q=Project(p);float mx=sheetSize.x*.5f-D(.8f),my=sheetSize.y*.5f-D(.8f);return new Vector2(Mathf.Clamp(q.x,-mx,mx),Mathf.Clamp(q.y,-my,my));
        }

        // The track's name on a strip of black tape, in the corner the course leaves free.
        Material tapeMaterial;
        void Title(string title)
        {
            if(tapeMaterial==null)tapeMaterial=Queued(ZineMaterials.World,QueueTape,"Map sheet name tape");
            float cap=title.Length>14?1.9f:2.4f;var t=MakeText(printLayer,title,ZineFont.Anton,cap,raceInk,D(30f),TextAlignmentOptions.Center);
            float w=t.preferredWidth+D(1.6f),h=D(cap+1.5f);t.rectTransform.sizeDelta=new Vector2(w,t.rectTransform.sizeDelta.y);
            Vector2 best=Vector2.zero;float least=float.MaxValue;var half=new Vector2(w,h)*.5f;
            // A free corner; where the course fills all four, the free place nearest to one.
            var reach=new Vector2(sheetSize.x*.5f-half.x-D(1.1f),sheetSize.y*.5f-half.y-D(1.0f));const int Across=16,Down=12;
            for(int k=0;k<(Across+1)*(Down+1);k++)
            {
                var c=new Vector2(Mathf.Lerp(-reach.x,reach.x,k%(Across+1)/(float)Across),Mathf.Lerp(reach.y,-reach.y,k/(Across+1)/(float)Down));int hits=0;
                foreach(var p in ribbon.At)if(Mathf.Abs(p.x-c.x)<half.x+D(1.2f)&&Mathf.Abs(p.y-c.y)<half.y+D(1.2f))hits++;
                float cost=hits*10+(reach.x-Mathf.Abs(c.x)+reach.y-Mathf.Abs(c.y))/D(1f);if(cost<least-.01f){least=cost;best=c;}
            }
            float tilt=best.x<0?1.6f:-1.6f;
            var tape=TornMesh.Attach(printLayer,"Name tape",TornMesh.Get(new Vector2(w,h),23,ZineEdge.Tape,ZineTheme.Toner),tapeMaterial,0);
            tape.transform.localPosition=new Vector3(best.x,best.y,-.0008f);tape.transform.localRotation=Quaternion.Euler(0,0,tilt);
            t.transform.localPosition=new Vector3(best.x,best.y,-.0012f);t.transform.localRotation=Quaternion.Euler(0,0,tilt);titleAt=best;titleHalf=half;
        }
        Vector2 titleAt,titleHalf;

        void BuildRacePlate()
        {
            float h=D(4.4f),w=sheetSize.x*.96f,left=-w*.5f;statusY=-sheetSize.y*.5f-D(.7f)-h*.5f;legendIcons.Clear();statusText=null;ScaleCaption=null;
            var tape=TornMesh.Attach(stripLayer,"Race tape",TornMesh.Get(new Vector2(w,h),9,ZineEdge.Tape,ZineTheme.Toner),paperMaterial,0);tape.transform.localPosition=new Vector3(0,statusY,0);Plain(tape);
            placeText=MakeText(stripLayer,"",ZineFont.Anton,2.7f,raceInk,D(9f),TextAlignmentOptions.Left);placeText.transform.localPosition=new Vector3(left+D(1.3f)+D(4.5f),statusY,-.0012f);
            lapText=MakeText(stripLayer,"",ZineFont.BarlowBold,1.9f,ZineTheme.Paper,D(9.5f),TextAlignmentOptions.Left);lapText.transform.localPosition=new Vector3(left+D(9.8f)+D(4.75f),statusY,-.0012f);
            gapText=MakeText(stripLayer,"",ZineFont.BarlowBold,1.9f,ZineTheme.PaperShown,D(19f),TextAlignmentOptions.Right);gapText.transform.localPosition=new Vector3(-left-D(1.3f)-D(9.5f),statusY,-.0012f);
            stripsBottom=statusY-h*.5f;
        }

        // ---- ten times a second ----
        void DrawRace()
        {
            var run=root.Heist;RaceFaces=0;faceVertices.Clear();faceUvs.Clear();faceColors.Clear();faceIndices.Clear();racers.Clear();
            if(run==null){ribbon.Light(-1);Plate("NEXT","","",ZineTheme.Paper);DrawVoiceRow();ShowFaces();return;}
            ReadRoster();run.MapRacers(racers);
            bool going=run.Progress>-20;ribbon.Light(going?Mathf.Max(0,run.Progress)/SkyjackTrack.Length:-1);
            for(int i=0;i<run.GoldCount;i++)GoldRing(OnSheet(run.MapGold(i)),run.MapGoldTaken(i));

            // You: where your head is, pointing where you move (or look, when you hang still).
            var me=run.MapPoint(root.Rig.Head.transform.position);var at=OnSheet(me);PlayerUv=new Vector2(at.x/sheetSize.x+.5f,.5f-at.y/sheetSize.y);
            var way=root.Rig.MotionVelocity;if(way.sqrMagnitude<36)way=root.Rig.Head.transform.forward;var h=new Vector2(Vector3.Dot(way,viewRight),Vector3.Dot(way,viewUp));
            if(h.sqrMagnitude<way.sqrMagnitude*.01f){var f=SkyjackTrack.Forward(run.Progress);h=new Vector2(Vector3.Dot(f,viewRight),Vector3.Dot(f,viewUp));}
            h.Normalize();PlayerHeading=new Vector2(h.x,-h.y);

            // Rivals from last to first, so the leader lies on top. Their faces stand beside the band and push each other apart.
            racers.Sort((a,b)=>b.Place.CompareTo(a.Place));spots.Clear();float size=D(3.1f),keep=D(2.7f);
            foreach(var r in racers)
            {
                var p=OnSheet(r.At);int n=ribbon.Index(r.Progress);if(r.Ghost)n=Nearest(p);int crowd=0;foreach(var o in racers)if((OnSheet(o.At)-p).sqrMagnitude<D(4f)*D(4f))crowd++;
                // In a crowd every second one goes to the other side of the band.
                float half=ribbon.Free[n]*(crowd>3&&(r.Face>=0?r.Face:r.Name.Length)%2==1?-1:1);var want=p+ribbon.Side[n]*half*D(2.9f);
                Vector2 was;spots.Add(facesAt.TryGetValue(r.Name,out was)&&(was-want).sqrMagnitude<keep*keep*6?Vector2.Lerp(was,want,.35f):want);
            }
            for(int pass=0;pass<8;pass++)
                for(int i=0;i<spots.Count;i++)
                {
                    var p=spots[i];
                    for(int j=0;j<spots.Count;j++){if(j==i)continue;var d=p-spots[j];float l=d.magnitude,room=racers[i].Place==1||racers[j].Place==1?keep*1.22f:keep;if(l<room)p+=(l<1e-5f?new Vector2(.7f,.7f):d/l)*(room-l)*.5f;
                        // The leader's crown needs its own room.
                        if(racers[j].Place==1&&!racers[j].Ghost){d=p-spots[j]-new Vector2(0,D(2.2f));l=d.magnitude;if(l<keep*.85f&&l>1e-5f)p+=d/l*(keep*.85f-l);}}
                    var y=p-at;float m=y.magnitude,clear=D(3.0f);if(m<clear)p+=(m<1e-5f?Vector2.up:y/m)*(clear-m);
                    var t=p-titleAt;if(Mathf.Abs(t.x)<titleHalf.x+size*.45f&&Mathf.Abs(t.y)<titleHalf.y+size*.45f)p.y=titleAt.y+(Mathf.Abs(titleAt.y)>sheetSize.y*.25f?-Mathf.Sign(titleAt.y):t.y<0?-1:1)*(titleHalf.y+size*.46f);
                    float mx=sheetSize.x*.5f-D(1.7f),my=sheetSize.y*.5f-D(1.7f);spots[i]=new Vector2(Mathf.Clamp(p.x,-mx,mx),Mathf.Clamp(p.y,-my,my));
                }
            for(int i=0;i<racers.Count;i++){var r=racers[i];facesAt[r.Name]=spots[i];Rival(r,OnSheet(r.At),spots[i],size,r.Place==1&&!r.Ghost,-.0011f-i*.00003f);}
            Arrow(at,h);if(run.Place==1&&going&&racers.Count>0&&!run.MapTrial)Crown(at+new Vector2(0,D(2.3f)),D(1.9f),-.0024f);
            ShowFaces();RaceWords(run);DrawVoiceRow();
        }
        int Nearest(Vector2 p){int best=0;float d=float.MaxValue;for(int i=0;i<ribbon.Count;i+=3){float q=(ribbon.At[i]-p).sqrMagnitude;if(q<d){d=q;best=i;}}return best;}

        void GoldRing(Vector2 p,bool taken)
        {
            if(taken){Disc(p,D(.42f),Toner,-.0007f,14);Disc(p,D(.24f),ZineTheme.Faded,-.00075f,12);return;}
            Disc(p,D(1.02f),Paper,-.0007f,22);Disc(p,D(.88f),Toner,-.00075f,22);Disc(p,D(.72f),Gold,-.0008f,22);Disc(p,D(.40f),Toner,-.00085f,18);Disc(p,D(.27f),Paper,-.0009f,16);
        }
        void Rival(SkyjackRun.MapRacer r,Vector2 p,Vector2 face,float size,bool leads,float z)
        {
            var ink=r.Ink;ink.a=1;Line(p,face,D(.42f),Toner,-.00095f);Line(p,face,D(.18f),ink,-.001f);Disc(p,D(.66f),Toner,z,16);Disc(p,D(.46f),r.Ghost?Color.Lerp(ink,Paper,.4f):ink,z-.00001f,16);
            if(r.Face>=0)Face(face,size,r.Face,-.0016f);
            else
            {
                // A person: their color and their initial.
                float q=D(1.12f);Disc(face,q+D(.30f),Paper,-.0014f,22);Disc(face,q+D(.16f),Toner,-.00142f,22);Disc(face,q,r.Ghost?Color.Lerp(ink,Paper,.45f):Color.Lerp(ink,Color.white,.15f),-.00144f,22);
                string word=r.Ghost&&r.Name=="BEST"?"ME":string.IsNullOrEmpty(r.Name)?"?":r.Name.Substring(0,1).ToUpperInvariant();Label(word,face,ZineFont.Anton,word.Length>1?1.1f:1.35f,Toner,D(3f),TextAlignmentOptions.Center);
            }
            RaceFaces++;if(leads)Crown(face+new Vector2(0,size*.44f),D(1.6f),-.0022f);
        }
        void Face(Vector2 c,float size,int cell,float z)
        {
            float h=size*.5f;int n=faceVertices.Count;float u=(cell%4)*.25f,v=cell<4?.5f:0;
            faceVertices.Add(new Vector3(c.x-h,c.y-h,z));faceVertices.Add(new Vector3(c.x-h,c.y+h,z));faceVertices.Add(new Vector3(c.x+h,c.y+h,z));faceVertices.Add(new Vector3(c.x+h,c.y-h,z));
            faceUvs.Add(new Vector2(u,v));faceUvs.Add(new Vector2(u,v+.5f));faceUvs.Add(new Vector2(u+.25f,v+.5f));faceUvs.Add(new Vector2(u+.25f,v));for(int i=0;i<4;i++)faceColors.Add(new Color(.96f,.96f,.96f,1));
            faceIndices.Add(n);faceIndices.Add(n+1);faceIndices.Add(n+2);faceIndices.Add(n);faceIndices.Add(n+2);faceIndices.Add(n+3);
        }
        void ShowFaces()
        {
            if(faces==null)
            {
                faces=new Mesh{name="Map sheet faces"};faces.MarkDynamic();faceMaterial=Queued(ZineMaterials.World,QueueFace,"Map sheet faces");faceMaterial.mainTexture=Resources.Load<Texture2D>("V020MapPrints/race-faces");
                faceMaterial.SetFloat("_ZWrite",0);faceMaterial.SetFloat("_SrcBlend",(float)UnityEngine.Rendering.BlendMode.SrcAlpha);faceMaterial.SetFloat("_DstBlend",(float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
                faceRenderer=TornMesh.Attach(sheet,"Rival faces",faces,faceMaterial,0,SheetSortingOrder);Plain(faceRenderer);
            }
            faces.Clear();if(faceVertices.Count>0){faces.SetVertices(faceVertices);faces.SetUVs(0,faceUvs);faces.SetColors(faceColors);faces.SetTriangles(faceIndices,0);faces.RecalculateBounds();}
            bool on=faceVertices.Count>0;if(faceRenderer.enabled!=on)faceRenderer.enabled=on;
        }
        // The big arrow: pink on black on paper, with a cut tail so its direction reads at a glance.
        void Arrow(Vector2 at,Vector2 h)
        {
            for(int pass=0;pass<3;pass++)
            {
                float o=pass==0?D(.52f):pass==1?D(.30f):0,z=-.0019f-pass*.0001f;var side=new Vector2(-h.y,h.x);float len=D(3.0f),wid=D(2.5f);
                var tip=at+h*(len*.58f+o*1.7f);var l=at-h*(len*.42f+o*.8f)+side*(wid*.5f+o*1.15f);var r=at-h*(len*.42f+o*.8f)-side*(wid*.5f+o*1.15f);var cut=at-h*(len*.20f+o*.7f);
                var ink=pass==0?Paper:pass==1?Toner:Pink;Triangle(tip,cut,l,ink,z);Triangle(tip,r,cut,ink,z);
            }
        }
        void Crown(Vector2 c,float w,float z)
        {
            for(int pass=0;pass<2;pass++)
            {
                float o=pass==0?D(.20f):0,h=w*.5f+o,y=w*.62f+o*1.6f;var a=c+new Vector2(-h,-o);var b=c+new Vector2(h,-o);var ink=pass==0?Toner:Gold;float q=z-pass*.0001f;
                Quad(a,a+new Vector2(0,y*.45f),b+new Vector2(0,y*.45f),b,ink,q);Triangle(a,a+new Vector2(-w*.06f,y),c+new Vector2(-w*.05f,y*.40f),ink,q);Triangle(c+new Vector2(w*.05f,y*.40f),b+new Vector2(w*.06f,y),b,ink,q);
                Triangle(c+new Vector2(-w*.26f-o*.6f,y*.35f),c+new Vector2(0,y*1.12f),c+new Vector2(w*.26f+o*.6f,y*.35f),ink,q);
            }
        }

        void RaceWords(SkyjackRun run)
        {
            if(run.MapTrial)
            {
                Plate(Clock(run.Seconds),"LAP RUN",run.BestTrial>0?"BEST "+Clock(run.BestTrial):"NO TIME YET",ZineTheme.Paper);return;
            }
            string lap="LAP "+run.Lap+"/"+run.MapLaps,gap="";var tint=ZineTheme.Paper;
            if(run.Complete)lap="FINISHED";
            else
            {
                int want=run.Place>1?run.Place-1:2;
                foreach(var r in racers)
                {
                    if(r.Place!=want||r.Ghost)continue;float d=Mathf.Abs(r.Progress-run.Progress);if(d>=60)d=Mathf.Round(d*.2f)*5;
                    gap=r.Name+(r.Finish>=0?" IS HOME":run.Place>1?" +"+Mathf.RoundToInt(d)+" M":" "+Mathf.RoundToInt(d)+" M BACK");tint=Color.Lerp(r.Ink,Color.white,.30f);tint.a=1;break;
                }
            }
            Plate(run.Place+(run.Place==1?"ST":run.Place==2?"ND":run.Place==3?"RD":"TH"),lap,gap,tint);
        }
        void Plate(string place,string lap,string gap,Color tint)
        {
            RacePlate=StatusCaption=place+" / "+lap+" / "+gap;if(placeText==null)return;ZineText.Set(placeText,place);ZineText.Set(lapText,lap);ZineText.Set(gapText,gap);if(gapText.color!=tint)gapText.color=tint;
        }
        static string Clock(float t){t=Mathf.Max(0,t);int m=(int)(t/60);return m+":"+(t-m*60).ToString("00.0",System.Globalization.CultureInfo.InvariantCulture);}
    }
}
#endif
