#!/bin/sh
set -eu
python - <<'PY'
import json,statistics
v=json.load(open('/app/values.json')); m=statistics.mean(v['observations'])
json.dump({'mean':m,'matches_report':abs(m-v['reported_mean'])<=1e-6},open('/app/answer.json','w'))
PY
