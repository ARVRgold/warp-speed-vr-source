#if UNITY_6000_0_OR_NEWER
using System;using System.Collections;using System.Collections.Generic;using Ashfall.Integration.Playable.Speed.Pit;using UnityEngine;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    /// <summary>A thrown shirt or record as you see it, whoever flies it.</summary>
    internal sealed class R33StageView{internal string Kind;internal Transform Body;internal Vector3 Was;internal float Spin;}
    // What SHIRT CANNON and RECORD SLINGER look like in the air, in a wall and on somebody's head.
    internal sealed partial class R33StageKit
    {
        internal const string Roll="shirtroll",Hat="shirthat",Disc="recorddisc";static readonly string[] Arts={Roll,Hat,Disc};
        static readonly Color Vinyl=new Color(.62f,.42f,1f),Cotton=new Color(1f,.62f,.86f);
        R23Visuals visuals;Transform shelf;readonly Dictionary<string,Transform> arts=new Dictionary<string,Transform>(StringComparer.Ordinal);
        sealed class Rest{internal Transform Body;internal Vector3 At,Way;internal Quaternion Turn;internal float Born,Life;internal bool Slides;}
        sealed class Worn{internal Transform Body,Head;internal string Key;internal float Born,Until,Size;}
        sealed class Loose{internal Transform Body;internal Vector3 V;internal float Born,Size;}
        readonly List<Rest> rests=new List<Rest>();readonly List<Worn> worn=new List<Worn>();readonly List<Loose> loose=new List<Loose>();
        /// <summary>Tests: records in walls, heads under a shirt, and whether our own head is.</summary>
        internal int Stuck{get{return rests.Count;}}internal Vector3 StuckAt{get{return rests.Count==0?Vector3.zero:rests[rests.Count-1].At;}}internal int Heads{get{return worn.Count;}}internal bool Blind{get{return own!=null;}}internal int Swipes{get;private set;}internal int Pictures{get{return arts.Count;}}internal int Plain{get;private set;}
        IEnumerator LoadArts()
        {
            visuals=new R23Visuals{SkinRegistration=false};shelf=new GameObject("Stage throws").transform;shelf.SetParent(transform,false);shelf.gameObject.SetActive(false);
            foreach(string name in Arts){var t=new GameObject(name).transform;t.SetParent(shelf,false);yield return visuals.Load(name,t);arts[name]=t;}
            visuals.ReleaseLoadedBytes();
        }
        Transform Copy(string name,Transform parent)
        {
            var go=new GameObject("Stage "+name);go.transform.SetParent(parent,false);Transform art;
            if(arts.TryGetValue(name,out art)){for(int i=0;i<art.childCount;i++)Instantiate(art.GetChild(i).gameObject,go.transform,false);return go.transform;}
            // Before the pictures are there: a plain body of the right size.
            Plain++;var plain=GameObject.CreatePrimitive(name==Disc?PrimitiveType.Cylinder:PrimitiveType.Sphere);DestroyImmediate(plain.GetComponent<Collider>());plain.transform.SetParent(go.transform,false);plain.transform.localScale=name==Disc?new Vector3(.32f,.008f,.32f):name==Roll?Vector3.one*.18f:Vector3.one*.42f;if(name==Disc)plain.transform.localRotation=Quaternion.Euler(90,0,0);return go.transform;
        }
        // ---- in the air
        internal R33StageView Throw(string kind,Vector3 at,Vector3 v){var view=new R33StageView{Kind=kind,Body=Copy(kind==R33StageRound.Shirt?Roll:Disc,transform),Was=at};Fly(view,at,v,0);return view;}
        internal void Fly(R33StageView view,Vector3 at,Vector3 v,float dt)
        {
            if(view==null||view.Body==null||v.sqrMagnitude<1e-6f)return;var way=v.normalized;view.Spin+=dt;view.Body.position=at;
            if(view.Kind==R33StageRound.Shirt)view.Body.rotation=Quaternion.LookRotation(way)*Quaternion.Euler(view.Spin*620,0,0);
            else{var face=Vector3.ProjectOnPlane(Vector3.up,way);face=(face.sqrMagnitude<.01f?Vector3.Cross(way,Vector3.right):face).normalized;view.Body.rotation=Quaternion.LookRotation((face*.8f-way*.6f).normalized,way)*Quaternion.Euler(0,0,view.Spin*-1500);}
            if(fx==null)return;if((at-view.Was).sqrMagnitude<.09f)return;
            if(view.Kind==R33StageRound.Shirt)fx.Burst(PitBit.Puff,view.Was,1,.3f,.13f,.35f,new Color(1,1,1,.8f),0);else{fx.Line(at-way*.1f,view.Was,.13f,.22f,Vinyl);fx.Line(at-way*.1f,view.Was,.05f,.30f,Sky);}view.Was=at;
        }
        internal void Drop(R33StageView view){if(view!=null&&view.Body!=null)Destroy(view.Body.gameObject);}
        /// <summary>Leaves the barrel: a cough of air and lint, or a hiss off the platter.</summary>
        internal void Muzzle(string kind,Vector3 at,Vector3 way)
        {
            if(fx==null)return;
            if(kind==R33StageRound.Shirt){fx.Burst(PitBit.Puff,at+way*.1f,6,1.7f,.17f,.32f,new Color(1,1,1,.85f),0,way*5);fx.Burst(PitBit.Fluff,at,5,2.4f,.07f,.7f,Cotton,2,way*3);}
            else fx.Sparks(at,way,6,Sky,4);
        }
        internal void Bounce(Vector3 at,bool batted)
        {
            if(batted){Play("axe_hit",at,1,60,1.25f);Play("record_bounce",at,.8f,60,1.2f);if(fx!=null){fx.Hit(at,.6f,Lemon);fx.Sparks(at,Vector3.up,10,Color.white,7);}return;}
            Play("record_bounce",at,.8f,45);if(fx!=null){fx.Pop(PitBit.Star,at,.12f,.42f,.14f,Lemon);fx.Sparks(at,Vector3.up,6,Vinyl,5);}
        }
        /// <summary>The end in a wall: a record stays and hums for a while, a shirt opens up and slides down.</summary>
        internal void Land(R33StageView view,Vector3 at,Vector3 v)
        {
            string kind=view.Kind;Drop(view);var way=v.sqrMagnitude>1e-6f?v.normalized:Vector3.down;if(rests.Count>=14){Destroy(rests[0].Body.gameObject);rests.RemoveAt(0);}
            if(kind==R33StageRound.Shirt)
            {
                Play("shirtgun_burst",at,.75f,40);var flat=Vector3.ProjectOnPlane(-way,Vector3.up);bool floor=way.y<-.72f;var body=Copy(Hat,transform);body.localScale=new Vector3(1,1,floor?1:.34f);var turn=Quaternion.LookRotation(flat.sqrMagnitude>.01f?flat.normalized:Vector3.forward);
                rests.Add(new Rest{Body=body,At=at-way*(floor?.02f:.07f),Turn=floor?turn*Quaternion.Euler(-82,0,0):turn,Born=Time.time,Life=1.4f,Slides=!floor});if(fx!=null){fx.Burst(PitBit.Puff,at,6,1.6f,.2f,.4f,Color.white,0);fx.Confetti(at,10,3);}
            }
            else
            {
                Play("record_hit",at,.7f,40,.85f);var side=Vector3.Cross(way,Vector3.up);side=side.sqrMagnitude<.01f?Vector3.right:side.normalized;var body=Copy(Disc,transform);var face=Quaternion.AngleAxis(24,way)*Vector3.Cross(side,way).normalized;
                rests.Add(new Rest{Body=body,At=at-way*.07f,Way=side,Turn=Quaternion.LookRotation(face,way),Born=Time.time,Life=5});if(fx!=null){fx.Sparks(at,-way,8,Lemon,5);fx.Pop(PitBit.Star,at-way*.05f,.1f,.36f,.12f,Color.white);}
            }
        }
        internal void Strike(string kind,Vector3 at,Vector3 v,int bounces)
        {
            if(kind==R33StageRound.Shirt){Play("shirtgun_burst",at,1,50);if(fx!=null){fx.Hit(at,.55f,Cotton);fx.Confetti(at,14,3.6f);fx.Burst(PitBit.Fluff,at,8,2.6f,.08f,.8f,Cotton,2);}return;}
            Play("record_hit",at,1,55);if(fx!=null){fx.Hit(at,.42f+.12f*bounces,bounces==0?Vinyl:bounces==1?Sky:Lemon);fx.Sparks(at,-v.normalized,8,Vinyl,6);for(int i=0;i<bounces;i++)fx.Burst(PitBit.Note,at+Vector3.up*.1f,2,1.4f,.2f,.8f,Sky,-1);}
        }
        // ---- on a head
        /// <summary>Somebody else walks around under a shirt.</summary>
        internal void Dress(string key,Transform head,float seconds,float size=1.12f)
        {
            if(head==null)return;foreach(var w in worn)if(w.Key==key){w.Until=Mathf.Max(w.Until,Time.time+seconds);return;}if(worn.Count>=16)return;
            worn.Add(new Worn{Body=Copy(Hat,transform),Head=head,Key=key,Born=Time.time,Until=Time.time+seconds,Size=size});
        }
        internal bool Dressed(string key){foreach(var w in worn)if(w.Key==key)return true;return false;}
        Transform own;float ownUntil=-99,ownBorn;readonly Vector3[] handWas=new Vector3[2];bool handsKnown;const float OwnSize=1.3f;
        /// <summary>Over our own eyes, never longer than WearSeconds from now. The hem leaves the floor in sight; a hand across the face takes it off.</summary>
        internal void Cover(float seconds)
        {
            seconds=Mathf.Clamp(seconds,0,R33StageRound.WearSeconds);if(seconds<=0||owner.StageHead==null)return;var eye=owner.StageHead.transform;Play("shirtgun_burst",eye.position+eye.forward*.2f,.7f,10);
            if(own!=null||Time.unscaledTime<ownUntil+R33StageRound.Rest)return; // two cannons cannot keep you in the dark
            own=Copy(Hat,transform);ownBorn=Time.unscaledTime;ownUntil=ownBorn+seconds;handsKnown=false;PlaceOwn(1);
        }
        void PlaceOwn(float follow){var eye=owner.StageHead.transform;float fall=Mathf.Clamp01((Time.unscaledTime-ownBorn)/.09f);own.position=eye.position+Vector3.up*((1-fall)*.34f)+eye.rotation*new Vector3(0,.035f,.0f);own.rotation=Quaternion.Slerp(own.rotation,eye.rotation,follow);own.localScale=Vector3.one*OwnSize;}
        internal void Uncover(Vector3 way){if(own==null)return;loose.Add(new Loose{Body=own,V=way,Born=Time.time,Size=OwnSize});own=null;}
        void WatchOwn()
        {
            var eye=owner.StageHead.transform;float dt=Mathf.Max(Time.unscaledDeltaTime,1e-4f);PlaceOwn(1-Mathf.Exp(-22*dt));if(Time.unscaledTime>=ownUntil){Uncover(Vector3.down*1.2f+eye.forward*.6f);return;}
            for(int i=0;i<2;i++)
            {
                var hand=owner.StageHand(i);if(hand==null)continue;var at=Quaternion.Inverse(eye.rotation)*(hand.position-eye.position);var v=(at-handWas[i])/dt;handWas[i]=at;if(!handsKnown||Time.unscaledTime-ownBorn<.12f)continue;
                if(at.magnitude<.40f&&at.z>-.12f&&v.magnitude>.9f&&v.magnitude<30){Swipes++;owner.StagePulse(i,.6f,.08f);Play("axe_swing",eye.position,.45f,8,1.5f);Uncover(eye.rotation*Vector3.ClampMagnitude(v*1.4f,5)+Vector3.up*.8f);return;}
            }
            handsKnown=true;
        }
        // ---- every frame
        void StepThrows()
        {
            float now=Time.time,dt=Mathf.Min(Time.deltaTime,.05f);owner.TurnPlatter(dt);if(own!=null){if(owner.StageHead==null)Uncover(Vector3.down);else WatchOwn();}
            for(int i=rests.Count-1;i>=0;i--)
            {
                var r=rests[i];float age=now-r.Born;if(age>r.Life||r.Body==null){if(r.Body!=null)Destroy(r.Body.gameObject);rests.RemoveAt(i);continue;}float left=r.Life-age,small=Mathf.Clamp01(left/.25f);
                if(r.Way==Vector3.zero){float open=Mathf.Clamp01(age/.1f);r.Body.position=r.At+(r.Slides?Vector3.down*(.55f*age*age):Vector3.zero);r.Body.rotation=r.Turn;r.Body.localScale=new Vector3(open,open,r.Slides?.34f:open)*Mathf.Max(.02f,small);}
                else{r.Body.position=r.At;r.Body.rotation=Quaternion.AngleAxis(Mathf.Sin(age*58)*16*Mathf.Exp(-age*5),r.Way)*r.Turn;r.Body.localScale=Vector3.one*Mathf.Max(.02f,small);}
            }
            for(int i=worn.Count-1;i>=0;i--)
            {
                var w=worn[i];if(w.Head==null||!w.Head.gameObject.activeInHierarchy){Destroy(w.Body.gameObject);worn.RemoveAt(i);continue;}float fall=Mathf.Clamp01((now-w.Born)/.1f);w.Body.position=w.Head.position+Vector3.up*(.05f+(1-fall)*.3f);w.Body.rotation=w.Head.rotation*Quaternion.Euler(4*Mathf.Sin(now*21),0,7*Mathf.Sin(now*17));w.Body.localScale=Vector3.one*w.Size;
                if(now>=w.Until){loose.Add(new Loose{Body=w.Body,V=Vector3.up*1.5f-w.Head.forward*1.5f,Born=now,Size=w.Size});worn.RemoveAt(i);}
            }
            for(int i=loose.Count-1;i>=0;i--){var l=loose[i];float age=now-l.Born;if(age>.6f||l.Body==null){if(l.Body!=null)Destroy(l.Body.gameObject);loose.RemoveAt(i);continue;}l.V+=Vector3.down*9*dt;l.Body.position+=l.V*dt;l.Body.Rotate(260*dt,140*dt,0,Space.Self);l.Body.localScale=Vector3.one*(l.Size*(1-age/.6f*.7f));}
            Vector3 low,tip;if(owner.PitBlade(out low,out tip)&&owner.StageHead!=null){var at=tip-owner.StageHead.transform.position;bladeSpeed=bladeKnown?(at-bladeWas).magnitude/Mathf.Max(Time.deltaTime,1e-4f):0;bladeWas=at;bladeKnown=true;}else{bladeKnown=false;bladeSpeed=0;}
        }
        Vector3 bladeWas;bool bladeKnown;float bladeSpeed;
        /// <summary>Alone: does our own blade meet a record that goes from a to b in this step?</summary>
        internal bool Bats(Vector3 a,Vector3 b){Vector3 low,tip;return bladeSpeed>=R33StageRound.BatSpeed&&owner.PitBlade(out low,out tip)&&R33StageRound.Apart(F(low),F(tip),F(a),F(b))<=R33StageRound.BatReach;}
        static Ashfall.Core.Float3 F(Vector3 v){return new Ashfall.Core.Float3(v.x,v.y,v.z);}
        internal void ForgetThrows(){if(own!=null){Destroy(own.gameObject);own=null;}foreach(var r in rests)if(r.Body!=null)Destroy(r.Body.gameObject);foreach(var w in worn)if(w.Body!=null)Destroy(w.Body.gameObject);foreach(var l in loose)if(l.Body!=null)Destroy(l.Body.gameObject);rests.Clear();worn.Clear();loose.Clear();}
    }
}
#endif
