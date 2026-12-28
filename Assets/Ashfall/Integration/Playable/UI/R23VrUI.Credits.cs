#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        [Serializable] sealed class WeaponCredit
        {
            public string id="",title="",author="",authorUrl="",sourceUrl="",license="",licenseUrl="",changes="",notice="";
        }
        [Serializable] sealed class WeaponCredits
        {
            public WeaponCredit[] entries=new WeaponCredit[0];
        }

        WeaponCredits weaponCredits;
        R26DragScroll creditsScroll;
        int creditsRow;
        const int CreditsStep=24, CreditsViewportTop=128, CreditsViewportHeight=568;

        public void OpenCredits() { creditsRow=0;OpenSubpage(R23UiPage.Credits); }

        public void ScrollCredits(float axis,float seconds,bool eligible)
        {
            if(Page!=R23UiPage.Credits||!eligible||creditsScroll==null||grabbedPicker!=null||
                Mathf.Abs(axis)<=.2f||float.IsNaN(axis)||float.IsInfinity(axis)||float.IsNaN(seconds)||float.IsInfinity(seconds))return;
            creditsScroll.Drag(-axis*850*Mathf.Clamp(seconds,0,.1f)*R25Theme.MetresPerPixel);
        }

        void BuildCredits()
        {
            if(weaponCredits==null)
            {
                var asset=Resources.Load<TextAsset>("WarpSpeedCredits");
                weaponCredits=asset==null?new WeaponCredits():JsonUtility.FromJson<WeaponCredits>(asset.text);
                if(weaponCredits==null||weaponCredits.entries==null)weaponCredits=new WeaponCredits();
            }

            title.text="";
            CreditText(panel,"WARP SPEED VR / CREDITS",44,49,32,1150,Hex(R25Theme.Text)).fontStyle=FontStyle.Bold;
            CreditText(panel,"GUNS, MAPS, TRACKS AND CHARACTERS ARE OUR OWN. THIS IS THE WORK OF OTHERS WE USE.",44,105,22,1000,Hex(R25Theme.Teal));
            FrontButton("BACK",44,722,170,58,()=>SetPage(returnPage),Hex(R25Theme.Raised),Hex(R25Theme.Text),22);
            if(weaponCredits.entries.Length==0)
            {
                CreditText(panel,"The credits could not be loaded.",44,174,26,1150,Hex(R25Theme.Text));
                return;
            }

            var notices=new HashSet<string>(StringComparer.Ordinal);
            var sections=new List<(Transform surface, float height)>();
            var links=new List<Button>();
            float y=CreditsViewportTop;
            foreach(var credit in weaponCredits.entries)
            {
                var section=Child(panel,"Credit / "+credit.id);
                string notice=credit.notice?.Trim()??"";
                string[] details=notice.Length>0&&notices.Add(notice)?CreditLines(notice,100):Array.Empty<string>();
                string[] changes=CreditLines(credit.changes,100);
                float height=174+(changes.Length+details.Length)*27;
                section.localPosition=FrontPoint(630,y+height*.5f);
                Quad(section,"Credit background",Vector3.forward*.013f,new Vector2(1172,height-6)*R25Theme.MetresPerPixel,Hex(R25Theme.Raised));
                CreditText(section,credit.title,64,y+24,28,1128,Hex(R25Theme.Text)).fontStyle=FontStyle.Bold;
                CreditText(section,"By "+credit.author,64,y+60,22,1128,Hex(R25Theme.Teal));
                CreditText(section,credit.license,64,y+91,20,1128,Hex(R25Theme.TextDim));
                int lineY=116;
                foreach(string line in changes)
                {
                    CreditText(section,line,64,y+lineY,20,1128,Hex(R25Theme.Text));
                    lineY+=27;
                }
                CreditLink(section,links,"SOURCE",credit.sourceUrl,credit.id+"/source",64,y+lineY,278);
                CreditLink(section,links,"MAKER",credit.authorUrl,credit.id+"/author",358,y+lineY,208);
                CreditLink(section,links,"LICENSE",credit.licenseUrl,credit.id+"/license",582,y+lineY,174);
                lineY+=61;
                foreach(string line in details)
                {
                    CreditText(section,line,64,y+lineY,19,1128,Hex(R25Theme.TextDim));
                    lineY+=27;
                }
                sections.Add((section,height));
                y+=height;
            }

            var end=Child(panel,"End of credits");
            end.localPosition=FrontPoint(630,y+26);
            CreditText(end,"Thank you. Nobody named here endorses Warp Speed VR.",64,y+26,20,1128,Hex(R25Theme.TextDim));
            sections.Add((end,52));
            int last=Mathf.Max(0,Mathf.CeilToInt((y+52-CreditsViewportTop-CreditsViewportHeight)/CreditsStep));
            var previous=FrontButton("PREVIOUS",390,722,220,58,()=>creditsScroll.GoToRow(creditsRow-23),Hex(R25Theme.Raised),Hex(R25Theme.Text),22);
            var next=FrontButton("NEXT",670,722,220,58,()=>creditsScroll.GoToRow(creditsRow+23),Hex(R25Theme.Raised),Hex(R25Theme.Text),22);
            FrontText("DRAG OR USE RIGHT STICK",1070,751,17,320).color=Hex(R25Theme.TextDim);
            var progress=FrontText("",1216,105,18,120);
            progress.anchor=TextAnchor.MiddleRight;
            progress.color=Hex(R25Theme.TextDim);
            var track=Quad(panel,"Credits scroll track",FrontPoint(1232,CreditsViewportTop+CreditsViewportHeight*.5f),
                new Vector2(8,CreditsViewportHeight)*R25Theme.MetresPerPixel,Hex(R25Theme.Stroke));
            var thumb=Quad(track,"Credits scroll thumb",Vector3.back*.004f,new Vector2(8,50)*R25Theme.MetresPerPixel,Hex(R25Theme.EmberHot));
            Action<float> update=fraction=>
            {
                creditsRow=Mathf.RoundToInt(fraction*last);
                progress.text=Mathf.RoundToInt(fraction*100)+"%";
                thumb.localPosition=new Vector3(0,(.5f-fraction)*(CreditsViewportHeight-50)*R25Theme.MetresPerPixel,-.004f);
                bool canBack=fraction>0,canNext=last>0&&fraction<1;
                if(previous.Enabled!=canBack)StyleAction(previous,false,canBack);
                if(next.Enabled!=canNext)StyleAction(next,false,canNext);
            };
            creditsScroll=AddPickerScroll(44,CreditsViewportTop,1172,CreditsViewportHeight,CreditsStep,creditsRow,last,row=>creditsRow=row,false,update);
            foreach(var section in sections)
                creditsScroll.Add(section.surface,new Vector2(1172,section.height)*R25Theme.MetresPerPixel);
            foreach(var link in links)pickerCards.Add(link,creditsScroll);
            update(creditsScroll.Fraction);
        }

        TextMesh CreditText(Transform section,string caption,float x,float y,int size,int width,Color color)
        {
            var text=FrontText(caption,x,y,size,width);
            text.anchor=TextAnchor.MiddleLeft;
            text.alignment=TextAlignment.Left;
            text.color=color;
            text.transform.SetParent(section,true);
            return text;
        }

        void CreditLink(Transform section,List<Button> links,string caption,string url,string id,float x,float y,float width)
        {
            bool valid=Uri.TryCreate(url,UriKind.Absolute,out var target)&&target.Scheme==Uri.UriSchemeHttps;
            var button=FrontButton(caption,x,y,width,46,()=>Application.OpenURL(url),Hex(R25Theme.RaisedSelected),Hex(R25Theme.Text),20);
            button.Surface.SetParent(section,true);
            button.OwnedId="credit/"+id;
            button.Enabled=valid;
            if(!valid)SetButtonStyle(button,Hex(R25Theme.Disabled),Hex(R25Theme.TextDisabled));
            links.Add(button);
        }

        static string[] CreditLines(string value,int width)
        {
            if(string.IsNullOrWhiteSpace(value))return Array.Empty<string>();
            var lines=new List<string>();
            foreach(string paragraph in value.Trim().Split('\n'))
            {
                string line=paragraph.TrimEnd();
                int start=0;
                while(line.Length-start>width)
                {
                    int end=line.LastIndexOf(' ',start+width,width);
                    if(end<=start)end=start+width;
                    lines.Add(line.Substring(start,end-start));
                    start=end;
                    while(start<line.Length&&line[start]==' ')start++;
                }
                lines.Add(line.Substring(start));
            }
            return lines.ToArray();
        }
    }
}
#endif
