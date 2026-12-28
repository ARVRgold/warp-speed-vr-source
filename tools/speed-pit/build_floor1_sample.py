#!/usr/bin/env python3
"""The smallest floor that uses every kind of shape: a template for new floors and a test of the kit. Never installed.
    /home/you/ashfall/campaign/speed/pit/floors/bake.sh build_floor1_sample.py [--plan | --fast]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitkit as pk  # noqa: E402
import pitkit_paint as paint  # noqa: E402
from pitkit import across, along, flat, ngon, rect, switch, vault  # noqa: E402,F401

K = pk.Pit("sample", "SAMPLE", __file__); K.cover = "02-a"


def plan(k):
    R, D = k.room, k.door
    R("01", "PIPE", rect(-1.6, 0, 1.6, 14), 3.2, roof=vault("z", 0, 1.6, 1.6, 3.2, 10), ground=across("z", 0, [(-1.6, 1.0), (-1.2, 0.35), (-0.8, 0.0), (0.8, 0.0), (1.2, 0.35), (1.6, 1.0)]), wall=("tin", "#7fc4b4"), floor=("tin", "#5fa094"), ceil=("tin", "#8fd0c0"), light="#a8fff0", level=0.6, amb=("#3f6f9a", 0.45), hero="a round pipe")
    R("02", "WELL", ngon(0, 24.5, 10, 8, 22.5), 8.0, roof=pk.cone(0, 24.5, 2, 8, 9, 5, 8), wall=[(1.2, "tin", "#5a4a8a"), (None, "brick", "#c07a4a")], floor=("planks", "#b08a70"), ceil=("tin", "#5a4a8a"), light="#ffb060", level=0.6, amb=("#4a48b0", 0.45), hero="a hall round a hole")
    R("03", "STAIRS", rect(-2, 34.4, 2, 46), 4.0, y=0.0, roof=along("z", [(36, 4.0), (42, 6.0)]), ground=along("z", [(37, 0.0), (41, 1.5)]), wall=("tiles", "#d86a9a"), floor=("concrete", "#b0a090"), light="#ff9ad0", level=0.6, amb=("#7a3f8a", 0.45), hero="a ramp under a rising roof")
    D("01", "02", 0, 14.63, 0, w=2.0, h=2.3); D("02", "03", 0, 34.07, 0, h=2.6, form="arch")
    k.pit("02", ngon(0, 24.5, 2.2, 8, 22.5), 3.0); k.recess("02", 9.24, 24.5, 270, 2.4, 2.4, 1.4)                        # a hole, a niche


def r01(k):
    k.into("01"); k.tube_lamp((0, 3.0, 4), (0, 3.0, 6), "#c8fff0", 8.0, 9.0); k.tube_lamp((0, 3.0, 9), (0, 3.0, 11), "#c8fff0", 8.0, 9.0)
    k.marks("start", [(-0.5, 1.0, 0), (0.5, 1.0, 0), (-0.5, 2.0, 0), (0.5, 2.0, 0)]); k.marks("foe", [(0, 9, 180), (0, 11, 180), (0.4, 6, 180), (-0.4, 7.5, 180)]); k.marks("item", [(0, 5, 0), (0, 8, 0), (0, 12, 0)]); k.mark("exit", 0, 13.2, 0)


def r02(k):
    k.into("02"); k.bell_lamp(0, 5.0, 24.5, 7.8, "#ffc070", 40.0, 14.0, 0.5, 70, "red", 3.0); k.lamp((0, -1.6, 24.5), "#3fd0ff", 6.0, 7.0)
    for i in range(8):                                                       # a rail round the hole, open on two sides
        a, b = ngon(0, 24.5, 2.5, 8, 22.5)[i], ngon(0, 24.5, 2.5, 8, 22.5)[(i + 1) % 8]
        if i not in (1, 5):
            k.rail((a[0], 0, a[1]), (b[0], 0, b[1]), 1.05, "rust")
    k.mass(-8.0, 0, 21.5, -5.0, 1.8, 27.5, ("planks", "#8a5a6a"), top=("planks", "#c09a70")); k.steps((-5.8, 0, 18.4), (-5.8, 1.8, 21.5), 1.4); 
    with k.here(4.6, 19.8, 25):
        k.cartons(1.4, 1.1, 0.9); k.lamp((8.0, 2.4, 24.5), "#ffd890", 5.0, 5.0)
    k.marks("start", [(-0.5, 16.2, 0), (0.5, 16.2, 0), (-0.5, 17.2, 0), (0.5, 17.2, 0)]); k.marks("foe", [(5, 22, 270), (5, 27, 270), (2.5, 31, 180), (-2.5, 31, 180)]); k.mark("high1", -6.5, 24.5, 90, up=2.6); k.marks("item", [(4, 18.5, 0), (6.5, 24.5, 270), (-3, 30.5, 0)]); k.mark("exit", 0, 32.6, 0)


def r03(k):
    k.into("03"); k.bell_lamp(0, 3.2, 36.4, 4.0, "#ff9ad0", 14.0, 9.0, 0.34, 70, "pink"); k.bell_lamp(0, 4.6, 43.6, 6.0, "#ff9ad0", 14.0, 9.0, 0.34, 70, "pink")
    k.marks("start", [(-0.6, 35.6, 0), (0.6, 35.6, 0), (-0.6, 36.6, 0), (0.6, 36.6, 0)]); k.marks("foe", [(-1, 43, 180), (1, 43, 180), (0, 44.4, 180), (0, 40, 180)]); k.marks("item", [(-1.2, 38.5, 0), (1.2, 42, 0), (0, 45, 180)]); k.mark("exit", 0, 45.2, 0)


def assemble(k):
    r01(k); r02(k); r03(k)


def views(k):
    k.view("01-a", "01", (0, 1.65, 1.0), (0, 1.5, 14), 95); k.view("02-a", "02", (0.5, 1.65, 16.0), (0, 1.2, 26), 100); k.view("02-b", "02", (-6.0, 3.45, 26.5), (2, 0, 23), 100); k.view("03-a", "03", (0, 1.65, 35.2), (0, 2.4, 44), 95)


if __name__ == "__main__":
    paint.materials(K); pk.run(K, plan, assemble, views)
