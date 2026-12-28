"""Tries other spellings, voices and paces for lines the check could not hear; hearcheck.sh --try then says which one works."""
import voices30 as V; from voices30 import *
D = LANE/'cache/try'; D.mkdir(exist_ok=True); [f.unlink() for f in D.glob('*__*.ogg')]
TRY = {'mc_race': [('Race!', None, 1), ('Race?', None, .9), ('Race!', None, .9), ('Race!', None, 1.1), ('Race...', None, 1), ('/ɹˈeɪs?/', None, .9)],
 'bass_challenge': [('You. Me. Something breaks.', None, .9), (['You.', 'Me.', 'Something breaks.'], None, .95), (['You!', 'Me!', 'Something breaks.'], None, .95)],
 'conductor_hit_by_you_1': [('How unprofessional.', None, 1), ('How... unprofessional.', None, .95), ('How unprofessional!', None, .95)],
 'riot_taunt_1': [(['~3', 'Stand still.', "It's quicker."], None, .92), (['~3', "Stand still, it's quicker!"], None, .9)],
 'vandal_open_2': [('Not the gold one.', None, .95), ('Not the gold one!', None, .9)],
 'conductor_overtake_1': [('Behind me. Where you belong.', None, .93), ('Behind me! Where you belong.', None, .95)],
 'mc_wave_flyers': [('Look up. They learned to fly!', None, 1), ('Look up. They learned, to fly.', None, .95)],
 'riot_hurt': [(['~3', 'That tickles!', 'Ow, ow!'], None, .95), (['~3', 'That tickles. Ouch.'], None, .95)]}
from kokoro_onnx import Kokoro
k = Kokoro(str(MODELS/'kokoro-v1.0.onnx'), str(MODELS/'voices-v1.0.bin')); L = []; base = dict(CAST)
for id, vs in TRY.items():
    n = T[id][0]
    for q, (say, vo, p) in enumerate([(T[id][1], None, 1)]+vs):
        CAST[n] = (vo or base[n][0], *base[n][1:]); SAY[id] = say; PACE[id] = p; z = finish(treat(raw(k, id), CAST[n][4], n, rng('voice'+id)), -16); f = f'{id}__{q}_{vo or "own"}_{p}'; sf.write(D/(f+'.ogg'), z, SR); L.append(dict(id=f, text=T[id][1]))
    CAST[n] = base[n]
(D/'lines.json').write_text(json.dumps(dict(lines=L)))
