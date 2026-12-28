#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    // Move cards directly with the ray like the backpack, then settle on a whole row.
    sealed class R26DragScroll
    {
        sealed class Card
        {
            public Transform Surface;
            public Vector3 At;
            public float HalfSize;
            public Renderer[] Renderers;
            public Func<int,bool> BindRow;
            public int PoolSlot,PoolRows,BoundRow=-1;
            public bool HasItem;
        }

        static readonly int ClipAxis=Shader.PropertyToID("_UiClipY"),ClipBounds=Shader.PropertyToID("_UiClipBounds");
        readonly List<Card> cards=new List<Card>();
        readonly MaterialPropertyBlock block=new MaterialPropertyBlock();
        readonly Transform panel;
        readonly Rect bounds;
        readonly bool horizontal;
        readonly float pitch;
        readonly int lastRow;
        readonly Action<int> settle;
        readonly Action<float> moved;
        float offset;

        public float Fraction { get { if(lastRow<=0||pitch<=0||offset<=0)return 0;float max=lastRow*pitch;return offset>=max-.00001f?1:Mathf.Clamp01(offset/max); } }

        public R26DragScroll(Transform panel,Rect bounds,bool horizontal,float pitch,int row,int lastRow,Action<int> settle,Action<float> moved=null)
        {
            this.panel=panel;this.bounds=bounds;this.horizontal=horizontal;this.pitch=pitch;
            this.lastRow=Mathf.Max(0,lastRow);this.settle=settle;this.moved=moved;
            offset=Mathf.Clamp(row,0,this.lastRow)*pitch;
        }

        public Vector2 GesturePoint(Vector2 point)
        {return horizontal?new Vector2(point.y,-point.x):point;}

        public bool Contains(Vector2 point){return bounds.Contains(point);}

        public void Add(Transform surface,Vector2 size,Func<int,bool> bindRow=null,int poolSlot=0,int poolRows=0)
        {
            var card=new Card{Surface=surface,At=surface.localPosition,HalfSize=(horizontal?size.x:size.y)*.5f,
                BindRow=bindRow,PoolSlot=poolSlot,PoolRows=poolRows,Renderers=surface.GetComponentsInChildren<Renderer>(true)};
            cards.Add(card);Place(card);
        }

        public void Drag(float metres)
        {Move(Mathf.Clamp(offset+Mathf.Clamp(metres,-.4f,.4f),0,lastRow*pitch));}

        public void GoToRow(int row){Move(Mathf.Clamp(row,0,lastRow)*pitch);}

        public void Snap()
        {
            int row=pitch>0?Mathf.Clamp(Mathf.RoundToInt(offset/pitch),0,lastRow):0;
            Move(row*pitch);settle(row);
        }

        void Move(float next)
        {
            if(next==offset)return;
            offset=next;foreach(var card in cards)Place(card);
            if(moved!=null)moved(Fraction);
        }

        void Place(Card card)
        {
            var at=card.At;
            int row=0;
            if(card.BindRow!=null)
            {
                int first=Mathf.FloorToInt(offset/pitch);
                row=first+(card.PoolSlot-first%card.PoolRows+card.PoolRows)%card.PoolRows;
                at.y-=(row-card.PoolSlot)*pitch;
            }
            if(horizontal)at.x-=offset;else at.y+=offset;
            float min=horizontal?bounds.xMin:bounds.yMin,max=horizontal?bounds.xMax:bounds.yMax;
            float center=horizontal?at.x:at.y;
            bool visible=center+card.HalfSize>min&&center-card.HalfSize<max;
            if(visible&&card.BindRow!=null)
            {
                if(card.BoundRow!=row){card.BoundRow=row;card.HasItem=card.BindRow(row);}
                visible=card.HasItem;
            }
            card.Surface.gameObject.SetActive(visible);
            if(!visible)return;
            card.Surface.localPosition=at;
            foreach(var renderer in card.Renderers)
            {
                var objectToPanel=panel.worldToLocalMatrix*renderer.transform.localToWorldMatrix;
                renderer.GetPropertyBlock(block);
                block.SetVector(ClipAxis,objectToPanel.GetRow(horizontal?0:1));
                block.SetVector(ClipBounds,new Vector4(min,max,1,0));
                renderer.SetPropertyBlock(block);
            }
        }
    }
}
#endif
