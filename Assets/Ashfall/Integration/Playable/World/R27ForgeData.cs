using System;
using System.IO;

namespace Ashfall.Integration.Playable.World
{
    // MAPFORGE: self-describing "forge:<slug>" maps. Contract: ~/ashfall/tools/mapforge/FORMAT.md.
    // JsonUtility keeps a field's initializer when the JSON omits it, so defaults live here.
    [Serializable]public sealed class R27ForgeIndexRow{public string id="",title="",creator="",folder="",manifestSha256="";}
    [Serializable]public sealed class R27ForgeIndex{public int version=0,insertAt=4;public R27ForgeIndexRow[] maps=null;}

    [Serializable]public sealed class R27ForgeBlock{public int format=0;public string slug="",creator="",geometrySha256="",environmentSha256="",gameplaySha256="";}
    [Serializable]public sealed class R27ForgeManifestProbe{public string mapId="";public R27ForgeBlock forge=null;}

    [Serializable]public sealed class R27ForgeSpot{public float x=0,y=0,z=0;}
    [Serializable]public sealed class R27ForgePoint{public float[] position=null;public float yaw=0;}
    [Serializable]public sealed class R27ForgeTeam{public int team=0;public R27ForgePoint[] points=null;}
    [Serializable]public sealed class R27ForgeSpawns{public R27ForgePoint[] ffa=null;public R27ForgeTeam[] teams=null;}
    [Serializable]public sealed class R27ForgeRect{public float[] min=null,max=null;}
    [Serializable]public sealed class R27ForgeLaunch{public bool pods=false;public float deploymentTop=Single.NaN;}
    [Serializable]public sealed class R27ForgeLoot{public R27ForgePoint[] caches=null;}
    [Serializable]public sealed class R27ForgeStation{public float[] position=null,normal=null;public float radius=1.1f,healthPerSecond=10;}
    [Serializable]public sealed class R27ForgePad{public float[] position=null,normal=null;public float radius=1.5f,speed=20;}
    [Serializable]public sealed class R27ForgeScoreboard
    {
        public float[] center=null;
        public float yaw=0,width=0,height=0;
    }
    // Warp Speed 0.3.0: a map of rooms and corridors (gameplay.json "closeQuarters"). JsonUtility fills a missing block with
    // defaults, so cell = 0 means "not a close-quarters map".
    [Serializable]public sealed class R27ForgeClose
    {
        public float cell=0;            // route grid in meters (2.5); rooms, doors and corridors are laid out on the same grid
        public float[] origin=null;     // a corner of that grid [x,y,z]
        public float heat=1.35f;        // HEAT earned here is multiplied by this: nobody flies 40 m/s down a corridor
        public float speedKill=14;      // m/s that count as a speed kill in here
        public float warp=.35f;         // share of WARP's extra top speed and thrust
        public bool boosts=false;       // let the game scatter its own boost pads and sky rings
    }
    // Warp Speed 0.3.0: places a map keeps ready for a gig (gameplay.json "gig"): the locks, the core and the way out of THE HEIST,
    // and a stage with its lights for THE HEADLINER. Map meters.
    [Serializable]public sealed class R27ForgeMark{public float x=0,y=0,z=0,yaw=0;}
    [Serializable]public sealed class R27ForgeGig{public R27ForgeMark[] locks=null,escape=null,stage_lights=null;public R27ForgeMark core=null,stage=null;public float[] stage_size=null;
        public bool Heist{get{return locks!=null&&locks.Length>0&&core!=null&&escape!=null&&escape.Length>3;}}public bool Stage{get{return stage!=null&&stage_size!=null&&stage_size.Length==2&&stage_size[0]>0;}}}
    // Warp Speed 0.3.0: the running record plant of HOT WAX (gameplay.json "plantMotion", drawn by Speed/Plant/SpeedPlant.cs): a closed rail
    // with records on it and presses that close on the beat. Flat numbers, meters, distances along the rail. Missing means an empty block: On is false.
    [Serializable]public sealed class R27ForgePress{public float x=0,z=0,yaw=0,floor=0,open=0,shut=0,beat=0;public string act="",light="";public float[] tint=null;}
    [Serializable]public sealed class R27ForgePlant{public float[] rail=null,cool=null,metal=null,sleeve=null,covers=null,steel=null,paint=null;public int records=0;public float radius=0,drop=0,beat=0,bar=0,hot=0,label=0;public string light="";public R27ForgePress[] presses=null;
        public bool On{get{return records>0&&radius>0&&beat>0&&bar>0&&rail!=null&&rail.Length>=9&&rail.Length%3==0&&R27ForgeJson.Vector(cool,2)&&R27ForgeJson.Vector(metal,2)&&R27ForgeJson.Vector(sleeve,2)&&R27ForgeJson.Vector(steel,3)&&R27ForgeJson.Vector(paint,3)&&light!=null&&light.Length>=24&&presses!=null&&Array.TrueForAll(presses,p=>p!=null&&p.light!=null&&p.light.Length>=36&&R27ForgeJson.Vector(p.tint,3));}}}
    // Warp Speed 0.4.0: the plywood moon of THE GREEN ROOM (gameplay.json "moonMotion", moved by Speed/Moon/SpeedMoon.cs): a deck that rests at
    // west, rides to top, rests, rides to east, rests, and back, on the match clock. Places are x and y of the middle of its deck at z 0; it turns
    // aside between the two heights of turnWest and turnEast. Missing means an empty block: On is false.
    [Serializable]public sealed class R27ForgeMoonPart{public string name="",material="",data="";public int corners=0,triangles=0;public float bright=1;public float[] uvLow=null,uvHigh=null;}
    [Serializable]public sealed class R27ForgeMoon{public float[] west=null,top=null,east=null,turnWest=null,turnEast=null;public float half=0,thick=0,below=0,above=0,ride=0,rest=0;public R27ForgeMoonPart[] parts=null;
        public bool On{get{return half>0&&thick>0&&below>0&&above>0&&ride>=1&&rest>=1&&R27ForgeJson.Vector(west,2)&&R27ForgeJson.Vector(top,2)&&R27ForgeJson.Vector(east,2)&&R27ForgeJson.Vector(turnWest,2)&&R27ForgeJson.Vector(turnEast,2)&&turnWest[1]>turnWest[0]&&turnEast[1]>turnEast[0];}}}
    [Serializable]public sealed class R27ForgeGameplay
    {
        [NonSerialized]public Match.R27MapHostPreset HostPreset;
        public int version=0;public R27ForgeRect bounds=null,zone=null;public float killFloorY=Single.NaN;
        public R27ForgePoint warmup=null;public R27ForgeSpawns spawns=null;public R27ForgeLaunch teamLaunch=null;
        public R27ForgeLoot loot=null;public R27ForgeStation[] healthStations=null;public R27ForgePad[] jumpPads=null;

        public R27ForgeScoreboard[] scoreboards=null;
        // Warp Speed: opt-in multiplier for the auto-placed boost pads, jump launchers and sky rings (SpeedBoostPads).
        // 1 (or absent) is the stock count; big maps ask for up to 3.
        public float boostDensity=1;
        public float BoostDensity{get{return R27ForgeJson.Finite(boostDensity)?Math.Max(1f,Math.Min(3f,boostDensity)):1f;}}

        // Warp Speed 0.3.0: tall points that lightning hits (gameplay.json "lightning"); a map without them has no weather.
        public R27ForgeSpot[] lightning=null;
        public R27ForgeClose closeQuarters=null;
        public R27ForgeGig gig=null;
        public R27ForgePlant plantMotion=null;
        public R27ForgeMoon moonMotion=null;
        public bool Close{get{return closeQuarters!=null&&R27ForgeJson.Finite(closeQuarters.cell)&&closeQuarters.cell>0;}}
        public float RouteCell{get{return Close?Math.Max(2.5f,Math.Min(6f,closeQuarters.cell)):6f;}}
        public float[] RouteOrigin{get{return Close&&R27ForgeJson.Vector(closeQuarters.origin,3)?closeQuarters.origin:null;}}

        public float MinX{get{return bounds.min[0];}}public float MinZ{get{return bounds.min[1];}}
        public float MaxX{get{return bounds.max[0];}}public float MaxZ{get{return bounds.max[1];}}
        public bool Pods{get{return teamLaunch!=null&&teamLaunch.pods;}}
        public bool HasKillFloor{get{return R27ForgeJson.Finite(killFloorY);}}
        public R27ForgePoint[] Ffa{get{return spawns==null||spawns.ffa==null?new R27ForgePoint[0]:spawns.ffa;}}
        public R27ForgeTeam[] Teams{get{return spawns==null||spawns.teams==null?new R27ForgeTeam[0]:spawns.teams;}}
        public R27ForgePoint[] Caches{get{return loot==null||loot.caches==null?new R27ForgePoint[0]:loot.caches;}}
        public R27ForgeStation[] Stations{get{return healthStations??new R27ForgeStation[0];}}
        public R27ForgePad[] Pads{get{return jumpPads??new R27ForgePad[0];}}
    }

