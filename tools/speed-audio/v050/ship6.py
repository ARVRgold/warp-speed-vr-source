"""music.json of floor 6, with the seconds a script needs (time in the cue, 0 = its first beat), and the metas."""
from floor6 import *
def T(s, *bq): return [round(s.at(*(x if isinstance(x, tuple) else (x,))), 4) for x in bq]
def spans(s, evs): return [[round(s.at(b, q), 4), round(s.at(b, q+l), 4)] for b, q, l in evs]
def times(k, s):
    if k == 'launch': return dict(count=T(s, *range(10)), strokes=list(range(10, 0, -1)), silence=spans(s, [(9, 2, 2)])[0], liftoff=T(s, 10)[0], clouds=T(s, 14)[0], black=T(s, 18)[0], engineCut=T(s, (22, .5))[0])
    if k == 'quiet': return dict(kick=T(s, 0, 1, 2, 4, 5, 6), breathIn=spans(s, [(b, .35, 1.35) for b in range(8) if b != 3]), breathOut=spans(s, [(b, 2.1, 1.7) for b in range(8) if b not in (3, 7)]))
    if k == 'hull': return dict(gust=spans(s, [(b, 0, 3.5) for b in (3, 7, 11, 15)]), gustPeak=T(s, *[(b, 2.31) for b in (3, 7, 11, 15)]))
    if k == 'bar': return dict(stopTime=T(s, 12, 20), stopHits=T(s, 12, 13, 14, 15, (15, 1), (15, 2), (15, 3), 16, 17, 18, 19), silence=spans(s, [(19, .5, 3.5)])[0], cowbell=T(s, (19, 2))[0])
    if k == 'fight1': return dict(halfSpeed=T(s, 8, 12), chorus=T(s, 12, 20))
    if k == 'fight2': return dict(heavy=T(s, 8, 12))
    if k == 'updown': return dict(cycle=T(s, 0, 4, 8, 12), slam=T(s, *[(b, q) for b in (3, 7, 11, 15) for q in (0, 2, 3)]), top=T(s, *[(b, 2) for b in (3, 7, 11, 15)]))
    if k == 'mini': return dict(rings=T(s, *[(8+i//2, 2*(i % 2)) for i in range(6)]), drumRoll=T(s, 11, 12), allTheAnimals=T(s, 12)[0])
    if k == 'green': return dict(whisper=T(s, 1, (3, 1), (4, 2.5), (5, 2), 7, (9, 2), 11), silence=spans(s, [(3, 3.5, .5), (11, 3.25, .75)]))
    if k == 'chase': return dict(onlyDrumsAndWub=T(s, 0, 8), drop=T(s, 16)[0], full=T(s, 20)[0])
    if k == 'dressing': return dict(doorShut=0.0, doorOpen=T(s, 8)[0])
    if k == 'boss1': return dict(sings=T(s, 8, 16), adoreHer=T(s, 16, 17, 18, 19))
    if k == 'boss2': return dict(pull=spans(s, [(b, 0, 3.5) for b in (3, 7, 11)]), pullEvery=round(16*s.beat, 4), slam=T(s, 0, 4, 8))
    if k == 'boss3': return dict(freeze=spans(s, [(12, .5, 1.5), (13, 0, 1), (14, .5, .5)]), tantrum=T(s, 15)[0])
    if k == 'echo': return dict(call=spans(s, [(b, 0, 8) for b in (0, 6)]), free=spans(s, [(b, 0, 8) for b in (2, 8)]), answer=spans(s, [(b, 0, 8) for b in (4, 10)]))
    if k == 'ride': return dict(band=T(s, 4)[0], theSong=T(s, 8, 12), falling=T(s, 12)[0], rings=spans(s, [(15, 0, 4)])[0], wholeSky=T(s, 16)[0])
    return {}


def write_json():
    J = {}
    for k, f in CUES.items():
        s = f(); m = META.get(k, {}); qs = list(s.stemset); c = dict(file=name_of(k, qs[0]), bars=m.get('bars', s.bars), loop=s.loop); [None for q in qs if not (D6/(name_of(k, q)+'.ogg')).exists() and sys.exit(f'{k} {q} is missing')]
        if len(qs) > 1: c['hot'] = name_of(k, qs[1])
        if k == 'updown': c['layers'] = dict(down='updown_down', up='updown_up'); c['note'] = 'down: gravity is on; up: gravity is off. Same length, each stands alone, both may sound together'
        if k in WET: c['wet'] = True
        c['gain'] = 1.0
        if m.get('bpm', s.bpm) != BPM: c['bpm'] = m.get('bpm', s.bpm)
        if 'beatsPerBar' in m: c['beatsPerBar'] = m['beatsPerBar']
        if s.loop: assert abs(c['bars']*c.get('beatsPerBar', 4)*60/c.get('bpm', BPM)-s.L) < 1e-4, k
        else: c['seconds'] = round(s.L, 3)
        c['beatSeconds'] = round(60/c.get('bpm', BPM), 5); t = times(k, s); c.update({'at': t} if t else {}); J[k] = c
    t = D6/'music.json.new'; t.write_text(json.dumps(dict(bpm=BPM, beatsPerBar=4, title=TITLE, cues=J), indent=1)+'\n'); os.replace(t, D6/'music.json'); ML.meta(D6, True); [ML.meta(f) for f in sorted(D6.iterdir()) if f.suffix in ('.ogg', '.json')]
    print(len(J), 'cues', sum(f.stat().st_size for f in D6.iterdir())/1e6, 'MB')
