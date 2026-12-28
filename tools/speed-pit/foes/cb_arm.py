"""SOUS ARM: the same as cb_arm_a (cleaver), for code that knows only one arm. See _cbarm.py."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _cbarm import *                                                                                                              # noqa: F401,F403
f = make('cb_arm', 'a')
if __name__ == '__main__': f.main()
