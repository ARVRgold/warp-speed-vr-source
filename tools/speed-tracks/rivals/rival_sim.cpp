// Offline copy of how the computer rivals meet the moving hazards (SkyjackRacers.Hazards.cs, the driving part of SkyjackRacers.cs,
// the poses of SkyjackWorld.Hazards.cs / .Data.cs). It flies hundreds of races in seconds, so a change can be judged on averages
// instead of on one race. rival_sim.py writes its input and prints its result. Not part of the game.
//   rival_sim <track.txt> <races> <policy: 0 = 0.3.0 b5, 1 = the finishing pass> [seed]
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <string>
#include <vector>
using std::max; using std::min; using std::vector;
const float PI = 3.14159265f, D2R = PI / 180;
struct V { float x, y, z; };
static V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static V operator*(V a, float k) { return {a.x * k, a.y * k, a.z * k}; }
static float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static float len(V a) { return sqrtf(dot(a, a)); }
static V unit(V a) { float l = len(a); return l > 1e-9f ? a * (1 / l) : V{0, 0, 0}; }
struct Q { float x, y, z, w; };
static Q operator*(Q a, Q b) { return {a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, a.w * b.y + a.y * b.w + a.z * b.x - a.x * b.z, a.w * b.z + a.z * b.w + a.x * b.y - a.y * b.x, a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z}; }
static V rot(Q q, V v) { V u{q.x, q.y, q.z}; V t = cross(u, v) * 2; return v + t * q.w + cross(u, t); }
static Q inv(Q q) { return {-q.x, -q.y, -q.z, q.w}; }
static Q angleAxis(float deg, V a) { float h = deg * D2R / 2, s = sinf(h); return {a.x * s, a.y * s, a.z * s, cosf(h)}; }
static Q look(V f, V up) {
    f = unit(f); V r = unit(cross(up, f)), u = cross(f, r);
    float m00 = r.x, m10 = r.y, m20 = r.z, m01 = u.x, m11 = u.y, m21 = u.z, m02 = f.x, m12 = f.y, m22 = f.z, t = m00 + m11 + m22; Q q;
    if (t > 0) { float s = sqrtf(t + 1) * 2; q = {(m21 - m12) / s, (m02 - m20) / s, (m10 - m01) / s, s / 4}; }
    else if (m00 > m11 && m00 > m22) { float s = sqrtf(1 + m00 - m11 - m22) * 2; q = {s / 4, (m01 + m10) / s, (m02 + m20) / s, (m21 - m12) / s}; }
    else if (m11 > m22) { float s = sqrtf(1 + m11 - m00 - m22) * 2; q = {(m01 + m10) / s, s / 4, (m12 + m21) / s, (m02 - m20) / s}; }
    else { float s = sqrtf(1 + m22 - m00 - m11) * 2; q = {(m02 + m20) / s, (m12 + m21) / s, s / 4, (m10 - m01) / s}; }
    return q;
}
static float clamp(float v, float a, float b) { return v < a ? a : v > b ? b : v; }
static float ease(float u) { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); }
static float smooth(float a, float b, float t) { t = clamp(t, 0, 1); t = t * t * (3 - 2 * t); return a + (b - a) * t; }
static float toward(float a, float b, float d) { return fabsf(b - a) <= d ? b : a + (b > a ? d : -d); }
static float rep(float x, float p) { float r = x - floorf(x / p) * p; return r; }

// ------------------------------------------------------------------------------------------------ the course
struct Shape { int kind; V a, b; float r, h, hub, gap; };
struct Part { int move; V pivot, axis, slide; Q base; float phase, period, a0, a1, d0, d1, from, to, bound; vector<Shape> shapes; vector<V> way; vector<float> wayS; };
struct Site { std::string name; float s, reach, bound; V centre; vector<Part> parts; };
struct Span { float from, to, r; }; struct Wall { float from, to, r, x0, x1, y0, y1; }; struct Spot { float s, lat, vert, extra; };
enum { SWING, STRIKE, TURN, SHOOT, HAMMER, PUMP, SPIN, PATH, HOLD };
static vector<V> Pos, Tan; static float Length, bpm, par, adapt, craft; static int leadBars, headliner; static vector<Span> radii, warps; static vector<Wall> walls; static vector<Spot> golds, pedals; static vector<Site> sites;

