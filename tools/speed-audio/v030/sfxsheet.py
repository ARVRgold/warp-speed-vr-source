"""Pictures of the shipped cues, as they are on disk. run.sh sfxsheet.py out_prefix"""
import json, sys
import soundfile as sf
import ear
from songlib import SA
K = sorted(json.load(open('sfx30_report.json'))); n = (len(K)+1)//2
for i in (0, 1): ear.sheet([(k, sf.read(SA/f'SpeedAudio/{k}.wav', dtype='float32')[0]) for k in K[i*n:i*n+n]], f'{sys.argv[1]}{i+1}.png', cols=8, width=190)
