#if UNITY_6000_0_OR_NEWER && UNITY_EDITOR
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// THE AFTERPARTY in the laboratory: whole evenings until everybody lies on the floor.
    ///   partylook lineup=0 upto=5            pictures of one evening
    ///   party lineup=0..5 or all, skill=.5 players=1 level=1 n=20 most=2400 [trace] [set=PurseMore:3.4,Press0:9]
    /// </summary>
    internal sealed partial class PitLab
    {
        IEnumerator Party(Dictionary<string, string> o)
        {
            string which = Get(o, "lineup", "all"); int n = (int)Num(o, "n", 20), players = (int)Num(o, "players", 1), level = (int)Num(o, "level", 1), seed = (int)Num(o, "seed", 0); float skill = Num(o, "skill", .5f), most = Num(o, "most", 2400f); bool trace = o.ContainsKey("trace");
            foreach (string s in Get(o, "set", "").Split(',')) { int cut = s.IndexOf(':'); if (cut < 0) continue; var field = typeof(Floors.AfterParty).GetField(s.Substring(0, cut), System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public); if (field == null) throw new Exception("no number " + s); field.SetValue(null, float.Parse(s.Substring(cut + 1), System.Globalization.CultureInfo.InvariantCulture)); }
            var bands = new List<int>(); if (which == "all") for (int i = 0; i < Floors.AfterParty.LineUps.Length; i++) bands.Add(i); else foreach (string w in which.Split(',')) bands.Add(int.Parse(w)); var all = new List<int>(); float allTime = 0f; var ends = new Dictionary<string, int>(StringComparer.Ordinal); float slice = Time.realtimeSinceStartup;
            foreach (int band in bands)
            {
                Floors.AfterParty.Tonight = band; yield return Open(Floors.AfterParty.Name, level, true); var waves = new List<int>(); float time = 0f; int kills = 0; var pain = new Dictionary<string, float>(); int stuck = 0; float longest = 0f; string kinds = Run.FoeModels.Count + " kinds";
                for (int run = 0; run < n; run++)
                {
                    if (run > 0) yield return Open(Floors.AfterParty.Name, level, true); var party = (Floors.AfterParty)Run.Script; party.Seed(run * 31 + band * 7 + seed); for (int i = 0; i < players; i++) Man(skill, run * 7 + i + seed, null); PitBrain.Seed(run * 13 + 5 + seed); foreach (var b in Run.Bodies) b.Save(); party.Begin(0); float seconds = 0f, waveAt = 0f, began = -1f; int told = 0; int wave = 0; var times = "";
                    while (!party.Over && seconds < most)
                    {
                        Tick(); seconds += Dt; if (party.Wave != wave) { if (wave > 0) { times += F(seconds - waveAt) + (trace ? "(" + party.LastTitle + ") " : " "); longest = Mathf.Max(longest, seconds - waveAt); if (trace && run == 0) { string kit = ""; foreach (PitPuppet p in Run.Bodies) kit += F(p.Health) + "+" + F(p.Armor) + " " + p.Pilot.Bag + Wears(p) + "| "; Say("   wave " + wave + " " + party.LastTitle + " took " + F(seconds - waveAt) + " s; " + kit); } } else began = seconds; wave = party.Wave; waveAt = seconds; }
                        if (trace && wave > 0 && told != wave && seconds - waveAt > 110f) { told = wave; Say("   run " + run + " LONG wave " + wave + " " + party.LastTitle + "; " + party.State + "; " + Where() + Left()); }
                        if (Time.realtimeSinceStartup - slice > .2f) { yield return null; slice = Time.realtimeSinceStartup; }
                    }
                    if (!party.Over) { stuck++; Say("   run " + run + " still going in wave " + wave + " after " + F(seconds) + " s; " + party.State + "; " + Where() + Left()); }
                    string last = ""; foreach (PitPuppet p in Run.Bodies) { last = p.Last; foreach (var k in p.By) { float v; pain.TryGetValue(k.Key, out v); pain[k.Key] = v + k.Value; } } int e; ends.TryGetValue(last, out e); ends[last] = e + 1; waves.Add(party.Reached); all.Add(party.Reached); time += seconds - Mathf.Max(0f, began); allTime += seconds; kills += party.Kills; if (trace) Say("   run " + run + ": wave " + party.Reached + " in " + F(seconds) + " s by " + last + "; " + times);
                }
                waves.Sort(); var who = new List<KeyValuePair<string, float>>(pain); who.Sort((a, b) => b.Value.CompareTo(a.Value)); string by = ""; for (int i = 0; i < Mathf.Min(7, who.Count); i++) by += who[i].Key + " " + F(who[i].Value / n / players) + ", "; Say("   " + Floors.AfterParty.LineUps[band].Name.PadRight(15) + " wave " + Spread(waves) + "  " + F(time / n / 60f, "0.0") + " min  " + F(kills / (float)n) + " kills  " + kinds + (stuck > 0 ? "  STILL GOING " + stuck : "") + "  longest wave " + F(longest) + " s; hurt by " + by);
            }
            all.Sort(); var end = new List<KeyValuePair<string, int>>(ends); end.Sort((a, b) => b.Value.CompareTo(a.Value)); string by2 = ""; for (int i = 0; i < Mathf.Min(10, end.Count); i++) by2 += end[i].Key + " " + end[i].Value + ", "; Say("   ALL: skill " + F(skill, "0.00") + " level " + level + " players " + players + ": wave " + Spread(all) + "  " + F(allTime / all.Count / 60f, "0.0") + " min; ended by " + by2); Floors.AfterParty.Tonight = -1;
        }
        /// <summary>partylook lineup=0 upto=5 every=0: pictures of one evening: lobby, every wave (its start, its middle), the bar with its gifts, the arm at work.</summary>
        IEnumerator PartyLook(Dictionary<string, string> o)
        {
            Floors.AfterParty.Tonight = (int)Num(o, "lineup", 0); int upto = (int)Num(o, "upto", 5), w = (int)Num(o, "w", 1280), h = w * 9 / 16, level = (int)Num(o, "level", 1), start = (int)Num(o, "start", 0); yield return Open(Floors.AfterParty.Name, level, false); var party = (Floors.AfterParty)Run.Script; party.Seed((int)Num(o, "seed", 3)); PitBrain.Seed((int)Num(o, "seed", 3)); var man = Man(Num(o, "skill", .85f), 3, null); man.Save(); party.Begin(start); string dir = Path.Combine(Out, "party" + Floors.AfterParty.Tonight); Directory.CreateDirectory(dir);
            int wave = -1, shot = 0; float since = 0f, total = 0f; bool quiet = true; var due = new List<float>(); string what = "lobby"; due.Add(1.5f); due.Add(4f);
            while (!party.Over && party.Wave <= upto && total < 1500f)
            {
                Tick(); since += Dt; total += Dt; if (party.Wave != wave) { wave = party.Wave; if (wave > 0) { since = 0f; due.Clear(); what = "w" + wave.ToString("00") + "-bar"; if (wave > 1) { due.Add(1.6f); due.Add(3.2f); due.Add(5f); } quiet = true; } }
                if (quiet && wave > 0 && Run.Alive > 0) { quiet = false; since = 0f; due.Clear(); what = "w" + wave.ToString("00"); due.Add(2f); due.Add(9f); due.Add(16f); due.Add(24f); }
                if (due.Count == 0 || since < due[0]) { if (((int)(total / Dt)) % 90 == 0) yield return null; continue; }
                due.RemoveAt(0); for (int cam = 0; cam < 2; cam++)
                {
                    Vector3 from, look; float fov = 80f; if (cam == 0) { var back = -PitNav.Flat(man.Look).normalized; from = man.Head + back * 1.6f + Vector3.up * .35f + Vector3.Cross(Vector3.up, back) * .5f; RaycastHit hit; if (Physics.Linecast(man.Head, from, out hit, Run.Floor.Mask)) from = Vector3.Lerp(man.Head, hit.point, .85f); look = man.Head + man.Look * 4f; } else if (wave <= 0) continue; else { from = party.Center + new Vector3(shot % 4 < 2 ? 8.5f : -8.5f, 4.9f, -8f); look = party.Center + new Vector3(0f, 2.4f, 2f); fov = 88f; }
                    Run.Fx.Step(Dt, from, Quaternion.LookRotation(look - from)); Run.Floor.Cull(cam == 0 ? man.Head : from); foreach (var f in Run.Foes) f.Rig.Step(0f); var picture = new Texture2D(w, h, TextureFormat.RGB24, false); Shoot(picture, 0, 0, w, h, from, look, fov); Save(picture, Path.Combine(dir, what + "-" + shot.ToString("00") + (cam == 0 ? "-eye" : "-hall") + ".jpg")); yield return null;
                }
                shot++;
            }
            if (Num(o, "worn", 1) > 0) { var wear = man.Wear; int[] some = { 0, 3, 6, 9, 1, 11, 3, 6, 3 }; foreach (int k in some) wear.Put(k); var hand = man.Head + man.Look * .5f - Vector3.up * .15f; var turn = Quaternion.LookRotation(PitNav.Flat(Quaternion.Euler(0, -40, 0) * man.Look).normalized, -man.Look); party.Pin(hand, turn, true, Dt); var eye2 = hand + turn * Vector3.up * .45f - turn * Vector3.forward * .18f; Run.Fx.Step(Dt, eye2, Quaternion.LookRotation(hand - turn * Vector3.forward * .18f - eye2)); Run.Floor.Cull(man.Head); var close = new Texture2D(w, h, TextureFormat.RGB24, false); Shoot(close, 0, 0, w, h, eye2, hand - turn * Vector3.forward * .18f, 60f); Save(close, Path.Combine(dir, "worn.jpg")); }
            Say("   " + shot + " moments in " + dir + ", wave " + party.Wave + ", " + F(total) + " s; " + man.Pilot.Bag + Wears(man)); Floors.AfterParty.Tonight = -1;
        }
        string Left() { string s = ""; foreach (var f in Run.Foes) if (!f.Dead) s += f.Kind + " hp " + F(f.Hp) + " " + (f.Pos - PitStage.Home).ToString("0.0") + " " + f.Mood + "; "; return s; }
        string Where() { string s = ""; foreach (PitPuppet p in Run.Bodies) s += "man at " + (p.Feet - PitStage.Home).ToString("0.0") + " health " + F(p.Health) + (p.Down ? " DOWN " + F(p.DownFor) : "") + (p.Here ? "" : " AWAY") + " room " + Run.Floor.RoomAt(p.Feet) + "; "; return s; }
        static string Wears(PitBody b) { string s = " ["; if (b.Wear != null) for (int i = 0; i < PitWear.Kinds; i++) if (b.Wear[i] > 0) s += PitWear.Ids[i] + (b.Wear[i] > 1 ? "x" + b.Wear[i] : "") + " "; return s + "]"; }
        static string Spread(List<int> l) { float sum = 0f; foreach (int v in l) sum += v; return "avg " + F(sum / l.Count, "0.0") + " (low " + l[0] + ", quarter " + l[l.Count / 4] + ", middle " + l[l.Count / 2] + ", three quarters " + l[l.Count * 3 / 4] + ", best " + l[l.Count - 1] + ")"; }
    }
}
#endif
