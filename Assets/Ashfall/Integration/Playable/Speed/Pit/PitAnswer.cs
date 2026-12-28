#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// 0.5.1: hands hold on to every wall of THE PIT, so every foe has an answer to somebody who hangs there. Whoever is out of its reach for two seconds gets something of its own thrown at them:
    /// a glint and the thing in its hand .7 seconds before, a high arc, half of what its blows do. It can be dodged, batted back, blocked. Foes that shoot, fly or climb anyway do not need it: it only comes when nothing else came for a while.
    /// The host decides (Reckon, once a step); "raise" and "lob" are words that every machine carries out for itself.
    /// </summary>
    internal static class PitAnswers
    {
        internal const float Raise = .72f; const float Fall = 9f;
        static readonly Dictionary<string, PitShotKind> kinds = new Dictionary<string, PitShotKind>(StringComparer.Ordinal);
        static PitShotKind K(string prop, Color ink, PitPain pain, string sound, string foes)
        {
            var k = new PitShotKind("thrown_" + (prop == "" ? "wad" : prop)) { Prop = prop, Speed = 9f, Fall = Fall, Damage = 10f, Radius = .2f, Push = 1.6f, Life = 5f, Spin = 540f, Ink = ink, Pain = pain, Sound = sound }; foreach (string f in foes.Split(' ')) if (f != "") kinds[f] = k; return k;
        }
        // One thing per kind of foe, out of what its floor has loaded anyway.
        internal static readonly PitShotKind Wad = K("", Color.white, PitPain.Goo, "wobble_stick", "");
        static readonly PitShotKind[] all =
        {
            Wad, K("sneaker", new Color(.4f, .9f, 1f), PitPain.Bash, "thump", "oddsock lockjaw stompers coatcheck baggagecase"), K("cap", new Color(1f, .76f, .12f), PitPain.Bash, "armor_tink", "binbelly"), K("ball", new Color(1f, .55f, .35f), PitPain.Bash, "thump", "boxershorts sircuddles sucker"), K("tack", new Color(1f, .4f, .6f), PitPain.Cut, "armor_tink", "popstar brollybat"),
            K("junk_a", new Color(1f, .6f, .2f), PitPain.Bash, "thump", "klepto cartblanche mamahoard"), K("junk_c", new Color(.6f, .9f, .5f), PitPain.Bash, "thump", "jackrat"), K("brush", new Color(.4f, 1f, .85f), PitPain.Bash, "thump", "moptop baggageclaim"), K("record", new Color(.7f, .4f, 1f), PitPain.Bash, "record_hit", "bside"),
            K("plate", new Color(.9f, .95f, 1f), PitPain.Bash, "glass_crack", "silverservice calamari tentacle cb_arm cordonbleugh"), K("tomato", new Color(1f, .3f, .2f), PitPain.Goo, "wobble_stick", "sunnyside hotdog hothead pinch"), K("toast", new Color(1f, .72f, .3f), PitPain.Bash, "thump", "popper"), K("iceblock", new Color(.6f, .95f, 1f), PitPain.Ice, "glass_crack", "coldsnap icecube icescream"),
            K("fruit", new Color(1f, .35f, .5f), PitPain.Goo, "wobble_stick", "smoothie nigiri"), K("olive", new Color(.65f, .85f, .25f), PitPain.Bash, "thump", "discjockey knifeblock"), K("popcorn", new Color(1f, .93f, .7f), PitPain.Bash, "thump", "kernel colonelkernel"), K("pudding", new Color(1f, .82f, .35f), PitPain.Goo, "wobble_stick", "wobble wokstar"),
            K("legalpaper", new Color(.95f, .92f, .8f), PitPain.Cut, "paper_hit", "yesman copycat ghostwriter cease desist"), K("staple", new Color(.8f, .86f, .95f), PitPain.Cut, "armor_tink", "staplegator"), K("tapeball", new Color(.6f, .45f, .8f), PitPain.Bash, "thump", "tapeworm loanshark"), K("disc", new Color(.75f, .8f, .95f), PitPain.Bash, "armor_tink", "groupie bouncer subwoofer mrtick boybanned hush levels spindoctor talkinghead"),
            K("bell", new Color(1f, .85f, .3f), PitPain.Bash, "bell_ring", "bellhop tollbell"), K("gravehand", new Color(.62f, 1f, .72f), PitPain.Bash, "thump", "fan pallbearer gravedancer splitends braid"), K("loosehead", new Color(1f, .7f, .6f), PitPain.Bash, "thump", "deadhead misterblister"), K("lamp_pumpkin", new Color(1f, .55f, .15f), PitPain.Bash, "thump", "hornhearse earworm earring"),
            K("horseshoe", new Color(1f, .85f, .4f), PitPain.Bash, "armor_tink", "sirrender roundtable mirror strawman tolltroll"), K("furball", new Color(1f, .7f, .45f), PitPain.Bash, "thump", "catapult hoardrock"), K("sparepart", new Color(.8f, .85f, .95f), PitPain.Bash, "armor_tink", "shortfuse treasurejest elfesteem spellingbee"),
            K("drink", new Color(.4f, 1f, .75f), PitPain.Bash, "glass_crack", "taxidermy jaywalker speakerbox washer skyscraper"), K("outlet", new Color(1f, .8f, .2f), PitPain.Shock, "jelly_zap", "watch firehydra alleygator trafficjam kingconga"), K("dustball", new Color(.75f, .72f, .8f), PitPain.Bash, "shot_wall", "dustbunny termite sparkplug moth vacuumtube"), K("smallprint", new Color(.95f, .92f, .8f), PitPain.Cut, "paper_hit", "remote clip offswitch offopen offlamp"),
        };
        /// <summary>What this kind of foe throws; a wad of its own stuffing if nobody said.</summary>
        internal static PitShotKind Of(string foe) { PitShotKind k; return kinds.TryGetValue(foe, out k) ? k : Wad; }
        internal static bool Mine(PitShotKind k) { return Array.IndexOf(all, k) >= 0; }
        /// <summary>The thing as big as a face, whatever the model is made like: to be seen coming from across the room.</summary>
        internal static void Fit(PitRun run, PitShotKind k) { var m = k.Prop == "" ? null : run.Prop(k.Prop); if (m == null || m.Mesh == null) { k.Size = 1f; return; } var s = m.Mesh.bounds.size; k.Size = Mathf.Clamp(.44f / Mathf.Max(.05f, Mathf.Max(s.x, Mathf.Max(s.y, s.z))), .3f, 5f); }

        /// <summary>Hangs on a wall or under the ceiling, or stands where no foe on foot has a way to (me: this one).</summary>
        internal static bool Aloft(PitRun run, PitFoe me, PitBody t)
        {
            if (run.Water.Space || run.Water.Wet(t.Chest)) return false; var nav = run.Floor.Nav; if (!nav.Walkable(t.Feet, .75f)) { int n = nav.Nearest(t.Feet, 1.3f); if (n < 0 || Mathf.Abs(nav.Place(n).y - t.Feet.y) > .7f) return true; } /* at the edge of a heap, close to a wall: that is still down here */ float up = t.Feet.y - me.Pos.y, flat = PitNav.Flat(t.Feet - me.Pos).magnitude; if (up > 1.9f && flat < 3f) return true; if (me.Flying) return false;
            float left; var way = nav.Way(me.Pos, t.Feet, false, out left); return way.sqrMagnitude < .01f && left > 2f;
        }
        /// <summary>The first of three arcs, from flat to steep, with nothing in its way; far down a low corridor, where every arc ends at the ceiling, a hard flat throw.</summary>
        internal static bool Arc(PitRun run, Vector3 from, Vector3 to, out float speed)
        {
            float far = Vector3.Distance(from, to); for (int i = 0; i < (far > 8f ? 4 : 3); i++)
            {
                speed = i == 3 ? Mathf.Clamp(far * 1.5f, 12f, 21f) : i == 0 ? Mathf.Clamp(far * 1.05f, 7f, 15f) : i == 1 ? Mathf.Clamp(far * .75f, 5f, 11f) : Mathf.Clamp(far * .55f, 3.6f, 8f); var v = PitShots.Lob(from, to, speed, Fall); float t = Mathf.Clamp(far / Mathf.Max(1f, speed), .35f, 3f); var a = from; bool free = true;
                for (int k = 1; k <= 12 && free; k++) { float s = t * k / 12f; var b = from + v * s + Vector3.down * (.5f * Fall * s * s); if (k == 12) b = Vector3.Lerp(a, to, .7f); free = !Physics.Linecast(a, b, run.Floor.Mask, QueryTriggerInteraction.Ignore); a = b; } if (free) return true;
            }
            speed = 9f; return false;
        }
    }

    internal abstract partial class PitBrain
    {
        /// <summary>What it throws at somebody it cannot get at. Falling things only (Fall 9); a brain may name its own.</summary>
        internal virtual PitShotKind Throws { get { return PitAnswers.Of(Me.Kind); } }
        /// <summary>false: somebody out of reach is no trouble for it (it flies, climbs, shoots by itself), or it never fights.</summary>
        internal virtual bool Answers { get { return !Thing && !(this is IAirFoe) && !(this is IPitFan); } } /// <summary>Asleep, waiting for its cue, being polite: it does nothing yet, so it throws nothing either.</summary>
        internal virtual bool Dozes { get { return false; } }
        /// <summary>When it last sent or landed anything of its own (Shoot, Land): then no answer is needed.</summary>
        internal float Tried = -99f; internal float OutFor; float answerWait, raised, noArc; internal int Lobs; /// <summary>For the tests: what keeps it from throwing.</summary>
        internal string Why;
        /// <summary>Half of the hardest blow it has.</summary>
        float Half { get { float most = 0f; foreach (var c in cues) if (c.Blow != null) most = Mathf.Max(most, c.Blow.Damage); if (Contact != null) most = Mathf.Max(most, Contact.Damage); if (most <= 0f) most = 12f; return Mathf.Clamp(most * .5f, 3f, 9f); } }
        bool Ropes { get { return Run.Script.Has(PitPowers.Hook); } } /* floor 9 was made for people on ropes: its foes get there by themselves */
        bool Free_ { get { return !Me.Is(PitMood.Stunned) && !Me.Is(PitMood.Hidden) && !Me.Is(PitMood.Frozen); } }

        /// <summary>Host, once a step: is my target up there where I cannot get at it?</summary>
        internal void Reckon(float dt)
        {
            if (!Answers || Dozes || Run.Script == null || Run.Script.Has(PitPowers.Jet | PitPowers.Glide)) { OutFor = 0f; return; } /* rooms for flying were made for people in the air */ var t = T; answerWait -= dt; if (raised > 0f)
            {
                raised -= dt; if (!Free_ || t == null || !t.Standing) { raised = 0f; Run.Script.Tell("raise", Me.Id, 1); return; } if (raised > 0f) return; float speed; var from = Palm; var to = t.Chest + PitNav.Flat(t.Velocity) * Mathf.Min(1.2f, Vector3.Distance(from, t.Chest) / 9f) * .5f * Run.Level.Lead; if (!PitAnswers.Arc(Run, from, to, out speed) && !PitAnswers.Arc(Run, from, to = t.Chest, out speed)) { Run.Script.Tell("raise", Me.Id, 1); answerWait = .5f; return; }
                Run.Script.Tell("lob", Me.Id, Me.ShotCount | Mathf.RoundToInt(speed * 100f) << 12, to); return;
            }
            bool far = t != null && t.Standing && PitAnswers.Aloft(Run, Me, t); OutFor = far ? Mathf.Min(OutFor + dt, 30f) : Mathf.Max(0f, OutFor - dt * 2f); if (!far) { noArc = 0f; return; }
            Why = OutFor < (Ropes ? 5f : 2f) ? "just out of reach" : answerWait > 0f ? "waits" : Run.Clock - Tried < (Me.Flying || Ropes ? 6f : 4f) && !Run.Untouched(t.Index, 9f) ? "tried something of its own" : !Free_ || Me.Is(PitMood.Air) ? "not free" : Run.Clock < Run.NextLob(t.Index) ? "somebody else threw" : null; if (Why != null) return; bool light = Stagger > 0f && !Rooted && !Drives; if (light && Me.Rig.Busy) { Why = "in the middle of something"; return; }
            float s; if (Vector3.Distance(Palm, t.Chest) > 26f || !PitAnswers.Arc(Run, Palm, t.Chest, out s)) { Why = "no way for a throw"; noArc += .4f; answerWait = .4f; if (light && !Me.Flying && noArc > 1f) { Vector3 at; noArc = 0f; if (Stand(t, out at)) { answerWait = 1.2f; Me.Rethink(Move_(at)); } } return; }
            noArc = 0f; answerWait = Rnd(3.6f, 5f); Run.LobAt(t.Index); raised = PitAnswers.Raise; if (light) Me.Rethink(Windup()); Run.Script.Tell("raise", Me.Id);
        }
        /// <summary>Stands still for its throw, looking up.</summary>
        IEnumerator Windup() { for (float t = 0f; t < PitAnswers.Raise + .45f; t += Dt) { if (T != null) Me.Face(T.Feet); yield return null; } }
        IEnumerator Move_(Vector3 at) { yield return WalkTo(at, .5f, 4f); }
        /// <summary>A place on the floor from where something thrown gets there.</summary>
        bool Stand(PitBody t, out Vector3 best)
        {
            best = Me.Pos; float least = 1e9f; bool any = false; float up = Palm.y - Me.Pos.y; for (int i = 0; i < 20; i++) { Vector3 at; if (!Run.Floor.Nav.Spot(Run.OnFloor(t.Feet), 2f, 9f, i * 7 + (int)(Run.Clock * 3f), out at)) continue; float s, d = PitNav.Flat(at - Me.Pos).magnitude; if (d >= least || !PitAnswers.Arc(Run, at + Vector3.up * up, t.Chest, out s)) continue; least = d; best = at; any = true; } return any;
        }
        /// <summary>Where the thing is held: a hand if it has one, else over its head.</summary>
        Vector3 Palm { get { Vector3 at; if (Me.Tall < 3f && (Me.Rig.TryPoint("hand", out at) || Me.Rig.TryPoint("hand_r", out at) || Me.Rig.TryPoint("hand_l", out at))) return at + Vector3.up * .15f; return Me.Middle + Vector3.up * (Me.Tall * .45f + .15f) + Me.Front * (Me.Radius * .4f); } }

        // ---- every machine
        PitRig held; string heldProp; float showing = -1f;
        internal void RaisesIt(bool off) { showing = off ? -1f : 0f; if (off) { Drop_(); return; } if (Run.Quiet) return; var k = Throws; PitAnswers.Fit(Run, k); Drop_(); var model = k.Prop == "" ? null : Run.Prop(k.Prop); if (model != null) { held = new PitRig(model, Run.Stage, "Raised " + k.Id); held.Light = Run.Floor.LightAt(Me.Middle); held.Root.localScale = Vector3.one * .01f; } Run.Glint(Me, null, true); Me.Say("_tell", .8f); }
        void Drop_() { if (held != null) { held.Dispose(); held = null; } }
        /// <summary>The thing in its hand grows and is lifted; its body leans back and then into the throw.</summary>
        internal void Show_(float dt)
        {
            if (showing < 0f) return; showing += dt; if (showing > PitAnswers.Raise + 1.5f) { showing = -1f; Drop_(); return; } if (Run.Quiet) return; float k = Mathf.Clamp01(showing / PitAnswers.Raise); var at = Palm + Vector3.up * (.3f * k); var kind = Throws;
            if (held != null) { held.Root.SetPositionAndRotation(at, Quaternion.Euler(0f, Me.Yaw, 25f * Mathf.Sin(showing * 22f) * k)); held.Root.localScale = Vector3.one * (kind.Size * Mathf.Lerp(.25f, 1f, Mathf.Clamp01(k * 1.6f))); held.Step(dt); } else Run.Fx.Pop(PitBit.Disc, at, .1f + .24f * k, .1f + .24f * k, .05f, Me.Model.Accent);
            if ((int)(showing * 12f) != (int)((showing - dt) * 12f)) Run.Fx.Pop(PitBit.Star, at, .2f + .35f * k, .05f, .16f, new Color(1f, .92f, .25f, .8f));
        }
        internal void Lobbed(int packed, Vector3 to)
        {
            showing = -1f; Drop_(); var k = Throws; PitAnswers.Fit(Run, k); Me.ShotCount = packed & 0xfff; float speed = (packed >> 12) / 100f; var from = Palm; var v = PitShots.Lob(from, to, speed, k.Fall); var s = Run.Shots.Fire(k, from, v, Me, Me.Target); s.Power = Me.Might * Half / Mathf.Max(1f, k.Damage); Lobs++; Tried = Run.Clock; if (!Run.Quiet) { Run.Fx.Pop(PitBit.Star, from, .15f, .5f, .12f, k.Ink); Me.Say("_do", .8f); }
        }
        internal void DropHeld() { Drop_(); }
    }

    internal sealed partial class PitRun
    {
        // One thing in the air per player at a time, more on harder levels; and what happens to somebody whom nobody can get at all.
        readonly float[] lobNext = new float[8]; internal float NextLob(int body) { return body >= 0 && body < lobNext.Length ? lobNext[body] : 0f; } internal void LobAt(int body) { if (body >= 0 && body < lobNext.Length) lobNext[body] = Clock + (Level.Ranged <= 1 ? 2.8f : Level.Ranged == 2 ? Level.Melee > 2 ? 1.5f : 1.9f : 1.1f); }
        // Somebody whom nobody can get at, nobody can throw at, for twelve seconds: his hands slip, or he is set down where the fight is. No fight is waited out.
        readonly float[] unmet = new float[8], grazed = new float[8]; internal int Fetched;
        /// <summary>Nothing has come near this body for so long: whatever is thrown at it all the time ends in a window frame or a beam.</summary>
        internal bool Untouched(int body, float seconds) { return body >= 0 && body < grazed.Length && Clock - grazed[body] > seconds; }
        internal void Unmet(float dt)
        {
            if (Script == null || !Script.Started || Script.Done || (Script.Given & ~PitPowers.Climb & ~PitPowers.Build) != 0) return; foreach (var b in Bodies)
            {
                if (b.Index >= unmet.Length) continue; if (!b.Standing || grazed[b.Index] <= 0f || grazed[b.Index] > Clock) { unmet[b.Index] = 0f; grazed[b.Index] = Clock; if (!b.Standing) continue; } foreach (var s in Shots.Live) if (!s.Gone && s.By != null && (s.At - b.Chest).sqrMagnitude < 2.6f) { grazed[b.Index] = Clock; break; } foreach (var f in Foes) if (!f.Dead && (f.Middle - b.Chest).sqrMagnitude < 5f + f.Radius * f.Radius) { grazed[b.Index] = Clock; break; } PitFoe near = null; bool met = false; float least = 1e9f; foreach (var f in Foes)
                {
                    if (f.Dead || !f.Brain.Answers || f.Brain.Dozes || f.Is(PitMood.Hidden) && (f.Age < 3f || f.Brain.Tried < 0f)) continue; /* still in its hiding place: no fight yet */ if (!PitAnswers.Aloft(this, f, b)) { met = true; grazed[b.Index] = Clock; break; } if (f.Target == b.Index && Clock - f.Brain.Tried < 6f && !Untouched(b.Index, 14f)) { met = true; break; } float d = (f.Pos - b.Feet).sqrMagnitude; if (d < least) { least = d; near = f; }
                }
                if (!met && near == null) grazed[b.Index] = Clock; if (met || near == null) { unmet[b.Index] = Mathf.Max(0f, unmet[b.Index] - dt * 2f); continue; } if ((unmet[b.Index] += dt) < 12f) continue; unmet[b.Index] = 0f; Fetched++; Vector3 at; if (!Floor.Nav.Within(near.Pos, b.Feet, out at)) at = near.Pos; Script.Tell("fetch", b.Index, 0, at);
            }
        }
        /// <summary>Every machine: things without a model of their own are a ball of stuffing in the color of who threw them.</summary>
        void Wads() { if (Quiet) return; foreach (var s in Shots.Live) if (!s.Gone && s.Rig == null && s.Kind == PitAnswers.Wad) { var ink = s.By != null ? s.By.Model.Accent : s.Kind.Ink; Fx.Pop(PitBit.Disc, s.At, .34f, .34f, .04f, ink); Fx.Pop(PitBit.Star, s.At, .42f, .3f, .05f, Color.Lerp(ink, Color.white, .5f)); } }
    }
}
#endif
