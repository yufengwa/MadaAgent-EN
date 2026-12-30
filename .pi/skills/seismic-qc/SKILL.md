---
name: seismic-qc
description: Defines MadaAgent's build, data, and effect QC for five seismic stages. Use before planning a seismic trial and when verifying RSF, seismic figures, stage handoffs, or production promotion.
---

# Seismic processing QC and acceptance

At GATE, set acceptance items, scope, and level using the [stage deliverable checklist](references/stage-deliverables.md). At VERIFY, record evidence and decisions for actual outputs. Authorization and budget gates still apply after QC passes.

## Level 1 · Three QC levels

- **`build` (build).** Development may stop at this level. Check dependencies, command exit status, actual targets, and readable payloads. Check the effective RSF `in=` pointer. A header alone, an empty file, or an unverified old output is insufficient. Passing establishes buildability.
- **`data` (data and figures).** Formal deliverables must reach at least this level, which includes `build`. Check valid payload bytes, axes, sampling, units, trace counts and stable IDs, pairing and binning, finite values, and signal in valid areas. Deduplicate payload accounting by `in=`. Distinguish empty bins, placeholder zeros, and measured zeros. Check figure provenance, axes and units, and rendered output for blanks, clipping, or misalignment. Comparisons must use the same source, samples, window, and scale.
- **`effect` (selecting or promoting a branch based on effect).** Build on `data` and use the declared baseline, observation locations, and objective to assess benefit and possible signal damage. Use quantitative evidence or documented visual comparison. No universal percentage improvement applies. Record `SUPPORTED`, `INCONCLUSIVE`, `DEGRADED`, or `NOT_REVIEWED`. For cases where effect does not apply, record `N/A` and follow the deliverable-specific rules.

Declare criteria before trials. Recheck affected conclusions after changing samples, parameters, or upstream inputs. Do not lower criteria after the fact. Freeze rules, samples, and criteria before independent evaluation. Once holdout data is used for tuning it is no longer independent.

### Release, stopping, and records

- Check the layout per the [project conventions](../../../AGENTS.md#tasks-and-authorization). Data acceptance requires separate checks.
- Decide `PASS/HOLD` separately for figures, branch promotion, and data handoff. For example, `data: PASS` and `Effect: INCONCLUSIVE` allow clearly labeled trial figures, with no effect-based promotion. Where effect evidence is required, only `SUPPORTED` allows release. If evidence is insufficient, damage appears, or the trial budget is exhausted, keep the accepted baseline or stop.
- Record `Deliverable`, `QC level`, `QC scope`, `Decision`, `Evidence`, `Effect` (when applicable), and `Handoff` per item in `work/<stage>/trial/qc.md`. Include the actual source and version, samples, parameters, output targets, and check results. Record execution mode, authorized scope, measurements, and estimates. Mark local work `Scope: trial-only`. In a separate `Preview` entry, record the actual command and outcome or why it did not display. Preview cannot replace QC. Record uninvoked previews and conclusions without evidence as unverified.
- Generate receipts through verification, per stage or internal gate, as `<stage-or-gate>.<gate|built|verified>.json`. In new tasks, put them under the corresponding stage's `trial/`. Do not handwrite them, share them across stages, or make the final `SConstruct` consume old receipts. Recognize legacy `work/.qc/`, `.qc/`, and `shot_*` only when resuming. Review ungraded legacy records against actual evidence before assigning `data` or `effect`. Use existing Madagascar/SCons capabilities or small, reviewable verification logic. Do not substitute newly invented processing operators for verification.

## Level 2 · Acceptance by stage

Use the [stage deliverable checklist](references/stage-deliverables.md) to check actual sources, samples, and scope. Accept formal products based on their own checks.
