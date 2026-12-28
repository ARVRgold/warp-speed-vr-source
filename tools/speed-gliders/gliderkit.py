"""gliderkit: gliders in the ink and paint of the foes of THE PIT (tools/speed-pit/foekit), written as the files SpeedGliderModels.cs reads.

Glider space: meters, +Z nose, +Y up, +X right, origin = the point the rider hangs from, grips at (+-.36, -.30, .06), span +-1.45.
A glider is drawn wide open. Every piece hangs on a part ('Hub', 'RWing', ...); f.part() says how a part folds and moves (a "mover").
The movers are printed as a C# table by build_pit_gliders.py, so the game and the pictures here move the same way.
Files: <id>.bytes (parts), <id>-albedo.png 2048 (paint, chrome in alpha), <id>-mask.png 1024 (r primary tint, g accent tint, b heat, a always lit)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.dirname(HERE)
for q in ('speed-pit',): sys.path.insert(0, os.path.join(TOOLS, q))
from foekit import *                                                                                                               # noqa: F401,F403
import foekit as FK
import foekit_paint
from foekit_sdf import rot, look, spline                                                                                           # noqa: F401
from scipy.ndimage import distance_transform_edt
import struct

STAGE = '/home/you/ashfall/campaign/speed/v040/gliders/kits'
V3 = lambda *v: np.array(v, float)                                                                                                 # noqa: E731
GRIP, APEX, EYE = V3(.36, -.30, .06), V3(0, -.02, .18), V3(0, -.48 / .85, .15 / .85)
PRIMARY, ACCENT = 'primary', 'accent'                                                                                              # "colors" the game replaces by the team's
NEUTRAL, NSHADE, NHI = '#d2d2d2', '#6f6790', '#ffffff'


class Paint(Texels):
    """Texels that also know the game's mask: tint 1, tint 2, heat, always lit."""
    def coats(self):
        super().coats(); self.m = np.zeros((self.n, 2)); self.heat = np.zeros(self.n); self.lit = np.zeros(self.n)
        for i, z in enumerate(self.names):
            c = self.foe.coat_of(z); k = getattr(c, 'tint', None)
            if k is not None: self.m[self.zone == i, k] = 1
        # what looks down is what the rider sees all the time: a second light from below instead of a shadow
        self.lam = self.lam + np.maximum(np.clip(-self.N[:, 1], 0, 1), np.clip(self.N @ V3(0, -.6, -.8), 0, 1)) * .95

    def fill(self, m, color):
        m = np.asarray(m, float)
        if isinstance(color, str) and color in (PRIMARY, ACCENT):
            k = 0 if color == PRIMARY else 1; self.rgb += (rgb(NEUTRAL) - self.rgb) * m[:, None]; self.m *= (1 - m)[:, None]; self.m[:, k] = np.maximum(self.m[:, k], m); return m
        if np.ndim(color) < 2: self.m *= (1 - m)[:, None]                                                                          # a drawn color is no team color; a changed copy of what is there keeps it
        self.rgb += (rgb(color) - self.rgb) * m[:, None]; return m

    def decal(self, *a, **k):
        was = self.rgb.copy(); m = super().decal(*a, **k); self.m *= (1 - np.clip(np.abs(self.rgb - was).max(1) * 6, 0, 1))[:, None]; return m

    def hot(self, m): self.heat = np.maximum(self.heat, np.asarray(m, float)); return m
    def light(self, m, color=None):
        if color is not None: self.fill(m, color)
        self.lit = np.maximum(self.lit, np.asarray(m, float)); return m


