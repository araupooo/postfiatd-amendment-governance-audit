# Postfiatd amendment-governance audit

Pinned upstream: `postfiatorg/postfiatd`
`0085a1ff885d6a446369cf73a4430f75af22be55`. Permalinks to that commit;
lines verified with `grep -n` on a local checkout.

## Lifecycle inventory

| Element | Evidence |
|---|---|
| Feature registry (95 XRPL_FEATURE/XRPL_FIX entries counted by grep) | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/include/xrpl/protocol/detail/features.macro |
| Pre-fix majority threshold 204/256 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/include/xrpl/protocol/SystemParameters.h#L83 |
| Post-fix threshold 67/100 (after fixAmendmentMajorityCalc) | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/include/xrpl/protocol/SystemParameters.h#L85 |
| Majority must hold 2 weeks | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/include/xrpl/protocol/SystemParameters.h#L88 |
| Enabled is a one-way switch | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/misc/detail/AmendmentTable.cpp#L297-L302 |
| Vetoed amendment: server will not vote to enable it | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/misc/detail/AmendmentTable.cpp#L289-L294 |
| Threshold selection by fixAmendmentMajorityCalc state | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/misc/detail/AmendmentTable.cpp#L328-L340 |
| Veto/unveto persisted in DB; config [veto_amendments] parsed | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/misc/detail/AmendmentTable.cpp#L439-L621 |
| Unsupported-enabled tracking (amendment-blocked path) | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/misc/detail/AmendmentTable.cpp#L429-L434 |

## Simulator (modelled behaviour, labelled)

`sim/governance_sim.py` models thresholds/hold/one-way enablement
with 1 interval = 1 day (2-week hold = 14 intervals). It is a model
of the documented parameters, not upstream code execution. Cases in
`evidence/sim.log`: enablement (30/35 votes, threshold 24 post-fix,
enabled after hold), veto (server never votes), split-vote stall
(20/25 alternating never holds), retired-enabled (enabled stays
enabled at 0 votes), unsupported-enabled (amendment-blocked),
pre-fix-threshold (25/35 fails 204/256 threshold of 28).

## Findings (severity)

1. **HIGH** — Enablement is irreversible (AmendmentTable.cpp#L297):
   a bad amendment cannot be rolled back by governance; only a new
   fix amendment or hard fork. Pre-enablement review is the only gate.
2. **MEDIUM** — Threshold regime change (204/256 → 67/100,
   SystemParameters.h#L83-L85) lowers the bar from ~80% to 67%;
   a 35-validator set needs 24 votes post-fix vs 28 pre-fix
   (simulator pre-fix case). Operators must know which regime a
   given vote is counted under.
3. **MEDIUM** — Veto is per-server and silent: a vetoed amendment
   simply never gets that server's vote (AmendmentTable.cpp#L294);
   there is no on-ledger veto signal, so stall diagnosis requires
   off-ledger coordination.
4. **MEDIUM** — Unsupported-enabled leads to amendment-blocked
   state (AmendmentTable.cpp#L429): nodes that lag upgrades are
   excluded rather than degraded, making upgrade lag a liveness risk.
5. **LOW** — 95 registered features/fixes increase audit surface;
   retired features remain in the registry macro with no expiry
   metadata in the pinned tree.

## Remediation

Publish per-amendment vote dashboards (which regime, current count,
hold start), require a public review window before servers un-veto,
alert on amendment-blocked risk when majority forms for unsupported
features, and annotate retired registry entries with retirement date.

Claim-to-evidence: each inventory row → permalink above; each
simulator claim → `evidence/sim.log` case line; digests →
`evidence/SHA256SUMS` covering this report and scripts. Untestable
here: live validator voting behaviour, flag-ledger timing on the
real network (modelled as daily intervals).
