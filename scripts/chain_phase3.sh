#!/bin/bash
# Phase 3 chain: wait for the Llama run to end, then run Phi-4 (2 slots, 2 workers), then stop the server.
# Resumable: a run that stops early is restarted (up to 3 times) and skips finished conversations.
# Log: results/chain_phase3.log      Start it with:  bash scripts/chain_phase3.sh
cd "$(dirname "$0")/.." || exit 1
PY=.venv/bin/python
LOG=results/chain_phase3.log
TARGET=1545   # 103 problems x 3 settings x 5 runs
say() { echo "$(date '+%F %T') $*" | tee -a "$LOG"; }

done_count() {  # finished conversations without an error in a log file
  $PY - "$1" <<'EOF'
import json, sys
keys = set()
try:
    for line in open(sys.argv[1], encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            if not r.get("error"):
                keys.add((r["problem_id"], r["setting"], r["run_id"]))
except FileNotFoundError:
    pass
print(len(keys))
EOF
}

run_model() {  # run_model <model> <workers>: repeat until all conversations are logged (max 3 restarts)
  local model=$1 workers=$2 n
  for attempt in 1 2 3 4; do
    n=$(done_count "results/logs/repro_$model.jsonl")
    [ "$n" -ge "$TARGET" ] && { say "$model: all $TARGET conversations are logged"; return 0; }
    [ "$attempt" -gt 1 ] && say "$model: $n of $TARGET logged; restarting its run (restart $((attempt - 1)) of 3)"
    caffeinate -i $PY src/run_conversations.py --phase repro --model "$model" --settings full concat sharded \
      --runs 5 --workers "$workers" >> "results/repro_$model.out" 2>&1
  done
  n=$(done_count "results/logs/repro_$model.jsonl")
  [ "$n" -ge "$TARGET" ] && return 0
  say "$model: only $n of $TARGET after 3 restarts; stopping the chain here"
  return 1
}

say "chain started: waiting for the Llama run to end"
while pgrep -f "run_conversations.py --phase repro --model llama3.1-8b" > /dev/null; do sleep 60; done
say "Llama run process ended"
run_model llama3.1-8b 4 || exit 1

say "stopping the Llama server, starting Phi-4 with 2 slots"
pkill -f "llama-server -m .*llama3.1-8b"
sleep 8
$PY scripts/serve.py phi4 --slots 2 >> results/serve_phi4.log 2>&1 &
for i in $(seq 1 60); do
  curl -s -m 3 http://127.0.0.1:8080/v1/models | grep -q phi4 && break
  sleep 5
done
curl -s -m 3 http://127.0.0.1:8080/v1/models | grep -q phi4 || { say "Phi-4 server did not start (see results/serve_phi4.log)"; exit 1; }
say "Phi-4 server is up; starting the Phi-4 run"
run_model phi4 2
status=$?
pkill -f "llama-server -m .*phi4"
say "Phi-4 server stopped. Chain finished (exit $status). Next: python scripts/phase3_report.py"
exit $status
