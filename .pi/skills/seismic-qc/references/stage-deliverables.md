# Level 2 · Stage deliverable and QC checklist

[Processing](../../seismic-processing/SKILL.md), [plotting](../../seismic-plotting/SKILL.md), and [QC](../SKILL.md) share these deliverables. Use their IDs for planning and QC. SCons targets and the set of items required for a task are defined separately. The checks below are for formal delivery. See the [QC skill](../SKILL.md) for levels and record format.

## 1. Acquisition geometry · `geometry`

#### `geometry-coverage`

**Formal full-survey delivery includes four types of figures.** Accept each at `data`. `effect` does not apply. Representative shots do not substitute for full-survey figures.

- **Full-survey shot coordinate map.** Check the paired header version, coordinate scaling, and physical units. Compare each shot key and source position against the full-survey trace headers. Verify that distinct co-located shots remain in the key list.
- **Full-survey receiver coordinate map.** Compare plotted receivers with the set extracted from all trace headers using the same criteria. Check the deduplication rule and shared scale, extent, and units with the shot map. List anomalous or missing coordinates for both maps. A map with unresolved coordinates is incomplete.
- **CMP fold map.** Check actual CMP keys, grid, axes, and color scale. `sum(fold)` should equal the actual binned trace count. Reconcile the binned and excluded categories. Spot-check individual bins and use the actual line axis in 2D.
- **Source and receiver maps for three shots.** Verify three distinct shot keys and the rationale for selecting them. For each shot, compare the plotted source and receiver set with the original trace headers for that key. Check trace counts and deduplication. If fewer than three shots are valid, deliver and report the available number. Exclude other shots and survey-wide receiver points from each shot map.

In `trial/qc.md`, record targets, coverage, and decisions separately for the four figure types. Missing or local-only figures leave full-survey delivery incomplete.

## 2. Prestack shot gathers · `prestack`

#### `prestack-shot-ab`

**Before/after comparison of whole representative shots.** At `data`, check for each shot that the left panel shows this stage's input baseline and the right shows the same shot from the actual retained chain or a clearly labeled local candidate. Verify trace IDs, full time axis, original order, matching orientation, and a common absolute `clip`, with no display AGC. A complete comparison requires actual processed shot data. Process diagnostics supplement the main whole-shot comparison. Record the steps that ran and specific blockers for steps selected. Unselected steps are not required. For F–K, check a regular spatial axis, `dt`, `dx`, velocity units, the reject band, and pairing in original order after inverse transform. For header statics, verify the actual time shift and number of applications. `tstat=0` does not establish application history. For optional AGC, verify a source that has completed the selected shot-domain steps and is used only for display, outside processing and CMP handoff. For 3D shot figures, check that grid points come from actual trace headers, use an empty-bin mask, and preserve comparisons in original order.

**Evidence for evaluating a step.** For F–K ground-roll suppression, compare same-domain input, residual, and removed component without AGC. Verify attenuation of target ground roll and check for damage to reflections. Spectra can support evidence of the reject band. A darker image alone is insufficient. For PEF, check matched-window autocorrelation, useful reflections, and ringing. More high frequencies alone are insufficient. For statics, check the sign and reflection alignment in matched windows. For Tpow, check whether time-varying gain meets the objective without amplifying anomalous noise. For mute, compare the gate and usable reflections on either side. Give an `effect` conclusion only for steps actually trialed and selected for evaluation. Proving benefit is separate from passing `data`.

#### `prestack-cmp-handoff`

**CMP handoff and representative CMP figures.** At `data`, check amplitude/header pairing, CMP keys and sort order, coverage, time axis, trace count, and processing history. For paired figures, check stable trace IDs and offset order for the same CMPs, with both branches pre-NMO. A `baseline CMP` handoff needs no processed panel. A production chain that introduces enhancement requires `effect` evidence for the actual retained chain on the same shots, with no obvious reflection damage. When evidence is insufficient, an accepted baseline can be delivered. Mark `Handoff: stage3-ready` only when a valid CMP handoff is available for Stage 3, and state its scope. A three-shot trial alone cannot establish a full-survey handoff.

## 3. Velocity and stacking · `velocity`

#### `velocity-picks`

