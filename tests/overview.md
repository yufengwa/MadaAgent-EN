# MadaAgent execution and quality rules for developers

Use this document to find the applicable rule. It adds no execution or acceptance requirements. Identify the rule owner before editing the source document and tests. **The documents set the standards. The actual outputs and QC evidence of a task determine whether it passes.**

## Where to find the rules

- **Authorization and scope.** [AGENTS.md](../AGENTS.md) covers authorization, confirmation and managed modes, stopping points, resuming tasks, overwrites, and cleanup. Managed mode reduces repeated confirmation while preserving the budget and QC gates.
- **Deliverables.** The [five-stage deliverable checklist](../.pi/skills/seismic-qc/references/stage-deliverables.md) defines the outputs and their acceptance criteria. Processing, Plotting, and QC use the same deliverable IDs. IDs are separate from SCons targets, and tasks can cover fewer than five stages.
- **Computation and builds.** [Processing](../.pi/skills/seismic-processing/SKILL.md) covers `GATE → BUILD → VERIFY`, the full-survey time gate, method selection, samples, and data dependencies. See the stage references for operators and parameters. The [build graph conventions](../.pi/skills/seismic-processing/references/build-graphs.md) specify the separation between trial graphs and the final `SConstruct` and how to rebuild accepted results independently.
- **Presentation.** [Plotting](../.pi/skills/seismic-plotting/SKILL.md) specifies figure samples, coordinates, scope, scales, panels, and export. Use the sources declared by Processing and keep the original sample and processing scope when a figure is missing.
- **Acceptance and release.** [QC](../.pi/skills/seismic-qc/SKILL.md) defines `build`, `data`, and `effect` (where applicable), plus evidence records. Decide figure acceptance, branch promotion, and downstream handoff separately.
- **Conclusions.** [Report](../.pi/skills/report-writing/SKILL.md) covers report scope, figure references, evidence, and limitations. Reporting does not reassess upstream effects or authorize additional processing.

[README.md](../README.md) explains startup, task layout, and usage. [`.pi/APPEND_SYSTEM.md`](../.pi/APPEND_SYSTEM.md) is the role prompt. Stage-specific acceptance criteria are in the checklist.

## Acceptance by stage

Use this summary to locate the relevant checks. The deliverable checklist sets the specific criteria.

1. **[Acquisition geometry](../.pi/skills/seismic-qc/references/stage-deliverables.md#geometry-coverage).** Accept the four figure types separately. Check full-survey coordinate sets, receivers for each representative shot, and `sum(fold)` against actual binned trace counts. Check geometric accuracy and completeness. Improvement is outside this check.
2. **[Prestack](../.pi/skills/seismic-qc/references/stage-deliverables.md#prestack-shot-ab).** Assess the whole-shot comparison, processing effect, and [CMP handoff](../.pi/skills/seismic-qc/references/stage-deliverables.md#prestack-cmp-handoff) separately. When data and figures pass but the effect is inconclusive, clearly labeled local diagnostic figures may be delivered. Keep the trial branch local and retain the accepted baseline if needed.
3. **[Velocity and stacking](../.pi/skills/seismic-qc/references/stage-deliverables.md#velocity-picks).** Accept picks, models, trial line stacks, and production stacks separately. Modeling and trial stacks alone leave production incomplete and do not qualify as poststack inputs.
4. **[Poststack and attributes](../.pi/skills/seismic-qc/references/stage-deliverables.md#poststack-ab).** Use the same accepted stack as baseline. Check both branches for source, scale, and coverage. 3D operator parameters require 3D trials. Check the specified amplitude source, units, scope, and validity mask separately for [attributes](../.pi/skills/seismic-qc/references/stage-deliverables.md#poststack-attributes).
5. **[Technical report](../.pi/skills/seismic-qc/references/stage-deliverables.md#report-delivery).** Trace conclusions to the current task's figures and QC records. Distinguish local from full-survey work, measurements from estimates, and completed from unrun work.

## Verifying rule changes

- Identify the owner of the problem first. See `AGENTS.md` for unauthorized execution, the checklist for missing deliverables, Processing for computation, Plotting for incorrect sources or scales, QC for incorrect release decisions, and Report for overstated conclusions. Maintain each rule in one place.
- When adding or changing deliverables, check that processing, plotting, and acceptance still trace through the same IDs. [`test_stage_deliverables.py`](test_stage_deliverables.py) checks stage assignment, order, and links. Processing and judgment quality require behavioral checks.
- Use the [behavioral acceptance checklist](agent-acceptance.md) in a fresh session and an isolated small task. Inspect actual calls, outputs, and `work/<stage>/trial/qc.md`. Cover both expected progression and expected stops, such as releasing local figures while keeping the branch local. Automated tests use no existing survey tasks or historical outputs.
