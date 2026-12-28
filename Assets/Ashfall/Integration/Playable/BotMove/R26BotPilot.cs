using System;

namespace Ashfall.Integration.Playable.BotMove
{
    // How one bot moves: its habits and limits. The defaults are the author's own, measured from his movement
    // recording of 2026-11-24 (campaign/botmove/analysis): he never uses the jetpack or the jump, grabs what is
    // in front of his face rather than the floor, flings mostly upward, re-grabs to climb and steers with short glides.
    public sealed class R26BotSkill
    {
        public bool UseJetpack = true;           // SPEED: bots actively fly & jet upward by default (personalities can specialize)
        public bool JetpackWhenStranded = true;  // and ground-focused bots still jet when stranded or chasing elevated orders
        public bool FloorFling = false;          // the author: never; a standing player ducks and does
        public float TakeoffDistance = 14;       // a leg longer than this is worth a fling when a handhold is near
        public float FlingRest = .5f;            // median time on the ground between airborne spells
        public float ReGrabGap = .18f;           // median time from letting go to the next hold when climbing
        public float GlideOpen = .3f;            // earliest the arms open after a fling (his median is 0.65 s, often still rising)
        public float RightHandShare = .1f;       // 9 of his 86 grabs were right-handed
        public float AimError = 3 * R26BotMath.Deg;
        public float StrokeAcceleration = 75, StrokeSpeed = 8.5f;   // synthetic floor strokes only
        public float FlingElevation = 38 * R26BotMath.Deg;          // synthetic floor strokes only
        public float JetBoostFrom = .55f, JetBoostTo = .08f;        // jetpack flyers only
        public int Sprint = 1;                   // SPEED bots hustle across open ground
        // F2 (SPEED): how far this bot goes out of its way for floor boost pads, sky rings and sky roads (0..1), the
        // speed it dives for when it has height to spare, and its glide's top speed (the player's is 72 m/s).
        public float PadAppetite = .5f, RingAppetite = .5f, RoadAppetite = .5f, CruiseSpeed = 40f, GlideMaxSpeed = 66f;
        // SpeedBotPersonality traits (0..1) to habits: aggressive bots take the ground pads and roads, aerial and brave
        // ones chase rings and dive for speed, cover-minded ones keep to their line. Unity-free so the simulator uses it.
        public void SpeedHabits(float aerial, float aggression, float courage, float cover)
        {
            PadAppetite = R26BotMath.Clamp01(.15f + .6f * aggression + .25f * (1 - aerial) - .3f * cover);
            RingAppetite = R26BotMath.Clamp01(.1f + .9f * aerial * (.5f + .5f * courage));
            RoadAppetite = R26BotMath.Clamp01(.2f + .5f * aggression + .3f * aerial - .2f * cover);
            CruiseSpeed = R26BotMath.Lerp(26f, 58f, R26BotMath.Clamp01(aerial * .6f + courage * .4f));
            GlideMaxSpeed = R26BotMath.Lerp(54f, 72f, R26BotMath.Clamp01(courage));
        }
    }
    public enum R26BotAct { Run, Fling, Fly, Recover }

    // The skill layer: turns "get to that point" into a player's inputs, frame by frame. It runs, finds
    // handholds, flings off them with strokes recorded from real play, climbs by grabbing again, steers with
    // glides, rides jump pads and gets itself unstuck. It never moves the body directly: everything goes
    // through R26BotControls and the body's own rules.
    public sealed class R26BotPilot
    {
        const float Sink = 1f / 7;   // a glide loses a metre every seven
        public readonly R26BotBody Body; public readonly R26BotSkill Skill;
        readonly IR26BotWorld world; readonly R26BotNav nav; readonly R26BotRandom random; readonly R26BotNav.Ticket ticket = new R26BotNav.Ticket();
        public R26BotControls Controls;
        public R26Vec Goal; public float ArriveRadius = 6, ArrivalHeight = 5;
        public R26BotAct Act { get; private set; }
        float actTime, time;
        // Metrics.
        public int StuckEvents, Falls, FlingAttempts, FlingMisses, FlingsLanded, Takeoffs, PadRides, ReGrabs, WallCatches;
        public float GroundSeconds, AirSeconds, GlideSeconds, JetSeconds, ClimbSeconds, FlingSpeedSum;
        public R26Vec LastSafe;
        // Set when the bot is trapped; whoever owns the bot calls Place() with a fresh position and counts it.
        public bool UseMatchFallFailsafe;
        public bool WantsRespawn; public int Respawns;
        int stuckCount; float stuckSince; R26Vec stuckWhere;

        public R26BotPilot(R26BotBody body, IR26BotWorld world, R26BotNav nav, R26BotSkill skill, int seed)
        {
            if (body == null || world == null || nav == null) throw new ArgumentNullException("pilot");
            Body = body; this.world = world; this.nav = nav; Skill = skill ?? new R26BotSkill(); random = new R26BotRandom(seed);
            Controls.HandLeft = R26BotBody.RestLeft; Controls.HandRight = R26BotBody.RestRight; LastSafe = body.Feet; Goal = body.Feet;
            for (int i = 0; i < trail.Length; i++) trail[i] = body.Feet;
        }
        // The jetpack is in use when this bot flies by it as a habit, for an elevated order/revive, or when stranded.
        bool Jetpack { get { return (Skill.UseJetpack || ForceJetpack || OrderedGoal || routeJet) && Body.Tuning.Jetpack; } }
        bool routeJet, askedJet;
        public bool ForceJetpack, HoldStill;
        public int JetRoutes;
        public bool Arrived { get { R26Vec d = Goal - Body.Feet; return d.FlatLength < ArriveRadius && Math.Abs(d.Y) < ArrivalHeight && Body.Grounded; } }
        public void Place(R26Vec feet, float yaw)
        { if (WantsRespawn) { WantsRespawn = false; Respawns++; } Body.Teleport(feet, yaw); LastSafe = feet; following = false; haveDetour = false; stuckCount = 0; Act = R26BotAct.Fly; actTime = 0; for (int i = 0; i < trail.Length; i++) trail[i] = feet; flingPhase = 0; burning = boosting = riding = false; routeCount = routeAt = 0; routeAge = 99; haveHold = false; }
        R26Vec Chest { get { return Body.Feet + new R26Vec(0, 1, 0); } }
        // The point this leg is heading for, at chest height: the next corner of the route, or the goal itself.
        // A corner that only says "rise a little, right here" (a railing, a kerb, a barrier to hop) is not aimed
        // at: the bot heads for the corner beyond it and gets over whatever is in the way when it meets it.
        public R26Vec Target
        {
            get
            {
                if (routeAt >= routeCount) return Goal + new R26Vec(0, 1, 0);
                // No route to the goal, and what there is of one ends here: make for the goal itself and feel the way.
                if (!routeFound && routeAt >= routeCount - 1 && (route[routeCount - 1] - Chest).SqrLength < 49) return Goal + new R26Vec(0, 1, 0);
                int k = routeAt; R26Vec chest = Chest;
                while (k < routeCount - 1 && routePad[k] < 0) { R26Vec d = route[k] - chest; if (d.Y > 1.2f && d.Y < 7.5f && d.FlatLength < 6 && CanSkipCorner(route[k+1])) k++; else break; }
                hopping = k != routeAt; return route[k];
            }
        }
        float shortcutCheckedAt=-100;R26Vec shortcutPoint;bool shortcutClear;
        bool CanSkipCorner(R26Vec next)
        {
            if(!OrderedGoal && nav.Cell>=4)return true;
            if((next-shortcutPoint).SqrLength>.01f || time-shortcutCheckedAt>=.15f){
                shortcutCheckedAt=time;shortcutPoint=next;R26BotHit hit;
                shortcutClear=!world.Ray(Chest,next,out hit)&&!world.Sphere(Chest,next,.27f,out hit);
            }
            return shortcutClear;
        }
        bool hopping;
        public bool HeadingForPad { get { return routeAt < routeCount && routePad[routeAt] >= 0; } }
        bool FinalLeg { get { return routeAt >= routeCount - 1; } }
        // One line of state for logs and the simulator.
        public string Describe()
        {
            return Act + "/" + Body.Mode + " target=" + Target + " corners=" + RouteCorners + (routeFound ? "" : " (no full route)") + " age=" + routeAge.ToString("F1") + (ticket.Pending ? " planning" : "")
                + " hold=" + (haveHold ? holdDistance.ToString("F1") : "-") + (haveDetour ? " detour=" + detour : "") + " wall=" + (wallAhead ? wallDistance.ToString("F1") : "-") + " fling=" + flingPhase + " blocked=" + Body.Blocked + " v=" + Body.Velocity;
        }