**Velocity spectra, sparse picks, and NMO triptychs for the same CMPs.** At `data`, check actual handoff gathers, CMP/offset pairing, same-iteration spectra, scan settings, picking iterations, actual node count, endpoints, and units. In a complete figure, show the pre-NMO gather on the left, the same CMP's spectrum and picks in the middle, and the output after NMO with those picks on the right. Verify that the middle nodes match the right panel's `tnmo/vnmo`. Use a common physical time range and matching trace IDs, offset order, and amplitude `clip` on both gathers, with no separate display gain. Without NMO, the triptych is incomplete and compliant independent picks remain deliverable as authorized. Flattening and correlation thresholds do not gate picking execution. A successful pick is considered separately for inclusion in the model.

#### `velocity-model`

**RMS velocity model and control point figures.** At `data`, check actual control points, unique coordinates, support appropriate to the dimensionality and interpolation method (non-degenerate points for a 3D thin-plate spline), separation of holdouts from model inputs, axis order and units, and reproduction of control-point curves. Require finite positive values at all times and all cells of a full-survey 3D model, including `fold=0` and cells outside the convex hull. Verify a local model on its declared grid only. Check control points used, measured coverage, extrapolated areas, and display extent. Velocity remains visible over coverage holes. Spot-check common coordinates and times of 3D slices or actual line axes in 2D. Clipping fraction or extrapolated bin count alone does not cause failure. If holdout CMP NMO is authorized, take velocity from the frozen model. Identify interpolation or extrapolation in the figure and conclusion. Keep the holdout's own picks out of the independent test. Modeling-only delivery requires neither NMO nor trial stacking.

#### `velocity-line-stack-ab`

**Representative trial line-stack figures.** At `data`, check the same batch of paired traces, actual lines and empty bins, time axis, mute, and normalization for both branches. Vary only the velocity source. Apply NMO first in both branches. Specify the anchor and velocity sampling, and label 2D work as 2D. Observe reflections and mute limitations at common coordinates and scales. A local visual comparison alone cannot establish production readiness.

#### `velocity-survey-stack`

**Full-survey time stack and slices.** At `data`, check that every occupied CMP uses valid velocity at its actual coordinates. Mute after NMO and exclude samples that contribute nothing before stacking. Record actual contributing trace counts. Verify the output grid and valid signal. Distinguish empty coverage from bins with no remaining contribution after mute. Check suppression of stretch and preservation of reflections on near- and far-offset samples. Record settings and evidence. Improvement over trial stacks is optional. Use the production stack for formal figures. Check actual three-slice views and coverage in 3D, or the measured section in 2D. Hand off only accepted full-survey production stacks to Stage 4.

## 4. Poststack and attributes · `poststack`

#### `poststack-ab`

**Representative stack section comparison.** At `data`, verify A comes from an accepted production or external stack, B is the same line after deconvolution without AGC, and C is an AGC display copy of B. Exclude Stage 3 trial stacks from A. Check actual correlation window, prediction lag, and AGC radius. Match line IDs, time axis, and valid coverage. Use a common absolute `clip` for A/B and document the scale for C separately. If a step did not run, list the missing panel and leave the triptych incomplete. At `effect`, use A/B to assess bandwidth, reflection continuity, ringing, or noise amplification. Use C only to document visibility and noise amplification. Exclude it from assessments of deconvolution benefit, amplitude preservation, promotion, and attribute calculation.

**Other section or full-survey volume comparisons.** At `data`, check a common source, spatial coordinates, time window, amplitude scale, and valid coverage. Small samples for 3D operators must have real 3D neighborhoods. 2D trial lines do not verify 3D parameters. Check the actual full-survey original volume and corresponding result. Keep trial lines separate. At `effect`, assess noise, reflections, ringing, or the removed component according to the goal. For migration, assess diffraction collapse and focusing. A simple difference is insufficient. Promote only with supporting trials and passing authorization and budget gates, then verify the actual full-survey volume. Retain the original stack if evidence is insufficient.

#### `poststack-attributes`

**Attribute volumes or slices.** At `data`, check the specified amplitude source, actual scope, axes, algorithm and units, time window or frequency band, and invalid mask. Low envelopes, placeholder zeros, and display gain do not establish geologic signal. Check applicable figure details, including a nonnegative envelope scale, frequency units, and a cyclic phase scale. Label local attributes as local. Improvement over the amplitude volume is not required.

## 5. Technical report · `report`

#### `report-delivery`

**Report with the actual survey on the cover.** At `data`, check survey and data provenance, actual completed scope, QC level, figure links and outputs, conclusions, and limitations. Separate measurements from estimates. Trace delivered plates to accepted figures and ensure all valid data remains visible. For a PDF, check a standalone cover, fonts, and figure rendering. If dependencies are missing, explicitly deliver Markdown only. No effect threshold applies. Reporting does not authorize additional upstream runs.
