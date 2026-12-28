"""outfitkit: playable characters (PlayableR23/Appearance kits) with the tools of the foes of THE PIT (tools/speed-pit/foekit).

A character is drawn in podium space: meters, y up, front +Z, his right +X, feet at 0, eyes at 1.68, arms held away from the body so that no
shadow of an arm is printed on the coat. Every piece hangs on one of the 14 rigid parts, which are the bones here:
    Jacket ChestPlate Belt AvatarHead  UpperArmL ForearmL ThighL ShinL BootL  (and ..R)
The export turns each piece into its part's own space, adds the ink line as a turned-out shell (outfits have no ink pass in the game) and
writes <id>.meshbin, the five body maps, the glove maps and <id>.json. What the game expects of a kit is noted at the checks."""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.dirname(HERE)
for q in ('speed-models', 'speed-pit'): sys.path.insert(0, os.path.join(TOOLS, q))
from foekit import *                                                                                                               # noqa: F401,F403
import foekit as FK
import boss_kit as BK
import punk_kitlib as KL
from foekit_sdf import rot                                                                                                         # noqa: F401
from scipy.ndimage import distance_transform_edt

STAGE = '/home/you/ashfall/campaign/speed/v040/characters/kits'
V3 = lambda *v: np.array(v, float)                                                                                                 # noqa: E731
KIT = ['Jacket', 'ChestPlate', 'Belt', 'AvatarHead'] + [p + s for p in ('UpperArm', 'Forearm', 'Thigh', 'Shin', 'Boot') for s in 'LR']
SPAN = dict(UpperArm=(-.58, .55), Forearm=(-.52, .48), Thigh=(-.54, .53), Shin=(-.52, .49))
label = lambda b: b[-1] + b[:-1] if b[:-1] in ('UpperArm', 'Forearm', 'Thigh', 'Shin', 'Boot') else b                               # noqa: E731
ELBOW, WRIST = V3(.375, 1.315, 0), V3(.525, 1.125, 0)


def frames():
    """bone -> (at, R, scale) of the drawing pose."""
    ends = {s + p: np.array([[0, SPAN[p][0], 0], [0, SPAN[p][1], 0]], float) for s in 'LR' for p in SPAN}
    xf = BK.poses(ends, {s: (ELBOW * (s, 1, 1), WRIST * (s, 1, 1)) for s in (-1, 1)}); xf['AvatarHead'] = (np.zeros(3), np.eye(3), np.ones(3)); return {b: xf[label(b)] for b in KIT}


FRAME = frames()


class Seg:
    """A limb as a straight piece: s = 0 at its upper joint, 1 at its lower one, x and z in meters across it."""
    def __init__(self, bone): self.bone = bone; self.at, self.R, self.k = FRAME[bone]; self.a, self.b = SPAN[bone[:-1]]; self.L = (self.b - self.a) * self.k[1]
    def p(self, s, x=0., z=0.): return self.at + self.R @ V3(x, (self.a + (self.b - self.a) * s) * self.k[1], z)
    def mesh(self, m): return m.at(self.p(0), R=self.R)                                                                            # a Mesh or Shape drawn with y = meters down the limb
    def of(self, P): q = (np.asarray(P) - self.p(0)) @ self.R; return q[..., 1] / self.L, np.arctan2(q[..., 0], -q[..., 2]), np.hypot(q[..., 0], q[..., 2])     # s, angle (0 = front, + = his right), radius


