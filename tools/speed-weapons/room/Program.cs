using System;using System.IO;using System.Reflection;using System.Runtime.Loader;
// usage: Room <folder with Assembly-CSharp.dll> <folder of UnityEngine modules> [...more folders]
static class Program
{
    // ROOM_TABLE=1: the stage weapons beside their neighbors, from the game's own numbers (one star, body hits, against 100 health and 100 shield).
    static void Table(Assembly game)
    {
        var profile=game.GetType("Ashfall.Integration.Playable.Networking.R24LanBallisticProfile",true);var kit=game.GetType("Ashfall.Integration.Playable.Networking.R24LanLoadout",true);const int life=200;var rules=game.GetType("Ashfall.Integration.Playable.Match.R24PlayableMatchRules",true);var normal=rules.GetMethod("ForPreset").Invoke(null,new object[]{"free_for_all","forge:amp-sky"});float rule=Convert.ToSingle(rules.GetMethod("ReadSourceValue").Invoke(normal,new object[]{"damage"}));string x="x"+rule.ToString("0.#");
        Console.WriteLine("Damage rule of a normal match: "+x+" (every weapon alike).\n");
        Console.WriteLine("| weapon | damage body / head | shots per s | in the gun | reach m | speed m/s | hits for "+life+" at x1 | time to kill s at x1 | hits at "+x+" | time to kill s at "+x+" |\n|---|---|---|---|---|---|---|---|---|---|");
        foreach(string id in new[]{"m1014","pump12","magnum","lever","records","records+1","records+2","spr","wand","xbow","shirtgun","gl40"})
        {
            string name=id.Split('+')[0];int walls=id.Contains('+')?id[id.Length-1]-'0':0;var a=new object[]{name,null};profile.GetMethod("TryRead").Invoke(null,a);var gun=a[1];Func<string,float> f=n=>Convert.ToSingle(profile.GetField(n).GetValue(gun));float reach=(float)profile.GetProperty("Range").GetValue(gun);int pellets=(int)f("Pellets");
            float body=(float)profile.GetMethod("Damage").Invoke(gun,new object[]{1,false,0f})*pellets*(1+.2f*walls),head=(float)profile.GetMethod("Damage").Invoke(gun,new object[]{1,true,0f})*pellets*(1+.2f*walls);int hits=(int)Math.Ceiling(life/body-1e-4),fast=(int)Math.Ceiling(life/(body*rule)-1e-4);
            Console.WriteLine("| "+name+(walls>0?" off "+walls+" wall"+(walls>1?"s":""):"")+" | "+body.ToString("0")+" / "+head.ToString("0")+" | "+f("Rate").ToString("0.0")+" | "+kit.GetMethod("Capacity").Invoke(null,new object[]{name,1})+" | "+reach.ToString("0")+" | "+f("Speed").ToString("0")+" | "+hits+" | "+((hits-1)/f("Rate")).ToString("0.0")+" | "+fast+" | "+((fast-1)/f("Rate")).ToString("0.0")+" |");
        }
        var blades=game.GetType("Ashfall.Integration.Playable.HandsWeapons.R24MeleeProfiles",true);Console.WriteLine("\n| blade | damage at 1 / 2 / 3 m/s hand speed | blade m from the hand | least time between strokes s | hits for "+life+" at 1 / 2 / 3 m/s, x1 | the same at "+x+" |\n|---|---|---|---|---|---|");
        foreach(string id in new[]{"knife","katana","excalibur","axe"})
        {
            var b=blades.GetMethod("ForId").Invoke(null,new object[]{id});var t=b.GetType();Func<float,float> d=v=>(float)t.GetMethod("Damage").Invoke(b,new object[]{v});Func<string,string> y=n=>{var v=t.GetField(n).GetValue(b);return ((float)v.GetType().GetField("Y").GetValue(v)).ToString("0.00");};float rest=(float)t.GetField("Recovery").GetValue(b);Func<Func<float,float>,float,string> N=(g,k)=>Math.Ceiling(life/(g(1)*k)-1e-4)+" / "+Math.Ceiling(life/(g(2)*k)-1e-4)+" / "+Math.Ceiling(life/(g(3)*k)-1e-4);
            Console.WriteLine("| "+id+" | "+d(1).ToString("0")+" / "+d(2).ToString("0")+" / "+d(3).ToString("0")+" | "+y("Base")+" to "+y("Tip")+" | "+(rest>0?rest.ToString("0.0"):"none")+" | "+N(d,1)+" | "+N(d,rule)+" |");
        }
    }
    static int Main(string[] a)
    {
        AssemblyLoadContext.Default.Resolving+=delegate(AssemblyLoadContext c,AssemblyName n){foreach(string dir in a){string f=Path.Combine(dir,n.Name+".dll");if(File.Exists(f))return c.LoadFromAssemblyPath(Path.GetFullPath(f));}return null;};
        var game=AssemblyLoadContext.Default.LoadFromAssemblyPath(Path.GetFullPath(Path.Combine(a[0],"Assembly-CSharp.dll")));
        // Two settings are read from PlayerPrefs, which only exists inside Unity: say they are read already (their defaults hold).
        foreach(string settings in new[]{"SpeedStartingLoadout","SpeedHealthDrops"})game.GetType("Ashfall.Integration.Playable.Speed."+settings,true).GetField("loaded",BindingFlags.NonPublic|BindingFlags.Static).SetValue(null,true);
        if(Environment.GetEnvironmentVariable("ROOM_TABLE")!=null){Table(game);return 0;}
        // Debug.Log ends in the engine: send it to the console instead.
        var core=AssemblyLoadContext.Default.LoadFromAssemblyName(new AssemblyName("UnityEngine.CoreModule"));var logger=core.GetType("UnityEngine.Debug",true).GetProperty("unityLogger").GetValue(null);
        var handler=typeof(DispatchProxy).GetMethod("Create",2,Type.EmptyTypes).MakeGenericMethod(core.GetType("UnityEngine.ILogHandler",true),typeof(Quiet)).Invoke(null,null);logger.GetType().GetProperty("logHandler").SetValue(logger,handler);
        var test=game.GetType("Ashfall.Integration.Playable.Networking.R24LanLobby+StageRoomTest",true);var watch=System.Diagnostics.Stopwatch.StartNew();
        try{foreach(string line in (string[])test.GetMethod("Run").Invoke(null,null))Console.WriteLine(line);Console.WriteLine("STAGE ROOM PASS in "+watch.ElapsedMilliseconds+" ms");return 0;}
        catch(TargetInvocationException e){var lines=(System.Collections.Generic.List<string>)test.GetField("lines",BindingFlags.NonPublic|BindingFlags.Static).GetValue(null);if(lines!=null)foreach(string line in lines)Console.WriteLine(line);Console.WriteLine("STAGE ROOM FAIL: "+e.InnerException);return 1;}
    }
}
public class Quiet:DispatchProxy
{
    protected override object Invoke(MethodInfo method,object[] a){Console.WriteLine("     log: "+(method.Name=="LogFormat"?String.Format((string)a[2],(object[])a[3]):a[0]));return null;}
}
