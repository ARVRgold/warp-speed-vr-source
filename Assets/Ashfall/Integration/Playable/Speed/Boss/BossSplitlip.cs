#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Boss
{
    /// <summary>
    /// SPLITLIP: a blade duelist who leaps around you from perch to perch, shrugs off anything slow, and lunges on the third beat.
    /// Meet the lunge with a blade, shoot it out of the air on the way in, or be the faster one: any hit at 40 m/s goes through.
    /// </summary>
    public sealed class BossSplitlip : SpeedBoss
    {
        enum Do { Leap, Stalk, Tell, Lunge, Land, Stagger }
        const float LungeDamage = 46f, Reach = 2.0f, ParryWithin = 11f, FastEnough = 40f;
        protected override int FullOpenings { get { return 4; } } protected override int GuestOpenings { get { return 2; } }
        Do now = Do.Stalk; float age, wait, length, leapTime, blade; int hops, chain, blind; Vector3 from, to, way = Vector3.forward, was, slide; bool struck, feint, air, beat1, beat2; ChargeLane road; string say = "";
        static readonly Color Ink = new Color(.95f, .16f, .52f);

        internal override string Doing { get { return now.ToString(); } }
        protected override string Hint { get { return now == Do.Tell ? "WAIT FOR THE THIRD BEAT" : now == Do.Lunge ? "NOW" : Opened == 0 || Shrugged > 12 ? (Blade ? "PARRY THE LUNGE, OR HIT AT 40 M/S" : "SHOOT THE LUNGE, OR HIT AT 40 M/S") : say; } }
        bool Blade { get { var g = Loop.Gameplay; return g != null && Networking.R24LanLoadout.Melee(g.ActiveWeaponId); } }

        protected override void Begin()
        {
            Runtime.PuppetGun(Index, "katana"); road = ChargeLane.Create(Loop.transform); Vector3 at, away = Flat(Feet - PlayerFeet); if (Place(PlayerFeet, 12f, 20f, away.sqrMagnitude > 1f ? HeadingOf(away) : Yaw, out at, 2.4f, .4f)) Feet = at;
            SpeedVoice.Preload("splitlip_intro", "splitlip_taunt", "splitlip_attack", "splitlip_open", "splitlip_hurt", "splitlip_beaten", "splitlip_win"); Face(); wait = 1f; Idle();
        }
        protected override void Clean() { if (road != null) Object.Destroy(road.gameObject); road = null; }
        void Go(Do next) { now = next; age = 0f; }
        void Face(float rate = 0f) { Vector3 d = Flat(PlayerFeet - Feet); if (d.sqrMagnitude < .01f) return; float h = HeadingOf(d); Yaw = rate <= 0f ? h : Mathf.MoveTowardsAngle(Yaw, h, rate); }
        Vector3 Local(Vector3 world) { return Quaternion.Euler(0f, -Yaw, 0f) * world; }
        Vector3 World_(Vector3 local) { return Quaternion.Euler(0f, Yaw, 0f) * local; }
        Vector3 BladeTip { get { Vector3 m; Runtime.TryMuzzle(Index, out m); return m; } }

        void Idle()
        {
            // Low guard: the blade trails behind the hip and breathes.
            Crouch = .34f + Mathf.Sin(Clock * 2.4f) * .03f; Grounded = true; Diving = Gliding = false; Velocity = Vector3.zero; LeftHand = new Vector3(-.20f, 1.05f, .34f); RightHand = new Vector3(.38f, .82f + Mathf.Sin(Clock * 2.4f) * .02f, -.06f); Aim = World_(new Vector3(.45f, -.30f, -.80f));
        }

        protected override void Introduce(float dt, float share)
        {
            Face(400f * dt); Idle(); float up = Mathf.Clamp01(share * 2.4f - .4f); RightHand = Vector3.Lerp(RightHand, new Vector3(.22f, 1.50f, .42f), up); Aim = Vector3.Slerp(Aim, World_(new Vector3(-.92f, .18f, .35f)), up); if (up > .9f) Fx.Glow(BladeTip, .4f + .5f * Mathf.Sin(share * 20f) * .5f, Ink);
        }

        protected override void Guard(float dt)
        {
            age += dt; blade = Mathf.MoveTowards(blade, 0f, dt * 3f);
            switch (now)
            {
                case Do.Stalk:
                    Idle(); Face(540f * dt); wait -= dt; if (road != null) road.Hide();
                    if (wait > 0f) break;
                    bool sees = !Hidden && PlayerUp && (PlayerChest - Chest).sqrMagnitude < 50f * 50f && (Clear(Chest, PlayerChest, .3f) || blind > 1 && (Clear(Chest, PlayerChest) || Clear(Chest, PlayerHead)));
                    // Wedged into a corner nothing has a clear run at you: it comes close and goes for it anyway.
                    if (hops <= 0 && (sees || blind > 4 && PlayerUp && !Hidden && (PlayerChest - Chest).sqrMagnitude < 15f * 15f)) { blind = 0; Ready(1f); break; }
                    if (hops <= 0 && PlayerUp && !Hidden) blind++; if (!Hop()) wait = .3f; break;
                case Do.Leap: Leaping(dt); break;
                case Do.Tell: Telling(dt); break;
                case Do.Lunge: Lunging(dt); break;
                case Do.Land:
                    Feet = Drop(Feet + slide * dt, dt); slide = Vector3.MoveTowards(slide, Vector3.zero, 60f * dt); Velocity = slide; Diving = false; Crouch = .62f; LeftHand = new Vector3(-.40f, .60f, .30f); RightHand = new Vector3(.52f, 1.0f, -.35f); Aim = World_(new Vector3(.5f, .25f, -.8f));
                    if (age < .38f) break; if (chain > 0 && PlayerUp && !Hidden) { chain--; Face(); Ready(.6f); } else Rest(); break;
                default: Rest(); break;
            }
            if (Lost(Feet)) { Vector3 at; Feet = Place(PlayerFeet, 10f, 20f, Yaw, out at, 2.4f, .4f) ? at : PlayerFeet; Rest(); }
        }
        void Rest() { hops = Random.Range(1, 3) + (Hard > .5f ? 1 : 0); wait = Mathf.Lerp(.55f, .3f, Hard); Go(Do.Stalk); if (road != null) road.Hide(); }

        // ---- from perch to perch
        bool Hop()
        {
            Vector3 at = Vector3.zero; bool found = false;
            // It has not seen you for a while: a perch with a view, and closer.
            for (int i = 0; blind > 0 && !found && i < 5; i++) found = Place(PlayerFeet, 6f, blind > 2 ? 11f : 16f, Random.Range(0f, 360f), out at, 2.4f, .4f) && Clear(at + Vector3.up * 1.2f, PlayerChest) && Vector3.Distance(at, Feet) > 3f;
            if (!found && !Place(PlayerFeet, blind > 2 ? 6f : 11f, blind > 2 ? 13f : 21f, Random.Range(0f, 360f), out at, 2.4f, .4f)) return false; from = Feet; to = at; float d = Vector3.Distance(from, to); length = Mathf.Clamp(d / 34f, .34f, .85f); hops--; Go(Do.Leap);
            Fx.Star(Feet + Vector3.up * .6f, 1.1f, Ink, .2f); SpeedModifierBus.RaiseSfx("glider_fold", Feet, .5f); was = Chest; return true;
        }
        void Leaping(float dt)
        {
            float t = Mathf.Clamp01(age / length), arc = Mathf.Clamp(Vector3.Distance(from, to) * .22f, 1.6f, 6f); Vector3 at = Vector3.Lerp(from, to, t) + Vector3.up * (Mathf.Sin(t * Mathf.PI) * arc); Velocity = (at - Feet) / Mathf.Max(.001f, dt); Feet = at; Face(700f * dt); Grounded = false; Diving = true; Crouch = .4f;
            LeftHand = new Vector3(-.5f, 1.3f, -.1f); RightHand = new Vector3(.55f, 1.15f, -.25f); Aim = World_(new Vector3(.5f, .1f, -.85f)); Trail(.05f);
            if (t < 1f) return; Feet = to; wait = Mathf.Lerp(.5f, .22f, Hard); Go(Do.Stalk); Fx.Ring(Feet + Vector3.up * .1f, Vector3.up, 1.6f, Ink, .25f); SpeedModifierBus.RaiseSfx("riff_landing", Feet, .4f);
        }
        void Trail(float width) { Vector3 c = Chest; if ((c - was).sqrMagnitude > .3f) { Fx.Zap(was, c, Ink, .26f, width); was = c; } }

        // ---- one, two, and
        void Ready(float slow) { Go(Do.Tell); leapTime = slow * Mathf.Lerp(.95f, .62f, Hard); feint = SecondHalf && Hard > .35f && Random.value < .28f; beat1 = beat2 = false; if (slow >= 1f && Random.value < .55f) SpeedVoice.Say("splitlip_attack", SpeedVoice.Line, 1f, Voice); }
        void Telling(float dt)
        {
            float share = age / leapTime; if (!beat1) { beat1 = true; SpeedModifierBus.RaiseSfx("kill_drum_2", Chest, 1f); } if (!beat2 && share > .5f) { beat2 = true; SpeedModifierBus.RaiseSfx("kill_drum_5", Chest, 1f); blade = 1f; }
            if (feint && share > .62f) { feint = false; hops = 1; if (Hop()) return; }
            Vector3 aimAt = PlayerChest + PlayerVelocity * (Vector3.Distance(Chest, PlayerChest) / 45f) * Mathf.Lerp(.5f, .9f, Hard); if (share < .72f) { way = (aimAt - Chest).normalized; Face(720f * dt); }
            Grounded = true; Diving = false; Velocity = Vector3.zero; Crouch = Mathf.Lerp(.34f, .56f, share); LeftHand = new Vector3(.02f, 1.36f, .52f); RightHand = new Vector3(.40f, 1.62f, -.16f); Aim = World_(new Vector3(-.35f, .45f, -.80f));
            Fx.Glow(BladeTip, .35f + share * 1.1f + blade * .5f, Color.Lerp(Ink, Color.white, share * .7f)); road.Show(Chest + way * 1f, way, Mathf.Min(34f, Vector3.Distance(Chest, PlayerChest) + 6f), .55f, share, share >= .72f, true, Ink, dt);
            if (share < 1f) return; Go(Do.Lunge); from = Feet; was = Chest; struck = false; SpeedModifierBus.RaiseSfx("boss_lunge", Chest, 1f); Fx.Star(Chest, 1.8f, Color.white, .2f);
        }
        void Lunging(float dt)
        {
            float speed = Mathf.Lerp(40f, 52f, Hard), run = speed * dt; Vector3 before = Feet; RaycastHit hit; bool wall = Physics.SphereCast(Chest, .35f, way, out hit, run + .3f, World, QueryTriggerInteraction.Ignore); Feet += way * (wall ? Mathf.Max(0f, hit.distance - .3f) : run); Velocity = way * speed;
            Yaw = HeadingOf(Flat(way)); Grounded = false; Diving = true; Crouch = .5f; LeftHand = new Vector3(-.45f, 1.0f, -.35f); RightHand = new Vector3(.12f, 1.34f, .66f); Aim = way; Trail(.14f); Fx.Glow(BladeTip, .9f, Color.white); road.Hide();
            float far = Vector3.Distance(Chest, PlayerChest); Vector3 point;
            if (!struck && far < ParryWithin * .75f && Parry(out point)) { Parried(point, false); return; }
            if (!struck && PlayerUp && Close(before + Vector3.up * 1.2f, Chest, PlayerChest) < Reach) { struck = true; Strike(LungeDamage, Chest, way * .7f + Vector3.up, 15f); Thud("warp_ram", .8f); }
            bool past = Vector3.Dot(Chest - PlayerChest, way) > 5f || age > 1.15f; if (!wall && !past) return;
            chain = chain > 0 ? chain - 1 : SecondHalf && !struck && Random.value < .5f + .4f * Hard ? 1 : 0; slide = Flat(way) * (wall ? 0f : 16f); Go(Do.Land);
        }
        static float Close(Vector3 a, Vector3 b, Vector3 p) { Vector3 ab = b - a; float l = ab.sqrMagnitude; return Vector3.Distance(p, a + ab * (l > 1e-6f ? Mathf.Clamp01(Vector3.Dot(p - a, ab) / l) : 0f)); }

        /// <summary>Somebody's blade is in the way: yours, or in a room the one of whoever it lunges at.</summary>
        bool Parry(out Vector3 at) { return PreyIsYou ? Loop.Gameplay.TryInterceptMeleeBullet(BladeTip, PlayerChest, out at) : Runtime.FriendParries(Index, PreyActor, BladeTip, PlayerChest, out at); }
        void Parried(Vector3 at, bool shot)
        {
            Tricks++; Fx.Star(at, 3.4f, Color.white, .3f); Fx.Star(at, 5f, new Color(1f, .8f, .25f), .4f); for (int i = 0; i < 5; i++) Fx.Zap(at, at + Random.onUnitSphere * 2.6f, new Color(1f, .85f, .4f), .3f, .04f);
            if (!shot && PreyIsYou) SpeedHeat.Haptic(1f, .14f); SpeedModifierBus.RaiseSfx("warp_deflect", at, 1f); SpeedModifierBus.RaiseSfx("riff_chord", at, .8f); Vector3 back = Vector3.up * 1.2f - Flat(way); if (shot) TossHitter(back, 7f); else TossPrey(back, 7f); Knock(4f);
        }
        /// <summary>Shot out of the lunge, hit by somebody faster, or flown through.</summary>
        protected override bool Cracks(float amount)
        {
            if (now == Do.Stagger) return false;
            if (now == Do.Lunge && Vector3.Distance(Chest, HitterChest) < ParryWithin + 4f) { Parried(Chest, true); return true; }
            if (HitterWarps || HitterVelocity.magnitude >= FastEnough) { Fx.Star(Chest, 3.4f, new Color(1f, .8f, .25f), .35f); SpeedModifierBus.RaiseSfx("momentum_hit", Chest, 1f); Knock(3.6f); return true; }
            return false;
        }
        void Knock(float seconds) { road.Hide(); chain = 0; Go(Do.Stagger); slide = Flat(-way) * 9f + Vector3.up * 6f; OpenUp(Guest ? seconds - .6f : seconds); }

        protected override void Opened_(float dt)
        {
            age += dt; bool flying = age < .15f; if (flying || slide.sqrMagnitude > .1f) { slide.y -= 22f * dt; Vector3 next = Feet + slide * dt; if (Clear(Chest, next + Vector3.up * 1.2f, .25f)) Feet = next; else slide = new Vector3(0f, slide.y, 0f); RaycastHit floor; if (slide.y <= 0f && Physics.Raycast(Feet + Vector3.up * 1.2f, Vector3.down, out floor, 1.3f - slide.y * dt, World, QueryTriggerInteraction.Ignore)) { Feet = floor.point; slide = Vector3.zero; } if (Lost(Feet)) { slide = Vector3.zero; Feet = from; } }
            bool up = slide.sqrMagnitude > .1f; Grounded = !up; Diving = false; Velocity = up ? slide : Vector3.zero; float rise = Mathf.Clamp01((.5f - OpenFor) / .5f);
            // Leaning on a blade stuck in the floor.
            Crouch = Mathf.Lerp(.74f, .3f, rise) + Mathf.Sin(Clock * 5f) * .03f; LeftHand = new Vector3(.05f, .78f, .40f); RightHand = new Vector3(.12f, .84f, .42f); Aim = World_(new Vector3(.05f, -1f, .12f));
            for (int i = 0; i < 3; i++) { float a = Clock * 4.6f + i * 2.094f; Fx.Glow(Head + new Vector3(Mathf.Cos(a) * .32f, .26f, Mathf.Sin(a) * .32f), .2f, new Color(1f, .85f, .25f, .95f)); }
        }
        protected override void Closed(bool used) { say = Left == 1 ? "ONE MORE" : ""; Fx.Ring(Feet + Vector3.up * .2f, Vector3.up, 4f, Ink, .35f); hops = 2; wait = .1f; Go(Do.Stalk); }
        Vector3 Drop(Vector3 at, float dt) { RaycastHit floor; if (Physics.Raycast(at + Vector3.up * 1.1f, Vector3.down, out floor, 40f, World, QueryTriggerInteraction.Ignore)) at.y = Mathf.MoveTowards(at.y, floor.point.y, (at.y - floor.point.y > 1f ? 16f : 40f) * dt); else at.y -= 14f * dt; return at; }
    }
}
#endif