        public void Tick(float dt)
        {
            if (dt <= 0) return; time += dt; actTime += dt; Body.GlideMaxSpeed = Skill.GlideMaxSpeed; Body.JetCruise = Skill.CruiseSpeed;
            if (!UseMatchFallFailsafe && (!Body.Feet.IsFinite || Body.Feet.Y < world.FloorLimit)) { Falls++; Place(LastSafe + new R26Vec(0, .3f, 0), Body.Yaw); }
            Controls.Jump = false; Controls.Jet = false; Controls.Pitch = 0; Controls.GripLeft = Controls.GripRight = false; Controls.Dive = 0; Controls.Crouch = 0; Controls.MoveX = Controls.MoveZ = 0; Controls.Sprint = 0;
            if (HoldStill)
            {
                // Locked in place (e.g. downed teammate standing still right beside the player for an easy revive).
                Controls.Yaw = FaceTarget ? TargetYaw : Body.Yaw;
                Pose(dt, 0);
                if (HoldRight) Controls.HandRight = RightHand;
                Body.Step(dt, ref Controls);
                After(dt);
                return;
            }
            FollowRoute(dt);
            switch (Act)
            {
                case R26BotAct.Fling: Fling(dt); break;
                case R26BotAct.Fly: Fly(dt); break;
                case R26BotAct.Recover: Recover(dt); break;
                default: Run(dt); break;
            }
            // What the weapon hand is doing (aiming, swinging) belongs to whoever arms the bot; the pilot keeps
            // that hand only while it is the one on a handhold.
            if (HoldRight && !(Act == R26BotAct.Fling && flingHand == 1)) Controls.HandRight = RightHand;
            if (FaceTarget && Act == R26BotAct.Run) Controls.Yaw = TargetYaw;
            Body.Step(dt, ref Controls);
            After(dt);
        }
        public bool FaceTarget; public float TargetYaw;
        public bool HoldRight; public R26Vec RightHand;
        void Begin(R26BotAct act) { Act = act; actTime = 0; }
        void After(float dt)
        {
            switch (Body.Mode)
            {
                case R26BotMode.Ground: GroundSeconds += dt; break;
                case R26BotMode.Glide: GlideSeconds += dt; break;
                case R26BotMode.Jet: JetSeconds += dt; break;
                case R26BotMode.Climb: case R26BotMode.Mantle: ClimbSeconds += dt; break;
                default: AirSeconds += dt; break;
            }
            if (Body.Mode == R26BotMode.Climb) strokeEma = strokeEma * .65f + Body.Velocity * .35f;
            if (Body.OnRoad && Body.JustLanded) RoadLandings++;
            if (Body.Grounded && Body.GroundTime > .4f && !Body.OnRoad) LastSafe = Body.Feet;   // a road burns away: never a safe spot
            if (Body.JustPadded) { PadRides++; if (HeadingForPad) routeAt++; flingPhase = 0; BeginFlight(true); }
            else if (Body.JustLaunched) { FlingsLanded++; FlingSpeedSum += Body.LastLaunch.Length; flingPhase = 0; BeginFlight(true); haveWall = true; reGrabAt = actTime + Skill.ReGrabGap * (.7f + random.Value * .9f); }
            else if (Act == R26BotAct.Run && !Body.Grounded && Body.AirTime > .1f) BeginFlight(false);
            else if (Act == R26BotAct.Fly && Body.Grounded && Body.GroundTime > .04f) { Begin(R26BotAct.Run); nextFling = time + Skill.FlingRest * (.6f + random.Value * .8f); }
            TrackStuck(dt);
        }

        // ---- the route: corners from the map's route finder, replanned as the goal or the bot moves ----
        readonly R26Vec[] route = new R26Vec[R26BotNav.Search.MaxPoints]; readonly int[] routePad = new int[R26BotNav.Search.MaxPoints];
        int routeCount, routeAt; float routeAge = 99; R26Vec routeGoal; bool routeFound, routeUnreachable;
        public bool OrderedGoal, DirectDrop;
        public bool RouteFound { get { return routeFound; } }
        // The route finder has had no way to the goal for a few seconds: whoever set the goal should pick another.
        public bool NoRoute { get { return noRouteTime > 3; } }
        float noRouteTime, nearest = float.MaxValue, progressBest = float.MaxValue, progressTime; int nearestFor = -1;
        public int RouteCorners { get { return routeCount - routeAt; } }
        void FollowRoute(float dt)
        {
            routeAge += dt; if (routeUnreachable) noRouteTime += dt; else noRouteTime = 0;
            // Getting no nearer for a long while, on a route that never reached the goal, also counts as no way by hand.
            float toGoal = (Goal - Body.Feet).Length; if (toGoal < progressBest - 6) { progressBest = toGoal; progressTime = 0; } else progressTime += dt;
            if (progressTime > 12 && routeCount > 0 && (!routeFound || OrderedGoal) && !Arrived) { progressTime = 0; progressBest = toGoal; if (!askedJet && !Skill.UseJetpack && Skill.JetpackWhenStranded && Body.Tuning.Jetpack) { askedJet = true; routeAge = 99; } else routeUnreachable = true; }
            if ((routeGoal - (Goal + new R26Vec(0, 1, 0))).SqrLength > 36) { noRouteTime = 0; routeUnreachable = false; routeJet = askedJet = false; progressBest = float.MaxValue; progressTime = 0; }
            R26Vec requested=Goal+R26Vec.Up;
            if(OrderedGoal && (ticket.To-requested).SqrLength>1 && !riding && Act!=R26BotAct.Fling){
                // Steer toward the order immediately while its collision-checked route is computed.
                routeAt=routeCount=0;routeGoal=requested;routeAge=0;routeFound=false;routeUnreachable=false;
                nav.Ask(ticket,Chest,requested,Jetpack,true);
            }
            if (ticket.Ready)
            {
                ticket.Ready = false; routeCount = ticket.Count; routeAt = 0; routeFound = ticket.Found; routeUnreachable = ticket.Unreachable; routeGoal = ticket.To;
                if (askedJet && !routeJet && ticket.Found) { routeJet = true; JetRoutes++; }
                // No way by hand: ask again as a jetpack flyer.
                if (routeUnreachable && !askedJet && !Skill.UseJetpack && Skill.JetpackWhenStranded && Body.Tuning.Jetpack) { askedJet = true; routeUnreachable = false; nav.Ask(ticket, Chest, Goal + new R26Vec(0, 1, 0), true); }
                for (int i = 0; i < routeCount; i++) { route[i] = ticket.Points[i]; routePad[i] = ticket.PadAt[i]; }
                routeAge = 0;
            }
            bool stale = routeAge > 3.5f || (routeGoal - (Goal + new R26Vec(0, 1, 0))).SqrLength > 36 || routeAt >= routeCount && !Arrived && routeAge > .6f;
            if (stale && !ticket.Pending && !riding && Act != R26BotAct.Fling) { nav.Ask(ticket, Chest, Goal + new R26Vec(0, 1, 0), Jetpack || askedJet && Body.Tuning.Jetpack,OrderedGoal); routeAge = Math.Min(routeAge, 2.5f); }
            // Pass a corner once it is reached (a pad corner is passed by riding the pad).
            while (routeAt < routeCount - 1 && routePad[routeAt] < 0)
            {
                R26Vec d = route[routeAt] - Chest; bool rideTop = routeAt > 0 && routePad[routeAt - 1] >= 0;
                R26Vec next = route[routeAt + 1] - Chest; bool beyond = (route[routeAt + 1] - route[routeAt]).FlatLength > next.FlatLength + 1 && Math.Abs(next.Y) < Math.Abs(d.Y) + 3;
                // Flew past it: the distance to the corner was down to a few metres and is growing again.
                float flat = d.FlatLength; if (nearestFor != routeAt) { nearestFor = routeAt; nearest = flat; } else if (flat < nearest) nearest = flat;
                bool passed = !Body.Grounded && nearest < 10 && flat > nearest + 3 && Math.Abs(d.Y) < 8;
                if ((rideTop ? (!riding || d.Y < 8) : (nav.Cell<4 ? flat < 1.2f && Math.Abs(d.Y) < 1.3f : flat < 4.5f && Math.Abs(d.Y) < 4.5f || beyond) || passed) && CanSkipCorner(route[routeAt+1])) routeAt++; else break;
            }
        }

