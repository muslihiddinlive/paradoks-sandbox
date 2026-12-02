#!/usr/bin/env bash
cd "$(dirname "$0")"
esc() { tail -c 3500 "$1" 2>/dev/null | tr -d '\r' | sed ':a;N;$!ba;s/%/%25/g;s/\n/%0A/g'; }
bash start.sh > start.log 2>&1 &
SP=$!
for i in $(seq 1 120); do grep -q "SANDBOX_URL=" start.log && break; sleep 1; done
echo "::warning title=START_LOG::$(esc start.log)"
echo "::warning title=AGENT_OUT::$(esc agent.out)"
echo "::warning title=TUNNEL_LOG::$(esc tunnel.log)"
PY="$(command -v python3 || command -v python)"
"$PY" selftest.py
echo "SELFTEST_EXIT=$?"
kill $SP 2>/dev/null
exit 0
