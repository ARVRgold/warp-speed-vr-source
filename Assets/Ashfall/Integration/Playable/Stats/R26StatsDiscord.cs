using System;using System.Collections.Generic;using System.Globalization;using System.IO;using System.Text;
namespace Ashfall.Integration.Playable.Stats
{
    // STATS Discord publishing, Unity-free part: config, message payloads and the durable outbox.
    // The webhook URL is a secret. It lives only in <stats root>/discord.json on the device (or the
    // file named by -ashfallStatsConfig); it is never written to logs, documents or the outbox.
    public sealed class R26StatsDiscordConfig
    {
        public string WebhookUrl,Username="Warp Speed VR Stats";public bool Enabled=true,PostMatches=true,PostSessions=true,PostIncomplete,PostOffline,AttachCards=true;public int MinPlayers=2;
        public bool Usable{get{return Enabled&&ValidUrl(WebhookUrl);}}
        // Discord webhooks only, plus loopback for rig tests against a local mock server.
        public static bool ValidUrl(string url)
        {
            Uri u;if(String.IsNullOrEmpty(url)||!Uri.TryCreate(url,UriKind.Absolute,out u))return false;
            if(u.IsLoopback&&(u.Scheme=="http"||u.Scheme=="https"))return true;
            return u.Scheme=="https"&&(u.Host=="discord.com"||u.Host=="discordapp.com"||u.Host=="canary.discord.com"||u.Host=="ptb.discord.com")&&u.AbsolutePath.StartsWith("/api/webhooks/",StringComparison.Ordinal);
        }
        public static R26StatsDiscordConfig Read(string path)
        {
            if(path==null||!File.Exists(path))return null;var d=R26StatsJson.Parse(File.ReadAllText(path)) as Dictionary<string,object>;if(d==null)return null;
            var c=new R26StatsDiscordConfig();object v;
            if(d.TryGetValue("webhook_url",out v))c.WebhookUrl=(v as string??"").Trim();if(d.TryGetValue("username",out v)&&v is string&&((string)v).Length>0)c.Username=(string)v;
            if(d.TryGetValue("enabled",out v)&&v is bool)c.Enabled=(bool)v;if(d.TryGetValue("post_matches",out v)&&v is bool)c.PostMatches=(bool)v;if(d.TryGetValue("post_sessions",out v)&&v is bool)c.PostSessions=(bool)v;
            if(d.TryGetValue("post_incomplete",out v)&&v is bool)c.PostIncomplete=(bool)v;if(d.TryGetValue("post_offline",out v)&&v is bool)c.PostOffline=(bool)v;if(d.TryGetValue("attach_cards",out v)&&v is bool)c.AttachCards=(bool)v;
            if(d.TryGetValue("min_players",out v)&&v is double)c.MinPlayers=Math.Max(1,(int)(double)v);return c;
        }
        public bool ShouldPost(R26StatsMatch m)
        {return Usable&&PostMatches&&m!=null&&(m.Completed||PostIncomplete)&&(m.Source!="offline"||PostOffline)&&m.Players.Count>=MinPlayers;}
    }
    public static class R26StatsDiscord
    {
        static readonly CultureInfo Inv=CultureInfo.InvariantCulture;
        public const int MaxFilesPerMessage=10;
        public sealed class Attachment{public string Name,Path,Type;}
        public sealed class Job{public string Kind,Label,PayloadJson,File;public int Attempts;public DateTime Next;public readonly List<Attachment> Files=new List<Attachment>();}
        public static string J(string s)
        {
            if(s==null)return "null";var b=new StringBuilder("\"");
            foreach(char c in s){switch(c){case '"':b.Append("\\\"");break;case '\\':b.Append("\\\\");break;case '\n':b.Append("\\n");break;case '\r':break;case '\t':b.Append("\\t");break;default:if(c<32)b.Append(' ');else b.Append(c);break;}}
            return b.Append('"').ToString();
        }
        // Player names allow letters, digits, space, '-' and '_' (R26PlayerName); '_' is markdown.
        public static string Md(string s){var b=new StringBuilder();foreach(char c in s??""){if("_*~`|>\\[]()#".IndexOf(c)>=0)b.Append('\\');b.Append(c);}return b.ToString();}
        static string Pad(string s,int n,bool right){s=s??"";if(s.Length>n)s=s.Substring(0,n-1)+".";return right?s.PadLeft(n):s.PadRight(n);}
        public static int TeamColor(int team){return team==0?0xFF8A3D:team==1?0x3E9BFF:0xFF1E56;}
        public static string MatchPayload(R26StatsMatch m,string username,string json,string csv,string png)
        {
            var b=new StringBuilder();
            b.Append("```\n").Append(Pad("#",3,false)).Append(Pad("Player",16,false)).Append(Pad("K",4,true)).Append(Pad("D",4,true)).Append(Pad("Dmg",6,true)).Append(Pad("Acc",6,true)).Append(Pad("Rev",5,true)).Append('\n');
            int lines=0;foreach(var p in m.Players){if(++lines>20){b.Append("... ").Append(m.Players.Count-20).Append(" more in the attachment\n");break;}
                b.Append(Pad(p.Placement.ToString(Inv),3,false)).Append(Pad((m.Teams>0&&p.Team>=0?"T"+(p.Team+1)+" ":"")+p.Name,16,false)).Append(Pad(p.Kills.ToString(Inv),4,true)).Append(Pad(p.Deaths.ToString(Inv),4,true)).Append(Pad(Math.Round(p.DamageDealt).ToString("0",Inv),6,true)).Append(Pad(p.Shots>0?Math.Round(p.Accuracy*100).ToString("0",Inv)+"%":"-",6,true)).Append(Pad(p.RevivesGiven.ToString(Inv),5,true)).Append('\n');}
            b.Append("```");
            string desc="**"+Md(m.ModeName)+"**  ·  "+R26StatsBoards.Clock(m.Duration)+"  ·  "+R26StatsNames.Cause(m.EndCause)+(m.Rounds>1?"  ·  Round "+m.Round+"/"+m.Rounds:"")+(m.SessionName!=null?"  ·  "+Md(m.SessionName):"")+"\n"+b;
            var e=new StringBuilder();
            e.Append("{\"username\":").Append(J(username)).Append(",\"allowed_mentions\":{\"parse\":[]},\"embeds\":[{");
            e.Append("\"author\":{\"name\":\"Warp Speed VR Match Report\"},\"title\":").Append(J(R26StatsBoards.Winner(m)+", "+m.MapName)).Append(",\"description\":").Append(J(desc));
            e.Append(",\"color\":").Append(TeamColor(m.WinnerTeam).ToString(Inv));
            var h=R26StatsBoards.Highlights(m);if(h.Count>0){e.Append(",\"fields\":[");for(int i=0;i<h.Count;i++)e.Append(i==0?"":",").Append("{\"name\":").Append(J(h[i].Key)).Append(",\"value\":").Append(J(Md(h[i].Value))).Append(",\"inline\":true}");e.Append(']');}
            if(png!=null)e.Append(",\"image\":{\"url\":").Append(J("attachment://"+png)).Append('}');
            e.Append(",\"footer\":{\"text\":").Append(J("Warp Speed VR "+m.Version+"  ·  "+m.MatchId+"  ·  JSON + CSV attached")).Append("},\"timestamp\":").Append(J(m.EndedUtc)).Append("}]");
            Attachments(e,new[]{json,csv,png});e.Append('}');return e.ToString();
        }
        static void Attachments(StringBuilder e,string[] names)
        {
            e.Append(",\"attachments\":[");int id=0;foreach(string n in names){if(n==null)continue;e.Append(id==0?"":",").Append("{\"id\":").Append(id).Append(",\"filename\":").Append(J(n)).Append('}');id++;}e.Append(']');
        }
        public static string SessionPayload(R26StatsAggregate a,string name,string version,string username,List<string> files,int part,int parts)
        {
            var e=new StringBuilder();e.Append("{\"username\":").Append(J(username)).Append(",\"allowed_mentions\":{\"parse\":[]}");
            if(part==1){
                var lines=new StringBuilder();lines.Append(a.Matches.Count).Append(a.Matches.Count==1?" match":" matches").Append("  ·  ").Append(a.Players.Count).Append(" players\n");
                lines.Append(R26StatsBoards.Stamp(a.Start)).Append("  →  ").Append(R26StatsBoards.Stamp(a.End)).Append('\n');
                Leader(lines,a,"Most kills",delegate(R26StatsTotals t){return t.Kills;},"0");Leader(lines,a,"Most damage",delegate(R26StatsTotals t){return t.DamageDealt;},"0");
                Leader(lines,a,"Best medic",delegate(R26StatsTotals t){return t.RevivesGiven;},"0");Leader(lines,a,"First bloods",delegate(R26StatsTotals t){return t.FirstBloods;},"0");
                e.Append(",\"embeds\":[{\"author\":{\"name\":\"Warp Speed VR Session Stats\"},\"title\":").Append(J(name)).Append(",\"description\":").Append(J(lines.ToString())).Append(",\"color\":").Append(0xFF1E56);
                e.Append(",\"footer\":{\"text\":").Append(J("Warp Speed VR "+version+"  ·  session JSON + CSV attached")).Append("},\"timestamp\":").Append(J(R26StatsJson.Utc(a.End==DateTime.MinValue?DateTime.UtcNow:a.End))).Append("}]");
            }
            else e.Append(",\"content\":").Append(J("**"+Md(name)+"**  ·  cards "+part+"/"+parts));
            Attachments(e,files.ToArray());e.Append('}');return e.ToString();
        }
        delegate double Metric(R26StatsTotals t);
        static void Leader(StringBuilder b,R26StatsAggregate a,string label,Metric metric,string format)
        {R26StatsTotals best=null;foreach(var t in a.Players.Values)if(metric(t)>0&&(best==null||metric(t)>metric(best)))best=t;if(best!=null)b.Append("**").Append(label).Append(":** ").Append(Md(best.Name)).Append("  ").Append(metric(best).ToString(format,Inv)).Append('\n');}
        // ---------- outbox (one file per pending message) ----------
        public static void Enqueue(R26StatsStore store,Job job)
        {
            var b=new StringBuilder();b.Append("{\"kind\":").Append(J(job.Kind)).Append(",\"label\":").Append(J(job.Label)).Append(",\"attempts\":").Append(job.Attempts).Append(",\"next_utc\":").Append(J(R26StatsJson.Utc(job.Next)));
            b.Append(",\"payload_json\":").Append(J(job.PayloadJson)).Append(",\"files\":[");for(int i=0;i<job.Files.Count;i++){var f=job.Files[i];b.Append(i==0?"":",").Append("{\"name\":").Append(J(f.Name)).Append(",\"path\":").Append(J(f.Path)).Append(",\"type\":").Append(J(f.Type)).Append('}');}
            b.Append("]}\n");if(job.File==null)job.File=DateTime.UtcNow.ToString("yyyyMMddHHmmssfff",Inv)+"-"+R26StatsStore.Safe(job.Label)+".job";
            R26StatsStore.WriteText(store.Path("outbox",job.File),b.ToString());
        }
        public static List<Job> Pending(R26StatsStore store)
        {
            var list=new List<Job>();string dir=store.Path("outbox");if(!Directory.Exists(dir))return list;var files=Directory.GetFiles(dir,"*.job");Array.Sort(files,StringComparer.Ordinal);
            foreach(string path in files){try{var d=R26StatsJson.Parse(File.ReadAllText(path)) as Dictionary<string,object>;if(d==null)continue;object v;var job=new Job{File=Path.GetFileName(path)};
                if(d.TryGetValue("kind",out v))job.Kind=v as string;if(d.TryGetValue("label",out v))job.Label=v as string;if(d.TryGetValue("payload_json",out v))job.PayloadJson=v as string;if(d.TryGetValue("attempts",out v)&&v is double)job.Attempts=(int)(double)v;
                job.Next=d.TryGetValue("next_utc",out v)?R26StatsJson.ParseUtc(v as string):DateTime.MinValue;
                if(d.TryGetValue("files",out v)&&v is List<object>)foreach(var o in (List<object>)v){var f=o as Dictionary<string,object>;if(f==null)continue;object n,p,t;f.TryGetValue("name",out n);f.TryGetValue("path",out p);f.TryGetValue("type",out t);job.Files.Add(new Attachment{Name=n as string,Path=p as string,Type=t as string??"application/octet-stream"});}
                if(job.PayloadJson!=null)list.Add(job);}catch(FormatException){}catch(IOException){}}
            return list;
        }
        public static void Finish(R26StatsStore store,Job job,bool sent,string note)
        {
            string from=store.Path("outbox",job.File);
            try{using(var w=new StreamWriter(store.Path("discord.log"),true))w.Write(R26StatsJson.Utc(DateTime.UtcNow)+" "+(sent?"sent":"failed")+" "+job.Kind+" "+job.Label+" "+note+"\n");}catch(IOException){}
            if(sent){if(File.Exists(from))File.Delete(from);return;}
            string to=store.Path("outbox","failed",job.File);Directory.CreateDirectory(Path.GetDirectoryName(to));if(File.Exists(to))File.Delete(to);if(File.Exists(from))File.Move(from,to);
        }
        public static byte[] Multipart(R26StatsStore store,Job job,string boundary)
        {
            using(var m=new MemoryStream()){
                Action<string> text=delegate(string s){var bytes=Encoding.UTF8.GetBytes(s);m.Write(bytes,0,bytes.Length);};
                text("--"+boundary+"\r\nContent-Disposition: form-data; name=\"payload_json\"\r\nContent-Type: application/json\r\n\r\n");text(job.PayloadJson);text("\r\n");
                for(int i=0;i<job.Files.Count;i++){var f=job.Files[i];string path=store.Path(f.Path.Split('/'));if(!File.Exists(path))continue;var bytes=File.ReadAllBytes(path);
                    text("--"+boundary+"\r\nContent-Disposition: form-data; name=\"files["+i+"]\"; filename=\""+f.Name+"\"\r\nContent-Type: "+f.Type+"\r\n\r\n");m.Write(bytes,0,bytes.Length);text("\r\n");}
                text("--"+boundary+"--\r\n");return m.ToArray();
            }
        }
        // Retry policy: 429 honours retry_after; 5xx, timeouts and no network back off 30 s doubling to 30 min;
        // other 4xx are permanent (bad or deleted webhook, rejected payload) and move the job to outbox/failed.
        public static double Backoff(int attempts){return Math.Min(1800,30*Math.Pow(2,Math.Max(0,Math.Min(10,attempts-1))));}
        public static double RetryAfter(string body,double fallback)
        {
            try{var d=R26StatsJson.Parse(body??"") as Dictionary<string,object>;object v;if(d!=null&&d.TryGetValue("retry_after",out v)&&v is double)return Math.Max(1,Math.Min(3600,(double)v));}catch(FormatException){}
            return fallback;
        }
    }
}
