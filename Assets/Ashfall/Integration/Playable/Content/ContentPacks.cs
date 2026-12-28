#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Text;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Networking;
namespace Ashfall.Integration.Playable
{
    /// <summary>
    /// 0.3.2: the big content (maps, painted guns, outfits) ships beside the app in pack files, so the app itself stays
    /// small and new content is a new or bigger pack. A pack is a plain zip whose names start below PlayableR23/.
    /// The build writes the list of the packs it was made with into Resources/ContentPacks.json; an empty list means
    /// "everything is inside the app" (editor, desktop, one-file Quest build). Only packs on that list are ever read,
    /// and each must carry the content id the list names, so an old or half copied pack is reported, never half used.
    /// Desktop and editor tests read packs with: -contentPacks &lt;folder with packs.json and the packs&gt;
    /// 0.5.3: a pack that is not beside the app, or not the right one there, is read where it lies inside the app file itself, as
    /// assets/packs/&lt;file&gt;, stored and not squeezed (tools/one-file.py): one file to install on the headset without a computer.
    /// </summary>
    public static class ContentPacks
    {
        public const string Root="PlayableR23/";
        const string ListName="packs.json",Argument="-contentPacks";
        [Serializable] public sealed class PackList{public int version;public PackRow[] packs;}
        [Serializable] public sealed class PackRow{public string name,file,id;public long bytes;public int files;public string[] folders;}
        internal sealed class Entry{public string Pack,Name;public long Base,Offset,Packed,Size;public uint Crc;public bool Deflated;}
        public const string Inside="assets/packs/";
        static Dictionary<string,Entry> entries;static string problem,folder;static int packCount,insideCount;
        static readonly object gate=new object();
        /// <summary>True when content comes from pack files (never in a one-file build).</summary>
        public static bool Active{get{Open();return entries.Count>0;}}
        /// <summary>What to tell the player when a pack is missing, old or damaged; null when all is well.</summary>
        public static string Problem{get{Open();return problem;}}
        public static int Files{get{Open();return entries.Count;}}
        public static string Summary{get{Open();return packCount==0?"content: inside the app":"content: "+packCount+" packs, "+entries.Count+" files in "+(insideCount==packCount?"the app file":folder+(insideCount>0?", "+insideCount+" of them in the app file":""));}}
        internal static IEnumerable<Entry> All{get{Open();return entries.Values;}}
        static uint[] crcTable;
        /// <summary>The zip checksum (checks and tests; the game relies on the pack's size and content id).</summary>
        internal static uint Crc(byte[] data)
        {
            var table=crcTable;if(table==null){table=new uint[256];for(uint n=0;n<256;n++){uint c=n;for(int k=0;k<8;k++)c=(c&1)!=0?0xEDB88320u^(c>>1):c>>1;table[n]=c;}crcTable=table;}
            uint crc=0xFFFFFFFF;for(int i=0;i<data.Length;i++)crc=table[(crc^data[i])&255]^(crc>>8);return crc^0xFFFFFFFF;
        }
        // Main thread the first time (Resources and the Android call below need it); the loop calls it at start-up.
        public static void Open()
        {
            if(entries!=null)return;
            lock(gate)
            {
                if(entries!=null)return;var found=new Dictionary<string,Entry>(StringComparer.Ordinal);
                try{Collect(found);}catch(Exception error){problem="GAME FILES COULD NOT BE READ. INSTALL THE GAME AGAIN.";Debug.LogError("CONTENT PACKS: "+error);}
                entries=found;
            }
            ContentFile.ClearLeftovers();Debug.Log("CONTENT PACKS: "+Summary+(problem==null?"":" PROBLEM: "+problem));
        }
        static void Collect(Dictionary<string,Entry> found)
        {
            string text=null,argument=ArgumentFolder();
            string app=Application.platform==RuntimePlatform.Android?Application.dataPath:argument!=null&&argument.EndsWith(".apk",StringComparison.OrdinalIgnoreCase)?argument:null; // an app file as the argument: tests of the one-file install
            if(argument!=null){folder=app!=null?argument+".beside":argument;text=File.ReadAllText(app!=null?argument+"."+ListName:Path.Combine(folder,ListName));}
            else if(Application.platform==RuntimePlatform.Android){var asset=Resources.Load<TextAsset>("ContentPacks");if(asset!=null)text=asset.text;}
            if(string.IsNullOrEmpty(text))return;
            var list=JsonUtility.FromJson<PackList>(text);if(list==null||list.version!=1||list.packs==null)throw new InvalidDataException("pack list");
            if(list.packs.Length==0)return;if(folder==null)folder=AndroidFolder();packCount=list.packs.Length;
            var missing=new List<string>();var wrong=new List<string>();
            foreach(var row in list.packs)
            {
                string path=Path.Combine(folder,row.file);bool beside=File.Exists(path);var part=beside?Fitting(row,path,0,new FileInfo(path).Length):null;
                if(part==null)
                {
                    long start,length;bool inside=FindInside(app,row.file,out start,out length);
                    if(inside)part=Fitting(row,app,start,length);if(part!=null)insideCount++;
                    if(!beside&&!inside){missing.Add(row.name);Debug.LogError("CONTENT PACKS: "+path+" is not there");continue;}
                    if(part==null){wrong.Add(row.name);continue;}
                }
                foreach(var entry in part)found.Add(entry.Name,entry);
            }
            // The error sheet shows up to 76 characters.
            if(missing.Count>0)problem="GAME FILES MISSING: "+string.Join(", ",missing.ToArray()).ToUpperInvariant()+". INSTALL THE GAME AGAIN.";
            else if(wrong.Count>0)problem="GAME FILES DO NOT MATCH: "+string.Join(", ",wrong.ToArray()).ToUpperInvariant()+". INSTALL AGAIN.";
        }
        /// <summary>The pack's table of contents when it is exactly the pack this app was built with, else null and a line in the log.</summary>
        static List<Entry> Fitting(PackRow row,string path,long start,long length)
        {
            try
            {
                string id;var part=ReadDirectory(path,start,length,out id);if(length==row.bytes&&id==row.id&&part.Count==row.files)return part;
                Debug.LogError("CONTENT PACKS: "+row.file+" in "+path+" is another version: "+length+" bytes, id "+id+", "+part.Count+" files; expected "+row.bytes+", "+row.id+", "+row.files);
            }
            catch(Exception error){Debug.LogError("CONTENT PACKS: "+row.file+" in "+path+": "+error);}
            return null;
        }
        static List<Entry> appFiles;
        static bool FindInside(string app,string file,out long start,out long length)
        {
            start=length=0;if(string.IsNullOrEmpty(app)||!File.Exists(app))return false;
            if(appFiles==null){string none;try{appFiles=ReadDirectory(app,0,new FileInfo(app).Length,out none);appFiles.RemoveAll(e=>!e.Name.StartsWith(Inside,StringComparison.Ordinal));}catch(Exception error){Debug.LogWarning("CONTENT PACKS: "+app+": "+error.Message);appFiles=new List<Entry>();}}
            foreach(var entry in appFiles)if(entry.Name==Inside+file&&!entry.Deflated)
            {
                using(var stream=new FileStream(app,FileMode.Open,FileAccess.Read,FileShare.Read)){stream.Position=entry.Offset;var head=new byte[30];Fill(stream,head);if(BitConverter.ToUInt32(head,0)!=0x04034b50)return false;start=entry.Offset+30+BitConverter.ToUInt16(head,26)+BitConverter.ToUInt16(head,28);}
                length=entry.Size;return true;
            }
            return false;
        }
        static string ArgumentFolder()
        {
            if(Application.platform==RuntimePlatform.Android)return null;
            var args=Environment.GetCommandLineArgs();for(int i=0;i+1<args.Length;i++)if(args[i]==Argument)return Path.GetFullPath(args[i+1]);return null;
        }
        // The store puts required asset files in the app's own obb folder; the app may read it without any permission.
        static string AndroidFolder()
        {
#if UNITY_ANDROID && !UNITY_EDITOR
            using(var player=new AndroidJavaClass("com.unity3d.player.UnityPlayer"))using(var activity=player.GetStatic<AndroidJavaObject>("currentActivity"))
            using(var directory=activity.Call<AndroidJavaObject>("getObbDir"))return directory.Call<string>("getAbsolutePath");
#else
            throw new PlatformNotSupportedException();
#endif
        }
        /// <summary>The pack entry behind a content address (a full StreamingAssets path or address), or null when the app itself holds the file.</summary>
        internal static Entry Find(string url)
        {
            Open();if(entries.Count==0||url==null)return null;int at=url.LastIndexOf("/"+Root,StringComparison.Ordinal);if(at<0)return null;
            string name=url.Substring(at+1+Root.Length);if(name.IndexOf('%')>=0)name=Uri.UnescapeDataString(name);
            Entry entry;return entries.TryGetValue(name,out entry)?entry:null;
        }
        /// <summary>Reads a content file at once (desktop and tests; the headset reads through ContentRequest).</summary>
        public static byte[] ReadNow(string path){var entry=Find(path);return entry==null?File.ReadAllBytes(path):Read(entry);}
        // Any thread.
        internal static byte[] Read(Entry entry)
        {
            var result=new byte[entry.Size];int done=0;
            using(var stream=OpenEntry(entry))while(done<result.Length){int read=stream.Read(result,done,result.Length-done);if(read<=0)throw new EndOfStreamException(entry.Name+" ends early in its pack");done+=read;}
            return result;
        }
        internal static Stream OpenEntry(Entry entry)
        {
            var file=new FileStream(entry.Pack,FileMode.Open,FileAccess.Read,FileShare.Read,1<<16);
            try
            {
                long at=entry.Base+entry.Offset;file.Position=at;var head=new byte[30];Fill(file,head);
                if(BitConverter.ToUInt32(head,0)!=0x04034b50)throw new InvalidDataException(entry.Name+": damaged pack");
                long start=at+30+BitConverter.ToUInt16(head,26)+BitConverter.ToUInt16(head,28);
                var part=new Part(file,start,entry.Packed);return entry.Deflated?new DeflateStream(part,CompressionMode.Decompress):(Stream)part;
            }
            catch{file.Dispose();throw;}
        }
        static void Fill(Stream stream,byte[] target){int done=0;while(done<target.Length){int read=stream.Read(target,done,target.Length-done);if(read<=0)throw new EndOfStreamException("pack ends early");done+=read;}}
        // The zip's own table of contents (packs stay below 2 GB, so no zip64). The content id is the zip comment.
        internal static List<Entry> ReadDirectory(string path,out string id){return ReadDirectory(path,0,new FileInfo(path).Length,out id);}
        internal static List<Entry> ReadDirectory(string path,long start,long length,out string id)
        {
            using(var file=new FileStream(path,FileMode.Open,FileAccess.Read,FileShare.Read))
            {
                int tailLength=(int)Math.Min(length,1024);var tail=new byte[tailLength];file.Position=start+length-tailLength;Fill(file,tail);
                int end=-1;for(int i=tailLength-22;i>=0;i--)if(BitConverter.ToUInt32(tail,i)==0x06054b50&&i+22+BitConverter.ToUInt16(tail,i+20)==tailLength){end=i;break;}
                if(end<0)throw new InvalidDataException("no table of contents (cut off?)");
                int count=BitConverter.ToUInt16(tail,end+10);uint size=BitConverter.ToUInt32(tail,end+12),offset=BitConverter.ToUInt32(tail,end+16);
                id=Encoding.ASCII.GetString(tail,end+22,tailLength-end-22);
                var table=new byte[size];file.Position=start+offset;Fill(file,table);var result=new List<Entry>(count);int at=0;
                for(int i=0;i<count;i++)
                {
                    if(BitConverter.ToUInt32(table,at)!=0x02014b50)throw new InvalidDataException("damaged table of contents");
                    int method=BitConverter.ToUInt16(table,at+10),nameLength=BitConverter.ToUInt16(table,at+28),extra=BitConverter.ToUInt16(table,at+30),comment=BitConverter.ToUInt16(table,at+32);
                    if(method!=0&&method!=8)throw new InvalidDataException("unknown packing "+method);
                    result.Add(new Entry{Pack=path,Base=start,Name=Encoding.UTF8.GetString(table,at+46,nameLength),Deflated=method==8,Crc=BitConverter.ToUInt32(table,at+16),Packed=BitConverter.ToUInt32(table,at+20),Size=BitConverter.ToUInt32(table,at+24),Offset=BitConverter.ToUInt32(table,at+42)});
                    at+=46+nameLength+extra+comment;
                }
                return result;
            }
        }
        // One entry's bytes inside the pack file.
        sealed class Part:Stream
        {
            readonly Stream file;readonly long length;long done;
            public Part(Stream file,long start,long length){this.file=file;this.length=length;file.Position=start;}
            public override int Read(byte[] buffer,int offset,int count){int want=(int)Math.Min(count,length-done);if(want<=0)return 0;int read=file.Read(buffer,offset,want);done+=read;return read;}
            public override bool CanRead{get{return true;}}public override bool CanSeek{get{return false;}}public override bool CanWrite{get{return false;}}
            public override long Length{get{return length;}}public override long Position{get{return done;}set{throw new NotSupportedException();}}
            public override void Flush(){}public override long Seek(long offset,SeekOrigin origin){throw new NotSupportedException();}
            public override void SetLength(long value){throw new NotSupportedException();}public override void Write(byte[] buffer,int offset,int count){throw new NotSupportedException();}
            protected override void Dispose(bool disposing){if(disposing)file.Dispose();base.Dispose(disposing);}
        }
    }
    /// <summary>
    /// "Read this content file": the same surface as UnityWebRequest.Get, so callers look the same whether the file is
    /// inside the app or in a pack. Packed files are read and unpacked on a worker thread.
    /// </summary>
    public sealed class ContentRequest:IDisposable
    {
        public sealed class Body
        {
            readonly ContentRequest owner;string decoded;internal Body(ContentRequest owner){this.owner=owner;}
            public byte[] data{get{return owner.inner!=null?owner.inner.downloadHandler.data:owner.bytes;}}
            public string text{get{return owner.inner!=null?owner.inner.downloadHandler.text:decoded??(decoded=owner.bytes==null?"":Encoding.UTF8.GetString(owner.bytes));}}
        }
        readonly UnityWebRequest inner;readonly ContentPacks.Entry entry;readonly Body body;Task<byte[]> work;byte[] bytes;string failure;bool settled,aborted;
        public string url{get;private set;}
        ContentRequest(string url){this.url=url;body=new Body(this);entry=ContentPacks.Find(url);if(entry==null)inner=UnityWebRequest.Get(url);}
        public static ContentRequest Get(string url){return new ContentRequest(url);}
        public int timeout{set{if(inner!=null)inner.timeout=value;}}
        // Not the request itself: some loaders walk nested steps by hand and dispose each one when it ends, before its data is read.
        sealed class Wait:CustomYieldInstruction{readonly ContentRequest owner;public Wait(ContentRequest owner){this.owner=owner;}public override bool keepWaiting{get{return !owner.isDone;}}}
        /// <summary>Yield the result: the engine's own operation for a file in the app, a plain wait for a packed one.</summary>
        public object SendWebRequest()
        {
            if(inner!=null)return inner.SendWebRequest();
            if(work==null)work=Task.Run(()=>ContentPacks.Read(entry));return new Wait(this);
        }
        void Settle()
        {
            if(settled||work==null||!work.IsCompleted)return;settled=true;
            if(work.IsFaulted)failure=work.Exception.GetBaseException().Message;else if(!work.IsCanceled)bytes=work.Result;
        }
        public bool isDone{get{if(inner!=null)return inner.isDone;Settle();return settled||aborted;}}
        public UnityWebRequest.Result result
        {get{if(inner!=null)return inner.result;if(!isDone)return UnityWebRequest.Result.InProgress;return bytes!=null&&!aborted?UnityWebRequest.Result.Success:UnityWebRequest.Result.DataProcessingError;}}
        public string error{get{if(inner!=null)return inner.error;return result==UnityWebRequest.Result.DataProcessingError?failure??"Request aborted":null;}}
        public Body downloadHandler{get{return body;}}
        public void Abort(){if(inner!=null)inner.Abort();else aborted=true;}
        public void Dispose(){if(inner!=null)inner.Dispose();else bytes=null;}
    }
    /// <summary>
    /// For the engine's own decoders (textures decoded off the main thread, sound), which open an address themselves: a
    /// packed file is copied out to the cache folder for as long as this object lives. Files in the app pass straight through.
    /// </summary>
    public sealed class ContentFile:IDisposable
    {
        static int serial;string copy;Task work;
        /// <summary>Where to read it once this has finished; null when the copy failed.</summary>
        public string Url{get;private set;}
        ContentFile(){}
        public static ContentFile Open(string url)
        {
            var entry=ContentPacks.Find(url);if(entry==null)return new ContentFile{Url=url};
            var result=new ContentFile{copy=Path.Combine(Folder,(++serial)+Path.GetExtension(entry.Name))};string target=result.copy;
            result.work=Task.Run(()=>{Directory.CreateDirectory(Path.GetDirectoryName(target));using(var source=ContentPacks.OpenEntry(entry))using(var output=new FileStream(target,FileMode.Create,FileAccess.Write))source.CopyTo(output,1<<16);});
            return result;
        }
        static string Folder{get{return Path.Combine(Application.temporaryCachePath,"pack-files");}}
        internal static void ClearLeftovers(){try{if(Directory.Exists(Folder))Directory.Delete(Folder,true);}catch(Exception error){Debug.LogWarning("CONTENT PACKS: cache folder: "+error.Message);}}
        sealed class Wait:CustomYieldInstruction{readonly ContentFile owner;public Wait(ContentFile owner){this.owner=owner;}public override bool keepWaiting{get{return !owner.Finished();}}}
        /// <summary>Yield this before using Url.</summary>
        public object Ready{get{return new Wait(this);}}
        bool Finished()
        {
            if(work==null)return true;if(!work.IsCompleted)return false;
            if(work.IsFaulted)Debug.LogWarning("CONTENT PACKS: "+work.Exception.GetBaseException().Message);else Url=new Uri(copy).AbsoluteUri;
            work=null;return true;
        }
        // A copy still running is cleared at the next start; a finished one goes now.
        public void Dispose(){if(copy==null)return;string path=copy;copy=null;var running=work;work=null;Action delete=()=>{try{File.Delete(path);}catch(Exception){}};if(running==null||running.IsCompleted)delete();else running.ContinueWith(_=>delete());}
    }
}
#endif
