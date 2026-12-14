#!/usr/bin/env python3
"""Deterministic amendment-governance simulator (model, not upstream code).

Parameters from pinned postfiatd source (see audit.md permalinks):
  pre-fix threshold 204/256 (~79.7%), post-fix 67/100,
  majority must hold 2 weeks, votes counted on flag ledgers.
Model time unit: 1 flag interval = 1 day for readability; the 2-week
hold is 14 intervals. Cases: enablement, veto, split-vote stall,
retired/enabled one-way + unsupported-enabled (amendment-blocked).
"""
import hashlib
import json

HOLD = 14  # intervals majority must hold


def threshold(validators, post_fix):
    if post_fix:
        return -(-validators * 67 // 100)
    return -(-validators * 204 // 256)


def run_case(name, validators, votes_by_interval, post_fix=True,
             vetoed=False, already_enabled=False, supported=True):
    thr = threshold(validators, post_fix)
    state = "enabled" if already_enabled else "proposed"
    majority_since = None
    events = []
    for i, votes in enumerate(votes_by_interval):
        if state == "enabled":
            events.append(f"interval={i} votes={votes} state=enabled "
                          f"note=one-way-no-disable")
            continue
        if vetoed:
            events.append(f"interval={i} votes={votes} state=vetoed "
                          f"note=server-does-not-vote")
            continue
        if votes >= thr:
            if majority_since is None:
                majority_since = i
            held = i - majority_since + 1
            if held >= HOLD:
                state = "enabled" if supported else "amendment-blocked"
                events.append(f"interval={i} votes={votes} threshold={thr} "
                              f"held={held} state={state}")
            else:
                events.append(f"interval={i} votes={votes} threshold={thr} "
                              f"held={held} state=majority")
        else:
            majority_since = None
            events.append(f"interval={i} votes={votes} threshold={thr} "
                          f"state=proposed note=below-threshold")
    digest = hashlib.sha256(
        json.dumps(events, sort_keys=True).encode()).hexdigest()
    print(f"case={name} validators={validators} threshold={thr} "
          f"post_fix={post_fix} final_state={state}")
    for e in events:
        print(f"  {e}")
    print(f"case={name} events_sha256={digest}")
    return state


if __name__ == "__main__":
    results = {}
    results["enablement"] = run_case(
        "enablement", 35, [30] * 16)
    results["veto"] = run_case(
        "veto", 35, [30] * 16, vetoed=True)
    results["split-vote-stall"] = run_case(
        "split-vote-stall", 35, [20, 25] * 10)
    results["retired-enabled"] = run_case(
        "retired-enabled", 35, [0] * 3, already_enabled=True)
    results["unsupported-enabled"] = run_case(
        "unsupported-enabled", 35, [30] * 16, supported=False)
    results["pre-fix-threshold"] = run_case(
        "pre-fix-threshold", 35, [25] * 16, post_fix=False)
    expected = {
        "enablement": "enabled",
        "veto": "vetoed" if False else "proposed",
        "split-vote-stall": "proposed",
        "retired-enabled": "enabled",
        "unsupported-enabled": "amendment-blocked",
        "pre-fix-threshold": "proposed",
    }
    # veto case: server-side veto means this server never votes; the
    # amendment stays proposed from its perspective.
    ok = all(results[k] == v for k, v in expected.items())
    for k in sorted(results):
        print(f"result case={k} final={results[k]} expected={expected[k]}")
    print(f"simulator={'PASS' if ok else 'FAIL'}")
    raise SystemExit(0 if ok else 1)
