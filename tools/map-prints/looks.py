"""Each map's spot inks and printing habits (print.py). Inks multiply on paper, so they are named by how they look printed.
inks: three or four spots; step: meters of height that earn an outline; shadow: length of the printed shadow (0 = none); mid: how light the
middle tone prints; quiet: heights (meters) whose pattern is too fine for a print, inked with one tint per patch; calm: the print steps back; sea/glow: the inks of open water, plain and lit."""
def m(inks, **k): d = dict(inks=inks, step=2.2, shadow=26, mid=.5); d.update(k); return d
COMBAT = {
 'amp-sky':     m([0xFF4FA3, 0xFFD21F, 0x35B9E6, 0x5A35A8], step=1.2),
 'backstage':   m([0x5E3CC8, 0xF0452A, 0x2FB4B0, 0xFFC23A], step=1.2),
 'cloudweir':   m([0x5FDDB4, 0x7C9CFF, 0xFF86B4, 0xFFD040], step=3),
 'demo-arena':  m([0x1FAE9E, 0x4A7CF0, 0xFF5AA4, 0xFFC63A], step=1.5),
 'grave-shift': m([0x5A48D8, 0x3FB07E, 0xFFC23A, 0xF0603A], step=.7),
 'hot-wax':     m([0xFF7A2A, 0x4FC07E, 0x7A84F0, 0xFFD23A], step=.7),
 'hull':        m([0x3A35C8, 0xFF3C9A, 0xFFAA1C, 0x27C9B4], step=2.5, quiet=(-1, 1.2), patch=30),
 'last-berth':  m([0xFF9654, 0x5C38C4, 0x1F9298, 0xF0452A], step=3),
 'lullaby':     m([0x7A50DC, 0xF03A68, 0xE8AC40, 0x5A8CF0], step=1.5, mid=.6, flat=3),
 'multistorey': m([0x94CC22, 0x4A3FD4, 0xFF4FB4, 0x22A8A8], step=2),
 'no-vacancy':  m([0x7C50E4, 0xFF4FA0, 0x5AB0DC, 0xE8B040], step=.6),
 'relay':       m([0x33267C, 0xFF6A4A, 0x2FB08E, 0xF0C030], step=3),
 'screamline':  m([0x9A4484, 0xF0452A, 0x2F989C, 0xF4B040], step=3, ground=[1., 0, .75, 0], groundblack=.3),   # two holes in its ground, at the corners
 'shaft':       m([0xFFC83A, 0x3F9A48, 0xF0452A], step=2),
 'sodium-knot': m([0x5E44F4, 0xFF9A30, 0xFF5A3C], step=3, over=.05),
 'spillway':    m([0x3E4CD0, 0xFF7A3A, 0xF0C050], step=4),
 'starwell':    m([0x9AA8FA, 0x5A4CC4, 0x6FCBA4, 0xFF8A3A], step=2.5, mid=.66),
 'stonewood':   m([0x2FBC9C, 0x3F60F4, 0xFF5CA8, 0xFF9A3A], step=3),
 'windseam':    m([0xFFAC60, 0xCC4A2C, 0x4FBCCC, 0x503478], step=2.5),
 'green-room':  m([0x7C50E4, 0xFF4FA0, 0x3FB07E, 0xFFB03A], step=.6),
}
# Race backdrops step back (calm, blackcalm): the game draws the track on top of them. ground: ink shares where the raw picture is empty.
def t(inks, **k): d = dict(inks=inks, step=12, flat=5, mid=.6, calm=.72, blackcalm=.62, over=.03); d.update(k); return d
SEA = (599, 600.6)      # the race stage stands 600 m up: water and flat ground lie there
TRACK = {
 'soundhole':            t([0x2FB4D6, 0xFFB62A, 0x8A3FD0], step=14, flat=4, calm=.8, blackcalm=.75, mid=.5, over=0),
 'tape-deck':            t([0x4A35C0, 0x2FB0B0, 0xFFA84A], ground=(0, 0, .5), step=10),
 'ghost-train':          t([0x3348B8, 0x58C48A, 0xA04CE0], step=9, mid=.42, calm=.86, quiet=SEA, over=.02, sea=(1, 0, 0), glow=(1, .5, 0)),
 'underpass':            t([0x2A8FB8, 0xFF8A4A, 0x5FD0B0], ground=(.5, 0, 0), step=9),
 'scrapheap':            t([0xFFB03A, 0xE8542A, 0x3F8F98], step=11, mid=.5, calm=.78, quiet=SEA, patch=40, over=.01),
 'static':               t([0x8A5CF0, 0xFFC63A, 0x3F6FC8], step=11, quiet=SEA, sea=(0, 0, 1)),
 'sunken-cost':          t([0x1FA8A8, 0x3A4CC8, 0x9A5AE0], step=11, quiet=SEA),
 'conga-line':           t([0x6A48D8, 0xFF4FA0, 0xFF9A3A], step=11, quiet=SEA, sea=(1, 0, 0)),
 'knight-shift':         t([0x2A9CA8, 0x4C5CD8, 0x3FB878], step=11, quiet=SEA),
 'star-jar':             t([0x6A4CD0, 0x4FB8A0, 0xFF9A3A], step=11, quiet=SEA),
 'windfall':             t([0x2F8FC8, 0x7CC23A, 0x8A5CF0], step=11, quiet=SEA),
 'ceasefire':            t([0x2FA8C0, 0xFF7A5A, 0x6AB84A], step=11, quiet=SEA),
}
# A course flown backward uses the same picture in other inks: (picture, look). turn: degrees round the color circle.
ALSO = {}
