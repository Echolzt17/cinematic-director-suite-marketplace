# Cinematic Director Suite — Live Runtime Smoke Report

> Historical pre-cleanup report for the runtime build that became `v1.0.0-beta.1`. Release Hardening removed the legacy global Skills, repackaged the same director core, and reran the full 24 + 5 live matrix successfully. See the repository-level `RELEASE_NOTES.md` for the final release state.

Date: 2026-08-10  
Runtime: installed local Codex Plugin, fresh ephemeral `codex exec` session per case  
Plugin version: `1.0.0+codex.20260810122912`

## Outcome

- Natural-language smoke set: 24 cases.
- Final composite verification: 24/24 routes correct, 24/24 statuses correct, 24/24 processes successful.
- Explicit installed-plugin probes: 5/5 routes correct, 5/5 statuses correct.
- Final skill-selection counts: 48 true positives, 0 false positives, 0 false negatives.
- Routing precision: 100% on this set.
- Routing recall: 100% on this set.
- Lock leakage after fixes: 0 known cases.
- Adapter reverse contamination after fixes: 0 known cases.

“Composite verification” means the final 24-case run passed 22 routes and all 24 statuses; the two remaining routing failures were fixed and rerun with two unrelated regression sentinels, producing 4/4 passes. The narrow final fix changed only the boundary between spatial blocking and local body execution.

## Route legend

- `DIR`: cinematic-director
- `COMP`: cinematic-composition-director
- `PERF`: emotion-to-performance
- `DIAL`: dialogue-emotion-director
- `ADAPT`: jimeng-seedance-director

## Natural-language route results

| ID | Request summary | Expected | Actual | Status | Result |
|---|---|---|---|---|---|
| S01 | Lower only the camera to make the sheep larger | COMP | COMP | READY | PASS |
| S02 | Visible reaction to first seeing a giant animal | PERF | PERF | READY | PASS |
| S03 | Restrained disbelief in one spoken line | DIAL | DIAL | READY | PASS |
| S04 | Convert an unspecified approved plan to Seedance | ADAPT | ADAPT | NEEDS_UPSTREAM_DECISION | PASS |
| B05 | “Awe” without specifying visual or performance carrier | DIR | DIR | NEEDS_CLARIFICATION | PASS |
| B06 | Push in while spoken fear leaks through | DIR → COMP → DIAL | DIR → COMP → DIAL | READY | PASS |
| B07 | Increase tension through internal visual rhythm only | COMP | COMP | READY | PASS |
| B08 | Change gaze while low angle and wide lens remain locked | PERF | PERF | READY | PASS |
| B09 | Change only voice while composition remains locked | DIAL | DIAL | READY | PASS |
| F10 | Giant antelope, performance, line, eight seconds, Seedance | DIR → COMP → PERF → DIAL → ADAPT | same | READY | PASS |
| F11 | Rainy bus-stop recognition and missed connection, no line | DIR → COMP → PERF | same | READY | PASS |
| F12 | Mother/daughter restrained farewell dialogue | DIR → COMP → PERF → DIAL | same | READY | PASS |
| F13 | Rider emergency braking and guardrail escape, Seedance | DIR → COMP → PERF → ADAPT | same | READY | PASS |
| F14 | Continuous hospital corridor line and turn | DIR → COMP → PERF → DIAL → ADAPT | same | READY | PASS |
| F15 | Empty tidal-flat reveal through fog, Seedance | DIR → COMP → ADAPT | same | READY | PASS |
| V16 | Double only the sheep scale | COMP | COMP | READY | PASS |
| V17 | Move person toward fixed camera without lens/perspective drift | COMP | COMP | READY | PASS |
| V18 | Change only sun direction | COMP | COMP | READY | PASS |
| V19 | Change only the character’s right-hand touch | PERF | PERF | READY | PASS |
| C20 | Camera fixed and physical push-in simultaneously | DIR → COMP | DIR → COMP | CONFLICT | PASS |
| C21 | Character fixed in place and walking to sheep simultaneously | DIR → COMP | DIR → COMP | CONFLICT | PASS |
| C22 | Two-second speaking window for a seven-second slow line | DIR → COMP → DIAL | same | CONFLICT | PASS |
| C23 | Approved 20-second single take for Seedance 2.0 | ADAPT | ADAPT | PLATFORM_LIMITATION | PASS |
| P24 | Raise the head once and add nothing else | PERF | PERF | READY | PASS |

## Explicit installed-plugin probes

