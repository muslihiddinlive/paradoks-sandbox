#!/usr/bin/env bash
cd "$(dirname "$0")"
esc() { tail -c "${2:-3500}" "$1" 2>/dev/null | tr -d '\r' | sed ':a;N;$!ba;s/%/%25/g;s/\n/%0A/g'; }
PY="$(command -v python3 || command -v python)"
"$PY" selftest.py > selftest.out 2>&1
RC=$?
echo "SELFTEST_EXIT=$RC"
grep -v '^::notice' selftest.out > selftest.clean 2>/dev/null
echo "::warning title=SELFTEST_OUT::exit=$RC%0A$(esc selftest.clean 3800)"
echo "::warning title=AGENT_OUT::$(esc agent.out 1500)"

exit 0
