using System;using System.Collections.Generic;using System.IO;using System.IO.Compression;using System.Text;
namespace Ashfall.Integration.Playable.Stats
{
    // STATS image cards for Discord: a small CPU rasteriser (no GPU, no Unity), so the host can
    // render on a worker thread without touching a VR frame. Cards share the SPEED UI palette.
    public sealed class R26StatsFont
    {
        public sealed class Glyph{public float Advance;public int X,Y,W,H;public byte[] A;}
        public sealed class Face{public int Px,Ascent,Descent;public readonly Dictionary<int,Glyph> Glyphs=new Dictionary<int,Glyph>();
            public Glyph Get(char c){Glyph g;if(Glyphs.TryGetValue(c,out g))return g;return Glyphs.TryGetValue('?',out g)?g:null;}
            public float Measure(string s){float w=0;foreach(char c in s??""){var g=Get(c);if(g!=null)w+=g.Advance;}return w;}}
        public readonly List<Face> Faces=new List<Face>();
        public static R26StatsFont Load(byte[] data)
        {
            var f=new R26StatsFont();using(var r=new BinaryReader(new MemoryStream(data,false))){
                if(Encoding.ASCII.GetString(r.ReadBytes(4))!="R26F"||r.ReadUInt16()!=1)throw new InvalidDataException("stats-font");int sizes=r.ReadUInt16();
                for(int s=0;s<sizes;s++){var face=new Face{Px=r.ReadUInt16(),Ascent=r.ReadInt16(),Descent=r.ReadInt16()};int n=r.ReadUInt16();
                    for(int i=0;i<n;i++){int cp=(int)r.ReadUInt32();var g=new Glyph{Advance=r.ReadSingle(),X=r.ReadInt16(),Y=r.ReadInt16(),W=r.ReadUInt16(),H=r.ReadUInt16()};g.A=r.ReadBytes(g.W*g.H);face.Glyphs[cp]=g;}
                    f.Faces.Add(face);}}
            return f;
        }
        public Face Nearest(int px){Face best=null;foreach(var f in Faces)if(best==null||Math.Abs(f.Px-px)<Math.Abs(best.Px-px))best=f;return best;}
    }
    public sealed class R26StatsCanvas
    {
        public readonly int Width,Height;public readonly byte[] Rgb;
        public R26StatsCanvas(int w,int h){Width=w;Height=h;Rgb=new byte[w*h*3];}
        public struct Color{public byte R,G,B;public Color(byte r,byte g,byte b){R=r;G=g;B=b;}
            public static Color Hex(string hex){int v=Convert.ToInt32(hex,16);return new Color((byte)(v>>16),(byte)(v>>8),(byte)v);}}
        public void Blend(int x,int y,Color c,float a)
        {
            if(x<0||y<0||x>=Width||y>=Height||!(a>0))return;if(a>1)a=1;int i=(y*Width+x)*3;
            Rgb[i]=(byte)(Rgb[i]+(c.R-Rgb[i])*a+.5f);Rgb[i+1]=(byte)(Rgb[i+1]+(c.G-Rgb[i+1])*a+.5f);Rgb[i+2]=(byte)(Rgb[i+2]+(c.B-Rgb[i+2])*a+.5f);
        }
        public void Rect(float x,float y,float w,float h,Color c,float a)
        {
            int x0=(int)Math.Floor(x),y0=(int)Math.Floor(y),x1=(int)Math.Ceiling(x+w),y1=(int)Math.Ceiling(y+h);
            for(int py=Math.Max(0,y0);py<Math.Min(Height,y1);py++){float cy=Coverage(py,y,y+h);for(int px=Math.Max(0,x0);px<Math.Min(Width,x1);px++)Blend(px,py,c,a*cy*Coverage(px,x,x+w));}
        }
        static float Coverage(int p,float a,float b){return Math.Max(0,Math.Min(p+1,b)-Math.Max(p,a));}
        // Anti-aliased shapes from a signed distance (negative inside), one pixel of feather.
        public delegate float Distance(float x,float y);
        public void Shape(float minX,float minY,float maxX,float maxY,Distance d,Color c,float a)
        {
            for(int y=Math.Max(0,(int)minY-1);y<Math.Min(Height,(int)maxY+2);y++)for(int x=Math.Max(0,(int)minX-1);x<Math.Min(Width,(int)maxX+2);x++){
                float v=d(x+.5f,y+.5f);if(v<.5f)Blend(x,y,c,a*Math.Min(1,.5f-v));}
        }
        public void Disc(float cx,float cy,float r,Color c,float a){Shape(cx-r,cy-r,cx+r,cy+r,delegate(float x,float y){return (float)Math.Sqrt((x-cx)*(x-cx)+(y-cy)*(y-cy))-r;},c,a);}
        public void Ring(float cx,float cy,float r,float t,Color c,float a){Shape(cx-r-t,cy-r-t,cx+r+t,cy+r+t,delegate(float x,float y){return Math.Abs((float)Math.Sqrt((x-cx)*(x-cx)+(y-cy)*(y-cy))-r)-t*.5f;},c,a);}
        public static float Segment(float x,float y,float ax,float ay,float bx,float by)
        {float dx=bx-ax,dy=by-ay,l=dx*dx+dy*dy;float t=l>0?Math.Max(0,Math.Min(1,((x-ax)*dx+(y-ay)*dy)/l)):0;float px=ax+dx*t-x,py=ay+dy*t-y;return (float)Math.Sqrt(px*px+py*py);}
        public void Line(float ax,float ay,float bx,float by,float width,Color c,float a)
        {float r=width*.5f;Shape(Math.Min(ax,bx)-r,Math.Min(ay,by)-r,Math.Max(ax,bx)+r,Math.Max(ay,by)+r,delegate(float x,float y){return Segment(x,y,ax,ay,bx,by)-r;},c,a);}
        public void Polygon(float[] xy,Color c,float a)
        {
            float minX=float.MaxValue,minY=float.MaxValue,maxX=float.MinValue,maxY=float.MinValue;for(int i=0;i<xy.Length;i+=2){minX=Math.Min(minX,xy[i]);maxX=Math.Max(maxX,xy[i]);minY=Math.Min(minY,xy[i+1]);maxY=Math.Max(maxY,xy[i+1]);}
            Shape(minX,minY,maxX,maxY,delegate(float x,float y){bool inside=false;float d=float.MaxValue;int n=xy.Length/2;
                for(int i=0,j=n-1;i<n;j=i++){float xi=xy[i*2],yi=xy[i*2+1],xj=xy[j*2],yj=xy[j*2+1];if((yi>y)!=(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)inside=!inside;d=Math.Min(d,Segment(x,y,xi,yi,xj,yj));}
                return inside?-d:d;},c,a);
        }
        // Text at a baseline. scale<1 condenses horizontally (long names), like a tournament card.
        public float Text(R26StatsFont.Face f,string s,float x,float baseline,Color c,float a,float scale)
        {
            if(f==null||String.IsNullOrEmpty(s))return 0;float pen=x;float top=baseline-f.Ascent;
            foreach(char ch in s){var g=f.Get(ch);if(g==null)continue;
                if(g.W>0&&g.H>0){float gx=pen+g.X*scale;int dw=(int)Math.Ceiling(g.W*scale)+1;int oy=(int)Math.Round(top+g.Y);float fx=gx-(float)Math.Floor(gx);int ox=(int)Math.Floor(gx);
                    for(int yy=0;yy<g.H;yy++){int py=oy+yy;if(py<0||py>=Height)continue;int row=yy*g.W;
                        for(int xx=0;xx<dw;xx++){float sx=(xx-fx)/scale;int s0=(int)Math.Floor(sx);float t=sx-s0;
                            float v0=s0>=0&&s0<g.W?g.A[row+s0]:0,v1=s0+1>=0&&s0+1<g.W?g.A[row+s0+1]:0;float v=(v0+(v1-v0)*t)/255f;if(v>0)Blend(ox+xx,py,c,a*v);}}}
                pen+=g.Advance*scale;}
            return pen-x;
        }
        // ---------- PNG ----------
        public byte[] Png()
        {
            int stride=Width*3;var raw=new byte[(stride+1)*Height];var prev=new byte[stride];var cur=new byte[stride];var best=new byte[stride];var trial=new byte[stride];
            for(int y=0;y<Height;y++){
                Buffer.BlockCopy(Rgb,y*stride,cur,0,stride);int bestType=0;long bestScore=long.MaxValue;
                for(int type=0;type<5;type++){long score=0;
                    for(int i=0;i<stride;i++){int a=i>=3?cur[i-3]:0,b=y>0?prev[i]:0,c=i>=3&&y>0?prev[i-3]:0;int p;
                        switch(type){case 1:p=a;break;case 2:p=b;break;case 3:p=(a+b)>>1;break;case 4:p=Paeth(a,b,c);break;default:p=0;break;}
                        byte v=(byte)(cur[i]-p);trial[i]=v;score+=v<128?v:256-v;}
                    if(score<bestScore){bestScore=score;bestType=type;Buffer.BlockCopy(trial,0,best,0,stride);}}
                raw[y*(stride+1)]=(byte)bestType;Buffer.BlockCopy(best,0,raw,y*(stride+1)+1,stride);var swap=prev;prev=cur;cur=swap;
            }
            using(var png=new MemoryStream()){
                png.Write(new byte[]{137,80,78,71,13,10,26,10},0,8);
                var ihdr=new byte[13];Be(ihdr,0,(uint)Width);Be(ihdr,4,(uint)Height);ihdr[8]=8;ihdr[9]=2;Chunk(png,"IHDR",ihdr);
                Chunk(png,"IDAT",Zlib(raw));Chunk(png,"IEND",new byte[0]);return png.ToArray();
            }
        }
        static int Paeth(int a,int b,int c){int p=a+b-c,pa=Math.Abs(p-a),pb=Math.Abs(p-b),pc=Math.Abs(p-c);return pa<=pb&&pa<=pc?a:pb<=pc?b:c;}
        public static Func<byte[],byte[]> DeflateOverride;
        static byte[] Zlib(byte[] data)
        {
            byte[] body=null;
            if(DeflateOverride!=null)body=DeflateOverride(data);
            if(body==null){try{using(var m=new MemoryStream()){using(var d=new DeflateStream(m,CompressionLevel.Optimal,true))d.Write(data,0,data.Length);body=m.ToArray();}}
                catch(Exception){body=null;}} // DllNotFound/NotSupported on a platform without zlib: store instead
            if(body==null){using(var m=new MemoryStream()){int at=0;do{int n=Math.Min(65535,data.Length-at);m.WriteByte((byte)(at+n>=data.Length?1:0));m.WriteByte((byte)n);m.WriteByte((byte)(n>>8));m.WriteByte((byte)~n);m.WriteByte((byte)(~n>>8));m.Write(data,at,n);at+=n;}while(at<data.Length);body=m.ToArray();}}
            uint s1=1,s2=0;foreach(byte b in data){s1=(s1+b)%65521;s2=(s2+s1)%65521;}
            var result=new byte[body.Length+6];result[0]=0x78;result[1]=0x9C;Buffer.BlockCopy(body,0,result,2,body.Length);Be(result,result.Length-4,(s2<<16)|s1);return result;
        }
        static void Be(byte[] b,int at,uint v){b[at]=(byte)(v>>24);b[at+1]=(byte)(v>>16);b[at+2]=(byte)(v>>8);b[at+3]=(byte)v;}
        static uint[] crcTable;
        static void Chunk(Stream s,string type,byte[] data)
        {
            if(crcTable==null){var t=new uint[256];for(uint n=0;n<256;n++){uint c=n;for(int k=0;k<8;k++)c=(c&1)!=0?0xEDB88320u^(c>>1):c>>1;t[n]=c;}crcTable=t;}
            var head=new byte[8];Be(head,0,(uint)data.Length);var tb=Encoding.ASCII.GetBytes(type);Buffer.BlockCopy(tb,0,head,4,4);s.Write(head,0,8);s.Write(data,0,data.Length);
            uint crc=0xFFFFFFFFu;for(int i=4;i<8;i++)crc=crcTable[(crc^head[i])&255]^(crc>>8);foreach(byte b in data)crc=crcTable[(crc^b)&255]^(crc>>8);var tail=new byte[4];Be(tail,0,crc^0xFFFFFFFFu);s.Write(tail,0,4);
        }
    }
    public static class R26StatsCards
    {
        public const int Width=800;
        static readonly R26StatsCanvas.Color Text=R26StatsCanvas.Color.Hex(UI.R25Theme.Text),Dim=R26StatsCanvas.Color.Hex(UI.R25Theme.TextDim),Faint=R26StatsCanvas.Color.Hex(UI.R25Theme.TextDisabled),Ember=R26StatsCanvas.Color.Hex(UI.R25Theme.Ember),Hot=R26StatsCanvas.Color.Hex(UI.R25Theme.EmberHot),
            Violet=R26StatsCanvas.Color.Hex(UI.R25Theme.Team2),Black=R26StatsCanvas.Color.Hex("000000"),Top=R26StatsCanvas.Color.Hex(UI.R25Theme.PanelTop),Bottom=R26StatsCanvas.Color.Hex(UI.R25Theme.Void),Panel=R26StatsCanvas.Color.Hex(UI.R25Theme.Panel),White=R26StatsCanvas.Color.Hex("FFFFFF");
        const float RowPitch=40,GroupTop=262;
        public static byte[] Render(R26StatsFont font,R26StatsBoard board,string footer)
        {
            int rows=Math.Max(1,board.RowCount);int height=(int)(GroupTop+(board.Groups.Count>0&&board.Groups[0].Title!=null?44:0)+40+rows*RowPitch+86);
            var c=new R26StatsCanvas(Width,height);Background(c,board.Id??board.Title);Emblem(c,board.Emblem,height);
            var title=font.Nearest(80);var sub=font.Nearest(28);var row=font.Nearest(28);var small=font.Nearest(22);var tiny=font.Nearest(17);
            // Wordmark and header rule.
            c.Rect(50,34,4,22,Ember,1);float w=c.Text(tiny,"WARP SPEED VR",62,52,Ember,1,1);c.Text(tiny,"  STATS",62+w,52,Dim,1,1);
            float titleW=title.Measure(board.Title);float scale=Math.Min(1,700/Math.Max(1,titleW));
            c.Text(title,board.Title,54,142,Black,.55f,scale);c.Text(title,board.Title,50,138,Text,1,scale);
            c.Rect(50,156,120,4,Ember,1);
            float y=196;foreach(string line in board.Lines){Fit(c,sub,line,50,y,700,Black,.5f,2);Fit(c,sub,line,50,y,700,Dim,1,0);y+=34;}
            int groups=board.Groups.Count;float gap=30,gw=groups>1?(700-gap*(groups-1))/groups:700;
            for(int gi=0;gi<groups;gi++)Group(c,board.Groups[gi],50+gi*(gw+gap),GroupTop,gw,row,small);
            c.Rect(0,height-46,Width,1,R26StatsCanvas.Color.Hex(UI.R25Theme.Stroke),1);
            Fit(c,tiny,footer??"",50,height-18,700,Faint,1,0);
            return c.Png();
        }
        static void Fit(R26StatsCanvas c,R26StatsFont.Face f,string s,float x,float baseline,float max,R26StatsCanvas.Color color,float a,float shadow)
        {float w=f.Measure(s);float scale=w>max?Math.Max(.62f,max/w):1;if(w*scale>max){while(s.Length>1&&f.Measure(s+"…")*scale>max)s=s.Substring(0,s.Length-1);s+="…";}c.Text(f,s,x+shadow,baseline+shadow,color,a,scale);}
        static void FitRight(R26StatsCanvas c,R26StatsFont.Face f,string s,float right,float baseline,R26StatsCanvas.Color color,float a)
        {float w=f.Measure(s);c.Text(f,s,right-w+2,baseline+2,Black,.5f*a,1);c.Text(f,s,right-w,baseline,color,a,1);}
        static void Group(R26StatsCanvas c,R26StatsBoardGroup g,float x,float y,float width,R26StatsFont.Face row,R26StatsFont.Face small)
        {
            if(g.Title!=null){float tw=row.Measure(g.Title);c.Rect(x-6,y-4,tw+12,36,Black,.45f);c.Text(row,g.Title,x+1,y+25,Black,.6f,1);c.Text(row,g.Title,x,y+24,Hot,1,1);y+=44;}
            int values=g.Headers.Length-g.TextColumns;float valueW=values==0?0:Math.Min(96,Math.Max(64,width*.2f));
            if(values>=4)valueW=Math.Min(84,(width-300)/values);
            float textW=width-values*valueW;float[] textX=new float[g.TextColumns];float[] textMax=new float[g.TextColumns];
            bool ranked=g.Headers[0]=="#";
            for(int i=0;i<g.TextColumns;i++){if(ranked&&i==0){textX[0]=x;textMax[0]=34;continue;}float start=ranked?x+40:x;float span=(textW-(ranked?40:0))/(g.TextColumns-(ranked?1:0));int k=ranked?i-1:i;textX[i]=start+k*span;textMax[i]=span-10;}
            // Header row.
            for(int i=0;i<g.Headers.Length;i++){if(i<g.TextColumns)c.Text(small,g.Headers[i],textX[i],y+22,Dim,1,1);else FitRight(c,small,g.Headers[i],x+textW+(i-g.TextColumns+1)*valueW-4,y+22,Dim,1);}
            c.Rect(x,y+32,width,2,R26StatsCanvas.Color.Hex(UI.R25Theme.StrokeStrong),1);y+=36;
            for(int r=0;r<g.Rows.Count;r++){
                var cells=g.Rows[r];float baseline=y+r*RowPitch+29;
                if(r%2==0)c.Rect(x-6,y+r*RowPitch+2,width+12,RowPitch-4,White,.035f);
                if(r<3&&!ranked)c.Rect(x-6,y+r*RowPitch+2,3,RowPitch-4,r==0?Hot:Ember,r==0?1:.6f);
                for(int i=0;i<cells.Length&&i<g.Headers.Length;i++){
                    var color=i==0&&r==0&&!ranked||ranked&&i==1&&r==0?Hot:Text;
                    if(i<g.TextColumns){if(ranked&&i==0){c.Text(small,cells[i],textX[0]+2,baseline,r==0?Hot:Dim,1,1);continue;}Fit(c,row,cells[i],textX[i],baseline,textMax[i],Black,.55f,2);Fit(c,row,cells[i],textX[i],baseline,textMax[i],color,1,0);}
                    else FitRight(c,row,cells[i],x+textW+(i-g.TextColumns+1)*valueW-4,baseline,i==g.TextColumns&&r==0?Hot:Text,1);
                }
            }
            if(g.Rows.Count==0)c.Text(small,"No entries yet",x,y+28,Faint,1,1);
        }
        // Deterministic low-frequency texture: compresses well, unlike per-pixel grain.
        static void Background(R26StatsCanvas c,string seed)
        {
            uint h=2166136261;foreach(char ch in seed??"")unchecked{h=(h^ch)*16777619;}
            float phase=(h%1000)/1000f*6.283f;int W=c.Width,H=c.Height;
            for(int y=0;y<H;y++){float t=(float)y/Math.Max(1,H-1);
                for(int x=0;x<W;x++){
                    float smoke=(float)(Math.Sin(x*.011+phase)*Math.Cos(y*.007-phase*.5)+Math.Sin((x+y)*.004+phase*1.7)*.8);
                    float glow=Math.Max(0,1-(float)Math.Sqrt((x-W*.92)*(x-W*.92)+(y-H*1.05)*(y-H*1.05))/(H*.9f));
                    float r=Lerp(Top.R,Bottom.R,t)+smoke*2.6f+glow*glow*34,g=Lerp(Top.G,Bottom.G,t)+smoke*2.2f+glow*glow*12,b=Lerp(Top.B,Bottom.B,t)+smoke*2.4f+glow*glow*4;
                    int i=(y*W+x)*3;c.Rgb[i]=Clamp(r);c.Rgb[i+1]=Clamp(g);c.Rgb[i+2]=Clamp(b);}}
            for(int x=-H;x<W;x+=26)c.Line(x,H,x+H*.55f,0,1.2f,White,.018f);
            var rnd=new Random((int)(h&0x7fffffff));
            for(int i=0;i<46;i++){float ex=(float)rnd.NextDouble()*W,ey=(float)(.35+.65*rnd.NextDouble())*H,er=(float)(.8+rnd.NextDouble()*2.2);c.Disc(ex,ey,er*3.2f,Ember,.05f);c.Disc(ex,ey,er,i%5==0?Hot:Ember,(float)(.25+.45*rnd.NextDouble()));}
            for(int y=0;y<H;y++){float v=Math.Min(1,Math.Min(y,H-y)/60f);if(v<1)for(int x=0;x<W;x++)c.Blend(x,y,Black,(1-v)*.35f);}
        }
        static float Lerp(float a,float b,float t){return a+(b-a)*t;}
        static byte Clamp(float v){return (byte)Math.Max(0,Math.Min(255,v+.5f));}
        // Original emblems, drawn large and faint behind the tables.
        static void Emblem(R26StatsCanvas c,string kind,int height)
        {
            float cx=Width-170,cy=Math.Min(height*.42f,330),s=1;var col=Ember;float a=.10f;
            switch(kind){
                case "reaper":
                    c.Line(cx-120,cy+330,cx+70,cy-250,16,col,a*1.3f);
                    c.Shape(cx-330,cy-330,cx+90,cy+40,delegate(float x,float y){float d1=(float)Math.Sqrt((x-cx+60)*(x-cx+60)+(y-cy+60)*(y-cy+60))-230;float d2=(float)Math.Sqrt((x-cx+10)*(x-cx+10)+(y-cy+10)*(y-cy+10))-215;return Math.Max(Math.Max(d1,-d2),Math.Max(y-(cy-60),x-(cx+70)));},col,a*1.5f);
                    c.Line(cx-80,cy+40,cx+5,cy+80,14,col,a*1.2f);break;
                case "firearm":
                    c.Ring(cx,cy,170,6,col,a);c.Ring(cx,cy,95,4,col,a);c.Disc(cx,cy,10,col,a*1.6f);
                    for(int i=0;i<4;i++){float ang=i*1.5708f;c.Line(cx+(float)Math.Cos(ang)*120,cy+(float)Math.Sin(ang)*120,cx+(float)Math.Cos(ang)*230,cy+(float)Math.Sin(ang)*230,8,col,a);}break;
                case "grenade":
                    c.Disc(cx,cy+30,150,col,a);c.Polygon(new[]{cx-55,cy-110,cx+55,cy-110,cx+45,cy-160,cx-45,cy-160},col,a*1.2f);c.Line(cx+40,cy-150,cx+150,cy-40,22,col,a);c.Ring(cx-80,cy-170,34,8,col,a);
                    for(int i=-2;i<=2;i++)c.Line(cx-140,cy+30+i*55,cx+140,cy+30+i*55,4,Black,.10f);break;
                case "blade":
                    c.Polygon(new[]{cx-230*s,cy+230,cx+150,cy-220,cx+205,cy-270,cx+180,cy-190,cx-200,cy+262},col,a*1.3f);c.Line(cx-250,cy+200,cx-170,cy+290,26,col,a);c.Line(cx-290,cy+300,cx-230,cy+250,30,col,a);break;
                case "banana":
                    c.Shape(cx-150,cy-240,cx+150,cy+240,delegate(float x,float y){float qx=Math.Abs(x-cx)-90,qy=Math.Abs(y-cy)-180;return (float)Math.Sqrt(Math.Max(qx,0)*Math.Max(qx,0)+Math.Max(qy,0)*Math.Max(qy,0))+Math.Min(Math.Max(qx,qy),0)-40;},Hot,a*1.2f);c.Line(cx-55,cy-205,cx-55,cy+205,40,Black,.30f);c.Line(cx+55,cy-205,cx+55,cy+205,40,Black,.30f);break;
                case "nemesis":
                    c.Ring(cx,cy,180,10,col,a);c.Line(cx-130,cy-130,cx+130,cy+130,22,col,a*1.2f);c.Line(cx+130,cy-130,cx-130,cy+130,22,col,a*1.2f);break;
                case "medic":
                    c.Rect(cx-55,cy-190,110,380,col,a*1.2f);c.Rect(cx-190,cy-55,380,110,col,a*1.2f);c.Ring(cx,cy,250,8,col,a*.7f);break;
                case "revive":
                    c.Shape(cx-240,cy-240,cx+240,cy+240,delegate(float x,float y){float dx=Math.Abs(x-cx)/1.1f,dy=y-cy+40;float heart=(float)Math.Sqrt(dx*dx+dy*dy*1.2)-170+(dy>0?dx*.55f:0);return heart;},Violet,a);
                    c.Line(cx-250,cy,cx-90,cy,10,Violet,a*1.6f);c.Line(cx-90,cy,cx-50,cy-90,10,Violet,a*1.6f);c.Line(cx-50,cy-90,cx,cy+80,10,Violet,a*1.6f);c.Line(cx,cy+80,cx+40,cy,10,Violet,a*1.6f);c.Line(cx+40,cy,cx+250,cy,10,Violet,a*1.6f);break;
                case "blood":
                    c.Shape(cx-200,cy-300,cx+200,cy+200,delegate(float x,float y){float d=(float)Math.Sqrt((x-cx)*(x-cx)+(y-cy-40)*(y-cy-40))-150;float cone=Math.Abs(x-cx)-(y-(cy-280))*.47f;return y<cy+40?Math.Min(d,Math.Max(cone,cy-280-y)):d;},R26StatsCanvas.Color.Hex(UI.R25Theme.Danger),a*1.3f);break;
                default:
                    float[] star=new float[20];for(int i=0;i<10;i++){double ang=-Math.PI/2+i*Math.PI/5;float r=i%2==0?200:82;star[i*2]=cx+(float)Math.Cos(ang)*r;star[i*2+1]=cy+(float)Math.Sin(ang)*r;}c.Polygon(star,col,a*1.2f);break;
            }
        }
    }
}