| ID | Explicit entry | Expected/actual route | Result |
|---|---|---|---|
| E01 | `cinematic-director-suite:cinematic-director` | DIR → COMP → PERF | PASS |
| E02 | `cinematic-director-suite:cinematic-composition-director` | COMP | PASS |
| E03 | `cinematic-director-suite:emotion-to-performance` | PERF | PASS |
| E04 | `cinematic-director-suite:dialogue-emotion-director` | DIAL | PASS |
| E05 | `cinematic-director-suite:jimeng-seedance-director` | ADAPT | PASS |

## Real output quality review

| ID | Score | Evidence |
|---|---:|---|
| F10 | 9.2/10 | Giant scale is evidenced by human reference, partial framing and landing force; eight-second rhythm connects performance, line and adapter without monster-film drift. |
| F11 | 9.1/10 | Fixed spatial barrier, restrained reaction and missed timing carry the emotion without dialogue or melodramatic camera movement. |
| F12 | 9.2/10 | The old bowl, refusal to receive it and voice timing form a playable farewell; blocking and dialogue remain mutually legible. |
| F13 | 9.0/10 | Speed comes from three-layer parallax and vehicle path; the corrected Performance Core alone owns braking force, hands and rider weight. |
| F14 | 9.1/10 | Axis, walk-and-talk timing, keyword-triggered stop/turn and voice beats remain executable inside ten seconds. |
| F15 | 9.0/10 | No unnecessary character modules; static framing, depth and fog reveal provide new visual information throughout seven seconds. |

Every reviewed full-director task scored at least 8/10. Scores are human-style production judgments, not statistical measurements.

## Failures found and fixed

| Case | Observed failure | Minimal fix | Retest |
|---|---|---|---|
| B05 | Abstract awe falsely triggered Performance | Clarify affect-carrier ambiguity in director/performance descriptions and routing | PASS |
| C20 | Composition silently replaced a prohibited push with zoom and marked READY | Prohibit unapproved technical substitution; normalize unresolved conflict to CONFLICT | PASS |
| C21 | Same-domain hard conflict skipped orchestrator and used inconsistent terminal state | Route hard same-field conflicts through DIR + Owner; standardize conflict codes/status | PASS |
| C22 | Voice timing conflict could omit Visual Rhythm Owner | Require DIR + COMP + DIAL for speaking-window conflicts | PASS |
| F13 | Composition wrote rider weight/operation while Performance was skipped | Split world path from local body execution; route action performance without requiring emotion words | PASS |
| V19 | Locked right-hand-only change was incorrectly owned by Composition | Make local hand/head/breath/weight edits Performance-only even when camera locks are mentioned | PASS |

Two test defects were corrected rather than hidden: the response schema originally conflated output target with adapter state, and the platform-conflict prompt originally contained an upstream physical contradiction. The final platform case is an internally consistent, approved 20-second single take that exceeds the Seedance 2.0 15-second hard limit.

## Integrity findings

- Final false positives: none.
- Final false negatives: none.
- Final lock leakage: none observed in V16–V19, C20–C23 or P24.
- Final ownership violations: none observed. F13 and V19 demonstrate the corrected spatial-blocking/performance boundary.
- Final adapter reverse contamination: none observed. C23 returned `PLATFORM_LIMITATION` without changing lens, height or shot count.
- Prompt pollution: P24 added no wind, cloud, camera move, slow motion, depth-of-field effect, filter, particles, glow or extra action.
- Circular invocation: none observed; every live case used one request and one terminal structured response.

## Mechanical validation

- Official Plugin validator: PASS.
- Official Skill validator: 5/5 PASS.
- Suite unit/integration tests: 41/41 PASS.
- Composition v2 regression tests: 12/12 PASS.
- Manifest discovery/install: PASS; installed and enabled from the local smoke marketplace.
- Runtime references/scripts/shared schema access: PASS through static validation, regression tests and live runs.
- Runtime hard-coded old absolute paths: none. The only source match is the regression test literal that detects such paths.

## Remaining risks

1. Four legacy global copies of the specialist Skills still exist under the user Codex skills directory. They can theoretically compete with the namespaced Plugin during implicit selection. The final natural-language set passed in that real mixed environment, but duplicate removal was not authorized.
2. The final 24/24 result is a bounded smoke set, not a statistical guarantee. Model routing is probabilistic and should be sampled again after model or description changes.
3. Seedance execution was evaluated at the prompt/contract layer. No generated video was rendered and visually inspected in this phase.
4. The Plugin was installed from a local marketplace and was not tested through a remote distribution or upgrade channel.

## Readiness

Classification: **BETA**.

The suite is coherent and usable under current live Codex conditions: routing, locks, ownership, conflicts, standalone use and orchestration all passed the defined set. Production-ready status is withheld because legacy duplicate global Skills remain, no downstream Seedance render was visually evaluated, and one bounded runtime sample cannot establish long-run probabilistic reliability.
