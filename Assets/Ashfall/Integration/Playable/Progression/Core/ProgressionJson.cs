using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;

namespace Ashfall.Integration.Playable.Progression
{
    /// <summary>
    /// 0.3.0 progression: a small JSON reader and writer with no Unity dependency, so the catalog, the profile and their
    /// tests compile outside the editor (tools/speed-progression/tests). Values are null, bool, double, string,
    /// List&lt;object&gt; and Dictionary&lt;string,object&gt;. Objects keep their key order, so a profile written back keeps the
    /// fields a newer build added, in place.
    /// </summary>
    public static class ProgressionJson
    {
        static readonly CultureInfo Inv = CultureInfo.InvariantCulture;

        // ---------- reader ----------
        public static object Parse(string text)
        {
            if (text == null) throw new FormatException("json-null");
            int i = 0;
            if (text.Length > 0 && text[0] == '\uFEFF') i = 1;
            var v = Value(text, ref i);
            Ws(text, ref i);
            if (i != text.Length) throw new FormatException("json-trailing at " + i);
            return v;
        }

        static void Ws(string s, ref int i)
        {
            while (i < s.Length)
            {
                char c = s[i];
                if (c == ' ' || c == '\n' || c == '\r' || c == '\t') { i++; continue; }
                // Line comments are allowed in the shipped catalog for notes; the profile never contains any.
                if (c == '/' && i + 1 < s.Length && s[i + 1] == '/') { while (i < s.Length && s[i] != '\n') i++; continue; }
                break;
            }
        }

        static object Value(string s, ref int i)
        {
            Ws(s, ref i);
            if (i >= s.Length) throw new FormatException("json-eof");
            char c = s[i];
            if (c == '{')
            {
                var d = new Dictionary<string, object>(StringComparer.Ordinal); i++; Ws(s, ref i);
                if (i < s.Length && s[i] == '}') { i++; return d; }
                while (true)
                {
                    Ws(s, ref i); string k = Str(s, ref i); Ws(s, ref i);
                    if (i >= s.Length || s[i] != ':') throw new FormatException("json-colon at " + i);
                    i++; d[k] = Value(s, ref i); Ws(s, ref i);
                    if (i >= s.Length) throw new FormatException("json-eof");
                    if (s[i] == ',') { i++; continue; }
                    if (s[i] == '}') { i++; return d; }
                    throw new FormatException("json-object at " + i);
                }
            }
            if (c == '[')
            {
                var a = new List<object>(); i++; Ws(s, ref i);
                if (i < s.Length && s[i] == ']') { i++; return a; }
                while (true)
                {
                    a.Add(Value(s, ref i)); Ws(s, ref i);
                    if (i >= s.Length) throw new FormatException("json-eof");
                    if (s[i] == ',') { i++; continue; }
                    if (s[i] == ']') { i++; return a; }
                    throw new FormatException("json-array at " + i);
                }
            }
            if (c == '"') return Str(s, ref i);
            if (string.CompareOrdinal(s, i, "true", 0, 4) == 0) { i += 4; return true; }
            if (string.CompareOrdinal(s, i, "false", 0, 5) == 0) { i += 5; return false; }
            if (string.CompareOrdinal(s, i, "null", 0, 4) == 0) { i += 4; return null; }
            int start = i;
            while (i < s.Length && ("+-.eE".IndexOf(s[i]) >= 0 || (s[i] >= '0' && s[i] <= '9'))) i++;
            double v;
            if (i == start || !double.TryParse(s.Substring(start, i - start), NumberStyles.Float, Inv, out v)) throw new FormatException("json-number at " + start);
            return v;
        }

        static string Str(string s, ref int i)
        {
            if (i >= s.Length || s[i] != '"') throw new FormatException("json-string at " + i);
            i++; var b = new StringBuilder();
            while (i < s.Length)
            {
                char c = s[i++];
                if (c == '"') return b.ToString();
                if (c != '\\') { b.Append(c); continue; }
                if (i >= s.Length) break;
                char e = s[i++];
                switch (e)
                {
                    case 'n': b.Append('\n'); break;
                    case 'r': b.Append('\r'); break;
                    case 't': b.Append('\t'); break;
                    case 'b': b.Append('\b'); break;
                    case 'f': b.Append('\f'); break;
                    case 'u':
                        if (i + 4 > s.Length) throw new FormatException("json-escape");
                        b.Append((char)int.Parse(s.Substring(i, 4), NumberStyles.HexNumber, Inv)); i += 4; break;
                    default: b.Append(e); break;
                }
            }
            throw new FormatException("json-eof in string");
        }

        // ---------- writer ----------
        public static string Write(object value, bool pretty = true)
        {
            var b = new StringBuilder(4096);
            WriteValue(b, value, pretty, 0);
            if (pretty) b.Append('\n');
            return b.ToString();
        }