        // ---- handholds: something to grab at face height, where the author's hand goes ----
        bool haveHold; R26Vec holdPoint, holdNormal, detourNormal; float holdDistance, holdTimer, wideTimer, noDetourUntil; bool haveDetour, detourClimb; R26Vec detour; float detourUntil;
        static readonly float[] holdAngles = { 0, .6f, -.6f, 1.2f, -1.2f };
        R26Vec badHold; float badUntil;
        // Looks along `dir` and to both sides for the nearest surface the hand could take hold of.
        bool FindHandhold(R26Vec dir, float range, int rays, out R26Vec point, out R26Vec normal, out float distance, float belowEyes=.14f)
        {
            R26Vec eye = Body.Head - new R26Vec(0, belowEyes, 0); float yaw = dir.Yaw; bool found = false; point = normal = R26Vec.Zero; distance = range;
            for (int i = 0; i < rays; i++)
            {
                R26BotHit hit; R26Vec ray = R26Vec.FromYaw(yaw + (rays > 5 ? i * 2 * R26BotMath.Pi / rays : holdAngles[i]));
                if (!world.Ray(eye, eye + ray * range, out hit) || hit.Normal.Y > .6f || hit.Distance >= distance) continue;
                if (time < badUntil && (hit.Point - badHold).SqrLength < 2.25f) continue;
                found = true; point = hit.Point; normal = hit.Normal; distance = hit.Distance;
            }
            return found;
        }

        // The most useful direction that is actually open: probes all round and prefers the open ones nearest `prefer`.
        bool FreeDirection(R26Vec prefer, float reach, out R26Vec best)
        {
            best = prefer; float bestScore = float.MinValue; bool any = false; R26Vec chest = Chest + new R26Vec(0, .2f, 0); float start = prefer.Yaw;
            for (int i = 0; i < 12; i++)
            {
                R26Vec d = R26Vec.FromYaw(start + i * R26BotMath.Pi / 6); R26BotHit hit; float free = world.Sphere(chest, chest + d * reach, .3f, out hit) ? hit.Distance : reach;
                if (free < 1.3f) continue;
                float score = free + R26Vec.Dot(d, prefer) * 2.2f + random.Value * .4f; if (score > bestScore) { bestScore = score; best = d; any = true; }
            }
            return any;
        }

