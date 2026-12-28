#if UNITY_6000_0_OR_NEWER && UNITY_EDITOR
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// Several machines in one: each has its own floor, foes and simulated player, and they only know of each other what travels through a slow, lossy string.
    ///   friends foes=oddsock*6,binbelly players=3 lag=.08 lose=.05 arms=brolly
    ///   friends slug=lost-and-found players=3 from=0 to=99 late=40 quit=120      number 3 comes after 40 s, number 2 goes home after 120
    /// </summary>
    internal sealed partial class PitLab
    {
        sealed class Cups
        {
            internal double Now; internal float Lag = .06f, Jitter = .03f, Lose = .03f; internal readonly bool[] In = new bool[PitLink.Slots]; internal readonly System.Random Dice = new System.Random(3); internal int Lost, Kept; internal long Bytes; internal double HostBytes; internal int Biggest;
            internal sealed class Note { public double Due; public int From, Order; public byte[] Bytes; } int order;
            internal readonly List<Note>[] Words = new List<Note>[PitLink.Slots], States = new List<Note>[PitLink.Slots]; internal readonly int[] LastState = new int[PitLink.Slots * PitLink.Slots]; internal Cups() { for (int i = 0; i < PitLink.Slots; i++) { Words[i] = new List<Note>(); States[i] = new List<Note>(); } }
            internal void Send(int from, int to, byte[] b, bool state)
            {
                Bytes += b.Length; if (from == 0) HostBytes += b.Length; Biggest = Mathf.Max(Biggest, b.Length); if (b.Length > 490) throw new Exception("a letter of " + b.Length + " bytes"); if (state && Dice.NextDouble() < Lose) { Lost++; return; } Kept++; var list = state ? States[to] : Words[to]; double due = Now + Lag + Jitter * Dice.NextDouble(); if (!state && list.Count > 0) due = Math.Max(due, list[list.Count - 1].Due); list.Add(new Note { Due = due, From = from, Order = ++order, Bytes = b });
            }
            internal bool Take(int to, bool state, out int from, out byte[] b)
            {
                from = 0; b = null; var list = state ? States[to] : Words[to]; for (int i = 0; i < list.Count; i++) { var n = list[i]; if (n.Due > Now) { if (state) continue; return false; } list.RemoveAt(i); if (state) { int k = to * PitLink.Slots + n.From; if (n.Order < LastState[k]) { i--; continue; } LastState[k] = n.Order; } from = n.From; b = n.Bytes; return true; } return false;
            }
        }
        sealed class Cup : IPitWire
        {
            readonly Cups cups; readonly int own; internal Cup(Cups c, int slot) { cups = c; own = slot; } public bool Host { get { return own == 0; } } public int Own { get { return own; } } public bool Live { get { return cups.In[own]; } } public bool Taken(int slot) { return cups.In[slot]; } public string Name(int slot) { return "PILOT " + (slot + 1); }
            public void Send(int slot, byte[] b) { if (cups.In[slot] && cups.In[own]) cups.Send(own, slot, b, false); } public void SendState(int slot, byte[] b) { if (cups.In[slot] && cups.In[own]) cups.Send(own, slot, b, true); } public bool Receive(out int slot, out byte[] b) { return cups.Take(own, false, out slot, out b); } public bool ReceiveState(out int slot, out byte[] b) { return cups.Take(own, true, out slot, out b); }
        }

        readonly List<PitStage> stages = new List<PitStage>();
        IEnumerator Friends(Dictionary<string, string> o)
        {
            string foes = Get(o, "foes", null), slug = foes != null ? "yard" : Get(o, "slug", PitFloors.First), arms = Get(o, "arms", null); int players = Mathf.Clamp((int)Num(o, "players", 3), 2, 4), level = (int)Num(o, "level", 1), from = (int)Num(o, "from", 0), to = (int)Num(o, "to", 99); float skill = Num(o, "skill", .5f), most = Num(o, "most", foes != null ? 180f : 1500f), late = Num(o, "late", 0f), quit = Num(o, "quit", 0f); if (foes != null) Yard(foes);
            foreach (var s in stages) if (s != null) Destroy(s.gameObject); stages.Clear(); yield return null; var cups = new Cups { Lag = Num(o, "lag", .06f), Jitter = Num(o, "jitter", .03f), Lose = Num(o, "lose", .03f) }; var men = new List<PitPuppet>(); var links = new List<PitLink>();
            for (int i = 0; i < players; i++) { var s = PitStage.Create(null, null); s.name = "Machine " + (i + 1); stages.Add(s); s.StartCoroutine(s.Prepare(new PitTrip { Slug = slug, Level = level }, true, true)); while (!s.Ready && s.Failure == null) yield return null; if (s.Failure != null) throw new Exception("stage: " + s.Failure); if (s.Run.Floor.Scene != null) s.Run.Floor.Scene.SetWorldVisible(true); }
            for (int i = 0; i < players; i++) { cups.In[i] = late <= 0f || i < players - 1; var p = new PitPuppet(); var link = new PitLink(stages[i].Run, new Cup(cups, i), p); PitLink.Wake(stages[i].Run.Script.Cast); new PitPilot(p, skill, 100 + i); if (arms != null) foreach (string a in arms.Split(',')) if (a != "") p.Pilot.Take(a); link.Holding = () => p.Pilot.Held; men.Add(p); links.Add(link); p.Save(); stages[i].Run.Script.Wait(from); if (cups.In[i]) link.Loaded(); }
            PitBrain.Seed(5); var host = stages[0].Run; float clock = 0f, slice = Time.realtimeSinceStartup; bool begun = false, spawned = false; int samples = 0, last = -1; double drift = 0, hpOff = 0; float worst = 0f, worstMoving = 0f; string worstWho = ""; var missing = new Dictionary<int, float>(); var ghosts = new Dictionary<int, float>(); int lostFoes = 0, ghostFoes = 0, storyApart = 0; float apart = 0f; int doorsApart = 0; float doorFor = 0f;
            while (clock < most)
            {
                clock += Dt; cups.Now = clock; if (late > 0f && clock >= late && !cups.In[players - 1] && clock < late + 1f) { cups.In[players - 1] = true; links[players - 1].Loaded(); Say("   " + F(clock) + " s: number " + players + " comes along"); } if (quit > 0f && clock >= quit && cups.In[1]) { cups.In[1] = false; Say("   " + F(clock) + " s: number 2 goes home"); }
                if (!begun && links[0].AllLoaded) { begun = true; host.Script.Begin(from); } for (int i = 0; i < players; i++) if (cups.In[i]) { stages[i].Run.Step(Dt); foreach (var f in stages[i].Run.Foes) if (float.IsNaN(f.Pos.x) || f.Pos.y < PitStage.Home.y - 140f || f.Pos.y > PitStage.Home.y + 140f) throw new Exception("machine " + (i + 1) + ": " + f.Kind + " left the world"); }
                if (!begun) continue; if (foes != null) { if (!spawned) { spawned = true; int spot = 0; foreach (var p in Parse(foes)) for (int i = 0; i < p.Value; i++) { Vector3 at; float yaw; bool high = PitBrains.Make(p.Key).Roosts; host.Floor.Mark(0, (high ? "high" : "foe") + (1 + spot % (high ? 4 : 8)), out at, out yaw); spot++; host.Spawn(p.Key, at, yaw, 0, 0); } } host.Script.Hold(); if (host.Alive == 0 && host.Foes.Count == 0) break; bool all = true; foreach (var m in men) if (m.Here) all &= m.Down; if (all) { Say("   all down"); break; } } else if (host.Script.Done || host.Script.At > to) break;
                if (host.Script.At != last && foes == null) { last = host.Script.At; if (last < host.Script.Beats.Length) Say("   " + F(clock) + " s: " + host.Script.Beats[last].Room + ", health " + string.Join(" ", men.ConvertAll(m => m.Here ? F(m.Health) : "-").ToArray())); }
                for (int g = 1; g < players; g++)
                {
                    var run = stages[g].Run; if (!cups.In[g] || !men[g].Here) continue; foreach (var f in host.Foes) { if (f.Dead) continue; var n = run.Find(f.Id); int key = f.Id * 4 + g; float t; if (n == null || n.Dead) { missing.TryGetValue(key, out t); if (t < .6f && t + Dt >= .6f) { lostFoes++; Say("   machine " + (g + 1) + " does not have " + f.Kind + f.Id); } missing[key] = t + Dt; continue; } missing[key] = 0f; float d = Vector3.Distance(n.Pos, f.Pos); drift += d; hpOff += Mathf.Abs(n.Share - f.Share); samples++; if (d > worst) { worst = d; worstWho = f.Kind + " doing " + f.Rig.Action + " at " + F(clock) + " s"; } if (f.Rig.Action == null) worstMoving = Mathf.Max(worstMoving, d); }
                    foreach (var n in run.Foes) { if (n.Dead) continue; var f = host.Find(n.Id); int key = n.Id * 4 + g; float t; if (f != null && !f.Dead) { ghosts[key] = 0f; continue; } ghosts.TryGetValue(key, out t); if (t < .6f && t + Dt >= .6f) { ghostFoes++; Say("   machine " + (g + 1) + " still sees " + n.Kind + n.Id); } ghosts[key] = t + Dt; }
                    bool differs = run.Script.At != host.Script.Check && run.Script.At != host.Script.At || run.Script.RoomNow != host.Script.RoomNow; apart = differs ? apart + Dt : 0f; if (apart > 1f && apart - Dt <= 1f) { storyApart++; Say("   machine " + (g + 1) + " is in another part of the story: beat " + run.Script.At + " room " + run.Script.RoomNow + ", host " + host.Script.At + "/" + host.Script.Check + " room " + host.Script.RoomNow); }
                    bool doors = false; for (int d = 0; d < host.Floor.Doors.Count; d++) doors |= host.Floor.Doors[d].Open != run.Floor.Doors[d].Open; doorFor = doors ? doorFor + Dt : 0f; if (doorFor > 1f && doorFor - Dt <= 1f) { doorsApart++; Say("   machine " + (g + 1) + ": doors differ at " + F(clock)); }
                }
                if (Time.realtimeSinceStartup - slice > .2f) { yield return null; slice = Time.realtimeSinceStartup; }
            }
            bool good = clock < most && lostFoes == 0 && ghostFoes == 0 && storyApart == 0 && doorsApart == 0; for (int i = 0; i < players; i++) { good &= links[i].Bad == 0; var by = ""; foreach (var k in men[i].By) by += k.Key + " " + F(k.Value) + ", "; Say("   player " + (i + 1) + (cups.In[i] ? "" : " (gone)") + ": lost " + F(men[i].Taken) + " health, down " + men[i].Falls + ", helped up " + stages[i].Run.Helped + ", freed from a grip by a friend " + stages[i].Run.Freeings + ", dragged up " + stages[i].Run.Dragged + ", hit rate " + F(100f * men[i].Pilot.Landed / Mathf.Max(1f, men[i].Pilot.Fired)) + " %, bad words " + links[i].Bad + ", carries " + men[i].Pilot.Bag + "; by " + by); }
            if (!good) fine = false; Say("   " + (good ? "GOOD" : "NOT GOOD") + ": " + F(clock, "0.0") + " s, " + players + " machines; foes stand " + F((float)(drift / Math.Max(1, samples)), "0.00") + " m apart on average, worst " + F(worst, "0.0") + " (" + worstWho + "), worst walking " + F(worstMoving, "0.0") + "; health differs by " + F((float)(100 * hpOff / Math.Max(1, samples)), "0.0") + " %; missing " + lostFoes + ", ghosts " + ghostFoes + ", story apart " + storyApart + ", doors apart " + doorsApart + "; host sends " + F((float)(cups.HostBytes / clock / 1024), "0.0") + " kB/s, biggest letter " + cups.Biggest + ", lost " + cups.Lost + "/" + (cups.Lost + cups.Kept) + (host.Script.Deaths > 0 ? ", all down " + host.Script.Deaths + " times" : ""));
            foreach (var s in stages) if (s != null) Destroy(s.gameObject); stages.Clear(); yield return null;
        }
    }
}
#endif
