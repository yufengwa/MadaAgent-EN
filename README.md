# MadaAgent

MadaAgent is a seismic processing assistant built on Pi and Madagascar. Its main deliverable is a **task-root `SConstruct` that users can read, edit, and rerun independently of Pi**.

## Design

The model interprets the goal, selects operators, and designs trials. Verified Madagascar tools perform the computations. Work backward from the figures and data to be delivered, design comparisons, and use tiered QC to bound trial and error. Improvement need not be demonstrated for every processing step. Trials retain candidates and evidence, while the final script keeps only the dependencies required to rebuild accepted products. Future recursive self-improvement (RSI) will use actual cases to improve the rules offline. The rules stay fixed during a task.

## Project structure

The main directories and files are listed below, omitting individual surveys, tasks, and caches. The project root is separate from survey build directories. Startup alone runs no processing.

```text
MadaAgent/
├── README.md                     # Project overview and user guide
├── AGENTS.md                     # Authorization, execution, and resume rules
├── .pi/
│   ├── APPEND_SYSTEM.md           # Short role prompt appended for Pi
│   ├── settings.json              # Pi settings and official Madagascar skill paths
│   └── skills/
│       ├── seismic-processing/   # Processing methods and SConstruct conventions
│       ├── seismic-plotting/      # Plotting and export
│       ├── seismic-qc/            # Shared stage deliverables and acceptance criteria
│       └── report-writing/        # Technical report writing and delivery
├── data/                          # Read-only survey inputs
├── runs/                          # Task build graphs, outputs, and QC records
├── scripts/
│   ├── interpvel.py                # 3D RMS velocity interpolation
│   ├── check_task_layout.py       # Read-only check of the task layout
│   ├── preview_stage.py           # Sequential preview of existing stage figures
│   └── cleanup.py                  # Preview or remove authorized task outputs
└── tests/                          # Automated regressions and agent acceptance checklist
```

### Task layout

```text
runs/<task>/
├── SConstruct                        # Sole default build graph for accepted deliverables
├── README.md                         # Optional inputs, targets, and replay instructions
├── trials/                           # Optional SConstruct.<stage> files, one per stage, run with -f
│   └── support/                      # Optional trial/QC helpers outside the final graph
├── inputs/                           # Optional retained inputs, frozen picks/parameters, and final report sources
├── work/
│   ├── geometry/                     # Stage 1 · Acquisition geometry
│   ├── prestack/                     # Stage 2 · Prestack shot gathers and CMP handoff
│   ├── velocity/                     # Stage 3 · Velocity analysis, modeling, and stacking
│   ├── poststack/                    # Stage 4 · Poststack processing
│   └── report/                       # Stage 5 · Technical report and plates
└── scratch/                          # Recommended task-local DATAPATH for RSF binary payloads
```

Create stage directories as authorized. Fewer than five may be needed. Apart from tool caches, **keep loose helper `.py` files, tuning JSON, logs, data, and figures out of the task root**. Do not add parallel `sources/`, `Fig/`, or stage alias directories. Keep formal inputs that cannot be regenerated under `inputs/`. Prefer read-only references to original data over copying large volumes. Use `scratch/` for binary payloads and temporary files. Deliverables go elsewhere.

Use the following layout within each `work/<stage>/`.

- `trial/` holds candidate data, previews, logs, `qc.md`, and receipts, including diagnostic logs from the final workflow.
- `build/` holds intermediates and `Plot` layers needed to rebuild the final graph.
- `figures/` holds accepted `Result` figures and exports. Only figure files belong here, including optional plate `.tex` files in the report stage.
- The stage root holds only formal data descriptors, handoff manifests, or the report.

See [build graph layers](.pi/skills/seismic-processing/references/build-graphs.md) for the dependency boundary between trial and final graphs.

Check the task layout from the project root with this read-only command.

```bash
python3 scripts/check_task_layout.py 'runs/<task>'  # Replace with the actual task directory.
```

The command checks structure only. Output acceptance and migration of older tasks are separate.

## Quick start

Install Pi, Madagascar, and SCons. Ensure the `sf*` programs are on `PATH`, set `RSFROOT`, and set a writable `DATAPATH` (prefer the task's own `scratch/`). The processing skill describes optional operator dependencies. Figure exports need `vpconvert` and `epstopdf`. Report PDFs need Pandoc, XeLaTeX, and fonts that support the report language. Adjust the official Madagascar skill paths in [`.pi/settings.json`](.pi/settings.json) for your installation.

Start from the project root and trust the directory when Pi prompts.

```bash
pi --name MadaAgent --no-extensions --no-prompt-templates
```

When submitting a task, specify the input, task directory, desired deliverables, and execution scope, including whether to generate scripts only. The plan lists the deliverables and acceptance levels. After execution, see `work/<stage>/trial/qc.md` for evidence, conclusions, and the scope eligible for handoff.

From the **task root**, run `scons -f trials/SConstruct.<stage> <trial-target>` for trials or `scons <deliverable-target>` to rebuild formal outputs. Use the files and targets actually declared by the task scripts. After changing rules, load them with `/reload` or start a new session. Existing tasks do not rebuild automatically.

After stage acceptance, run `scons view stage=<stage>` (for example, `scons view stage=geometry`) from the task root. It previews only existing figures in that stage, closing each window after about three seconds, without starting a build. See [stage previews](.pi/skills/seismic-processing/references/build-graphs.md#preview-only-the-current-stage) for older tasks and Pi Web.

### Execution modes

**Confirmation mode** is the default and requires approval before builds. Users can explicitly choose **managed mode** to let the agent advance within the approved plan. See [AGENTS.md](AGENTS.md#execution-modes) for approval gates, stopping conditions, and limits shared by both modes.

## Resuming and cleanup

Identify the existing task directory and the scope to resume. This command previews cleanup from the specified stage onward. Replace `N` with a stage number from 1 to 5.

```bash
python3 scripts/cleanup.py 'runs/<task>' --from-stage N
```

Omit `--from-stage` to preview outputs for the whole task. `--reset-task` additionally includes the root `SConstruct` and legacy `qc.py` in the preview. It excludes `inputs/` and `trials/`. Add `--apply` only after authorization under the [cleanup rules](AGENTS.md#resuming-and-cleanup).

## Rules and verification

See the [five-stage deliverable checklist](.pi/skills/seismic-qc/references/stage-deliverables.md) for stage deliverables. Consult the [processing](.pi/skills/seismic-processing/SKILL.md), [plotting](.pi/skills/seismic-plotting/SKILL.md), [QC](.pi/skills/seismic-qc/SKILL.md), and [reporting](.pi/skills/report-writing/SKILL.md) skills for their respective rules.

`python3 -m unittest discover -s tests -v` checks deliverable alignment, directory layout, preview, cleanup, and 3D velocity interpolation on a small synthetic grid. It uses no historical survey outputs. [Behavioral acceptance](tests/agent-acceptance.md) separately uses a fresh session and a small task to exercise the workflow.