        // ---- running ----
        float feelTimer, wallDistance, lowDistance, nextFling, sideUntil, underTime, dropTimer, blockedTime, followUntil, followCheck, repickAt; R26Vec followDir; bool following; int side; R26Vec wallNormal, dropDir; bool wallAhead, lowAhead, haveDrop; float runPhase, nextFloorFling;
        void Run(float dt)
        {
            R26Vec target = Target, to = target - Chest; float distance = to.FlatLength; R26Vec dir = distance > .2f ? to.Flat / distance : R26Vec.FromYaw(Body.Yaw);
            bool pad = HeadingForPad;
            if (!pad && Arrived) { Pose(dt, 0); Controls.Yaw = Body.Yaw; return; }
            feelTimer -= dt; if (feelTimer <= 0) { feelTimer = .1f; Feel(dir); }
            holdTimer -= dt;
            if (holdTimer <= 0)
            {
                holdTimer = .12f; R26Vec look = dir; if (haveDetour) { R26Vec d = (detour - Chest).Flat; if (d.Length > .3f) look = d.Normalized; else look = -detourNormal; }
                haveHold = FindHandhold(look, 3f, 5, out holdPoint, out holdNormal, out holdDistance);
            }
            R26Vec move = dir; bool jetpack = Jetpack; float climb = pad ? 0 : to.Y, fuel = jetpack ? Body.JetFuel : 0;
            // "Up" means the target/corner is noticeably above us — jetpack bots immediately launch upward!
            float goalClimb = (Goal + R26Vec.Up - Chest).Y;
            if (jetpack && (OrderedGoal || ForceJetpack) && goalClimb > climb) climb = goalClimb;
            bool far = distance > Skill.TakeoffDistance, up = climb > 1.35f && (distance < 24 || jetpack), ready = Body.GroundTime > .15f && time >= nextFling && Body.Tuning.FlingPower > .3f;
            // Nothing to grab here, and height to gain or a long way to go: look round for something to fling
            // from (all round when climbing, ahead and to the sides when travelling) and go to it.
            if ((up || far && ready) && !haveHold && !jetpack && !pad && !haveDetour)
            {
                wideTimer -= dt;
                if (wideTimer <= 0)
                {
                    wideTimer = up ? .7f : .45f; R26Vec p, n; float d;
                    if (time >= noDetourUntil && (up ? FindHandhold(dir, 14, 10, out p, out n, out d) : FindHandhold(dir, 11, 5, out p, out n, out d)))
                    { haveDetour = true; detour = p + n.Flat.Normalized * .5f; detourNormal = n.Flat.Normalized; detourUntil = time + (up ? 3.5f : 2.2f); detourClimb = up; }
                }
            }
            if (haveDetour && (time > detourUntil || detourClimb && !up)) { haveDetour = false; noDetourUntil = time + 3; badHold = detour; badUntil = time + 6; }
            // Under a corner we cannot get up to, with nothing to climb in sight: tell the map and take another route.
            if (up && !pad && !jetpack && distance < 5 && !(haveHold && holdDistance < 2.4f)) { underTime += dt; if (underTime > (haveDetour ? 2.6f : .9f)) { underTime = 0; haveDetour = false; nav.MarkUnclimbable(Chest); routeAge = 99; } } else underTime = 0;
            if (haveDetour) { R26Vec d = (detour - Chest).Flat; if (d.Length > .5f) move = d.Normalized; }
            // The target is straight below: find the edge and step off it.
            if (climb < -2.5f && distance < 2.5f && !pad)
            {
                dropTimer -= dt;
                if (dropTimer <= 0)
                {
                    dropTimer = .5f; float best = 99; R26BotHit floor;
                    for (int i = 0; i < 8; i++) for (float reach = 1.2f; reach < best && reach <= 6; reach += 1.2f)
                    { R26Vec d = R26Vec.FromYaw(i * R26BotMath.Pi / 4), over = Chest + d * reach; if (!world.Ray(over, over - new R26Vec(0, 3.2f, 0), out floor)) { best = reach; dropDir = d; } }
                    haveDrop = best < 99;
                }
                if (haveDrop) move = dropDir;
            }
            else haveDrop = false;
            // F2: run along a sky road that goes our way (track surge), or over a floor boost pad whose lane does.
            R26Vec boostMove = dir; bool roadRun = !pad && !haveDrop && RoadRun(dir, out boostMove);   // a found drop toward a target below wins
            if (roadRun) move = boostMove;
            else if (!haveDetour && !haveDrop && !pad && SeekPad(dir, distance, out boostMove)) move = boostMove;
            else if (!haveDetour && !haveDrop && !pad && climb > 5 && (!jetpack || fuel < .3f) && SeekLauncher(dir, distance, out boostMove)) move = boostMove;
            else launcherTarget = -1;
            if (time < sideUntil && !haveDetour) move = (R26Vec.Cross(R26Vec.Up, wallNormal) * side + dir * .25f).Normalized;
            // A handhold within a step or two, and a reason to leave the ground: take it.
            if (ready && haveHold && holdDistance < 2.4f && (far || up || haveDetour || hopping && wallAhead) && !pad) { haveDetour = false; BeginHoldFling(holdPoint, holdNormal, dir, climb, distance); return; }
            if (wallAhead && wallDistance < 1.35f && time >= sideUntil && !haveDetour)
            {
                if (jetpack && (up || climb > .8f) && fuel > .18f) { Controls.Jump = true; Takeoffs++; burning = true; }
                else if (!ready || !haveHold) { side = R26Vec.Dot(R26Vec.Cross(R26Vec.Up, wallNormal), dir) >= 0 ? 1 : -1; if (random.Value < .2f) side = -side; sideUntil = time + 1.0f; }
            }
            else if (lowAhead && lowDistance < 1.5f) Controls.Jump = true;
            else if (jetpack && up && fuel > .18f && Body.GroundTime > .06f)
            {
                // Target or ping is higher up: immediately jump and fire jetpack to fly upward!
                Controls.Jump = true; Takeoffs++; burning = true;
            }
            else if (ready && !wallAhead && (far || up) && !(roadRun && !up))
            {
                if (!haveHold && !haveDetour && BuildTakeoffWall!=null && time>=nextBuildProbe)
                {
                    nextBuildProbe=time+1.5f;
                    R26Vec near,normal;float range;
                    bool found=FindHandhold(dir,9,12,out near,out normal,out range) ||
                        FindHandhold(dir,9,12,out near,out normal,out range,.7f);
                    if(found && range<2.4f){
                        BeginHoldFling(near,normal,dir,climb,distance);
                        return;
                    }
                    if(!found){
                        var wall=BuildTakeoffWall(dir);
                        if(wall.HasValue){
                            BeginHoldFling(wall.Value.Point,wall.Value.Normal,dir,climb,distance);
                            return;
                        }
                    }
                }
                if (Skill.FloorFling && time >= nextFloorFling && climb < 12) { BeginFloorFling(dir, Math.Max(0, climb)); if (Act == R26BotAct.Fling) return; }
                if (jetpack && fuel > Math.Min(.65f, Math.Max(.2f, climb / 32f + .12f))) { Controls.Jump = true; Takeoffs++; if (up) burning = true; }
            }
            // Stopped: go along whatever stopped us, by the nearest open way, and keep to it until the way to the
            // target opens up (a corridor or a long wall is left by following it, not by pushing at it). If that
            // goes on, the route was wrong here, so tell the map and take another.
            if (Body.Blocked && Body.GroundTime > .3f)
            {
                blockedTime += dt;
                if (blockedTime > .2f && time >= repickAt) { R26Vec open; if (FreeDirection(following ? followDir : dir, 5, out open)) { followDir = open; following = true; followUntil = time + 6; repickAt = time + .5f; followCheck = .4f; } }
                if (blockedTime > 1.2f) { blockedTime = 0; nav.MarkBlocked(Chest, target); routeAge = 99; }
            }
            else blockedTime = Math.Max(0, blockedTime - dt * .5f);
            if (following)
            {
                followCheck -= dt;
                if (followCheck <= 0) { followCheck = .25f; R26BotHit hit; R26Vec chest = Chest + new R26Vec(0, .2f, 0); if (!world.Sphere(chest, chest + dir * Math.Min(Math.Max(distance, 1), 7), .3f, out hit)) following = false; }
                if (time > followUntil) following = false;
                if (following) move = followDir;
            }
            bool wait = jetpack && climb > 6 && distance < 5 && !pad;
            if (!wait) { float ease = nav.Cell<4 && !following && !haveDrop && !haveDetour ? Math.Max(.12f, Math.Min(1f, distance / 1.8f)) : 1f; Controls.MoveX = move.X * ease; Controls.MoveZ = move.Z * ease; }
            Controls.Yaw = move.Yaw; Controls.Sprint = roadRun || padTarget >= 0 || launcherTarget >= 0 ? 2 : distance > 12 ? Skill.Sprint : 0;
            Pose(dt, Body.Velocity.FlatLength);
        }
        // ---- F2: SPEED boosts on the way ----
        int padTarget = -1, badPad = -1; float padUntil, padScan, badPadUntil;
        public int PadSeeks, PadSeekHits, RingSeeks, RingSeekHits, RoadSeeks, RoadLandings;
        // A floor boost pad near the way, whose lane points where we are going, reached from behind: worth a small detour.
        bool SeekPad(R26Vec dir, float distance, out R26Vec move)
        {
            move = dir; R26BotBoostMap map = Body.Boosts;
            if (map == null || map.Pads.Length == 0 || Skill.PadAppetite <= .02f) { padTarget = -1; return false; }
            if (padTarget >= map.Pads.Length) padTarget = -1;
            if (padTarget >= 0 && Body.JustBoosted && Body.BoostKind == 1) { PadSeekHits++; padTarget = -1; padScan = time + 1.5f; }
            else if (padTarget >= 0 && time > padUntil) { badPad = padTarget; badPadUntil = time + 8; padTarget = -1; padScan = time + 1; }
            R26Vec feet = Body.Feet;
            if (padTarget < 0 && time >= padScan)
            {
                padScan = time + .4f; float best = float.MaxValue; int pick = -1; R26Vec target = Target;
                for (int i = 0; i < map.Pads.Length; i++)
                {
                    if (i == badPad && time < badPadUntil) continue;
                    R26BotBoostPad p = map.Pads[i]; R26Vec to = p.Centre - feet; float flat = to.FlatLength;
                    if (flat > 32 || flat < 2 || Math.Abs(to.Y) > 1.6f) continue;
                    R26Vec lane = p.Forward.Flat.Normalized;
                    if (R26Vec.Dot(lane, dir) < .55f || R26Vec.Dot(to.Flat, lane) < 1) continue;   // it throws along its lane: come from behind
                    float detour = flat + (target - p.Centre).FlatLength - distance;
                    if (detour > 3 + Skill.PadAppetite * 22) continue;
                    float score = detour + flat * .2f; if (score < best) { best = score; pick = i; }
                }
                if (pick >= 0)
                {
                    R26BotHit hit; R26Vec over = map.Pads[pick].Centre + new R26Vec(0, 1, 0);
                    if (!world.Sphere(Chest, over, .3f, out hit)) { padTarget = pick; padUntil = time + 1.5f + (over - Chest).FlatLength / 6; PadSeeks++; }
                }
            }
            if (padTarget < 0) return false;
            R26BotBoostPad aim = map.Pads[padTarget]; R26Vec through = aim.Centre + aim.Forward.Flat.Normalized * 1.5f - feet;
            if (through.FlatLength < .3f) return false;
            move = through.Flat.Normalized; return true;
        }
        int launcherTarget = -1, badLauncher = -1; float launcherUntil, launcherScan, badLauncherUntil;
        public int LauncherSeeks;
        // Height to gain and no jetpack to spend on it: a jump pad nearby whose throw tops out near the target's height.
        bool SeekLauncher(R26Vec dir, float distance, out R26Vec move)
        {
            move = dir; R26BotPad[] pads = world.Pads; if (pads == null || pads.Length == 0) { launcherTarget = -1; return false; }
            if (launcherTarget >= pads.Length) launcherTarget = -1;
            if (launcherTarget >= 0 && (Body.JustPadded || time > launcherUntil)) { if (!Body.JustPadded) { badLauncher = launcherTarget; badLauncherUntil = time + 8; } launcherTarget = -1; launcherScan = time + 1; }
            if (launcherTarget < 0 && time >= launcherScan)
            {
                launcherScan = time + .5f; float best = float.MaxValue; int pick = -1; R26Vec target = Target, feet = Body.Feet;
                for (int i = 0; i < pads.Length; i++)
                {
                    if (i == badLauncher && time < badLauncherUntil) continue;
                    R26Vec to = pads[i].Centre - feet; float flat = to.FlatLength; if (flat > 30 || Math.Abs(to.Y) > 1.6f) continue;
                    R26Vec apex = pads[i].Apex; if (apex.Y < target.Y - 4) continue;   // its throw must reach the height
                    float detour = flat + (target - apex).FlatLength - distance; if (detour > 10 + Skill.PadAppetite * 25) continue;
                    float score = detour + flat * .3f; if (score < best) { best = score; pick = i; }
                }
                if (pick >= 0) { R26BotHit hit; if (!world.Sphere(Chest, pads[pick].Centre + new R26Vec(0, 1, 0), .3f, out hit)) { launcherTarget = pick; launcherUntil = time + 2 + (pads[pick].Centre - feet).FlatLength / 6; LauncherSeeks++; } }
            }
            if (launcherTarget < 0) return false;
            R26Vec go = (pads[launcherTarget].Centre - Body.Feet).Flat; if (go.Length < .2f) return false;
            move = go.Normalized; return true;
        }
        // On a sky road that goes our way: run along it, kept to the middle (the player's track assist).
        bool RoadRun(R26Vec dir, out R26Vec move)
        {
            move = dir; if (!Body.OnRoad) return false;
            R26BotDeck d = Body.Road; R26Vec along = d.Forward.Flat.Normalized; if (along.SqrLength < .5f) return false;
            float align = R26Vec.Dot(along, dir); if (Math.Abs(align) < .3f) return false;   // it leads away: step off it
            if (align < 0) along = -along;
            move = (along - d.Right.Flat * R26BotMath.Clamp(d.Offset * .7f, -.8f, .8f)).Normalized; return true;
        }
        int ringTarget = -1, badRing = -1; float ringUntil, ringScan, badRingUntil, ringSide;
        // A sky ring ahead, within reach on the glide's energy, flown through along its axis.
        bool SeekRing(R26Vec p, R26Vec v, R26Vec dir, float distance)
        {
            R26BotBoostMap map = Body.Boosts;
            if (map == null || map.Rings.Length == 0 || Skill.RingAppetite <= .02f) { ringTarget = -1; return false; }
            if (ringTarget >= map.Rings.Length) ringTarget = -1;
            if (ringTarget >= 0)
            {
                R26BotRing r = map.Rings[ringTarget]; float side = R26Vec.Dot(p - r.Centre, r.Normal);
                if (Body.JustBoosted && Body.BoostKind == 2) { RingSeekHits++; ringTarget = -1; ringScan = time + 1; }
                else if (time > ringUntil || side * ringSide < 0) { badRing = ringTarget; badRingUntil = time + 6; ringTarget = -1; ringScan = time + .5f; }
            }
            if (ringTarget < 0 && time >= ringScan)
            {
                ringScan = time + .3f; float speed = v.Length, best = float.MaxValue; int pick = -1; R26Vec heading = v.FlatLength > 3 ? v.Flat.Normalized : dir, target = Target;
                for (int i = 0; i < map.Rings.Length; i++)
                {
                    if (i == badRing && time < badRingUntil) continue;
                    R26BotRing r = map.Rings[i]; R26Vec to = r.Centre - p; float flat = to.FlatLength;
                    if (flat > 90 || flat < 8) continue;
                    if (R26Vec.Dot(to.Flat, heading) < .75f * flat || Math.Abs(R26Vec.Dot(heading, r.Normal)) < .5f) continue;   // ahead, and through it rather than across
                    if (to.Y > R26BotGlider.ZoomHeight(speed, 18) - 2 || to.Y < -flat) continue;   // up there on this glide's energy
                    float detour = flat + (target - r.Centre).FlatLength - distance;
                    if (detour > 4 + Skill.RingAppetite * 45) continue;
                    float score = detour + flat * .1f; if (score < best) { best = score; pick = i; }
                }
                if (pick >= 0)
                {
                    R26BotHit hit; R26BotRing r = map.Rings[pick];
                    if (!world.Sphere(p, r.Centre, .4f, out hit)) { ringTarget = pick; ringSide = R26Vec.Dot(p - r.Centre, r.Normal) >= 0 ? 1 : -1; ringUntil = time + 1 + (r.Centre - p).Length / Math.Max(12, speed) * 1.6f; RingSeeks++; }
                }
            }
            return ringTarget >= 0;
        }
        bool roadTarget; R26BotDeck roadDeck; float roadUntil, roadScan;
        // A sky road below and ahead that goes our way: come down onto it and ride it.
        bool SeekRoad(R26Vec dir, float distance)
        {
            IR26BotRoads roads = Body.Roads;
            if (roads == null || Skill.RoadAppetite <= .02f || distance < 30) { roadTarget = false; return false; }
            if (roadTarget && time > roadUntil) { roadTarget = false; roadScan = time + 2; }
            if (time >= roadScan)
            {
                roadScan = time + .25f; R26BotDeck deck; R26Vec feet = Body.Feet;
                bool found = roads.Nearest(feet, dir, 8 + Skill.RoadAppetite * 30, .7f, out deck) && deck.Point.Y < feet.Y - .3f && deck.Point.Y > feet.Y - 25 && R26Vec.Dot((deck.Point - feet).Flat, dir) > -1.5f;
                if (found) { if (!roadTarget) { RoadSeeks++; roadUntil = time + 4; } roadTarget = true; roadDeck = deck; }
                else if (roadTarget && time > roadUntil - 3.5f) roadTarget = false;
            }
            return roadTarget;
        }
        // F2: the glide's pitch, energy first: dive for speed with height to spare, zoom up on the speed it has.
        float agl = 99, aglTimer, lookTimer; bool obstacle;
        float GlidePitch(R26Vec p, R26Vec aim, float speed, bool precise)
        {
            float flat = (aim - p).FlatLength, rise = aim.Y - p.Y, path = (float)Math.Atan2(rise, Math.Max(3f, flat)), pitch;
            if (rise > 0) pitch = R26BotGlider.ZoomHeight(speed, 16) > rise + 1.5f ? Math.Min(path + .05f, .7f) : R26BotGlider.TrimPitch;
            else
            {
                pitch = path;
                if (!precise && pitch > R26BotGlider.TrimPitch && rise < -1) pitch = R26BotGlider.TrimPitch;
            }
            // Slower than this bot likes, with height to spare over what the glide there needs: dive for speed (the
            // further below its liking, the steeper), then the zoom above trades it back for height.
            float surplus = -rise - flat * .08f + (speed * speed - Skill.CruiseSpeed * Skill.CruiseSpeed) / (2 * 9.8f);
            if (!precise && speed < Skill.CruiseSpeed - 2 && agl > 12 && surplus > 4) pitch = Math.Min(pitch, -.12f - .4f * R26BotMath.Clamp01((Skill.CruiseSpeed - speed) / 25f));
            if (speed > Skill.GlideMaxSpeed - 3 && pitch < path) pitch = path;
            return R26BotMath.Clamp(pitch, -1.05f, .75f);
        }
        // Two short rays along the run: one at the knee and one at the head.
        void Feel(R26Vec dir)
        {
            float look = Math.Max(2.5f, Body.Velocity.FlatLength * .45f); R26BotHit knee, head;
            R26Vec low = Body.Feet + new R26Vec(0, .62f, 0), high = Body.Feet + new R26Vec(0, 1.5f, 0);
            bool kneeHit = world.Ray(low, low + dir * look, out knee) && knee.Normal.Y < R26BotBody.FloorNormal, headHit = world.Ray(high, high + dir * look, out head) && head.Normal.Y < R26BotBody.FloorNormal;
            wallAhead = headHit; lowAhead = kneeHit && !headHit; lowDistance = kneeHit ? knee.Distance : 99;
            if (headHit) { wallDistance = head.Distance; wallNormal = head.Normal.Flat.Normalized; if (wallNormal.SqrLength < .5f) wallNormal = -dir; }
        }
        void Pose(float dt, float speed)
        {
            float stride = Math.Min(1, speed / 4f);
            runPhase += dt * Math.Min(13f, speed * 2.4f);
            float swing = (float)Math.Sin(runPhase) * stride;
            Controls.HandLeft = R26BotBody.RestLeft + new R26Vec(.035f * swing, .13f * stride + .12f * swing, .34f * swing); Controls.HandRight = R26BotBody.RestRight + new R26Vec(.035f * swing, .13f * stride - .12f * swing, -.34f * swing);
        }

