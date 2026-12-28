#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.Input
{
    // 0.2.0 (DESIGN §9): everything that is not map rides on tape strips under the sheet, never on it:
    //   1. a masking-tape legend: you, crew, enemy, boost, health, fence, and a scale bar;
    //   2. a toner tape with the map's name and the match line (mode, score, time left), read from the HUD band;
    //   3. in a room with voice, a column left of the sheet (0.4.1): the voice mode, your mic, and one row per other player
    //      (yours turns your mic on and off, another player's opens their card since 0.3.2: R32TacticalMap.Card.cs).
    // Chips are at least 3 x 6 degrees at 0.40 m and are pressed with the map laser (R26TacticalMap.Laser.cs).
    public sealed partial class R24TacticalMap
    {
        struct VoiceButton {public float X,Y,W,H;public int Kind;public string Name,Actor;}
        const int MicButton=0,MuteButton=1,VoiceModeButton=2;
        readonly List<VoiceButton> voiceButtons=new List<VoiceButton>(32);
        float pokeFlashUntil;int pokeFlash=-1;
        public int VoicePokes {get;private set;}
        public string LastVoicePoke {get;private set;}
        public int VoiceButtonCount {get{return voiceButtons.Count;}}
        /// <summary>The match line printed under the sheet (empty outside a match).</summary>
        public string StatusCaption {get;private set;}
        public string ScaleCaption {get;private set;}
        int SupportHandIndex(){return root.Gameplay!=null&&root.ControlWeaponHand==0?1:0;}
        Transform SupportHand(){var rig=root.Rig;if(rig==null)return null;return SupportHandIndex()==1?rig.Right:rig.Left;}
        internal const float HandAnchorDistance=R26TacticalMapPlacement.BoardDistance;
        bool VoiceRows {get{return root.Voice!=null&&rosterLobby!=null;}}

        // ---- layout (sheet-local metres; strips hang under the sheet) ----
        float legendY,statusY,stripsBottom;
        // 0.4.1: the players stand in a column of their own left of the sheet, not under it.
        Rect listRect;const float ListWide=15f,ListRow=3.9f,ListGap=.55f;const int ListRows=11;
        /// <summary>Where the player list stands on the sheet's plane, sheet-local metres (tests). Empty without a room.</summary>
        public Rect PlayerList{get{return listRect;}}
        readonly List<Vector2> legendIcons=new List<Vector2>(8);
        float scaleBarX,scaleBarY,scaleBarLength;
        TextMeshPro statusText;
        static readonly string[] LegendWords={"YOU","CREW","ENEMY","BOOST","HEALTH","FENCE"};

        void BuildStrips()
        {
            var LegendWords=LegendNow;
            // The legend tape never overhangs the sheet: items wrap onto a second row on narrow (tall) sheets.
            float gap=D(.6f),rowH=D(2.4f),statusH=D(2.6f);
            float left=-sheetSize.x*.5f,limit=sheetSize.x*.5f-D(.6f);
            float metresPerSheet=printRect.width/Mathf.Max(.001f,sheetSize.x);float want=D(4.5f)*metresPerSheet;
            float[] nice={5,10,20,25,50,100,200,250,500,1000};float best=nice[0];foreach(var n in nice)if(Mathf.Abs(n-want)<Mathf.Abs(best-want))best=n;
            scaleBarLength=best/metresPerSheet;ScaleCaption=best+" m";
            var words=new List<TextMeshPro>();var widths=new List<float>();
            for(int i=0;i<LegendWords.Length;i++)
            {
                var t=MakeText(stripLayer,LegendWords[i],ZineFont.BarlowSemiBold,1.1f,ZineTheme.Toner,D(8f),TextAlignmentOptions.Left);
                float w=t.preferredWidth;t.rectTransform.sizeDelta=new Vector2(w+D(.3f),t.rectTransform.sizeDelta.y);
                words.Add(t);widths.Add(D(1.1f)+w+D(.3f));
            }
            var s=MakeText(stripLayer,ScaleCaption,ZineFont.BarlowBold,1.1f,ZineTheme.Toner,D(6f),TextAlignmentOptions.Left);
            float sw=s.preferredWidth+D(.3f);s.rectTransform.sizeDelta=new Vector2(sw,s.rectTransform.sizeDelta.y);
            float scaleItem=D(.2f)+scaleBarLength+D(.6f)+sw;
            // First pass: row of each item.
            var row=new int[LegendWords.Length+1];int rows=1;float x=left+D(1.2f),widest=0;
            for(int i=0;i<=LegendWords.Length;i++)
            {
                float w=i<LegendWords.Length?widths[i]:scaleItem;
                if(x+w>limit&&x>left+D(1.3f)){widest=Mathf.Max(widest,x);rows++;x=left+D(1.2f);}
                row[i]=rows-1;x+=w+(i<LegendWords.Length?D(1.1f):0f);
            }
            widest=Mathf.Max(widest,x);
            float legendH=rowH*rows-D(.4f)*(rows-1);
            float legendTop=-sheetSize.y*.5f-gap;legendY=legendTop-legendH*.5f;
            statusY=legendY-legendH*.5f-gap*.6f-statusH*.5f;
            legendIcons.Clear();x=left+D(1.2f);int at=0;
            for(int i=0;i<=LegendWords.Length;i++)
            {
                if(row[i]!=at){at=row[i];x=left+D(1.2f);}
                float y=legendTop-rowH*.5f-at*(rowH-D(.4f));
                if(i<LegendWords.Length)
                {
                    legendIcons.Add(new Vector2(x,y));
                    words[i].transform.localPosition=new Vector3(x+D(1.1f)+(widths[i]-D(1.1f))*.5f,y,-.0012f);
                    x+=widths[i]+D(1.1f);
                }
                else
                {
                    scaleBarX=x+D(.2f);scaleBarY=y;
                    s.transform.localPosition=new Vector3(scaleBarX+scaleBarLength+D(.6f)+sw*.5f,y,-.0012f);
                }
            }
            float legendW=Mathf.Min(widest+D(.9f),limit+D(.3f))-left;
            var tape=TornMesh.Attach(stripLayer,"Legend tape",TornMesh.Get(new Vector2(legendW,legendH),7,ZineEdge.Tape,ZineTheme.MaskTapeShown),paperMaterial,0f);
            tape.transform.localPosition=new Vector3(left+legendW*.5f,legendY,0);Plain(tape);
            // Status tape (toner): its text is dynamic.
            float statusW=sheetSize.x*.92f;
            var st=TornMesh.Attach(stripLayer,"Status tape",TornMesh.Get(new Vector2(statusW,statusH),9,ZineEdge.Tape,ZineTheme.Toner),paperMaterial,0f);
            st.transform.localPosition=new Vector3(left+statusW*.5f,statusY,0);Plain(st);
            statusText=MakeText(stripLayer,"",ZineFont.BarlowBold,1.3f,ZineTheme.PaperShown,statusW-D(2f),TextAlignmentOptions.Left);
            statusText.transform.localPosition=new Vector3(left+statusW*.5f,statusY,-.0012f);
            stripsBottom=statusY-statusH*.5f;
        }

        void DrawStrips()
        {
            // Legend icons.
            if(plan!=null){PitIcons();StatusCaption=PitLine();if(statusText!=null)ZineText.Set(statusText,StatusCaption);DrawVoiceRow();return;}
            if(legendIcons.Count==LegendWords.Length)
            {
                float r=D(.55f);var a=legendIcons[0];var up=Vector2.up;var side=Vector2.right;
                Triangle(a+up*r*1.1f,a-up*r*.8f+side*r*.75f,a-up*r*.8f-side*r*.75f,Pink,TopZ);
                Disc(legendIcons[1],r+D(.12f),Toner,TopZ);Disc(legendIcons[1],r,Crew,TopZ-.0002f);
                Cross(legendIcons[2],r*1.9f,D(.5f),Toner,TopZ);Cross(legendIcons[2],r*1.7f,D(.28f),Enemy,TopZ-.0002f);
                var b=legendIcons[3];float h=r;Quad(b+new Vector2(0,-h),b+new Vector2(-h,0),b+new Vector2(0,h),b+new Vector2(h,0),Toner,TopZ);
                Box(legendIcons[4],new Vector2(r*1.8f,r*.5f),Toner,TopZ);Box(legendIcons[4],new Vector2(r*.5f,r*1.8f),Toner,TopZ);
                var f=legendIcons[5];Line(f+new Vector2(-r,r*.55f),f+new Vector2(r,r*.55f),D(.12f),Toner,TopZ);Line(f+new Vector2(-r,-r*.55f),f+new Vector2(r,-r*.55f),D(.12f),Toner,TopZ);
                for(int i=0;i<3;i++){float x0=f.x-r+i*r*.67f;Line(new Vector2(x0,f.y-r*.55f),new Vector2(x0+r*.67f,f.y+r*.55f),D(.1f),Toner,TopZ);Line(new Vector2(x0,f.y+r*.55f),new Vector2(x0+r*.67f,f.y-r*.55f),D(.1f),Toner,TopZ);}
                ScaleBar();
            }
            StatusRow();
        }
        // Scale bar with end ticks.
        void ScaleBar()
        {
                var s0=new Vector2(scaleBarX,scaleBarY-D(.2f));var s1=s0+new Vector2(scaleBarLength,0);
                Line(s0,s1,D(.22f),Toner,TopZ);Line(s0+new Vector2(0,D(.5f)),s0-new Vector2(0,D(.1f)),D(.18f),Toner,TopZ);Line(s1+new Vector2(0,D(.5f)),s1-new Vector2(0,D(.1f)),D(.18f),Toner,TopZ);
        }
        void StatusRow()
        {
            // Status line from the HUD band (same words as the band, so the two never disagree).
            string title=root.Map==null?"":root.Map.Title;var band=root.UI==null?null:root.UI.HudBand;string line=title;
            if(band!=null&&band.StatusVisible){foreach(var part in new[]{band.StatusLabel,band.StatusMain,band.StatusSub})if(!string.IsNullOrEmpty(part))line+=" · "+part;}
            StatusCaption=line==title?"":line.Substring(title.Length).TrimStart(' ','·');
            if(statusText!=null)ZineText.Set(statusText,line);
            DrawVoiceRow();
        }

        void DrawVoiceRow()
        {
            voiceButtons.Clear();listRect=new Rect();if(!VoiceRows)return;var voice=root.Voice;
            float h=D(ListRow),w=D(ListWide),gap=D(ListGap),right=-sheetSize.x*.5f-D(1.6f),top=sheetSize.y*.5f;
            float x=right-w,y=top-D(2.6f)-h;int row=0;
            // A full room takes a second column, further left.
            void Next(){listRect=listRect.width>0?Rect.MinMaxRect(Mathf.Min(listRect.xMin,x),Mathf.Min(listRect.yMin,y),listRect.xMax,listRect.yMax):Rect.MinMaxRect(x,y,right,top);y-=h+gap;if(++row==ListRows){row=0;x-=w+gap;y=top-D(2.6f)-h;}}
            Box(new Vector2(right-w*.5f,top-D(1.05f)),new Vector2(w,D(2.1f)),ZineTheme.Toner,InkZ-.0002f);
            Label("PLAYERS",new Vector2(right-w+D(.6f),top-D(1.05f)),ZineFont.BarlowBold,1.2f,ZineTheme.PaperShown,w-D(1.2f));
            // Voice mode, then your own mic, then everyone else.
            string mode=Networking.R26VoiceSettings.ShortLabel(voice.EffectiveMode,voice.EffectiveRange);
            Chip(x,y,w,h,VoiceModeButton,"voice-mode",mode,false,false,true);Next();
            for(int i=0;i<roster.Length;i++)
            {
                var m=roster[i];if(Networking.R24LanLobby.IsBotActor(m.Actor))continue;bool own=m.Actor==rosterOwnActor;
                bool muted=own?!voice.MicEnabled||voice.PermissionDenied:m.Blocked||voice.MutedActor(m.Actor);bool talking=own?voice.LocalSpeaking:voice.Speaking(m.Actor);
                Chip(x,y,w,h,own?MicButton:MuteButton,m.Name,own?"MY MIC":m.Blocked?"BLOCKED":m.Name,muted,talking,own,m.Actor);Next();
            }
        }

        // One chip: paper-dark tape (toner for your own controls), a drawn microphone, the name; a muted chip is faded with a
        // toner strike; talking draws two sound arcs; the laser on it draws the pink hover outline.
        void Chip(float x,float y,float w,float h,int kind,string name,string caption,bool muted,bool talking,bool dark,string actor=null)
        {
            int index=voiceButtons.Count;bool hover=laserHover==index;bool lit=Time.unscaledTime<pokeFlashUntil&&pokeFlash==index;
            var c=new Vector2(x+w*.5f,y+h*.5f);
            if(hover||lit)Box(c,new Vector2(w+D(.5f),h+D(.5f)),Pink,InkZ);
            Color bg=muted?ZineTheme.Lit(ZineTheme.Faded):dark?ZineTheme.Gaffer:ZineTheme.PaperDarkShown;Color fg=dark&&!muted?ZineTheme.PaperShown:ZineTheme.Toner;
            Box(c,new Vector2(w,h),bg,InkZ-.0002f);
            if(kind!=VoiceModeButton)
            {
                // Microphone: capsule + U stand, at the chip's left.
                var m=new Vector2(x+D(1.2f),c.y);float s=h*.62f,bw=s*.3f;
                Disc(m+new Vector2(0,s*.2f),bw*.5f,fg,TopZ);Box(m+new Vector2(0,s*.08f),new Vector2(bw,s*.25f),fg,TopZ);Disc(m+new Vector2(0,-s*.04f),bw*.5f,fg,TopZ);
                Line(m+new Vector2(-s*.26f,-s*.02f),m+new Vector2(-s*.18f,-s*.22f),D(.12f),fg,TopZ);Line(m+new Vector2(s*.26f,-s*.02f),m+new Vector2(s*.18f,-s*.22f),D(.12f),fg,TopZ);
                Line(m+new Vector2(-s*.18f,-s*.22f),m+new Vector2(s*.18f,-s*.22f),D(.12f),fg,TopZ);Line(m+new Vector2(0,-s*.22f),m+new Vector2(0,-s*.4f),D(.12f),fg,TopZ);
                if(talking&&!muted){Line(m+new Vector2(s*.42f,s*.25f),m+new Vector2(s*.5f,-s*.05f),D(.12f),fg,TopZ);Line(m+new Vector2(s*.6f,s*.35f),m+new Vector2(s*.7f,-s*.12f),D(.12f),fg,TopZ);}
                if(muted)Line(new Vector2(x+D(.3f),y+D(.4f)),new Vector2(x+w-D(.3f),y+h-D(.4f)),D(.3f),ZineTheme.Toner,TopZ-.0002f);
            }
            float tx=kind==VoiceModeButton?x+D(.6f):x+D(2.4f);
            // Somebody else's row opens their card (mute, block, report, kick): a small arrow says there is more behind it.
            bool more=kind==MuteButton;if(more){var a=new Vector2(x+w-D(.9f),c.y);float s=D(.55f);Triangle(a+new Vector2(s*.8f,0),a+new Vector2(-s*.6f,s),a+new Vector2(-s*.6f,-s),fg,TopZ);}
            Label(caption,new Vector2(tx,c.y),ZineFont.BarlowBold,1.35f,fg,x+w-tx-D(more?1.9f:.4f));
            voiceButtons.Add(new VoiceButton{X=x,Y=y,W=w,H=h,Kind=kind,Name=name,Actor=actor});
        }

        // Presses one mic or voice-mode button: the same action for the laser trigger and the opt-in rig evidence.
        public void PressVoiceButton(int index)
        {
            var voice=root.Voice;if(voice==null||index<0||index>=voiceButtons.Count)return;var button=voiceButtons[index];
            VoicePokes++;pokeFlash=index;pokeFlashUntil=Time.unscaledTime+.2f;
            if(button.Kind==VoiceModeButton){voice.CycleMode();LastVoicePoke="mode "+Networking.R26VoiceSettings.Label(voice.EffectiveMode);nextDraw=0;return;}
            if(button.Kind>=CardMute)
            {
                // A second press right after REPORT would land on a reason: the reasons wait a moment. And the flash of a press does not
                // move on to the button that takes its place.
                if(button.Kind>=CardReason&&Time.unscaledTime<reasonsFrom)return;var step=Card;PressCard(button.Kind);LastVoicePoke="card "+button.Name;if(Card!=step){pokeFlashUntil=0;if(Card==CardStep.Report)reasonsFrom=Time.unscaledTime+.5f;}return;
            }
            if(button.Kind==MuteButton){if(Card!=CardStep.Closed&&cardActor==button.Actor)CloseCard();else OpenCard(button.Actor);LastVoicePoke="card of "+button.Name;return;}
            voice.ToggleMic();LastVoicePoke="mic "+button.Name+(voice.MicEnabled?" on":" off");nextDraw=0;
        }
        public bool TryReadVoiceButton(int index,out Vector3 world,out int kind,out string name)
        {
            world=Vector3.zero;kind=-1;name=null;if(index<0||index>=voiceButtons.Count||sheet==null)return false;var b=voiceButtons[index];
            world=sheet.TransformPoint(new Vector3(b.X+b.W*.5f,b.Y+b.H*.5f,0));kind=b.Kind;name=b.Name;return true;
        }
    }
}
#endif
