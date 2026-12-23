#!/usr/bin/env bash
# Fetches the original study's tables at the exact version used, into sources/ (not committed).
set -euo pipefail
cd "$(dirname "$0")/.."; mkdir -p sources; cd sources
V=9faa5f657fbe597959ca49daaea811200990ec55
[ -d _onet-tasks ] || git clone -q --filter=blob:none --no-checkout https://github.com/emollick/onet-tasks _onet-tasks
for f in data/jobs.csv data/onet_tasks.csv data/assignments.csv data/factory.csv analysis/results/typical_lines.csv prompts/prompts.json; do
  git -C _onet-tasks show "$V:$f" > "$(basename "$f")"
done
