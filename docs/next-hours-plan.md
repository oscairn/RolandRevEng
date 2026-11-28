# Next few hours plan

2026-11-19. Goal-directed orchestration (G2 decode surface → G3 emulator → G1
engines). Following W2/W3 (families catalogued, `5d52` two-candidate) the
bottleneck is the unresolved packet-family decode; this shift attacks it on three
parallel fronts, each an isolated worktree merged back to `deepseek`.

## Standing method
One subagent per work-package, own git worktree/branch from `deepseek`, merged
back by the orchestrator after review + tests. Fail-closed: admit an exact DSP
sequence profile only with an independent native + packet/port proof and a
regression test. Catalogue with exact limits otherwise. `local/` corpus + `.venv`
symlinked into each worktree.

## Wave 1 — three parallel agents

| WP | Target | Why now (existing anchor) | Feeds |
|---|---|---|---|
| W4 | Decode one condition/control family with native anchoring → attempt a 20th exact profile | `condition-fields-and-implicit-return-study.md` already ties 4 contexts to exact width-2 fields (`1052`/`ae54`/`7050`/`fe50`) via constructor records + native loads | G2 Track 2, G3 decode surface |
| W5 | LINEDRIVE quantized nonlinear prefix `00e..13e` | `line-prefix-shaping-study.md` recovered signed-shift wrap, sign-mode boundary, binary32 live coeffs, FMA kernels; `line-state-and-history-study.md` covers ring/context | G3 emulator target (LINEDRIVE primary) |
| W6 | Implicit call/return + saved continuation (smallest global G3 blocker) | `condition-fields-and-implicit-return-study.md` + `jdmlt_sequence` selector/store provenance; `0080`/`00f8` return lead | G3 (complete stock placeholder), G1 (launch/return wrapper) |

Assignment split to avoid shared-file collisions: W4 → headers/condition families
(own tool `tools/condition_profile_study.py`); W5 → LINEDRIVE packet prefix + its
native peaks (own tool, LINEDRIVE-specific); W6 → call/return/kernel (own tool,
does not touch header_study beyond reading).

## Success criteria per WP
- A new exact DSP sequence profile admitted (native+packet proof, test, 20th
  number) — the jackpot; OR a precise catalogued boundary with no admission.
- New tool + focused tests + study doc, deterministic, corpus digests pinned.
- Commit on its worktree branch; orchestrator reviews, runs tests, merges to
  `deepseek`, prunes worktree.

## Timing (rough, unattended)
Hr 0–2: W4/W5/W6 agents run in parallel; orchestrator reviews input anchors and
stays out of their way.
Hr 2–3: review each merge (tests in merged tree), reconcile docs (goals-roadmap,
checklist, research-queue), rebuild trail, prune worktrees.
Hr 3+: decide next wave from results: a landed profile unlocks more LINEDRIVE
prefix work; otherwise continue family decode or pivot to hardware-track item 6.

## Exit condition for the shift
Every WP cleanly merged and recorded; checklist Track 2/3/9 and goals-roadmap
updated with exact changes; no 20th profile claimed without its test passing in
the merged `deepseek`.

## Orchestration hazard (learned 2026-11-19, W6 merge)
Agents working in worktrees see `.venv`/`local` as untracked because they are
symlinked in. If an agent `git add -A` commits them, the merge brings tracked
`.venv`/`local` **symlinks** that, checked out over the untracked real dirs, replace
them (git removes the dir to place the file) and the local corpus is lost (the
symlink points back at itself). **Rule: at every agent-branch merge, drop the
tracked `.venv`/`local` symlinks first** — `git rm --cached .venv local` before
committing the merge (W6 already done). **Cause not reproduced:** on review no
commit reachable from any branch tracks `local` or `.venv`
(`git log --all -- local .venv` prints nothing), so the mechanism above is the
agents' account, not shown by history. The rule was also broken 13 minutes later
by `6a456f9`, which committed two `.claude/worktrees` copies (untracked since). `zen_arm64` is recoverable from
Drive `Roland/Reference inputs/` (digest-pinned `b8ba7f41…`); `b0c1a`/`b1c1a` and
`crossmodel/*` re-derive from `Roland/Firmware/<model>/*.zip`
(`bmc*_MI078_C1A_up.bin` members of `fantom060708_sys_v108.zip`'s `_DATA_FNTM0`).
