# Level 1 · Stage trial and final build graphs

## Responsibilities of each graph

- **Stage trial graph.** Create `SConstruct.geometry`, `SConstruct.prestack`, `SConstruct.velocity`, `SConstruct.poststack`, and `SConstruct.report` as needed under a task's `trials/`. Use at most one graph per stage and explicit targets for candidates, trial figures, timing, and QC. Use neither the default name `SConstruct` nor an additional `SConscript`. Run each graph separately from the task root with an explicit command such as `scons -f trials/SConstruct.velocity <declared-trial-target>`. Write candidate data, previews, logs, and receipts only to `work/<stage>/trial/` or task-private scratch. Keep original inputs, accepted upstream data, and formal `figures/` read-only in a trial graph. Reference only existing, accepted inputs from other stages and avoid recursive execution of other trial graphs. Put necessary trial/QC Python helpers in `trials/support/`. Keep loose scripts out of the task root and outside `trials/`. Use ordinary `Flow` without separate wrappers.
- **Final graph.** The task root has a single default `SConstruct`. Run `scons <declared-deliverable-target>` from that root. The graph independently describes the minimum dependencies needed to build **accepted `work/<stage>/figures/` and accepted handoff outputs**. It does not import, execute, or depend on trial graphs or consume candidates, logs, receipts, or finished copies from `trial/`. Keep required intermediates and `Plot` layers in `work/<stage>/build/`, and formal RSF descriptors and reports at the stage root. Use original inputs and necessary registered external inputs read-only. Identify supplied inputs and inputs that require rebuilding.
- **Explicit builds for both graphs.** Use native `Flow`, `Plot`, and `Result`, root-relative targets and explicit sources, and one final `End()` per graph. Use `scons -f` with explicit targets where needed. Avoid targetless `scons`, native Madagascar global `view`, and recursive cleanup. Supply a preview-only `view` as described below. During parsing, do not read future outputs. Keep the main processing graph visible without helpers. Do not run simultaneous builds writing the same target or sharing an SCons signature database. Follow `GATE → BUILD → VERIFY`. Keep trial and QC checks, timing, the 20-minute budget, and release evidence on the trial side or in external verification. Keep diagnostic functions and historical receipts out of the final graph.

## Preview only the current stage

In a new task-root `SConstruct`, add the entry point below before any `rsf.proj` import or build declarations. The example assumes `runs/<task>/`. At other locations, use the actual path to `scripts/preview_stage.py`. Normal builds skip this entry point and have no dependency on preview tools. Keep the final `End()` in the normal build branch.

```python
from SCons.Script import COMMAND_LINE_TARGETS, Return

if 'view' in COMMAND_LINE_TARGETS:
    from pathlib import Path
    from runpy import run_path

    run_path(str(Path('../../scripts/preview_stage.py').resolve()))['register_scons_view']()
    Return()
```

After the stage passes VERIFY, check whether the task-root `SConstruct` declares this isolated entry point. If so, actually run `scons view stage=<stage>` from the task root (Stage 1 uses `geometry`). Posting the command alone does not count. If the entry point is absent or uncertain, **avoid native `view`**. Run `python3 scripts/preview_stage.py <task-directory> <stage>` from the project root without rewriting the old build graph.

Open only existing formal figures in the stage's `figures/`, about three seconds per window. No other target runs. Allow enough time for all windows, wait for the command to return, and record the window count and any failures. An empty figure directory or command failure means preview did not succeed. Do not rerun processing for a preview. See the [plotting conventions](../../seismic-plotting/SKILL.md#level-1-cross-survey-constraints) for the difference between local windows and Pi Web.

## Layout checks in either mode

Declare outputs according to the [README task layout](../../../../README.md#task-layout). Set `DATAPATH`, `TMPDATAPATH`, and tool temporary directories to the task's `scratch/` or another approved dedicated location. Redirect output to named targets to avoid loose files and duplicate full-survey data.

Check the layout under [AGENTS.md](../../../../AGENTS.md#tasks-and-authorization). Correct unpublished output rules for misplaced files. For older tasks, report discrepancies. If a migration is authorized, verify SCons dependencies, RSF `in=`, report figure links, and receipts as part of the move.

## Carrying an accepted trial into the final graph

1. **Trial first, then select deliverables.** Follow [tiered QC](../../seismic-qc/SKILL.md) to record inputs, candidates, scope, budget, and conclusions. Keep targets with only `build` evidence on the development side. Formal figures and data require applicable `data` evidence, and selection or promotion based on effect also needs `effect` evidence for that use. Local comparisons that pass data acceptance can become formal figures labeled `trial-only`, without initiating or claiming full-survey production.
2. **Trace dependencies from the final product.** Put computations and parameters that produce `Result`, exports, or handoff files in their stages. Keep both branches for formal comparisons when necessary. Leave behind unused tuning grids, diagnostics, failed samples, timing, QC assertions, and receipt generation. Record necessary accepted human-reviewed picks, masks, and other non-reproducible choices as retained inputs in `inputs/` or as formal reproducible stage outputs. Document their origin, units, and version. Do not consume them silently from `trial/` or fabricate picks. Where explicit inputs and verified parameters allow rebuilding, use readable generation rules instead of copying finished PDFs or RSF. A successful trial releases the chosen method only. Full-survey targets still require authorization and budget approval. Verify the actual formal outputs before release. A duplicate full-survey run in a trial directory is unnecessary.
3. **Replay independently of trials.** Check syntax and dependencies first. In an isolated small task, verify explicit targets rebuild specified products using only retained inputs, necessary tools, and the final `SConstruct`. Exclude `trial/`, trial graphs, and old receipts. Check that data and figures match the accepted method and scope. Byte-identical metadata in figure files is optional. Record any failed or unverified replay. Acceptance and reruns follow existing authorization. Documentation updates do not trigger processing of historical tasks.

## Keeping the final SConstruct readable

- **Five fixed sections.** Use `Stage 1 · geometry`, `Stage 2 · prestack`, `Stage 3 · velocity`, `Stage 4 · poststack`, and `Stage 5 · report` in upstream-to-downstream order. For unauthorized or undelivered stages, a short comment is enough. Do not add placeholder targets. At the top, say where to run, which inputs are retained, and which deliverable targets can be built.
- **Parameters near their use.** Put common paths and run settings at the top and stage parameters at the start of their stages. Name parameters for their meaning and units. Document inputs, outputs, sources of key settings, and rationales, especially axis order, coordinates, and scope. Keep step-by-step trial logs and large blocks of commented-out candidates out of the graph.
- **Editable rules.** Organize for reading from input through processing to output and figures. Make `Flow`, `Plot`, and `Result` names reflect the step, stage, and relevant line or CMP ID. Use a few transparent loops for repetitive targets. Avoid anonymous numbering, giant dynamic generators, and cross-file jumps. Make it easy to trace parameter changes to the affected deliverables.