static float wrap(float s) { s = fmodf(s, Length); return s < 0 ? s + Length : s; }
static V at(float s) { s = wrap(s); int i = (int)s; float u = s - i; size_t n = Pos.size(); return Pos[i % n] * (1 - u) + Pos[(i + 1) % n] * u; }
static V fwd(float s) { s = wrap(s); int i = (int)s; float u = s - i; size_t n = Tan.size(); return unit(Tan[i % n] * (1 - u) + Tan[(i + 1) % n] * u); }
struct Frame { V p, f, u, r; };
static Frame frame(float s) { Frame q; q.p = at(s); q.f = fwd(s); q.u = unit(V{0, 1, 0} - q.f * q.f.y); q.r = unit(cross(q.u, q.f)); return q; }
static V off(float s, float lat, float vert) { Frame q = frame(s); return q.p + q.r * lat + q.u * vert; }
static float turn(float s) { V a = fwd(s - 6), b = fwd(s + 6); a.y = b.y = 0; float d = atan2f(a.z * b.x - a.x * b.z, a.x * b.x + a.z * b.z); return d / 12; }
static bool between(float s, float a, float b) { return a <= b ? s >= a && s <= b : s >= a || s <= b; }
static float radiusAt(float s) { s = wrap(s); for (auto& q : radii) if (between(s, q.from, q.to)) return q.r; return 15; }
static bool insideWalls(float s, float& x, float& y, float margin) {
    s = wrap(s); float ox = x, oy = y;
    for (auto& w : walls) if (between(s, w.from, w.to)) {
        if (w.r > 0) { float m = max(1.f, w.r - margin), l = sqrtf(x * x + y * y); if (l > m) { x *= m / l; y *= m / l; } }
        else { x = clamp(x, min(0.f, w.x0 + margin), max(0.f, w.x1 - margin)); y = clamp(y, min(0.f, w.y0 + margin), max(0.f, w.y1 - margin)); }
        break;
    }
    return x == ox && y == oy;
}
static float beats(float t) { float step = 60 / bpm / 2; return (t - step) / (2 * step); }

