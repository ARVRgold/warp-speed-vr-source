#if UNITY_6000_0_OR_NEWER
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal enum PitSpell { Chicken, Feather, Tiny }

    internal sealed partial class PitFoe
    {
        /// <summary>How hard it hits right now (1: as ever). A shrunken one scratches.</summary>
        internal float Might = 1f;
        /// <summary>From any machine: its brain (on the host) hears a word.</summary>
        internal void Told(int word, PitBody by) { if (Run.Host) Brain.Heard(word, by); else Run.Net.Word(this, word); }
    }
    internal sealed partial class PitRun { /// <summary>Foe words of floor 8 (50 to 54): a shield was pushed into it.</summary>
        internal const int WordPushed = 50; }

    /// <summary>
    /// Three spells on any foe (0.5.0, floor 8): ten seconds a CHICKEN, up in the air like a FEATHER, or TINY. The host says so with the word "spell"; every machine changes the body, only the host changes the mind.
    /// The big ones are too heavy for all three and only sneeze.
    /// </summary>
    internal sealed class PitSpells
    {
        sealed class Under { public PitFoe Foe; public PitSpell Kind; public float Age, Long, Scale, Stagger; public bool Flew, Minds; public PitRig Body; public Vector3 Was; }
        readonly PitRun run; readonly List<Under> all = new List<Under>(); internal int Casts; internal PitSpells(PitRun run) { this.run = run; }
        internal static readonly Color[] Inks = { new Color(1f, .48f, .78f), new Color(.35f, .75f, 1f), new Color(.45f, 1f, .35f) }; static readonly string[] Names = { "chicken", "feather", "tiny" };
        internal static bool Heavy(PitFoe f) { return f.Model.Size > 2.7f || f.Most > 480f || f.Brain.Rooted; }
        internal bool Has(PitFoe f, PitSpell kind) { foreach (var u in all) if (u.Foe == f && u.Kind == kind) return true; return false; } internal bool Any(PitFoe f) { foreach (var u in all) if (u.Foe == f) return true; return false; }

        /// <summary>From any machine: a bottle broke here, or a rune hit somebody.</summary>
        internal void Splash(Vector3 at, float radius, PitSpell kind, PitBody by, PitFoe but = null) { for (int i = 0; i < run.Foes.Count; i++) { var f = run.Foes[i]; if (f == but || !f.Targetable || Mathf.Max(0f, f.Gap(at, at)) > radius) continue; run.Script?.Request("spell", f.Id | (int)kind << 16, f.Middle, "", by); } }
        /// <summary>Host: passes it on.</summary>
        internal void Asked(int a) { var f = run.Find(a & 0xffff); if (f == null || f.Dead) return; run.Script.Tell("spell", a, 0, f.Middle); }
        /// <summary>Every machine.</summary>
        internal void Cast(int id, PitSpell kind)
        {
            var f = run.Find(id); if (f == null || f.Dead) return; Casts++; var ink = Inks[(int)kind]; if (!run.Quiet) { run.Fx.Burst(PitBit.Puff, f.Middle, 12, 2.6f, Mathf.Clamp(f.Tall * .4f, .3f, 1.2f), .6f, ink, -.5f); run.Fx.Burst(PitBit.Star, f.Middle, 8, 3.5f, .16f, .7f, Color.white, 1f); run.Sound.Play(kind == PitSpell.Chicken ? "chicken_cluck" : "spell_" + Names[(int)kind], f.Middle, 1f); }
            if (Heavy(f)) { if (!run.Quiet) f.Rig.Hurt(1f); if (run.Host) f.Wound(45f, f.Middle, Vector3.zero, PitPain.Shock, f.LastBy, .5f); return; } foreach (var o in all) if (o.Foe == f) { if (o.Kind == kind) { o.Age = Mathf.Min(o.Age, .3f); return; } End(o, false); all.Remove(o); break; }
            var u = new Under { Foe = f, Kind = kind, Long = kind == PitSpell.Feather ? 6.5f : 10f, Scale = f.Scale, Stagger = f.Brain.Stagger, Flew = f.Flying, Was = f.Pos }; all.Add(u); f.Brain.Stagger = 0f; f.Set(PitMood.Air | PitMood.Hot | PitMood.Safe, false);
            if (kind == PitSpell.Chicken) { f.Flying = false; f.Might = 0f; var m = run.Quiet ? null : run.Prop("chicken"); if (m != null) { u.Body = new PitRig(m, run.Stage, "Chicken " + f.Id); u.Body.Play("hatch", 1f, false, 0f, 0f); u.Body.SetBase("run"); f.Rig.Renderer.enabled = false; } } else if (kind == PitSpell.Tiny) f.Might = .34f; if (run.Host && kind != PitSpell.Tiny) Mind(u);
        }
        void Mind(Under u) { u.Minds = true; u.Foe.Rethink(u.Kind == PitSpell.Chicken ? Clucks(u) : Floats(u)); }
        /// <summary>A chicken runs here and there, stops, looks, runs on. It has no plans.</summary>
        IEnumerator Clucks(Under u)
        {
            var f = u.Foe; try
            {
                float turn = f.Yaw, t = 0f; while (u.Age < u.Long && !f.Dead) { if ((t -= f.Brain.Dt) < 0f) { t = run.Fx.R(.4f, 1.3f); turn = f.Yaw + run.Fx.R(-150f, 150f); f.Rig.LookAt = null; } bool stops = t < .3f; var way = Quaternion.Euler(0, turn, 0) * Vector3.forward; if (!run.Floor.Nav.Walkable(f.Pos + way * .7f)) { turn += 97f; t = Mathf.Max(t, .3f); } if (!stops) f.Go(way * 3.2f); yield return null; }
            }
            finally { u.Minds = false; }
        }
        /// <summary>Up softly, hangs there and kicks, then somebody remembers gravity.</summary>
        IEnumerator Floats(Under u)
        {
            var f = u.Foe; try
            {
                f.Rest(); f.Set(PitMood.Stunned, true); f.Set(PitMood.Air, true); float up = 2.5f; RaycastHit hit; if (Physics.Raycast(f.Pos + Vector3.up * .3f, Vector3.up, out hit, 2.6f + f.Tall, run.Floor.Mask, QueryTriggerInteraction.Ignore)) up = Mathf.Max(.4f, hit.distance - f.Tall - .2f); var from = f.Pos; while (u.Age < u.Long - .8f && !f.Dead) { var at = from + Vector3.up * (up * Mathf.SmoothStep(0f, 1f, u.Age / 1.4f) + .14f * Mathf.Sin(u.Age * 2.1f) * Mathf.Clamp01(u.Age - 1f)); at.x = f.Pos.x; at.z = f.Pos.z; f.Pos = at; f.Vel = f.Want = Vector3.zero; yield return null; }
                float fall = 0f, floor = run.OnFloor(new Vector3(f.Pos.x, from.y, f.Pos.z)).y; while (f.Pos.y > floor + .02f && !f.Dead) { fall += 13f * f.Brain.Dt; f.Pos.y = Mathf.Max(floor, f.Pos.y - fall * f.Brain.Dt); f.Vel = Vector3.zero; yield return null; } if (!u.Flew) { f.Wound(38f, f.Pos, Vector3.zero, PitPain.Bash, f.LastBy, 0f); run.Script?.Tell("sound", 100, 0, f.Pos, "thump"); } for (float t = 0f; t < .7f && !f.Dead; t += f.Brain.Dt) yield return null;
            }
            finally { u.Minds = false; f.Set(PitMood.Air, false); f.Set(PitMood.Stunned, false); }
        }
        internal void Step(float dt)
        {
            for (int i = all.Count - 1; i >= 0; i--)
            {
                var u = all[i]; var f = u.Foe; u.Age += dt; if (f.Dead) { if (!run.Quiet && u.Body != null) { run.Fx.Burst(PitBit.Feather, u.Body.Root.position + Vector3.up * .3f, 16, 3f, .2f, 1.4f, Color.white, 1.2f); run.Sound.Play("chicken_die", u.Body.Root.position, 1f); } u.Body?.Dispose(); u.Body = null; all.RemoveAt(i); continue; } if (!run.Foes.Contains(f)) { u.Body?.Dispose(); all.RemoveAt(i); continue; }
                if (u.Age >= u.Long) { End(u, true); all.RemoveAt(i); continue; } if (run.Host && !u.Minds && u.Kind != PitSpell.Tiny && u.Age < u.Long - 1f) Mind(u); /* something else has taken its mind meanwhile */
                float k = Mathf.Clamp01(u.Age * 4f) * Mathf.Clamp01((u.Long - u.Age) * 5f); if (u.Kind == PitSpell.Tiny) { float bounce = 1f + .25f * Mathf.Exp(-5f * u.Age) * Mathf.Sin(u.Age * 26f); f.Scale = Mathf.Lerp(u.Scale, u.Scale * .36f * bounce, k); } else if (u.Kind == PitSpell.Chicken) f.Scale = Mathf.Lerp(u.Scale, .62f / Mathf.Max(.3f, f.Model.Height), k); else { f.Brain.Roll = 16f * Mathf.Sin(u.Age * 1.7f) * k; f.Brain.Lean = 14f * Mathf.Sin(u.Age * 2.3f + 1f) * k; if (!run.Quiet && (int)(u.Age * 5f) != (int)((u.Age - dt) * 5f)) run.Fx.Burst(PitBit.Feather, f.Pos, 1, .6f, .16f, 1.2f, Inks[1], .6f); }
                if (u.Body != null) { u.Body.Root.SetPositionAndRotation(f.Pos, Quaternion.Euler(0, f.Yaw, 0)); u.Body.Light = f.Rig.Light; float ground = PitNav.Flat(f.Pos - u.Was).magnitude; u.Was = f.Pos; u.Body.SetBase(ground / Mathf.Max(.001f, dt) > .5f ? "run" : "flap"); u.Body.Step(dt); if ((int)(u.Age * 1.4f) != (int)((u.Age - dt) * 1.4f)) run.Sound.Play("chicken_cluck", f.Pos, .7f); f.Rig.Renderer.enabled = false; }
            }
            if (run.Host) foreach (var s in run.Shots.Live) { if (s.Friendly || s.Gone || s.Age < .12f || s.Kind.Prop == null || !s.Kind.Prop.StartsWith("rune_", System.StringComparison.Ordinal)) continue; foreach (var f in run.Foes) { if (f == s.By || !f.Targetable || f.Gap(s.At, s.At) > .22f) continue; int kind = System.Array.IndexOf(Names, s.Kind.Prop.Substring(5)); run.Shots.End(s, true); run.Net?.ShotEnded(s); if (kind >= 0) Asked(f.Id | kind << 16); break; } }
        }
        void End(Under u, bool puff)
        {
            var f = u.Foe; f.Scale = u.Scale; f.Might = 1f; f.Flying = u.Flew; f.Brain.Stagger = u.Stagger; if (u.Kind == PitSpell.Feather) f.Brain.Roll = f.Brain.Lean = 0f; if (u.Body != null) { u.Body.Dispose(); u.Body = null; f.Rig.Renderer.enabled = true; } if (run.Host && u.Minds) f.Rethink(null); if (puff && !run.Quiet) { run.Fx.Burst(PitBit.Puff, f.Middle, 7, 1.8f, .4f, .4f, Inks[(int)u.Kind], 0f); run.Sound.Play("spell_off", f.Middle, .8f); }
        }
        internal void Clear() { foreach (var u in all) u.Body?.Dispose(); all.Clear(); }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Tools
{
    /// <summary>A bottle out of a wizard's kitchen (0.5.0, floor 8): squeeze, swing, let go. Pink makes chickens, blue makes feathers, green makes everything small. Three of a kind come together; the first is thrown by the very hand that took it.</summary>
    internal sealed class Potion : PitTool
    {
        static readonly PitShotKind[] Kinds_ = { Bottle("potion_chicken", 0), Bottle("potion_feather", 1), Bottle("potion_tiny", 2) }; static PitShotKind Bottle(string id, int kind) { return new PitShotKind(id) { Speed = 12f, Fall = 9f, Damage = 6f, Push = 1f, Radius = .16f, Life = 5f, Spin = 640f, Ink = PitSpells.Inks[kind], Pain = PitPain.Goo, Sound = "potion_break", Landed = (run, s, b) => { if (!run.Quiet) { run.Fx.Burst(PitBit.Puff, s.At, 12, 3f, .7f, .7f, s.Kind.Ink, -.3f); run.Fx.Flat(PitBit.Disc, run.OnFloor(s.At), .4f, 3.4f, .7f, new Color(s.Kind.Ink.r, s.Kind.Ink.g, s.Kind.Ink.b, .55f)); run.Fx.Burst(PitBit.Drop, s.At, 8, 4f, .1f, .5f, s.Kind.Ink, 9f); } if (s.Thrower != null && s.Thrower.Owned) run.Spells.Splash(s.At, 1.7f, (PitSpell)kind, s.Thrower); } }; }
        int left = 3, hand = -1; float next; bool taken; readonly LetGo hold = new LetGo(); PitShotKind Kind { get { return Id == "potion_chicken" ? Kinds_[0] : Id == "potion_feather" ? Kinds_[1] : Kinds_[2]; } } PitHand Mine { get { return Me.Hands[hand < 0 ? Me.Main : hand]; } } /// <summary>The hand with the bottle.</summary>
        internal int With { get { return hand < 0 ? Me.Main : hand; } }
        internal override string Label { get { return Id == "potion_chicken" ? "CHICKEN" : Id == "potion_feather" ? "FEATHER" : "TINY"; } } internal override string Detail { get { return "SWING, LET GO"; } } internal override int Count { get { return left; } }
        protected override void Ready() { hand = Me.Hands[0].Grip > .5f && Me.Hands[1].Grip <= .5f ? 0 : Me.Hands[1].Grip > .5f && Me.Hands[0].Grip <= .5f ? 1 : Me.Main; taken = Me.Hands[hand].Grip > .5f; }
        protected override void Use(float dt)
        {
            next -= dt; var h = Mine; if (taken) { taken = false; hold.Caught(h); } if (Rig != null) { Rig.Root.SetPositionAndRotation(h.At + h.Up * .03f, h.Turn); if (Rig.Root.gameObject.activeSelf != next <= 0f) Rig.Root.gameObject.SetActive(next <= 0f); } bool go = hold.Step(h); if (next > 0f || left <= 0) { if (left <= 0 && next <= 0f) Bag.Spent(Id); return; }
            if (!go || h.V.magnitude < 1.3f) return; hold.Thrown(); left--; next = .35f; var way = h.V.normalized; var f = Run.NearestFoe(h.At, 16f, way, 18f) ?? Run.NearestFoe(h.At, 9f, PitNav.Flat(way), 26f); var k = Kind; Vector3 v = f != null ? PitShots.Lob(h.At, f.Middle + f.Vel * Mathf.Min(.8f, Vector3.Distance(f.Middle, h.At) / k.Speed), k.Speed, k.Fall) : way * Mathf.Clamp(h.V.magnitude * 3.2f, 7f, 14f) + Vector3.up * 1.4f; var s = Run.Shots.Throw(k, h.At, v, Me); Run.Net?.ShotReturned(s); Run.Sound.Play("record_throw", h.At, .8f); PitSelf.Buzz(With, .5f, .05f);
        }
        protected override void Seat() { Stick(Rig, With); }
        internal override bool Refill() { if (left >= 3) return false; left = 3; return true; } internal void More() { left = 3; } internal override void Show(bool on) { base.Show(on); if (!taken) hold.Forget(); }
    }
}
#endif
