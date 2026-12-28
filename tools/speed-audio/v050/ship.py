"""music.json of floor 5, with the seconds a script needs (loop time of the cue, 0 = its first beat), and the metas."""
from floor5 import *
def every(n, step, first=0.0): return [round(first+k*step, 4) for k in range(n)]
def spans(s, evs): return [[round(s.at(b, q), 4), round(s.at(b, q+l), 4)] for b, q, l in evs]
def times(k, s):
    b = s.beat; bar = 4*b
    if k == 'disco': return dict(shocks=every(2*s.bars, 2*b), shockEvery=round(2*b, 4), dark=[[round(2*b*i+.75, 4), round(2*b*(i+1), 4)] for i in range(2*s.bars)])
    if k == 'belly': return dict(heart=every(s.bars, bar), heartEvery=round(bar, 4), quietBars=[16, 17, 18, 19])
    if k == 'boss1': return dict(heart=every(2*s.bars, 2*b), heartEvery=round(2*b, 4))
    if k == 'boss2': return dict(suck=spans(s, [(i, 0, 4) for i in (3, 7, 11, 15)]), stomp=[round(s.at(i), 4) for i in range(16) if i % 4 != 3])
    if k == 'crawl2': return dict(hum=spans(s, [(i, 0, 2) for i in (3, 7, 11)]), strike=[round(s.at(i, 2), 4) for i in (3, 7, 11)])
    if k == 'boiler': return dict(levels=[round(s.at(i), 4) for i in (0, 4, 8, 12)])
    if k == 'arena': return dict(whale=[round(s.at(8), 4), round(s.at(16), 4)])
    if k == 'mini': return dict(waltz=[0.0, round(s.at(4), 4)], mosh=[round(s.at(4), 4), round(s.at(8), 4)])
    if k == 'ride': return dict(band=round(s.at(4), 4), theSong=round(s.at(8), 4), fullSpeed=round(s.at(12), 4))
    return {}


def write_json():
    J = {}
    for k, f in CUES.items():
        s = f(); assert (D5/(k+'.ogg')).exists(), k; m = META.get(k, {}); c = dict(file=k, bars=m.get('bars', s.bars), loop=s.loop)
        if 'hot' in s.stemset: assert (D5/(k+'_hot.ogg')).exists(), k; c['hot'] = k+'_hot'
        c['gain'] = 1.0
        if m.get('bpm', s.bpm) != BPM: c['bpm'] = m.get('bpm', s.bpm)
        if 'beatsPerBar' in m: c['beatsPerBar'] = m['beatsPerBar']
        if s.loop: assert abs(c['bars']*c.get('beatsPerBar', 4)*60/c.get('bpm', BPM)-s.L) < 1e-4, k; c['beatSeconds'] = round(60/c.get('bpm', BPM), 5); t = times(k, s); c.update({'at': t} if t else {})
        else: c['seconds'] = round(s.L, 3)
        J[k] = c
    t = D5/'music.json.new'; t.write_text(json.dumps(dict(bpm=BPM, beatsPerBar=4, title=TITLE, cues=J), indent=1)+'\n'); os.replace(t, D5/'music.json'); ML.meta(D5, True); [ML.meta(f) for f in sorted(D5.iterdir()) if f.suffix in ('.ogg', '.json')]
    print(len(J), 'cues', sum(f.stat().st_size for f in D5.iterdir())/1e6, 'MB')
