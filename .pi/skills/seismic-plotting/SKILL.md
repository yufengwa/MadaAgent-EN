---
name: seismic-plotting
description: Defines five-stage Madagascar Plot/Result targets, fair QC comparisons, 3D seismic views, and report plates. Use for VPL figures and PDF exports.
---

# Five-stage seismic plotting

Use the products, samples, and scope declared by Processing from the [deliverable checklist](../seismic-qc/references/stage-deliverables.md). Consult the official `plotting-with-vplot` skill and local `sfdoc`. Report missing figures without switching samples or running extra processing.

## Level 1 cross-survey constraints

- **Build and export.** Follow the [build graph conventions](../seismic-processing/references/build-graphs.md) for trial QC previews, formal `Plot` layers, and `Result`. Set `project.resdir = ''` and use complete stage-relative targets. Declare the chain VPL → color EPS → PDF (`vpconvert format=eps color=y`, then `epstopdf`). PNG is for previews by default and a formal deliverable only on request.
- **Comparable panels.** Use shared extents, axis orientations, key slices, and display scale for the same physical quantity. Use equal XY scale for maps and show time or depth increasing downwards. Label offset-sorted trace order as distance only when true offset coordinates are available. Default to grayscale, zero symmetry, and a shared absolute clip for amplitudes. Mark display AGC and other gains and exclude them as proof of amplitude preservation or improvement. Give units on color bars and distinguish empty coverage from valid zero values.
- **Stage preview.** Use the [stage preview entry point](../seismic-processing/references/build-graphs.md#preview-only-the-current-stage) to display existing figures one at a time. Prefer VPL when bases match. On macOS preview the first page of PDF plates. Each window closes after about three seconds. Pi Web opens windows on the computer hosting the service, outside the browser. With no GUI or with Markdown only, provide existing file paths. Do not generate missing figures for the preview or substitute preview for QC.
- **Captions.** Identify deliverable, actual samples, steps, windows, gain, and missing items. Distinguish candidates, accepted local results, and full-survey outputs. Accept rendering, comparability, and provenance at `data`. Visual similarity cannot establish processing acceptance.

## Level 2 · Figures by stage

### 1. Acquisition geometry · `geometry`

#### [`geometry-coverage`](../seismic-qc/references/stage-deliverables.md#geometry-coverage)

Produce figures for the four types of inputs.

1. **Full-survey shot coordinate map.** Plot all measured source XY independently of the representative shots.
2. **Full-survey receiver coordinate map.** Plot all measured receiver XY separately, using the same map limits, axes, scale, and units as the shot map. Record how co-located points are shown. Do not subsample.
3. **CMP fold map.** In 3D, use the actual IL/XL grid or a registered measured map grid. Scale colors by traces per CMP and distinguish `fold=0` from valid coverage. In 2D, plot along the actual CMP or distance axis.
4. **Source and receiver maps for three shots.** Use the three selected by Processing. Give each shot its own figure or panel in a plate. Use separate `Plot` layers for its source and actual receivers, then combine them with `Result(..., [shot_layer, receivers_layer], 'Overlay')`. Use distinct source and receiver symbols. Give actual shot ID or key, trace count, and receiver count. Use only that shot's receiver locations. If fewer shots are available, plot the available ones and state the count.

Specify local coverage or missing coordinates in the corresponding caption and label incomplete maps accordingly.

### 2. Prestack shot gathers · `prestack`

#### [`prestack-shot-ab`](../seismic-qc/references/stage-deliverables.md#prestack-shot-ab)

- **Main figure for before/after representative shots.** Use the shots selected by Processing, usually three or the available count. For each shot the left panel is this stage's input, and the right is the actual retained-chain output for the same shot. Draw both complete gathers with `Plot` and pair them side by side using `Result`. Use one figure per shot or one shot per row in a plate. Give the shot key, actual steps, and scope in captions. Use the same traces, full time, original order, time axes, orientation, and shared zero-symmetric absolute `clip`. Give the common `clip` and avoid separate normalization or display AGC. If only a local candidate has passed `data`, it may be shown as "Processed (local candidate)" within the authorized scope. Label it distinctly from production. If no actual processed gather exists for the same shot, report the missing item. Do not substitute another shot, an AGC copy, or a placeholder, or run extra processing.
- **Diagnostic figures.** Draw these only for actual steps, in addition to the primary comparison. For denoising, use the step input, output, and removed component from the same domain. For F–K, optionally add spectra with frequency and wavenumber units and the reject band, using the same scale before and after. For statics, show same-source branches without display AGC and label the signs tested. Show AGC separately with its window and "display only". For Tpow, label actual gain parameters. For mute, compute gates using actual offsets and overlay on original trace order or plot the offset–time gate separately. For PEF, optionally show autocorrelation on the same traces and window or a local enlargement. With a reliable receiver-line display grid, optionally include a representative shot using [`sfgrey3`](references/volume-plots.md).

#### [`prestack-cmp-handoff`](../seismic-qc/references/stage-deliverables.md#prestack-cmp-handoff)

Use the [representative CMPs selected by Processing](../seismic-processing/references/prestack.md#compare-the-same-cmps-before-and-after-shot-domain-processing). Make a side-by-side `Result` for original and processed gathers, keeping the same traces, offset order, time axis, and clip. Neither side uses NMO. For baseline-only input, show `baseline CMP` and omit the processed panel. State the actual handoff scope in the caption.

### 3. Velocity and stacking · `velocity`

#### [`velocity-picks`](../seismic-qc/references/stage-deliverables.md#velocity-picks)

- **Main figure for representative CMPs before and after NMO.** Use the CMPs selected by Processing. For each CMP, put the pre-NMO gather on the left, the same CMP's semblance spectrum with actual RMS picks and nodes overlaid in the center, and the same gather corrected using those nodes on the right. Use `Plot` per column, overlay spectrum and curve in the center, and combine side by side with `Result`. Use one figure per CMP or one CMP per row. Align physical time range, direction, and ticks in all columns. On the left and right use the same traces, offset order, and amplitude `clip`, with no separate AGC or normalization. Label the horizontal axis as offset only where it has true offset coordinates, otherwise label it as offset-sorted trace order. Give actual velocity units in the middle. State the CMP key, velocity source, and actual NMO stretch-mute parameters. Where identifiable, mark the same major reflection phase on shared valid traces; otherwise state that it is unidentifiable.
- If local pick-based NMO was unauthorized or did not run, show only the left and middle columns as applicable and state what is missing. Do not substitute another CMP, a holdout check, or a stack for the right panel. Independent model holdout checks belong to `velocity-model`.
- Plot spectra using `grey color=j allpos=y clip=<shared-upper-limit>` (blue for low, red for high). Set a shared upper clip using a robust upper percentile of valid spectrum values. Label the dimensionless `Semblance` and scale `0–clip`. Avoid independently stretching weak spectra to red. This scaling is for display only. Use `Plot` to overlay the actual sparse curves and nodes at their true time and velocity coordinates. `graph transp=y yreverse=y pad=n wantaxis=n wanttitle=n` can form the curve layer. Keep the curve and color scale legible. In captions give the CMP, node count, actual `niter`, and whether the curve is a candidate or used control. Every `rms_candidates` panel uses **the same CMP's spectrum from the same scan iteration** as its background.

#### [`velocity-model`](../seismic-qc/references/stage-deliverables.md#velocity-model)

Use the supplied fold, selected control-point list, and extrapolation extent to mark skipped or moved points and areas outside the control-point convex hull. For an existing full-survey 3D velocity volume, show [orthogonal 3D slices and a same-time map slice](references/volume-plots.md) over the **entire registered survey IL/XL extent**. Color every model bin including empty coverage. Use control-point and fold maps to distinguish measured coverage, empty bins, and extrapolation. Label modeled values as modeled. Place a local volume in the full-survey frame at true coordinates and leave areas outside the model blank and outside the velocity scale. Optionally provide a close-up of the full local grid without replacing the main figure with an interior crop. Identify modeled extent, measured coverage, and slice locations. In 2D, use the actual line velocity section, control points, and coverage. If frozen-model holdout CMP NMO was run, show a separate comparison for the same CMP with interpolation or extrapolation status. Identify the model velocity source and keep this check separate from NMO using local picks.

#### [`velocity-line-stack-ab`](../seismic-qc/references/stage-deliverables.md#velocity-line-stack-ab)

Reuse the [selected trial-stack lines](../seismic-processing/references/velocity-model.md#3-trial-line-stacks-and-full-survey-handoff). Use `Plot` for each branch and `Result` to pair the panels. Label the first as brute stack with whole-line NMO from a control point's 1D RMS curve and the second as a 3D RMS trial stack with interpolated per-CMP NMO. Optionally combine as a 2×2 plate, with lines as rows and velocity methods as columns. Match actual line extent, time window, orientation, and zero-symmetric absolute clip. Avoid per-panel AGC or scaling. The inline's horizontal axis is crossline, and the crossline's is inline. Label anchor IL/XL, velocity source, actual empty bins, and extrapolated portions. Brute stacks include NMO. An existing no-NMO stack can be shown separately as an optional panel. In 2D, show actual trial lines with their actual velocity sources and use 2D labels. For modeling-only delivery, omit stack panels.

#### [`velocity-survey-stack`](../seismic-qc/references/stage-deliverables.md#velocity-survey-stack)

Publish the accepted 3D volume from interpolated RMS NMO → stretch mute → CMP stacking as a [`byte | grey3` orthogonal `Result`](references/volume-plots.md), with one inline, one crossline, and one time slice. Use the entire registered survey as the spatial frame. Select slices from valid coverage and label actual lines, time, shared zero-symmetric amplitude clip, and mute settings. Show areas without contribution using coverage, effective fold, or a mask. Placeholder zeros are not measured amplitudes. Spot-check coordinates and bounds against 2D sections. Two trial lines are insufficient for a production volume. Omit the full-survey figure if the accepted volume is unavailable. In 2D, show the actual line.

### 4. Poststack · `poststack`

#### [`poststack-ab`](../seismic-qc/references/stage-deliverables.md#poststack-ab)

- **Main stack section comparison.** Reuse the processing coordinates and extract the original panel from the accepted production or external stack. Exclude Stage 3 trial amplitudes. Use `Plot` for the panels by line and `Result` to pair A (original stack), B (deconvolution without AGC), and C (post-deconvolution AGC for display only). Use the same line extent, time axis, orientation, and coverage, leaving the same empty bins blank. Share a zero-symmetric absolute `clip` for A/B to assess deconvolution. Record C's AGC radius and display `clip` separately and compare visibility with B. Use A/B for amplitude comparisons. Label actual parameters, scope, and candidate status. Omit unrun panels and avoid substitution with other lines or rerunning upstream.
- **Other section trials.** Use same-source, same-line, same-scale A/B. For despiking, label `sfdespike2` and the actual window, and optionally show `original data − despiked data`. Show migration separately and assess focusing. A simple difference does not establish benefit. Keep Stage 3 velocity comparisons separate.
- **Full-survey comparison.** After full-survey acceptance, compare the same-source original volume and result using [3D orthogonal views](references/volume-plots.md) with fixed inline, crossline, time slice, and common amplitude clip. Label full-survey despiking as `sfdespike3` and pair the original stack with the 3D despiked volume. Identify coverage and unprocessed edges. Use actual full-survey results for the processed panel and omit it for trial-only work. In 2D, show the actual line.

#### [`poststack-attributes`](../seismic-qc/references/stage-deliverables.md#poststack-attributes)

Plot sections or time slices using the supplied attributes, actual range, and mask. Identify amplitude source, attribute name, unit, and window or passband. Use a nonnegative color scale for amplitude envelope, Hz for frequency, and a cyclic color scale with radians or degrees for wrapped phase. Leave invalid areas blank according to coverage and low-envelope masks. Use attribute-specific scales independent of amplitude clip.

### 5. Technical report · `report`

#### [`report-delivery`](../seismic-qc/references/stage-deliverables.md#report-delivery)

Use accepted figures from stage `figures/` according to the declared report figure list. Avoid copying duplicates or rerunning upstream. When a composite plate is needed, use the [plate instructions](references/publication-layout.md) and keep formal `.tex` and PDF in `work/report/figures/`. Trim only whitespace, preserve valid data and coordinates, and keep each panel traceable to its source. If data figures are missing or PDF dependencies are unavailable, report the missing items and omit placeholders.