        // ---- flinging: reach, grip, pull, let go ----
        // flingPhase: 0 none, 1 reaching, 2 pulling, 3 letting go. A stroke is either one of the recorded ones
        // (stroke >= 0, replayed sample by sample) or, for a floor fling, a made-up straight pull.
        int flingPhase, flingHand, stroke = -1; R26Vec flingDir, flingTarget, strokeLocal, strokeEma, grabLocal, flingNormal, flingPoint; float flingSpeed, flingCrouch, strokeSpeed, flingYaw, strokeTime; bool flingWall, flingAir; int flingFrames;
        bool Mirror { get { return flingHand == 1; } }
        void BeginHoldFling(R26Vec point, R26Vec normal, R26Vec dir, float climb, float distance)
        {
            holdingCover=false;
            // What launch do we want from it? Up when there is height to gain or the wall is in the way; otherwise
            // forward and up for distance, to be turned into a glide.
            R26Vec flatNormal = normal.Flat.Normalized; bool into = R26Vec.Dot(dir, flatNormal) < -.35f; float cap = Body.Tuning.MaxFlingSpeed, elevation, speed;
            if (climb > 1.8f) { elevation = 72 * R26BotMath.Deg; speed = R26BotMath.Clamp((float)Math.Sqrt(2 * 16.2f * (climb + 2.2f)) / .95f, 7, cap); }
            else if (into) { elevation = 70 * R26BotMath.Deg; speed = R26BotMath.Clamp(cap * .6f, 7, cap); }
            else { elevation = (distance > 45 ? 50 : 62) * R26BotMath.Deg; speed = distance > 45 ? cap : cap * .75f; }
            stroke = R26BotStrokes.Pick(elevation + random.Signed * 6 * R26BotMath.Deg, speed, random);
            if (stroke < 0) return;
            flingHand = random.Value < Skill.RightHandShare ? 1 : 0; bool mirror = Mirror;
            // Face so the stroke's launch points along the way we want to go, but never so far round that the
            // grabbing hand cannot reach the hold: it must stay in front of that shoulder.
            float yaw = dir.Yaw - R26BotStrokes.Azimuth(stroke, mirror) + random.Signed * Skill.AimError, toHold = (point - Body.Head).Flat.Yaw;
            float off = R26BotMath.AngleDelta(yaw, toHold), low = mirror ? -.35f : -1.25f, high = mirror ? 1.25f : .35f;   // hold bearing in the body frame (left hand: ahead to the left)
            if (off < low) yaw = toHold - low; else if (off > high) yaw = toHold - high;
            flingYaw = yaw; flingNormal = flatNormal.SqrLength > .5f ? flatNormal : -dir; flingPoint = point; flingWall = true; flingAir = !Body.Grounded; flingCrouch = 0;
            flingPhase = 1; flingFrames = 0; FlingAttempts++; Begin(R26BotAct.Fling);
        }
        public Func<R26Vec,R26BotHit?> BuildTakeoffWall;
        float nextBuildProbe,nextCoverProbe;
        bool holdingCover;
        public bool HoldingCover { get { return holdingCover && Act == R26BotAct.Fling; } }
        public bool TryGripLowCover(R26Vec enemy)
        {
            if (Act == R26BotAct.Fling || Body.Anchored || time < nextCoverProbe) return false;
            nextCoverProbe = time + .25f;
            R26Vec direction = (enemy - Body.Head).Flat.Normalized;
            if (direction.SqrLength < .5f) return false;
            R26Vec left = R26Vec.RotateYaw(new R26Vec(-.19f, 0, 0), direction.Yaw);
            R26Vec from = Body.Feet + left + R26Vec.Up * (Body.EyeHeight - .50f);
            R26BotHit cover;
            if (!world.Ray(from, from + direction * .90f, out cover) || Math.Abs(cover.Normal.Y) > .45f) return false;
            // The head has sight; the low wall ahead of the support shoulder can shelter the chest.
            return GripCoverAt(cover,direction);
        }
        public bool GripCoverAt(R26BotHit cover,R26Vec direction)
        {
            BeginHoldFling(cover.Point,cover.Normal,direction,0,8);
            if(Act!=R26BotAct.Fling)return false;
            flingHand=0;flingYaw=direction.Yaw;holdingCover=true;
            nextCoverProbe=time+3;
            return true;
        }
        void BeginFloorFling(R26Vec dir, float climb)
        {
            holdingCover=false;
            float speed = StrokeLaunch(.75f), needed = (float)Math.Sqrt(2 * 16.2f * Math.Max(0, climb + 1)) / Math.Max(1, speed), elevation = Skill.FlingElevation;
            if (needed > Math.Sin(elevation)) elevation = (float)Math.Asin(Math.Min(.98f, needed));
            elevation += random.Signed * Skill.AimError; float yaw = dir.Yaw + random.Signed * Skill.AimError;
            R26Vec flat = R26Vec.FromYaw(yaw); flingDir = (flat * (float)Math.Cos(elevation) + R26Vec.Up * (float)Math.Sin(elevation)).Normalized;
            // Room to be thrown that way? Under a low ceiling or into a wall, do not.
            R26BotHit blocked; if (world.Sphere(Chest + R26Vec.Up * .5f, Chest + R26Vec.Up * .5f + flingDir * 9, .35f, out blocked)) { nextFloorFling = time + 2; return; }
            flingHand = random.Value < .5f ? 0 : 1; flingWall = false; flingAir = false; flingCrouch = .93f; flingYaw = yaw; flingSpeed = Body.Tuning.MaxFlingSpeed; stroke = -1;
            flingTarget = new R26Vec(flingHand == 0 ? -.2f : .2f, .07f, .6f);   // body frame: on the floor, ahead
            flingPhase = 1; flingFrames = 0; FlingAttempts++; Begin(R26BotAct.Fling);
        }
        // Launch speed a made-up pull of this length gives, by running the controller's own release filter.
        public float StrokeLaunch(float length)
        {
            float dt = 1f / 72, speed = 0, ema = 0, travelled = 0;
            for (int i = 0; i < 60 && travelled < length; i++) { speed = Math.Min(Skill.StrokeSpeed, speed + Skill.StrokeAcceleration * dt); travelled += speed * dt; ema = ema * .65f + speed * .35f; }
            return Math.Min(7, ema) * Body.Tuning.FlingGain;
        }
        void Fling(float dt)
        {
            Controls.Yaw = flingYaw; Controls.Crouch = flingCrouch; R26Vec rest = flingHand == 0 ? R26BotBody.RestRight : R26BotBody.RestLeft;
            if (flingHand == 0) Controls.HandRight = rest; else Controls.HandLeft = rest;
            if (flingPhase == 1)
            {
                R26Vec target = flingTarget, facing = R26Vec.FromYaw(flingYaw); R26BotHit hit;
                if (flingWall)
                {
                    // Step (or drift) in until that shoulder is within reach of the hold, and put the hand on it.
                    R26Vec stand = flingPoint + flingNormal * .34f, gap = (stand - Body.Feet).Flat; float away = gap.Length;
                    if (away > .08f) { R26Vec step = gap / away * Math.Min(1, .25f + away); Controls.MoveX = step.X; Controls.MoveZ = step.Z; }
                    target = Body.ToLocal(flingPoint + flingNormal * .04f);
                }
                else
                {
                    // The floor where the hand will land: slopes put it above or below the feet.
                    R26Vec over = Body.Feet + R26Vec.RotateYaw(new R26Vec(flingTarget.X, 0, flingTarget.Z), Body.Yaw);
                    if (!world.Ray(over + new R26Vec(0, .75f, 0), over - new R26Vec(0, .7f, 0), out hit)) { AbortFling(); return; }
                    target = new R26Vec(flingTarget.X, hit.Point.Y - Body.Feet.Y + .07f, flingTarget.Z);
                    if (Body.Grounded) { Controls.MoveX = facing.X * .45f; Controls.MoveZ = facing.Z * .45f; }
                }
                SetHand(target);
                R26Vec hand = flingHand == 0 ? Body.HandLeft : Body.HandRight;
                bool turned = Math.Abs(R26BotMath.AngleDelta(Body.Yaw, flingYaw)) < .3f;
                bool placed = (turned || flingWall && !holdingCover) && (hand - target).Length < .14f && Math.Abs(Body.Crouch - flingCrouch) < .1f && world.Touching(Body.HandWorld(flingHand), .16f);
                if (placed) { flingPhase = 2; strokeLocal = grabLocal = hand; strokeSpeed = 0; strokeTime = 0; strokeEma = R26Vec.Zero; flingFrames = 0; SetGrip(true); SetHand(strokeLocal); return; }
                if (actTime > (flingAir ? .45f : 1.1f) || !Body.Grounded && !flingWall) AbortFling();
                return;
            }
            if (flingPhase == 2)
            {
                flingFrames++; SetGrip(true);
                if (holdingCover && HoldRight && Body.LeftAnchored && actTime < 2.8f && world.Touching(Body.HandWorld(0),.16f)) { SetHand(grabLocal); return; }
                if (flingFrames > 2 && !Body.Anchored) { AbortFling(); return; }
                if (stroke >= 0)
                {
                    // Replay the recorded hand path from where the hand actually took hold.
                    strokeTime += dt; bool mirror = Mirror; float duration = R26BotStrokes.Duration(stroke);
                    strokeLocal = grabLocal + R26BotStrokes.Hand(stroke, Math.Min(strokeTime, duration), mirror) - R26BotStrokes.Hand(stroke, 0, mirror);
                    if (strokeTime >= duration || actTime > 2.5f) { flingPhase = 3; flingFrames = 0; SetGrip(false); }
                    SetHand(strokeLocal); return;
                }
                R26Vec local = R26Vec.RotateYaw(flingDir, -Body.Yaw);
                strokeSpeed = Math.Min(Skill.StrokeSpeed, strokeSpeed + Skill.StrokeAcceleration * dt);
                R26Vec next = strokeLocal - local * (strokeSpeed * dt);
                bool reach = (next - Body.Shoulder(flingHand)).Length > R26BotBody.ArmReach - .015f;
                bool fast = Math.Min(7, strokeEma.Length) * Body.Tuning.FlingGain >= flingSpeed - .25f;
                if (flingFrames > 3 && (reach || fast) || actTime > 1.6f) { flingPhase = 3; flingFrames = 0; SetGrip(false); SetHand(strokeLocal); return; }
                if (!reach) strokeLocal = next;
                SetHand(strokeLocal); return;
            }
            // Let go: the body launches on this frame (or mantles onto a ledge it was hanging beside).
            flingFrames++; SetHand(strokeLocal);
            if (flingFrames > 2 && !Body.Mantling && !Body.Anchored) { flingPhase = 0; if (Body.Grounded) Begin(R26BotAct.Run); else BeginFlight(false); }
        }
        void SetHand(R26Vec local) { if (flingHand == 0) Controls.HandLeft = local; else Controls.HandRight = local; }
        void SetGrip(bool grip) { if (flingHand == 0) Controls.GripLeft = grip; else Controls.GripRight = grip; }
        void AbortFling() { FlingMisses++; flingPhase = 0; nextFling = time + .8f; noCatchUntil = time + 1.3f; if (flingWall) { badHold = flingPoint; badUntil = time + 6; } if (Body.Grounded) Begin(R26BotAct.Run); else BeginFlight(false); }
        float noCatchUntil;

