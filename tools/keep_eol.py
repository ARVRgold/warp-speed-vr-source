#!/usr/bin/env python3
"""Restores the line endings a tracked file has in HEAD (an edit script that rewrote CRLF as LF makes a noisy diff)."""
import subprocess, sys
names = sys.argv[1:] or subprocess.check_output(['git', 'diff', '--name-only']).decode().split('\n')
for n in filter(None, names):
    try: old = subprocess.check_output(['git', 'show', 'HEAD:' + n], stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError: continue
    if b'\0' in old[:4000]: continue
    try: new = open(n, 'rb').read()
    except FileNotFoundError: continue
    crlf = old.count(b'\r\n') * 2 > old.count(b'\n')
    fixed = new.replace(b'\r\n', b'\n')
    if crlf: fixed = fixed.replace(b'\n', b'\r\n')
    if fixed != new and (crlf or b'\r\n' in new and b'\r\n' not in old):
        open(n, 'wb').write(fixed); print('eol', n)
