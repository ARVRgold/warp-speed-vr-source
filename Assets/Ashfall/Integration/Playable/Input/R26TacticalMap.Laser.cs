#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.UI.Zine;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Input
{
    // 0.2.1 (v021 assignment 2): v0.1.0 interaction restored. A press on the board presses the voice chip under the dot and
    // nothing else (the 0.2.0 pin drop from the sheet is gone); the board still keeps that trigger from the gun.
    // TACMAP-LASER (r23.1). While the board is open, a ray from the dominant hand's gun muzzle (or its controller aim when unarmed,
    // R23PlayableLoop.TryReadMapLaserRay) that meets the board shows the menu laser (R23VrUI's look: a 2 mm to 1 mm ember line; the
    // dot is 6 mm instead of the menu's 14 mm so it doesn't hide the 17 mm mic icon it points at) and owns that hand's trigger: a trigger press presses the mic button under the dot, and the trigger never reaches
    // the gun, grenade or consumable in that hand. A press that starts on the board keeps the trigger until it is released, even if
    // the ray slides off or the board closes, so the release can't fire either. A trigger already held when the ray arrives (firing)
    // is cut but presses nothing until it is released and pressed again.
    public sealed partial class R24TacticalMap
    {
        LineRenderer laserBeam;Transform laserDot;Material laserMaterial;Mesh laserDotMesh;bool laserRegistered;
        int laserHover=-1,laserHand=1;bool laserHeld,laserLatched;
        static readonly Color LaserEmber=Hex(UI.R25Theme.Ember),LaserPink=ZineTheme.Pink;
        public bool LaserOnBoard {get;private set;}
        public bool LaserOwnsTrigger {get;private set;}
        public Vector3 LaserOrigin {get;private set;}
        public Vector3 LaserPoint {get;private set;}
        public int LaserHover {get{return laserHover;}}
        public int LaserPresses {get;private set;}
        public bool LaserVisible {get{return laserBeam!=null&&laserBeam.enabled;}}
        // Resting on the board with the trigger up, or holding a press that began there (not a trigger that was already held).
        public bool LaserGuardsTrigger {get{return laserLatched||LaserOnBoard&&!laserHeld;}}
        // 0.2.0 b3: the open map has this hand: the support hand holding it, or the laser hand while the laser is on the board (or a
        // press that began there). The menu pointer stands down for it, so the home-wall buttons behind the map take no press.
        public bool ClaimsHand(int hand){return Opened&&(hand!=laserHand||LaserOwnsTrigger);}
        // Call once per frame after Sample. Returns true when this frame's trigger on that hand belongs to the map.
        public bool StepLaser(Vector3 origin,Vector3 direction,float trigger,bool tracked,int hand)
        {
            bool pressed=trigger>.65f,released=trigger<.35f;laserHand=hand;
            if(released)laserLatched=false;
            Vector3 point=Vector3.zero;float px=0,py=0;bool on=Opened&&tracked&&LaserHit(origin,direction,out point,out px,out py);
            int hover=on?VoiceButtonAt(px,py):-1;if(hover!=laserHover){laserHover=hover;nextDraw=0;}
            if(on&&pressed&&!laserHeld)
            {
                laserLatched=true;
                if(hover>=0){PressVoiceButton(hover);LaserPresses++;ZineFeedback.Play(ZineCue.Press,hand);}
            }
            laserHeld=pressed||laserHeld&&!released;
            LaserOnBoard=on;LaserOwnsTrigger=on||laserLatched;
            if(on)PresentLaser(origin,point);else HideLaser();
            return LaserOwnsTrigger;
        }
        bool LaserHit(Vector3 origin,Vector3 direction,out Vector3 point,out float px,out float py)
        {
            point=Vector3.zero;px=py=0;if(board==null||sheet==null||!board.gameObject.activeInHierarchy||direction.sqrMagnitude<.000001f)return false;
            direction.Normalize();var normal=board.forward;float facing=Vector3.Dot(direction,normal);if(Mathf.Abs(facing)<.0001f)return false;
            float t=Vector3.Dot(board.position-origin,normal)/facing;if(t<0||t>4)return false;
            point=origin+direction*t;var local=sheet.InverseTransformPoint(point);px=local.x;py=local.y;
            // The sheet, or the tape strips hanging under it (their area also keeps the gun from firing).
            Vector2 half=sheetSize*.5f;float width=Mathf.Max(half.x,D(15f));
            if(Card!=CardStep.Closed&&cardRect.Contains(new Vector2(px,py)))return true;
            if(listRect.width>0&&px>=listRect.xMin-.01f&&px<=-sheetSize.x*.5f&&py>=listRect.yMin-.01f&&py<=listRect.yMax+.01f)return true;
            return px>=-width-.01f&&px<=width+.01f&&py<=half.y+.01f&&py>=stripsBottom-.01f;
        }
        int VoiceButtonAt(float px,float py)
        {
            for(int i=0;i<voiceButtons.Count;i++){var b=voiceButtons[i];if(px>=b.X&&px<=b.X+b.W&&py>=b.Y&&py<=b.Y+b.H)return i;}
            return -1;
        }
        void PresentLaser(Vector3 origin,Vector3 point)
        {
            EnsureLaser();LaserOrigin=origin;LaserPoint=point;
            laserBeam.SetPosition(0,origin);laserBeam.SetPosition(1,point);laserBeam.enabled=true;
            laserDot.SetPositionAndRotation(point-board.forward*(Card==CardStep.Closed?.004f:.011f),board.rotation);var tint=laserHover>=0?Color.white:LaserPink;
            if(!laserDot.gameObject.activeSelf)laserDot.gameObject.SetActive(true);
            if(laserDotColor!=tint){laserDotColor=tint;var c=laserDotMesh.colors;for(int i=0;i<c.Length;i++)c[i]=tint;laserDotMesh.colors=c;}
        }
        Color laserDotColor=Color.clear;
        void HideLaser()
        {
            LaserOnBoard=false;if(laserHover!=-1){laserHover=-1;nextDraw=0;}
            if(laserBeam!=null)laserBeam.enabled=false;if(laserDot!=null&&laserDot.gameObject.activeSelf)laserDot.gameObject.SetActive(false);
        }
        void EnsureLaser()
        {
            if(laserBeam!=null)return;
            laserMaterial=new Material(Resources.Load<Shader>("R23VrUi"));laserMaterial.renderQueue=4116;
            var beam=new GameObject("TACMAP map laser");beam.layer=5;beam.transform.SetParent(transform,false);laserBeam=beam.AddComponent<LineRenderer>();laserBeam.sortingOrder=SheetSortingOrder+1;laserBeam.sharedMaterial=laserMaterial;
            laserBeam.useWorldSpace=true;laserBeam.positionCount=2;laserBeam.startWidth=.002f;laserBeam.endWidth=.001f;laserBeam.startColor=laserBeam.endColor=LaserPink;laserBeam.sortingOrder=126;
            laserBeam.shadowCastingMode=ShadowCastingMode.Off;laserBeam.receiveShadows=false;laserBeam.enabled=false;
            laserDot=new GameObject("TACMAP map laser dot").transform;laserDot.gameObject.layer=5;laserDot.SetParent(transform,false);
            laserDotMesh=new Mesh{name="TACMAP map laser dot 6 mm"};var v=new Vector3[13];var c=new Color[13];var tri=new int[36];
            for(int i=0;i<12;i++){float a=i*Mathf.PI/6;v[i+1]=new Vector3(Mathf.Cos(a),Mathf.Sin(a),0)*.003f;tri[i*3]=0;tri[i*3+1]=1+(i+1)%12;tri[i*3+2]=1+i;}
            for(int i=0;i<13;i++)c[i]=LaserPink;laserDotColor=LaserPink;laserDotMesh.vertices=v;laserDotMesh.colors=c;laserDotMesh.triangles=tri;laserDotMesh.RecalculateBounds();
            laserDot.gameObject.AddComponent<MeshFilter>().sharedMesh=laserDotMesh;var r=laserDot.gameObject.AddComponent<MeshRenderer>();r.sortingOrder=SheetSortingOrder+1;r.sharedMaterial=laserMaterial;r.shadowCastingMode=ShadowCastingMode.Off;r.receiveShadows=false;
            laserDot.gameObject.SetActive(false);
            if(!laserRegistered){Application.onBeforeRender+=RefreshLaserPresentation;laserRegistered=true;}
        }
        // Late pose, like the menu pointer (R23PlayableLoop.RefreshMenuPointerPresentation): no input, only the drawn line and dot
        // follow the render-time gun or hand pose so the beam stays on the muzzle.
        [BeforeRenderOrder(1350)]
        void RefreshLaserPresentation()
        {
            if(laserBeam==null||!laserBeam.enabled||root==null||!Opened)return;
            Vector3 origin,direction,point;float px,py;
            if(!root.TryReadMapLaserRay(laserHand,out origin,out direction)||!LaserHit(origin,direction,out point,out px,out py))return;
            PresentLaser(origin,point);
        }
        void DestroyLaser()
        {
            if(laserRegistered){Application.onBeforeRender-=RefreshLaserPresentation;laserRegistered=false;}
            if(laserMaterial!=null)Destroy(laserMaterial);if(laserDotMesh!=null)Destroy(laserDotMesh);
        }
    }
}
#endif