class Outfit(Foe):
    def __init__(self, id, title, index, accent, pen=.0046, tex=1024, hull=.0062, energy=2.4, pitch=6.):
        super().__init__(id, title, '', floor=0, size=1.75, tex=tex, pen=pen, accent=accent, pitch=pitch); self.index, self.hull, self.energy, self.where = index, hull, energy, os.path.join(STAGE, id); self.seg = {b: Seg(b) for b in KIT if b[:-1] in SPAN}; self.glowing, self.tubes = [], set(); self.bone('root', None, (0, 0, 0))
        for b in KIT: self.bone(b, 'root', FRAME[b][0])

    def glow(self, fn): self.glowing.append(fn); return fn                                                                          # decorator: fn(t) -> 0..1 per texel, lights by itself

    def sleeve(self, name, bone, prof, zone, n=16, line=1., shape=None, zones=None, dens=1.3, **kw):
        """A limb turned round its axis; prof = (s, radius) between the joints. The ends are closed and round, as the game's joint bands need them."""
        g = self.seg[bone]; pr = [(s * g.L, r) for s, r in prof]; r0, r1 = pr[0][1], pr[-1][1]; q = [(0, 0), (r0 * .62, .003), (r0 * .90, .010)] + [(r, max(y, .022) if i == 0 else min(y, g.L - .022) if i == len(pr) - 1 else y) for i, (y, r) in enumerate(pr)] + [(r1 * .90, g.L - .010), (r1 * .62, g.L - .003), (0, g.L)]
        if bone[:-1] in ('Thigh', 'Shin'):                                                                                             # legs are set from joint to joint by the game: 3 cm more, round, so a bent knee stays closed
            kw.setdefault('contact', 0); e, L = .030, g.L; q[0], q[1], q[2] = (0, -e), (r0 * .60, -e * .88), (r0 * .90, -e * .42); q[-1], q[-2], q[-3] = (0, L + e), (r1 * .60, L + e * .88), (r1 * .90, L + e * .42)
        z = None if zones is None else [zones[0]] * 3 + list(zones) + [zones[-1]] * 3; m = turned(q, n, edge=75, shape=shape, zones=z); self.tubes |= {name, name[:-1] + 'R'} if bone[:-1] in ('UpperArm', 'Forearm') else set(); return self.add(name, g.mesh(m), zone, bone, line=line, dens=dens, **kw)

    def add(self, name, mesh, zone, weights, **kw):
        p = super().add(name, mesh, zone, weights, **kw); assert np.isfinite(p.mesh.V).all() and np.abs(p.mesh.V).max() < 3, 'broken shape: ' + name; return p                  # the packer never returns from such points

    def part_of(self, p):
        i = int(p.B[0, np.argmax(p.W[0])])
        while self.sk.names[i] not in KIT: i = self.sk.parent[i]
        return self.sk.names[i]

    def lid(self, S, zone, y=1.428):
        """The wearer sees nothing of the jacket above y 1.435 and would look down into the black inside of the ink: this closes the collar for him. Nobody else sees it."""
        q = []
        for a in np.arange(20) / 20 * TAU: d = V3(np.sin(a), 0, np.cos(a)); p = np.asarray(S.ray(V3(0, y, 0) + d * .5, -d)[0]); q.append((p[0] * .97, -p[2] * .97))
        m = plate(q[::-1], .008, .002).at((0, y, 0), R=rot((-90, 0, 0))); m.lines = []                                                    # its edges would draw ink on the sleeves beside it
        return self.add('lid', m, zone, 'Jacket', line=0., contact=0., dens=.8)

    # ---- the arms swing: nothing they hide in the drawing pose may be dark on the body, and nothing the body hides dark on them
    def _swing(self, p):
        if p.name == 'lid': return 'lid'
        b = self.part_of(p); return b[:-1] if b[:-1] in ('UpperArm', 'Forearm') else ''

    def upright(self, p, V, N):
        """The game fills shoulder and elbow with a band that wears the last quarter of the sleeve, mirrored: round ends that face down or up would make it a gray ring. There the sleeve counts as a straight tube."""
        if p.name not in self.tubes: return N
        g = self.seg[self.part_of(p)]; a, _, r = g.of(V); axis = g.R[:, 1]; k = np.maximum(ss(.30, .16, a), ss(.70, .84, a)) * ss(.004, .012, r); N = N - axis * ((N @ axis) * k)[:, None]; return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)

    def texel_ao(self, t):
        for i, p in enumerate(self.uniq):
            m = t.part == i
            if p.name in self.tubes and m.any(): t.N[m] = self.upright(p, t.P[m], t.N[m])
        part = np.array([self._swing(p) for p in self.uniq])[t.part]; whole, o = self.parts, np.ones(t.n)
        try:
            for g in ('', 'UpperArm', 'Forearm', 'lid'): self.parts = [p for p in whole if self._swing(p) == g]; self._scene(); m = part == g; o[m] = super().texel_ao(t)[m]
        finally: self.parts = whole; self._scene()
        return o

    def _atlas(self):
        """A hard edge of the body that only touches a sleeve in the drawing pose leaves no ink on it (the pot lid's rim made two specks on SOUS SHARK's sleeves)."""
        super()._atlas(); e = self.geo['edges']; arms = [p for p in self.uniq if self._swing(p) in ('UpperArm', 'Forearm') and p.mesh is not None]; rest = [q for p in self.uniq if p.mesh is not None and self._swing(p) == '' for q in p.mesh.lines]
        if not arms or not rest or not len(e): return
        from scipy.spatial import cKDTree
        rng = np.random.default_rng(1); skin = []
        for p in arms: r = rng.random((len(p.F), 40, 2)); k = np.sqrt(r[..., :1]); T = p.V[p.F]; skin.append((T[:, None, 0] * (1 - k) + T[:, None, 1] * k * (1 - r[..., 1:]) + T[:, None, 2] * k * r[..., 1:]).reshape(-1, 3))
        q = np.concatenate([FK._dense(x, self.pen * .35) for x in rest]); d, _ = cKDTree(np.concatenate(skin)).query(q, workers=4); q = q[d < self.pen * 1.6]
        if len(q): d, _ = cKDTree(q).query(e[:, :3], workers=4); self.geo['edges'] = e[d > 1e-9]; self.say('left', len(q), 'edge points of the body off the sleeves')

    def contact_points(self):
        whole, uniq, got = self.parts, self.uniq, {}
        try:
            for g in ('', 'UpperArm', 'Forearm', 'lid'): self.parts = [p for p in whole if self._swing(p) == g]; self.uniq = [p for p in uniq if self._swing(p) == g]; got.update(zip(map(id, self.uniq), super().contact_points()))
        finally: self.parts, self.uniq = whole, uniq
        return [got[id(p)] for p in uniq]

    # ---- paint with the channels the game's outfit material reads
    def _paint(self, ss_):
        t = self._t = Texels(self, self.tex, ss_); t.hot = np.zeros(t.n); self.say('texels', t.n, 'zones', len(self.zonelist)); t.coats()
        for fn in self._under: fn(t); t.flush()
        t.shade()
        for fn in self._over: fn(t); t.flush()
        for e in self.eyes: FK._paint_eye(t, *e)
        t.inkwork(); t.wear(); g = np.maximum(t.par('glow'), t.hot)                                                                      # t.hot: 0..1 per texel, set by the drawings: burns by itself
        for fn in self.glowing: g = np.maximum(g, fn(t))
        im = t.image(); keep = t.rgb, t.shine; t.rgb = np.repeat((g * (1 - t.inkm))[:, None], 3, 1); t.shine = t.occ; aux = t.image(); t.rgb, t.shine = keep; self.used = t.used; return im, aux[..., 0], aux[..., 3]

    def build(self, draft=False):
        os.makedirs(self.where, exist_ok=True)
        if draft: self.tex //= 2; self.pen *= 1.3
        self._geometry(); self.say('geometry', sum(len(p.F) for p in self.parts), 'triangles, most in:', ' '.join('%s %d' % (p.name, len(p.F)) for p in sorted(self.parts, key=lambda p: -len(p.F))[:12])); self._atlas(); self._scene(); im, glow, occ = self._paint(1 if draft else 2); self.say('paint, %.0f texels per meter, use %.0f %%' % (self.geo['ppm'], self.used * 100)); self.export(im, glow, occ); return self

    # ---- the files
    def export(self, im, glow, occ):
        W = self.tex; mask = np.zeros((W, W), bool); q = self.geo['uvp']; import foekit_paint; tri = np.full((W, W), -1, np.int32); foekit_paint._raster(q, self.geo['F'], W, W, tri, np.zeros((W, W, 3), np.float32)); mask[tri >= 0] = True; mask[[0, -1]] = True; mask[:, [0, -1]] = True; d = distance_transform_edt(~mask); iy, ix = np.unravel_index(int(np.argmax(d)), d.shape); assert d[iy, ix] > 3, 'no free place for the ink texel'
        k = int(min(d[iy, ix] - 1, 6)); row = W - 1 - iy; im = im.copy(); im[row - k:row + k + 1, ix - k:ix + k + 1] = [14, 10, 20, 0]; glow = glow.copy(); glow[row - k:row + k + 1, ix - k:ix + k + 1] = 0; ink = ((ix + .5) / W, (iy + .5) / W); out = {b: [] for b in KIT}; shell = 0
        for p in self.parts:
            b = self.part_of(p); s = p.share or p; F = s.ix[:, ::-1] if p.share is not None and p.flip else s.ix; V, N = p.V[s.vm], self.upright(p, p.V, p.N)[s.vm]; out[b].append((V, N, s.uvp / W, F)); w = self.hull * p.line
            if w <= 0 or b[:-1] == 'UpperArm' and p.name in self.tubes: continue                                                     # the shoulder's band mirrors more than half of the upper sleeve: ink around it would come out as a black patch beside the neck
            V, N, F = p.V, p.N, p.F; w = np.full(len(V), w)
            if b[:-1] in ('UpperArm', 'Forearm'):                                                                                 # the ends of the sleeves stay bare: the game measures and unrolls them for its joint bands
                a = self.seg[b].of(V)[0]; w *= ss(.265, .34, a) * ss(.735, .66, a); F = F[((a > .26) & (a < .74))[F].all(1)]
                if not len(F): continue
            u, i = np.unique(F, return_inverse=True); out[b].append((V[u] + N[u] * w[u][:, None], N[u], np.tile(ink, (len(u), 1)), i.reshape(-1, 3)[:, ::-1])); shell += len(F)
        parts = []
        for name in KL.PART_ORDER:
            b = name if name in KIT else name[1:] + name[0]; at, R, k = FRAME[b]; assert out[b], 'nothing hangs on ' + b; o = np.cumsum([0] + [len(q[0]) for q in out[b]]); V = np.concatenate([q[0] for q in out[b]]); N = np.concatenate([q[1] for q in out[b]]); UV = np.concatenate([q[2] for q in out[b]]); F = np.concatenate([q[3] + j for q, j in zip(out[b], o)])
            L = ((V - at) @ R) / k; n = (N @ R) * k; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); parts.append((name, L, n, np.clip(UV, 0, 1), F.ravel(), 0))
        KL.write_meshbin(os.path.join(self.where, self.id + '.meshbin'), parts); f = lambda c: os.path.join(self.where, '%s-body-%s.png' % (self.id, c)); one = np.full((W, W, 1), 255, np.uint8)                  # noqa: E731
        half = lambda a, k: np.asarray(Image.fromarray(a).resize((W // k, W // k), Image.BOX)); rgba = lambda a: Image.fromarray(a, 'RGBA')                                                   # noqa: E731
        rgba(np.concatenate([calm(im[..., :3]), one], -1)).save(f('baseColor'), optimize=True); e = half((im[..., :3] * (glow[..., None] / 255.)).astype(np.uint8), 2); rgba(np.concatenate([e, one[::2, ::2]], -1)).save(f('emission'), optimize=True)
        sh = half(im[..., 3], 2).astype(float) / 255; z = np.zeros_like(sh); rgba((np.stack([z, z, z, .12 + .62 * sh], -1) * 255).astype(np.uint8)).save(f('metallic'), optimize=True); oc = half(occ, 4).astype(float) / 255; z = np.zeros_like(oc); rgba((np.stack([z, .45 + .55 * oc, z, z + 1], -1) * 255).astype(np.uint8)).save(f('occlusion'), optimize=True)
        rgba(np.tile(np.array([128, 128, 255, 255], np.uint8), (32, 32, 1))).save(f('normal'), optimize=True); m = manifest(self.id, self.title, self.index, self.energy)
        with open(os.path.join(self.where, self.id + '.json'), 'w') as h: json.dump(m, h, indent=1)
        self.say('kit: %d triangles, %d of them ink shell, %d vertices' % (sum(len(p[4]) // 3 for p in parts), shell, sum(len(p[1]) for p in parts)))


def calm(im, knee=.45, slope=.72):
    """Bright tones closer together, hue kept: the podium in the menu is more than twice as bright as a match and would burn them out."""
    a = np.asarray(im, float) / 255; v = a.max(-1, keepdims=True); return np.clip(np.round(a * np.where(v > knee, (knee + (v - knee) * slope) / np.maximum(v, 1e-6), 1.) * 255), 0, 255).astype(np.uint8)


def manifest(kit, title, index, energy):
    import build_punk_characters as PB
    return PB.manifest(kit, dict(label=title.title(), sourceIndex=index, energy=energy))


# ------------------------------------------------------------------------------------------------ pieces most characters need
def lathe_part(prof, at, n=16, deg=None, R=None, **kw): return turned(prof, n, deg=deg, R=R, **kw).at(at) if deg is not None or R is not None else turned(prof, n, **kw).at(at)


def studs(points, normals, r=.010, h=.012, n=5, sides=5):
    """Pyramid studs standing on points: identical pieces, painted once."""
    return same([turned([(0, -r * .4), (r, -r * .4), (r, r * .15), (0, h)], sides).at(p, R=look(nr)) for p, nr in zip(points, normals)])


def spikes(points, normals, r=.012, h=.045, sides=6): return same([turned([(0, -r * .6), (r, -r * .6), (r * .92, h * .12), (0, h)], sides).at(p, R=look(nr)) for p, nr in zip(points, normals)])


def torso(res=.0095, zone='coat', w=1., belly=0., bone='Jacket', low=.865):
    """Shoulders, chest and waist of a grown person; w = girth, belly = meters it sticks out."""
    S = Sculpt(res=res, zone=zone, bone=bone); S.add(ell((0, 1.335, -.002), (.190 * w, .150, .122 * w))).add(cone((-.145, 1.420, -.004), (.145, 1.420, -.004), .066, .066), .05).add(ell((0, 1.13, .002 + belly * .55), (.163 * w, .20, .118 * w + belly * .5)), .08).add(ell((0, .965, .002 + belly * .3), (.172 * w, .125, .122 * w + belly * .4)), .06).add(cone((0, 1.42, -.012), (0, 1.480, -.012), .088, .076), .03); return S.keep(plane((0, -1, 0), -low), .006)


def pelvis(res=.0095, zone='pants', w=1.): S = Sculpt(res=res, zone=zone, bone='Belt'); return S.add(ell((0, .895, 0), (.166 * w, .090, .122 * w))).add(cone((-.085, .86, 0), (-.105, .83, .0), .082, .080), .04).add(cone((.085, .86, 0), (.105, .83, .0), .082, .080), .04)


def leg(f, zone='pants', th=(.088, .096, .090, .078), sh=(.076, .080, .072, .066), shape=None, n=16, **kw):
    """Trouser legs, left side; mirror them (or draw the right one differently)."""
    f.sleeve('thighL', 'ThighL', list(zip((.0, .30, .68, 1.), th)), zone, n, shape=shape, dens=1., **kw); f.sleeve('shinL', 'ShinL', list(zip((.0, .28, .65, 1.), sh)), zone, n, shape=shape, dens=1., **kw)


def ember(t, on, heat, edge=0., wide=.035, coal='#2b1a22', hot='#ff6a14', core='#ffe27a'):
    """Burnt cloth: coal where heat (0..1 field) passes the edge, a glowing rim round it."""
    m = np.asarray(on, float); k = ss(edge, edge + .01, heat); r = ss(edge - wide, edge - wide + .01, heat) * (1 - k); c = ss(edge - wide * .45, edge - wide * .45 + .008, heat) * (1 - k); t.fill(m * ss(edge - wide * 3.4, edge - wide * 1.2, heat) * .75, '#a8642c'); t.fill(m * k, coal); t.fill(m * r, hot); t.fill(m * c, core); t.hot = np.maximum(t.hot, m * r * .9)


def boot(S_zone='boot', sole='dark', x=-.130, w=1., l=1., res=.0085, toe=0., heel=.030):
    """A left boot up to the ankle only (0.16): the shaft belongs on the shin, or it breaks away when the knee bends."""
    S = Sculpt(res=res, zone=S_zone, bone='BootL'); S.add(cone((x, .125, -.006), (x, .09, .0), .068 * w, .070 * w)).add(ell((x, .074, .055 * l), (.074 * w, .064, .135 * l)), .035).add(ell((x - .002, .076 + toe, .130 * l), (.076 * w, .062 + toe * .4, .078)), .03).add(box((x, .018, .050 * l), (.079 * w, .020, .152 * l), .014), .004, sole).add(box((x, .012 + heel * .6, -.058 * l), (.066 * w, heel, .046), .012), .006, sole); return S.keep(plane((0, -1, 0), 0), .004)


# ------------------------------------------------------------------------------------------------ the gloves: the comic hands of 0.3.0 with a new coat
def gloves(kit, look, face, patterns=None, where=None, tweak=None):
    """Paints the shared hand (hands_paint.py): look = its row of colors, face = RGBA picture for the back of the hand, patterns = {name: f(x, y, a, R) -> 0..1}.
    tweak(name, chart, paint) draws on top of a chart (names: Thumb .. Little, claw, cuff, wrist, backR, backL, palm)."""
    import hands_paint as HP
    HP.KITS[kit] = look; HP.art = lambda k: face; old = HP.pattern; row = HP.paint_chart
    if patterns: HP.pattern = lambda kind, x, y, a, R: patterns[kind](x, y, a, R) if kind in patterns else old(kind, x, y, a, R)

    def chart(name, K, f):
        k = K.get('by', {}).get(name); p = row(name, dict(K, **k) if k else K, f)
        if tweak: tweak(name, p.c, p)
        return p
    HP.paint_chart = chart
    try: HP._one(kit, where or os.path.join(STAGE, kit))
    finally: HP.pattern, HP.paint_chart = old, row
    p = os.path.join(where or os.path.join(STAGE, kit), kit + '-glove-baseColor.png'); a = np.asarray(Image.open(p)).copy(); a[..., :3] = calm(a[..., :3]); Image.fromarray(a).save(p, optimize=True)


def patch(S, f, nu=5, nv=5, lift=.004, thick=.007, way=(0, 0, -1), far=.6, lines=True):
    """A piece of cloth or tape lying on a sculpt: f(u, v) -> (x, y) seen from the front (way = the line of sight), or (x, y, extra lift)."""
    w = np.asarray(way, float); w = w / np.linalg.norm(w); r = np.cross((0, 1., 0), -w); r /= np.linalg.norm(r); up = np.cross(-w, r)

    def g(u, v):
        q = [f(a, b) for a, b in zip(u, v)]; e = np.array([k[2] if len(k) > 2 else 0. for k in q]); P0 = np.array([r * k[0] + V3(0, 1, 0) * k[1] - w * far for k in q]); P = P0.copy(); best, near = np.full(len(P), 9.), P.copy()
        for _ in range(60):                                                                                                        # all rays at once; one that passes by takes the closest place on the surface
            d = np.asarray(S(P), float); m = d < best; best[m] = d[m]; near[m] = P[m]; P = P + w * np.clip(d, -.02, .08)[:, None] * .7
        Q = S.snap(near, 6); n = S.grad(Q, S.res); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6); return Q + n * lift - w * e[:, None]
    m = sheet(g, nu, nv, thick, lines=lines); n = fnormals(m.V, m.F)[:nu * nv * 2].mean(0); return m if n @ -w > 0 else sheet(lambda u, v: g(1 - u, v), nu, nv, thick, lines=lines)


def quad(a, b, c, d): a, b, c, d = map(np.asarray, (a, b, c, d)); return lambda u, v: tuple((a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v)          # corners in order round the piece


# ------------------------------------------------------------------------------------------------ wound cable
def cord(t, on, c, pitch, colors, line=.13, seed=0):
    """Cables lying side by side: c = meters across them, colors in turn (or one per cable by chance). Ink between them, a light along each."""
    k = np.floor(c / pitch).astype(int); q = np.mod(c / pitch, 1) - .5; m = np.asarray(on, float); col = np.stack([rgb(x) for x in colors]); i = (np.abs(np.sin(k * 12.9898 + seed) * 43758.5453) % 1 * len(colors)).astype(int) % len(colors); base = col[i]; e = t.texel / pitch
    f = lambda d: np.clip(.5 - d / e, 0, 1)                                                                                         # noqa: E731
    t.rgb += (base - t.rgb) * m[:, None]; low = np.stack([darker(x, .50) for x in colors])[i]; t.rgb += (low - t.rgb) * (m * f(.20 - np.abs(q - .02) * (q < 0) - 1 * (q >= 0)))[:, None]; hi = np.stack([lighter(x, .62) for x in colors])[i]; t.rgb += (hi - t.rgb) * (m * f(np.abs(q - .17) - .055))[:, None]; t.rgb += (rgb(INK) - t.rgb) * (m * f(.5 - line - np.abs(q)))[:, None]


class Yarn:
    """A ball of wound cable: bands of cables round a center, the later ones on top. wraps = [(normal, offset, half width, colors)], pitch = cable thickness."""
    def __init__(self, c, wraps, pitch, squash=(1, 1, 1)): self.c, self.pitch, self.q = V3(*c), pitch, V3(*squash); self.w = [(np.asarray(n, float) / np.linalg.norm(n), o, h, col) for n, o, h, col in wraps]
    def top(self, P):
        d = (np.asarray(P) - self.c) / self.q; i = np.zeros(len(d), int); c = d @ self.w[0][0] - self.w[0][1]
        for k, (n, o, h, _) in enumerate(self.w):
            x = d @ n - o; m = np.abs(x) < h if k else np.ones(len(d), bool); i[m] = k; c[m] = x[m]
        return i, c
    def relief(self, P, high=.004, step=.0016): i, c = self.top(P); return i * step + high * np.sqrt(np.clip(1 - (2 * (np.mod(c / self.pitch, 1) - .5)) ** 2, 0, 1))
    def paint(self, t, on, line=.13):
        i, c = self.top(t.P); m = np.asarray(on, float)
        for k, (n, o, h, col) in enumerate(self.w): cord(t, m * (i == k), c, self.pitch, col, line, seed=k * 3)
        if len(self.w) > 1:                                                                                                         # ink where one band lies over another
            for k, (n, o, h, _) in enumerate(self.w[1:], 1): x = np.abs((t.P - self.c) / self.q @ n - o); t.fill(m * (i <= k) * t.line(x - h, t.pen * .9), INK)


def plug(p, d, r=.012, L=.055, body='steel', tip='gold'):
    """A jack plug: sleeve, barrel, rings; p = where the cable goes in, d = where it points."""
    return turned([(0, -.004), (r, -.004), (r, L * .42), (r * .72, L * .46), (r * .5, L * .48), (r * .5, L * .80), (r * .30, L * .84), (r * .52, L * .92), (0, L * 1.02)], 8, zones=[body, body, body, body, tip, tip, tip, tip]).at(p, R=look(d))
