#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.World;
using UnityEngine;
namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        string mapSearch="";
        bool mapKeyboardOpen;
        R26DragScroll mapScroll;
        const int MapRowPixels=266, VisibleMapRows=2, MapColumns=2;
        public void ScrollMaps(float axis,float seconds,bool eligible)
        {
            if(Page!=R23UiPage.Maps||!eligible||mapScroll==null||grabbedPicker!=null||Mathf.Abs(axis)<=.2f||float.IsNaN(axis)||float.IsInfinity(axis)||float.IsNaN(seconds)||float.IsInfinity(seconds))return;
            mapScroll.Drag(-axis*650*Mathf.Clamp(seconds,0,.1f)*R25Theme.MetresPerPixel);
        }
        void ResetMapSearch()
        {
            mapSearch="";mapKeyboardOpen=false;mapPage=0;mapScrollY=0f;mapShowPicked=true; // 0.2.1 zine sheet (V021VrUI.Maps.cs) opens on the picked map
            for(int index=0;index<mapSelection.Count;index++)
            {
                if(mapSelection.Option(index).Id!=SelectedMapId)continue;
                mapPage=index/MapColumns/VisibleMapRows*VisibleMapRows;
                break;
            }
        }
        void EditMapSearch(string key)
        {
            if(key=="CLEAR")mapSearch="";
            else if(key=="DEL"){if(mapSearch.Length==0)return;mapSearch=mapSearch.Substring(0,mapSearch.Length-1);}
            else{if(mapSearch.Length>=48)return;mapSearch+=key;}
            mapPage=0;Build();
        }
        void ToggleMapKeyboard(){mapKeyboardOpen=!mapKeyboardOpen;mapPage=0;Build();}
        void BuildMapSearchPicker()
        {
            var results=new List<R23MapOption>();string query=mapSearch.Trim();
            for(int index=0;index<mapSelection.Count;index++)
            {
                var choice=mapSelection.Option(index);
                if(query.Length==0||choice.Label.IndexOf(query,StringComparison.OrdinalIgnoreCase)>=0||R24ArchiveCatalog.Creator(choice.Id).IndexOf(query,StringComparison.OrdinalIgnoreCase)>=0)results.Add(choice);
            }
            int columns=mapKeyboardOpen?1:MapColumns;
            int rows=(results.Count+columns-1)/columns,lastRow=Math.Max(0,rows-VisibleMapRows);
            mapPage=Mathf.Clamp(mapPage,0,lastRow);
            title.text="";var heading=FrontText("SELECT MAP",42,42,28,440);
            heading.anchor=TextAnchor.MiddleLeft;heading.alignment=TextAlignment.Left;
            if(LanMapHostOnly&&!mapKeyboardOpen&&mapSearch.Length==0)FrontText("The host opens the shared map.",640,42,20,360).color=Hex(R25Theme.Teal);
            MapPickerButton(mapKeyboardOpen?"HIDE KEYS":query.Length==0?"SEARCH":"EDIT SEARCH",1014,22,216,48,ToggleMapKeyboard,21);
            if(mapKeyboardOpen||mapSearch.Length>0)
            {
                var queryText=FrontText(mapSearch.Length==0?"Search map or creator":mapSearch,625,46,21,390);
                queryText.richText=false;queryText.color=Hex(mapSearch.Length==0?R25Theme.TextDim:R25Theme.Teal);
                StyleAction(MapPickerButton("CLEAR",856,24,142,44,delegate{EditMapSearch("CLEAR");},19),false,mapSearch.Length>0);
            }
            var tune=MapPickerButton("TUNE",1106,88,122,42,OpenGraphicsFromMaps,19);
            tune.OwnedId="map-visual/tune";
            if(results.Count==0)FrontText("NO MAPS FOUND",mapKeyboardOpen?310:640,384,27,520);
            var previous=MapPickerButton("PREVIOUS",390,710,220,58,delegate{mapScroll.GoToRow(mapPage-VisibleMapRows);},22);
            var next=MapPickerButton("NEXT",670,710,220,58,delegate{mapScroll.GoToRow(mapPage+VisibleMapRows);},22);
            int shownRow=-1;
            Action<float> updateRange=fraction=>
            {
                mapPage=Mathf.RoundToInt(fraction*lastRow);
                if(shownRow!=mapPage)
                {
                    shownRow=mapPage;
                    heading.text=results.Count==0?"SELECT MAP":"SELECT MAP  "+(mapPage*columns+1)+"-"+Math.Min(results.Count,(mapPage+VisibleMapRows)*columns)+" / "+results.Count;
                }
                bool canBack=fraction>0,canNext=lastRow>0&&fraction<1;
                if(previous.Enabled!=canBack)StyleAction(previous,false,canBack);
                if(next.Enabled!=canNext)StyleAction(next,false,canNext);
            };
            const int gridX=44,gridY=148,columnPitch=608;
            int cardWidth=mapKeyboardOpen?498:584;
            mapScroll=AddPickerScroll(gridX,gridY,(columns-1)*columnPitch+cardWidth,VisibleMapRows*MapRowPixels,MapRowPixels,mapPage,lastRow,row=>mapPage=row,false,updateRange);
            updateRange(mapScroll.Fraction);
            const int poolRows=VisibleMapRows+1;
            for(int slot=0;slot<Math.Min(results.Count,poolRows*columns);slot++)
            {
                int column=slot%columns,poolRow=slot/columns;
                float x=gridX+column*columnPitch,y=gridY+poolRow*MapRowPixels;
                var card=FrontButton("",x,y,cardWidth,256,null,Hex(R25Theme.Raised),Hex(R25Theme.Text),30);
                var captionLayout=labels[labels.Count-1];
                float left=18-cardWidth*.5f;
                card.Caption.transform.localPosition=new Vector3(left, -73, -4)*R25Theme.MetresPerPixel;
                card.Caption.anchor=TextAnchor.MiddleLeft;
                card.Caption.alignment=TextAlignment.Left;
                card.Caption.fontStyle=FontStyle.Bold;
                captionLayout.MaxWidth=(cardWidth-36)*R25Theme.MetresPerPixel;
                var picture=Quad(card.Surface,"Map thumbnail",new Vector3(0,42*R25Theme.MetresPerPixel,-.003f),new Vector2(cardWidth-12,166)*R25Theme.MetresPerPixel,Color.white);
                var by=Text(card.Surface,"",new Vector3(left*R25Theme.MetresPerPixel,-110*R25Theme.MetresPerPixel,-.005f),
                    21*R25Theme.MetresPerPixel*.72f,(cardWidth-36)*R25Theme.MetresPerPixel,Hex(R25Theme.TextDim));
                by.anchor=TextAnchor.MiddleLeft;
                by.alignment=TextAlignment.Left;
                var creatorLayout=labels[labels.Count-1];
                card.Frames=ThemeFrame(card.Surface,card.Size,Hex(R25Theme.Stroke));
                pickerCards.Add(card,mapScroll);
                mapScroll.Add(card.Surface,card.Size,row=>
                {
                    int index=row*columns+column;
                    if(index>=results.Count)return false;
                    var choice=results[index];card.Action=()=>ChooseMap(choice.Id);card.OwnedId="map-picker/"+choice.Id;
                    card.Surface.name=card.Caption.text=Clean(choice.Label,48);
                    string creator=R24ArchiveCatalog.Creator(choice.Id);
                    by.text=string.IsNullOrEmpty(creator)?"":"By "+creator;
                    FitText(captionLayout);FitText(creatorLayout);
                    SetMapThumbnail(picture,choice);
                    SetButtonStyle(card,Hex(choice.Id==SelectedMapId?R25Theme.RaisedSelected:R25Theme.Raised),Hex(R25Theme.Text));
                    card.Enabled=!LanMapHostOnly;SetHovered(card,false);
                    return true;
                },poolRow,poolRows);
            }
            if(lastRow>0)FrontText("DRAG OR USE RIGHT STICK",1065,741,17,320).color=Hex(R25Theme.TextDim);
            if(mapKeyboardOpen)BuildMapSearchKeyboard();
            MapPickerButton("BACK",40,720,170,58,delegate{SetPage(returnPage);},22);
            RefreshSettingsRows();
        }
        static string FormatVisualPercent(float amount)
        {
            int pct=Mathf.RoundToInt(amount*100f);
            return pct<=0?"OFF":pct+"%";
        }
        void BuildMapSearchKeyboard()
        {
            // Same key rows as the player name keyboard, with punctuation for creator names.
            BuildKeyboardCharacters((caption,column,row,action)=>MapPickerButton(caption,640+column*59,244+row*64,54,58,action,25),
                key=>EditMapSearch(Char.ToLowerInvariant(key).ToString()));
            MapPickerButton(".",1112,436,54,58,delegate{EditMapSearch(".");},25);
            MapPickerButton("'",1171,436,54,58,delegate{EditMapSearch("'");},25);
            MapPickerButton("SPACE",640,500,349,58,delegate{EditMapSearch(" ");},23);
            MapPickerButton("DEL",994,500,231,58,delegate{EditMapSearch("DEL");},23);
        }
        Button MapPickerButton(string caption,float x,float y,float width,float height,Action action,int size)
        {return FrontButton(caption,x,y,width,height,action,Hex(R25Theme.Raised),Hex(R25Theme.Text),size);}
    }
}
#endif
