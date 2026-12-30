# Level 2 · Stage 3 from picking to full-survey time stack

Proceed from paired CMPs to picks and control-point selection, then the full-survey model, trial line stacks, and full-survey NMO, stretch mute, and stacking. A previous `PASS` does not trigger later gates. Accept each separately under the [velocity QC deliverables](../../seismic-qc/references/stage-deliverables.md#3-velocity-and-stacking--velocity). Skip NMO verification figures and stacking for modeling-only tasks. The [20-minute gate](../SKILL.md#level-1-cross-survey-constraints) applies to full-survey rollout. Measure representative CMPs, small interpolation volumes, and lines or subvolumes separately. Estimate modeling from the actual evaluation grid and the number of control points and time samples. Estimate NMO and stacking from trace count, fold, and I/O. Include all full-survey steps planned, including model evaluation in empty bins. When over budget, retain only local results and label them accordingly.

## Stop at the authorized deliverable

- **Model only.** Stop after acceptance of the RMS velocity volume for the specified extent. Skip NMO checks, trial line stacks, and production stacks. Keep independent holdouts out of the model. Use the frozen model for a holdout check only when separately authorized.
- **Trial stacking after modeling.** On the accepted model, complete the specified line comparisons between whole-line 1D RMS NMO stacking and interpolated per-CMP velocity NMO stacking, then stop. Passing a trial leaves full-survey processing and authorization pending.
- **Full-survey production.** With authorization, passing budget, and verified upstream outputs, deliver the 3D time stack and orthogonal slices. Hand off only an accepted production stack to poststack. Use actual outputs and `trial/qc.md` to determine where work stopped.

## 1. From velocity spectra to sparse picks

Run `sfpick smooth=y niter=20` (or a smaller positive integer) on the original semblance spectrum for the same CMP without display gain. `niter` sets an iteration budget, not the node count or convergence. Do not relabel an old over-budget candidate for reuse. Check pairing, axes, units, and finite positive values.

Select **at most 20 time–velocity nodes per CMP, including endpoints**, from the actual candidate. Prefer endpoints of the modeled interval, major reflections, and changes in trend. Fewer nodes are allowed. Times must be strictly increasing, and values must come from the same CMP and spectrum. Support endpoints for the deliverable interval. If support is missing, report it or narrow the extent instead of masking the gap by implicit endpoint extrapolation. Use the same nodes with piecewise linear interpolation in trial NMO (for example, `sftahnmo tnmo=... vnmo=...`) and modeling, and keep the data time axis. Retain the full candidate for provenance and export sparse control-point picks.

When a representative CMP triptych is authorized, provide the pre-NMO gather and spectrum from the same accepted CMP gather. Use the actual plotted pick nodes as `tnmo/vnmo` for local NMO on that CMP. Verify compatible offset and velocity units. Preserve trace IDs, offset order, and time axis and record actual `str/lmute`. Do not stack this gather or substitute full-survey model velocities. For visual comparison, mark the same actual reflection phase on shared valid traces when identifiable and otherwise record its absence. Flattening, residual moveout, energy, and correlation are not default **picking execution QC** gates. Inclusion in the model is a separate decision based on spectral evidence and spatial support.

### CMP pick text format

`rms_vel.txt` is **plain text for the current task**, exported from the sparse picks of CMPs actually used in the model. It serves as stdin for `scripts/interpvel.py`. Place trial picks at `work/velocity/trial/rms_vel.txt`. Have the final graph generate formal `work/velocity/rms_vel.txt` or explicitly reference retained picks registered as `inputs/rms_vel.txt`. The final graph does not depend on trial picks. Do not read or copy `ref/rms_vel.txt`. Use the following format without relying on historical files.

- **One block per CMP.** Start with `ILINE=<integer-line-id> XLINE=<integer-line-id>` using actual grid coordinates verified from trace headers. Avoid array indices and legacy `CDP=`. Keep coordinates unique, write blocks in a fixed order (for example, IL then XL), separate blocks with a blank line, and end the file with a newline.
- **One line per node.** Write `TIME=<seconds> VEL=<RMS-velocity>` with a space between the pairs. Use a decimal point and omit units, column headings, commas, and comments. `VEL` must be finite and positive. The current `scripts/interpvel.py` labels RSF output `ft/s`, so input picks for that script must consistently use ft/s. If the project uses m/s, convert explicitly and verify consistent NMO velocity and offset units, without changing only the label.
- **Two to 20 nodes per block, including endpoints.** `TIME` is strictly increasing. Use the first and last sample times from the actual axis, `o1` and `o1+(n1-1)*d1` (the current script requires `o1=0`). The last sample is earlier than `n1*d1` on that axis. Keep pick precision and export just the selected nodes. The script linearly resamples between nodes.

This synthetic example shows three non-collinear CMPs over 0–1 s. Its line IDs, time window, and velocities are illustrative.

```text
ILINE=1 XLINE=1
TIME=0.000 VEL=10000.0
TIME=0.500 VEL=11000.0
TIME=1.000 VEL=12500.0

ILINE=1 XLINE=3
TIME=0.000 VEL=10300.0
TIME=0.500 VEL=11300.0
TIME=1.000 VEL=12700.0

ILINE=3 XLINE=1
TIME=0.000 VEL=10100.0
TIME=0.500 VEL=11200.0
TIME=1.000 VEL=12600.0
```

Read the file back after generation, checking that block coordinates match the actual control-point list one-to-one, nodes match picks for the same CMP, and time coverage is complete. Keep pick sources, control points, holdouts, and units in `trial/qc.md` or a linked manifest. Keep the interpolation text in its prescribed format. Stop for missing blocks, duplicate points, nonincreasing times, or unclear units, regardless of what the parser accepts.

## 2. From pick text to 3D RMS velocity

1. **Use picks from the current control points.** Declare the generated or registered pick text as an explicit dependency of the model graph. Use the complete selected control-point set for the task. A few local trial points cannot substitute for it. If representative CMPs are held out for an independent check, fix disjoint control and holdout lists in advance. Keep holdout picks out of this file, interpolation, and tuning.
2. **Evaluate the regular grid over the full survey.** Use the verified IL/XL origins, sampling, and dimensions of the survey to define the 3D model. Do not crop by `fold > 0` or pass `mask=`. Evaluate RMS velocity for occupied and empty bins. Inside the convex hull is interpolation and outside is extrapolation. Record the extrapolated extent and measured fold. Use fold for control-point selection, coverage, and checking actual gathers. It does not define model extent. With local-only authorization, evaluate the declared local grid and specify its extent, target name, and receipts separately.
3. **Thin-plate spline.** In a stage trial or final graph, call the project's [`scripts/interpvel.py`](../../../../scripts/interpvel.py) with actual targets. The path is relative to the project root. From `runs/<task>/`, declare `../../scripts/interpvel.py`, otherwise resolve the actual task-relative path. Do not use copies, build graphs, or velocities from `ref/`. Make the script and picks explicit dependencies. Put grid parameters in the build rule, declare the RSF descriptor and `binfile=` payload as targets, and log stderr. At GATE check Python, NumPy, SciPy, `rsf.api`, non-collinear control points, coordinates, and peak resources.

   ```sh
   python3 "$interpvel" nxline="$nx" fxline="$x0" ninline="$ny" finline="$y0" \
       n1="$nt" dt="$dt" maxt="$maxt" binfile="$bin" \
       < "$picks" > "$out"
   ```

   Take first line IDs, dimensions, and `dt` in seconds from the actual handoff grid. Set `n1=nt` and `maxt=nt*dt` and provide an absolute binary path within the task's `DATAPATH`. The script resamples nodes linearly to the full time axis, then interpolates laterally at each time. The native output is `(time,xline,iline)` with `o1=0`, spatial step 1, and velocity in ft/s. If the project differs, adapt and verify it explicitly. Editing only headers is insufficient. Stop on singular or unstable solutions from degenerate points. Do not automatically switch methods or fill values. Use an actual line velocity profile in 2D.

## Model QC and independent checks

Follow the `velocity-model` criteria and record solver anomalies and spatial discontinuities. If independent check CMPs were held out and the check is authorized, take NMO velocity at their actual coordinates from the frozen 3D model. Compare each gather before and after and do not use its own picks in the check. Record whether each point is interpolated or extrapolated outside the convex hull. If models or parameters are later tuned on holdouts, subsequent results are no longer independent. Keep the model check separate from the picking execution conclusion.

## 3. Trial line stacks and full-survey handoff

- **Line selection.** After model acceptance and trial-stack authorization, choose the model control point closest to the spatial center of occupied CMPs among points with comparable coverage in both directions. Use the inline and crossline through that point. Measure distance in physical coordinates or convert by actual line spacing. Record the center definition, control point, both actual line IDs, and coverage. If one direction has insufficient coverage, try the next qualified point. Report any remaining gap. Choose additional lines according to the goal and record them. Do not switch lines repeatedly for a better-looking effect. Never use holdout CMP picks as a velocity source. A line through a holdout does not substitute for an independent check.
- **Vary velocity only.** Select paired actual traces on each line from the same accepted CMP stream. Check that each occupied CMP falls in the model grid and has usable velocity. Send the same traces to both branches in the same order. Use the same sparse 1D RMS curve from the anchor for **brute stack**, piecewise-linearly sampled on the original time axis, for NMO at every CMP on both lines (`sftahnmo tnmo=... vnmo=...`). It includes NMO and time-varying velocity. For the **3D interpolated RMS trial stack**, sample the accepted `vfile=` curve at each CMP's actual IL/XL; avoid using one interpolated curve for a whole line. Use `sftahstack key=iline,xline` and the same NMO stretch/mute settings, stack weighting, and normalization for both. Record actual differences in mute caused by the same rules. Do not compute full-survey NMO or stacking just to extract trial lines.
- **Line axes.** Use crossline on an inline section's horizontal axis and inline on a crossline section's horizontal axis. Preserve empty bins at their true coordinates. Record gather sources, anchor, valid bins, and local extrapolation under `velocity-line-stack-ab`. Trial stacking is outside model-only scope.

## 4. Full-survey NMO, muting, and stacking

- **Full-survey inputs.** Run only with production authorization and an accepted model. Reuse the verified model, representative gathers or trial lines, and mute settings. If the line trial is not comparable, record the limitation and existing sample evidence. Do not change lines or expand scope just to complete figures. Check accepted CMP amplitude/header pairing, offset definition and units, both axis keys, and `vfile=` coordinates and sampling. Ensure usable velocity at every occupied CMP. Do not add traces where `fold=0`. Report and resolve missing valid velocity at any occupied CMP before claiming full-survey completion.
- **NMO → stretch mute → stack.** On a paired, CMP-sorted stream use `sftahnmo vfile=... iline=... xline=... str=... lmute=... | sftahstack key=iline,xline` with actual header keys. The `sftahnmo` built-in stretch mute acts on the NMO output and can run in the same operator without another disk write or duplicate mute. Use local `sfdoc sftahnmo` to check `str` (maximum allowed relative stretch, dimensionless) and `lmute` (mute-edge taper length, seconds). Calibrate and record them on representative CMPs or lines, checking near and far offsets, shallow reflections, and effective fold. Software defaults require verification. If another offset–time mute is needed after the built-in mute, define it on **corrected time** and check how it combines with the built-in mute. Do not reuse a shot-domain mute directly. Preserve the original time axis, including shallow data.
- **Normalization and disk output.** Use time-varying fold in `sftahstack` to handle mute onset. Under `velocity-survey-stack`, verify that muted samples are excluded from effective contributions. Write `(time, xline, iline)` with `sftahwrite` using measured keys. Retain traceable samples and avoid saving full-survey NMO gathers separately.
