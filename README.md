# Postfiatd amendment-governance audit

Commit-pinned audit of postfiatd amendment governance: feature
registry, voting thresholds, majority hold, veto, one-way enablement,
unsupported-enabled path. Pinned upstream postfiatorg/postfiatd
`0085a1ff885d6a446369cf73a4430f75af22be55`.

- `audit.md` — lifecycle inventory with file:line permalinks,
  findings, remediation, claim-to-evidence index.
- `sim/governance_sim.py` — deterministic simulator (modelled
  parameters, labelled): enablement, veto, split-vote stall,
  retired-enabled, unsupported-enabled, pre-fix threshold.
- `evidence/` — unedited sim log + SHA256SUMS covering report,
  scripts, logs.

Reproduce: `bash run_all.sh` (python3 stdlib only). CI runs the same
on a clean runner.