static float profile(int m, float x) {
    if (m == STRIKE) { if (x < .5f) return -.12f * ease(x / .5f); if (x < 1) { float u = (x - .5f) / .5f; return -.12f + 1.12f * u * u; } if (x < 1.5f) return 1; return x < 3 ? 1 - ease((x - 1.5f) / 1.5f) : 0; }
    if (m == SHOOT) { if (x < .5f) { float u = x / .5f; return 1 - (1 - u) * (1 - u); } if (x < 1.5f) return 1; if (x < 3) return 1 - ease((x - 1.5f) / 1.5f); return x > 3.5f ? -.06f * sinf((x - 3.5f) / .5f * PI) : 0; }
    if (m == HAMMER) { if (x < .25f) { float u = x / .25f; return 1 - (1 - u) * (1 - u); } if (x < .5f) return 1; return x < 1 ? 1 - ease((x - .5f) / .5f) : 0; }
    if (m == PUMP) { if (x < .75f) return ease(x / .75f); if (x < 1.5f) return 1; return x < 2.25f ? 1 - ease((x - 1.5f) / .75f) : 0; }
    return 0;
}
static V wayAt(const Part& p, float d) { int lo = 0, hi = (int)p.way.size(); while (hi - lo > 1) { int m = (lo + hi) / 2; if (p.wayS[m] <= d) lo = m; else hi = m; } float sp = p.wayS[lo + 1] - p.wayS[lo], u = sp > 1e-5f ? clamp((d - p.wayS[lo]) / sp, 0, 1) : 0; return p.way[lo] * (1 - u) + p.way[(lo + 1) % p.way.size()] * u; }
static void pose(const Part& p, float t, V& pos, Q& r) {
    float beat = beats(t) + p.phase;
    if (p.move == PATH) { float tot = p.wayS.back(), d = rep(beat * p.d1, tot); pos = wayAt(p, d); V f = wayAt(p, rep(d + .8f, tot)) - wayAt(p, rep(d - .8f, tot)); if (p.d1 < 0) f = f * -1; r = look(f, fabsf(unit(f).y) > .98f ? V{0, 0, 1} : V{0, 1, 0}) * p.base; return; }
    float x = beat - floorf(beat / p.period) * p.period, ang = 0, sl = 0;
    switch (p.move) {
        case SWING: ang = p.a1 * sinf(2 * PI * x / p.period); break;
        case TURN: { float n = floorf(beat), u = beat - n; ang = p.a1 * (n + ease(u / .35f)); break; }
        case SPIN: ang = p.a1 * beat; break;
        case HOLD: break;
        case STRIKE: case HAMMER: ang = p.a0 + (p.a1 - p.a0) * profile(p.move, x); break;
        default: sl = p.d0 + (p.d1 - p.d0) * profile(p.move, x);
    }
    r = ang != 0 ? p.base * angleAxis(ang, p.axis) : p.base; pos = p.pivot + p.slide * sl;
}
static bool exists(const Part& p, float t) { if (p.to <= 0) return true; float x = rep(beats(t) + p.phase, p.period); return p.from <= p.to ? x >= p.from && x < p.to : x >= p.from || x < p.to; }
static float distance(const Shape& s, V p, V& n) {
    if (s.kind == 0) { V ab = s.b - s.a; float q = dot(ab, ab), u = q > 1e-8f ? clamp(dot(p - s.a, ab) / q, 0, 1) : 0; V v = p - (s.a + ab * u); float d = len(v); n = d > 1e-5f ? v * (1 / d) : V{0, 0, 1}; return d - s.r; }
    if (s.kind == 1) {
        V l = p - s.a, q{fabsf(l.x) - s.b.x, fabsf(l.y) - s.b.y, fabsf(l.z) - s.b.z}, o{max(q.x, 0.f), max(q.y, 0.f), max(q.z, 0.f)}; float sx = l.x < 0 ? -1 : 1, sy = l.y < 0 ? -1 : 1, sz = l.z < 0 ? -1 : 1;
        if (dot(o, o) > 0) { n = unit(V{sx * o.x, sy * o.y, sz * o.z}); return len(o); }
        n = q.x >= q.y && q.x >= q.z ? V{sx, 0, 0} : q.y >= q.z ? V{0, sy, 0} : V{0, 0, sz}; return max(q.x, max(q.y, q.z));
    }
    float rho = sqrtf(p.x * p.x + p.y * p.y), zs = p.z >= 0 ? 1 : -1, gs = sinf(s.gap * D2R), gc = cosf(s.gap * D2R); bool inGap = rho > 1e-5f && p.y / rho >= gc, solid = rho <= s.hub || (rho <= s.r && !inGap); float cx, cy;
    if (solid) { cx = p.x; cy = p.y; }
    else {
        float dx = rho > 1e-5f ? p.x / rho : 0, dy = rho > 1e-5f ? p.y / rho : 1; cx = dx * s.hub; cy = dy * s.hub; float best = (p.x - cx) * (p.x - cx) + (p.y - cy) * (p.y - cy);
        if (!inGap) { float rx = dx * s.r, ry = dy * s.r, d = (p.x - rx) * (p.x - rx) + (p.y - ry) * (p.y - ry); if (d < best) { best = d; cx = rx; cy = ry; } }
        for (int e = -1; e <= 1; e += 2) { float ex = e * gs, u = clamp(p.x * ex + p.y * gc, s.hub, s.r), px = ex * u, py = gc * u, d = (p.x - px) * (p.x - px) + (p.y - py) * (p.y - py); if (d < best) { best = d; cx = px; cy = py; } }
    }
    if (solid && fabsf(p.z) <= s.h) { n = {0, 0, zs}; return fabsf(p.z) - s.h; }
    V v = p - V{cx, cy, clamp(p.z, -s.h, s.h)}; float d = len(v); n = d > 1e-5f ? v * (1 / d) : V{0, 0, zs}; return d;
}
static bool touch(const Site& site, V p, float r, float t, V& n) {
    for (auto& part : site.parts) {
        if (part.shapes.empty() || !exists(part, t)) continue;
        V pos; Q q;
        if (part.move == PATH) { pose(part, t, pos, q); V d = p - pos; if (dot(d, d) > (part.bound + r) * (part.bound + r)) continue; }
        else { float reach = part.bound + max(fabsf(part.d0), fabsf(part.d1)) * 1.1f + r; V d = p - part.pivot; if (dot(d, d) > reach * reach) continue; pose(part, t, pos, q); }
        V lp = rot(inv(q), p - pos);
        for (auto& s : part.shapes) if (distance(s, lp, n) <= r) { n = rot(q, n); return true; }
    }
    return false;
}
static float segDist(V a, V b, V p) { V d = b - a; float t = clamp(dot(p - a, d) / max(1e-4f, dot(d, d)), 0, 1); return len(a + d * t - p); }
static bool sweep(V a, V b, float r, float t, V& push, int& index) {
    V ab = b - a; float l = len(ab); int n = (int)clamp(ceilf(l / max(.35f, r)), 1, 48);
    for (size_t si = 0; si < sites.size(); si++) { if (segDist(a, b, sites[si].centre) > sites[si].bound + r) continue; for (int k = 0; k <= n; k++) { float u = k / (float)n; if (touch(sites[si], a + ab * u, r, t - (1 - u) / 72, push)) { index = (int)si; return true; } } }
    return false;
}
static bool clearAt(V p, float r, float t) { V n; for (auto& s : sites) { V d = p - s.centre; if (dot(d, d) > (s.bound + r) * (s.bound + r)) continue; if (touch(s, p, r, t, n)) return false; } return true; }

