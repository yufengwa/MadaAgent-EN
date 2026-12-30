---
name: seismic-processing
description: Selects Madagascar programs and builds MadaAgent's five-stage SConstruct workflows. Use for SEG-Y/RSF processing design, parameter selection, or build graph review.
---

# Five-stage seismic processing

Use the [deliverable checklist](../seismic-qc/references/stage-deliverables.md) to select methods and establish reproducible data dependencies. Consult the local `sfdoc` and official skills for operator interfaces.

## Level 1 cross-survey constraints

- **GATE → BUILD → VERIFY.** At GATE, confirm authorization under [AGENTS.md](../../../AGENTS.md#execution-modes). Declare deliverables, source, samples or scope, targets, and QC levels. Check inputs, upstream outputs, tools, planned output paths, and peak `DATAPATH` space. At BUILD, check syntax first, then build explicit targets per the [build graph conventions](references/build-graphs.md). At VERIFY, use [seismic-qc](../seismic-qc/SKILL.md) to check actual outputs and decide whether they can be released. After VERIFY passes, [run the current stage preview](references/build-graphs.md#preview-only-the-current-stage) as [required by AGENTS.md](../../../AGENTS.md#execution-modes), and wait for it to return before handoff or reporting.
- **Full-survey runtime gate (20 minutes).** Measure wall-clock time for approved, representative small samples. Use scale, fold, aperture, window, and observed concurrency to estimate the **total full-survey runtime of the chain planned for this stage**, including I/O, sorting, and computation. For nonlinear or global operators, measure throughput or test several sample sizes before estimating runtime. Account for pure plotting and reporting separately, and include any additional full-survey processing needed to make the figures. Start the full-survey run only with a reliable estimate bounded at ≤20 minutes, valid upstream outputs, and authorization. Otherwise stop at local scope. Do not split targets or quietly reduce parameters to get around the gate. Record measurements, extrapolation basis, estimate, and decision separately in `trial/qc.md`. Accepted outputs may be reused. Trial, re-estimate, and obtain confirmation before switching to a lower-cost plan.
- **Processing data.** Retain only necessary handoff files and traceable samples. Keep display gain out of processing chains. Preserve every trace, the full time axis, and original order for whole shots. Mask confirmed bad samples only on copies and distinguish empty coverage from measurements.

## Level 2 · Select a method by stage

For each enabled deliverable, give plotting and QC the actual input version, sample keys or coordinates, scope, and output targets.

### 1. Acquisition geometry · `geometry`

#### [`geometry-coverage`](../seismic-qc/references/stage-deliverables.md#geometry-coverage)

Use `sfsegyread` to import amplitudes and headers. Verified paired RSF inputs can be reused directly. Check sampling, the header key that uniquely identifies each shot record, measured coordinate scale and units, and full or half offset. Establish dimensionality, CMP keys, and the grid. Use the same version of the trace headers to provide traceable inputs for four figure types.

1. **Full-survey shot coordinate map.** Output the shot key and measured source XY for every shot record. Repeated occurrences of the same shot point can be drawn once. Retain distinct shot keys for co-located shots.
2. **Full-survey receiver coordinate map.** Read all trace headers and output measured receiver locations. Deduplicate for display by verified station identity or equal coordinates. Record which rule was used. A unique coordinate count does not count devices.
3. **CMP fold map.** Output the observed CMP grid, fold per bin, and counts of binned and excluded traces. Count actual binned traces. Track exclusions from coordinate maps separately from CMP binning exclusions.
4. **Shot and receiver maps for three shots.** Select three valid shots based on observed spatial distribution and receiver coverage. Record the rationale, and fix the candidate order and seed if sampling is needed. Output the source location and all valid receivers by shot key. Record trace count and distinct receiver locations for each shot. With fewer than three shots, deliver the shots available.

Do not subsample full-survey coordinate maps. Log missing or anomalous coordinates without fabricating values. Time the full-survey import, coordinate extraction, and binning chain first on a representative block of records. Freeze selected shot keys in the final graph so replays use the same selection.

### 2. Prestack shot gathers · `prestack`

#### [`prestack-shot-ab`](../seismic-qc/references/stage-deliverables.md#prestack-shot-ab)

Use the [prestack reference](references/prestack.md) to trial the selected steps on the same representative shots. Usually start with shot-domain denoising (try F–K first for ground-roll suppression), follow with header statics, and generate an AGC display copy last. Review existing processing history to avoid repeating shot-domain steps. For plotting and QC, retain the stage input baseline for the same shots, actual retained-chain output before display AGC, and stable trace IDs. Keep actual inputs and outputs for diagnostics on each step tested. Clearly identify local candidates and the retained chain. When trialing denoising, subtract the output from the input in the same domain to obtain the removed component. Provide parameters and diagnostics for selected steps that actually ran. If AGC is selected, generate only a display copy. If header statics are selected, preserve tested branches and sign records. For a 3D shot-gather figure, prepare the display grid from verified trace-header mappings and retain the original whole-shot comparisons.

#### [`prestack-cmp-handoff`](../seismic-qc/references/stage-deliverables.md#prestack-cmp-handoff)

Within the authorized scope, produce paired, binned, and sorted CMP amplitudes and headers. Follow the [fixed-seed sampling rules](references/prestack.md#compare-the-same-cmps-before-and-after-shot-domain-processing) to extract one set of representative CMPs for plotting and Stage 3. Prepare both original and processed branches only when shot-domain processing is used. Both are pre-NMO. Do not save a separate full-survey original CMP copy. For original binned data alone, use the label `baseline CMP`.

### 3. Velocity and stacking · `velocity`

Starting from accepted CMP amplitudes and trace headers, advance in the authorized order. See [stopping points for modeling, trial stacking, and production](references/velocity-model.md#stop-at-the-authorized-deliverable). Verify each gate separately. Completing a velocity model alone does not complete a production stack.

#### [`velocity-picks`](../seismic-qc/references/stage-deliverables.md#velocity-picks)

Extract only selected CMPs. Place control points based on measured fold, offset aperture, and spatial coverage. In 3D, try spacing of about 25 lines on each axis as a starting point. Skip empty bins or shift a point within a declared neighborhood. Reuse Stage 2's representative CMPs. If none were handed off, select up to three for display based on coverage and offset aperture. Representative CMPs do not automatically become model inputs or independent holdouts. Deliver sparse picks with the semblance spectra from the same points and scan iteration. For the representative CMP triptych, include NMO with the picks from each CMP in the plan. When authorized, generate the right panel for only these representative CMPs using the same nodes shown in the overlay. Keep the same traces, offset order, and original time axis. Do not run NMO to fill a panel for picking-only, modeling-only, or existing-data plotting requests. See [initial scan candidates](references/candidate-recipes.md) and [sparse picking](references/velocity-model.md#1-from-velocity-spectra-to-sparse-picks).

#### [`velocity-model`](../seismic-qc/references/stage-deliverables.md#velocity-model)

For 3D, write task picks to `rms_vel.txt` using the [CMP pick text format](references/velocity-model.md#cmp-pick-text-format). Use `trial/` for trials and `work/velocity/` for formal output. Run `scripts/interpvel.py` on the complete regular survey grid in order `(time,xline,iline)`. Evaluate all bins, including those with no traces. Mark everything outside the control-point convex hull as extrapolated. Label local models with their scope. If any CMPs are held out, freeze the list before modeling and exclude their picks from fitting and tuning. Provide observed fold, the control-point list, and extrapolation extent for plotting so measured coverage and modeled extent are identifiable. Run NMO on independent holdouts with the frozen model only if separately authorized. For model-only authorization, stop after model acceptance without NMO checks, trial stacking, or production.

#### [`velocity-line-stack-ab`](../seismic-qc/references/stage-deliverables.md#velocity-line-stack-ab)

After model acceptance and authorization, the 3D default is an inline and a crossline through the same model control point near the coverage center. Compare **whole-line NMO and stacking using one point's 1D RMS velocity (brute stack)** with **NMO using interpolated RMS velocity per CMP and stacking**. Use the same source and vary only velocity. Deliver both local stacks on the same coordinates and list samples and velocity sources. See [trial line stacking](references/velocity-model.md#3-trial-line-stacks-and-full-survey-handoff).

#### [`velocity-survey-stack`](../seismic-qc/references/stage-deliverables.md#velocity-survey-stack)

Once authorized, use the accepted model to perform **NMO → stretch mute → CMP stack** for each occupied CMP. Stream the workflow without writing every full-survey CMP separately to disk. Deliver the time stack with coverage and effective contribution documented. Hand off only a full-survey stack that passed data acceptance to Stage 4. See [full-survey NMO, muting, and stacking](references/velocity-model.md#4-full-survey-nmo-muting-and-stacking).

The 3D modeling, trial stacking, and figures above require actual 3D data. For 2D, use the actual line velocity profile and CMP keys. Use only comparable actual lines for trial stacking and avoid fabricating 3D models or orthogonal lines.

### 4. Poststack · `poststack`

#### [`poststack-ab`](../seismic-qc/references/stage-deliverables.md#poststack-ab)

Retain the accepted production time stack (or verified external stack) as the baseline. In 3D use line IDs from Stage 3 by default and extract amplitudes from the production stack. If there are no reusable IDs, select from measured coverage. In 2D use the actual line. When authorized for the standard section trial, [run deconvolution first, then make a display AGC copy of its output](references/poststack.md#representative-stack-sections-deconvolution-then-display-agc). Keep the original stack, deconvolution without AGC, and the AGC display copy. Do not run supplemental processing for a figure. For denoising on the same grid, a removed component can be calculated. For migration, provide comparisons suitable for assessing focusing. Trial 3D operators with a genuine 3D neighborhood and adequate aperture. Apply them to the full survey only when supported by trials of the same dimensionality, authorization, and budget. Deliver the actual full-survey output separately.

When pronounced spikes are present, use `sfdespike2` for same-source comparisons on two lines. After verifying on a small 3D volume, use `sfdespike3` for authorized full-survey despiking. Keep the original stack and publish before/after comparisons. See [spike noise](references/poststack.md#spike-noise-2d-section-trials-and-3d-full-survey-processing).

Use [poststack processing and attributes](references/poststack.md) to select other applicable methods, such as `sfstft` / `sfltft` for time-frequency processing, F–X / F–X–Y for random noise, or `sfkirchnew` / `sflinmig3` for time migration. Distinguish enhancement from migration. Field source and receiver statics remain a prestack step.

#### [`poststack-attributes`](../seismic-qc/references/stage-deliverables.md#poststack-attributes)

Compute [amplitude, frequency, or phase attributes](references/poststack.md#attributes-derived-from-the-specified-accepted-amplitude-volume) separately using the specified accepted amplitudes. Deliver attribute data, provenance, computation window or band, and the validity mask. Produce only the line, slice, or full-survey volume data authorized for this task. Keep local attributes labeled as local.

### 5. Technical report · `report`

#### [`report-delivery`](../seismic-qc/references/stage-deliverables.md#report-delivery)

Provide the current task's accepted figures, run records, and QC evidence to the [reporting skill](../report-writing/SKILL.md). Establish formal sources and build dependencies for the declared Markdown/PDF scope and identify missing deliverables. A report request does not authorize additional runs of the four processing stages.
