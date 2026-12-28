"""Pictures for BACKSTAGE's second coat: ten black-and-white photocopied giants with one neon color each, the roofs papered with them,
the wet street and the sky. Everything is drawn here with PIL and numpy; no words, no numbers, no logos."""
import math

import numpy as np
from PIL import Image, ImageDraw

from coat_multistorey_art import Pic, mix, rgb, smooth, wave
from mapforge import noise as nz
from mapforge import texgen as tg

K, D, M, L, W = "#0d0c10", "#3d3a40", "#85818a", "#c4bfba", "#f3eee4"
PINK, TEAL, ORANGE, ACID, VIOLET, SKY, RED, YELLOW = "#ff2e97", "#16e6cf", "#ff7a16", "#b2ff1c", "#b04dff", "#2fa8ff", "#ff2740", "#ffd21a"
COLS, ROWS = 5, 2; CELLS = ["granny", "gorilla", "croc", "baby", "pigeon", "ghost", "lips", "cone", "horns", "bat"]; CELL = {n: k for k, n in enumerate(CELLS)}
NEON = [PINK, TEAL, ORANGE, ACID, VIOLET, SKY, RED, YELLOW, PINK, ACID]
TUBES = {}                                                                 # cell -> glass tubes along its neon parts, in picture coordinates (x 0..1, y 0..1.25 down)


def arc(x, y, rx, ry, a0, a1, n):
    return [(x + rx * math.cos(math.radians(a0 + (a1 - a0) * q / n)), y + ry * math.sin(math.radians(a0 + (a1 - a0) * q / n))) for q in range(n + 1)]


