#!/usr/bin/env bash
cd "$(dirname "$0")"
esc() { tail -c 3500 "$1" 2>/dev/null | tr -d '\r' | sed ':a;N;$!ba;s/%/%25/g;s/\n/%0A/g'; }
PY="$(command -v python3 || command -v python)"
"$PY" selftest.py
echo "SELFTEST_EXIT=$?"
echo "::warning title=AGENT_OUT::$(esc agent.out)"
echo "::warning title=TUNNEL_LOG::$(esc tunnel.log)"
exit 0
