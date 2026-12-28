#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    // 0.3.0: what the field does besides flying fast. Rivals ride grooves, grab and use pedals in character, and save up a
    // WARP. Everyone's pedal effects run here on each headset; who gets hurt is still judged by the one it happens to
    // (humans by themselves, rivals by the host or, offline, by this headset).
    // A racer is named by one number: 0 and up is All[n], -1 and down is Humans[-1 - n].
    internal sealed partial class SkyjackRacers
    {
        internal const int NoOne = int.MinValue;
        internal const float ReverbReach = 25, YourReverb = 38, MuteSeconds = 2, YourMute = 3.5f, FlangeSeconds = 3, ScreamerWarning = 3.2f, EchoSeconds = 7, PedalAgain = 3.5f, RivalWarpSeconds = 4;

        // Set by SkyjackRun before Step.
        internal bool PlayerWarping, PlayerParry, PedalsOn;
        internal SkyjackGrooves Grooves;
        internal event Action<Racer> YourNoteLanded;          // a homing or batted note of yours reached a rival
        internal event Action<int, Cue> Tricked;              // something done to you, and by whom
        internal event Action<SkyjackPedal> PedalTaken;       // you flew through one
        internal int RivalPedals, RivalWarps, EchoesPopped;

        internal int LocalWho => -1 - LocalHuman;
        internal string NameOf(int who) => who >= 0 && who < All.Count ? All[who].Name : HumanName != null && who != NoOne ? HumanName(-1 - who) : "SOMEONE";
        internal Func<int, string> HumanName; internal Func<int, Color> HumanInk;
        internal Color InkOf(int who) => who >= 0 && who < All.Count ? All[who].Ink : HumanInk != null && who != NoOne ? HumanInk(-1 - who) : Color.white;
        internal Vector3 PlaceOf(int who) => who >= 0 ? (who < All.Count ? All[who].Position : Vector3.zero) : who == NoOne ? Vector3.zero : Humans[-1 - who].Eye;
        internal float ProgressOf(int who) => who >= 0 ? (who < All.Count ? All[who].Progress : 0) : who == NoOne ? 0 : Humans[-1 - who].Progress;
        internal byte SlotOf(int who) => who >= 0 && who < All.Count ? All[who].Slot : who == NoOne || who >= 0 ? (byte)255 : Humans[-1 - who].Slot;
        internal int WhoBySlot(byte slot) => slot == 255 ? NoOne : botBySlot[slot] >= 0 ? botBySlot[slot] : humanBySlot[slot] >= 0 ? -1 - humanBySlot[slot] : NoOne;
        bool Racing_(int who) => who >= 0 ? who < All.Count && All[who].Finish < 0 : who != NoOne && Humans[-1 - who].Active && Humans[-1 - who].Flying;

        // 0 = leading, 1 = last, among everyone still racing.
        internal float Rank01(int who)
        {
            float mine = ProgressOf(who); int ahead = 0, others = 0;
            for (int n = -HumanCount; n < All.Count; n++)
            {
                if (n == who || (n < 0 ? !Humans[-1 - n].Active : false)) continue;
                others++;
                if (n >= 0 && All[n].Finish >= 0 || ProgressOf(n) > mine) ahead++;
            }
            return others == 0 ? 0 : ahead / (float)others;
        }

        internal int Leader()
        {
            int best = NoOne; float far = float.MinValue;
            for (int n = -HumanCount; n < All.Count; n++) if (Racing_(n) && ProgressOf(n) > far) { far = ProgressOf(n); best = n; }
            return best;
        }

        // The next racer up the road (or, backward, down it) within reach.
        internal int Neighbour(int who, bool behind, float reach)
        {
            float mine = ProgressOf(who), best = reach; int found = NoOne;
            for (int n = -HumanCount; n < All.Count; n++)
            {
                if (n == who || !Racing_(n)) continue;
                float gap = (ProgressOf(n) - mine) * (behind ? -1 : 1);
                if (gap > 1 && gap < best) { best = gap; found = n; }
            }
            return found;
        }

        // ---------------------------------------------------------------- build
        sealed class Slot { internal SkyjackPedal Kind; internal float S, Lat, Vert, Gone, Age = 1; internal Vector3 At; internal Transform T; internal int Row; }
        sealed class Echo { internal int Id, By; internal float Progress, Speed, Lat, Vert, LatGoal, VertGoal, Life; internal Vector3 Pos; internal Transform T; }
        sealed class Wave { internal int By, Target; internal float Time, Span, From; internal bool Told; internal Vector3 Pos; internal Transform T; }
        readonly List<Slot> slots = new List<Slot>();
        readonly List<Echo> echoes = new List<Echo>();
        readonly List<Wave> waves = new List<Wave>();
        readonly Stack<Transform> spareWaves = new Stack<Transform>();
        Mesh ghostMesh; int echoSeq;
        Vector3 pedalEye; bool pedalEyeKnown;
        float nextScreamer = 25, reverbGuard;
        internal int PedalSlots => slots.Count;
        internal float PedalAhead(float progress) { float best = 1e6f; foreach (var s in slots) best = Mathf.Min(best, Mathf.Repeat(s.S - progress, T.Length)); return best; }

        void TricksBuild() { }

        void TricksDispose()
        {
            foreach (var e in echoes) if (e.T != null) UnityEngine.Object.Destroy(e.T.gameObject);
            echoes.Clear();
            if (ghostMesh != null) UnityEngine.Object.Destroy(ghostMesh);
            slots.Clear(); waves.Clear();
        }

        // Five rows of three. A course may place its own; otherwise they go where nothing else asks for your attention.
        internal void PedalsBuild(int crowd = 1)
        {
            PedalsOn = true;
            var data = World.Course.Data;
            if (data != null && data.pedals != null && data.pedals.Length > 0)
            {
                float last = float.MinValue; int row = -1;
                foreach (var p in data.pedals) { if (Mathf.Abs(p.s - last) > 12) row++; last = p.s; Hang(row, T.Wrap(p.s), p.lat, p.vert); }
                if (crowd > 1) RushHour(row);
            }
            else
                for (int k = 0; k < 5 * crowd; k++)
                {
                    float s = QuietSpot(T.Length * (k + .62f) / (5 * crowd)), side = T.GateRadius(s) < 11 ? 2.8f : 4.6f, lift = (k % 3 - 1) * 1.6f;
                    for (int j = -1; j <= 1; j++) Hang(k, s, j * side, j == 0 ? lift : lift * .3f);
                }
        }

        // TONIGHT, rush hour: another row of three halfway between every two rows the track has.
        void RushHour(int lastRow)
        {
            var at = new List<float>(); int seen = -1;
            foreach (var slot in slots) if (slot.Row != seen) { seen = slot.Row; at.Add(slot.S); }
            for (int i = 0; i < at.Count; i++)
            {
                float next = i + 1 < at.Count ? at[i + 1] : at[0] + T.Length, s = QuietSpot(T.Wrap((at[i] + next) * .5f)), side = T.GateRadius(s) < 11 ? 2.8f : 4.6f;
                for (int j = -1; j <= 1; j++) Hang(lastRow + 1 + i, s, j * side, 0);
            }
        }

        // 0.4.1: you see what it is before you fly through it. A row is dealt when you come near, for the place you are in, and never
        // shows the same thing twice. (Every headset deals its own: what you take is yours alone, as before.)
        Mesh[] pedalShapes; const float DealAt = 250, ForgetAt = 300;
        void Deal(int row)
        {
            int there = 0; foreach (var p in slots) if (p.Row == row) there |= 1 << (int)p.Kind;
            foreach (var p in slots)
            {
                if (p.Row != row || p.Kind != SkyjackPedal.None) continue;
                Dress(p, SkyjackPedals.Draw(Rank01(LocalWho), nextScreamer <= 0, UnityEngine.Random.value, there & ~1)); there |= 1 << (int)p.Kind;
            }
        }
        void Dress(Slot p, SkyjackPedal kind)
        {
            if (pedalShapes == null)
            {
                pedalShapes = new Mesh[SkyjackPedals.Kinds];
                for (int k = 0; k < pedalShapes.Length; k++) { SkyjackPedals.Shape(B, SkyjackPedals.Colour((SkyjackPedal)k), (SkyjackPedal)k); var t = B.Bake("Pedal " + (SkyjackPedal)k, Vector3.zero); pedalShapes[k] = t.GetComponent<MeshFilter>().sharedMesh; UnityEngine.Object.Destroy(t.gameObject); }
            }
            p.Kind = kind; p.T.GetComponent<MeshFilter>().sharedMesh = pedalShapes[(int)kind];
        }
        /// <summary>What hangs over the track right now (tests and pictures): kind and place.</summary>
        internal void PedalsShown(List<KeyValuePair<SkyjackPedal, Vector3>> into) { into.Clear(); foreach (var p in slots) if (p.Kind != SkyjackPedal.None && p.Gone <= 0) into.Add(new KeyValuePair<SkyjackPedal, Vector3>(p.Kind, p.At)); }

        void Hang(int row, float s, float lat, float vert)
        {
            Transform t;
            if (slots.Count == 0) { SkyjackPedals.Shape(B, 0xff4fa0, SkyjackPedal.None); t = B.Bake("Pedal", Vector3.zero); }
            else t = UnityEngine.Object.Instantiate(slots[0].T.gameObject, root, false).transform;
            t.localPosition = T.Offset(s, lat, vert); t.localRotation = T.Frame(s);
            slots.Add(new Slot { S = s, Lat = lat, Vert = vert, Row = row, At = T.Offset(s, lat, vert), T = t });
        }

        float QuietSpot(float want)
        {
            float best = want, score = float.MaxValue;
            for (int d = 0; d <= 150; d += 10) for (int side = -1; side <= 1; side += 2)
            {
                float s = T.Wrap(want + d * side), cost = d * .02f + Mathf.Abs(T.Turn(s)) * 160;
                foreach (var h in World.Hazards) { float far = Apart(s, h.S) - h.Reach; if (far < 45) cost += (45 - far) * .5f; }
                foreach (var g in golds) { float far = Apart(s, g.S); if (far < 60) cost += (60 - far) * .3f; }
                foreach (float g in T.GateS) { float far = Apart(s, g); if (far < 20) cost += (20 - far) * .4f; }
                if (cost < score) { score = cost; best = s; }
            }
            return best;
        }
        static float Apart(float a, float b) { float d = Mathf.Abs(T.Wrap(a) - T.Wrap(b)); return Mathf.Min(d, T.Length - d); }

        // ---------------------------------------------------------------- every frame
        void TricksStep(float dt, float raceTime)
        {
            nextScreamer -= dt; reverbGuard -= dt;
            foreach (var r in All) if ((r.WoundClock -= dt) <= 0 && r.Wound > 0) r.Wound = Mathf.Max(0, r.Wound - dt * 45);
            ref Human me = ref Humans[LocalHuman];
            foreach (var p in slots)
            {
                if (p.Gone > 0) { p.Gone -= dt; if (p.Gone > 0) continue; p.T.gameObject.SetActive(true); p.Age = 0; p.Kind = SkyjackPedal.None; }
                p.Age += dt;
                float near = (p.At - me.Eye).sqrMagnitude;
                if (near > ForgetAt * ForgetAt) p.Kind = SkyjackPedal.None; else if (near < DealAt * DealAt && p.Kind == SkyjackPedal.None) Deal(p.Row);
                if (near > 260 * 260) continue;
                p.T.localRotation = T.Frame(p.S) * Quaternion.Euler(0, Mathf.Sin(clock * 1.9f + p.Lat) * 24, Mathf.Sin(clock * 2.7f + p.S) * 5);
                p.T.localScale = Vector3.one * (Mathf.SmoothStep(.05f, 1, p.Age * 4) * (1 + .05f * Mathf.Sin(clock * 6 + p.Lat)));
                if (me.Flying && pedalEyeKnown && HeldByYou == SkyjackPedal.None && near < 40 * 40 && SegmentDistance(pedalEye, me.Eye, p.At) < 2.5f) Grab(p, LocalWho);
            }
            pedalEye = me.Eye; pedalEyeKnown = me.Flying;
            StepEchoes(dt, me.Eye, me.Flying);
            StepWaves(dt);
        }
        internal SkyjackPedal HeldByYou;

        void Grab(Slot p, int who)
        {
            p.Gone = PedalAgain; if (who >= 0) p.Kind = SkyjackPedal.None; p.T.gameObject.SetActive(false);
            var kind = who < 0 && p.Kind != SkyjackPedal.None ? p.Kind : SkyjackPedals.Draw(Rank01(who), nextScreamer <= 0, Rand(0, 1));
            if (kind == SkyjackPedal.Screamer) nextScreamer = 24;
            if (who >= 0) { All[who].Pedal = kind; All[who].PedalWait = Rand(1.2f, 4) / Mathf.Max(.5f, craft); return; }
            HeldByYou = kind;
            Burst(All.Count, p.At, Humans[LocalHuman].Velocity * .7f, 4, 7);
            PedalTaken?.Invoke(kind);
        }

        void TrickTimers(Racer r, float dt)
        {
            r.Mute -= dt; r.Flange -= dt;
            if (r.Warp > 0) { r.Warp -= dt; r.Slow = 0; r.Heat = 0; }
            // A rival's HEAT, roughly what an average player earns: a WARP every two minutes or so.
            else if (racing && r.Slow <= 0 && SpeedToybox.Heat)
                r.Heat += dt * (r.Persona == Persona.Frontman ? 1.45f : .72f + .3f * craft) * (1 + (r.Draft > .3f ? .35f : 0) + (r.Riding ? .35f : 0));
            if ((r.GrooveThink -= dt) <= 0)
            {
                r.GrooveThink = Rand(3, 6.5f);
                float want = r.Persona == Persona.Drafter ? .85f : r.Persona == Persona.Ace || r.Persona == Persona.Frontman ? .6f : r.Persona == Persona.Conductor ? .8f : r.Persona == Persona.Bruiser ? .25f : .45f;
                r.WantGroove = Rand(0, 1) < want * (.7f + .4f * craft);
            }
        }

        // Speed on top of the rival's own pace.
        static float TrickPace(Racer r) => (r.Riding ? 3.6f : 0) + (r.Flange > 0 ? 15 : 0) + (r.Warp > 0 ? 21 : 0) - (r.Mute > 0 ? 8 : 0);

        // Steer for a groove: REED looks for yours, everyone else for whatever is close.
        bool GrooveLine(Racer r, float limit)
        {
            r.Riding = false;
            if (Grooves == null || !r.WantGroove || r.Finish >= 0) return false;
            int yours = All.Count + LocalHuman;
            if (!(r.Persona == Persona.Drafter && Grooves.Find(r.Index, r.Progress + 6, r.Lat, r.Vert, 12, out _, out float la, out float ve, yours)) &&
                !Grooves.Find(r.Index, r.Progress + 6, r.Lat, r.Vert, 8, out _, out la, out ve)) return false;
            if (la * la + ve * ve > limit * limit) return false;
            r.LatTarget = la; r.VertTarget = ve;
            r.Riding = new Vector2(la - r.Lat, ve - r.Vert).sqrMagnitude < SkyjackGrooves.Hold * SkyjackGrooves.Hold;
            return true;
        }

        // Steer for a pedal in the next row, once per row and lap.
        bool PedalLine(Racer r, float w, float limit)
        {
            if (!PedalsOn || r.Pedal != SkyjackPedal.None || r.Finish >= 0) return false;
            if (r.PedalTarget >= 0)
            {
                var p = slots[r.PedalTarget];
                float ahead = T.Wrap(p.S - w); if (ahead > T.Length * .5f) ahead -= T.Length;
                if (p.Gone > 0 || ahead < -4) { r.PedalTarget = -1; return false; }
                r.LatTarget = p.Lat; r.VertTarget = p.Vert;
                if (ahead < 2.5f && new Vector2(p.Lat - r.Lat, p.Vert - r.Vert).sqrMagnitude < 9) { Grab(p, r.Index); r.PedalTarget = -1; }
                return true;
            }
            int lap = Mathf.FloorToInt(r.Progress / T.Length), pick = -1; float bestD = float.MaxValue;
            for (int k = 0; k < slots.Count; k++)
            {
                var p = slots[k];
                float ahead = T.Wrap(p.S - w);
                if (p.Gone > 0 || ahead < 25 || ahead > 95 || r.PedalRow == lap * 100 + p.Row) continue;
                float d = new Vector2(p.Lat - r.Lat, p.Vert - r.Vert).sqrMagnitude + Rand(0, 12);
                if (d < bestD && p.Lat * p.Lat + p.Vert * p.Vert < limit * limit) { bestD = d; pick = k; }
            }
            if (pick < 0) return false;
            r.PedalRow = lap * 100 + slots[pick].Row;
            if (Rand(0, 1) < .35f + .55f * craft) r.PedalTarget = pick;
            return r.PedalTarget >= 0;
        }

        // Host or offline: a rival decides to use what it has.
        void UseTricks(Racer r, int i, float dt)
        {
            if (r.Fuzz > 0 && (r.FuzzClock -= dt) <= 0)
            {
                int at = NearestHuman(r, out bool rear, out _, false);
                int bot = at >= 0 ? -1 : Neighbour(i, false, 130);
                if (at >= 0) Fire(i, -1, rear, at); else if (bot >= 0) Fire(i, bot);
                r.Fuzz--; r.FuzzClock = .45f;
            }
            float w = T.Wrap(r.Progress);
            if (r.Pedal != SkyjackPedal.None && (r.PedalWait -= dt) <= 0) { r.PedalWait = .3f; TryPedal(r, i, w); }
            if (r.Heat >= 100 && r.Warp <= 0 && r.Slow <= 0 && Straight(w) && (Rank01(i) > .1f || finalLap || r.Persona == Persona.Frontman)) StartWarp(r);
            if (r.Persona < Persona.Conductor || (r.Special -= dt) > 0) return;
            r.Special = Rand(17, 26);
            switch (r.Persona)
            {
                case Persona.Conductor: // the baton comes down and the whole band speeds up
                    foreach (var other in All) if (other.Finish < 0) other.Boost = Mathf.Max(other.Boost, 2.2f);
                    if (Mathf.Abs(r.Progress - Humans[LocalHuman].Progress) < 220) Tricked?.Invoke(i, Cue.Tempo);
                    break;
                case Persona.Feedback: // a burst of noise at anyone close
                    if (Near(r.Position, 24, i)) Use(i, SkyjackPedal.Reverb, NoOne); else r.Special = 2;
                    break;
                case Persona.Frontman:
                    if (Near(r.Position, 90, i)) Use(i, SkyjackPedal.Delay, NoOne); else r.Special = 3;
                    break;
            }
        }

        bool Near(Vector3 at, float reach, int except)
        {
            for (int n = -HumanCount; n < All.Count; n++) if (n != except && Racing_(n) && (PlaceOf(n) - at).sqrMagnitude < reach * reach) return true;
            return false;
        }

        bool Straight(float w)
        {
            var spans = World != null && World.Course.Data != null ? World.Course.Data.warps : null;
            if (spans != null && spans.Length > 0) { foreach (var s in spans) if (T.Between(w, s.from, s.to - 60)) return true; return false; }
            for (int d = 0; d <= 130; d += 26) if (Mathf.Abs(T.Turn(w + d)) > .006f) return false;
            return true;
        }

        void StartWarp(Racer r)
        {
            r.Warp = RivalWarpSeconds; r.Heat = 0; RivalWarps++;
            SpeedModifierBus.RaiseSfx("warp_go", root.position + r.Position, .8f);
            if (Mathf.Abs(r.Progress - Humans[LocalHuman].Progress) < 160) Tricked?.Invoke(r.Index, Cue.Warped);
        }

        void TryPedal(Racer r, int i, float w)
        {
            int target = NoOne; bool go = false;
            switch (r.Pedal)
            {
                case SkyjackPedal.Fuzz:
                    // TENOR keeps it for whoever hit TENOR last.
                    int human = NearestHuman(r, out _, out float far, false);
                    go = r.Persona == Persona.Grudge && r.Grudge <= 0 ? human >= 0 && Rand(0, 1) < .06f : human >= 0 && far < 110 || human < 0 && Neighbour(i, false, 90) >= 0 && Rand(0, 1) < .3f;
                    break;
                case SkyjackPedal.Flanger: go = Straight(w) || r.Persona == Persona.Bruiser; break;
                case SkyjackPedal.Reverb: go = Near(r.Position, 17, i) || Threatened(i); break;
                case SkyjackPedal.Delay: go = Neighbour(i, true, 70) != NoOne; break;
                case SkyjackPedal.Mute: target = Neighbour(i, false, 90); go = target != NoOne; break;
                case SkyjackPedal.Screamer: target = Leader(); go = target != NoOne && target != i && ProgressOf(target) - r.Progress > 45; if (!go && Rand(0, 1) < .05f) r.Pedal = SkyjackPedal.Flanger; break;
            }
            if (!go) return;
            var kind = r.Pedal; r.Pedal = SkyjackPedal.None;
            Use(i, kind, target);
        }

        bool Threatened(int i)
        {
            foreach (var s in shots) if (s.Live && !s.Mine && s.Charge <= 0 && s.Target == i && (s.Pos - All[i].Position).sqrMagnitude < 30 * 30) return true;
            return false;
        }

        // ---------------------------------------------------------------- effects
        // The owner of `by` decided to use it: run it here and tell the room.
        internal void Use(int by, SkyjackPedal kind, int target)
        {
            if (by >= 0) RivalPedals++;
            Vector3 at = PlaceOf(by);
            if (net != null) Send(SkyjackNetEventKind.Pedal, SlotOf(by), SlotOf(target), (ushort)kind, at, Vector3.zero, 0);
            RunPedal(by, kind, target, at);
        }

        internal void RunPedal(int by, SkyjackPedal kind, int target, Vector3 at)
        {
            bool you = by == LocalWho;
            var r = by >= 0 && by < All.Count ? All[by] : null;
            if (kind != SkyjackPedal.None) SpeedModifierBus.RaiseSfx(SkyjackPedals.Sound(kind), you ? Vector3.zero : root.position + at, you ? .9f : .75f);
            float gap = Mathf.Abs(ProgressOf(by) - Humans[LocalHuman].Progress);
            switch (kind)
            {
                case SkyjackPedal.Fuzz:
                    if (r != null && !Puppets) { r.Fuzz = 3; r.FuzzClock = .15f; }
                    if (!you && gap < 140) Tricked?.Invoke(by, Cue.Fuzz);
                    break;
                case SkyjackPedal.Flanger:
                    if (r != null) r.Flange = FlangeSeconds;
                    if (!you && gap < 90) Tricked?.Invoke(by, Cue.Flange);
                    break;
                case SkyjackPedal.Reverb: Reverb(by, at, you); break;
                case SkyjackPedal.Delay: Echoes(by); if (!you && gap < 110) Tricked?.Invoke(by, Cue.Echo); break;
                case SkyjackPedal.Mute:
                    if (target == LocalWho) { if (PlayerWarping) { Deflected_(by); break; } Tricked?.Invoke(by, Cue.MutedYou); }
                    else if (target >= 0 && target < All.Count && All[target].Warp <= 0)
                    {
                        var hit = All[target];
                        Burst(hit.Index, hit.Position, hit.Forward * hit.Speed, 4, 6);
                        if (!Puppets) { hit.Mute = by < 0 ? YourMute : MuteSeconds; hit.Flange = hit.Boost = hit.Surge = 0; }
                        if (you) Cued?.Invoke(hit, Cue.HitByYou);
                    }
                    break;
                case SkyjackPedal.Screamer: StartWave(by, target); break;
            }
        }
        void Deflected_(int by) { if (by >= 0) Cued?.Invoke(All[by], Cue.Deflected); }

        // 0.5.5: races have no guns anymore, so what a person stomps reaches further than what a rival stomps.
        void Reverb(int by, Vector3 at, bool you)
        {
            float ReverbReach = by < 0 ? YourReverb : SkyjackRacers.ReverbReach;
            if (you) reverbGuard = .5f;
            if (SpeedHeat.Active != null)
            {
                Color ink = SkyjackPedals.Ink(SkyjackPedal.Reverb); Vector3 way = T.Forward(ProgressOf(by));
                SpeedHeat.Active.Shock(root.position + at, way, ink, ReverbReach); SpeedHeat.Active.Shock(root.position + at, Vector3.up, ink, ReverbReach * .8f);
            }
            foreach (var s in shots)
                if (s.Live && (s.Pos - at).sqrMagnitude < ReverbReach * ReverbReach && !(you && s.Yours) && !(!s.Yours && s.From == by && !s.Mine))
                { Burst(All.Count, s.Pos, Vector3.zero, 3, 9); Kill(s); }
            for (int n = echoes.Count - 1; n >= 0; n--) if (echoes[n].By != by && (echoes[n].Pos - at).sqrMagnitude < ReverbReach * ReverbReach) PopEcho(n);
            for (int n = 0; n < All.Count; n++)
            {
                var r = All[n];
                if (n == by || r.Finish >= 0 || r.Warp > 0 || (r.Position - at).sqrMagnitude > ReverbReach * ReverbReach) continue;
                Burst(n, r.Position, r.Forward * r.Speed, 4, 9);
                if (!Puppets) Shove(r, at, 7, .82f);
                if (you) Cued?.Invoke(r, Cue.HitByYou);
            }
            ref Human me = ref Humans[LocalHuman];
            if (!you && me.Flying && !PlayerWarping && (me.Eye - at).sqrMagnitude < ReverbReach * ReverbReach)
            {
                LastBumpPush = Sideways(me.Eye - at, me.Progress);
                Tricked?.Invoke(by, Cue.Shoved);
            }
        }

        static Vector3 Sideways(Vector3 d, float progress)
        {
            float w = T.Wrap(progress);
            Vector3 push = Vector3.ProjectOnPlane(d, T.Forward(w));
            return push.sqrMagnitude < .05f ? T.Right(w) : push.normalized;
        }

        void Shove(Racer r, Vector3 from, float metres, float keep)
        {
            float w = T.Wrap(r.Progress); Vector3 push = Sideways(r.Position - from, r.Progress);
            Vector2 to = Vector2.ClampMagnitude(new Vector2(r.Lat + Vector3.Dot(push, T.Right(w)) * metres, r.Vert + Vector3.Dot(push, T.Up(w)) * metres), InTube(r.Progress) ? 6.5f : 15);
            r.LatTarget = to.x; r.VertTarget = to.y; r.Alert = .7f; r.Hold = .9f; r.Speed *= keep; r.Spin = 360; r.Riding = false;
            Grooves?.Lift(r.Index);
        }

        /// <summary>Your blade (0.5.5): notes, mines and echoes within reach burst. Returns the nearest rival it can hit, or null.</summary>
        internal Racer Slash(Vector3 eye, float reach)
        {
            foreach (var s in shots)
                if (s.Live && s.Mine && s.Charge <= 0 && (s.Pos - eye).sqrMagnitude < reach * reach)
                {
                    Kill(s); Burst(All.Count, s.Pos, Vector3.zero, 8, 9); NetMineGone(s, Humans[LocalHuman].Slot, 0);
                    if (s.FromSlot == 255) Cued?.Invoke(All[s.From], Cue.Popped);
                }
            for (int n = echoes.Count - 1; n >= 0; n--)
                if (echoes[n].By != LocalWho && (echoes[n].Pos - eye).sqrMagnitude < reach * reach) { Tricked?.Invoke(echoes[n].By, Cue.EchoPopped); PopEcho(n); }
            return Beside(eye, reach);
        }

        /// <summary>The nearest rival within reach that a blade would hit.</summary>
        internal Racer Beside(Vector3 eye, float reach)
        {
            Racer best = null; float least = reach * reach;
            foreach (var r in All)
            {
                float d = (r.Position - eye).sqrMagnitude;
                if (d < least && r.Immune <= 0 && r.Warp <= 0 && r.Finish < 0) { least = d; best = r; }
            }
            return best;
        }

        /// <summary>The blade has landed (host and offline; a guest's host only slows it): it is pushed off its line, away from you.</summary>
        internal void Cut(Racer r, Vector3 eye) { if (!Puppets) Shove(r, eye, 8, .9f); r.Spin = 720; }

        // Your WARP went through a rival.
        void Rammed(Racer r, Vector3 toPlayer, Vector3 velocity)
        {
            if (r.Warp > 0) { r.Warp = 0; }
            if (!Puppets) { ApplyHit(r, LocalHuman); Shove(r, r.Position + toPlayer, 11, .8f); }
            else Burst(r.Index, r.Position, velocity, BurstPerRacer, 14);
            r.Immune = 1.6f; r.BumpCooldown = 3.5f;
            Cued?.Invoke(r, Cue.RammedByYou);
        }

        /// <summary>It cut across a live wire (yours).</summary>
        internal void Trip(Racer r, float loss)
        {
            r.Speed *= 1 - loss; r.Spin = 200; r.Riding = false; r.Sore = 6;
            Burst(r.Index, r.Position, r.Forward * r.Speed, 3, 8);
            Grooves?.Lift(r.Index);
        }

        /// <summary>True when this hit emptied the rival's bar: it spins out.</summary>
        internal bool Wounded(Racer r, float damage)
        {
            // One trigger pull never does it alone: a shell full of pellets or a big rifle counts for at most half a bar.
            if (clock - r.WoundAt > .12f) { r.WoundAt = clock; r.WoundBurst = 0; }
            damage = Mathf.Min(damage, LimitOf(r) * .52f - r.WoundBurst);
            if (damage <= 0) return false;
            r.WoundBurst += damage; r.Wound += damage; r.WoundClock = 2.5f; r.BarHold = 3; r.Struck = .22f;
            if (r.Wound >= LimitOf(r)) { r.Wound = 0; return true; }
            if (!Puppets)
            {
                // Every hit costs it a little, and it will want to answer.
                r.Speed *= 1 - .035f * Mathf.Clamp(damage / PlainHit, .3f, 1.5f); r.Sore = 6;
                r.Cooldown = Mathf.Min(r.Cooldown, Rand(1.2f, 2.6f));
                ref Human me = ref Humans[LocalHuman]; me.FireCooldown = Mathf.Min(me.FireCooldown, Mathf.Max(1.5f, answerRest)); // they answer, but not in a stream
            }
            Burst(r.Index, r.Position, r.Forward * r.Speed, 2, 7);
            Cued?.Invoke(r, Cue.Chipped);
            return false;
        }

        // ---------------------------------------------------------------- your homing notes, batted notes, notes at echoes
        internal bool FireYours(Vector3 at, Vector3 way, int target)
        {
            var s = FreeShot();
            if (s == null) return false;
            s.Live = true; s.Mine = false; s.Yours = true; s.Judged = false; s.Closest = float.MaxValue; s.Rear = false; s.Whooshed = true;
            s.From = target >= 0 ? target : 0; s.Target = target >= 0 ? target : -1; s.Human = target < 0 && target != NoOne ? -1 - target : -1;
            s.Charge = 0; s.Life = 3.6f; s.Id = ++shotSeq; s.Home = 4.2f;
            s.Pos = at; s.Vel = (way.sqrMagnitude > .01f ? way.normalized : Vector3.forward) * ShotSpeed;
            s.T.gameObject.SetActive(true); s.T.localPosition = at;
            return true;
        }

        // Another human's FUZZ note (their headset sent Fire): only its target judges it.
        void NetHumanFire(in SkyjackNetEvent e)
        {
            int target = WhoBySlot(e.Target);
            if (target == NoOne || humanBySlot[e.Racer] < 0) return;
            var s = FreeShot();
            if (s == null) return;
            s.Live = true; s.Mine = false; s.Judged = false; s.Closest = float.MaxValue; s.Rear = false; s.Whooshed = false; s.FromSlot = e.Racer;
            s.From = 0; s.Target = target >= 0 ? target : -1; s.Human = target < 0 ? -1 - target : -1; s.Charge = 0; s.Life = 3.6f; s.Id = e.Id; s.Home = .95f;
            s.Pos = e.At; s.Vel = (e.Dir.sqrMagnitude > .01f ? e.Dir.normalized : Vector3.forward) * ShotSpeed;
            s.T.gameObject.SetActive(true); s.T.localPosition = s.Pos;
            if (target == LocalWho) { ShotsAtPlayer++; Tricked?.Invoke(-1 - humanBySlot[e.Racer], Cue.Incoming); }
        }

        void Deflect(Shot s, Racer from)
        {
            NetMineGone(s, Humans[LocalHuman].Slot, 0);
            s.Yours = true; s.Target = s.From; s.Human = -1; s.Judged = false; s.Life = 3.6f; s.Home = 5; s.Id = ++shotSeq; s.FromSlot = 255;
            Vector3 to = from.Position - s.Pos;
            s.Vel = (to.sqrMagnitude > .01f ? to.normalized : -s.Vel.normalized) * ShotSpeed * 1.15f;
            Cued?.Invoke(from, Cue.Deflected);
        }

        // True: this note has been dealt with this frame.
        bool StepTrickShot(Shot s, float dt, Vector3 eye, bool playerFlying)
        {
            if (s.Echo >= 0)
            {
                Echo decoy = null;
                foreach (var e in echoes) if (e.Id == s.Echo) decoy = e;
                if (decoy == null) { Kill(s); return true; }
                var by = All[s.From];
                if (s.Charge > 0)
                {
                    s.Charge -= dt; s.Pos = by.Position + by.Forward * 3.2f + Vector3.up * 1.4f;
                    s.T.localPosition = s.Pos; s.T.localScale = Vector3.one * Mathf.Lerp(.3f, 1.9f, 1 - s.Charge / ChargeAtPlayer);
                    if (s.Charge <= 0) s.Vel = (decoy.Pos - s.Pos).normalized * ShotSpeed;
                    return true;
                }
                Fly(s, decoy.Pos, 6, dt);
                if ((decoy.Pos - s.Pos).sqrMagnitude < 3.4f * 3.4f) { PopEcho(echoes.IndexOf(decoy)); Kill(s); }
                else if (s.Life <= 0) Kill(s);
                return true;
            }
            Vector3 goal = s.Target >= 0 ? All[s.Target].Position : s.Human >= 0 ? Humans[s.Human].Eye : s.Pos + s.Vel, prev = s.Pos;
            bool atYou = s.FromSlot != 255 && s.Human == LocalHuman && s.Target < 0;
            float turn = !s.Judged && (goal - s.Pos).sqrMagnitude > (atYou ? 20 * 20 : 0) ? s.Home : 0;
            Fly(s, goal, turn, dt);
            if (atYou)
            {
                float miss = SegmentDistance(prev, s.Pos, eye);
                if (playerFlying && miss < 5 && (PlayerWarping || PlayerParry)) { Kill(s); Tricked?.Invoke(WhoBySlot(s.FromSlot), Cue.Deflected); return true; }
                if (playerFlying && miss < 2.4f && Humans[LocalHuman].Immune <= 0) { int who = WhoBySlot(s.FromSlot); LastNoteId = s.Id; Kill(s); Tricked?.Invoke(who, Cue.HitYou); return true; }
                if (!s.Judged && Vector3.Dot(s.Pos - eye, s.Vel) > 0) { s.Judged = true; if (playerFlying && miss < 12) Tricked?.Invoke(WhoBySlot(s.FromSlot), Cue.Dodged); }
            }
            else if (s.Yours && s.Target >= 0 && SegmentDistance(prev, s.Pos, goal) < 3.6f)
            {
                var hit = All[s.Target];
                Kill(s);
                if (hit.Immune <= 0 && hit.Warp <= 0 && hit.Finish < 0) YourNoteLanded?.Invoke(hit); else Burst(hit.Index, hit.Position, hit.Forward * hit.Speed, 3, 8);
                return true;
            }
            else if (s.Human >= 0 && (goal - s.Pos).sqrMagnitude < 9) { Kill(s); return true; }
            if (s.Life <= 0) Kill(s);
            return true;
        }
        internal ushort LastNoteId { get; private set; }

        void Fly(Shot s, Vector3 goal, float turn, float dt)
        {
            if (turn > 0) s.Vel = Vector3.RotateTowards(s.Vel, goal - s.Pos, turn * dt, 0);
            s.Pos += s.Vel * dt; s.Life -= dt;
            s.T.localPosition = s.Pos; s.T.localScale = Vector3.one * 1.9f;
            s.T.localRotation = Quaternion.LookRotation(s.Vel) * Quaternion.AngleAxis(clock * 500, Vector3.forward);
            TracerStep(s);
        }

        // ---------------------------------------------------------------- DELAY: echoes
        // A flyer made of light (a human's echo, and the ghosts of a time trial).
        // Photo tool: the three headliners, the six pedals, a hanging one and a ghost.
        internal void PreviewTricks(Vector3 at)
        {
            for (int i = 0; i < 3; i++)
            {
                var ro = Roster[5 + i];
                Flyer(5 + i, "Headliner " + ro.name, at + new Vector3((i - 1) * 10, 0, 0));
            }
            for (int k = 1; k <= 6; k++)
            {
                SkyjackPedals.Shape(B, SkyjackPedals.Colour((SkyjackPedal)k), (SkyjackPedal)k);
                var t = B.Bake("Pedal shape", at + new Vector3((k - 3.5f) * 2.6f, 10, 0)); t.localRotation = Quaternion.Euler(-35, 0, 0);
            }
            SkyjackPedals.Shape(B, 0xff4fa0, SkyjackPedal.None);
            B.Bake("Pedal hanging", at + new Vector3(-20, 10, 0));
            GhostFlyer(new Color(1, .82f, .35f), "Ghost").localPosition = at + new Vector3(20, 10, 0);
        }

        internal Transform GhostFlyer(Color ink, string name)
        {
            if (ghostMesh == null) ghostMesh = SkyjackGhost.Shape();
            var go = new GameObject(name); go.transform.SetParent(root, false);
            go.AddComponent<MeshFilter>().sharedMesh = ghostMesh;
            var mr = go.AddComponent<MeshRenderer>(); mr.sharedMaterial = SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive);
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; mr.receiveShadows = false;
            var block = new MaterialPropertyBlock(); block.SetColor("_Color", ink); mr.SetPropertyBlock(block);
            return go.transform;
        }

        void Echoes(int by)
        {
            var r = by >= 0 ? All[by] : null;
            float p = ProgressOf(by), speed = r != null ? r.Speed : Humans[-1 - by].Velocity.magnitude;
            float lat = r != null ? r.Lat : Humans[-1 - by].Lat, vert = r != null ? r.Vert : Humans[-1 - by].Vert;
            for (int k = 0; k < 3; k++)
            {
                Transform t;
                if (r != null) { t = UnityEngine.Object.Instantiate(r.Body.gameObject, root, false).transform; t.name = "Echo " + r.Name; }
                else t = GhostFlyer(HumanInk != null ? HumanInk(-1 - by) * .8f : Color.cyan, "Echo");
                float angle = (k * 120 + Rand(-20, 20)) * Mathf.Deg2Rad, spread = InTube(p) ? 3.2f : 6;
                echoes.Add(new Echo { Id = ++echoSeq, By = by, T = t, Progress = p + (k - 1) * 3, Speed = Mathf.Max(28, speed), Lat = lat, Vert = vert, LatGoal = lat * .4f + Mathf.Cos(angle) * spread, VertGoal = vert * .4f + Mathf.Sin(angle) * spread * .7f, Life = EchoSeconds + k * .4f, Pos = PlaceOf(by) });
            }
        }

        void StepEchoes(float dt, Vector3 eye, bool flying)
        {
            for (int n = echoes.Count - 1; n >= 0; n--)
            {
                var e = echoes[n];
                e.Life -= dt;
                e.Progress += e.Speed * dt;
                e.Lat = Mathf.MoveTowards(e.Lat, e.LatGoal, dt * 5); e.Vert = Mathf.MoveTowards(e.Vert, e.VertGoal, dt * 5);
                float w = T.Wrap(e.Progress);
                e.Pos = T.Offset(w, e.Lat, e.Vert);
                e.T.localPosition = e.Pos;
                e.T.localRotation = Quaternion.LookRotation(T.Forward(w), T.Up(w)) * Quaternion.Euler(6, 0, -Mathf.Atan(T.Turn(w) * e.Speed * e.Speed / 9.81f) * Mathf.Rad2Deg);
                bool touched = e.By != LocalWho && flying && (eye - e.Pos).sqrMagnitude < 9;
                for (int k = 0; k < All.Count && !touched; k++) touched = k != e.By && (All[k].Position - e.Pos).sqrMagnitude < 7;
                if (touched) { if (e.By != LocalWho && (eye - e.Pos).sqrMagnitude < 12) Tricked?.Invoke(e.By, Cue.EchoPopped); PopEcho(n); }
                else if (e.Life <= 0) PopEcho(n);
            }
        }

        void PopEcho(int n)
        {
            if (n < 0 || n >= echoes.Count) return;
            var e = echoes[n]; echoes.RemoveAt(n); EchoesPopped++;
            Burst(e.By >= 0 ? e.By : All.Count, e.Pos, T.Forward(e.Progress) * e.Speed * .6f, 4, 8);
            SpeedModifierBus.RaiseSfx("pedal_hit", root.position + e.Pos, .5f);
            UnityEngine.Object.Destroy(e.T.gameObject); e.T = null;
        }

        int EchoNear(int human, Vector3 from)
        {
            Echo best = null; float d = 130 * 130;
            foreach (var e in echoes) if (e.By == -1 - human && (e.Pos - from).sqrMagnitude < d) { d = (e.Pos - from).sqrMagnitude; best = e; }
            return best == null ? -1 : best.Id;
        }

        void ShootEchoes(Vector3 from, Vector3 to)
        {
            for (int n = echoes.Count - 1; n >= 0; n--)
                if (echoes[n].By != LocalWho && SegmentDistance(from, to, echoes[n].Pos) < 2.6f) { Tricked?.Invoke(echoes[n].By, Cue.EchoPopped); PopEcho(n); }
        }

        // ---------------------------------------------------------------- SCREAMER
        void StartWave(int by, int target)
        {
            if (target == NoOne) return;
            var t = WaveShape();
            float gap = Mathf.Max(0, ProgressOf(target) - ProgressOf(by));
            waves.Add(new Wave { By = by, Target = target, From = ProgressOf(by), Span = Mathf.Max(ScreamerWarning, gap / 95), T = t, Pos = PlaceOf(by) });
            if (target == LocalWho) Tricked?.Invoke(by, Cue.Screamer);
        }

        // A torn ring of teeth.
        Transform WaveShape()
        {
            if (spareWaves.Count > 0) { var spare = spareWaves.Pop(); spare.gameObject.SetActive(true); return spare; }
            B.Carve = 0;
            for (int k = 0; k < 18; k++)
            {
                Quaternion q = Quaternion.AngleAxis(k * 20, Vector3.forward);
                float r = k % 2 == 0 ? 4.4f : 5.2f;
                B.Prism(q * new Vector3(0, r + 1.1f, .3f), q * new Vector3(0, r - (k % 2 == 0 ? 2.4f : 1.4f), -.2f), .62f, 4, k % 2 == 0 ? 0xd8ff3a : 0xff2244, true, .03f);
                B.Box(q * new Vector3(0, r + 1.0f, .3f), new Vector3(1.9f, .5f, .5f), 0x16161c, q);
            }
            return B.Bake("Screamer", Vector3.zero);
        }

        void StepWaves(float dt)
        {
            for (int n = waves.Count - 1; n >= 0; n--)
            {
                var v = waves[n];
                v.Time += dt;
                float u = v.Time / v.Span, p = Mathf.Lerp(v.From, ProgressOf(v.Target) - 1.5f, Mathf.Pow(Mathf.Clamp01(u), .85f)), w = T.Wrap(p);
                Vector3 line = T.At(w), goal = PlaceOf(v.Target);
                v.Pos = Vector3.Lerp(line, goal, Mathf.InverseLerp(.75f, 1, u));
                v.T.localPosition = v.Pos;
                v.T.localRotation = Quaternion.LookRotation(T.Forward(w), T.Up(w)) * Quaternion.AngleAxis(clock * 260, Vector3.forward);
                v.T.localScale = Vector3.one * ((1 + .12f * Mathf.Sin(clock * 38)) * Mathf.Lerp(1, .55f, Mathf.InverseLerp(.8f, 1, u)));
                bool you = v.Target == LocalWho, done = false;
                if (!Racing_(v.Target)) done = true;
                else if (you)
                {
                    // The beat it lands on: swing, WARP or stamp REVERB as it arrives.
                    if (v.Time > v.Span - .32f && (PlayerParry || PlayerWarping || reverbGuard > 0)) { done = true; Tricked?.Invoke(v.By, Cue.ScreamerBeaten); }
                    else if (v.Time > v.Span + .12f) { done = true; if (Humans[LocalHuman].Immune <= 0) Tricked?.Invoke(v.By, Cue.ScreamerHitYou); }
                }
                else if (v.Time > v.Span)
                {
                    done = true;
                    if (v.Target >= 0)
                    {
                        var hit = All[v.Target];
                        bool beaten = hit.Warp > 0 || Rand(0, 1) < craft * .35f;
                        if (!beaten)
                        {
                            Burst(hit.Index, hit.Position, hit.Forward * hit.Speed, BurstPerRacer, 13);
                            if (!Puppets) { hit.Speed *= .5f; hit.Slow = 2.4f; hit.Spin = 900; hit.Immune = 1.2f; hit.Riding = false; Grooves?.Lift(hit.Index); }
                            if (v.By == LocalWho) Cued?.Invoke(hit, Cue.HitByYou);
                        }
                    }
                }
                if (!done) continue;
                Burst(All.Count, v.Pos, T.Forward(w) * 30, 8, 14);
                SpeedModifierBus.RaiseSfx("pedal_hit", root.position + v.Pos, .9f);
                v.T.gameObject.SetActive(false); spareWaves.Push(v.T); waves.RemoveAt(n);
            }
        }
        // Seconds until a wave reaches you, or -1.
        internal float WaveIn { get { float best = -1; foreach (var v in waves) if (v.Target == LocalWho) best = Mathf.Max(0, v.Span - v.Time); return best; } }
        internal Vector3 WaveAt { get { foreach (var v in waves) if (v.Target == LocalWho) return v.Pos; return Vector3.zero; } }
    }
}
#endif
