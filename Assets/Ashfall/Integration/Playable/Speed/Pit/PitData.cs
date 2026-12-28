#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>A small JSON reader: THE PIT's files use named maps, which Unity's own reader cannot do.</summary>
    internal sealed class PitNode
    {
        internal Dictionary<string, PitNode> Map; internal List<PitNode> List; internal string Text; internal double Number; internal bool IsNumber;
        internal static readonly PitNode None = new PitNode();

        internal PitNode this[string key] { get { PitNode n; return Map != null && Map.TryGetValue(key, out n) ? n : None; } }
        internal PitNode this[int i] { get { return List != null && i >= 0 && i < List.Count ? List[i] : None; } }
        internal int Count { get { return List != null ? List.Count : Map != null ? Map.Count : 0; } }
        internal bool Exists { get { return Map != null || List != null || Text != null || IsNumber; } }
        internal bool Has(string key) { return Map != null && Map.ContainsKey(key); }
        internal float F(float otherwise = 0f) { return IsNumber ? (float)Number : otherwise; }
        internal int I(int otherwise = 0) { return IsNumber ? (int)Math.Round(Number) : otherwise; }
        internal bool B(bool otherwise = false) { return IsNumber ? Number != 0 : otherwise; }
        internal string S(string otherwise = "") { return Text ?? otherwise; }
        internal Vector3 V3(Vector3 otherwise = default(Vector3)) { return List != null && List.Count >= 3 ? new Vector3(List[0].F(), List[1].F(), List[2].F()) : otherwise; }
        internal Color C(Color otherwise) { return List != null && List.Count >= 3 ? new Color(List[0].F(), List[1].F(), List[2].F(), 1f) : otherwise; }
        internal IEnumerable<PitNode> Rows { get { return List ?? (IEnumerable<PitNode>)Array.Empty<PitNode>(); } }
        internal IEnumerable<KeyValuePair<string, PitNode>> Pairs { get { return Map ?? (IEnumerable<KeyValuePair<string, PitNode>>)Array.Empty<KeyValuePair<string, PitNode>>(); } }

        internal static PitNode Parse(string text)
        {
            int at = 0; if (text.Length > 0 && text[0] == '\uFEFF') at = 1;
            var node = Value(text, ref at); Skip(text, ref at);
            if (at != text.Length) throw new FormatException("JSON: something follows the end at " + at);
            return node;
        }
        static void Skip(string s, ref int i) { while (i < s.Length && s[i] <= ' ') i++; }
        static PitNode Value(string s, ref int i)
        {
            Skip(s, ref i); if (i >= s.Length) throw new FormatException("JSON ends early");
            char c = s[i];
            if (c == '{')
            {
                var n = new PitNode { Map = new Dictionary<string, PitNode>(StringComparer.Ordinal) }; i++; Skip(s, ref i);
                if (s[i] == '}') { i++; return n; }
                while (true)
                {
                    Skip(s, ref i); string key = Quoted(s, ref i); Skip(s, ref i); if (s[i] != ':') throw new FormatException("JSON: ':' expected at " + i); i++;
                    n.Map[key] = Value(s, ref i); Skip(s, ref i);
                    if (s[i] == ',') { i++; continue; } if (s[i] == '}') { i++; return n; } throw new FormatException("JSON: ',' or '}' expected at " + i);
                }
            }
            if (c == '[')
            {
                var n = new PitNode { List = new List<PitNode>() }; i++; Skip(s, ref i);
                if (s[i] == ']') { i++; return n; }
                while (true)
                {
                    n.List.Add(Value(s, ref i)); Skip(s, ref i);
                    if (s[i] == ',') { i++; continue; } if (s[i] == ']') { i++; return n; } throw new FormatException("JSON: ',' or ']' expected at " + i);
                }
            }
            if (c == '"') return new PitNode { Text = Quoted(s, ref i) };
            int from = i; while (i < s.Length && ",]} \n\r\t".IndexOf(s[i]) < 0) i++;
            string word = s.Substring(from, i - from);
            if (word == "true") return new PitNode { IsNumber = true, Number = 1 };
            if (word == "false") return new PitNode { IsNumber = true, Number = 0 };
            if (word == "null") return None;
            double v; if (!double.TryParse(word, NumberStyles.Float, CultureInfo.InvariantCulture, out v)) throw new FormatException("JSON: '" + word + "' at " + from);
            return new PitNode { IsNumber = true, Number = v };
        }
        static string Quoted(string s, ref int i)
        {
            if (s[i] != '"') throw new FormatException("JSON: '\"' expected at " + i);
            i++; var b = new StringBuilder();
            while (s[i] != '"')
            {
                if (s[i] != '\\') { b.Append(s[i++]); continue; }
                char e = s[++i]; i++;
                if (e == 'n') b.Append('\n'); else if (e == 't') b.Append('\t'); else if (e == 'r') b.Append('\r');
                else if (e == 'u') { b.Append((char)int.Parse(s.Substring(i, 4), NumberStyles.HexNumber, CultureInfo.InvariantCulture)); i += 4; }
                else b.Append(e);
            }
            i++; return b.ToString();
        }
    }

    internal static class PitFiles
    {
        internal const string Folder = "PlayableR23/Pit/";
        internal static string Url(string file) { return SkyjackCourses.Url("Pit/" + file); }
        /// <summary>Small steady numbers from a text: the same on every machine (string.GetHashCode is not).</summary>
        internal static int Hash(string s) { unchecked { uint h = 2166136261; foreach (char c in s) h = (h ^ c) * 16777619; return (int)(h & 0x7fffffff); } }
    }
}
#endif
