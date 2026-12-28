"""The smallest complete track: it uses every feature of trackkit once and passes check(). Copy it to start a new one.
    ./run.sh example_track.py [--fast] [--fly]        (never installed by default)"""
import sys

import numpy as np

import trackkit as tk
from trackkit import mf

AS = sys.argv[sys.argv.index("--as") + 1] if "--as" in sys.argv else "example"            # --as tape-deck --install: try it in the game
t = tk.Track(AS, "EXAMPLE", song="tape_deck", bpm=140, tagline="every feature once", far=900)
pen = t.pen(0, 12, 0, heading=0)
pen.straight(260, 0).mark("bend").arc(90, 90, 6).straight(120, 4).mark("tube").arc(80, 100, -6).straight(160, -8).mark("tube_end")
pen.straight(60, 0).mark("helix").arc(62, -400, 46).mark("helix_end").straight(120, 6).mark("dive").straight(150, -75).mark("low")
pen.go(-420, 14, -260, heading=0, r=80, turns="rsr").mark("west").home(75)
t.line(pen)

# ---- air and light first
t.sky("#0b1024", "#3a2a4a", "#0a0a12", light=1.0, floor=0.05); t.fog("#2a2038", 0.0022); t.sun(220, 32, "#9db4ff", 0.75); t.ground_y = -40

# ---- materials: few, and mostly "paint"
wall = t.mat("wall", "rusted_metal", tile=5.0); wood = t.mat("wood", "wood_planks", tile=4.0); steel = t.mat("steel", "painted_metal", tile=3.0, color="#59616e"); glow = t.mat("glow", kind="glow"); haze = t.mat("haze", kind="beam")

# ---- a tube with a soft wall and lamps
a, b = t.s("tube"), t.s("tube_end"); t.radius(a - 30, b + 30, 10.5)
t.add(wall, t.loft(a, b, tk.circle(13, 16), inside=True)); t.add(steel, t.loft(a, b, tk.circle(13.6, 16)), tint=0.7); t.wall(a, b, r=12.2)
for s in np.arange(a + 14, b, 34):
    t.add(steel, t.put(tk.ring_pipe(12.8, 0.5, 32), s)); t.add(glow, t.put(mf.box(3.0, 0.25, 0.5), s, 0, 11.9), tint="#ffb84a"); t.lamp(t.off(s, 0, 11), "#ffb84a", level=0.9, at=11, reach=45)

# ---- ground and a skyline
g = mf.plane(1500, 1500, 40).move(0, -40, 60); t.add(wood, g, tint=0.8)
rng = np.random.default_rng(4)
for _ in range(110):
    p = t.off(rng.uniform(0, t.length), rng.choice([-1, 1]) * rng.uniform(38, 90), 0); h = rng.uniform(45, 115); m = mf.box(rng.uniform(10, 22), h, rng.uniform(10, 22)).rotate(0, rng.uniform(0, 90), 0).move(p[0], -40, p[2])
    if np.min(np.linalg.norm((t.P - m.center())[:, [0, 2]], axis=1)) > 34:
        t.add(wall, m, tint=rng.uniform(0.5, 1.0)); t.lamp(m.center() + [0, h / 2 + 3, 0], "#ff4a6a", level=0.5, at=10)
a, b = t.s("helix"), t.s("helix_end"); t.add(glow, t.loft(a, b, [(-9.4, -14.5), (-8.4, -14.5)], closed=False), tint="#2ee6ff", refine=False)

# ---- hazards on the beat
arm = lambda: [(steel, mf.beam((0, 0, 0), (0, -17, 0), 1.6)), (glow, mf.sphere(1.6, 10).move(0, -17, 0), "#ff3a2a")]  # noqa: E731
for k, s in enumerate((t.s("bend") + 60, t.s("helix") + 150, t.s("low") + 75, t.s("low") + 480, t.s("west") - 90)):
    s = t.gate_s()[int(np.searchsorted(t.gate_s(), s))] - 50; t.hazard("PENDULUM", s, t.part(arm(), "swing", s, 0, 16, a1=38, phase=k % 4, period=4, shapes=[tk.capsule((0, 0, 0), (0, -17, 0), 1.6)]), sound="hz_reel", reach=2.5)
for k, s in enumerate((t.s("tube") + 75, t.s("tube") + 250)):
    s = t.gate_s()[int(np.searchsorted(t.gate_s(), s))] - 50; hub = [(steel, tk.moved(mf.cylinder(2.0, 1.2, 14), 0, 0, -0.6, rx=90))] + [(wall, tk.moved(mf.box(1.4, 11, 1.0), 0, 0, 0, rz=q)) for q in (0, 120, 240)]
    t.hazard("HUB", s, t.part(hub, "spin", s, a1=22.5, shapes=[tk.box((0, 5.5, 0), (0.7, 5.5, 0.5))] + [tk.capsule((0, 0, 0), (12 * np.sin(np.radians(q)), 11 * np.cos(np.radians(q)), 0), 0.8) for q in (120, 240)]), reach=2)
for s in (t.length - 260,):
    s = t.gate_s()[int(np.searchsorted(t.gate_s(), s))] - 50; c = t.off(s, 0, 0); r = t.right(s); way = [c + r * x + np.array([0, y, 0]) for x, y in ((-90, 0), (90, 0), (90, 70), (-90, 70))]
    t.hazard("TRAM", s, [t.part([(steel, mf.box(4, 4, 11).move(0, -2, 0)), (glow, mf.box(3, 0.8, 0.3).move(0, 0, 5.6), "#fff0b0")], "path", path=way, world=True, d1=18, phase=-k * 0.8, shapes=[tk.box((0, 0, 0), (2, 2, 5.5))]) for k in range(3)], reach=3, cue="hz_train_horn", cue_beat=0)

# ---- scenery that moves, a wind, gold, pedals, moments
s = t.s("helix_end") + 30; t.mover(t.part([(steel, tk.ring_pipe(30, 1.2, 40)), (glow, tk.ring_pipe(26, 0.4, 40), "#ff2e97")], "turn", s, 0, 0, a1=15))
t.field("GUST", t.off(t.s("low") + 200, 0, 0), 40, push=(9, 0, 0), period=8, on=3)
mid = lambda k: float(t.gate_s()[k] + 50)  # noqa: E731
for k, lat, vert in ((4, 0, 0), (9, 14, 6), (13, -16, 5), (18, 12, 12), (22, -14, -3)):
    if abs(lat) > 0:
        t.gold(mid(k), lat, vert)
t.gold(mid(26), 13, 5)
for k in (2, 7, 14, 20, 27):
    t.pedals(mid(k) + 12)
t.warp(t.length - 170, 200); t.moment(t.s("tube"), "hz_gust", "INTO THE TUBE"); t.moment(t.s("dive"), "hz_gust", "DROP"); t.moment(t.s("helix_end"), "hz_wheel", "THROUGH THE WHEEL")
t.ring_art([(steel, tk.ring_pipe(15.8, 0.7, 40), 0.9), (glow, tk.ring_pipe(15.1, 0.16, 48, 5), "#16f8ff")])

if __name__ == "__main__":
    t.plan(); t.build(); t.check()
    if "--fly" in sys.argv:
        t.fly(16, W=640, H=400); t.overview(900, 640)
    if "--install" in sys.argv:
        t.install()