class Glider(Foe):
    def __init__(self, id, title, primary, accent, pen=.0042, tex=2048, hull=.0058, pitch=6.5, pump=(0, 0, 1)):
        super().__init__(id, title, '', floor=0, size=1.5, tex=tex, pen=pen, accent=accent, pitch=pitch); self.hull, self.primary, self.accent2, self.pump, self.where = hull, primary, accent, pump, os.path.join(STAGE, id); self.movers, self.spots = [], []; self.bone('root', None, (0, 0, 0)); self.bone('Hub', 'root', (0, 0, 0))

    # ---- parts and how they move
    def part(self, name, at, parent='Hub', fold=((0, 0, 1), 0), slide=(0, 0, 0), window=(0, 1), slow=False, style='glide', squash=None, frame=None, axis=(0, 0, 1), bank=0., gauge=0., rush=0., warp=0., wag=0., rate=1., phase=0., spin=None, breathe=0., mirror=False):
        """at = hinge. fold = (axis, degrees) when closed; slide = meters it moves when closed; window = share of the opening in which it moves; slow = on the
        slow clock (one second, for the show) instead of the launch; style glide, snap, slam; squash = scale when closed, in the part's own frame.
        Alive about `axis`, in degrees: bank (per degree the glider leans), gauge (over the whole range of speed), rush (speeding up +1, braking -1), warp, wag (waving; rate, phase).
        spin = (axis, share of the common wheel). frame = own axes (columns) of a part whose mesh is kept in them, needed for squash and breathe.
        mirror: 'RWing' makes 'LWing' too."""
        f = lambda v: [round(float(x), 5) for x in v]                                                                               # noqa: E731
        m = dict(name=name, parent=parent, at=f(at), foldAxis=f(fold[0]), fold=float(fold[1]), slide=f(slide), window=f(window), slow=slow, style=style, squash=f(squash or (1, 1, 1)), frame=None if frame is None else np.asarray(frame, float).tolist(), axis=f(axis), bank=bank, gauge=gauge, rush=rush, warp=warp, wag=wag, rate=rate, phase=phase, spin=None if spin is None else [f(spin[0]), float(spin[1])], breathe=breathe, side=1)
        self.movers.append(m); self.bone(name, 'root', at)
        if mirror:
            assert name[0] == 'R'; g = lambda v: [v[0], -v[1], -v[2]]; w = dict(m, name='L' + name[1:], parent='L' + parent[1:] if parent[0] == 'R' else parent, at=[-m['at'][0]] + m['at'][1:], foldAxis=g(m['foldAxis']), slide=[-m['slide'][0]] + m['slide'][1:], axis=g(m['axis']), side=-1, phase=phase + .7)
            if frame is not None: S = np.diag([-1., 1, 1]); w['frame'] = (S @ np.asarray(frame, float) @ S).tolist()
            if spin is not None: w['spin'] = [g(m['spin'][0]), m['spin'][1]]
            self.movers.append(w); self.bone(w['name'], 'root', w['at'])
        return name

    def _other(self, b): n = {'R': 'L', 'L': 'R'}.get(b[0], b[0]) + b[1:]; return n if n in self.sk.names else b

    def add(self, name, mesh, zone, weights='Hub', whip=None, pump=None, **kw):
        """whip = f(V) -> (weight 0..1, phase 0..1): flutters in the wind; pump = f(V) -> 0..1: jumps with the beat (a loudspeaker's cone)."""
        p = super().add(name, mesh, zone, weights, **kw); p.whip, p.pump = whip, pump; assert np.isfinite(p.mesh.V).all() and np.abs(p.mesh.V).max() < 4, 'broken shape: ' + name; return p

    def sculpt(self, name, S, **kw): p = super().sculpt(name, S, **kw); p.whip = p.pump = None; return p
    def _copy(self, p, new, f, flip): q = super()._copy(p, new, f, flip); q.whip, q.pump = p.whip, p.pump; return q

    def twin(self, *names):
        """The left side from the right one: 'panelR' -> 'panelL', same texels."""
        for n in names: assert n[-1] == 'R', n; self._copy(self.get(n), n[:-1] + 'L', lambda m: m.flip(), True)

    def coat(self, zone, color, tint=None, **kw):
        """tint 0 or 1: the zone takes the first or second team color; color then only names it."""
        if tint is not None: kw = dict(dict(shade=NSHADE, hi=NHI), **kw); color = NEUTRAL
        kw['grime'] = 0; c = super().coat(zone, color, **kw); c.tint = tint; return c                                       # grime of the kit is floor dirt: nothing here stands on a floor

    # ---- paint
    def ao(self, P, N, rays=64, reach=.10): return super().ao(P, N, rays, reach)                                                     # wings half a meter apart do not darken each other

    def _paint(self, ss_):
        t = self._t = Paint(self, self.tex, ss_); self.say('texels', t.n, 'zones', len(self.zonelist)); t.coats()
        for fn in self._under: fn(t); t.flush()
        t.shade()
        for fn in self._over: fn(t); t.flush()
        for e in self.eyes: FK._paint_eye(t, *e)
        t.inkwork(); t.wear(); im = t.image(); hi = np.clip((t.rgb.min(1) - rgb(NEUTRAL)[0]) / (1 - rgb(NEUTRAL)[0]), 0, 1); m = t.m * (1 - .6 * hi)[:, None]                 # highlights on team colors stay whitish
        keep = t.rgb, t.shine; t.rgb = np.stack([m[:, 0], m[:, 1], t.heat * (1 - t.inkm)], 1); t.shine = np.maximum(t.par('glow'), t.lit) * (1 - t.inkm); mask = t.image(); t.rgb, t.shine = keep; self.used = t.used; return im, mask

    def build(self, draft=False):
        os.makedirs(self.where, exist_ok=True)
        if draft: self.tex //= 2; self.pen *= 1.3
        self._geometry(); self.say('geometry', sum(len(p.F) for p in self.parts), 'triangles, most in:', ' '.join('%s %d' % (p.name, len(p.F)) for p in sorted(self.parts, key=lambda p: -len(p.F))[:12])); self._atlas(); self._scene(); im, mask = self._paint(1); self.say('paint, %.0f texels per meter, use %.0f %%' % (self.geo['ppm'], self.used * 100)); self.export(im, mask); return self

    # ---- the files
    def names(self): return ['Hub'] + [m['name'] for m in self.movers]

    def export(self, im, mask):
        W = self.tex; busy = np.zeros((W, W), bool); tri = np.full((W, W), -1, np.int32); foekit_paint._raster(self.geo['uvp'], self.geo['F'], W, W, tri, np.zeros((W, W, 3), np.float32)); busy[tri >= 0] = True; busy[[0, -1]] = True; busy[:, [0, -1]] = True
        d = distance_transform_edt(~busy); iy, ix = np.unravel_index(int(np.argmax(d)), d.shape); assert d[iy, ix] > 5, 'no free place for the ink'; k = int(min(d[iy, ix] - 1, 12)); row = W - 1 - iy; im, mask = im.copy(), mask.copy(); im[row - k:row + k + 1, ix - k:ix + k + 1] = [14, 10, 20, 0]; mask[row - k:row + k + 1, ix - k:ix + k + 1] = 0; ink = ((ix + .5) / W, (iy + .5) / W)
        out = {n: [] for n in self.names()}; shell = 0; mv = {m['name']: m for m in self.movers}
        for p in self.parts:
            i = int(p.B[0, np.argmax(p.W[0])]); b = self.sk.names[i]; s = p.share or p; flip = p.share is not None and p.flip; F = s.ix[:, ::-1] if flip else s.ix; Q = p.V * ((-1, 1, 1) if flip else (1, 1, 1)); w = np.zeros((len(p.V), 3))
            if p.whip is not None: a = p.whip(Q); w[:, 0] = np.clip(a[0], 0, 1); w[:, 1] = np.clip(a[1], 0, 1)
            if p.pump is not None: w[:, 2] = np.clip(p.pump(Q), 0, 1)
            c = (w * 255 + .5).astype(np.uint32); c = c[:, 0] | c[:, 1] << 8 | c[:, 2] << 16 | np.uint32(255) << 24; out[b].append((p.V[s.vm], p.N[s.vm], s.uvp / W, c[s.vm], F)); h = self.hull * p.line
            if h > 0: out[b].append((p.V + p.N * h, p.N, np.tile(ink, (len(p.V), 1)), c, p.F[:, ::-1])); shell += len(p.F)
        parts = []
        for n in self.names():
            assert out[n], 'nothing hangs on ' + n; o = np.cumsum([0] + [len(q[0]) for q in out[n]]); V, N, UV, C = (np.concatenate([q[j] for q in out[n]]) for j in range(4)); F = np.concatenate([q[4] + j for q, j in zip(out[n], o)]); m = mv.get(n)
            if m and m['frame'] is not None: R = np.array(m['frame']); V, N = (V - np.array(m['at'])) @ R, N @ R
            parts.append((n, V, N, np.clip(UV, 0, 1), C, F))
        write_bytes(os.path.join(self.where, self.id + '.bytes'), parts); Image.fromarray(im, 'RGBA').save(self._f('albedo'), compress_level=7); h = np.round(mask.reshape(W // 2, 2, W // 2, 2, 4).astype(np.float32).mean((1, 3))).astype(np.uint8); Image.fromarray(h, 'RGBA').save(self._f('mask'), compress_level=7)
        q = sorted(((len(p.F) * (2 if self.hull * p.line > 0 else 1), p.name) for p in self.parts), reverse=True); self.say('dearest:', ' '.join('%s %d' % (b, a) for a, b in q if b[-1] != 'L')[:700])
        with open(os.path.join(self.where, self.id + '.json'), 'w') as g: json.dump(dict(id=self.id, title=self.title, primary=self.primary, accent=self.accent2, pump=list(self.pump), movers=self.movers), g, indent=1)
        P = np.concatenate([q[1] for q in parts if not (q[0] in mv and mv[q[0]]['frame'] is not None)]); self.say('files: %d triangles, %d of them ink shell, %d vertices; %s; x %.2f y %.2f..%.2f z %.2f..%.2f' % (sum(len(q[5]) for q in parts), shell, sum(len(q[1]) for q in parts), ' '.join('%s %d' % (q[0], len(q[5])) for q in parts), P[:, 0].max(), P[:, 1].min(), P[:, 1].max(), P[:, 2].min(), P[:, 2].max()))

    def _f(self, c): return os.path.join(self.where, '%s-%s.png' % (self.id, c))


def write_bytes(path, parts):
    """The skinbin of the gliders (see speed-models/glider_kit.py): magic, 2, count; per part name, 0, counts, 52-byte vertices, int indices."""
    nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)                                                 # noqa: E731
    with open(path, 'wb') as f:
        f.write(struct.pack('<iii', 0x53363252, 2, len(parts)))
        for name, P, N, Q, C, T in parts:
            assert len(name) <= 16 and len(P) < 65535; t = np.cross(N, [0, 0, 1.]); t = nrm(np.where(np.linalg.norm(t, axis=1, keepdims=True) < 1e-3, [1., 0, 0], t)); f.write(struct.pack('<i', len(name)) + name.encode() + struct.pack('<iii', 0, len(P), T.size)); v = np.zeros(len(P), np.dtype([('a', '<f4', 12), ('c', '<u4')])); v['a'] = np.concatenate([P, nrm(N), t, np.ones((len(P), 1)), Q], 1); v['c'] = C; f.write(v.tobytes()); f.write(T.astype('<i4').ravel().tobytes())


def read_bytes(path):
    d = open(path, 'rb').read(); assert struct.unpack_from('<ii', d) == (0x53363252, 2); n = struct.unpack_from('<i', d, 8)[0]; o = 12; out = {}
    for _ in range(n):
        k = struct.unpack_from('<i', d, o)[0]; name = d[o + 4:o + 4 + k].decode(); o += 4 + k; z, nv, ni = struct.unpack_from('<iii', d, o); o += 12; v = np.frombuffer(d, np.dtype([('a', '<f4', 12), ('c', '<u4')]), nv, o); o += 52 * nv; t = np.frombuffer(d, '<i4', ni, o).reshape(-1, 3); o += 4 * ni; out[name] = (v['a'][:, :3], v['a'][:, 3:6], v['a'][:, 10:12], v['c'], t)
    assert o == len(d); return out


# ------------------------------------------------------------------------------------------------ pieces all of them need
def bar(f, strut, grip, r=.0135, apex=APEX, sag=0., line=.55, wrap=None):
    """The rider's bar: two struts from the apex, a cross tube, thick where the hands close. Places are the same on every glider."""
    a, g = np.asarray(apex, float), GRIP
    f.add('strutR', pipe([a + V3(.015, 0, 0), (a + g) / 2 + V3(.02, -.01, 0), g + V3(.012, .006, 0)], r, 5, 4), strut, line=line, dens=.8); f.twin('strutR')
    f.add('cross', pipe([(-g[0] - .03, g[1], g[2]), (0, g[1] - sag, g[2]), (g[0] + .03, g[1], g[2])], r, 5, 3), strut, line=line, dens=.8)
    f.add('gripR', turned([(0, -.075), (r * 1.9, -.070), (r * 1.62, -.050), (r * 1.62, .050), (r * 1.9, .070), (0, .075)], 8, edge=75).at((.280, g[1] - sag * .08, g[2]), R=look((1, 0, 0))), grip, line=line, dens=1.1); f.twin('gripR')


def speaker(r, depth=None, n=16, dome=.34, basket=True, zones=('rim', 'surround', 'cone', 'cap', 'steel')):
    """A loudspeaker that looks along +Y; origin in the middle of its rim. zones: ring, rubber, cone, dust cap, basket behind."""
    d = depth or r * .55; rim, sur, con, cap, bas = zones
    q = [(0, -d * 1.5), (r * .42, -d * 1.5), (r * .46, -d * .95), (r * .90, -d * .30), (r, -r * .10), (r, r * .06), (r * .90, r * .09), (r * .84, r * .02), (r * .74, r * .055), (r * .66, -r * .02), (r * dome, -d * .52), (r * dome * .72, -d * .52 + r * .13), (0, -d * .52 + r * .19)]
    z = [bas, bas, bas, bas, rim, rim, rim, sur, sur, con, cap, cap]
    if not basket: q = [(0, -d * .9)] + q[4:]; z = [bas] + z[4:]
    return turned(q, n, zones=z, edge=40)


def pumped(at, axis, r, full=.70):
    """Pump weights of a speaker built with speaker(): nothing at the rim, all at the cone."""
    a, d = np.asarray(at, float), np.asarray(axis, float); d = d / np.linalg.norm(d)
    def g(V): q = V - a; h = q @ d; s = np.linalg.norm(q - h[:, None] * d, axis=1); return ss(r * .80, r * full, s) * (h > -r * .62)
    return g


def whipped(start, along, length, phase=0., power=1.):
    """Whip weights for something that hangs at `start` and streams along a direction."""
    a, d = np.asarray(start, float), np.asarray(along, float); d = d / np.linalg.norm(d)
    def g(V): u = np.clip(((V - a) @ d) / length, 0, 1); return u ** power, (u * .8 + phase) % 1.
    return g