        static void Indent(StringBuilder b, bool pretty, int depth) { if (pretty) { b.Append('\n'); b.Append(' ', depth * 2); } }

        static void WriteValue(StringBuilder b, object v, bool pretty, int depth)
        {
            if (v == null) { b.Append("null"); return; }
            if (v is string) { WriteString(b, (string)v); return; }
            if (v is bool) { b.Append((bool)v ? "true" : "false"); return; }
            if (v is double || v is float || v is int || v is long || v is decimal)
            {
                double d = Convert.ToDouble(v, Inv);
                if (double.IsNaN(d) || double.IsInfinity(d)) { b.Append("null"); return; }
                if (Math.Abs(d) < 9e15 && d == Math.Floor(d)) b.Append(((long)d).ToString(Inv));
                else b.Append(d.ToString("R", Inv));
                return;
            }
            var dict = v as Dictionary<string, object>;
            if (dict != null)
            {
                if (dict.Count == 0) { b.Append("{}"); return; }
                b.Append('{'); bool first = true;
                foreach (var kv in dict)
                {
                    if (!first) b.Append(','); first = false;
                    Indent(b, pretty, depth + 1); WriteString(b, kv.Key); b.Append(pretty ? ": " : ":");
                    WriteValue(b, kv.Value, pretty, depth + 1);
                }
                Indent(b, pretty, depth); b.Append('}');
                return;
            }
            var list = v as System.Collections.IList;
            if (list != null)
            {
                if (list.Count == 0) { b.Append("[]"); return; }
                // Short lists of plain values stay on one line (ids, star lists).
                bool flat = true; foreach (var x in list) if (x is Dictionary<string, object> || x is System.Collections.IList) { flat = false; break; }
                b.Append('['); bool first = true;
                foreach (var x in list)
                {
                    if (!first) b.Append(flat && pretty ? ", " : ","); first = false;
                    if (!flat) Indent(b, pretty, depth + 1);
                    WriteValue(b, x, pretty, depth + 1);
                }
                if (!flat) Indent(b, pretty, depth);
                b.Append(']');
                return;
            }
            WriteString(b, Convert.ToString(v, Inv));
        }

        static void WriteString(StringBuilder b, string v)
        {
            b.Append('"');
            foreach (char c in v)
            {
                switch (c)
                {
                    case '"': b.Append("\\\""); break;
                    case '\\': b.Append("\\\\"); break;
                    case '\n': b.Append("\\n"); break;
                    case '\r': b.Append("\\r"); break;
                    case '\t': b.Append("\\t"); break;
                    default:
                        if (c < 32) b.Append("\\u").Append(((int)c).ToString("x4", Inv));
                        else b.Append(c);
                        break;
                }
            }
            b.Append('"');
        }

        // ---------- typed helpers ----------
        public static Dictionary<string, object> Obj(object v) { return v as Dictionary<string, object>; }
        public static Dictionary<string, object> Obj(Dictionary<string, object> d, string key)
        { object v; return d != null && d.TryGetValue(key, out v) ? v as Dictionary<string, object> : null; }
        public static List<object> Arr(Dictionary<string, object> d, string key)
        { object v; return d != null && d.TryGetValue(key, out v) ? v as List<object> : null; }
        public static string Str(Dictionary<string, object> d, string key)
        { object v; return d != null && d.TryGetValue(key, out v) ? v as string : null; }
        public static double Num(Dictionary<string, object> d, string key, double fallback)
        { object v; return d != null && d.TryGetValue(key, out v) && v is double ? (double)v : fallback; }
        public static long Long(Dictionary<string, object> d, string key, long fallback)
        { object v; return d != null && d.TryGetValue(key, out v) && v is double ? (long)Math.Round((double)v) : fallback; }
        public static int Int(Dictionary<string, object> d, string key, int fallback)
        { return (int)Long(d, key, fallback); }
        public static bool Bool(Dictionary<string, object> d, string key, bool fallback)
        { object v; return d != null && d.TryGetValue(key, out v) && v is bool ? (bool)v : fallback; }
        public static double[] Nums(Dictionary<string, object> d, string key, double[] fallback)
        {
            var a = Arr(d, key); if (a == null) return fallback;
            var r = new double[a.Count]; for (int i = 0; i < a.Count; i++) r[i] = a[i] is double ? (double)a[i] : 0; return r;
        }
        public static Dictionary<string, object> Ensure(Dictionary<string, object> d, string key)
        {
            object v; var o = d.TryGetValue(key, out v) ? v as Dictionary<string, object> : null;
            if (o == null) { o = new Dictionary<string, object>(StringComparer.Ordinal); d[key] = o; }
            return o;
        }
        public static List<object> EnsureList(Dictionary<string, object> d, string key)
        {
            object v; var o = d.TryGetValue(key, out v) ? v as List<object> : null;
            if (o == null) { o = new List<object>(); d[key] = o; }
            return o;
        }
    }
}
