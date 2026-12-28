"""SOUS ARM a: one of CORDON BLEUGH's arms, see _cbarm.py (same bones, same clips, another tool)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _cbarm import *                                                                                                              # noqa: F401,F403
f = make('cb_arm_a', 'a')
if __name__ == '__main__': f.main()