        // ---- flying: ballistic, glide, wall catches, jetpack for those who use it ----
        bool riding, burning, boosting, circling, wantGlide, wantJet, wantStick, haveWall, diveOnto; float planTimer, heading, apexTime, reGrabAt, catchTimer, stallTime, dropUntil, circleSign = 1;
        void BeginFlight(bool launched)
        { Begin(R26BotAct.Fly); riding = launched; planTimer = 0; wantGlide = wantJet = wantStick = circling = false; boosting = false; apexTime = -1; haveWall = false; catchTimer = 0; heading = Body.Velocity.FlatLength > 1 ? Body.Velocity.Yaw : Body.Yaw; }
        void Fly(float dt)
        {
            R26Vec p = Chest, v = Body.Velocity, target = Target, to = target - p; float distance = to.FlatLength; R26Vec dir = distance > .2f ? to.Flat / distance : R26Vec.FromYaw(Body.Yaw);
            bool pad = HeadingForPad; float climb = pad ? 0 : to.Y;
            // After a fling or a pad, ride the launch with the arms in.
            if (riding)
            {
                if (v.Y < 1.5f && apexTime < 0) apexTime = actTime;
                float apex = p.Y + (v.Y > 0 ? v.Y * v.Y / (2 * 16.2f) : 0), deficit = target.Y - (apex - distance * Sink);
                // Climbing: if this launch will not carry high enough and the wall is still at hand, take hold again.
                bool climbing = haveWall && deficit > 1.5f && distance < 12;
                if (climbing && actTime >= reGrabAt && time >= noCatchUntil && !Body.Launching && v.Y < (deficit > 5 ? 3 : 9))
                {
                    R26Vec point, normal; float d;
                    if (FindHandhold(-flingNormal, 1.5f, 5, out point, out normal, out d)) { ReGrabs++; BeginHoldFling(point, normal, dir, climb, distance); return; }
                    haveWall = false;
                }
                bool open = apexTime >= 0 || actTime >= Skill.GlideOpen && !Body.Launching && deficit <= 0 && target.Y - (p.Y - distance * Sink) <= 0;
                if (open || actTime > 8) riding = false;
                else
                {
                    // Still short of the height: stay against the wall, to take hold of it again at the top of this launch.
                    Controls.Yaw = dir.Yaw; Tuck(); if (climbing) { Controls.MoveX = -flingNormal.X * .7f; Controls.MoveZ = -flingNormal.Z * .7f; }
                    return;
                }
            }
            // Just bounced off something we could not pass: come down beside it rather than glide into it again.
            if (time < dropUntil) { Controls.Yaw = heading; Tuck(); R26Vec aside = R26Vec.FromYaw(heading); Controls.MoveX = aside.X; Controls.MoveZ = aside.Z; return; }
            planTimer -= dt; if (planTimer <= 0) { planTimer = .2f; PlanFlight(p, target, dir, distance); }
            // Short of height with no jetpack: a wall on the way is the way up. Catch it.
            if (!Jetpack && !pad && time >= noCatchUntil && distance < 12 && target.Y - (p.Y - distance * Sink) > 1.5f)
            {
                catchTimer -= dt;
                if (catchTimer <= 0)
                {
                    catchTimer = .08f; R26Vec point, normal; float d, look = Math.Max(1.2f, v.FlatLength * .22f);
                    if (FindHandhold(v.FlatLength > 2 ? v.Flat.Normalized : dir, look, 5, out point, out normal, out d)) { WallCatches++; BeginHoldFling(point, normal, dir, climb, distance); return; }
                }
            }
            // Stopped against something in the air: take hold of it and go over, or fold the arms and drop.
            if (wantGlide && v.FlatLength < 4 && actTime > .4f)
            {
                stallTime += dt;
                if (stallTime > .25f && time >= noCatchUntil) { stallTime = 0; R26Vec point, normal; float d; if (FindHandhold(dir, 1.6f, 5, out point, out normal, out d)) { WallCatches++; BeginHoldFling(point, normal, dir, Math.Max(climb, 2.5f), distance); return; } noCatchUntil = time + .8f; }
                if (stallTime > .6f) { stallTime = 0; heading = dir.Yaw + (random.Value < .5f ? 1.4f : -1.4f); dropUntil = time + 1.2f; nav.MarkBlocked(p, target); routeAge = 99; return; }
            }
            else stallTime = 0;
            if (circling) heading = (v.FlatLength > 2 ? v.Yaw : Body.Yaw) + circleSign * 1.0f;
            // F2: a sky ring ahead or a sky road below that go our way: fly through it, or come down onto it.
            R26Vec aim = OrderedGoal || ForceJetpack ? target.WithY(Math.Max(target.Y, Goal.Y + 1f)) : target; bool precise = diveOnto;
            if (wantGlide && !burning && !circling && !DirectDrop)
            {
                if (SeekRing(p, v, dir, distance)) { aim = Body.Boosts.Rings[ringTarget].Centre; precise = true; heading = (aim - p).Flat.Yaw; }
                else if (SeekRoad(dir, distance))
                {
                    R26Vec along = roadDeck.Forward.Flat.Normalized; if (R26Vec.Dot(along, dir) < 0) along = -along;
                    aim = roadDeck.Point + along * Math.Max(2f, v.FlatLength * .25f); precise = true; heading = (aim - Body.Feet).Flat.Yaw;
                    aim = aim + new R26Vec(0, .7f, 0);   // p is the chest (feet + 1 m): bring the feet down through the deck top
                }
            }
            else { ringTarget = -1; roadTarget = false; }
            if (wantGlide)
            {
                aglTimer -= dt; if (aglTimer <= 0) { aglTimer = .25f; R26BotHit down; agl = world.Ray(Body.Feet + new R26Vec(0, .3f, 0), Body.Feet - new R26Vec(0, 80, 0), out down) ? down.Distance - .3f : 80; }
                lookTimer -= dt;
                if (lookTimer <= 0)
                {
                    lookTimer = .1f; float speedNow = v.Length; R26BotHit hit;
                    obstacle = speedNow > 14 && world.Ray(p, p + v * (Math.Max(8f, speedNow * 1.1f) / speedNow), out hit) && (hit.Point - aim).FlatLength > ArriveRadius + 4;
                }
            }
            else obstacle = false;
            Controls.Yaw = heading;
            // Actively look and pitch upward toward elevated targets/pings so jet-glide and momentum glide climb cleanly!
            if(nav.Cell<4 && wantGlide && distance<14){wantGlide=false;wantStick=distance>.25f;}
            float aimRise = (OrderedGoal || ForceJetpack ? Math.Max(target.Y, Goal.Y + 1f) : target.Y) - p.Y + (wantJet ? 1.8f : .6f);
            Controls.Pitch = R26BotMath.Clamp((float)Math.Atan2(aimRise, Math.Max(2.2f, distance)), -.82f, .92f);
            if (wantGlide && (!wantJet || precise)) Controls.Pitch = GlidePitch(p, aim, v.Length, precise);
            // Terrain ahead on this glide: pull up over it while the speed lasts.
            if (obstacle && R26BotGlider.ZoomHeight(v.Length, 16) > 3) Controls.Pitch = Math.Max(Controls.Pitch, .55f);
            if (wantGlide) Spread(R26BotMath.AngleDelta(Body.Yaw, heading)); else Tuck();
            Controls.Jet = wantJet;
            if (wantStick) { R26Vec steer = R26Vec.FromYaw(heading) * (nav.Cell<4 ? Math.Min(1f, distance / 2.2f) : 1f); Controls.MoveX = steer.X; Controls.MoveZ = steer.Z; }
        }
        void PlanFlight(R26Vec p, R26Vec target, R26Vec dir, float distance)
        {
            bool jetpack = Jetpack; float fuel = jetpack ? Body.JetFuel : 0; bool final = FinalLeg, pad = HeadingForPad;
            heading = dir.Yaw; wantGlide = true; wantJet = false; wantStick = false; circling = false; diveOnto = false;
            // F2: at glider speeds, folding the arms over the landing point overshoots it by tens of metres; fly onto it.
            bool fast = Body.Velocity.FlatLength > 18 && Body.Mode == R26BotMode.Glide;
            float targetY = (OrderedGoal || ForceJetpack) ? Math.Max(target.Y, Goal.Y + 1f) : target.Y;
            // Over the place to land and too high to glide in: fold the arms and come down on it.
            if (DirectDrop && (distance < 16 && p.Y > targetY + 1.2f || distance < 8 && p.Y > targetY - .8f))
            { if (fast) { diveOnto = true; burning = boosting = false; return; } wantGlide = false; wantStick = distance > .8f; burning = boosting = false; return; }
            if ((final || pad) && !ForceJetpack && (distance < 12 && p.Y > targetY - 1.5f || distance < 32 && p.Y - distance * Sink > targetY + 6))
            { if (fast) { diveOnto = true; burning = boosting = false; return; } wantGlide = false; wantStick = distance > 2.5f; burning = boosting = false; return; }
            float rawRise = targetY - p.Y;
            float deficit = targetY - (p.Y - distance * Sink) + (final || pad ? .5f : 1.8f);
            if ((deficit <= 0 && rawRise < .8f) || !jetpack)
            {
                // Glide. Jetpack flyers boost medium/long legs to stay fast & high.
                burning = false;
                if (boosting) { if (fuel <= Skill.JetBoostTo || distance < 18) boosting = false; }
                else if (fuel >= Skill.JetBoostFrom && distance > 32 && deficit <= 0) boosting = true;
                wantJet = boosting; return;
            }
            // Jetpack flyers (alive or downed): burn upward immediately when target/ping is above!
            if (burning) { if (fuel < .04f || (deficit < -1.5f && rawRise < -.5f)) burning = false; }
            else if (fuel > .12f) burning = true;
            if (burning)
            {
                // When far enough out, spread wings + jetpack for pitched 3D jet-flight straight up toward the goal;
                // when directly underneath, tuck + pure vertical jet climb!
                bool jetClimbGlide = distance > 6.5f && rawRise < distance * 1.15f;
                wantGlide = jetClimbGlide;
                wantJet = true;
                wantStick = distance > 1.8f;
                boosting = false;
                return;
            }
            if (DirectDrop || distance > 45 + deficit * 4) return;
            if (!world.Touching(p, 7.5f)) circling = true;
        }
        void Tuck() { Controls.HandLeft = new R26Vec(-.26f, 1.05f, -.05f); Controls.HandRight = new R26Vec(.26f, 1.05f, -.05f); }
        void Spread(float turn)
        {
            // Arms out (his span in a glide is 1.16 m); the outside hand rises in a turn, as a player banks.
            float bank = R26BotMath.Clamp(turn * 1.2f, -1, 1) * .2f, y = Body.Tuning.EyeHeight - R26BotBody.ShoulderDrop + .02f;
            Controls.HandLeft = new R26Vec(-.6f, y + bank, .04f); Controls.HandRight = new R26Vec(.6f, y - bank, .04f);
        }

