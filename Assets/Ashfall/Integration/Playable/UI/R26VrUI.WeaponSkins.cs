#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.HandsWeapons;

namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        bool weaponSkinEventsBound, weaponPickerRefresh;

        void BindWeaponSkinEvents()
        {
            if (weaponSkinEventsBound) return; weaponSkinEventsBound = true;
            R26WeaponSkins.Changed += RebuildWeaponsPage;

        }
        void RebuildWeaponsPage()
        {
            if (this == null || !initialized || Page != R23UiPage.Weapons) return;
            if (grabbedPicker != null) weaponPickerRefresh = true; else Build();
        }
        void FlushWeaponPickerRefresh()
        {
            if (weaponPickerRefresh && Page == R23UiPage.Weapons) Build();
        }
        void OnDestroyWeaponSkins() { ReleaseSkinPhotos(); R26WeaponSkins.Changed -= RebuildWeaponsPage; }

        // The weapon currently viewed on the Weapons page; NetBot and the rig use these.
        public string WeaponSkinViewed { get { return Page == R23UiPage.Weapons && options.Count > 0 ? options[Mathf.Clamp(weaponChoice, 0, options.Count - 1)].Id : null; } }
        public bool PickWeaponSkin(string skin)
        {
            Require();
            var weapon = WeaponSkinViewed;
            if (weapon == null) return false;
            var skins = R26WeaponSkins.Options(weapon);
            for (int i=0;i<skins.Count;i++)
                if (skins[i].Id==skin)
                {
                    int row=i/SkinColumns;
                    skinRows[weapon]=Mathf.Clamp(SkinRow(weapon),Mathf.Max(0,row-SkinVisibleRows+1),row);
                    break;
                }
            return R26WeaponSkins.Select(weapon,skin);
        }
        public bool StepWeaponSkin(int step)
        {
            string weapon = WeaponSkinViewed; if (weapon == null) return false;
            var skins = R26WeaponSkins.Options(weapon); if (skins.Count < 2) return false;
            int current = 0; string selected = R26WeaponSkins.Effective(weapon);
            for (int i = 0; i < skins.Count; i++) if (skins[i].Id == selected) current = i;
            return PickWeaponSkin(skins[(current + step % skins.Count + skins.Count) % skins.Count].Id);
        }

        const int SkinColumns=2, SkinVisibleRows=3, SkinPitch=92;
        readonly Dictionary<string,int> skinRows=new Dictionary<string,int>();
        R26DragScroll skinListScroll,weaponListScroll,weaponStickTarget;
        int SkinRow(string weapon) {return skinRows.TryGetValue(weapon,out int row)?row:0;}

        public void ScrollWeapons(float axis,float seconds,Vector3 origin,Vector3 direction)
        {
            if(Page!=R23UiPage.Weapons||grabbedPicker!=null)return;
            if(Mathf.Abs(axis)<=.2f||float.IsNaN(axis)||float.IsInfinity(axis)||float.IsNaN(seconds)||float.IsInfinity(seconds)||!ReadPickerPoint(origin,direction,out var point))
            {
                if(weaponStickTarget!=null){weaponStickTarget.Snap();weaponStickTarget=null;}
                return;
            }
            var scroll=skinListScroll!=null&&skinListScroll.Contains(point)?skinListScroll:weaponListScroll!=null&&weaponListScroll.Contains(point)?weaponListScroll:null;
            if(weaponStickTarget!=null&&weaponStickTarget!=scroll)weaponStickTarget.Snap();
            weaponStickTarget=scroll;
            if(scroll!=null)scroll.Drag(-axis*600*Mathf.Clamp(seconds,0,.1f)*R25Theme.MetresPerPixel);
        }

        void WeaponPager(string caption,int x,int y,int width,Action action,string id)
        {
            var button=FrontButton(caption,x,y,width,42,action,Hex(R25Theme.Raised),Hex(R25Theme.Text),18);
            button.OwnedId=id;
        }

        void BuildWeaponSkinPicker(string weapon)
        {
            BindWeaponSkinEvents(); weaponPickerRefresh=false;
            if(PaintGearEntry(Builder.R26PaintMode.Weapon,weapon,940,746))return;
            LoadSkinPhotos(weapon);
            var skins=R26WeaponSkins.Options(weapon);
            var worn=R26WeaponSkins.Effective(weapon);
            int selected=0;
            for(int i=0;i<skins.Count;i++)if(skins[i].Id==worn){selected=i;break;}
            int rows=(skins.Count+SkinColumns-1)/SkinColumns,last=Mathf.Max(0,rows-SkinVisibleRows);
            int offset=skinRows.ContainsKey(weapon)?SkinRow(weapon):selected/SkinColumns;
            skinRows[weapon]=Mathf.Clamp(offset,0,last);
            const int paneX=648,paneWidth=608,paneTop=380,cardsTop=418;
            int visibleRows=Mathf.Min(rows,SkinVisibleRows),cardsHeight=visibleRows*SkinPitch;
            int pagerY=cardsTop+cardsHeight+5;
            int paneBottom=skins.Count>1?pagerY+48:Mathf.Max(464,pagerY);
            if(weapon=="shield")paneBottom+=48;
            Quad(panel,"Skin list backdrop",FrontPoint(paneX+paneWidth*.5f,(paneTop+paneBottom)*.5f)+Vector3.forward*.014f,
                new Vector2(paneWidth,paneBottom-paneTop)*R25Theme.MetresPerPixel,Hex(R25Theme.Panel));
            var heading=FrontText(Clean(options[weaponChoice].Label,32),paneX+10,400,24,440);
            heading.anchor=TextAnchor.MiddleLeft;
            heading.color=Hex(R25Theme.Teal);
            if(weapon=="wand")FrontText("Tap trigger to cast an arc bolt. Recharges after each cast.",952,444,18,578);
            if(weapon=="shield")FrontText("Throw to restore 35 shield to allies within 8 m.",952,paneBottom-24,18,578);
            // SPEED Wave 3B: no "1–1 / 1" range counter or "ONE LOOK" caption; the cards speak for themselves.
            if(skins.Count==0)return;
            Action<float> update=fraction=>skinRows[weapon]=Mathf.RoundToInt(fraction*last);
            var scroll=skinListScroll=AddPickerScroll(paneX+6,cardsTop,paneWidth-12,cardsHeight-5,SkinPitch,skinRows[weapon],last,row=>skinRows[weapon]=row,false,update);
            update(scroll.Fraction);
            const int poolRows=SkinVisibleRows+1;
            for(int slot=0;slot<Math.Min(skins.Count,poolRows*SkinColumns);slot++)
            {
                int column=slot%SkinColumns,poolRow=slot/SkinColumns;
                var card=FrontButton("",paneX+6+column*302,cardsTop+poolRow*SkinPitch,294,SkinPitch-6,null,Hex(R25Theme.Raised),Hex(R25Theme.Text),20);
                var layout=labels[labels.Count-1];
                var captionAt=card.Caption.transform.localPosition;
                float fullWidth=layout.MaxWidth;
                var photo=Quad(card.Surface,"Skin photo",new Vector3(-58,0,0)*R25Theme.MetresPerPixel+Vector3.back*.003f,new Vector2(166,78)*R25Theme.MetresPerPixel,Color.white);
                var illustration=photo.GetComponent<Renderer>();
                illustration.sortingOrder=12;
                illustration.sharedMaterial=skinPhotoMaterial;
                var photoMesh=photo.GetComponent<MeshFilter>().sharedMesh;
                var corners=new Vector2[4];
                card.Frames=ThemeFrame(card.Surface,card.Size,Hex(R25Theme.Stroke));
                pickerCards.Add(card,scroll);
                scroll.Add(card.Surface,card.Size,row=>
                {
                    int index=row*SkinColumns+column;
                    if(index>=skins.Count)return false;
                    var look=skins[index]; bool active=index==selected;
                    card.OwnedId="weapon-look/"+look.Id;
                    card.Action=()=>PickWeaponSkin(look.Id);
                    bool illustrated=PlaceSkinPhoto(photoMesh,corners,look.Id);
                    illustration.enabled=illustrated;
                    card.Caption.transform.localPosition=captionAt+(illustrated?Vector3.right*87*R25Theme.MetresPerPixel:Vector3.zero);
                    layout.MaxWidth=illustrated?108*R25Theme.MetresPerPixel:fullWidth;
                    string label=look.Label.Replace(" • ","\n");
                    card.Caption.text=illustrated?WrapPickerCaption(label):label;
                    FitText(layout);
                    SetButtonStyle(card,Hex(active?R25Theme.RaisedSelected:R25Theme.Raised),Hex(active?R25Theme.EmberHot:R25Theme.Text));
                    SetHovered(card,false);
                    return true;
                },poolRow,poolRows);
            }
            if(skins.Count>1)
            {
                WeaponPager("‹",paneX+6,pagerY,56,()=>StepWeaponSkin(-1),"weapon-skin/prev");
                WeaponPager("›",paneX+paneWidth-62,pagerY,56,()=>StepWeaponSkin(1),"weapon-skin/next");
                if(last>0)
                {
                    WeaponPager("PREV PAGE",paneX+75,pagerY,185,()=>scroll.GoToRow(SkinRow(weapon)-SkinVisibleRows),"skin-page/prev");
                    WeaponPager("NEXT PAGE",paneX+paneWidth-260,pagerY,185,()=>scroll.GoToRow(SkinRow(weapon)+SkinVisibleRows),"skin-page/next");
                }
            }
        }

    }
}
#endif
