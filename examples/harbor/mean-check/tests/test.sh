#!/bin/sh
set -eu
mkdir -p /logs/verifier
printf 0 > /logs/verifier/reward.txt
if python /tests/check.py /app/answer.json; then printf 1 > /logs/verifier/reward.txt; fi