        // ---- not getting stuck ----
        readonly R26Vec[] trail = new R26Vec[6]; int trailAt; float trailTimer, recoverYaw; int recoverKind;
        float trailRun, loopedAt = -99f;
        void TrackStuck(float dt)
        {
            trailTimer += dt; if (trailTimer < .5f) return; trailTimer = 0;
            // Running past the same spot again is only a trap when it keeps happening; a new goal behind you is not.
            R26Vec old = trail[trailAt], last = trail[(trailAt + trail.Length - 1) % trail.Length]; float hop = R26Vec.Distance(last, Body.Feet); trailRun = Math.Min(12f, trailRun * .84f + (hop < 40f ? hop : 0f)); trail[trailAt] = Body.Feet; trailAt = (trailAt + 1) % trail.Length;
            if (Act == R26BotAct.Recover || Arrived || time < 4 || circling || burning) return;
            if (R26Vec.Distance(old, Body.Feet) < 2.5f)
            {
                if (trailRun > 5f && time - loopedAt > 9f) { loopedAt = time; for (int i = 0; i < trail.Length; i++) trail[i] = Body.Feet + new R26Vec(99, 0, 0); return; }
                StuckEvents++; loopedAt = -99f; for (int i = 0; i < trail.Length; i++) trail[i] = Body.Feet + new R26Vec(99, 0, 0);
                // The last resort, as a player has (the stuck respawn): stuck three times in the same place within
                // half a minute means a trap this bot will not get out of. Its owner moves it somewhere else.
                if (stuckCount > 0 && time - stuckSince < 30 && R26Vec.Distance(stuckWhere, Body.Feet) < 14) { if (++stuckCount >= 3) { WantsRespawn = true; stuckCount = 0; } }
                else { stuckCount = 1; stuckSince = time; stuckWhere = Body.Feet; }
                // Whatever the route wanted here did not work: mark it so the next route differs.
                R26Vec aim = Target; if (aim.Y - Chest.Y > 2 && !Jetpack) nav.MarkUnclimbable(Chest); else nav.MarkBlocked(Chest, aim);
                if (flingWall && flingPhase != 0) { badHold = flingPoint; badUntil = time + 8; }
                R26Vec away, toward = (aim - Chest).Flat.Normalized; if (toward.SqrLength < .5f) toward = R26Vec.FromYaw(Body.Yaw);
                // Leave by a way that is open, sideways of where we were heading rather than straight back into it.
                R26Vec sideways = R26Vec.RotateYaw(toward, (random.Value < .5f ? 1 : -1) * R26BotMath.Pi * (.35f + random.Value * .4f));
                recoverYaw = FreeDirection(sideways, 6, out away) ? away.Yaw : Body.Yaw + R26BotMath.Pi * (.5f + random.Value); recoverKind = Jetpack && Body.JetFuel > .4f ? 0 : 1; flingPhase = 0; burning = boosting = false; haveDetour = false; routeAge = 99; Begin(R26BotAct.Recover);
            }
        }
        void Recover(float dt)
        {
            // Back off in a new direction; jetpack up and out when there is one to use.
            R26Vec dir = R26Vec.FromYaw(recoverYaw); Controls.Yaw = recoverYaw; Controls.MoveX = dir.X; Controls.MoveZ = dir.Z; Controls.Sprint = 1; Tuck();
            if (recoverKind == 0) { if (Body.Grounded && actTime < .3f) Controls.Jump = true; Controls.Jet = actTime > .15f && actTime < 1.6f; }
            if (actTime > (recoverKind == 0 ? 1.7f : 1.4f)) { if (Body.Grounded) Begin(R26BotAct.Run); else BeginFlight(false); }
        }
    }
}
