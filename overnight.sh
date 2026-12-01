#!/bin/zsh
# waits for the 9-vertex search, then builds and exactly verifies certificates
cd ~/Documents/obstacle_number
while kill -0 84416 2>/dev/null; do sleep 30; done
.venv/bin/python certify.py results/n9.found.jsonl results/n9.certs.r0.jsonl results/n9.certfail.g6
.venv/bin/python verify.py results/n9.certs.r0.jsonl | tail -5
echo PIPELINE_DONE
