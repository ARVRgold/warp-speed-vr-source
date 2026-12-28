#if UNITY_6000_0_OR_NEWER
using System.Collections;
using UnityEngine;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Explosives;
namespace Ashfall.Integration.Playable.Vehicles
{
    public sealed partial class R25ArmourPresentation:MonoBehaviour
    {
        Transform hull,turret,gunPivot,flash,smoke;Transform[] treads=new Transform[2];float treadTravel;Transform[] wheels=new Transform[12];UI.Zine.ZineTag reload;
        Material paint,turretPaint,dark,edge,glow,accent;Renderer accentHull,accentTurret;R24ItemAudio bank;AudioSource gun;R26VehicleAudio vaudio;R26VehicleWreck wreck;MaterialPropertyBlock accentBlock;
        double fired;float shotTime,tankGunYaw;bool occupied,seen;
        static Material Surface(Color c,bool luminous=false){return R25ItemArtGeometry.Surface(c,.45f,.32f,luminous);}
        Transform mountHandles;
        Vector3 previousMotionPosition;bool haveMotionPosition;
        public float SignedForwardSpeed {get;private set;}
        // Shared by local and remote presentation: never trust the caller's unsigned speed.
        public float SampleSignedForwardSpeed(Vector3 at,float yaw,float deltaTime)
        {
            Vector3 displacement=at-previousMotionPosition;previousMotionPosition=at;
            SignedForwardSpeed=haveMotionPosition&&deltaTime>0&&deltaTime<=.5f&&displacement.sqrMagnitude<=25
                ?Vector3.Dot(displacement,Quaternion.Euler(0,yaw,0)*Vector3.forward)/deltaTime:0;
            haveMotionPosition=true;return SignedForwardSpeed;
        }
        public void Initialize()
        {
            paint=SpeedRidePaint.Coat(new Material(Shader.Find("Sprites/Default")),2);turretPaint=SpeedRidePaint.Coat(new Material(Shader.Find("Sprites/Default")),3);SpeedRidePaint.Inks(paint,3);SpeedRidePaint.Inks(turretPaint,3);dark=Surface(new Color(.025f,.035f,.04f));edge=Surface(new Color(.17f,.14f,.18f));glow=Surface(new Color(.224f,.776f,.722f),true);
            accent=Surface(new Color(1,.416f,.169f));
            hull=new GameObject("Planted hull").transform;hull.SetParent(transform,false);

            var trim=new R25VehicleMesh();
            for(int side=-1;side<=1;side+=2){
                trim.Plate(new Vector3(side*1.12f,.22f,0),new Vector3(.24f,.12f,4.25f),Quaternion.identity);
                trim.Tube(new[]{new Vector3(side*.59f,.34f,-.91f),new Vector3(side*.59f,.45f,-1.00f),new Vector3(side*.59f,.45f,-1.30f),new Vector3(side*.59f,.34f,-1.39f)},.025f);
                var track=new R25VehicleMesh();track.Loft(new Vector3(side*1.13f,-.12f,0),Quaternion.identity,new[]{-2.1f,-1.8f,1.8f,2.1f},new[]{.16f,.24f,.24f,.16f},new[]{.18f,.40f,.40f,.18f},4);track.Attach(hull,"Continuous track recess",dark);
                for(int i=0;i<6;i++){
                    var wheel=new R25VehicleMesh();wheel.Paint=SpeedRidePaint.Second;wheel.Loft(Vector3.zero,Quaternion.Euler(0,90,0),new[]{-.09f,.09f},new[]{.27f,.27f},new[]{.27f,.27f},2,12);
                    var w=wheel.Attach(hull,"Road wheel",paint).transform;w.localPosition=new Vector3(side*1.36f,-.15f,-1.55f+i*.62f);wheels[(side== -1?0:6)+i]=w;
                }
                for(int i=0;i<3;i++){
                    var armour=new R25VehicleMesh();armour.Paint=i==1?SpeedRidePaint.Bone:SpeedRidePaint.Second;armour.Plate(new Vector3(side*1.36f,.10f,-1.3f+i*1.15f),new Vector3(.12f,.38f,.93f),Quaternion.Euler(0,0,side*-12));armour.Attach(hull,"Segmented track armour",paint);
                }
                var shoes=new R25VehicleMesh();for(int i=0;i<18;i++)shoes.Plate(new Vector3(side*1.15f,.3f,-1.88f+i*.22f),new Vector3(.45f,.055f,.11f),Quaternion.identity);treads[side<0?0:1]=shoes.Attach(hull,"Scrolling tread shoes",edge).transform;
            }
            trim.Attach(hull,"Chamfered fenders tread shoes and grab rails",edge);
            turret=new GameObject("Tank turret").transform;turret.SetParent(hull,false);turret.localPosition=new Vector3(0,.45f,0);

            gunPivot=new GameObject("Elevating gun").transform;gunPivot.SetParent(turret,false);gunPivot.localPosition=new Vector3(0,R25VehicleKinds.TankMuzzleHeight-turret.localPosition.y,R25VehicleKinds.TankPivotForward);
            BuildGunCarriage();
            var bore=new R25VehicleMesh();bore.Plate(Vector3.forward*R25VehicleKinds.TankBarrelLength,new Vector3(.17f,.09f,.015f),Quaternion.identity);bore.Attach(gunPivot,"Black recessed muzzle",dark);


            var wear=new R25VehicleMesh();
            for(int side=-1;side<=1;side+=2){wear.Tube(new[]{new Vector3(side*.76f,.19f,2.02f),new Vector3(side*1.05f,.38f,1.3f),new Vector3(side*1.05f,.38f,.7f)},.012f,4);}
            wear.Attach(hull,"Worn glacis corners",edge);
            var hubs=new R25VehicleMesh();for(int side=-1;side<=1;side+=2)for(int j=0;j<6;j++)hubs.Loft(new Vector3(side*1.46f,-.15f,-1.55f+j*.62f),Quaternion.Euler(0,90,0),new[]{-.01f,.01f},new[]{.14f,.14f},new[]{.14f,.14f},2,10);hubs.Attach(hull,"Recessed road wheel hubs",dark);
            var stow=new R25VehicleMesh();
            for(int side=-1;side<=1;side+=2){stow.Plate(new Vector3(side*.65f,.42f,-1.42f),new Vector3(.48f,.28f,.60f),Quaternion.identity);}
            stow.Attach(hull,"Rear deck stowage boxes",dark);
            var cable=new R25VehicleMesh();cable.Tube(new[]{new Vector3(-.8f,.40f,-1.6f),new Vector3(-.65f,.45f,-1.85f),new Vector3(0,.46f,-1.95f),new Vector3(.65f,.45f,-1.85f),new Vector3(.8f,.4f,-1.6f)},.025f);cable.Attach(hull,"Deck tow cable",edge);

            var launchers=new R25VehicleMesh();for(int side=-1;side<=1;side+=2)for(int j=0;j<3;j++)launchers.Loft(new Vector3(side*(.63f+j*.065f),.21f,.38f-j*.20f),Quaternion.Euler(-25,side*25,0),new[]{0f,.22f},new[]{.045f,.045f},new[]{.045f,.045f},2,8);
            launchers.Attach(turret,"Smoke launcher stubs",dark);

            var stripe=new R25VehicleMesh();stripe.Plate(new Vector3(-.48f,.397f,.25f),new Vector3(.12f,.018f,1.85f),Quaternion.identity);accentHull=stripe.Attach(hull,"Hull recognition stripe",accent).GetComponent<Renderer>();
            var flashes=new R25VehicleMesh();for(int side=-1;side<=1;side+=2)flashes.Plate(new Vector3(side*.78f,.03f,-.05f),new Vector3(.018f,.16f,.52f),Quaternion.Euler(0,side*8,0));accentTurret=flashes.Attach(turret,"Turret flank accents",accent).GetComponent<Renderer>();
            var lights=new R25VehicleMesh();for(int s=-1;s<=1;s+=2)lights.Plate(new Vector3(s*.8f,.1f,1.93f),new Vector3(.2f,.08f,.05f),Quaternion.identity);lights.Attach(hull,"Running lights",glow);
            var flare=new R25VehicleMesh();flare.Loft(Vector3.zero,Quaternion.identity,new[]{0f,.25f,.65f},new[]{.04f,.22f,.01f},new[]{.04f,.22f,.01f},2);flash=flare.Attach(gunPivot,"Gun flash",glow).transform;flash.localPosition=Vector3.forward*R25VehicleKinds.TankBarrelLength;flash.gameObject.SetActive(false);
            var fumes=new R25VehicleMesh();fumes.Loft(Vector3.zero,Quaternion.Euler(90,0,0),new[]{0f,.3f,.8f},new[]{.08f,.22f,.35f},new[]{.08f,.22f,.35f},2);smoke=fumes.Attach(hull,"Low hull health fumes",dark).transform;smoke.localPosition=new Vector3(.7f,.5f,-1.5f);
            reload=UI.Zine.ZineTag.Create(turret,new Vector3(.55f,.40f,.75f),"HOLD GRIP");
            bank=new R24ItemAudio();gun=bank.Voice(transform,"Main gun",-12,100);R26VehicleAudio.RunDetached(Load());vaudio=R26VehicleAudio.Attach(gameObject,"tank");wreck=R26VehicleWreck.Attach(gameObject);accentBlock=new MaterialPropertyBlock();
            mountHandles=R25VehicleMountPresentation.Create(transform,"tank",glow);
        }
        public bool Wrecked{get{return wreck!=null&&wreck.Wrecked;}}
        public string AudioReport{get{return vaudio==null?"none":vaudio.Report();}}
        // Runs on the persistent audio runner: a view that hides itself must not kill its own clip load (the r19 silent-remote-vehicle cause).
        IEnumerator Load(){foreach(string name in new[]{"fire","reload"})yield return bank.LoadOptional(name,"Expansion/Audio/tank/"+name+".wav");}
        public void SetGunPitch(float pitch){PoseGunCarriage(pitch);}
        public void Show(Vector3 at,float yaw,float turretYaw,float speed,float health,double firedAt,bool mounted,bool visible,int team)
        {
            // r20: a destroyed tank stays as a wreck until the host respawns it.
            gameObject.SetActive(visible);if(!visible){bank.Stop();return;}
            bool wrecked=health<=0;wreck.Set(wrecked);vaudio.Drive(mounted,0,!wrecked);
            mountHandles.gameObject.SetActive(!mounted&&!wrecked);
            transform.SetPositionAndRotation(at,Quaternion.Euler(0,yaw,0));
            tankGunYaw=turretYaw;
            var turretForward=R26VehicleArmour.TankTurretForward(turretYaw,ChassisUp);
            turret.rotation=Quaternion.LookRotation(new Vector3(turretForward.X,turretForward.Y,turretForward.Z),hull.up);
            if(!seen){seen=true;fired=firedAt;shotTime=Time.unscaledTime-R25VehicleKinds.TankReloadSeconds;}
            if(firedAt>fired){fired=firedAt;shotTime=Time.unscaledTime;bank.Play(gun,"fire");}
            float age=Time.unscaledTime-shotTime;flash.gameObject.SetActive(fired>0&&age<.12f);
            float signedSpeed=SampleSignedForwardSpeed(at,yaw,Time.unscaledDeltaTime);
            treadTravel=Mathf.Repeat(treadTravel+signedSpeed*Time.unscaledDeltaTime,.22f);foreach(var tread in treads)tread.localPosition=Vector3.forward*treadTravel;
            foreach(var wheel in wheels)wheel.localRotation*=Quaternion.Euler(signedSpeed*Time.unscaledDeltaTime*100,0,0);
            smoke.gameObject.SetActive(health<540);smoke.localScale=Vector3.one*(1+Mathf.Sin(Time.unscaledTime*3)*.12f);
            reload.gameObject.SetActive(!wrecked);reload.Say(!mounted?"HOLD GRIP":fired>0&&age<R25VehicleKinds.TankReloadSeconds?"RELOAD "+(R25VehicleKinds.TankReloadSeconds-age).ToString("F1"):"LOADED");
            if(occupied&&!mounted)bank.Stop();occupied=mounted;
            if(!wrecked){accentBlock.SetColor("_BaseColor",team<0?new Color(1,.416f,.169f):Color.HSVToRGB((team*.27f)%1,.65f,.65f));accentHull.SetPropertyBlock(accentBlock);accentTurret.SetPropertyBlock(accentBlock);}

        }
        void OnDisable(){haveMotionPosition=false;SignedForwardSpeed=0;if(bank!=null)bank.Stop();}
        void OnDestroy(){if(bank!=null)bank.Dispose();foreach(var f in GetComponentsInChildren<MeshFilter>(true))Destroy(f.sharedMesh);foreach(var m in new[]{paint,turretPaint,dark,edge,glow,accent})if(m!=null)Destroy(m);}
    }
}
#endif
