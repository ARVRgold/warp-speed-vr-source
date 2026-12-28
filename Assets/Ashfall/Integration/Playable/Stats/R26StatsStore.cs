using System;using System.Collections.Generic;using System.IO;using System.Text;
namespace Ashfall.Integration.Playable.Stats
{
    // STATS on-device files under <persistentDataPath>/stats (Unity-free; the caller supplies the root):
    //   matches/<match_id>.json   the full "ashfall.match/1" document (pretty)
    //   matches/<match_id>.csv    one row per player
    //   csv/players.csv weapons.csv kills.csv   append-only ledgers across every match
    //   index.jsonl               one compact line per match: the document reduced to this device's player
    //   session.json              the active host session window, if any
    //   sessions/<id>.json, sessions/<id>-players.csv, cards/<id>/*.png   finished session exports
    // Not thread-safe: the runtime serialises every call on its one worker thread.
    public sealed class R26StatsStore
    {
        public readonly string Root;
        public R26StatsStore(string root){Root=root;}
        public string Path(params string[] parts){var all=new string[parts.Length+1];all[0]=Root;Array.Copy(parts,0,all,1,parts.Length);return System.IO.Path.Combine(all);}
        static readonly UTF8Encoding Utf8=new UTF8Encoding(false);
        public static void WriteAtomic(string path,byte[] bytes)
        {
            Directory.CreateDirectory(System.IO.Path.GetDirectoryName(path));string tmp=path+".tmp";File.WriteAllBytes(tmp,bytes);
            if(File.Exists(path))File.Delete(path);File.Move(tmp,path);
        }
        public static void WriteText(string path,string text){WriteAtomic(path,Utf8.GetBytes(text));}
        void Append(string path,string header,IEnumerable<string> rows)
        {
            Directory.CreateDirectory(System.IO.Path.GetDirectoryName(path));bool fresh=!File.Exists(path)||new FileInfo(path).Length==0;
            using(var w=new StreamWriter(path,true,Utf8)){if(fresh)w.Write(header+"\r\n");foreach(var row in rows)w.Write(row+"\r\n");}
        }
        public bool Has(string matchId){return File.Exists(Path("matches",Safe(matchId)+".json"));}
        public static string Safe(string id){var b=new StringBuilder();foreach(char c in id??"")b.Append(Char.IsLetterOrDigit(c)||c=='-'||c=='_'?c:'_');return b.Length==0?"match":b.ToString();}
        // Saves a finished document once. selfActor is this device's player in it (null: none).
        public R26StatsMatch Save(R26StatsMatch m,string selfActor)
        {
            string id=Safe(m.MatchId);if(Has(m.MatchId))return null;
            WriteText(Path("matches",id+".json"),R26StatsJson.Write(m,true));
            WriteText(Path("matches",id+".csv"),R26StatsCsv.MatchCsv(m));
            Append(Path("csv","players.csv"),R26StatsCsv.PlayerHeader,R26StatsCsv.PlayerRows(m));
            Append(Path("csv","weapons.csv"),R26StatsCsv.WeaponHeader,R26StatsCsv.WeaponRows(m));
            Append(Path("csv","kills.csv"),R26StatsCsv.KillHeader,R26StatsCsv.KillRows(m));
            var line=IndexLine(m,selfActor);
            using(var w=new StreamWriter(Path("index.jsonl"),true,Utf8))w.Write(R26StatsJson.Write(line,false)+"\n");
            return line;
        }
        // The index keeps the header, this device's row, and team rows: enough for lifetime totals,
        // the recent-match list and per-weapon numbers without reopening every document.
        public static R26StatsMatch IndexLine(R26StatsMatch m,string selfActor)
        {
            var line=R26StatsJson.ReadMatch(R26StatsJson.Write(m,false));line.KillFeed.Clear();line.ReviveFeed.Clear();
            var self=selfActor==null?null:line.Player(selfActor);int count=line.Players.Count;
            line.Players.Clear();if(self!=null){self.Self=true;line.Players.Add(self);}
            line.PlayerCount=count;return line;
        }
        public List<R26StatsMatch> ReadIndex()
        {
            var list=new List<R26StatsMatch>();string path=Path("index.jsonl");if(!File.Exists(path))return list;
            foreach(string raw in File.ReadAllLines(path,Utf8)){string line=raw.Trim();if(line.Length==0)continue;try{var m=R26StatsJson.ReadMatch(line);foreach(var p in m.Players)p.Self=true;list.Add(m);}catch(FormatException){}catch(InvalidCastException){}}
            return list;
        }
        public R26StatsMatch Load(string matchId)
        {string path=Path("matches",Safe(matchId)+".json");return File.Exists(path)?R26StatsJson.ReadMatch(File.ReadAllText(path,Utf8)):null;}
        // ---------- session window ----------
        public sealed class Session{public string Id,Name,StartedUtc;}
        public Session ReadSession()
        {
            string path=Path("session.json");if(!File.Exists(path))return null;
            try{var d=R26StatsJson.Parse(File.ReadAllText(path,Utf8)) as Dictionary<string,object>;if(d==null)return null;object id,name,start;d.TryGetValue("id",out id);d.TryGetValue("name",out name);d.TryGetValue("started_utc",out start);
                return id is string?new Session{Id=(string)id,Name=name as string??"Session",StartedUtc=start as string}:null;}catch(FormatException){return null;}
        }
        public void WriteSession(Session s)
        {
            string path=Path("session.json");if(s==null){if(File.Exists(path))File.Delete(path);return;}
            WriteText(path,"{\"id\": \""+Safe(s.Id)+"\", \"name\": \""+(s.Name??"").Replace("\\","").Replace("\"","'")+"\", \"started_utc\": \""+s.StartedUtc+"\"}\n");
        }
        public List<R26StatsMatch> LoadSession(string sessionId)
        {
            var list=new List<R26StatsMatch>();
            foreach(var line in ReadIndex())if(line.SessionId==sessionId){var m=Load(line.MatchId);if(m!=null)list.Add(m);}
            return list;
        }
    }
}
