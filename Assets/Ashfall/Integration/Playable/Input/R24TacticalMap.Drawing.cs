#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Modules.HealthStates;
using Ashfall.Integration.Playable.MatchZone;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.Input
{
    // 0.2.0 map sheet drawing (DESIGN §9). One ink mesh and a small pool of TextMeshPro labels, redrawn at 10 Hz.
    // Sheet-local metres: x right (east), y up (north), the sheet centred on the origin; -z faces the viewer.
    // Icons (all at least 1.6 degrees at 0.40 m, labels 1.1 degrees, never below 1.0):
    //   you = pink arrow on a toner outline; crew = cyan discs with names; enemies seen = red crosses; down or dead crew =
    //   cyan disc with a toner cross; more than 6 m above or below you = a toner up/down tag with metres; boost and jump pads =
    //   toner diamonds; health stations = toner plus on paper; the zone = toner/gold hazard dashes with toner dots outside it;
    //   a team pin = pink pin with its owner's name.
    // 0.3.1: the prints are in color, so every black part of a mark also carries a paper rim (rimmed): black, then paper, reads on
    // any ink. The rims lie deeper than the marks themselves, so one mark's rim never covers its neighbor.
    public sealed partial class R24TacticalMap
    {
        public const float AltitudeTagMetres=6f;
        static readonly Color Toner=ZineTheme.Toner,Paper=ZineTheme.PaperShown,Pink=ZineTheme.Pink,Crew=ZineTheme.Crew,Enemy=ZineTheme.Enemy,Gold=ZineTheme.Gold;
        static float D(float degrees){return ZineTheme.Deg(degrees,ZineTheme.HandDistance);}
        const float InkZ=-.0010f,TopZ=-.0014f,RimZ=-.0009f;
        bool rimmed;
        bool Rims(Color c){return rimmed&&c==Toner;}

        // ---- mesh primitives (sheet-local metres) ----
        void Quad(Vector2 a,Vector2 b,Vector2 c,Vector2 d,Color color,float z=InkZ)
        {
            int n=vertices.Count;vertices.Add(new Vector3(a.x,a.y,z));vertices.Add(new Vector3(b.x,b.y,z));vertices.Add(new Vector3(c.x,c.y,z));vertices.Add(new Vector3(d.x,d.y,z));
            for(int i=0;i<4;i++)colors.Add(color);indices.Add(n);indices.Add(n+1);indices.Add(n+2);indices.Add(n);indices.Add(n+2);indices.Add(n+3);
        }
        void Box(Vector2 center,Vector2 size,Color color,float z=InkZ)
        {var h=size*.5f;Quad(center+new Vector2(-h.x,-h.y),center+new Vector2(-h.x,h.y),center+new Vector2(h.x,h.y),center+new Vector2(h.x,-h.y),color,z);}
        void Line(Vector2 a,Vector2 b,float width,Color color,float z=InkZ)
        {
            if(Rims(color)){rimmed=false;var e=(b-a).normalized*D(.2f);Line(a-e,b+e,width+D(.4f),Paper,RimZ);rimmed=true;}
            var d=b-a;if(d.sqrMagnitude<1e-10f)return;var s=new Vector2(-d.y,d.x).normalized*width*.5f;Quad(a-s,a+s,b+s,b-s,color,z);
        }
        void Disc(Vector2 p,float radius,Color color,float z=InkZ,int segments=18)
        {
            if(Rims(color)){rimmed=false;Disc(p,radius+D(.2f),Paper,RimZ,segments);rimmed=true;}
            int n=vertices.Count;vertices.Add(new Vector3(p.x,p.y,z));colors.Add(color);
            for(int i=0;i<=segments;i++){float a=i*Mathf.PI*2/segments;vertices.Add(new Vector3(p.x+Mathf.Cos(a)*radius,p.y+Mathf.Sin(a)*radius,z));colors.Add(color);if(i>0){indices.Add(n);indices.Add(n+i+1);indices.Add(n+i);}}
        }
        void Triangle(Vector2 a,Vector2 b,Vector2 c,Color color,float z=InkZ)
        {
            if(Rims(color))
            {
                float around=(a-b).magnitude+(b-c).magnitude+(c-a).magnitude,inside=Mathf.Abs((b.x-a.x)*(c.y-a.y)-(c.x-a.x)*(b.y-a.y))/Mathf.Max(1e-6f,around);
                float k=1+D(.2f)/Mathf.Max(1e-5f,inside);var m=(a*(b-c).magnitude+b*(c-a).magnitude+c*(a-b).magnitude)/Mathf.Max(1e-6f,around);
                rimmed=false;Triangle(m+(a-m)*k,m+(b-m)*k,m+(c-m)*k,Paper,RimZ);rimmed=true;
            }
            int n=vertices.Count;vertices.Add(new Vector3(a.x,a.y,z));vertices.Add(new Vector3(b.x,b.y,z));vertices.Add(new Vector3(c.x,c.y,z));for(int i=0;i<3;i++)colors.Add(color);indices.Add(n);indices.Add(n+1);indices.Add(n+2);
        }
        void Cross(Vector2 p,float size,float stroke,Color color,float z=InkZ)
        {var a=new Vector2(size,size)*.5f;var b=new Vector2(size,-size)*.5f;Line(p-a,p+a,stroke,color,z);Line(p-b,p+b,stroke,color,z);}

        // ---- labels ----
        TextMeshPro Label(string value,Vector2 at,ZineFont font,float cap,Color colour,float width,TextAlignmentOptions align=TextAlignmentOptions.Left)
        {
            TextMeshPro t;
            if(textCount==texts.Count){t=MakeText(sheet,value,font,cap,colour,width,align);texts.Add(t);}
            else{t=texts[textCount];if(t.font!=ZineFonts.Get(font)){t.font=ZineFonts.Get(font);t.fontSharedMaterial=textMaterials.ContainsKey(font)?textMaterials[font]:t.fontSharedMaterial;}
                ZineText.SetCap(t,cap,ZineTheme.HandDistance);if(t.color!=colour)t.color=colour;t.alignment=align;t.rectTransform.sizeDelta=new Vector2(width,t.rectTransform.sizeDelta.y);ZineText.Set(t,value);}
            textCount++;if(!t.gameObject.activeSelf)t.gameObject.SetActive(true);
            float shift=align==TextAlignmentOptions.Left?width*.5f:align==TextAlignmentOptions.Right?-width*.5f:0f;
            t.transform.localPosition=new Vector3(at.x+shift,at.y,TopZ-.0004f);
            // Black words on a colored print stand on a slip of paper.
            if(rimmed&&colour==Toner)
            {
                float w=Mathf.Min(width,t.preferredWidth)+D(.5f),x=align==TextAlignmentOptions.Left?at.x-D(.25f)+w*.5f:align==TextAlignmentOptions.Right?at.x+D(.25f)-w*.5f:at.x;Box(new Vector2(x,at.y),new Vector2(w,D(cap+.45f)),Paper,RimZ);
            }
            return t;
        }
        public int LabelCount{get{return textCount;}}
        public string LabelText(int i){return i>=0&&i<textCount?texts[i].text:null;}

        // ---- projection ----
        /// <summary>Map-local metres (Unity X/Z) to sheet uv: u from the left, v from the top (north).</summary>
        Vector2 Uv(Vector3 world)
        {
            if(plan!=null)return new Vector2((world.x-printRect.xMin)/printRect.width,(printRect.yMax-world.z)/printRect.height);
            var local=root.Map.transform.InverseTransformPoint(world);
            return new Vector2((local.x-printRect.xMin)/printRect.width,(printRect.yMax-local.z)/printRect.height);
        }
        Vector2 Sheet(Vector2 uv){return new Vector2((Mathf.Clamp01(uv.x)-.5f)*sheetSize.x,(.5f-Mathf.Clamp01(uv.y))*sheetSize.y);}
        Vector2 SheetOf(Vector3 world){return Sheet(Uv(world));}
        /// <summary>World point on the sheet plane for a sheet uv (evidence and tests).</summary>
        public Vector3 SheetPoint(Vector2 uv){var p=Sheet(uv);return sheet.TransformPoint(new Vector3(p.x,p.y,0));}
        /// <summary>The map-local ground point (X, Z) under a sheet uv.</summary>
        Vector2 MapXZ(Vector2 uv){return new Vector2(printRect.xMin+uv.x*printRect.width,printRect.yMax-uv.y*printRect.height);}

        public void Refresh(){if(Opened)Draw();}
        void Draw()
        {
            long began=System.Diagnostics.Stopwatch.GetTimestamp();
            vertices.Clear();colors.Clear();indices.Clear();textCount=0;rimmed=false;
            if(plan!=null)DrawPit();else if(RaceCourse!=null)DrawRace();else DrawPlace();
            ink.Clear();ink.SetVertices(vertices);ink.SetColors(colors);Paint(ink);ink.RecalculateBounds();
            for(int i=textCount;i<texts.Count;i++)if(texts[i].gameObject.activeSelf)texts[i].gameObject.SetActive(false);
            DrawCard();
            Draws++;DrawMilliseconds=(System.Diagnostics.Stopwatch.GetTimestamp()-began)*1000f/System.Diagnostics.Stopwatch.Frequency;
        }
        // The layers of a mark lie hundredths of a millimeter apart, too little for the depth buffer of a sheet seen at an angle. So the
        // ink is painted like ink: every triangle in the order of its layer (deepest first, then as drawn), without writing depth.
        readonly int[] layerStart=new int[513];int[] painted=new int[8192];
        static int Layer(float z){return Mathf.Clamp(Mathf.RoundToInt(-z*1e5f),0,511);}
        void Paint(Mesh mesh)
        {
            int n=indices.Count;if(painted.Length<n)painted=new int[Mathf.NextPowerOfTwo(n)];Array.Clear(layerStart,0,layerStart.Length);
            for(int i=0;i<n;i+=3)layerStart[Layer(vertices[indices[i]].z)+1]+=3;
            for(int i=1;i<layerStart.Length;i++)layerStart[i]+=layerStart[i-1];
            for(int i=0;i<n;i+=3){int k=Layer(vertices[indices[i]].z),at=layerStart[k];layerStart[k]=at+3;painted[at]=indices[i];painted[at+1]=indices[i+1];painted[at+2]=indices[i+2];}
            mesh.SetTriangles(painted,0,n,0,false);
        }
        void DrawPlace()
        {
            if(faceRenderer!=null&&faceRenderer.enabled)faceRenderer.enabled=false;
            DrawNorth();rimmed=true;
            DrawPictograms();
            if(root.MatchActive&&root.MatchZoneOwner!=null&&root.MatchZoneOwner.State!=null)DrawZone(root.MatchZoneOwner.State.Current(root.MatchClock));
            DrawMarkers();
            DrawPin();
#if UNITY_EDITOR
            if(TestMarks!=null)foreach(var m in TestMarks)
            {
                if(m.Kind==TestMark.Zone){DrawZone(new R24ZoneSquare(m.At.x-mapOrigin.x-m.Size*.5f,-(m.At.z-mapOrigin.z)-m.Size*.5f,m.Size));continue;}
                var w=root.Map.transform.TransformPoint(m.At);if(m.Kind==TestMark.Pin)Pin(SheetOf(w));else if(m.Kind==TestMark.Me)You(w,LifeState.Alive);
                else Marker(m.Name,w,m.Kind!=TestMark.Foe,m.Kind==TestMark.Down?LifeState.Downed:LifeState.Alive,m.Kind==TestMark.High?w.y-14:w.y);
            }
#endif
            rimmed=false;
            DrawObjective();
            DrawStrips();
        }

#if UNITY_EDITOR
        /// <summary>Captures only: marks where no match runs (map-local meters), to check them on every print.</summary>
        public struct TestMark{public const int Crew=0,Foe=1,Down=2,High=3,Pin=4,Zone=5,Me=6;public int Kind;public string Name;public Vector3 At;public float Size;}
        public static List<TestMark> TestMarks;
#endif

        void DrawNorth()
        {
            // A toner arrow over the marker N, on a round paper sticker.
            Disc(northAt-new Vector2(0,D(.85f)),D(2.15f),Toner,-.0007f,26);Disc(northAt-new Vector2(0,D(.85f)),D(1.95f),Paper,-.0008f,26);
            var tip=northAt+new Vector2(0,D(1.1f));var baseL=northAt+new Vector2(-D(.55f),-D(.15f));var baseR=northAt+new Vector2(D(.55f),-D(.15f));
            Triangle(tip,baseR,baseL,Toner,TopZ);
        }

        void DrawPictograms()
        {
            var boosts=root.SpeedBoosts==null?null:root.SpeedBoosts.Pads;
            if(boosts!=null)
            {
                foreach(var p in boosts.PadPositions)Diamond(SheetOf(p),D(1.0f));
                foreach(var p in boosts.JumpPadPositions)Diamond(SheetOf(p),D(1.0f));
            }
            var gameplay=World.R27ForgeCatalog.Gameplay(boundMap);
            if(gameplay!=null)
                foreach(var s in gameplay.Stations)
                {
                    if(s==null||s.position==null||s.position.Length<3)continue;
                    var at=SheetOf(root.Map.transform.TransformPoint(new Vector3(s.position[0],s.position[1],s.position[2])));
                    Disc(at,D(.92f),Toner,InkZ+.00002f);Disc(at,D(.75f),Paper);Box(at,new Vector2(D(1.0f),D(.28f)),Toner);Box(at,new Vector2(D(.28f),D(1.0f)),Toner);
                }
        }
        void Diamond(Vector2 at,float size){float h=size*.5f,g=h+D(.28f);Quad(at+new Vector2(0,-g),at+new Vector2(-g,0),at+new Vector2(0,g),at+new Vector2(g,0),Paper,RimZ);Quad(at+new Vector2(0,-h),at+new Vector2(-h,0),at+new Vector2(0,h),at+new Vector2(h,0),Toner);}

        // The zone square as toner/gold hazard dashes; the outside is shaded with toner dots (shaded, never hidden).
        void DrawZone(R24ZoneSquare square)
        {
            if(square.Size<=0)return;
            float x0=(float)square.X+mapOrigin.x,x1=(float)square.MaxX+mapOrigin.x,z1=-(float)square.Z+mapOrigin.z,z0=-(float)square.MaxZ+mapOrigin.z;
            Vector2 P(float x,float z){return Sheet(new Vector2((x-printRect.xMin)/printRect.width,(printRect.yMax-z)/printRect.height));}
            var a=P(x0,z1);var b=P(x1,z1);var c=P(x1,z0);var d=P(x0,z0);
            float pitch=D(1.6f),dot=D(.22f);
            for(float y=-sheetSize.y*.5f+pitch*.5f;y<sheetSize.y*.5f;y+=pitch)
                for(float x=-sheetSize.x*.5f+pitch*.5f;x<sheetSize.x*.5f;x+=pitch)
                    if((x<a.x||x>b.x||y>a.y||y<d.y)&&(new Vector2(x,y+D(.85f))-northAt).sqrMagnitude>D(2.4f)*D(2.4f)){Box(new Vector2(x,y),new Vector2(dot*2.1f,dot*2.1f),Paper,RimZ+.0001f);Box(new Vector2(x,y),new Vector2(dot*1.4f,dot*1.4f),Toner,RimZ+.00005f);}
            Dashes(a,b);Dashes(b,c);Dashes(c,d);Dashes(d,a);
        }
        void Dashes(Vector2 a,Vector2 b)
        {
            float len=(b-a).magnitude,step=D(1.0f),w=D(.45f);if(len<1e-5f)return;var dir=(b-a)/len;int i=0;
            for(float s=0;s<len;s+=step,i++){var e=Mathf.Min(len,s+step);Line(a+dir*s,a+dir*e,w,i%2==0?Toner:Gold,-.00095f);} // under the marks: who stands on the line stays readable
            bool was=rimmed;rimmed=false;Line(a,b,w+D(.36f),Paper,RimZ);rimmed=was;
        }

        void DrawPin()
        {
            var mark=root.TeamMarks==null?null:root.TeamMarks.Current;if(mark==null)return;
            Pin(SheetOf(mark.Position));
        }
        void Pin(Vector2 at)
        {
            float r=D(.8f);var head=at+new Vector2(0,D(1.5f));
            Triangle(at,head+new Vector2(r*.7f,0),head+new Vector2(-r*.7f,0),Toner,TopZ);Disc(head,r+D(.18f),Toner,TopZ);Disc(head,r,Pink,TopZ-.0002f);
            Label(ownName,head+new Vector2(r+D(.5f),0),ZineFont.BarlowBold,1.1f,Toner,D(9f));
        }

        // ---- live destination (set through ObjectiveOverride; the campaign that drove it in play was cut in 0.3.0) ----
        // The campaign's destination silhouette: a warm yellow open diamond with a dark outline and a cut in its top, the same
        // shape as the world marker. Off the printed area it rides the sheet edge with a dark pointer toward the target. Its
        // label is the short action and the live metres. Read every draw (10 Hz), never cached; cleared when the call is false.
        public static readonly Color ObjectiveYellow=new Color(1f,.78f,.2f,1f),ObjectiveInk=new Color(.06f,.045f,.035f,1f);
        public bool ObjectiveShown {get;private set;}
        public bool ObjectiveOnEdge {get;private set;}
        /// <summary>Where the destination is drawn on the sheet: 0..1 from the left and from the top.</summary>
        public Vector2 ObjectiveUv {get;private set;}
        public string ObjectiveCaption {get;private set;}
        public delegate bool ObjectiveSource(out Vector3 world,out string action,out float metres);
        /// <summary>Editor smokes and captures only: stands in for the loop's objective while set (null in play).</summary>
        public static ObjectiveSource ObjectiveOverride;
        void DrawObjective()
        {
            ObjectiveShown=false;ObjectiveOnEdge=false;ObjectiveCaption=null;
            Vector3 world=Vector3.zero;string action=null;float metres=-1;
            bool live=ObjectiveOverride!=null&&ObjectiveOverride(out world,out action,out metres);
            if(live)DrawGoal(world,action,metres,"");
        }
        void DrawGoal(Vector3 world,string action,float metres,string storey)
        {
            var uv=Uv(world);
            // Keep the whole diamond inside the torn edge: inset by its own half size plus a little paper.
            float size=D(2.6f),insetU=(size*.5f+D(.9f))/sheetSize.x,insetV=(size*.5f+D(.9f))/sheetSize.y;
            var drawn=new Vector2(Mathf.Clamp(uv.x,insetU,1-insetU),Mathf.Clamp(uv.y,insetV,1-insetV));
            bool edge=(drawn-uv).sqrMagnitude>1e-8f;
            var at=Sheet(drawn);
            if(edge)
            {
                // Pointer: a dark wedge just outside the diamond, toward the true (off-sheet) position.
                var dir=(Sheet(uv)-at);if(dir.sqrMagnitude<1e-10f)dir=Vector2.up;dir.Normalize();var side=new Vector2(-dir.y,dir.x);
                var tip=at+dir*(size*.5f+D(1.2f));var b=at+dir*(size*.5f+D(.35f));
                Triangle(tip,b+side*D(.6f),b-side*D(.6f),ObjectiveInk,TopZ-.0003f);
            }
            ObjectiveDiamond(at,size);
            string m=metres>=0?Mathf.RoundToInt(metres)+" M"+storey:"";
            ObjectiveCaption=string.IsNullOrEmpty(action)?m:(m.Length>0?action+" · "+m:action);
            // Label on the side with more paper, on a dark tape so it reads over light and dark print.
            bool left=drawn.x>.62f;var labelAt=at+new Vector2(left?-(size*.5f+D(.6f)):(size*.5f+D(.6f)),0);
            float w=Mathf.Clamp(left?labelAt.x+sheetSize.x*.5f-D(.6f):sheetSize.x*.5f-labelAt.x-D(.6f),D(8f),D(24f));
            var t=Label(ObjectiveCaption,labelAt,ZineFont.BarlowBold,1.2f,ObjectiveYellow,w,left?TextAlignmentOptions.Right:TextAlignmentOptions.Left);
            float tw=Mathf.Min(w,t.preferredWidth)+D(.5f);var tapeC=labelAt+new Vector2(left?-tw*.5f+D(.25f):tw*.5f-D(.25f),0);
            Box(tapeC,new Vector2(tw,D(1.9f)),ObjectiveInk,TopZ-.0001f);
            ObjectiveShown=true;ObjectiveOnEdge=edge;ObjectiveUv=drawn;
        }
        // Open diamond, dark outline, gap at the top vertex (the campaign's cut). Two passes: dark (wider) then yellow.
        void ObjectiveDiamond(Vector2 c,float size)
        {
            float h=size*.5f,cut=h*1.41421356f*.2f;
            var top=c+new Vector2(0,h);var right=c+new Vector2(h,0);var bottom=c+new Vector2(0,-h);var left=c+new Vector2(-h,0);
            var topR=top+(right-top).normalized*cut;var topL=top+(left-top).normalized*cut;
            float stroke=size*.2f,outline=size*.09f;
            for(int pass=0;pass<2;pass++)
            {
                float w=pass==0?stroke+outline*2f:stroke;var col=pass==0?ObjectiveInk:ObjectiveYellow;float z=TopZ-.0004f-pass*.0002f;
                float ext=pass==0?outline:0f;
                Seg(topR,right,w,col,z,ext);Seg(right,bottom,w,col,z,ext);Seg(bottom,left,w,col,z,ext);Seg(left,topL,w,col,z,ext);
            }
        }
        // A stroke extended by ext at both ends so corners close and the outline wraps the cut ends.
        void Seg(Vector2 a,Vector2 b,float w,Color col,float z,float ext)
        {
            var d=(b-a);float l=d.magnitude;if(l<1e-6f)return;d/=l;
            Line(a-d*ext-d*w*.35f,b+d*ext+d*w*.35f,w,col,z);
        }
    }
}
#endif
