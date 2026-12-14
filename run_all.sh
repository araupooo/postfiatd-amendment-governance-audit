#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 sim/governance_sim.py | tee evidence/sim.log
sha256sum audit.md README.md sim/governance_sim.py evidence/sim.log \
  > evidence/SHA256SUMS
cat evidence/SHA256SUMS
echo "run_all=PASS"