    [Serializable]public sealed class R27ForgeSky{public string mode="gradient",panorama="";public float[] zenith=null,horizon=null,nadir=null,hazeColor=null;public float sunGlow=.3f,sunRadius=.55f,clouds=.18f,horizonHaze=1,energy=1,yaw=0;}
    [Serializable]public sealed class R27ForgeSun{public float azimuth=135,elevation=50,intensity=1,shadowStrength=1;public float[] color=null;public bool shadows=true;}
    [Serializable]public sealed class R27ForgeAmbient{public string mode="trilight";public float[] sky=null,equator=null,ground=null,color=null;public float intensity=1;}
    [Serializable]public sealed class R27ForgeFog{public bool enabled=false;public float[] color=null;public float density=0;}
    [Serializable]public sealed class R27ForgeReflections{public float intensity=1;public float[] probe=null;}
    [Serializable]public sealed class R27ForgeLight{public string type="point";public float[] position=null,color=null,direction=null;public float intensity=1,range=10,spotAngle=60;}
    [Serializable]public sealed class R27ForgeLightPool{public int max=6;public float distance=60;}
    [Serializable]public sealed class R27ForgeEnvironmentData
    {
        public int version=0;public float exposure=1;public R27ForgeSky sky=null;public R27ForgeSun sun=null;public R27ForgeAmbient ambient=null;
        public R27ForgeFog fog=null;public R27ForgeReflections reflections=null;public R27ForgeLight[] lights=null;public R27ForgeLightPool lightPool=null;
    }