def _cell(k, ss=3):
    P = Pic(410, 512, W, ss); N = NEON[k]; o = 0.016; t = []
    if k == 0:                                                              # a grandmother with curlers, wild glasses, and her tongue out
        P.rays(0.5, 0.62, 13, L); P.poly([(0.06, 1.25), (0.16, 1.05), (0.38, 0.98), (0.62, 0.98), (0.84, 1.05), (0.94, 1.25)], D, o)
        for q in range(7):
            P.oval(0.20 + 0.10 * q, 1.03 + 0.05 * math.sin(q * math.pi / 6), 0.034, c=W, o=0.010)
        P.oval(0.5, 0.60, 0.325, 0.40, c=W, o=o)
        for (x, y, r) in ((0.20, 0.36, 20), (0.33, 0.21, -10), (0.50, 0.155, 0), (0.67, 0.21, 10), (0.80, 0.36, -20)):
            P.oval(x, y, 0.105, 0.072, c=M, o=o, rot=r); P.oval(x, y, 0.050, 0.030, c=K, o=0, rot=r)
        for s in (-1, 1):
            g = [(0.5 + s * a, b) for a, b in ((0.03, 0.50), (0.05, 0.43), (0.20, 0.40), (0.36, 0.31), (0.33, 0.52), (0.24, 0.62), (0.09, 0.61))]; P.poly(g, N, 0.020); P.oval(0.5 + s * 0.17, 0.515, 0.088, 0.072, c=W, o=0.012); P.oval(0.5 + s * 0.155, 0.525, 0.030, c=K, o=0); t.append(g + [g[0]])
            for q in range(3):
                P.line([(0.5 + s * (0.20 + 0.02 * q), 0.70 + 0.035 * q), (0.5 + s * (0.29 - 0.01 * q), 0.68 + 0.045 * q)], D, 0.008)
        P.poly([(0.47, 0.60), (0.53, 0.60), (0.56, 0.70), (0.50, 0.725), (0.44, 0.70)], L, 0.010); P.poly([(0.31, 0.775), (0.69, 0.775), (0.64, 0.90), (0.36, 0.90)], K, o)
        for x in (0.37, 0.57):
            P.poly([(x, 0.782), (x + 0.07, 0.782), (x + 0.065, 0.835), (x + 0.005, 0.835)], W, 0.008)
        g = [(0.42, 0.85), (0.60, 0.85), (0.63, 1.00), (0.57, 1.13), (0.46, 1.13), (0.40, 1.00)]; P.poly(g, N, 0.018); P.line([(0.51, 0.88), (0.515, 1.05)], K, 0.010); t.append(g[1:] + [g[0]])
    elif k == 1:                                                            # a gorilla in mirror shades
        P.rays(0.5, 0.55, 11, M, turn=0.2); P.poly([(0.0, 1.25), (0.05, 0.98), (0.24, 0.84), (0.76, 0.84), (0.95, 0.98), (1.0, 1.25)], K, o); P.oval(0.5, 0.52, 0.36, 0.45, c=K, o=o)
        for s in (-1, 1):
            P.oval(0.5 + s * 0.37, 0.52, 0.065, 0.090, c=D, o=o)
            for q in range(5):
                P.line([(0.5 + s * (0.06 + 0.055 * q), 0.12 + 0.02 * q * q * 0.6), (0.5 + s * (0.05 + 0.050 * q), 0.20 + 0.012 * q * q)], M, 0.010)
        P.oval(0.5, 0.80, 0.285, 0.235, c=L, o=o); P.oval(0.43, 0.70, 0.045, 0.030, c=K, o=0, rot=20); P.oval(0.57, 0.70, 0.045, 0.030, c=K, o=0, rot=-20); P.poly([(0.29, 0.82), (0.5, 0.79), (0.71, 0.82), (0.66, 0.95), (0.5, 0.98), (0.34, 0.95)], K, o); P.teeth((0.31, 0.825), (0.69, 0.825), 7, 0.07, W); P.teeth((0.36, 0.955), (0.64, 0.955), 5, -0.06, W)
        for s in (-1, 1):
            g = [(0.5 + s * a, b) for a, b in ((0.035, 0.42), (0.34, 0.37), (0.345, 0.49), (0.27, 0.585), (0.12, 0.585), (0.045, 0.52))]; P.poly(g, N, 0.022); P.poly([(0.5 + s * 0.17 - 0.05, 0.42), (0.5 + s * 0.17 + 0.01, 0.41), (0.5 + s * 0.17 - 0.03, 0.55), (0.5 + s * 0.17 - 0.09, 0.54)], W, 0); t.append(g + [g[0]])
        P.line([(0.465, 0.44), (0.535, 0.44)], K, 0.03); P.oval(0.74, 1.10, 0.055, c=W, o=0.012); P.line([(0.42, 0.98), (0.40, 1.08), (0.44, 1.16)], M, 0.012)
    elif k == 2:                                                            # a crocodile in a spiked collar, grinning sideways
        P.rays(0.62, 0.62, 12, L, turn=0.1); body = [(0.30, 1.25), (0.34, 0.92), (0.46, 0.76), (0.98, 0.70), (1.0, 1.25)]; P.poly(body, M, o)
        head = [(0.98, 0.34), (0.80, 0.28), (0.72, 0.20), (0.58, 0.20), (0.52, 0.34), (0.30, 0.42), (0.10, 0.42), (0.03, 0.50), (0.06, 0.60), (0.50, 0.64), (0.98, 0.72)]; P.poly(head, D, o); jaw = [(0.08, 0.86), (0.05, 0.78), (0.50, 0.80), (0.98, 0.74), (0.98, 0.98), (0.60, 0.98), (0.30, 0.95)]; P.poly(jaw, D, o); P.poly([(0.07, 0.59), (0.50, 0.63), (0.90, 0.70), (0.50, 0.81), (0.07, 0.79)], K, 0)
        P.teeth((0.07, 0.585), (0.80, 0.665), 9, 0.10, W, 0.010); P.teeth((0.09, 0.80), (0.76, 0.795), 9, -0.09, W, 0.010); P.oval(0.13, 0.47, 0.022, c=K, o=0)
        for q in range(5):
            P.oval(0.60 + 0.085 * q, 0.40 + 0.03 * (q % 2), 0.020, c=M, o=0); P.oval(0.40 + 0.11 * q, 0.90, 0.018, c=M, o=0)
        P.oval(0.655, 0.285, 0.085, 0.080, c=N, o=0.020); P.poly([(0.640, 0.215), (0.670, 0.215), (0.665, 0.355), (0.645, 0.355)], K, 0); t.append(arc(0.655, 0.285, 0.085, 0.080, 0, 360, 9))
        g = [(0.34, 0.98), (0.98, 0.98), (0.98, 1.09), (0.32, 1.09)]; P.poly(g, N, 0.018); z = [(0.34, 0.98)]
        for q in range(6):
            x = 0.38 + 0.105 * q; P.poly([(x - 0.040, 1.09), (x + 0.040, 1.09), (x, 1.21)], W, 0.012)
        t.append([(0.98, 0.98), (0.34, 0.98), (0.32, 1.09), (0.98, 1.09)])
    elif k == 3:                                                            # a one-eyed baby with a mohawk and a safety pin
        P.rays(0.5, 0.66, 15, L); P.poly([(0.10, 1.25), (0.22, 1.08), (0.78, 1.08), (0.90, 1.25)], D, o); P.oval(0.5, 0.74, 0.37, 0.36, c=W, o=o); P.oval(0.13, 0.76, 0.060, 0.080, c=W, o=o); P.oval(0.87, 0.76, 0.060, 0.080, c=W, o=o)
        g = [(0.33, 0.44), (0.24, 0.20), (0.36, 0.28), (0.36, 0.06), (0.46, 0.22), (0.52, 0.02), (0.58, 0.22), (0.68, 0.07), (0.66, 0.29), (0.78, 0.21), (0.67, 0.44), (0.50, 0.40)]; P.poly(g, N, 0.022); t.append(g + [g[0]])
        P.oval(0.5, 0.67, 0.150, 0.135, c=W, o=0.022); P.oval(0.52, 0.685, 0.072, c=N, o=0.014); P.oval(0.52, 0.685, 0.034, c=K, o=0); P.line([(0.33, 0.55), (0.50, 0.585), (0.67, 0.53)], K, 0.034); t.append(arc(0.52, 0.685, 0.074, 0.074, 0, 360, 8))
        P.poly([(0.28, 0.86), (0.72, 0.86), (0.66, 1.00), (0.50, 1.04), (0.34, 1.00)], K, o); P.poly([(0.40, 0.865), (0.485, 0.865), (0.475, 0.935), (0.41, 0.935)], W, 0.008); P.poly([(0.54, 1.02), (0.61, 1.005), (0.60, 0.95), (0.545, 0.955)], W, 0.008)
        P.line(arc(0.80, 0.93, 0.035, 0.05, 90, 270, 8) + [(0.90, 0.88)], D, 0.014); P.line([(0.80, 0.98), (0.91, 0.98)], D, 0.014)
        for s in (-1, 1):
            P.oval(0.5 + s * 0.255, 0.84, 0.045, 0.030, c=L, o=0)
    elif k == 4:                                                            # a pigeon in a leather jacket
        P.rays(0.46, 0.40, 14, L, turn=0.15); P.poly([(0.30, 0.55), (0.70, 0.55), (0.76, 0.84), (0.24, 0.84)], M, o)
        P.poly([(0.04, 1.25), (0.08, 0.92), (0.26, 0.76), (0.50, 0.96), (0.74, 0.76), (0.92, 0.92), (0.96, 1.25)], K, o)
        for s in (-1, 1):
            g = [(0.5 + s * a, b) for a, b in ((0.02, 1.02), (0.24, 0.70), (0.36, 0.80), (0.30, 0.98), (0.20, 0.98), (0.06, 1.20))]; P.poly(g, D, 0.018); P.oval(0.5 + s * 0.29, 0.845, 0.018, c=W, o=0)
            for q in range(3):
                P.poly([(0.5 + s * (0.36 + 0.03 * q), 0.90 + 0.05 * q), (0.5 + s * (0.44 + 0.02 * q), 0.86 + 0.05 * q), (0.5 + s * (0.40 + 0.03 * q), 0.95 + 0.05 * q)], W, 0.008)
        P.line([(0.5, 1.00), (0.5, 1.25)], W, 0.014); P.oval(0.48, 0.37, 0.235, 0.255, c=M, o=o); P.poly([(0.66, 0.36), (0.96, 0.47), (0.94, 0.52), (0.66, 0.50)], W, o); P.line([(0.67, 0.435), (0.93, 0.490)], K, 0.010); P.oval(0.70, 0.37, 0.050, 0.036, c=W, o=0.012)
        P.oval(0.52, 0.33, 0.112, c=N, o=0.020); P.oval(0.52, 0.33, 0.066, c=W, o=0.012); P.oval(0.535, 0.335, 0.030, c=K, o=0); P.line([(0.39, 0.215), (0.64, 0.255)], K, 0.034); t.append(arc(0.52, 0.33, 0.112, 0.112, 0, 360, 10))
        g = [(0.29, 0.60), (0.40, 0.655), (0.52, 0.665), (0.64, 0.655), (0.72, 0.60), (0.73, 0.69), (0.62, 0.745), (0.50, 0.755), (0.38, 0.745), (0.27, 0.69)]; P.poly(g, N, 0.018); t += [g[:5], g[5:]]
        for q in range(3):
            P.poly([(0.36 + 0.09 * q, 0.135), (0.40 + 0.09 * q, 0.02 + 0.02 * abs(q - 1)), (0.43 + 0.09 * q, 0.135)], D, 0.012)
    elif k == 5:                                                            # one of the queue: a black hood with something bright inside
        P.rays(0.5, 0.50, 16, L); P.poly([(0.5, 0.05), (0.72, 0.20), (0.83, 0.52), (0.98, 1.25), (0.02, 1.25), (0.17, 0.52), (0.28, 0.20)], K, o)
        for q in range(5):
            x = 0.14 + 0.18 * q; P.line([(0.5 + (x - 0.5) * 0.75, 0.86), (x, 1.25)], D, 0.014)
        g = [(0.5, 0.21), (0.655, 0.32), (0.69, 0.52), (0.61, 0.71), (0.5, 0.775), (0.39, 0.71), (0.31, 0.52), (0.345, 0.32)]; P.poly(g, N, 0.022); t.append(g + [g[0]])
        P.oval(0.42, 0.45, 0.046, 0.072, c=K, o=0, rot=-8); P.oval(0.58, 0.45, 0.046, 0.072, c=K, o=0, rot=8); P.oval(0.5, 0.635, 0.040, 0.060, c=K, o=0); P.oval(0.435, 0.42, 0.014, c=W, o=0); P.oval(0.595, 0.42, 0.014, c=W, o=0)
        P.poly([(0.30, 0.93), (0.62, 0.86), (0.66, 1.05), (0.34, 1.12)], W, 0.016); P.oval(0.42, 1.00, 0.040, c=N, o=0.010); P.line([(0.49, 0.965), (0.61, 0.94)], K, 0.012); P.line([(0.50, 1.015), (0.62, 0.99)], K, 0.012); P.poly([(0.26, 0.96), (0.33, 0.94), (0.35, 1.07), (0.28, 1.09)], K, 0.010)     # it holds a ticket
    elif k == 6:                                                            # one enormous mouth
        P.d.rectangle([0, 0, P.w, P.h], fill=M); P.rays(0.5, 0.62, 18, L)
        up = [(0.03, 0.60), (0.16, 0.42), (0.34, 0.27), (0.45, 0.29), (0.5, 0.33), (0.55, 0.29), (0.66, 0.27), (0.84, 0.42), (0.97, 0.60)]; low = [(0.88, 0.82), (0.70, 1.00), (0.50, 1.05), (0.30, 1.00), (0.12, 0.82)]; P.poly(up + low, N, 0.026); t += [up, [up[-1]] + low + [up[0]]]
        P.poly([(0.13, 0.60), (0.33, 0.46), (0.50, 0.48), (0.67, 0.46), (0.87, 0.60), (0.72, 0.82), (0.50, 0.87), (0.28, 0.82)], K, 0.018)
        for q in range(8):
            x = 0.20 + 0.076 * q; e = 0.52 - 0.055 * math.sin(math.pi * q / 7.0); P.poly([(x, e), (x + 0.070, e), (x + 0.064, e + 0.115), (x + 0.008, e + 0.115)], YELLOW if q == 2 else W, 0.010)
        P.poly([(0.33, 0.83), (0.40, 0.74), (0.50, 0.765), (0.60, 0.74), (0.67, 0.83), (0.50, 0.865)], L, 0.010); P.poly([(0.24, 0.36), (0.34, 0.31), (0.36, 0.345), (0.26, 0.40)], W, 0); P.oval(0.79, 0.215, 0.026, c=K, o=0)
        for q in range(6):
            P.line([(0.33 + 0.07 * q, 1.12), (0.335 + 0.07 * q, 1.12 + 0.05 + 0.03 * (q % 2))], K, 0.012)
    elif k == 7:                                                            # a dog with the cone from the vet, turned up like a loudspeaker
        P.rays(0.5, 0.52, 16, L, turn=0.1); P.poly([(0.18, 1.25), (0.30, 0.98), (0.70, 0.98), (0.82, 1.25)], D, o)
        g = [(0.03, 0.20), (0.25, 0.07), (0.5, 0.03), (0.75, 0.07), (0.97, 0.20), (0.90, 0.56), (0.72, 1.01), (0.28, 1.01), (0.10, 0.56)]; P.poly(g, N, 0.024); t.append(g + [g[0]]); P.poly([(0.13, 0.24), (0.30, 0.145), (0.5, 0.115), (0.70, 0.145), (0.87, 0.24), (0.80, 0.55), (0.67, 0.90), (0.33, 0.90), (0.20, 0.55)], K, 0.010)
        for s in (-1, 1):
            P.poly([(0.5 + s * 0.14, 0.30), (0.5 + s * 0.27, 0.27), (0.5 + s * 0.31, 0.52), (0.5 + s * 0.21, 0.58)], M, 0.014)
        P.poly([(0.34, 0.30), (0.5, 0.25), (0.66, 0.30), (0.71, 0.55), (0.66, 0.78), (0.5, 0.84), (0.34, 0.78), (0.29, 0.55)], W, o); P.poly([(0.50, 0.26), (0.65, 0.30), (0.69, 0.50), (0.53, 0.50)], M, 0)
        for s in (-1, 1):
            P.oval(0.5 + s * 0.095, 0.44, 0.058, 0.064, c=W, o=0.014); P.oval(0.5 + s * 0.075, 0.455, 0.026, c=K, o=0); P.line([(0.5 + s * 0.04, 0.36 + 0.02), (0.5 + s * 0.17, 0.34)], K, 0.020)
        P.oval(0.5, 0.575, 0.062, 0.042, c=K, o=0); P.poly([(0.36, 0.64), (0.5, 0.67), (0.64, 0.64), (0.61, 0.77), (0.5, 0.80), (0.39, 0.77)], K, 0.012); P.teeth((0.37, 0.647), (0.63, 0.647), 6, 0.05, W); P.teeth((0.41, 0.785), (0.59, 0.785), 4, -0.045, W)
    elif k == 8:                                                            # a skeleton's hand, two fingers up, freshly painted nails
        P.rays(0.5, 0.72, 15, M); P.d.polygon(P.p([(0, 1.25), (0, 0.98), (1, 0.98), (1, 1.25)]), fill=K); bone = lambda a, b, r0, r1: (P.line([a, b], K, 2 * r0 + 0.030), P.oval(a[0], a[1], r1, c=W, o=o), P.oval(b[0], b[1], r1, c=W, o=o), P.line([a, b], W, 2 * r0), P.oval(a[0], a[1], r1 * 0.86, c=W, o=0), P.oval(b[0], b[1], r1 * 0.86, c=W, o=0))                    # noqa: E731
        for s, x in ((-1, 0.42), (1, 0.58)):
            bone((x, 1.22), (0.5 + s * 0.06, 0.98), 0.030, 0.045)
        P.poly([(0.30, 0.70), (0.72, 0.70), (0.68, 0.95), (0.36, 0.95)], W, o)
        for x in (0.40, 0.50, 0.60):
            P.line([(x, 0.73), (0.45 + (x - 0.40) * 0.5, 0.92)], K, 0.010)
        for (a, b, c, e) in (((0.30, 0.68), (0.24, 0.47), (0.21, 0.30), (0.19, 0.17)), ((0.70, 0.68), (0.75, 0.50), (0.78, 0.34), (0.80, 0.22))):
            bone(a, b, 0.032, 0.046); bone(b, c, 0.028, 0.040); bone(c, e, 0.024, 0.034); q = [(e[0] - 0.052, e[1] + 0.03), (e[0] - 0.045, e[1] - 0.07), (e[0], e[1] - 0.14), (e[0] + 0.045, e[1] - 0.07), (e[0] + 0.052, e[1] + 0.03)]; P.poly(q, N, 0.018); t.append(q + [q[0]])
        for x in (0.43, 0.57):
            bone((x, 0.68), (x, 0.54), 0.034, 0.048); bone((x, 0.56), (x + 0.005, 0.66), 0.030, 0.040); q = [(x - 0.045, 0.66), (x + 0.045, 0.66), (x + 0.040, 0.755), (x, 0.79), (x - 0.040, 0.755)]; P.poly(q, N, 0.014)
        bone((0.27, 0.86), (0.38, 0.75), 0.030, 0.042); bone((0.38, 0.75), (0.56, 0.80), 0.028, 0.038); q = [(0.55, 0.755), (0.64, 0.775), (0.68, 0.815), (0.63, 0.845), (0.54, 0.84)]; P.poly(q, N, 0.014); t.append(q + [q[0]])
    else:                                                                   # a bat hanging from the top edge, all ears
        P.d.rectangle([0, 0, P.w, P.h], fill=L); P.rays(0.5, 0.75, 14, W)
        for s in (-1, 1):
            P.poly([(0.5 + s * a, b) for a, b in ((0.05, 0.16), (0.30, 0.05), (0.49, 0.22), (0.44, 0.44), (0.47, 0.72), (0.34, 0.60), (0.30, 0.82), (0.18, 0.62), (0.10, 0.70))], K, o); P.line([(0.5 + s * 0.06, 0.20), (0.5 + s * 0.30, 0.08), (0.5 + s * 0.34, 0.58)], M, 0.010); P.line([(0.5 + s * 0.30, 0.08), (0.5 + s * 0.45, 0.66)], M, 0.010); P.line([(0.5 + s * 0.07, 0.0), (0.5 + s * 0.06, 0.16)], K, 0.05)
            g = [(0.5 + s * a, b) for a, b in ((0.06, 0.93), (0.21, 0.90), (0.36, 1.21), (0.20, 1.14), (0.07, 1.02))]; P.poly(g, N, 0.022); t.append(g + [g[0]])
        P.oval(0.5, 0.42, 0.145, 0.27, c=D, o=o); P.oval(0.5, 0.80, 0.205, 0.185, c=D, o=o)
        for q in range(4):
            P.line([(0.44 + 0.04 * q, 0.34), (0.45 + 0.035 * q, 0.42)], M, 0.010)
        for s in (-1, 1):
            P.oval(0.5 + s * 0.085, 0.845, 0.066, c=W, o=0.014); P.oval(0.5 + s * 0.070, 0.830, 0.026, c=K, o=0); P.line([(0.5 + s * 0.02, 0.905), (0.5 + s * 0.16, 0.935)], K, 0.020)
        P.poly([(0.38, 0.745), (0.62, 0.745), (0.58, 0.655), (0.42, 0.655)], K, 0.012); P.teeth((0.39, 0.742), (0.61, 0.742), 5, -0.055, W); P.poly([(0.47, 0.785), (0.53, 0.785), (0.50, 0.760)], K, 0)
    TUBES[k] = t; return P


