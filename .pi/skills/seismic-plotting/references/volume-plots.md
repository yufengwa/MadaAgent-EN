# Level 2 · Orthogonal 3D slices with `sfgrey3`

Use for stages 2–4 when actual 3D data is available. `sfgrey3` displays three orthogonal slices. It does not create 3D data or perform interactive volume rendering. Use `flat=n` for a perspective view and `flat=y` for a flattened view that's easier to read. Set `movie=0` for static deliverables. Verify the interfaces with local `sfdoc sfgrey3` and `sfdoc sfbyte`.

## Axes, slices, and coverage

- Check valid axes, axis order, sampling, and units in the accepted RSF. All three axes must have physical meaning. Velocity and time stacks use `(time, xline, iline)`. A single-shot display grid can use (time, receiver station along line, receiver line) where the actual acquisition geometry and trace headers support a meaningful mapping. Do not invent a third axis by using trace-count factors in `reshape`, duplicating 2D panels, or joining different shots as one shot.
- `frame1`, `frame2`, and `frame3` are zero-based sample indices on current input axes 1, 2, and 3. For `(time, xline, iline)`, these select a time slice, a vertical section at fixed crossline, and a vertical section at fixed inline. Choose based on coverage and representativeness. Use `o + frame*d` for regular axis coordinates, calculated on the new axis after windowing or display subsampling. Check index bounds before building. Do not rely on automatic clamping in `sfgrey3`. Record physical time, line ID, or station ID in the caption and `trial/qc.md`.
- Verify that the three slices intersect at matching locations, spot-check a known coordinate, and check orientation and extent against 2D slices. Distinguish empty receiver bins, missing coverage, lack of velocity support, and extrapolation from measured data. If needed, provide a coverage figure or 2D slices with missing areas marked. If regular coordinates or scales are unsupported, use interpretable 2D views. Keep original order, all traces, and the full time axis for whole representative shot QC. The 3D view is an orthogonal view of a display copy.

## Main velocity figure: continuous color on the full-survey model grid

- Use the verified Stage 1 regular survey grid as the map frame and check velocity origins, step sizes, and axis order. Color every full-survey model bin, including `fold=0`. Add a map slice at the same time plus coverage and control-point figures, identifying measured coverage and extrapolation separately. Plot a local model at its actual coordinates on the survey grid and leave only the area outside its extent blank. For a close-up, keep the complete local grid where possible. If the survey is large, build only the required slices or record plotting subsampling. Do not add interpolation just for drawing.
- When showing a local model in a full-survey frame, leave areas outside the model blank or transparent. For a Vplot byte image, `0` can be a white missing-value display code, with valid velocity mapped linearly onto `1…255` in an explicit 256-row RGB color table. Use valid codes only for the color bar, which must carry physical units and distinguish white from the lowest velocity. Assign missing codes by registered model extent, independently of fold or value. Keep the formal velocity volume unchanged. Plot-only requests do not authorize rerunning interpolation or NMO.
- Check coloring and coordinate registration on explicit slices. Confirm that a full-survey velocity view has no blanks due to empty coverage and that a local model stops at its true extent. Check common time and coordinates across 3D and map figures, plus color scales and axis directions. In the caption give IL/XL range, time, measured coverage, extrapolated extent, and display subsampling.

## Display bytes, scales, and targets

`grey3` takes unsigned-byte RSF. Use `byte | grey3` on a visualization branch and keep 8-bit results outside velocity, amplitude processing, and stacking. For A/B comparisons, align window, sampling, `frame1/2/3`, perspective layout, and grayscale. For amplitude use an absolute `clip` from one reference dataset and a zero-symmetric mapping, without per-face or per-version gain. For velocities use common physical units, actual display range, and a color bar with units, independent of the amplitude clip. For large volumes choose a supported common display extent. For display-only subsampling, record extent and steps, preserve formal RSF, and avoid keeping a full-survey float or byte copy per figure. Include temporary pipeline data in the pre-build peak disk estimate.

### Example for an amplitude volume or regular shot gather

```python
# Stage 3 amp_volume must be the verified full-survey stack after NMO and stretch mute.
# Set amp_clip and f1/f2/f3 from verified input, coverage, and the reference scale.
view = f'flat=n movie=0 frame1={f1} frame2={f2} frame3={f3}'
Result('work/velocity/figures/stack_rms3d_cube', amp_volume,
       f'byte clip={amp_clip} gpow=1 gainpanel=a | '
       f'grey3 {view} color=i title="3D RMS NMO stack with stretch mute"')
```

Name single-shot outputs with their shot key and poststack outputs with the actual method. For a same-input A/B comparison, use `Plot` to create two perspective views in the stage's `trial/`, then publish with `Result(..., [before, after], 'SideBySideIso')`. Keep amplitude volumes separate rather than mixing them with `Overlay`.

### Interpolated RMS velocity volume with a color bar (display extent without missing bins)

Use this example for full-survey models. When putting a local model into a full-survey frame, assign a separate missing code as described above so out-of-model areas are not mapped to low velocities.

```python
# rms_display is the authorized RMS volume or display window. Use the actual velocity range and units.
# Use the view above with indices from this volume's axes. Compare to a stack by matching actual coordinates.
byte_cube = 'work/velocity/trial/rms3d_cube_byte'
bar = 'work/velocity/trial/rms3d_cube_bar'
Flow([byte_cube, bar], rms_display,
     f'byte allpos=y bias={vmin} clip={vmax - vmin} gpow=1 gainpanel=a '
     f'bar=${{TARGETS[1]}} minval={vmin} maxval={vmax}')
Result('work/velocity/figures/rms3d_cube', [byte_cube, bar],
       f'grey3 {view} color=x scalebar=y bar=${{SOURCES[1]}} '
       f'barlabel="RMS velocity" barunit="{vunit}" title="Interpolated 3D RMS velocity"')
```

Require `vmax > vmin` and make the color bar match the actual `byte` mapping. Declaring different labels alone does not change the mapping. Declare the color-bar file as an explicit dependency and avoid concurrent writes to a shared `bar.rsf`. The example's byte volume is for plotting only. For a large survey, build only a necessary window or agreed display sampling. See the [plotting skill](../SKILL.md) for the root script's `project.resdir = ''`, VPL → color EPS → PDF export, and gates. Keep intermediate trial figures in `trial/` and publish only `Result` outputs and exports in the stage's `figures/`.
