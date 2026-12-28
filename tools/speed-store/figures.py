"""figures: the cast of the key art, posed. Everything comes from the game's files; only the joints are ours."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *
NECK = dict(chainguitar=.42, bass=.8)                       # where the left hand closes round the neck


def frame(up, face): y = nrm(up); z = np.asarray(face, float); z = nrm(z - y * (z @ y)); return np.stack([np.cross(y, z), y, z], 1)


def hold(prop, grip, at, up, face, k=1., clip=None, t=0., turn=None):
    """A thing held: its point `grip` lies at `at`, its long axis (+y) along `up`, its front toward `face`."""
    f = Foe(prop); m = f.pose(clip or list(f.f.clips)[0], t, turn); R = frame(up, face); return moved(m, np.asarray(at, float) - R @ (np.asarray(grip, float) * k), R, k)


def player(id='nitro_fang', inst='chainguitar', k=1.2, tilt=(-.86, .42, .18), at=(.10, 1.04, .30), head=(-14, 8, 10), lean=(-14, -10, 6), headk=1.15, legs=None, face=(.05, .12, 1.), strum=(.21, .13, .16)):
    """Plays: left hand round the neck, right hand on the strings."""
    m = Mascot(id); q = Foe(inst).pose('idle', 0); R = frame(tilt, face); g0 = moved(q, np.array(at), R, k); neck = np.array(at) + R @ np.array([0, NECK[inst], .02]) * k; hand = np.array(at) + R @ np.array([.05, .06, .13]) * k
    j = dict(kneeL=(-.30, .60, .26), footL=(-.42, .18, .02), kneeR=(.30, .62, .20), footR=(.46, .16, -.10)); j.update(legs or {}); j.update({'wrL': neck + np.array([0, -.085, 0]) - .03 * R[:, 2], 'wrR': hand + np.array([.16, .07, .03]), 'elR?': (.75, 1.25, -.25), 'elL?': (-.75, .9, -.1)})
    return m.pose(j, head, lean, dict(L=('grip', nrm(R @ np.array([.25, .1, .9])), nrm(-R[:, 1] * .2 + np.array([-.6, -.5, .2]))), R=('pistol', (-.85, -.45, -.15), (0, .25, 1.))), headk) + g0


def flyer(id, wing, head=(-52, 0, 0), headk=1.15, wk=1.5, pitch=62, legs=None, primary=None, accent=None, one=False):
    """Hangs under a glider, legs trailing. Space: the glider's, nose toward +z."""
    m = Mascot(id); g = glider(wing, primary, accent); g = moved(g, (0, 0, 0), np.eye(3), wk); bar = np.array([0, -.30, .06]) * wk; w = .22 * wk; B = ypr(0, pitch, 0); sh = np.array([0, 1.44, 0]); off = bar + np.array([0, -.40, -.16]) - B @ sh; inv = lambda p: B.T @ (np.asarray(p, float) - off)
    j = {'wrL': inv(bar + np.array([-w, -.055, -.05])), 'wrR': inv(bar + np.array([w, -.055, -.05])), 'elL?': inv(bar + np.array([-1.2, -.6, -.4])), 'elR?': inv(bar + np.array([1.2, -.6, -.4])), 'kneeL': (-.17, .56, .16), 'footL': (-.20, .24, -.12), 'kneeR': (.17, .52, .06), 'footR': (.22, .14, -.06)}; j.update(legs or {})
    hf = B.T @ nrm(np.array([0, .35, .95])); hu = B.T @ np.array([0, 1., -.35]); hd = dict(L=('shaft', hf, hu), R=('shaft', hf, hu))
    if one: j['wrR'] = inv(bar + np.array([.62, .02, .42])); j['elR?'] = inv(bar + np.array([1.1, -.9, 0])); hd['R'] = ('grip', B.T @ nrm(np.array([.25, .9, .45])), B.T @ np.array([0, -.3, 1.]))
    return moved(m.pose(j, head, (0, 0, 0), hd, headk), off, B) + g


def dragon(turn=None, clip='tell_breath', t=.7, size=None):
    d = Foe('hoardrock'); return d, d.pose(clip, t, turn, size)


def foe(id, clip='idle', t=0., turn=None, size=None, hide=()):
    f = Foe(id); m = f.pose(clip, t, turn, size, hide); P = m[0].P; c = (P.min(0) + P.max(0)) / 2; r = np.linalg.norm(P.max(0) - P.min(0)) / 2; return [q.moved(-c / r, np.eye(3), 1 / r) for q in m]              # middle at 0, half a diagonal = 1


def place(S, g, x, y, d, yaw=0., pitch=0., roll=0., mid=(0, 1.1, 0), k=1.):
    """Figure g with its point mid seen at x, y of the picture in depth d, turned from facing the camera."""
    r, u, f = S.axes; C = np.stack([r, u, f], 1); R = C @ ypr(180 + yaw, pitch, roll); return moved(g, S.at(x, y, d) - R @ (np.asarray(mid, float) * k), R, k)
