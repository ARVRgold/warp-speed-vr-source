#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.Safety;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.Input
{
    // THE PLAYER CARD (0.3.2, report and block). Pressing another player's row left of the sheet lays a torn card over the upper part
    // of the map: MUTE (tonight), BLOCK (for good), REPORT (one of six reasons, no typing) and, in a room of your own, KICK.
    // Muting is two presses. The card has its own paper, one ink mesh and a few labels, all one sorting step above the sheet, and
    // costs nothing while it is closed. It goes away with the map, and it keeps working when the player has already left.
    public sealed partial class R24TacticalMap
    {
        public const int CardMute=10,CardBlock=11,CardReport=12,CardKick=13,CardClose=14,CardBack=15,CardYes=16,CardReason=20;
        public enum CardStep{Closed,Main,AskBlock,AskKick,Report,Thanks,Kicked,Done}
        public CardStep Card{get;private set;}
        /// <summary>The words on the card: title, then the sentence (tests).</summary>
        public string CardTitle{get;private set;}
        public string CardSays{get;private set;}
        string cardActor,cardId,cardName,cardNote,cardHead;float reasonsFrom;
        Transform cardLayer;Material cardShadowMaterial,cardPaperMaterial;readonly List<Renderer> cardParts=new List<Renderer>();readonly List<MeshRenderer> cardPapers=new List<MeshRenderer>();Mesh cardInk;readonly List<TextMeshPro> cardTexts=new List<TextMeshPro>();int cardTextCount;Rect cardRect;
        const float CardZ=-.0024f,CardInkZ=-.0028f,CardTextZ=-.0036f,CardWide=33f,CardLow=13.8f,CardTall=19.9f;

        public bool OpenCard(string actor)
        {
            foreach(var m in roster)if(m.Actor==actor&&actor!=rosterOwnActor&&m.PlayerId.Length>0){cardActor=actor;cardId=m.PlayerId;cardName=m.RealName;cardNote=cardHead=null;Card=CardStep.Main;nextDraw=0;return true;}
            return false;
        }
        public void CloseCard(){Card=CardStep.Closed;cardActor=cardId=cardName=null;CardTitle=CardSays=null;nextDraw=0;if(cardLayer!=null)cardLayer.gameObject.SetActive(false);}
        bool CardHere(){foreach(var m in roster)if(m.Actor==cardActor)return true;return false;}
        bool CardHost{get{return root.LanSession!=null&&root.LanSession.Hosting&&CardHere();}}

        /// <summary>One press on the card. Also the way in for tests.</summary>
        public void PressCard(int kind)
        {
            if(Card==CardStep.Closed)return;var session=root.LanSession;nextDraw=0;bool blocked=SafetyDesk.IsBlocked(cardId);
            if(kind>=CardReason&&kind<CardReason+SafetyRules.ReasonWords.Length)
            {
                if(Card!=CardStep.Report)return;
                switch(SafetyDesk.Report(cardId,cardName,(SafetyReason)(kind-CardReason)))
                {
                    case SafetyFiled.Filed: cardHead="THANK YOU";cardNote="Your report is saved and will be sent.";Card=CardStep.Thanks;break;
                    case SafetyFiled.Already: cardHead="ALREADY REPORTED";cardNote="You told us about this before.";Card=CardStep.Thanks;break;
                    case SafetyFiled.Full: cardHead="NOT SAVED";cardNote="Too many reports are waiting to be sent. Play online once, then try again.";Card=CardStep.Done;break;
                    default: cardHead="NOT SAVED";cardNote="That did not work. Try again.";Card=CardStep.Done;break;
                }
                return;
            }
            switch(kind)
            {
                case CardMute: if(root.Voice!=null&&CardHere())root.Voice.ToggleMuteActor(cardActor);break;
                case CardReport: Card=CardStep.Report;break;
                case CardBlock:
                    if(blocked){SafetyDesk.Unblock(cardId);Card=CardStep.Main;break;}
                    // Asked once on the card itself; after a report or a kick the question already stood there.
                    if(Card==CardStep.Thanks||Card==CardStep.Kicked)BlockNow(session);else Card=CardStep.AskBlock;break;
                case CardKick: if(CardHost)Card=CardStep.AskKick;break;
                case CardYes:
                    if(Card==CardStep.AskBlock)BlockNow(session);
                    else if(Card==CardStep.AskKick){bool gone=session!=null&&session.KickPlayer(cardActor);cardHead=gone?"KICKED":"NOT KICKED";cardNote=gone?"They cannot come back to this room.":"They already left.";Card=CardStep.Kicked;}
                    break;
                case CardBack: Card=CardStep.Main;break;
                case CardClose: CloseCard();break;
            }
        }
        void BlockNow(Networking.R24LanSession session)
        {
            bool ok=session!=null?session.BlockPlayer(cardId,cardName):SafetyDesk.Block(cardId,cardName);Card=CardStep.Done;
            cardHead=ok?"BLOCKED":"NOT BLOCKED";cardNote=ok?"You will not hear them again. Undo it in SETTINGS, PLAYERS.":SafetyDesk.Book.Blocked.Count>=SafetyRules.MostBlocked?"Your block list is full. Unblock somebody in SETTINGS, PLAYERS.":"That did not work. Try again.";
        }

        void DrawCard()
        {
            if(Card==CardStep.Closed||!VoiceRows){if(cardLayer!=null&&cardLayer.gameObject.activeSelf)CloseCard();else if(Card!=CardStep.Closed)CloseCard();return;}
            if(cardLayer==null)BuildCard();bool tall=Card==CardStep.Report;float pad=D(1.2f),gap=D(.7f),wide=D(CardWide),high=D(tall?CardTall:CardLow),bh=D(3.4f);
            float x0=-sheetSize.x*.5f-D(.3f),top=sheetSize.y*.5f+D(.2f),bottom=top-high;cardRect=new Rect(x0,bottom,wide,high);
            for(int i=0;i<cardPapers.Count;i++){var r=cardPapers[i];bool on=i/2==(tall?1:0);if(r.enabled!=on)r.enabled=on;r.transform.localPosition=new Vector3(x0+wide*.5f+(i%2==0?.0024f:0),(top+bottom)*.5f-(i%2==0?.0024f:0),i%2==0?CardZ+.0002f:CardZ);}
            vertices.Clear();colors.Clear();indices.Clear();cardTextCount=0;
            string who=SafetyDesk.IsBlocked(cardId)?SafetyRules.BlockedName:cardName;bool blocked=SafetyDesk.IsBlocked(cardId),muted=root.Voice!=null&&root.Voice.MutedActor(cardActor),here=CardHere();
            string title,says;
            switch(Card)
            {
                case CardStep.AskBlock: title="BLOCK "+who+"?";says=CardHost?"They leave this room, cannot join one you host, and you never hear them.":"You never hear them again, and they cannot join a room you host.";break;
                case CardStep.AskKick: title="KICK "+who+"?";says="They leave now and cannot come back to this room.";break;
                case CardStep.Report: title="REPORT "+who;says="What happened? One press sends it.";break;
                case CardStep.Thanks: case CardStep.Kicked: title=cardHead;says=cardNote+(blocked?"":"\nBlock this player too?");break;
                case CardStep.Done: title=cardHead;says=cardNote;break;
                default: title=who;says=blocked?"Blocked. You do not hear them.":!here?"They left the room.":muted?"Muted. Only you do not hear them.":"Mute is for tonight. Block is for good.";break;
            }
            CardTitle=title;CardSays=says;
            float closeW=D(6.6f),x=x0+pad,inner=wide-pad*2,y=top-pad;
            Color dark=ZineTheme.Gaffer,light=ZineTheme.PaperShown,soft=ZineTheme.PaperDarkShown,red=ZineTheme.StampRed;
            bool back=Card==CardStep.Report||Card==CardStep.AskBlock||Card==CardStep.AskKick;
            CardButton(back?CardBack:CardClose,back?"BACK":"CLOSE",x0+wide-pad-closeW,y,closeW,D(3.1f),soft,Toner);
            CardText(title,new Vector2(x,y-D(1.55f)),ZineFont.BarlowBold,1.9f,Toner,inner-closeW-gap,false);y-=D(3.1f)+D(.5f);
            float words=D(tall?2.2f:4.1f);CardText(says,new Vector2(x,y-words*.5f),ZineFont.BarlowSemiBold,1.15f,Toner,inner,true);y-=words+D(.3f);
            var row=new List<KeyValuePair<int,string>>();
            switch(Card)
            {
                case CardStep.Main:
                    if(here&&!blocked)row.Add(new KeyValuePair<int,string>(CardMute,muted?"UNMUTE":"MUTE"));row.Add(new KeyValuePair<int,string>(CardBlock,blocked?"UNBLOCK":"BLOCK"));row.Add(new KeyValuePair<int,string>(CardReport,"REPORT"));if(CardHost)row.Add(new KeyValuePair<int,string>(CardKick,"KICK"));break;
                case CardStep.AskBlock: row.Add(new KeyValuePair<int,string>(CardYes,"BLOCK"));row.Add(new KeyValuePair<int,string>(CardBack,"NO"));break;
                case CardStep.AskKick: row.Add(new KeyValuePair<int,string>(CardYes,"KICK"));row.Add(new KeyValuePair<int,string>(CardBack,"NO"));break;
                case CardStep.Thanks: case CardStep.Kicked: if(!blocked){row.Add(new KeyValuePair<int,string>(CardBlock,"BLOCK"));row.Add(new KeyValuePair<int,string>(CardClose,"NO"));}else row.Add(new KeyValuePair<int,string>(CardClose,"DONE"));break;
                case CardStep.Done: row.Add(new KeyValuePair<int,string>(CardClose,"DONE"));if(blocked)row.Add(new KeyValuePair<int,string>(CardBlock,"UNBLOCK"));break;
            }
            if(tall)
            {
                float w=(inner-gap)*.5f;for(int i=0;i<SafetyRules.ReasonWords.Length;i++)CardButton(CardReason+i,SafetyRules.ReasonWords[i],x+(i%2)*(w+gap),y-(i/2)*(bh+D(.6f)),w,bh,dark,light);
            }
            else
            {
                float w=(inner-gap*(Mathf.Max(3,row.Count)-1))/Mathf.Max(3,row.Count);
                for(int i=0;i<row.Count;i++){int k=row[i].Key;bool hard=k==CardYes||k==CardKick||k==CardBlock&&!blocked;bool quiet=k==CardClose||k==CardBack;CardButton(k,row[i].Value,x+i*(w+gap),y,w,bh,hard?red:quiet?soft:dark,quiet?Toner:light);}
            }
            cardInk.Clear();cardInk.SetVertices(vertices);cardInk.SetColors(colors);Paint(cardInk);cardInk.RecalculateBounds();
            for(int i=cardTextCount;i<cardTexts.Count;i++)if(cardTexts[i].gameObject.activeSelf)cardTexts[i].gameObject.SetActive(false);
            if(!cardLayer.gameObject.activeSelf)cardLayer.gameObject.SetActive(true);
            // The race sheet sets everything under the sheet back to its own order when it builds its faces (SortAbove), and letters of
            // a fallback font are renderers of their own. So the whole card is lifted above the sheet on every draw.
            cardLayer.GetComponentsInChildren(true,cardParts);foreach(var r in cardParts)if(r.sortingOrder!=SheetSortingOrder+1)r.sortingOrder=SheetSortingOrder+1;
        }
        void BuildCard()
        {
            cardLayer=Child(sheet,"Player card");
            // Painted like the ink of the sheet: shadow, paper, ink, words, one after the other and without writing depth.
            cardShadowMaterial=Queued(ZineMaterials.World,QueueShadow,"Player card shadow");cardShadowMaterial.SetFloat("_ZWrite",0);cardPaperMaterial=Queued(ZineMaterials.World,QueuePaper,"Player card paper");cardPaperMaterial.SetFloat("_ZWrite",0);
            for(int i=0;i<2;i++)
            {
                var size=new Vector2(D(CardWide),D(i==0?CardLow:CardTall));
                var shadow=TornMesh.Attach(cardLayer,"Card shadow",TornMesh.Get(size,31+i,ZineEdge.Torn,ZineTheme.Shadow),cardShadowMaterial,0,SheetSortingOrder+1);Plain(shadow);cardPapers.Add(shadow);
                var paper=TornMesh.Attach(cardLayer,"Card paper",TornMesh.Get(size,31+i,ZineEdge.Torn,ZineTheme.PaperShown),cardPaperMaterial,0,SheetSortingOrder+1);Plain(paper);cardPapers.Add(paper);
            }
            var go=Child(cardLayer,"Card ink").gameObject;cardInk=new Mesh{name="Player card ink"};cardInk.MarkDynamic();go.AddComponent<MeshFilter>().sharedMesh=cardInk;var r=go.AddComponent<MeshRenderer>();r.sharedMaterial=inkMaterial;Plain(r);
        }
        void CardButton(int kind,string caption,float x,float top,float w,float h,Color bg,Color fg,float cap=1.4f)
        {
            int index=voiceButtons.Count;var c=new Vector2(x+w*.5f,top-h*.5f);
            if(laserHover==index||Time.unscaledTime<pokeFlashUntil&&pokeFlash==index)Box(c,new Vector2(w+D(.5f),h+D(.5f)),Pink,CardInkZ);
            Box(c,new Vector2(w,h),bg,CardInkZ-.0002f);CardText(caption,new Vector2(x+D(.3f),c.y),ZineFont.BarlowBold,cap,fg,w-D(.6f),false,TextAlignmentOptions.Center);
            voiceButtons.Add(new VoiceButton{X=x,Y=top-h,W=w,H=h,Kind=kind,Name=caption,Actor=cardActor});
        }
        void CardText(string value,Vector2 at,ZineFont font,float cap,Color colour,float width,bool wrap,TextAlignmentOptions align=TextAlignmentOptions.Left)
        {
            TextMeshPro t;if(cardTextCount==cardTexts.Count){t=MakeText(cardLayer,value,font,cap,colour,width,align);cardTexts.Add(t);}else t=cardTexts[cardTextCount];cardTextCount++;
            if(t.font!=ZineFonts.Get(font)){t.font=ZineFonts.Get(font);if(textMaterials.ContainsKey(font))t.fontSharedMaterial=textMaterials[font];}
            ZineText.SetCap(t,cap,ZineTheme.HandDistance);t.color=colour;t.alignment=align;t.textWrappingMode=wrap?TextWrappingModes.Normal:TextWrappingModes.NoWrap;
            t.rectTransform.sizeDelta=new Vector2(width,D(wrap?cap*4.2f:cap*2.4f));ZineText.Set(t,value);
            // A long name is set smaller before it is cut.
            if(!wrap){float wants=t.GetPreferredValues(value).x;if(wants>width)ZineText.SetCap(t,Mathf.Max(cap*.6f,cap*width/wants*.98f),ZineTheme.HandDistance);}if(!t.gameObject.activeSelf)t.gameObject.SetActive(true);
            t.transform.localPosition=new Vector3(at.x+width*.5f,at.y,CardTextZ);
        }
        /// <summary>The words of every label on the open card (tests).</summary>
        public IEnumerable<TextMeshPro> CardLabels{get{for(int i=0;i<cardTextCount;i++)yield return cardTexts[i];}}
    }
}
#endif