// ------------------------------------------------------------------------------------------------ the rivals
enum { ACE, BRUISER, TRICKSTER, GRUDGE, DRAFTER, CONDUCTOR, FEEDBACK, FRONTMAN };
struct Row { const char* name; float skill, grip, straight, mistakes, form, now; };          // mistakes: 0.3.0 b5; now: the finishing pass
static const Row Roster[] = {{"TREBLE", 1.028f, 95, 0, .05f, .015f, 0.08f}, {"BASS", .990f, 50, .07f, .40f, .03f, 0.18f}, {"ALTO", .975f, 75, 0, .18f, .04f, 0.12f}, {"TENOR", 1.005f, 65, .02f, .22f, .025f, 0.13f}, {"REED", .970f, 70, 0, .2f, .03f, 0.12f},
                             {"CONDUCTOR", 1.032f, 90, .01f, .03f, .012f, 0.06f}, {"FEEDBACK", 1.022f, 72, .03f, .1f, .025f, 0.09f}, {"ENCORE", 1.036f, 95, .02f, .02f, .02f, 0.06f}};
struct Racer {
    int look, index; float skill, grip, straight, mistakes, form, progress, speed = 0, lat, vert, latT, vertT, wander = 0, slow = 0, boost = 0, hold = 0, alert = 0, surge = 0, surgeCd, immune = 0, planLat = 0, planVert = 0, planNext = 0, planPace = 0, goldNext = 0, warp = 0, flange = 0, heat, finish = -1, draft = 0, draftTime = 0, pedalWait = 0;
    int planSite = -1, goldTarget = -1, goldLap = -1, pedalTarget = -1, pedalRow = -1, pedal = 0, bonks = 0; bool misread = false, clear = true, goldOk = true; V pos, prev; float phase[4];
};
static int policy = 0; static std::mt19937 rng; static float Rand(float a, float b) { return a + (b - a) * std::uniform_real_distribution<float>(0, 1)(rng); }
static const float Lats[] = {0, -3, 3, -6, 6, -8.5f, 8.5f}, Verts[] = {0, -2.5f, 2.5f, -5, 5, -7.5f, 7.5f}, Craft = 1.4f; static float PlanFar = 110;
static float ClockNow;
// Why a rival was hit: misread, no clear line known, on the plan but the plan was wrong, still on its way, chasing gold, on a pedal, other
enum { MISREAD, NOLINE, WRONG, LATE, GOLD, FREE, CAUSES }; static const char* CauseName[] = {"misread", "no line", "plan wrong", "still moving", "gold", "no plan"};
static vector<long> siteHits; static vector<vector<long>> siteCause; static vector<long> sitePass; static bool blind = false;

static int hazardAhead(float w, float& ahead) {
    ahead = 1e9f; int best = -1;
    for (size_t k = 0; k < sites.size(); k++) { float d = wrap(sites[k].s - sites[k].reach - w); if (d > Length * .5f) d -= Length; if (d < -2 * sites[k].reach || d > PlanFar) continue; if (d < ahead) { ahead = d; best = (int)k; } }
    return best;
}
static bool lineClear(float w, float speed, const Site& h, float lat, float vert) {
    int n = max(2, (int)ceilf(2 * h.reach / 2));
    for (int j = 0; j <= n; j++) { float s = h.s - h.reach + 2 * h.reach * j / n, along = wrap(s - w); if (along > Length * .5f) continue; if (!clearAt(off(s, lat, vert), Craft + .5f, ClockNow + along / speed)) return false; }
    return true;
}
static bool bestLine(float w, float speed, float lat, float vert, int k, float ahead, float limit, float& ol, float& ov) {
    auto& h = sites[k]; float time = max(.05f, ahead / speed), reach = 8.5f * time + .8f, bestD = 1e9f, farD = 1e9f, bl = lat, bv = vert, fl = lat, fv = vert; bool found = false, foundFar = false;
    for (int c = -1; c < 49; c++) {
        float cl = c < 0 ? lat : Lats[c % 7], cv = c < 0 ? vert : Verts[c / 7]; if (c >= 0 && hypotf(cl, cv) > limit) continue; float d = hypotf(cl - lat, cv - vert); bool ok = d <= reach;
        if (ok ? d >= bestD : (found || d >= farD)) continue;
        if (!lineClear(w, speed, h, cl, cv)) continue;
        if (ok) { bestD = d; bl = cl; bv = cv; found = true; if (c < 0) break; } else { farD = d; fl = cl; fv = cv; foundFar = true; }
    }
    ol = found ? bl : fl; ov = found ? bv : fv; return found || foundFar;
}
#include "policy_new.inc"

