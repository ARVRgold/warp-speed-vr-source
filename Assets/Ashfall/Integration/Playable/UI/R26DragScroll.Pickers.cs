#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        const int WeaponGridColumns=4,WeaponGridVisibleRows=4;
        const float WeaponGridX=24,WeaponGridY=84,WeaponColumnPitch=149,WeaponCardWidth=141;
        const float WeaponGridWidth=(WeaponGridColumns-1)*WeaponColumnPitch+WeaponCardWidth;
        const float WeaponGridPitch=149,WeaponCardHeight=141,WeaponGridHeight=(WeaponGridVisibleRows-1)*WeaponGridPitch+WeaponCardHeight;
        readonly Dictionary<string,Rect> weaponIconUv=new Dictionary<string,Rect>();
        readonly List<R26DragScroll> pickerScrolls=new List<R26DragScroll>();
        readonly Dictionary<Button,R26DragScroll> pickerCards=new Dictionary<Button,R26DragScroll>();
        readonly R23LoadoutGesture pickerGesture=new R23LoadoutGesture();
        R26DragScroll grabbedPicker;
        int pickerHand,weaponScrollRow;

        public int WeaponScrollRow { get { return weaponScrollRow; } }
        public int WeaponGridRowCount { get { return (options.Count+WeaponGridColumns-1)/WeaponGridColumns; } }

        R26DragScroll AddPickerScroll(float x,float y,float width,float height,float pitch,int row,int lastRow,Action<int> settle,bool horizontal=false,Action<float> moved=null)
        {
            var top=FrontPoint(x,y);var bottom=FrontPoint(x+width,y+height);
            float metres=horizontal?FrontPoint(x+pitch,y).x-top.x:top.y-FrontPoint(x,y+pitch).y;
            var scroll=new R26DragScroll(panel,Rect.MinMaxRect(top.x,bottom.y,bottom.x,top.y),horizontal,metres,row,lastRow,settle,moved);
            pickerScrolls.Add(scroll);return scroll;
        }

        void RegisterPickerCard(R26DragScroll scroll,Button button,string id,int firstChild)
        {
            // Build with the regular front-menu helpers, then make the thumbnail,
            // caption and badge travel with their card.
            for(int i=panel.childCount-1;i>=firstChild;i--)
            {
                var child=panel.GetChild(i);
                if(child!=button.Surface)child.SetParent(button.Surface,true);
            }
            button.OwnedId=id;pickerCards.Add(button,scroll);scroll.Add(button.Surface,button.Size);
        }

        void ResetPickerScroll()
        {
            grabbedPicker=null;weaponStickTarget=weaponListScroll=skinListScroll=mapScroll=creditsScroll=null;pickerGesture.Reset();pickerCards.Clear();pickerScrolls.Clear();
        }

        bool PickerPointVisible(Button button,Vector3 point)
        {
            R26DragScroll scroll;
            return !pickerCards.TryGetValue(button,out scroll)||scroll.Contains((Vector2)panel.InverseTransformPoint(point));
        }

        bool ReadPickerPoint(Vector3 origin,Vector3 direction,out Vector2 point)
        {
            point=Vector2.zero;
            var local=panel.InverseTransformPoint(origin);var ray=panel.InverseTransformVector(direction.normalized);
            if(Mathf.Abs(ray.z)<.00001f)return false;
            float travel=-local.z/ray.z;
            if(travel<0||travel>8)return false;
            point=local+ray*travel;return true;
        }

        bool UpdatePickerGesture(int hand,Vector3 origin,Vector3 direction,bool trigger,bool valid,Button hit)
        {
            if(pickerScrolls.Count==0)return false;
            Vector2 point=Vector2.zero;
            // The weapon board receives a ray only while the XR session has focus and the aim pose is tracked.
            bool tracked=valid&&(Page==R23UiPage.Weapons||Page==R23UiPage.Appearance||Page==R23UiPage.Maps||Page==R23UiPage.Credits||Application.isFocused);
            bool havePoint=tracked&&ReadPickerPoint(origin,direction,out point);
            if(grabbedPicker==null)
            {
                if(!havePoint||!trigger||held[hand]||!armed[hand])return false;
                foreach(var scroll in pickerScrolls)
                {
                    if(!scroll.Contains(point))continue;
                    grabbedPicker=scroll;pickerHand=hand;
                    pickerGesture.Sample(hand,null,false,false,true,true);
                    break;
                }
                if(grabbedPicker==null)return false;
            }
            else if(pickerHand!=hand)
            {
                if(!havePoint)return false;
                foreach(var scroll in pickerScrolls)if(scroll.Contains(point))
                {held[hand]=trigger;armed[hand]=false;pressed[hand]=null;return true;}
                return false;
            }

            R26DragScroll region;
            string id=hit!=null&&pickerCards.TryGetValue(hit,out region)&&region==grabbedPicker?hit.OwnedId:null;
            var p=grabbedPicker.GesturePoint(point);float delta;
            var intent=pickerGesture.Sample(hand,id,trigger,false,tracked,true,p.x,p.y,havePoint,true,out delta);
            if(delta!=0){grabbedPicker.Drag(delta);pressed[hand]=null;}
            if(trigger&&!held[hand])pressed[hand]=id==null?null:hit;
            held[hand]=trigger;titleInput=true;
            if(tracked&&trigger){SetPressed(pressed[hand]);return true;}

            var chosen=intent!=null&&hit!=null&&hit.Enabled?hit.Action:null;
            grabbedPicker.Snap();grabbedPicker=null;pickerGesture.Reset();
            pressed[hand]=null;armed[hand]=tracked;
            if(chosen!=null)
            {
                if(MenuAudioActive())menuAudio.Play(R23MenuCue.Click);
                chosen();
            }
            FlushWeaponPickerRefresh();
            return true;
        }

        // r23.3 WEAPON-PICKER: 4-wide vertical drag-scroll grid of all weapons on the left half (matching the outfit board).
        void BuildWeaponScroll()
        {
            if(Builder.R26PaintStudio.Instance!=null && Builder.R26PaintStudio.Instance.Mode==Builder.R26PaintMode.Weapon)return;
            Quad(panel,"Weapon picker backdrop",new Vector3(-.55f,0,.004f),new Vector2(1.1f,1.375f),Hex(R25Theme.Panel));
            var heading=FrontText("WEAPONS",WeaponGridX,45,32,290);
            heading.anchor=TextAnchor.MiddleLeft;
            int rows=WeaponGridRowCount,lastRow=Mathf.Max(0,rows-WeaponGridVisibleRows);
            weaponScrollRow=Mathf.Clamp(weaponScrollRow,0,lastRow);
            TextMesh rangeLabel=FrontText(WeaponRangeLabel(weaponScrollRow,rows),604,45,19,260);
            rangeLabel.anchor=TextAnchor.MiddleRight;
            rangeLabel.color=Hex(R25Theme.TextDim);

            Transform thumb=null;float thumbTopY=0,thumbBottomY=0;
            if(lastRow>0)
            {
                float barX=625,barW=8,thumbH=Mathf.Max(56,WeaponGridHeight*WeaponGridVisibleRows/rows);
                var track=Quad(panel,"Weapon scroll track",FrontPoint(barX,WeaponGridY+WeaponGridHeight*.5f)+new Vector3(0,0,-.002f),new Vector2(barW/1280f*2.2f,WeaponGridHeight/800f*1.375f),Hex(R25Theme.Stroke));
                track.GetComponent<Renderer>().sortingOrder=10;
                thumbTopY=FrontPoint(barX,WeaponGridY+thumbH*.5f).y;
                thumbBottomY=FrontPoint(barX,WeaponGridY+WeaponGridHeight-thumbH*.5f).y;
                thumb=Quad(panel,"Weapon scroll thumb",new Vector3(FrontPoint(barX,0).x,Mathf.Lerp(thumbTopY,thumbBottomY,(float)weaponScrollRow/lastRow),-.014f),new Vector2(barW/1280f*2.2f,thumbH/800f*1.375f),Hex(R25Theme.EmberHot));
                thumb.GetComponent<Renderer>().sortingOrder=14;
            }

            Action<float> onMove=delegate(float fraction)
            {
                weaponScrollRow=Mathf.RoundToInt(fraction*lastRow);
                if(rangeLabel!=null)rangeLabel.text=WeaponRangeLabel(weaponScrollRow,rows);
                if(thumb!=null){var pos=thumb.localPosition;pos.y=Mathf.Lerp(thumbTopY,thumbBottomY,fraction);thumb.localPosition=pos;}
            };
            var scroll=weaponListScroll=AddPickerScroll(WeaponGridX,WeaponGridY,WeaponGridWidth,WeaponGridHeight,WeaponGridPitch,weaponScrollRow,lastRow,row=>
            {
                weaponScrollRow=row;
                if(rangeLabel!=null)rangeLabel.text=WeaponRangeLabel(row,rows);
            },false,onMove);

            for(int index=0;index<options.Count;index++)
            {
                int choice=index,firstChild=panel.childCount;var option=options[index];bool selected=index==weaponChoice;
                float x=WeaponGridX+WeaponColumnPitch*(index%WeaponGridColumns),y=WeaponGridY+WeaponGridPitch*(index/WeaponGridColumns);
                float center=x+WeaponCardWidth*.5f;
                var button=FrontButton("",x,y,WeaponCardWidth,WeaponCardHeight,delegate{ViewWeaponChoice(choice);},Hex(selected?R25Theme.RaisedSelected:R25Theme.Raised),Hex(R25Theme.Text),18);
                button.Enabled=option.Available;button.Frames=ThemeFrame(button.Surface,button.Size,Hex(R25Theme.Stroke));SetHovered(button,false);
                var inset=Quad(panel,"Weapon card inset",FrontPoint(center,y+49)+new Vector3(0,0,-.003f),new Vector2(WeaponCardWidth-8,90)*R25Theme.MetresPerPixel,Hex(R25Theme.StrokeStrong));
                inset.GetComponent<Renderer>().sortingOrder=11;
                WeaponCardIcon(option.Id,center,y+49,WeaponCardWidth-14,82);
                string caption=WeaponCardCaption(option.Label);bool twoLines=caption.IndexOf('\n')>=0;
                button.Caption=FrontText(caption,center,y+116,18,WeaponCardWidth-8);
                if(twoLines)
                {
                    var last=labels[labels.Count-1];last.Height*=.82f;FitText(last);
                }
                SetHovered(button,false);
                if(selected){var star=FrontText("\u2605",x+WeaponCardWidth-17,y+16,22,24);star.color=Hex(R25Theme.EmberHot);}
                RegisterPickerCard(scroll,button,"weapon-picker/"+option.Id,firstChild);
            }
            if(lastRow>0)
            {
                WeaponPager("PREV",24,686,120,()=>scroll.GoToRow(weaponScrollRow-WeaponGridVisibleRows),"weapon-page/prev");
                WeaponPager("NEXT",492,686,120,()=>scroll.GoToRow(weaponScrollRow+WeaponGridVisibleRows),"weapon-page/next");
            }
        }

        static string WeaponRangeLabel(int row,int rows)
        {
            // SPEED Wave 3B: no row/page counter on the weapons grid (the scroll thumb already shows position).
            return string.Empty;
        }

        static string WeaponCardCaption(string label)
        {return WrapPickerCaption(Clean(label,24));}

        static string WrapPickerCaption(string caption)
        {
            if(caption.Length<=11||caption.IndexOf('\n')>=0||caption.IndexOf(' ')<0)return caption;
            int mid=caption.Length/2,best=-1;
            for(int i=0;i<caption.Length;i++)if(caption[i]==' '&&(best<0||Mathf.Abs(i-mid)<Mathf.Abs(best-mid)))best=i;
            return best>0?caption.Substring(0,best)+"\n"+caption.Substring(best+1):caption;
        }

        void WeaponCardIcon(string weaponId,float x,float y,float maxWidth,float maxHeight)
        {
            bool cached=inventoryTextures.TryGetValue(weaponId,out var texture);
            if(!weaponIconUv.TryGetValue(weaponId,out var uv)&&(!cached||texture!=null))
            {
                uv=new Rect(0,0,1,1);
                var bytes=Ashfall.Integration.Playable.Input.R23WeaponWheelIcons.Read(weaponId);
                if(bytes!=null)
                {
                    var readable=new Texture2D(2,2,TextureFormat.RGBA32,false,false);
                    if(readable.LoadImage(bytes))
                    {
                        uv=WeaponInkBounds(readable);
                        if(!cached)
                        {
                            texture=readable;
                            texture.filterMode=FilterMode.Bilinear;
                            texture.wrapMode=TextureWrapMode.Clamp;
                            texture.Apply(false,true);
                        }
                    }
                    if(readable!=texture)Destroy(readable);
                }
                weaponIconUv[weaponId]=uv;
            }
            if(!cached)inventoryTextures[weaponId]=texture;
            if(texture==null)return;
            string key="weaponcard:"+weaponId;Material material;
            if(!iconMaterials.TryGetValue(key,out material)||material==null)
            {material=new Material(Resources.Load<Shader>("R23SourceIcon"));material.SetTexture("_IconTex",texture);material.SetColor("_Tint",Color.white);material.renderQueue=4102;materials.Add(material);iconMaterials[key]=material;}
            float aspect=texture.width*uv.width/(texture.height*uv.height);
            float width=Mathf.Min(maxWidth,maxHeight*aspect),height=Mathf.Min(maxHeight,maxWidth/aspect);
            var picture=Quad(panel,"Weapon picker icon "+weaponId,FrontPoint(x,y)+new Vector3(0,0,-.004f),new Vector2(width/1280f*2.2f,height/800f*1.375f),Color.white);
            picture.GetComponent<MeshFilter>().sharedMesh.uv=new[]{new Vector2(uv.xMin,uv.yMin),new Vector2(uv.xMax,uv.yMin),
                new Vector2(uv.xMax,uv.yMax),new Vector2(uv.xMin,uv.yMax)};
            if(weaponId=="knife"||weaponId=="katana"||weaponId=="excalibur"||weaponId=="cyberblade")picture.transform.localRotation=Quaternion.Euler(0,0,180);
            var renderer=picture.GetComponent<Renderer>();renderer.sharedMaterial=material;renderer.sortingOrder=12;
        }

        internal static Rect InkBounds(Texture2D texture) { return WeaponInkBounds(texture); }
        static Rect WeaponInkBounds(Texture2D texture)
        {
            int width=texture.width,height=texture.height;
            int left=width,right=-1,bottom=height,top=-1;
            var pixels=texture.GetPixels32();
            for(int i=0;i<pixels.Length;i++)
            {
                if(pixels[i].a<=32)continue;
                int x=i%width,y=i/width;
                left=Mathf.Min(left,x);right=Mathf.Max(right,x);
                bottom=Mathf.Min(bottom,y);top=Mathf.Max(top,y);
            }
            if(right<left)return new Rect(0,0,1,1);
            const int padding=4;
            return Rect.MinMaxRect(Mathf.Max(0,left-padding)/(float)width,Mathf.Max(0,bottom-padding)/(float)height,
                Mathf.Min(width,right+1+padding)/(float)width,Mathf.Min(height,top+1+padding)/(float)height);
        }

        void ViewWeaponChoice(int index)
        {
            if(options.Count==0)return;
            weaponChoice=Mathf.Clamp(index,0,options.Count-1);
            int row=weaponChoice/WeaponGridColumns,rows=WeaponGridRowCount,lastRow=Mathf.Max(0,rows-WeaponGridVisibleRows);
            weaponScrollRow=Mathf.Clamp(weaponScrollRow,Mathf.Max(0,row-WeaponGridVisibleRows+1),Mathf.Min(row,lastRow));
            Build();
        }

        // Evidence / rig helpers: inspect weapon grid layout and aim real pointer rays at buttons and scroll viewport.
        internal bool TryGetPickerButtonWorld(string ownedId,out Vector3 worldPoint)
        {
            worldPoint=Vector3.zero;
            if(!initialized||panel==null||string.IsNullOrEmpty(ownedId))return false;
            foreach(var b in buttons)
            {
                if(b.OwnedId!=ownedId||!b.Enabled||b.Surface==null||!b.Surface.gameObject.activeInHierarchy)continue;
                Vector3 at=b.Surface.position;
                if(!PickerPointVisible(b,at))continue;
                worldPoint=at;return true;
            }
            return false;
        }

        internal Vector3 WeaponGridWorldPoint(float normX,float normY)
        {
            float px=WeaponGridX+Mathf.Clamp01(normX)*WeaponGridWidth;
            float py=WeaponGridY+Mathf.Clamp01(normY)*WeaponGridHeight;
            return panel.TransformPoint(FrontPoint(px,py));
        }

        public string WeaponPickerDump()
        {
            var text=new System.Text.StringBuilder();
            string viewed=WeaponSkinViewed??"";
            string skin=viewed.Length>0&&HandsWeapons.R26WeaponSkins.IsSkinnable(viewed)?HandsWeapons.R26WeaponSkins.Effective(viewed):"none";
            int skinCount=viewed.Length>0&&HandsWeapons.R26WeaponSkins.IsSkinnable(viewed)?HandsWeapons.R26WeaponSkins.Options(viewed).Count:0;
            text.Append("weapons=").Append(options.Count).Append(" cols=").Append(WeaponGridColumns).Append(" visibleRows=").Append(WeaponGridVisibleRows)
                .Append(" row=").Append(weaponScrollRow).Append("/").Append(Mathf.Max(0,WeaponGridRowCount-WeaponGridVisibleRows))
                .Append(" viewed=").Append(viewed).Append(" skin=").Append(skin).Append(" skins=").Append(skinCount).Append(" visible=");
            int shown=0;
            for(int slot=0;slot<WeaponGridColumns*WeaponGridVisibleRows;slot++)
            {
                int idx=weaponScrollRow*WeaponGridColumns+slot;if(idx>=options.Count)break;
                text.Append(shown++==0?"":",").Append(options[idx].Id).Append(idx==weaponChoice?"*":"");
            }
            return text.ToString();
        }
    }
}
#endif
