"""The drum kit of THE PIT, one hit at a time, for whoever plays it (Speed/Pit/PitDrums.cs). Group "kit". Same recorded drums as the songs (Big Rusty Drums, CC0)."""
from sfx_kit import *
world('kit', 30)
def one(n, d, rel, *f): return lambda r, i: ev(eq(dirt(DR([(0, n, .98-.05*(i % 3), d-.1)], d, 11+7*i, room=-14), 1.6), *(f or (('hp', 45),))), .0003, rel)
G('kit_kick', one('kick', .7, .2, ('ls', 120, -3), ('pk', 240, 4, .8), ('pk', 3200, 5, .8)), 2, -14.5, rg=60)
G('kit_snare', one('snare', .8, .3), 4, -14.5, rg=60)
G('kit_tom1', one('rack', 1.1, .25), 2, -15, rg=60)
G('kit_tom2', one('mid', 1.2, .25), 2, -15, rg=60)
G('kit_floor', one('floor', 1.5, .3), 2, -14.5, rg=60)
G('kit_hat', one('hat', .45, .2), 3, -18.5, rg=60)
G('kit_ride', one('ride', 2.2, .4), 2, -18, rg=60)
G('kit_crash', one('crash', 3.4, .6), 2, -15.5, rg=60)
