# Level 2 · Conditional starting points for trials

Treat defaults as trial settings. Use local `sfdoc` and current data to verify dimensions and applicability. See the [prestack reference](prestack.md) and [velocity reference](velocity-model.md) for execution and QC.

## Prestack

- **Tpow (optional).** If selected, start with `sfpow pow1=2`. Do not promote it if it mainly amplifies late noise or amplitude preservation is required.
- **F–K ground-roll suppression (optional).** On a [verified regular receiver line](prestack.md#shot-domain-fk-ground-roll-suppression), try `sffft1 | sffft3 axis=2 | sfdipfilter dim=2 angle=n pass=n v1=… v2=… v3=… v4=… | sffft3 axis=2 inv=y | sffft1 inv=y`. `sfdipfilter` takes an F–K spectrum as input. The four strictly increasing apparent velocity bounds use units of `f/|k|` (for example m/s), with a reject band at `[v2,v3]` and transitions on either side. Set values from the measured spectrum. Check the target energy and reflections in both directions. Skip the method when measured data cannot distinguish them.
- **Shot-domain mute (optional).** Pick the gate from this survey's full-offset first arrivals. Cover near and far offsets and check shallow reflections. Try `ntaper=max(1,round(0.10/dt))` as a starting point.
- **PEF (optional).** Identify a correlation window from usable signal in accepted upstream data and try `sftahpef minlag=5*dt maxlag=.060 pnoise=.04 nmix=1` (time parameters in seconds). Compare original amplitudes and spectrum and check for ringing. A separate mute is unnecessary for the PEF trial.
- **Display AGC (optional).** From the version that completed the selected shot-domain steps, create a separate display copy. Try `sftahagc wagc=1.0` seconds to start. Keep it out of the processing inputs.
- **Header statics (optional).** If the sign is verifiable, trial the known direction. Otherwise compare the same uncorrected source against `sign=+1` and `sign=-1`. See [header statics](prestack.md#header-statics).

## Velocity and poststack

- **Semblance.** With sufficient offset aperture, try `sfvscan semblance=y nb=16`. Use `half=n` for full offsets. The initial default scan is **9,000–18,000 ft/s**, inclusive, with upper limit `v0+(nv-1)*dv`, for example `v0=9000 dv=100 nv=91`. Where the same physical range applies in metric units, use 2,743.2–5,486.4 m/s. Record the reason if user objectives or edge and ridge evidence call for a different scan.
- **F-X.** Try `sffxdecon` only if noise is identifiable and reflections can be assessed. Three passes with `sfbandpass flo=12 Hz` between passes are optional candidates. Decide using spectra and same-input comparisons.