static float noise1(const Racer& r, float x) { return .5f + .5f * (sinf(x * 1.7f + r.phase[0]) * .5f + sinf(x * 2.9f + r.phase[1]) * .3f + sinf(x * 4.3f + r.phase[2]) * .2f); }
static float curveAhead(float w) { return max(fabsf(turn(w + 8)), max(fabsf(turn(w + 28)), fabsf(turn(w + 48)))); }
static bool inTube(float s) { return radiusAt(s) < 11; }
static bool straightAt(float w) { if (!warps.empty()) { for (auto& s : warps) if (between(wrap(w), s.from, wrap(s.to - 60))) return true; return false; } for (int d = 0; d <= 130; d += 26) if (fabsf(turn(w + d)) > .006f) return false; return true; }

struct Result { vector<int> bonks; vector<float> finish; };
static float playerV = 46;
static Result race() {
    vector<Racer> all; int n = headliner >= 0 ? 6 : 5; float dt = 1 / 72.f, go = leadBars * 240 / bpm + 30 / bpm, pace = par;
    for (int i = 0; i < n; i++) {
        Racer r; r.look = i == 5 ? 5 + headliner : i; auto& q = Roster[r.look]; r.index = i; r.skill = q.skill + Rand(-.004f, .004f); r.grip = q.grip; r.straight = q.straight; r.mistakes = policy ? q.now * min(1.f, 11.f / sites.size()) : q.mistakes; r.form = q.form;
        r.surgeCd = Rand(6, 12); r.heat = Rand(0, 45); r.progress = -42 - i * 10; r.lat = r.latT = (i % 2 ? 6 : -6) + Rand(-1, 1); r.vert = r.vertT = Rand(-2, 2); for (float& p : r.phase) p = Rand(0, 6.28f);
        r.speed = 34; r.pos = r.prev = off(r.progress, r.lat, r.vert); all.push_back(r);
    }
    float you = -20; bool finalLap = false; vector<float> pedalGone(pedals.size(), 0);
    for (float t = 0; t < 420; t += dt) {
        ClockNow = go + t; float want = min(playerV, 20 + t * 6); you += want * dt; if (want > 5) pace += (want - pace) * (1 - expf(-dt / (want > pace ? 6.f : 30.f))); if (you > 2 * Length) finalLap = true; bool done = true;
        for (auto& g : pedalGone) g -= dt;
        for (int i = 0; i < n; i++) {
            Racer& r = all[i]; if (r.finish >= 0) continue; done = false;
            if (r.progress >= 3 * Length) { r.finish = t; continue; }
            float w = wrap(r.progress), gap = r.progress - you, p = par + (clamp(pace, 30, 62) - par) * adapt, f = r.skill * (1 + r.form * (2 * noise1(r, t * .04f) - 1)), cv = curveAhead(w); if (cv < .004f) f += r.straight; r.surge -= dt;
            if (r.look == ACE) { if (inTube(w)) f += .03f; if (finalLap) f += .015f; } else if (r.look == TRICKSTER) { if (r.surge > 0) f += .17f; else if ((r.surgeCd -= dt) <= 0) { r.surge = Rand(2.2f, 3.2f); r.surgeCd = Rand(8, 14); } } else if (r.look == DRAFTER && finalLap) f += .03f; else if ((r.look == CONDUCTOR || r.look == FRONTMAN) && finalLap) f += .02f;
            if (finalLap) f += .01f; float wait = adapt / .85f, band = gap > 0 ? 1 - wait * ((finalLap ? .08f : .15f) * smooth(0, 1, (gap - 30) / 150) + .17f * smooth(0, 1, (gap - 220) / 250)) : 1 + wait * .2f * smooth(0, 1, (-gap - 40) / 220);
            float target = p * f * band * (r.slow > 0 ? .62f : 1) + (r.boost > 0 ? 9 : 0) + r.draft * (r.look == DRAFTER ? 5 : 2.5f) + (r.flange > 0 ? 15 : 0) + (r.warp > 0 ? 21 : 0), cap = cv > 1e-4f ? sqrtf(r.grip * (r.warp > 0 ? 1.8f : 1) / cv) : 999; target = clamp(min(target, cap), 18, 62 + (r.warp > 0 ? 24 : 14)); if (r.planPace > 0) target = min(target, r.planPace);
            r.speed = toward(r.speed, target, dt * (r.speed < target ? 9 : 16)); r.progress += r.speed * dt; r.slow -= dt; r.boost -= dt; r.alert -= dt; r.hold -= dt; r.immune -= dt; r.flange -= dt;
            if (r.warp > 0) { r.warp -= dt; r.slow = 0; r.heat = 0; } else if (r.slow <= 0) r.heat += dt * (r.look == FRONTMAN ? 1.45f : .72f + .3f * craft);
            float best = 0; for (int j = 0; j <= n; j++) { if (j == i) continue; float lp = j == n ? you : all[j].progress, ll = j == n ? 0 : all[j].lat, lv = j == n ? 0 : all[j].vert, g = lp - r.progress; if (g < 4 || g > 30 || (j < n && all[j].finish >= 0)) continue; float o = hypotf(ll - r.lat, lv - r.vert); if (o > 5) continue; best = max(best, (1 - (g - 4) / 26) * (1 - o / 5)); } r.draft = toward(r.draft, best, dt * 2);
            w = wrap(r.progress); float limit = inTube(r.progress) ? 6.5f : 9, rate = 3; int cause = FREE, gold = -1, lap = (int)floorf(r.progress / Length);
            if (r.goldTarget >= 0) { auto& g = golds[r.goldTarget]; if (w > g.s + 6 || w < g.s - 160) r.goldTarget = -1; gold = r.goldTarget; }
            else if (r.goldLap != lap) for (size_t k = 0; k < golds.size(); k++) { auto& g = golds[k]; if (w < g.s - 130 || w > g.s - 110) continue; r.goldLap = lap; float ch = r.look == ACE ? .85f : r.look == TRICKSTER ? .6f : .3f; if (Rand(0, 1) < ch && (policy == 0 || goldOpen(r, w, golds[k]))) { r.goldTarget = gold = (int)k; break; } }
            bool planned = false, chase = gold >= 0;
            if (policy == 1 && chase) {
                float ahead; int k = hazardAhead(w, ahead);
                if (k >= 0) { planNew(r, w, k, ahead, 9, dt); if ((r.goldNext -= dt) <= 0) { r.goldNext = .1f; r.goldOk = goldClear(r, w, golds[gold], k); } chase = r.misread || r.goldOk; } else { r.goldOk = true; r.planSite = -1; }
                if (!chase) { planned = true; r.latT = r.planLat; r.vertT = r.planVert; rate = 9; limit = 26; cause = !r.clear ? NOLINE : LATE; gold = -1; }
            }
            if (planned) { }
            else if (gold >= 0) { auto& g = golds[gold]; r.latT = g.lat; r.vertT = g.vert; limit = 26; rate = 9; cause = GOLD; if (w > g.s - 1 && w < g.s + 6) { r.goldTarget = -1; if (hypotf(r.lat - g.lat, r.vert - g.vert) <= 5) r.boost = 2.4f; } }
            else {
                float ahead; int k = hazardAhead(w, ahead);
                if (k < 0) { r.planSite = -1; r.planPace = 0; }
                else if (policy == 0) {
                    if (r.planSite != k) { r.planSite = k; r.planNext = 0; r.misread = Rand(0, 1) < r.mistakes; r.planLat = r.lat; r.planVert = r.vert; r.clear = true; }
                    if (!r.misread && (r.planNext -= dt) <= 0) { r.planNext = .25f; r.clear = bestLine(w, max(r.speed, 12.f), r.lat, r.vert, k, ahead, limit, r.planLat, r.planVert); }
                    planned = true;
                } else planned = planNew(r, w, k, ahead, limit, dt);
                if (planned) { r.latT = r.planLat; r.vertT = r.planVert; rate = 9; cause = r.misread ? MISREAD : !r.clear ? NOLINE : hypotf(r.lat - r.latT, r.vert - r.vertT) > .5f ? LATE : WRONG; }
                else {
                    bool pd = false;
                    if (r.pedal == 0) {
                        if (r.pedalTarget >= 0) { auto& q = pedals[r.pedalTarget]; float a = wrap(q.s - w); if (a > Length * .5f) a -= Length; if (pedalGone[r.pedalTarget] > 0 || a < -4) r.pedalTarget = -1; else { r.latT = q.lat; r.vertT = q.vert; rate = 8; pd = true; if (a < 2.5f && hypotf(q.lat - r.lat, q.vert - r.vert) < 3) { pedalGone[r.pedalTarget] = 3.5f; r.pedalTarget = -1; r.pedal = 1 + (int)Rand(0, 5.99f); r.pedalWait = Rand(1.2f, 4) / max(.5f, craft); } } }
                        else { int pick = -1; float bd = 1e9f; for (size_t q = 0; q < pedals.size(); q++) { float a = wrap(pedals[q].s - w); if (pedalGone[q] > 0 || a < 25 || a > 95 || r.pedalRow == lap * 100 + (int)pedals[q].extra) continue; float d = powf(pedals[q].lat - r.lat, 2) + powf(pedals[q].vert - r.vert, 2) + Rand(0, 12); if (d < bd && hypotf(pedals[q].lat, pedals[q].vert) < limit) { bd = d; pick = (int)q; } } if (pick >= 0) { r.pedalRow = lap * 100 + (int)pedals[pick].extra; if (Rand(0, 1) < .35f + .55f * craft) { r.pedalTarget = pick; } } }
                    }
                    if (!pd && r.alert <= 0 && r.hold <= 0 && (r.wander -= dt) <= 0) {
                        r.wander = Rand(1.5f, 3.5f); float tn = turn(w + 60), in = -(tn < 0 ? -1.f : 1.f) * clamp(fabsf(tn) * 120, 0, 1);
                        if (r.look == ACE) { r.latT = in * 6 + Rand(-1.5f, 1.5f); r.vertT = Rand(-1.5f, 1.5f); } else if (r.look == BRUISER) { r.latT = Rand(-4, 4); r.vertT = Rand(-2, 2); } else if (r.look == TRICKSTER) { r.latT = Rand(-8.5f, 8.5f); r.vertT = Rand(-5, 5); } else { r.latT = Rand(-6, 6); r.vertT = Rand(-3, 3); }
                    }
                }
            }
            if (r.pedal && (r.pedalWait -= dt) <= 0) { if (r.pedal != 2) r.pedal = 0; else if (straightAt(w)) { r.flange = 3; r.pedal = 0; } }
            if (r.heat >= 100 && r.warp <= 0 && r.slow <= 0 && straightAt(w)) { r.warp = 4; r.heat = 0; }
            // what other racers do to it: shots and pedals that throw it off its line now and then
            if (t > 6 && Rand(0, 1) < dt * .035f) { r.slow = 1.6f; r.speed *= .8f; float a = Rand(0, 6.28f); r.latT = r.lat + 5 * cosf(a); r.vertT = r.vert + 5 * sinf(a); r.alert = .5f; r.hold = .8f; }
            float ol = r.latT, ov = r.vertT, l = hypotf(ol, ov); if (l > limit) { ol *= limit / l; ov *= limit / l; } r.lat = toward(r.lat, ol, dt * rate); r.vert = toward(r.vert, ov, dt * rate);
            if (gold < 0) { l = hypotf(r.lat, r.vert); float m = max(limit, l - dt * 8); if (l > m) { r.lat *= m / l; r.vert *= m / l; } }
            insideWalls(w, r.lat, r.vert, 1.6f); r.prev = r.pos; r.pos = off(r.progress, r.lat, r.vert);
            if (r.immune > 0 || r.warp > 0) continue; V push; int k;
            if (!sweep(r.prev, r.pos, Craft, ClockNow, push, k)) continue;
            r.immune = 1.2f; r.speed *= .3f; r.slow = max(r.slow, 1.2f); Frame q = frame(w); r.lat += dot(push, q.r) * 2.5f; r.vert += dot(push, q.u) * 2.5f; r.latT = r.lat; r.vertT = r.vert; r.hold = .6f; r.bonks++; siteHits[k]++; siteCause[k][cause]++;
        }
        if (done) break;
    }
    Result o; for (auto& r : all) { o.bonks.push_back(r.bonks); o.finish.push_back(r.finish); } return o;
}

