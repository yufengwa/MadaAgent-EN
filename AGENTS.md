# MadaAgent project conventions

## Engineering principles

- Use verified Madagascar programs or tools registered with the project for computation. Check their interfaces and prerequisites first. Do not invent processing operators on the fly.
- Design trials around the authorized deliverables. Set acceptance criteria first and use a fixed baseline and a bounded set of candidates. Insufficient evidence does not justify widening the search or lowering the criteria afterward. In the final `SConstruct`, keep the dependencies needed to reproduce accepted deliverables according to the [build graph conventions](.pi/skills/seismic-processing/references/build-graphs.md).

## Tasks and authorization

- Start from the project root as described in the [quick start](README.md#quick-start). Startup, discussion, and development do not authorize looking for survey data, generating task scripts, or running processing.
- Once given a specific task, confirm its input, goal, directory, and execution scope. Reuse information already supplied. Original inputs are read-only. A request to "generate scripts only" allows read-only checks and forbids builds and writing receipts. Stop at the authorized boundary. A local or intermediate deliverable does not authorize downstream or full-survey processing. A request for figures or a report does not authorize additional processing.
- For new tasks, use the empty directory specified by the user or create `runs/<task>/`. Place each new file according to the [task layout](README.md#task-layout); keep loose files out of the task root. At GATE, check intended output paths. At VERIFY, run `scripts/check_task_layout.py` for a read-only check, including in managed mode. Check only the specified task. Do not reorganize or overwrite older tasks automatically.

### Execution modes

- **Confirmation mode (default).** Present the plan and wait for approval before executing the task. Before the first build of each stage and before moving from a local trial to the full survey, give the current inputs, objective, scope, and any available time estimate. Pause if that gate has yet to be approved. Reuse explicit approval for the same gate and scope. Silence does not constitute approval.
- **Managed mode (explicitly enabled by the user).** Set out the survey and inputs, task directory, stages and stopping point, local and full-survey scope, deliverables, and budget. Treat the plan as approved within the scope explicitly authorized by the user. Advance automatically after passing the gates, without repeated confirmations for each stage or full-survey run. Managed mode applies only to the current task. It respects "generate only" and "local only" limits and does not replace tool approvals.
- **Limits for both modes.** Authorization, the [execution and budget gates](.pi/skills/seismic-processing/SKILL.md#level-1-cross-survey-constraints), and QC all apply. Stop if upstream checks or acceptance fail. Confirm any added stage, wider scope, changed input, material change of plan, or overwrite of deliverables first. Deletion and cleanup require separate authorization.
- **Required end-of-stage preview.** After VERIFY passes for any executed stage, [run that stage's preview command](.pi/skills/seismic-processing/references/build-graphs.md#preview-only-the-current-stage) and record the result before moving on, requesting approval, or reporting completion. This also applies to Stage 1 alone. Stage execution approval covers the read-only preview. If a desktop or figures are unavailable, the command fails, or the user waives the preview, record why instead of claiming a window opened. Skip previews for script-generation-only requests.

## Resuming and cleanup

- Change an existing task only when explicitly asked to resume it. Use the final `SConstruct`, trial scripts, `trial/qc.md`, actual products, and valid receipts to establish which upstream work can be reused. Chat summaries, old examples, and script targets do not count as acceptance evidence. Rule updates do not automatically migrate, rebuild, or rewrite existing tasks.
- Before rerunning from a specified stage, preview cleanup using the [README command](README.md#resuming-and-cleanup). Proceed with permanent deletion only after the user confirms its scope and the task is idle. Preserve upstream work outside the approved scope and formal inputs. Do not follow RSF payload pointers to clean an external `DATAPATH`. Cleanup approval does not authorize rebuilding. If upstream work cannot be reused, report that and keep the scope as authorized.

## Rules and references

- Select the authorized items from the [shared stage deliverable checklist](.pi/skills/seismic-qc/references/stage-deliverables.md), then load the applicable [processing](.pi/skills/seismic-processing/SKILL.md), [plotting](.pi/skills/seismic-plotting/SKILL.md), [QC](.pi/skills/seismic-qc/SKILL.md), or [reporting](.pi/skills/report-writing/SKILL.md) rules. Stage-specific rules cannot override cross-survey constraints.
- [Pi settings](.pi/settings.json) load the official Madagascar skills. Use `sfdoc` to check the installed version and leave the toolchain unchanged.
- Base decisions on the current task's inputs and evidence. Do not look up answers from examples or treat historical or reference results as measurements from this task.
- Run the task under the rules and acceptance terms set at the start. Record evidence of rule defects without changing the rules, lowering acceptance thresholds, or expanding authorization mid-task. Improve the rules in a separate development task, using reproducible failures and independent samples for [behavioral acceptance](tests/agent-acceptance.md). Rule changes do not alter existing tasks automatically.