    public static class R27ForgeJson
    {
        public static bool Finite(float value){return !Single.IsNaN(value)&&!Single.IsInfinity(value);}
        public static bool Vector(float[] value,int count)
        {if(value==null||value.Length!=count)return false;foreach(float x in value)if(!Finite(x))return false;return true;}
        static void Need(bool condition,string message){if(!condition)throw new InvalidDataException("Forge "+message);}
        static void Point(R27ForgePoint point,string what){Need(point!=null&&Vector(point.position,3),what+" needs position [x,y,z]");}

        public static R27ForgeGameplay Gameplay(string json)
        {
            var data=UnityEngine.JsonUtility.FromJson<R27ForgeGameplay>(json);
            Need(data!=null&&data.version==1,"gameplay.json version must be 1");
            if(json.Contains("\"hostPreset\""))
            {
                var fields=Stats.R26StatsJson.Parse(json) as System.Collections.Generic.Dictionary<string,object>;
                object preset;
                if(fields!=null&&fields.TryGetValue("hostPreset",out preset))
                    data.HostPreset=Match.R27MapHostPreset.Read(preset,"forge gameplay");
            }
            Need(data.bounds!=null&&Vector(data.bounds.min,2)&&Vector(data.bounds.max,2)&&data.MaxX-data.MinX>=8&&data.MaxZ-data.MinZ>=8,"gameplay bounds must be an [x,z] rectangle at least 8 m wide");
            Point(data.warmup,"gameplay warmup");
            Need(data.Ffa.Length>=1,"gameplay spawns.ffa is empty");
            foreach(var point in data.Ffa)Point(point,"ffa spawn");
            Need(data.Teams.Length==0||data.Teams.Length>=2&&data.Teams.Length<=8,"gameplay spawns.teams needs 2 to 8 teams");
            foreach(var team in data.Teams){Need(team!=null&&team.team>=1&&team.team<=8&&team.points!=null&&team.points.Length>0,"gameplay team row");foreach(var point in team.points)Point(point,"team spawn");}
            Need(data.Caches.Length<=4096,"too many loot caches");foreach(var cache in data.Caches)Point(cache,"loot cache");
            Need(data.Stations.Length<=128,"more than 128 health stations");
            foreach(var station in data.Stations){Need(station!=null&&Vector(station.position,3)&&station.radius>0&&Finite(station.radius),"health station");if(station.normal!=null)Need(Vector(station.normal,3),"health station normal");}
            Need(data.Pads.Length<=256,"more than 256 jump pads");
            foreach(var pad in data.Pads){Need(pad!=null&&Vector(pad.position,3)&&pad.radius>0&&pad.radius<=100&&pad.speed>0&&pad.speed<=1000,"jump pad position/radius/speed");if(pad.normal!=null)Need(Vector(pad.normal,3),"jump pad normal");}
            if(data.scoreboards!=null)
            {
                Need(data.scoreboards.Length<=3,"more than 3 scoreboards");
                foreach(var board in data.scoreboards)
                    Need(board!=null&&Vector(board.center,3)&&Finite(board.yaw)&&Finite(board.width)&&board.width>0&&Finite(board.height)&&board.height>0,
                        "scoreboard needs finite center [x,y,z], yaw, and positive width and height");
            }
            return data;
        }

