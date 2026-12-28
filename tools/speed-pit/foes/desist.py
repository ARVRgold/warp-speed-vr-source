"""DESIST: one half of the firm. Body, paint and clips: _lawyers.py."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _lawyers import build

f = build('desist')
if __name__ == '__main__': f.main()
