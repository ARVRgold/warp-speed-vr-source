#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.World
{
    // MAPFORGE: one generic, data-driven environment for forge maps (FORMAT.md section 5).
    // Sky = R25StyleSky gradient or R23ValleySky panorama; one directional sun with URP shadows;
    // flat/trilight ambient; exponential fog; a small pool of unshadowed accent lights that follows the camera.
    // Nothing global changes until SetActive(true); SetActive(false) restores every setting it touched.
    public sealed class R27ForgeEnvironment:IDisposable
    {
        struct PreviousLight{internal Light Light;internal bool Enabled;}
        sealed class SceneState
        {
            readonly Material sky;readonly Light sun;readonly AmbientMode mode;readonly Color ambient,skyColor,equator,ground,fogColor;readonly float ambientIntensity,fogDensity,fogStart,fogEnd,reflection;readonly bool fog;readonly FogMode fogMode;readonly SphericalHarmonicsL2 probe;
            internal SceneState(){sky=RenderSettings.skybox;sun=RenderSettings.sun;mode=RenderSettings.ambientMode;ambient=RenderSettings.ambientLight;skyColor=RenderSettings.ambientSkyColor;equator=RenderSettings.ambientEquatorColor;ground=RenderSettings.ambientGroundColor;ambientIntensity=RenderSettings.ambientIntensity;probe=RenderSettings.ambientProbe;fog=RenderSettings.fog;fogMode=RenderSettings.fogMode;fogColor=RenderSettings.fogColor;fogDensity=RenderSettings.fogDensity;fogStart=RenderSettings.fogStartDistance;fogEnd=RenderSettings.fogEndDistance;reflection=RenderSettings.reflectionIntensity;}
            internal void Restore(){RenderSettings.skybox=sky;RenderSettings.sun=sun;RenderSettings.ambientMode=mode;RenderSettings.ambientLight=ambient;RenderSettings.ambientSkyColor=skyColor;RenderSettings.ambientEquatorColor=equator;RenderSettings.ambientGroundColor=ground;RenderSettings.ambientIntensity=ambientIntensity;RenderSettings.ambientProbe=probe;RenderSettings.fog=fog;RenderSettings.fogMode=fogMode;RenderSettings.fogColor=fogColor;RenderSettings.fogDensity=fogDensity;RenderSettings.fogStartDistance=fogStart;RenderSettings.fogEndDistance=fogEnd;RenderSettings.reflectionIntensity=reflection;}
        }
        sealed class View{internal Camera Camera;internal CameraClearFlags Clear;internal Color Background;internal bool Saved;}

        readonly Transform root;readonly GameObject content;readonly R27ForgeEnvironmentData data;readonly Light sun;readonly Material sky;readonly Texture2D panorama;
        readonly Light[] pool;readonly int[] poolSites;readonly float[] poolDistances;readonly List<PreviousLight> previousLights=new List<PreviousLight>();readonly List<View> views=new List<View>();
        SceneState previous;bool active,disposed;float clock;
        public bool Active{get{return active;}}
        public Light Sun{get{return sun;}}
        public R27ForgeEnvironmentData Data{get{return data;}}
        public int PooledLightsLit{get{int n=0;foreach(var light in pool)if(light!=null&&light.enabled)n++;return n;}}
        public Vector3 ToSun{get{return -sun.transform.forward;}}
        public Color SkyZenith{get{return data.sky.zenith==null?FogColor:C(data.sky.zenith);}}
        public Color SkyHorizon{get{return data.sky.horizon==null?FogColor:C(data.sky.horizon);}}
        public Color SkyNadir{get{return data.sky.nadir==null?FogColor*.5f:C(data.sky.nadir);}}
        public Color SunColor{get{return C(data.sun.color);}}
        public float SunGlow{get{return data.sky.sunGlow;}}
        Color FogColor{get{return data.fog.color!=null&&data.fog.color.Length==3?C(data.fog.color):new Color(.6f,.7f,.8f);}}
        Color HazeColor{get{return data.sky.hazeColor!=null?C(data.sky.hazeColor):data.fog.enabled?FogColor:SkyHorizon;}}

        static Color C(float[] v){return new Color(v[0],v[1],v[2],1);}
        static Vector3 V(float[] v){return new Vector3(v[0],v[1],v[2]);}

        // decodedPanorama: an equirectangular image already decoded by the map loader (sRGB, row 0 = bottom), or null.
        public R27ForgeEnvironment(Transform mapRoot,R27ForgeEnvironmentData environment,Texture2D decodedPanorama)
        {
            if(mapRoot==null)throw new ArgumentNullException("mapRoot");if(environment==null)throw new ArgumentNullException("environment");
            root=mapRoot;data=environment;
            content=new GameObject("R27 forge environment");content.transform.SetParent(root,false);content.SetActive(false);
            var sunObject=new GameObject("Forge sun");sunObject.transform.SetParent(content.transform,false);
            float azimuth=data.sun.azimuth*Mathf.Deg2Rad,elevation=data.sun.elevation*Mathf.Deg2Rad;
            var toSun=new Vector3(Mathf.Sin(azimuth)*Mathf.Cos(elevation),Mathf.Sin(elevation),Mathf.Cos(azimuth)*Mathf.Cos(elevation));
            sunObject.transform.localRotation=Quaternion.LookRotation(-toSun,Mathf.Abs(toSun.y)>.99f?Vector3.forward:Vector3.up);
            sun=sunObject.AddComponent<Light>();sun.type=LightType.Directional;sun.color=C(data.sun.color);sun.intensity=data.sun.intensity*data.exposure;
            sun.shadows=data.sun.shadows?LightShadows.Hard:LightShadows.None;sun.shadowStrength=Mathf.Clamp01(data.sun.shadowStrength);sun.enabled=false;

            if(data.sky.mode=="panorama"&&decodedPanorama!=null)
            {
                var shader=Resources.Load<Shader>("R23ValleySky");
                if(shader!=null&&shader.isSupported)
                {
                    panorama=Linearize(decodedPanorama);
                    sky=new Material(shader);sky.name="Forge panorama sky";sky.SetTexture("_Panorama",panorama);sky.SetFloat("_Energy",data.sky.energy*data.exposure);
                    sky.SetColor("_FogColor",HazeColor);sky.SetFloat("_SkyFog",0);sky.SetFloat("_AtmosphereStrength",0);sky.SetFloat("_CloudStrength",0);
                    sky.SetFloat("_HorizonHaze",0);sky.SetFloat("_SunGlow",Mathf.Max(0,data.sky.sunGlow));sky.SetFloat("_SunRadius",Mathf.Clamp(data.sky.sunRadius,.1f,2));
                }
            }
            if(sky==null)
            {
                var shader=Resources.Load<Shader>("R25StyleSky");
                if(shader!=null&&shader.isSupported)
                {
                    sky=new Material(shader);sky.name="Forge gradient sky";float e=data.exposure;
                    sky.SetColor("_Zenith",SkyZenith*e);sky.SetColor("_Horizon",SkyHorizon*e);sky.SetColor("_Nadir",SkyNadir*e);
                    var haze=HazeColor*e;haze.a=1;sky.SetColor("_FallbackHaze",haze);sky.SetFloat("_HorizonHaze",Mathf.Clamp01(data.sky.horizonHaze));
                    sky.SetColor("_SunColor",C(data.sun.color));sky.SetFloat("_SunGlow",Mathf.Max(0,data.sky.sunGlow));sky.SetFloat("_SunRadius",Mathf.Clamp(data.sky.sunRadius,.1f,2));
                    sky.SetFloat("_CloudStrength",Mathf.Clamp01(data.sky.clouds));
                }
            }
            int count=Mathf.Min(data.lightPool.max,data.lights.Length);pool=new Light[count];poolSites=new int[count];poolDistances=new float[count];
            for(int i=0;i<count;i++)
            {
                var go=new GameObject("Forge pooled light "+i);go.transform.SetParent(content.transform,false);
                var light=go.AddComponent<Light>();light.type=LightType.Point;light.shadows=LightShadows.None;light.renderMode=LightRenderMode.ForcePixel;light.enabled=false;pool[i]=light;poolSites[i]=-1;
            }
        }

        // R23ValleySky treats its panorama as linear radiance sampled with row 0 at the zenith. A decoded
        // PNG/JPG is display-referred with row 0 at the bottom: convert once into a linear half-float texture.
        static Texture2D Linearize(Texture2D source)
        {
            int width=source.width,height=source.height;var input=source.GetPixels32();
            var table=new ushort[256];for(int i=0;i<256;i++)table[i]=Mathf.FloatToHalf(Mathf.GammaToLinearSpace(i/255f));
            var output=new ushort[width*height*4];ushort one=Mathf.FloatToHalf(1);
            for(int y=0;y<height;y++)
            {
                int from=(height-1-y)*width,to=y*width*4;
                for(int x=0;x<width;x++){var c=input[from+x];output[to]=table[c.r];output[to+1]=table[c.g];output[to+2]=table[c.b];output[to+3]=one;to+=4;}
            }
            var result=new Texture2D(width,height,TextureFormat.RGBAHalf,true,true);result.name="Forge linear panorama";
            result.wrapModeU=TextureWrapMode.Repeat;result.wrapModeV=TextureWrapMode.Clamp;result.filterMode=FilterMode.Trilinear;
            result.SetPixelData(output,0);result.Apply(true,true);
            return result;
        }

        void Configure(Camera camera){camera.clearFlags=sky!=null?CameraClearFlags.Skybox:CameraClearFlags.SolidColor;camera.backgroundColor=SkyHorizon*data.exposure;}
        public void BindCamera(Camera camera)
        {
            if(disposed||camera==null)return;
            foreach(var view in views)if(view.Camera==camera)return;
            var added=new View{Camera=camera};views.Add(added);
            if(active){added.Clear=camera.clearFlags;added.Background=camera.backgroundColor;added.Saved=true;Configure(camera);}
        }

        public void SetActive(bool value)
        {
            if(disposed||active==value)return;
            if(value)
            {
                if(root==null||content==null)return;
                previous=new SceneState();previousLights.Clear();
                foreach(var light in UnityEngine.Object.FindObjectsByType<Light>(FindObjectsInactive.Include))
                    if(light.type==LightType.Directional&&light!=sun){previousLights.Add(new PreviousLight{Light=light,Enabled=light.enabled});light.enabled=false;}
                float e=data.exposure*Mathf.Max(0,data.ambient.intensity);
                RenderSettings.skybox=sky;RenderSettings.sun=sun;RenderSettings.ambientIntensity=1;
                if(data.ambient.mode=="flat"){RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=C(data.ambient.color)*e;}
                else
                {
                    RenderSettings.ambientMode=AmbientMode.Trilight;RenderSettings.ambientSkyColor=C(data.ambient.sky)*e;
                    RenderSettings.ambientEquatorColor=C(data.ambient.equator)*e;RenderSettings.ambientGroundColor=C(data.ambient.ground)*e;
                }
                RenderSettings.fog=data.fog.enabled&&data.fog.density>0;RenderSettings.fogMode=FogMode.Exponential;
                if(data.fog.enabled){RenderSettings.fogColor=FogColor;RenderSettings.fogDensity=data.fog.density;}
                RenderSettings.reflectionIntensity=Mathf.Clamp(data.reflections.intensity,0,2);
                if(sky!=null)
                {
                    if(panorama!=null)sky.SetMatrix("_WorldToSky",Matrix4x4.Rotate(Quaternion.Inverse(root.rotation*Quaternion.Euler(0,data.sky.yaw,0))));
                    else sky.SetVector("_ToSun",-sun.transform.forward);
                }
                foreach(var view in views)if(view.Camera!=null){view.Clear=view.Camera.clearFlags;view.Background=view.Camera.backgroundColor;view.Saved=true;Configure(view.Camera);}
                R26MapVisualSettings.Changed-=ApplyShadowSettings;R26MapVisualSettings.Changed+=ApplyShadowSettings;
                ApplyShadowSettings();
                content.SetActive(true);sun.enabled=true;active=true;clock=10;
            }
            else
            {
                Dawn(0);if(blackout)Blackout(false);
                R26MapVisualSettings.Changed-=ApplyShadowSettings;
                active=false;DisablePool();if(sun!=null)sun.enabled=false;if(content!=null)content.SetActive(false);
                if(previous!=null){previous.Restore();previous=null;}
                foreach(var p in previousLights)if(p.Light!=null)p.Light.enabled=p.Enabled;previousLights.Clear();
                foreach(var view in views){if(view.Camera!=null&&view.Saved){view.Camera.clearFlags=view.Clear;view.Camera.backgroundColor=view.Background;}view.Saved=false;}
            }
        }
        // LIGHTS OUT (0.3.0 loud rule): the sun, the sky and the haze go black. What glows by itself still glows: neon, roads, muzzle flashes.
        bool blackout;SceneState lit;float sunWas;Color sunHue;
        // Not quite black: a cold moon, and a sky a shade lighter than the houses, so you can always tell where the walls are.
        static readonly Color Dark=new Color(.040f,.032f,.088f);
        public void Blackout(bool on)
        {
            if(disposed||blackout==on||on&&!active)return;
            blackout=on;
            if(on)
            {
                lit=new SceneState();sunWas=sun.intensity;sunHue=sun.color;sun.intensity=Mathf.Clamp(sunWas*.14f,.08f,.20f);sun.color=new Color(.42f,.52f,1f);
                RenderSettings.skybox=null;RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=new Color(.050f,.046f,.098f);RenderSettings.reflectionIntensity=.08f;
                RenderSettings.fog=true;RenderSettings.fogMode=FogMode.Exponential;RenderSettings.fogColor=Dark;RenderSettings.fogDensity=.0075f;
                foreach(var view in views)if(view.Camera!=null){view.Camera.clearFlags=CameraClearFlags.SolidColor;view.Camera.backgroundColor=Dark;}
            }
            else
            {
                sun.intensity=sunWas;sun.color=sunHue;if(lit!=null&&active)lit.Restore();lit=null;
                if(active)foreach(var view in views)if(view.Camera!=null)Configure(view.Camera);
            }
            ApplyShadowSettings();
        }
        // SUNRISE (0.3.0): the light of a survived night turns gold while SpeedDawn paints the sky. 0 is the map's own light again.
        bool dawn;Color dawnHue,skyWas,equatorWas,groundWas,fogWas;float dawnPower;
        static Color Warmer(Color a,Color b,float k){return Color.Lerp(a,new Color(Mathf.Max(a.r,b.r),Mathf.Max(a.g,b.g),Mathf.Max(a.b,b.b),1),k);}
        public void Dawn(float k)
        {
            if(disposed||!dawn&&(k<=0||!active))return;
            if(!dawn)
            {
                if(blackout)Blackout(false);
                dawn=true;dawnHue=sun.color;dawnPower=sun.intensity;skyWas=RenderSettings.ambientSkyColor;equatorWas=RenderSettings.ambientEquatorColor;
                groundWas=RenderSettings.ambientGroundColor;fogWas=RenderSettings.fogColor;
            }
            k=Mathf.Clamp01(k);
            sun.color=Color.Lerp(dawnHue,new Color(1,.70f,.42f),k);sun.intensity=Mathf.Lerp(dawnPower,Mathf.Max(dawnPower*1.1f,1.7f),k);
            RenderSettings.ambientSkyColor=Warmer(skyWas,new Color(.60f,.42f,.46f),k);RenderSettings.ambientEquatorColor=Warmer(equatorWas,new Color(.72f,.46f,.34f),k);
            RenderSettings.ambientGroundColor=Warmer(groundWas,new Color(.30f,.20f,.17f),k);
            RenderSettings.fogColor=Color.Lerp(fogWas,new Color(.80f,.42f,.28f),k*.85f);
            if(k<=0)dawn=false;
        }
        void ApplyShadowSettings()
        {
            if(disposed||sun==null||data==null||data.sun==null)return;
            float amount=R26MapVisualSettings.ShadowAmount;
            bool on=!blackout&&data.sun.shadows&&R26MapVisualSettings.ShadowsEnabled(amount);
            sun.shadows=on?LightShadows.Hard:LightShadows.None;
            sun.shadowStrength=on?Mathf.Clamp01(Mathf.Clamp01(data.sun.shadowStrength)*amount):0f;
        }

        // Lights the nearest pooled sites around the eye. Cheap: called every frame, re-sorted twice a second.
        public void Tick(Vector3 eye,float seconds,bool force=false)
        {
            if(disposed||!active||pool.Length==0)return;
            clock+=seconds;if(!force&&clock<.5f)return;clock=0;
            float limit=Mathf.Max(1,data.lightPool.distance);limit*=limit;
            for(int i=0;i<pool.Length;i++){poolSites[i]=-1;poolDistances[i]=Single.PositiveInfinity;}
            Vector3 local=root.InverseTransformPoint(eye);
            for(int i=0;i<data.lights.Length;i++)
            {
                float d=(V(data.lights[i].position)-local).sqrMagnitude;if(d>limit||d>=poolDistances[pool.Length-1])continue;
                int slot=pool.Length-1;while(slot>0&&d<poolDistances[slot-1]){poolSites[slot]=poolSites[slot-1];poolDistances[slot]=poolDistances[slot-1];slot--;}
                poolSites[slot]=i;poolDistances[slot]=d;
            }
            for(int i=0;i<pool.Length;i++)
            {
                var light=pool[i];if(poolSites[i]<0){light.enabled=false;continue;}
                var row=data.lights[poolSites[i]];light.transform.localPosition=V(row.position);light.color=C(row.color);light.intensity=row.intensity;light.range=row.range;
                if(row.type=="spot"){light.type=LightType.Spot;light.spotAngle=row.spotAngle;light.innerSpotAngle=row.spotAngle*.6f;var direction=V(row.direction);if(direction.sqrMagnitude>1e-6f)light.transform.localRotation=Quaternion.LookRotation(direction.normalized,Mathf.Abs(direction.normalized.y)>.99f?Vector3.forward:Vector3.up);}
                else light.type=LightType.Point;
                light.enabled=true;
            }
        }
        void DisablePool(){for(int i=0;i<pool.Length;i++){if(pool[i]!=null)pool[i].enabled=false;poolSites[i]=-1;}}

        public void Dispose()
        {
            if(disposed)return;SetActive(false);disposed=true;views.Clear();
            if(sky!=null)UnityEngine.Object.Destroy(sky);if(panorama!=null)UnityEngine.Object.Destroy(panorama);if(content!=null)UnityEngine.Object.Destroy(content);
        }
    }
}
#endif