        public static R27ForgeEnvironmentData Environment(string json)
        {
            var data=UnityEngine.JsonUtility.FromJson<R27ForgeEnvironmentData>(json);
            Need(data!=null&&data.version==1,"environment.json version must be 1");
            Need(Finite(data.exposure)&&data.exposure>0&&data.exposure<=8,"environment exposure");
            if(data.sky==null)data.sky=new R27ForgeSky();if(data.sun==null)data.sun=new R27ForgeSun();if(data.ambient==null)data.ambient=new R27ForgeAmbient();
            if(data.fog==null)data.fog=new R27ForgeFog();if(data.reflections==null)data.reflections=new R27ForgeReflections();if(data.lightPool==null)data.lightPool=new R27ForgeLightPool();
            if(data.lights==null)data.lights=new R27ForgeLight[0];
            if(data.sky.mode=="panorama")Need(!String.IsNullOrEmpty(data.sky.panorama),"environment sky.panorama file");
            else{Need(data.sky.mode=="gradient","environment sky.mode");Need(Vector(data.sky.zenith,3)&&Vector(data.sky.horizon,3)&&Vector(data.sky.nadir,3),"environment sky zenith/horizon/nadir");}
            if(data.sky.hazeColor!=null&&data.sky.hazeColor.Length==0)data.sky.hazeColor=null;
            Need(data.sky.hazeColor==null||Vector(data.sky.hazeColor,3),"environment sky.hazeColor");
            Need(Finite(data.sun.azimuth)&&Finite(data.sun.elevation)&&data.sun.elevation>=1&&data.sun.elevation<=90&&Finite(data.sun.intensity)&&data.sun.intensity>=0,"environment sun");
            if(data.sun.color==null||data.sun.color.Length==0)data.sun.color=new float[]{1,1,1};Need(Vector(data.sun.color,3),"environment sun.color");
            if(data.ambient.mode=="flat")Need(Vector(data.ambient.color,3),"environment ambient.color");
            else{Need(data.ambient.mode=="trilight","environment ambient.mode");Need(Vector(data.ambient.sky,3)&&Vector(data.ambient.equator,3)&&Vector(data.ambient.ground,3),"environment ambient sky/equator/ground");}
            if(data.fog.enabled)Need(Vector(data.fog.color,3)&&Finite(data.fog.density)&&data.fog.density>=0&&data.fog.density<=1,"environment fog");
            if(data.reflections.probe!=null&&data.reflections.probe.Length==0)data.reflections.probe=null;
            Need(data.reflections.probe==null||Vector(data.reflections.probe,3),"environment reflections.probe");
            Need(data.lights.Length<=512,"more than 512 lights");
            foreach(var light in data.lights)
            {
                Need(light!=null&&(light.type=="point"||light.type=="spot")&&Vector(light.position,3)&&Vector(light.color,3)&&Finite(light.intensity)&&light.intensity>=0&&light.range>0&&Finite(light.range),"environment light");
                if(light.type=="spot")Need(Vector(light.direction,3)&&light.spotAngle>1&&light.spotAngle<179,"environment spot light direction/spotAngle");
            }
            data.lightPool.max=Math.Max(0,Math.Min(8,data.lightPool.max));
            return data;
        }

        public static string Sha256(byte[] data)
        {
            using(var hash=System.Security.Cryptography.SHA256.Create())return BitConverter.ToString(hash.ComputeHash(data)).Replace("-","").ToLowerInvariant();
        }
        public static string Sha256(Stream stream)
        {
            using(var hash=System.Security.Cryptography.SHA256.Create())return BitConverter.ToString(hash.ComputeHash(stream)).Replace("-","").ToLowerInvariant();
        }
    }
}
