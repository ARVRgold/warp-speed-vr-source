#!/usr/bin/env python3
"""How restless is a clip: flash turns (flash.py's rule) in windows of 1.5 s, to choose a calm piece.   calm.py <clip id>..."""
import subprocess, sys, re, os, tempfile
H = os.path.dirname(os.path.abspath(__file__)); C = H + "/../../../deliverables/trailer-040/clips/"
for i in sys.argv[1:]:
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", C + i + ".mp4"], capture_output=True, text=True).stdout)
    row = []
    for k in range(int((d - 1.4) / .5) + 1):
        with tempfile.NamedTemporaryFile(suffix=".mp4") as t:
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(k * .5), "-t", "1.5", "-i", C + i + ".mp4", "-vf", "scale=128:72:flags=area", "-crf", "8", "-preset", "ultrafast", t.name])
            row.append(re.search(r"most ([\d.]+)", subprocess.run([sys.executable, H + "/flash.py", t.name], capture_output=True, text=True).stdout).group(1))
    print(i, " ".join(f"{k * .5:.1f}:{v}" for k, v in enumerate(row)))