def tubes():
    if len(TUBES) < 10:
        for k in range(10):
            _cell(k, 1)
    return TUBES


def copied(k, w=410, h=512):
    """Off the office copier: grays become dots, black gets grainy, the neon is rolled on by hand; pasted up in twelve sheets."""
    a = np.asarray(_cell(k, 3).im.resize((w * 2, h * 2), Image.LANCZOS), np.float64) / 255.0; H, V = a.shape[:2]; n = max(H, V); Y, X = np.mgrid[0:H, 0:V] / float(V); g = lambda f, o, s: tg.n01(n, f, o, 300 + 17 * k + s)[:H, :V]                     # noqa: E731
    lum = a @ np.array([0.3, 0.55, 0.15]); sat = a.max(2) - a.min(2); neon = smooth(0.22, 0.34, sat); f, m = g(90, 2, 1), g(4, 4, 2); q = 34.0; u, v = (X * 0.82 + Y * 0.57) * q, (-X * 0.57 + Y * 0.82) * q; r = np.hypot(u % 1 - 0.5, v % 1 - 0.5); dot = smooth(-0.05, 0.05, 0.74 * np.sqrt(np.clip(1 - lum - 0.05, 0, 1)) - r)
    ink = np.where(lum < 0.20, 1.0, np.where(lum > 0.90, 0.0, dot)); ink = np.clip(ink - 0.45 * smooth(0.66, 0.80, f * 0.5 + m * 0.5) * (lum < 0.20), 0, 1); band = 1 + 0.05 * np.sin(Y * 46 + 3 * m)
    gray = mix(np.ones((H, V, 3)) * rgb("#f0eadc"), rgb("#121017"), ink) * band[..., None]; roll = 0.86 + 0.20 * tg.n01(n, 14, 3, 5 + k)[:H, :V]; a = gray * (1 - neon[..., None]) + a * roll[..., None] * neon[..., None]
    rs = np.random.default_rng(40 + k); sx, sy = V // 3 + 1, H // 4 + 1                                # twelve sheets, none quite straight
    for i in range(3):
        for j in range(4):
            y0, x0 = j * sy, i * sx; s = a[y0:y0 + sy, x0:x0 + sx]; s = np.roll(s, (int(rs.integers(-3, 4)), int(rs.integers(-3, 4))), (0, 1)) * rs.uniform(0.90, 1.06); s[:2] *= 0.55; s[:, :2] *= 0.55; a[y0:y0 + sy, x0:x0 + sx] = s
    crease = smooth(0.030, 0.0, np.abs(g(5, 4, 7) - 0.5)); a = a * (1 - 0.22 * crease[..., None]); run = np.repeat(tg.n01(n, 26, 3, 90 + k)[:1, :V], H, 0); a = a * (1 - 0.25 * smooth(0.62, 0.85, run) * smooth(0.1, 0.9, Y))[..., None]
    e = np.minimum(np.minimum(X, 1 - X), np.minimum(Y, H / float(V) - Y)); t = e - 0.045 * g(12, 5, 11) ** 2 - 0.10 * smooth(0.70, 0.86, g(3, 4, 13)) * smooth(0.22, 0.0, e); alpha = smooth(-0.002, 0.004, t); a = mix(a, rgb("#dcd6ca"), smooth(0.014, 0.008, t))
    f8 = lambda z: Image.fromarray((np.clip(z, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((w, h), Image.LANCZOS)                                               # noqa: E731
    return np.asarray(f8(a), np.float64) / 255.0, np.asarray(f8(alpha), np.float64) / 255.0


_C = {}


def cached(k):
    if k not in _C:
        _C[k] = copied(k)
    return _C[k]


def giants(size=2048, seed=0, rev=1, **_):
    A, T = np.zeros((1024, 2050, 3)), np.zeros((1024, 2050))
    for k in range(10):
        a, t = cached(k); r, c = divmod(k, COLS); A[r * 512:r * 512 + 512, c * 410:c * 410 + 410] = a; T[r * 512:r * 512 + 512, c * 410:c * 410 + 410] = t
    f8 = lambda z: np.asarray(Image.fromarray((z * 255 + 0.5).astype(np.uint8)).resize((2048, 1024), Image.LANCZOS), np.float64) / 255.0                              # noqa: E731
    return tg.out(f8(A), None, 0.85, 0.0, 1.0, alpha=f8(T))


def _strew(a, n, hs, seed, tile, dim=1.0, straight=0.0):
    """Paper on a floor: copies of the giants, n of them, hs meters high, turned any way; wraps round the tile."""
    size = a.shape[0]; r = np.random.default_rng(seed); base = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)); big = Image.new("RGB", (size * 3, size * 3)); mask = np.zeros((size, size))
    for q in range(n):
        k = int(r.permutation(10)[0]) if n < 10 else (q * 7 + seed) % 10; art, al = cached(k); h = int(r.uniform(*hs) / tile * size); w = int(h * 0.8); t = Image.fromarray((np.clip(art * dim * r.uniform(0.75, 1.0), 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS); m = Image.fromarray((al * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)
        g = float(r.normal(0, 14) + 90 * r.integers(0, 4)) if straight else float(r.uniform(0, 360)); t, m = t.rotate(g, Image.BICUBIC, expand=True), m.rotate(g, Image.BICUBIC, expand=True); x, y = int(r.uniform(0, size)), int(r.uniform(0, size))
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                base.paste(t, (x + i * size - t.size[0] // 2, y + j * size - t.size[1] // 2), m)
    return np.asarray(base, np.float64) / 255.0


def bills(size=512, seed=8, rev=1, **_):
    """The flat roofs, 9 m a tile: years of posters trodden into the tar."""
    X, Y = nz.grid(size); f, m = tg.n01(size, 50, 3, seed), tg.n01(size, 3, 5, seed + 1, warp=0.5); a = np.ones((size, size, 3)) * rgb("#2a2436") * (0.7 + 0.6 * f)[..., None]; a = _strew(a, 46, (1.7, 2.9), seed, 9.0, 0.96, 1.0)
    worn = smooth(0.60, 0.72, tg.n01(size, 6, 5, seed + 3, warp=0.6)); a = mix(a, rgb("#2c2638"), worn * 0.85); a = a * (0.66 + 0.30 * m + 0.12 * f)[..., None]; return tg.out(np.clip(a, 0, 1), None, 0.85, 0.0, 1.0)


def street(size=512, seed=26, rev=1, **_):
    """The wet street, 12 m a tile: ultraviolet tar, rain lying on it in long patches, handbills nobody picked up."""
    X, Y = nz.grid(size); f = tg.n01(size, 60, 3, seed); m = tg.n01(size, 3, 5, seed + 1, warp=0.6); k = tg.n01(size, 12, 4, seed + 2); a = np.ones((size, size, 3)) * np.array([0.30, 0.26, 0.42]) * (0.72 + 0.34 * f + 0.20 * k)[..., None]
    wet = smooth(0.50, 0.58, m); rip = 0.5 + 0.5 * np.sin(2 * math.pi * (14 * Y + 1.2 * tg.n01(size, 5, 3, seed + 7))); shine = np.array([0.66, 0.62, 0.98]) * (0.42 + 0.58 * rip ** 2)[..., None]; a = mix(a, shine, wet * 0.85); edge = smooth(0.012, 0.0, np.abs(m - 0.50)); a = mix(a, rgb("#120d22"), edge * 0.8)
    b = _strew(a, 15, (0.75, 1.15), seed, 12.0, 0.95); a = b * (0.86 + 0.18 * f)[..., None]; crack = tg._cracks(size, seed + 4, 4, 0.010); a = a * (1 - 0.6 * crack)[..., None]
    return tg.out(np.clip(a, 0, 1), None, np.clip(0.80 - 0.45 * wet, 0, 1), 0.0, 1.0)


def sky(path, base):
    """The first coat's night, a little more ultraviolet; the hall's roof still sees the same moon and smoke."""
    a = np.asarray(Image.open(base).convert("RGB"), np.float64) / 255.0; lum = (a @ np.array([0.3, 0.55, 0.15]))[..., None]; H, Wd = a.shape[:2]; e = (0.5 - (np.arange(H) + 0.5) / H)[:, None, None] * 180.0; k = smooth(60, 4, np.abs(e)) * smooth(0.75, 0.45, lum); b = lum * np.array([1.55, 0.72, 2.0]) + a * 0.25 + np.array([0.035, 0.0, 0.06]); a = a * (1 - 0.75 * k) + b * 0.75 * k
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path, quality=93)


if __name__ == "__main__":                                                  # contact sheets to look at
    import os
    import sys
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); im8 = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))                                                # noqa: E731
    g = giants(); al = g.get("alpha"); a = g["albedo"][..., :3]; al = al if al is not None else np.ones(a.shape[:2]); im8(a * al[..., None] + rgb("#6a4438") * (1 - al[..., None])).save(os.path.join(out, "giants.png")); s = Image.new("RGB", (1030, 512)); s.paste(im8(bills()["albedo"]), (0, 0)); s.paste(im8(street()["albedo"]), (518, 0)); s.save(os.path.join(out, "floors.png"))
