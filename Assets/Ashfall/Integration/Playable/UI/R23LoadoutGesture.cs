using System;

namespace Ashfall.Integration.Playable.UI
{
    public enum R23LoadoutAction { Equip, Drop }
    public sealed class R23LoadoutIntent
    {
        public readonly string Id;
        public readonly int Hand;
        public readonly R23LoadoutAction Action;
        internal R23LoadoutIntent(string id,int hand,R23LoadoutAction action){Id=id;Hand=hand;Action=action;}
    }
    // User requested release activation and press-drag scrolling. Capture the
    // original identity, cancel clicks after a drag, and retain neutral admission.
    public sealed class R23LoadoutGesture
    {
        // Generous 4.2 cm slop prevents small VR trigger-squeeze wobble from turning catalog clicks into scrolls.
        public const float DragSlop=.042f;
        // 0.2.0 PLAN step 10 (audit: a trigger release threw the item away). With ThrowDrops (the backpack), a trigger or grip
        // tap takes the card (Equip); Drop only comes from a grip press whose laser is then pulled off the case and released
        // there ("grip takes, throw drops"). Pulled back onto the case first, it is an ordinary drag (cancelled). Pickers keep
        // the old mapping (they ignore the action).
        public bool ThrowDrops;
        sealed class HandState {public bool Armed,Trigger,Grip,Pending,GripOwner,Dragged,Cancelled,CanScroll,HavePoint,Thrown;public string Id;public float StartX,StartY,LastY;}
        readonly HandState[] hands={new HandState(),new HandState()};
        public void Reset(){for(int i=0;i<2;i++)hands[i]=new HandState();}
        public void CancelPendingClicks(){foreach(var hand in hands)if(hand.Pending)hand.Cancelled=true;}
        public R23LoadoutIntent Sample(int hand,string hoveredId,bool trigger,bool grip,bool tracked,bool loadoutOpen)
        {float unused;return Sample(hand,hoveredId,trigger,grip,tracked,loadoutOpen,0,0,true,false,out unused);}
        public R23LoadoutIntent Sample(int hand,string hoveredId,bool trigger,bool grip,bool tracked,bool loadoutOpen,float x,float y,bool pointerValid,bool canScroll,out float scrollMetres)
        {
            if(hand<0||hand>1)throw new ArgumentOutOfRangeException("hand");
            scrollMetres=0;var state=hands[hand];
            if(!tracked||!loadoutOpen){hands[hand]=new HandState();return null;}
            pointerValid=pointerValid&&!float.IsNaN(x)&&!float.IsInfinity(x)&&!float.IsNaN(y)&&!float.IsInfinity(y);
            if(!state.Armed)
            {
                if(!trigger&&!grip)state.Armed=true;
                state.Trigger=trigger;state.Grip=grip;return null;
            }
            bool gripPress=grip&&!state.Grip,triggerPress=trigger&&!state.Trigger;
            state.Trigger=trigger;state.Grip=grip;
            if(!state.Pending)
            {
                if(!gripPress&&!triggerPress)return null;
                state.Pending=true;state.GripOwner=gripPress;state.Id=hoveredId;state.CanScroll=canScroll&&pointerValid;
                state.Cancelled=!pointerValid;state.Dragged=false;state.Thrown=false;state.HavePoint=pointerValid;state.StartX=x;state.StartY=state.LastY=y;return null;
            }
            bool ownerHeld=state.GripOwner?grip:trigger;
            if(pointerValid)
            {
                float dx=x-state.StartX,dy=y-state.StartY;
                if(!state.Dragged&&dx*dx+dy*dy>=DragSlop*DragSlop){state.Dragged=true;if(state.CanScroll&&state.HavePoint)scrollMetres=dy;}
                else if(state.Dragged&&state.CanScroll&&state.HavePoint)scrollMetres=y-state.LastY;
                state.LastY=y;state.HavePoint=true;state.Thrown=false;
            }
            else{if(ThrowDrops&&state.GripOwner&&(state.HavePoint||state.Thrown)&&!state.Cancelled&&state.Id!=null)state.Thrown=true;else state.Cancelled=true;state.HavePoint=false;} // stays thrown over many off-case frames (smoke 18:47: the 2nd off-case sample cancelled it)
            if(ownerHeld)return null;
            var intent=ThrowDrops&&state.Thrown&&!state.Cancelled?new R23LoadoutIntent(state.Id,hand,R23LoadoutAction.Drop)
                :!state.Cancelled&&!state.Dragged&&state.Id!=null&&hoveredId==state.Id?new R23LoadoutIntent(state.Id,hand,state.GripOwner||ThrowDrops?R23LoadoutAction.Equip:R23LoadoutAction.Drop):null;
            state.Pending=false;state.Armed=!trigger&&!grip;return intent;
        }
    }
}
