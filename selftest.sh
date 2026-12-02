#!/usr/bin/env bash
cd "$(dirname "$0")"
bash start.sh > start.log 2>&1 &
SP=$!
for i in $(seq 1 180); do grep -q "SANDBOX_URL=" start.log && break; sleep 1; done
cat start.log
PY="$(command -v python3 || command -v python)"
"$PY" selftest.py
echo "SELFTEST_EXIT=$?"
kill $SP 2>/dev/null
exit 0
