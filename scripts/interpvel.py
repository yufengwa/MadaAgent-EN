#!/usr/bin/env python
# ============================================================
# interpvel.py — Picked velocity functions to a 3D RMS velocity volume (thin-plate spline interpolation)
#
# Generalizes the official canoren/teapotdome script:
#   1. Python 3 compatibility (the original uses Python 2 syntax).
#   2. Prefer ILINE=/XLINE= for picks. CDP= is a legacy fallback.
#      No universal mapping exists between CDP and (il,xl). Use (il,xl) directly when available.
#   3. Evaluate the entire regular grid by default. Use mask= to reproduce legacy masked models explicitly.
#   4. Use an absolute binary output path. Print the shape to stderr to keep the stdout .rsf descriptor clean.
#   5. Use exactly n1 (or round(maxt/dt)) time samples.
#
# Usage in SConstruct:
#   python3 interpvel.py nxline=.. fxline=.. ninline=.. finline=.. \
#       maxt=<n1*dt> dt=<dt> [n1=<n1>] [binfile=vrms3d.dat] \
#       < velocity_picks.txt > vrms3d.rsf
#
# Recommended input format (stdin):
#   ILINE=99 XLINE=109
#   TIME=0.000 VEL=5000.00
#   TIME=0.080 VEL=5123.45
#   ...
#   ILINE=99 XLINE=136
#   ...
# Legacy input format (CDP is a linear grid index):
#   CDP=18532        # = (il - finline)*nxline + (xl - fxline)
#   TIME=.. VEL=..
# ============================================================

from __future__ import print_function
import sys, re, os
from numpy import *
from scipy.interpolate import interp1d
from scipy.interpolate import Rbf
import rsf.api as rsf


# Dump RSF text header to standard output
def create_rsf_header(n, d, o, file):
    for i in range(size(n)):
        sys.stdout.write('n%d=%d\n' % (i + 1, n[i]))
        sys.stdout.write('d%d=%g\n' % (i + 1, d[i]))
        sys.stdout.write('o%d=%g\n' % (i + 1, o[i]))
    sys.stdout.write('label1="Time"\nunit1="s"\n')
    sys.stdout.write('label2="xline"\nlabel3="iline"\n')
    sys.stdout.write('label="RMS velocity"\nunit="ft/s"\n')
    sys.stdout.write('data_format="native_float"\n')
    sys.stdout.write('esize=4\n')
    sys.stdout.write('in="%s"\n' % file)
    sys.stdout.flush()


# Interpolation along time axis
# With bounds_error=False, hold the end velocities constant to tolerate small
# float32 time-axis overruns without extrapolating beyond physical velocities.
def interp_from_t(t, v, tint):
    return interp1d(t, v, kind='linear', bounds_error=False,
                    fill_value=(v[0], v[-1]))(tint).astype(float32)


# Interpolation of velocities in a constant-t slice
def interp_for_const_t(pnt, v, gx, gy):
    return Rbf(pnt[:, 0], pnt[:, 1], v, function='thin_plate')(gx, gy).T.astype(float32)


# Get parameters from command line
command_line_par = rsf.Par()

nxline = command_line_par.int("nxline")
if nxline is None:
    print("nxline is a required parameter in interpvel", file=sys.stderr)
    sys.exit(2)

ninline = command_line_par.int("ninline")
if ninline is None:
    print("ninline is a required parameter in interpvel", file=sys.stderr)
    sys.exit(2)

fxline = command_line_par.int("fxline")
if fxline is None:
    print("fxline is a required parameter in interpvel", file=sys.stderr)
    sys.exit(2)

finline = command_line_par.int("finline")
if finline is None:
    print("finline is a required parameter in interpvel", file=sys.stderr)
    sys.exit(2)

maxt = command_line_par.float("maxt")
if maxt is None:
    print("maxt is a required parameter in interpvel", file=sys.stderr)
    sys.exit(2)

dt = command_line_par.float("dt")
if dt is None:
    print("dt is a required parameter in interpvel", file=sys.stderr)
    sys.exit(2)

# Time axis: use explicit n1 to match the data exactly, or use round(maxt/dt).
n1par = command_line_par.int("n1")
nt = int(n1par) if n1par else int(round(maxt / dt))
tint = (arange(nt) * dt).astype(float32)

maskfile = command_line_par.string("mask")

binfile_par = None
try:
    binfile_par = command_line_par.string("binfile")
except Exception:
    binfile_par = None

