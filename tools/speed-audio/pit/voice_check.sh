#!/bin/bash
N=/home/you/miniconda3/envs/mambatm/lib/python3.11/site-packages/nvidia; export LD_LIBRARY_PATH=$N/cublas/lib:$N/cudnn/lib PY=/home/you/miniconda3/envs/meeting-transcribe/bin/python
exec "$(dirname "$0")/sfx_run.sh" "$(dirname "$0")/voice_check.py" "$@"
