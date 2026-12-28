#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>
    /// Level 0 teaches everything (0.5.1). A lesson is always the same: one spoken line, a goal that names the button, a safe try that waits until you did it, then its use.
    /// Every machine watches its own player (Does) and tells the host, who goes on when everybody has done it, or half a minute after the first one. Help after a minute, the way opens after two and a half, never earlier.
    /// Whoever starts a room again, or has finished this level before and plays alone, is not taught again.
    /// </summary>
    internal sealed partial class OnAir
    {
        /// <summary>The safe tries that are about a button and not about a place.</summary>
        enum Try { None, Axe, Bare, Map, Armed }
        Try trying; readonly bool[] askedTry = new bool[8]; readonly float[] triedFor = new float[8]; int learned; bool knows, pipes;
        const string School = "speed.pit.school";
        /// <summary>Nothing has to be explained here any more.</summary>
        bool Taught { get { return Again || knows && Run.Players < 2; } }
        /// <summary>The fights of this level are a little gentler on EASY and MEDIUM: it is the first thing anybody plays.</summary>
        const float Gentle = .85f;
        internal override void Brought(PitTrip trip)
        {
            base.Brought(trip); knows = !Run.Quiet && !PitTest.Driving && PlayerPrefs.GetInt(School, 0) > 0; Soften();
        }
        /// <summary>Also after somebody has changed the difficulty on the way (PitCareerLevel).</summary>
        void Soften() { var l = Run.Level; if (l.Melee < 3 && Array.IndexOf(PitLevel.All, l) >= 0) Run.Level = new PitLevel { Name = l.Name, Damage = l.Damage * Gentle, Tell = l.Tell, Lead = l.Lead, Health = l.Health, Melee = l.Melee, Ranged = l.Ranged, Guns = l.Guns }; }
        /// <summary>The wall is for the gloves, and they come fourth.</summary>
        protected override string NoClimb(string room) { return room == "01" ? "the gloves are what this room gives" : base.NoClimb(room); }
        /// <summary>As on floor 1: the first gun of all comes empty, and loading it is the lesson.</summary>
        internal override bool Unloaded(string gun) { return gun == "gun:px4" && !Taught && !Run.Quiet && RoomNow == Index("01"); }

        void NoLesson() { trying = Try.None; pipes = false; learned = 0; Array.Clear(askedTry, 0, 8); Array.Clear(triedFor, 0, 8); }
        bool Learned(PitBody b) { return (learned & 1 << b.Index) != 0; }
        IEnumerator Learn(Try what, string line, string goal, string mark = null)
        {
            if (Taught) yield break; learned = 0; Tell("try", (int)what); Next_(line); Goal(goal); float some = 0f; yield return Wait(() => { Waits(Learned); return All(Learned) || Some(Learned) && (some += Dt) > 30f; }, line, mark); Tell("try", 0); Sting("sting"); yield return .5f;
        }
        /// <summary>Every machine, every frame: has my player done it?</summary>
        void Trying(float dt)
        {
            if (pipes) foreach (var b in Run.Bodies) { var you = b as PitSelf; if (you != null && Here == "01" && b.Feet.z < Place("pipe3").z + .4f) R23VRRig.PitStep(.3f); }
            if (trying == Try.None) return; foreach (var b in Run.Bodies) { int i = b.Index; if (!b.Owned || !b.Standing || askedTry[i]) continue; var you = b as PitSelf; bool does = you == null ? (triedFor[i] += dt) > 1.5f + 2f * (1f - Skill(b)) : Does(trying, you); if (!does) continue; askedTry[i] = true; Request("did", (int)trying, b.Feet, "", b); }
        }
        static bool Does(Try what, PitSelf you)
        {
            var held = you.Tools.Held; switch (what) { case Try.Axe: return held != null && held.What == "axe"; case Try.Bare: return held == null && !you.Loop.Gameplay.HasWeapon; case Try.Map: return you.Loop.TacticalMapOpen; case Try.Armed: return held != null || you.Loop.Gameplay.HasWeapon; default: return false; }
        }
        /// <summary>The test player: which button try does this one still owe?</summary>
        internal int Asks(PitBody b) { return trying == Try.None || b.Index > 7 || askedTry[b.Index] ? 0 : (int)trying; }
        /// <summary>That was it: a star on both hands of whoever did it.</summary>
        void Did(PitBody b) { if (Run.Quiet || b == null) return; Run.Sound.Play("weak_ping", b.Chest, 1f); Run.Fx.Pop(PitBit.Star, b.Chest + PitNav.Flat(b.Look).normalized * .8f, .15f, 1f, .4f, gold); if (b is PitSelf) { PitSelf.Buzz(0, .8f, .12f); PitSelf.Buzz(1, .8f, .12f); } }
        /// <summary>The crew puts an axe into everybody's bag; the gun stays in the hand.</summary>
        void Pocket(string what) { foreach (var b in Run.Bodies) { if (!b.Owned) continue; var you = b as PitSelf; if (you == null) { b.Take(what, null); continue; } if (you.Tools.Has(what)) continue; var held = you.Tools.Held; if (you.Tools.Take(what, null)) you.Tools.Hold(held); } }
        string Or(string mark, string otherwise) { return HasMark(mark) ? mark : otherwise; }
        /// <summary>Whatever of this kind is still whole breaks by itself.</summary>
        void Smash(string kind) { foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f.Kind == kind) Run.Kill(f, -1, Vector3.up); }

        // ---------------------------------------------------------------- 01: walk, jump, shoot, choose, hold on

        IEnumerator CoatCheck()
        {
            Tell("room", Index("01")); Cue("quiet"); Heat(0f); Goal(""); yield return .4f; if (!Taught) { Say("r_l0_01_show"); yield return 1f; Goal("LEFT STICK: WALK"); Say("r_l0_01_walk"); var stood = new Vector3[Run.Bodies.Count]; for (int i = 0; i < stood.Length; i++) stood[i] = Run.Bodies[i].Feet; for (float t = 0f; t < 6f && !Some(b => b.Index < stood.Length && PitNav.Flat(b.Feet - stood[b.Index]).magnitude > 1f); t += Dt) yield return null; }
            // One line for the sticks, no gate. The pipes are the first thing that needs a button.
            Tell("pipes", Taught ? 0 : 1); Tale("r_l0_01_jump"); for (int i = 1; i <= 3 && HasMark("pipe" + i); i++) { float over = Mark("pipe" + i).z + .3f; if (Taught) break; Goal(i == 1 ? "{jump}: JUMP THE PIPE" : i == 2 ? "{jump}: TWO MORE PIPES" : "{jump}: ONE MORE PIPE"); yield return Reach("jump" + i, b => b.Feet.z > over, "r_l0_01_jump"); if (i == 1) Sting("sting"); } Tell("pipes", 0);
            yield return First("gun:px4", "gun1", "r_l0_01_gun", "{grip}: TAKE THE GUN"); if (!Taught)
            {
                if (!Run.Quiet && Me != null) yield return Until(() => Each("loaded"), Enough); for (int i = 1; i <= 3; i++) Foe("bottle", "bottle" + i, 0, 1f, null, false); Errand = Mark("range1"); Next_("r_l0_01_bottles"); int left = 3; Goal("{trigger}: HIT 3 BOTTLES");
                yield return Wait(() => { int n = Count("bottle"); if (n != left) { left = n; if (n > 0) Goal(n == 1 ? "{trigger}: LAST BOTTLE" : "{trigger}: TWO MORE BOTTLES"); } return n == 0; }, "r_l0_01_aim", "bottle2", () => Smash("bottle")); Errand = null; Sting("clear"); Goal(""); Say("h_l0_01_shots"); yield return 4.6f;
                Tell("pocket", 0, 0, Vector3.zero, "axe"); yield return .3f; yield return Learn(Try.Axe, "r_l0_01_wheel", "{wheel}: PICK THE AXE"); Foe("smashbox", "crate1", 0, 1f, null, false); Next_("r_l0_01_crate"); Goal("SWING IT: SMASH THE BOX"); Errand = Mark("crate1"); Tell("course", 1, 0, Vector3.zero, "crate1"); yield return Wait(() => Count("smashbox") == 0, "r_l0_01_crate", "crate1", () => Smash("smashbox")); Tell("course", 0); Errand = null; Sting("clear"); yield return .6f;
                yield return Learn(Try.Bare, "r_l0_01_bare", "{fists}: EMPTY HANDS");
            }
            else Tell("pocket", 0, 0, Vector3.zero, "axe");
            Tell("unsay"); yield return Gift("gloves", "gloves", "r_l0_01_gloves", "TOUCH THE GLOVES", PitPowers.Climb, "GLOVES", "{grip} TO HOLD ON"); float one = Mark("top1").y, two = Mark("top2").y;
            Next_("r_f4_01_climb"); Goal("{grip} ON YELLOW, PULL UP"); yield return Reach("climb1 top1", b => b.Feet.y > one - .4f, "r_f4_01_climb"); Sting("sting"); Next_("r_f4_01_higher"); Goal("{grip} ON THE HIGH ONE"); yield return Reach("climb2 top2", b => b.Feet.y > two - .4f, "r_f4_01_climb");
            Heat(-1f); Cue("crawl"); yield return Learn(Try.Armed, "r_l0_01_armed", "{fists}: YOUR WEAPON"); Tale("r_f4_01_rain"); Goal("HIT THE UMBRELLAS"); Foe("brollybat", "high1", 1); yield return 2.2f; Goal("HIT THE UMBRELLAS"); Foe("brollybat", "high2", 1); yield return 1.6f; Foe("brollybat", "high3", 1); yield return Clear(); yield return Breath(1.2f, "soda", "item4"); Goal("GO ON");
        }
        /// <summary>A gun on its own pedestal, right at the mark. Goes on when everybody has it.</summary>
        IEnumerator First(string gun, string mark, string line, string goal, float most = Enough)
        {
            if (!HasMark(mark)) { yield return Arm(gun, "item1", Taught ? null : line, goal, most); yield break; }
            Give(gun, mark, true); Next_(line); Goal(goal); Errand = Mark(mark); float t = 0f, more = 0f; bool said = false; while (t < most && !(Everybody(gun) && (Each(gun) || (more += Dt) > 8f))) { t += Dt; if (!said && t > Help) { said = true; Say("r_f4_arrows"); Tell("point", 1, 0, Mark(mark)); } yield return null; } Errand = null; Tell("point", 0);
        }

        // ---------------------------------------------------------------- never dry

        float dryAt; /// <summary>Every machine: in the big fights of this level nobody runs out of ammunition, wherever they are, on foot or on wings.</summary>
        void Dry(float dt)
        {
            var you = Me; if (you == null || Run.Alive == 0 || Here != "06" && Here != "08" && Here != "10") return; dryAt -= dt; if (!you.Standing || dryAt > 0f) return; dryAt = .5f; int have = 0; bool any = false; var guns = you.Loop.Gameplay; foreach (var c in you.Tools.Bag) if (c.IsGun && c.Gun != null && PitTools.Shoots(c.What)) { any = true; have += guns.ReadWeaponState(c.Gun).Loaded + guns.ReadReserve(c.Gun); }
            if (!any || have > 45) return; dryAt = 9f; Request("dry", have, you.Feet, "", you);
        }
        /// <summary>Host: a box where they are. On a floor it lies a step ahead; in the air it hangs where they are going.</summary>
        void Box(PitBody who)
        {
            var way = PitNav.Flat(who.Look); way = way.sqrMagnitude > .01f ? way.normalized : Vector3.forward; Vector3 at; for (int i = 0; i < 5; i++) { at = Run.OnFloor(who.Feet + Quaternion.Euler(0, (i + 1) / 2 * (i % 2 == 0 ? 50f : -50f), 0) * way * 1.8f + Vector3.up * .5f); if (Mathf.Abs(at.y - who.Feet.y) < 1.2f && Run.Floor.Nav.Walkable(at, .5f)) { Run.Items.Put("ammo", at, 0f, false); return; } }
            at = who.Chest + way * 2.2f + Vector3.ClampMagnitude(who.Velocity, 14f) * .55f + Vector3.down * .4f; if (!Run.Floor.Clear(who.Chest, at)) at = who.Chest + way * .4f + Vector3.down * .4f; Run.Items.Put("ammo", at, 0f, false);
        }
    }
}

namespace Ashfall.Integration.Playable
{
    public sealed partial class R23VRRig
    {
        static float pitStep, pitStepUntil = -1f; /// <summary>Level 0: for the next moment nobody walks up on anything higher than this, one has to jump (the three pipes). Runs out by itself, so that it can never stay on.</summary>
        internal static void PitStep(float most) { pitStep = most; pitStepUntil = Time.realtimeSinceStartup + .3f; }
        static bool PitStepRefused(float rise) { return Time.realtimeSinceStartup < pitStepUntil && rise > pitStep; }
    }
}
#endif