print("nxline=", nxline, " fxline=", fxline, file=sys.stderr)
print("ninline=", ninline, " finline=", finline, file=sys.stderr)
print("maxt=", maxt, " dt=", dt, " n1=", nt, file=sys.stderr)
print("maskfile=", maskfile, file=sys.stderr)

# Interpolated velocity values on time axis
vint = zeros((nt, 0), dtype=float32)

# Regular expressions
rxil = re.compile(r'ILINE\s*=\s*(-?\d+)', re.IGNORECASE)
rxxl = re.compile(r'XLINE\s*=\s*(-?\d+)', re.IGNORECASE)
rxcdp = re.compile(r'CDP\s*=\s*(-?\d+)', re.IGNORECASE)
rxtvel = re.compile(r'TIME\s*=\s*([\d.eE+-]+)\s+VEL\s*=\s*([\d.eE+-]+)', re.IGNORECASE)

ts = []
vs = []
ils = []
xls = []


def flush():
    global vint, ts, vs
    if len(ts) > 0:
        vint = append(vint, interp_from_t(ts, vs, tint).reshape(nt, 1), axis=1)


for line in sys.stdin.readlines():
    if ('ILINE' in line.upper()) or ('XLINE' in line.upper()) or ('CDP' in line.upper()):
        flush()
        m_il = rxil.search(line)
        m_xl = rxxl.search(line)
        m_cdp = rxcdp.search(line)
        if m_il and m_xl:
            ils.append(int(m_il.group(1)))
            xls.append(int(m_xl.group(1)))
        elif m_cdp:
            # Legacy fallback: CDP = (il - finline)*nxline + (xl - fxline)
            cdp = int(m_cdp.group(1))
            ils.append(cdp // nxline + finline)
            xls.append(cdp % nxline + fxline)
        else:
            continue
        ts = []
        vs = []
    elif ('TIME' in line.upper()) and ('VEL' in line.upper()):
        m = rxtvel.search(line)
        if m:
            ts.append(float(m.group(1)))
            vs.append(float(m.group(2)))
flush()

# New models cover the full grid. Only an explicit legacy mask changes this.
mask = None
if maskfile:
    try:
        mask = fromfile(maskfile, dtype=float32).reshape(ninline, nxline)
    except (OSError, ValueError) as exc:
        print(f"ERROR: cannot read explicit mask {maskfile}: {exc}", file=sys.stderr)
        sys.exit(2)

np = len(ils)
if np == 0:
    print("ERROR: no picks parsed from stdin (need ILINE=/XLINE= or CDP= blocks)", file=sys.stderr)
    sys.exit(2)

# Inline/xline grid for a time slice
gx, gy = mgrid[fxline:fxline + nxline:1, finline:finline + ninline:1]
# Array of x,y points on the time slice
pnt = array(xls, dtype=float32).reshape(np, 1)
pnt = append(pnt, array(ils, dtype=float32).reshape(np, 1), axis=1)

# Velocity volume
vrms3d = zeros((nt, ninline, nxline), dtype=float32)

bounded_samples = 0
for it in range(nt):
    if it < 3 or it % 50 == 0:
        print("Processing slice", it + 1, "of", nt, file=sys.stderr)
    spatial = interp_for_const_t(pnt, vint[it, :], gx, gy)
    # Thin-plate RBF extrapolation can overshoot away from control points.
    # Bound each time slice by its observed (candidate) pick envelope before
    # masking; this is numerical regularization, NOT an extra observation.
    vlo, vhi = vint[it, :].min(), vint[it, :].max()
    outside = (spatial < vlo) | (spatial > vhi)
    if mask is not None:
        outside &= mask != 0
    bounded_samples += count_nonzero(outside)
    bounded = clip(spatial, vlo, vhi)
    vrms3d[it] = bounded if mask is None else mask * bounded
print("Completed all time slices; clipped", bounded_samples,
      "model samples outside the time-specific control-point envelope", file=sys.stderr)

# Write traces to a binary file at the absolute path used by the descriptor in= field.
binfile = os.path.abspath(binfile_par if binfile_par else 'vrms3d.dat')
bfid = open(binfile, 'w+')
print(vrms3d.shape, file=sys.stderr)
for il in range(ninline):
    if il < 3 or il % 50 == 0:
        print("Saving inline", il + 1, "of", ninline, file=sys.stderr)
    for xl in range(nxline):
        vrms3d[:, il, xl].tofile(bfid)
bfid.flush()
bfid.close()

# Madagascar header
create_rsf_header(array([nt, nxline, ninline], dtype=int32),
                  array([dt, 1.0, 1.0], dtype=float32),
                  array([0.0, fxline, finline], dtype=float32),
                  binfile)
