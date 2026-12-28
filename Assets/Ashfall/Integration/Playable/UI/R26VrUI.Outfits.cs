#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        sealed class OutfitCardSlot
        {
            public Button Button;
            public TextMesh Star;
            public string BoundId;
        }

        int outfitPage,outfitScrollRow,outfitLastRow;
        string appearancePicked;
        string outfitSearch="";
        bool outfitKeyboardOpen;
        TextMesh outfitStatusText,outfitPageText,outfitTitleText;
        Label outfitStatusLayout,outfitPageLayout,outfitTitleLayout;
        R26DragScroll outfitScroll;
        readonly List<R23AppearanceOption> filteredOutfits=new List<R23AppearanceOption>();
        readonly List<OutfitCardSlot> outfitCardSlots=new List<OutfitCardSlot>(R26OutfitPaging.Columns*(R26OutfitPaging.RowsPerPage+1));
        bool outfitFlickArmed=true;

        public int OutfitPageCount{get{return R26OutfitPaging.PageCount(filteredOutfits.Count);}}
        public int OutfitPage{get{return Mathf.Clamp(outfitPage,0,OutfitPageCount-1);}}
        public string OutfitSearchQuery{get{return outfitSearch;}}
        public int FilteredOutfitCount{get{return filteredOutfits.Count;}}
        // The outfit being worn: the last card tapped until the body has loaded it, then the loaded one.
        public string WornAppearanceId{get{return appearancePicked??(appearanceSelected.Length>0?appearanceSelected:null);}}
        string CurrentSelectedAppearanceId{get{return appearanceOptions.Count==0?null:appearanceOptions[Mathf.Clamp(appearancePage,0,appearanceOptions.Count-1)].Id;}}

        void ResetOutfitSearch(){outfitSearch="";outfitKeyboardOpen=false;outfitWallPage=-1;}

        public void SetOutfitSearch(string query,bool keyboardOpen=false)
        {
            Require();
            outfitSearch=(query??"").Length>48?query.Substring(0,48):query??"";
            outfitKeyboardOpen=keyboardOpen;
            RebuildFilteredOutfits(false);
            outfitPage=0;outfitScrollRow=0;outfitWallPage=0;outfitScrollY=0f;
            if(Page==R23UiPage.Appearance)Build();
        }

        void ToggleOutfitKeyboard(){outfitKeyboardOpen=!outfitKeyboardOpen;if(Page==R23UiPage.Appearance)Build();}

        void EditOutfitSearch(string key)
        {
            if(key=="CLEAR"){if(outfitSearch.Length==0)return;outfitSearch="";}
            else if(key=="DEL"){if(outfitSearch.Length==0)return;outfitSearch=outfitSearch.Substring(0,outfitSearch.Length-1);}
            else{if(outfitSearch.Length>=48)return;outfitSearch+=key;}
            RebuildFilteredOutfits(false);
            outfitPage=0;outfitScrollRow=0;
            if(Page==R23UiPage.Appearance)Build();
        }

        static bool MatchesOutfitSearch(string label,string query,string compactQuery)
        {
            string name=label.Trim();
            if(name.IndexOf(query,StringComparison.OrdinalIgnoreCase)>=0)return true;
            if(compactQuery!=null&&name.Replace(" ","").IndexOf(compactQuery,StringComparison.OrdinalIgnoreCase)>=0)return true;
            return false;
        }

        void RebuildFilteredOutfits(bool keepScrollToViewed)
        {
            filteredOutfits.Clear();
            string query=outfitSearch.Trim();
            string compactQuery=query.IndexOf(' ')>=0?query.Replace(" ",""):null;
            for(int i=0;i<appearanceOptions.Count;i++)
            {
                var option=appearanceOptions[i];
                if(query.Length>0&&!MatchesOutfitSearch(option.Label,query,compactQuery))continue;
                filteredOutfits.Add(option);
            }
            // 0.3.0: what you own first, the photocopies after it.
            var locked=filteredOutfits.FindAll(o=>!Progression.ProgressionRuntime.IsUnlocked(OutfitUnlockId(o.Id)));
            if(locked.Count>0){filteredOutfits.RemoveAll(o=>locked.Contains(o));filteredOutfits.AddRange(locked);}
            int totalRows=(filteredOutfits.Count+R26OutfitPaging.Columns-1)/R26OutfitPaging.Columns;
            outfitLastRow=Math.Max(0,totalRows-R26OutfitPaging.RowsPerPage);
            if(keepScrollToViewed)SyncOutfitScrollToViewed();
            else outfitScrollRow=Mathf.Clamp(outfitScrollRow,0,outfitLastRow);
        }

        int IndexInFiltered(string id)
        {
            if(string.IsNullOrEmpty(id))return -1;
            for(int i=0;i<filteredOutfits.Count;i++)if(filteredOutfits[i].Id==id)return i;
            return -1;
        }

        int IndexInAll(string id)
        {
            if(string.IsNullOrEmpty(id))return -1;
            for(int i=0;i<appearanceOptions.Count;i++)if(appearanceOptions[i].Id==id)return i;
            return -1;
        }

        void SyncOutfitListAfterOptionsChanged()
        {
            RebuildFilteredOutfits(true);
        }

        void SyncOutfitScrollToViewed()
        {
            int idx=IndexInFiltered(CurrentSelectedAppearanceId);
            if(idx>=0)SetOutfitScrollPage(R26OutfitPaging.PageOf(idx));
            else SetOutfitScrollPage(0);
        }

        // The one handler a card tap runs (NetBot and the rig use it too): previews the card and wears it.
        public bool PickAppearance(string id)
        {
            Require();if(Page!=R23UiPage.Appearance)return false;
            int allIndex=IndexInAll(id);
            if(allIndex<0||!appearanceOptions[allIndex].Available||!Progression.ProgressionRuntime.IsUnlocked(OutfitUnlockId(id)))return false;
            ApplyOutfitSelection(allIndex,true);
            return true;
        }

        // PREV (-1) / NEXT (+1): step one outfit in the filtered list, wear it immediately, and scroll it into view.
        public bool StepOutfit(int delta)
        {
            Require();if(Page!=R23UiPage.Appearance||filteredOutfits.Count==0||delta==0)return false;
            int current=IndexInFiltered(CurrentSelectedAppearanceId);
            int next=current<0?(delta>0?-1:0):current,tries=filteredOutfits.Count;
            do next=((next+Math.Sign(delta))%filteredOutfits.Count+filteredOutfits.Count)%filteredOutfits.Count; // the next one you own
            while(--tries>0&&!Progression.ProgressionRuntime.IsUnlocked(OutfitUnlockId(filteredOutfits[next].Id)));
            var target=filteredOutfits[next];
            int allIndex=IndexInAll(target.Id);
            if(allIndex<0||!appearanceOptions[allIndex].Available)return false;
            ApplyOutfitSelection(allIndex,true);
            return true;
        }

        void ApplyOutfitSelection(int allIndex,bool wear)
        {
            appearancePage=allIndex;
            var choice=appearanceOptions[allIndex];
            if(wear)
            {
                appearancePicked=choice.Id;
                if(AppearanceSelected!=null)AppearanceSelected(choice.Id);
            }
            int filteredIdx=IndexInFiltered(choice.Id);
            if(filteredIdx>=0)EnsureFilteredRowVisible(filteredIdx);
            PublishAppearanceViewed(choice.Id);
            if(outfitScroll!=null||outfitTitleText!=null)RefreshOutfitSelectionInPlace();
            else Build();
        }

        void EnsureFilteredRowVisible(int filteredIdx)
        {
            int itemRow=filteredIdx/R26OutfitPaging.Columns;
            int targetRow=outfitScrollRow;
            if(itemRow<outfitScrollRow)targetRow=itemRow;
            else if(itemRow>=outfitScrollRow+R26OutfitPaging.RowsPerPage)targetRow=itemRow-R26OutfitPaging.RowsPerPage+1;
            targetRow=Mathf.Clamp(targetRow,0,outfitLastRow);
            if(outfitScroll!=null)
            {
                if(targetRow!=outfitScrollRow)outfitScroll.GoToRow(targetRow);
                SetOutfitScrollRow(targetRow);
            }
            else
            {
                outfitScrollRow=targetRow;
                outfitPage=R26OutfitPaging.PageOf(filteredIdx);
            }
        }

        void RefreshOutfitSelectionInPlace()
        {
            string selectedId=CurrentSelectedAppearanceId;
            string worn=WornAppearanceId;
            for(int i=0;i<outfitCardSlots.Count;i++)
            {
                var slot=outfitCardSlots[i];
                if(slot.Button==null||slot.BoundId==null)continue;
                if(slot.Star!=null)slot.Star.gameObject.SetActive(slot.BoundId==worn);
                SetButtonStyle(slot.Button,Hex(slot.BoundId==selectedId?R25Theme.RaisedSelected:R25Theme.Raised),Hex(R25Theme.Text));
                SetHovered(slot.Button,hovered[0]==slot.Button||hovered[1]==slot.Button||focusButton==slot.Button);
            }
            if(outfitTitleText!=null&&appearanceOptions.Count>0)
            {
                outfitTitleText.text=Clean(appearanceOptions[Mathf.Clamp(appearancePage,0,appearanceOptions.Count-1)].Label,40);
                if(outfitTitleLayout!=null)FitText(outfitTitleLayout);
            }
            if(outfitStatusText!=null)
            {
                outfitStatusText.text=OutfitStatusLine(false,appearanceStatus);
                if(outfitStatusLayout!=null)FitText(outfitStatusLayout);
            }
            if(outfitPageText!=null)
            {
                outfitPageText.text=OutfitPageLabel();
                if(outfitPageLayout!=null)FitText(outfitPageLayout);
            }
        }

        // Same as the BACK button on the outfit board.
        public bool CloseAppearance(){Require();if(Page!=R23UiPage.Appearance)return false;SetPage(returnPage);return true;}
        // Text description of the board for evidence (page, cards in layout order, worn and viewed outfit).
        public string OutfitBoardDump()
        {
            var text=new System.Text.StringBuilder();int pages=OutfitPageCount,page=OutfitPage;string viewed=CurrentSelectedAppearanceId??"";
            text.Append("page "+(page+1)+"/"+pages+" outfits="+filteredOutfits.Count+"/"+appearanceOptions.Count+" search=\""+outfitSearch+"\" perPage="+R26OutfitPaging.PerPage+" ("+R26OutfitPaging.Columns+"x"+R26OutfitPaging.RowsPerPage+") worn="+WornAppearanceId+" viewed="+viewed+" status="+OutfitStatusLine(false,appearanceStatus)+" cards=");
            for(int slot=0;slot<R26OutfitPaging.PerPage;slot++){int index=outfitScrollRow*R26OutfitPaging.Columns+slot;if(index>=filteredOutfits.Count)break;var card=filteredOutfits[index];text.Append(slot==0?"":",").Append(card.Id).Append(card.Id==WornAppearanceId?"*":"");}
            return text.ToString();
        }
        void SetOutfitPage(int page)
        {
            int next=R26OutfitPaging.Wrap(page,filteredOutfits.Count);
            int targetRow=Mathf.Clamp(next*R26OutfitPaging.RowsPerPage,0,outfitLastRow);
            if(next==outfitPage&&outfitScrollRow==targetRow)return;
            outfitPage=next;outfitScrollRow=targetRow;
            if(outfitScroll!=null)
            {
                outfitScroll.GoToRow(targetRow);
                if(outfitPageText!=null){outfitPageText.text=OutfitPageLabel();if(outfitPageLayout!=null)FitText(outfitPageLayout);}
            }
            else Build();
        }
        void SetOutfitScrollPage(int page)
        {
            outfitPage=Mathf.Clamp(page,0,OutfitPageCount-1);
            outfitScrollRow=Mathf.Clamp(outfitPage*R26OutfitPaging.RowsPerPage,0,outfitLastRow);
        }
        void SetOutfitScrollRow(int row)
        {
            outfitScrollRow=Mathf.Clamp(row,0,outfitLastRow);
            outfitPage=outfitLastRow>0&&outfitScrollRow==outfitLastRow?OutfitPageCount-1:outfitScrollRow/R26OutfitPaging.RowsPerPage;
            if(outfitPageText!=null){outfitPageText.text=OutfitPageLabel();if(outfitPageLayout!=null)FitText(outfitPageLayout);}
        }
        string OutfitPageLabel()
        {
            if(filteredOutfits.Count==0)return "0 / 0";
            int idx=IndexInFiltered(CurrentSelectedAppearanceId);
            if(idx>=0)return (idx+1)+" / "+filteredOutfits.Count;
            return "PAGE "+(OutfitPage+1)+" / "+OutfitPageCount;
        }
        // Right stick up/down turns one page per flick.
        public void ScrollOutfits(float axis,float seconds,bool eligible)
        {
            if(zineScroll!=null&&eligible&&grabbedPicker==null&&!GearPaintOpen){zineScroll.Stick(axis,seconds);outfitFlickArmed=true;return;} // 0.2.0 b3: the stick glides the zine scroll window (KIT grid, OUTFITS wall)
            if((Page!=R23UiPage.Appearance&&Page!=R23UiPage.Weapons)||!eligible||grabbedPicker!=null){outfitFlickArmed=true;return;} // 0.2.0: also the KIT grid (V020VrUI.Gear.cs)
            int step=R26OutfitPaging.Flick(axis,ref outfitFlickArmed);if(step!=0)FlickGearPage(step);
        }
        string OutfitLabel(string id)
        {foreach(var option in appearanceOptions)if(option.Id==id)return Clean(option.Label,34);return id==null?"":Clean(id,34);}
        string OutfitStatusLine(bool loading,string status)
        {
            if(!string.IsNullOrEmpty(status)&&status.StartsWith("LOAD FAILED",StringComparison.Ordinal))return status;
            string viewed=CurrentSelectedAppearanceId,worn=WornAppearanceId;
            if(worn!=null&&worn==viewed)return loading?"LOADING OUTFIT...":"WEARING THIS OUTFIT";
            return worn==null?"TAP AN OUTFIT TO WEAR IT":"WEARING "+OutfitLabel(worn);
        }
        // Called from SetAppearanceStatus (every frame, cheap). Does not rebuild the page.
        void OutfitStatusSync(string selectedId,bool loading,string status)
        {
            if(appearancePicked!=null&&(selectedId==appearancePicked||(!string.IsNullOrEmpty(status)&&status.StartsWith("LOAD FAILED",StringComparison.Ordinal))))appearancePicked=null;
            if(outfitStatusText==null||Page!=R23UiPage.Appearance)return;
            string line=OutfitStatusLine(loading,status);if(outfitStatusText.text==line)return;
            outfitStatusText.text=line;if(outfitStatusLayout!=null)FitText(outfitStatusLayout);
        }
        static string OutfitCaption(string label)
        {
            string caption=label.ToUpperInvariant().Replace(" \u00b7 ","\n");if(caption.IndexOf('\n')>=0||caption.Length<=11)return caption;
            int mid=caption.Length/2,best=-1;for(int i=0;i<caption.Length;i++)if(caption[i]==' '&&(best<0||Mathf.Abs(i-mid)<Mathf.Abs(best-mid)))best=i;
            return best>0?caption.Substring(0,best)+"\n"+caption.Substring(best+1):caption;
        }
        void BuildAppearance()
        {
            if(GearPainting(Builder.R26PaintMode.Outfit)){BuildPaintSheet(Builder.R26PaintMode.Outfit,null);return;} // 0.2.0: the PAINT tab (V020VrUI.Paint.cs) replaced the FREEHAND BRUSH button under the stand
            // 0.2.0 (PLAN step 6): the polaroid wall on the gear sheet (V020VrUI.Outfits.cs). It replaced the R26 board here:
            // search field + CLEAR, TRAIL/COLOR buttons, the drag-scroll card grid, PREV/NEXT (stepped and wore), title and status lines.
            BuildOutfitWall();
        }

        void BuildOutfitSearchKeyboard()
        {
            var backdrop=Quad(panel,"Outfit search keyboard backdrop",FrontPoint(946,356)+new Vector3(0,0,.014f),
                new Vector2(616,404)*R25Theme.MetresPerPixel,Hex(R25Theme.Panel));
            ThemeFrame(backdrop,new Vector2(616,404)*R25Theme.MetresPerPixel,Hex(R25Theme.Stroke));

            var queryPreview=FrontText(outfitSearch.Length==0?"SEARCH BY NAME":outfitSearch+"_",658,190,22,420);
            queryPreview.richText=false;
            queryPreview.anchor=TextAnchor.MiddleLeft;queryPreview.alignment=TextAlignment.Left;
            queryPreview.color=Hex(outfitSearch.Length==0?R25Theme.TextDim:R25Theme.Teal);

            var hideBtn=FrontButton("HIDE KEYS",1096,168,142,44,ToggleOutfitKeyboard,Hex(R25Theme.Raised),Hex(R25Theme.Text),19);
            hideBtn.OwnedId="outfit-search/hide";

            BuildKeyboardCharacters((caption,column,row,action)=>
                FrontButton(caption,652+column*59,226+row*64,54,58,action,Hex(R25Theme.Raised),Hex(R25Theme.Text),25),
                key=>EditOutfitSearch(Char.ToLowerInvariant(key).ToString()));

            FrontButton("SPACE",652,482,230,58,delegate{EditOutfitSearch(" ");},Hex(R25Theme.Raised),Hex(R25Theme.Text),22);
            FrontButton("DEL",888,482,172,58,delegate{EditOutfitSearch("DEL");},Hex(R25Theme.Raised),Hex(R25Theme.Text),22);
            var kbClear=FrontButton("CLEAR",1066,482,172,58,delegate{EditOutfitSearch("CLEAR");},Hex(R25Theme.Raised),Hex(R25Theme.Text),22);
            StyleAction(kbClear,false,outfitSearch.Length>0);
        }
    }
}
#endif