int main(int argc, char** argv) {
    FILE* f = fopen(argv[1], "r"); int races = atoi(argv[2]); policy = atoi(argv[3]); rng.seed(argc > 4 ? atoi(argv[4]) : 7); char tag[64], name[128];
    while (fscanf(f, "%63s", tag) == 1) {
        if (!strcmp(tag, "head")) { if (fscanf(f, "%f %f %f %f %f %d %d", &Length, &bpm, &par, &adapt, &craft, &leadBars, &headliner) != 7) return 1; }
        else if (!strcmp(tag, "p")) { V a, b; if (fscanf(f, "%f %f %f %f %f %f", &a.x, &a.y, &a.z, &b.x, &b.y, &b.z) != 6) return 1; Pos.push_back(a); Tan.push_back(b); }
        else if (!strcmp(tag, "radius")) { Span s; if (fscanf(f, "%f %f %f", &s.from, &s.to, &s.r) != 3) return 1; radii.push_back(s); }
        else if (!strcmp(tag, "warp")) { Span s; if (fscanf(f, "%f %f", &s.from, &s.to) != 2) return 1; warps.push_back(s); }
        else if (!strcmp(tag, "wall")) { Wall w; if (fscanf(f, "%f %f %f %f %f %f %f", &w.from, &w.to, &w.r, &w.x0, &w.x1, &w.y0, &w.y1) != 7) return 1; walls.push_back(w); }
        else if (!strcmp(tag, "gold") || !strcmp(tag, "pedal")) { Spot s; if (fscanf(f, "%f %f %f %f", &s.s, &s.lat, &s.vert, &s.extra) != 4) return 1; (tag[0] == 'g' ? golds : pedals).push_back(s); }
        else if (!strcmp(tag, "site")) { Site s; if (fscanf(f, "%f %f %127[^\n]", &s.s, &s.reach, name) != 3) return 1; s.name = name; s.bound = 0; sites.push_back(s); }
        else if (!strcmp(tag, "part")) { Part p; if (fscanf(f, "%d %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f", &p.move, &p.pivot.x, &p.pivot.y, &p.pivot.z, &p.axis.x, &p.axis.y, &p.axis.z, &p.slide.x, &p.slide.y, &p.slide.z, &p.base.x, &p.base.y, &p.base.z, &p.base.w, &p.phase, &p.period, &p.a0, &p.a1, &p.d0, &p.d1, &p.from, &p.to) != 22) return 1; p.axis = unit(p.axis); p.bound = 0; sites.back().parts.push_back(p); }
        else if (!strcmp(tag, "way")) { V a; if (fscanf(f, "%f %f %f", &a.x, &a.y, &a.z) != 3) return 1; sites.back().parts.back().way.push_back(a); }
        else if (!strcmp(tag, "shape")) { Shape s; if (fscanf(f, "%d %f %f %f %f %f %f %f %f %f %f", &s.kind, &s.a.x, &s.a.y, &s.a.z, &s.b.x, &s.b.y, &s.b.z, &s.r, &s.h, &s.hub, &s.gap) != 11) return 1; auto& p = sites.back().parts.back(); p.shapes.push_back(s); float e = s.kind == 0 ? max(len(s.a), len(s.b)) + s.r : s.kind == 1 ? len(V{fabsf(s.a.x) + s.b.x, fabsf(s.a.y) + s.b.y, fabsf(s.a.z) + s.b.z}) : hypotf(s.r, s.h); p.bound = max(p.bound, e); }
        else return 2;
    }
    fclose(f);
    for (auto& s : sites) { s.centre = at(s.s); for (auto& p : s.parts) { if (p.move == PATH) { p.wayS.push_back(0); for (size_t i = 0; i < p.way.size(); i++) p.wayS.push_back(p.wayS.back() + len(p.way[(i + 1) % p.way.size()] - p.way[i])); s.bound = max(s.bound, s.reach + 30); } else if (!p.shapes.empty()) s.bound = max(s.bound, len(p.pivot - s.centre) + p.bound + max(fabsf(p.d0), fabsf(p.d1)) * len(p.slide)); } }
    siteHits.assign(sites.size(), 0); siteCause.assign(sites.size(), vector<long>(CAUSES, 0)); int n = headliner >= 0 ? 6 : 5; vector<double> per(n, 0), fin(n, 0); const float speeds[] = {44, 47, 53}; long worst = 0; vector<long> hist(12, 0);
    for (int k = 0; k < races; k++) { playerV = speeds[k % 3]; auto o = race(); for (int i = 0; i < n; i++) { per[i] += o.bonks[i]; fin[i] += o.finish[i]; hist[min(11, o.bonks[i])]++; worst = max(worst, (long)o.bonks[i]); } }
    double total = 0; for (double p : per) total += p;
    printf("mean %.2f per rival and race |", total / races / n); for (int i = 0; i < n; i++) printf(" %s %.1f (%.0f s)", Roster[i == 5 ? 5 + headliner : i].name, per[i] / races, fin[i] / races); printf("\n  races with 0,1,2,... hits (%%):"); for (long h : hist) printf(" %.0f", 100.0 * h / races / n); printf("\n");
    for (size_t k = 0; k < sites.size(); k++) { printf("  %-16s s %5.0f  %5.2f a race |", sites[k].name.c_str(), sites[k].s, siteHits[k] / (double)races); for (int c = 0; c < CAUSES; c++) if (siteCause[k][c]) printf(" %s %.2f", CauseName[c], siteCause[k][c] / (double)races); printf("\n"); }
}
