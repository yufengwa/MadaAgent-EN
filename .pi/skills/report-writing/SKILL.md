---
name: report-writing
description: Writes evidence-based Madagascar seismic processing reports from stage QC and figures. Use for technical Markdown, figure captions, and PDF handoff.
---

# Five-stage reporting

## Level 1 · Evidence and scope

Use the current run records, `trial/qc.md`, and accepted figures to describe the method, evidence, conclusions, and limitations. Cite deliverable IDs and QC levels and scopes. Report only targets actually run, distinguish `build` from `data` acceptance, and label local results as local. If the budget limits work to trials, list measured sample times, estimated full-survey times (or why an estimate is unavailable), and steps left unrun. Do not rerun upstream processing for a report. Use [report-delivery](../seismic-qc/references/stage-deliverables.md#report-delivery) for acceptance.

## Level 2 · Write and deliver for the stages actually completed

### Cover page (required)

Title the report **"<Actual Survey Name> Seismic Data Processing Technical Report"**. Use the current task's survey, input, and accepted scope for the cover. Do not reuse a template's survey name. Include at least the following.

- **Survey and data.** Give the survey name confirmed by the user or supported by a source, input dataset identifier (for example, the SEG-Y filename), and verified 2D or 3D designation. If the official name is unconfirmed, identify it using the verified dataset identifier or an approved de-identified name and say which you used. Do not infer the survey name from the task directory.
- **Processing scope.** State the actual stages completed and whether work was local or full-survey. Examples include "local trial" and "velocity volume only; no production stack." The title must not imply that all five stages were completed.
- **Report information.** Include the actual preparation date and the version when needed. Include author, organization, client, or similar details only if provided or verified. Use authorized de-identified labels for confidential tasks and omit internal absolute paths from the cover.

Keep the cover fields at the beginning of `report.md` so they remain readable in a Markdown-only delivery. In a PDF, dedicate the first page to the cover and place it before the table of contents, abstract, and body. Use the same cover information for layout to avoid producing a duplicate title page. After export, check the rendered fonts and verify that the survey name and processing scope match the body and QC.

### Body and formal delivery

1. **Acquisition geometry.** Document input, units, coverage, header or binning anomalies, and representative source–receiver relationships.
2. **Prestack.** Document the actual chain and bypassed steps, whole-shot and paired CMP comparisons, measured time per step, full-survey estimates, and budget. If statics were tested, give their source, sign, and application status. Distinguish development execution from production effects.
3. **Velocity and stacking.** List picking parameters and control points, coverage and extrapolation, trial-stack scope, and production status separately. If production ran, give the velocity volume, NMO stretch mute, actual trace contribution, and slice coordinates. A model-only task leaves stacking incomplete.
4. **Poststack and attributes.** Give the original stack version, trial line IDs, same-source A/B comparisons, retained operators, and full-survey adoption status. Distinguish enhancement from migration. For attributes, give the amplitude source, algorithm, units, band or window, and invalid areas.
5. **Delivery.** By default, deliver `work/report/report.md` in English. List reproducible targets and incomplete items. Cite source figures or plates per the [plotting rules](../seismic-plotting/SKILL.md). Register the final prose and typesetting sources that cannot be regenerated under `inputs/report/`. The final graph rebuilds the report from these inputs and formal figures without rerunning QC to generate text.

Use Pandoc and XeLaTeX with fonts that support the report language for PDF. From the task root set `--resource-path=work/report`, with figure links relative to the Markdown file. Check the cover, expected illustrations, page numbers, font, and captions. When dependencies are missing, deliver Markdown and explain which dependencies were unavailable. Do not generate an empty PDF.
