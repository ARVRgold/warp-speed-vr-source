// The finishing pass, as in SkyjackRacers.Hazards.cs: a rival on its way to a gold ring still watches the hazards; when no line is
// clear at its speed it eases off and lets the hazard go by.
static bool goldOpen(Racer&, float, const Spot&) { return true; }
// Clear all the way from here to the ring (or past the hazard), moving over at 9 m/s as the rival will?
static bool goldClear(const Racer& r, float w, const Spot& g, int k) {
    float speed = max(r.speed, 12.f), d = wrap(g.s - w), far = wrap(sites[k].s + sites[k].reach - w); if (far > Length * .5f) far = 0; d = min(d, far);
    for (float along = 0; along <= d; along += 2) { float t = along / speed; if (!clearAt(off(w + along, toward(r.lat, g.lat, 9 * t), toward(r.vert, g.vert, 9 * t)), Craft + .5f, ClockNow + t)) return false; }
    return true;
}
static bool planNew(Racer& r, float w, int k, float ahead, float limit, float dt) {
    if (r.planSite != k) { r.planSite = k; r.planNext = 0; r.misread = Rand(0, 1) < r.mistakes; r.planLat = r.lat; r.planVert = r.vert; r.clear = true; r.planPace = 0; }
    if (!r.misread && (r.planNext -= dt) <= 0) {
        r.planNext = .25f; float now = max(r.speed, 12.f), pace = r.planPace > 0 ? r.planPace : now; r.clear = bestLine(w, pace, r.lat, r.vert, k, ahead, limit, r.planLat, r.planVert);
        { if (!r.clear) { r.planPace = 0; float a = r.planLat, b = r.planVert; for (float f : {1.f, .84f, .7f}) if (bestLine(w, now * f, r.lat, r.vert, k, ahead, limit, a, b)) { r.clear = true; r.planPace = f < 1 ? now * f : 0; r.planLat = a; r.planVert = b; break; } } }
    }
    return true;
}
