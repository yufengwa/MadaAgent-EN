"""Show existing figures for one MadaAgent stage without building data."""

import argparse
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile


STAGES = ("geometry", "prestack", "velocity", "poststack", "report")
SECONDS = 3
FORMATS = (".vpl", ".pdf", ".png")


def stage_figures(task, stage):
    if stage not in STAGES:
        raise ValueError(f"unknown stage: {stage}")
    base = task / "work" / stage / "figures"
    if not base.is_dir() or base.resolve() != base:
        return []
    # Prefer the native VPL when a figure has several exported formats.
    selected = {}
    for path in sorted(base.rglob("*")):
        if (path.suffix not in FORMATS or not path.is_file()
                or path.resolve() != path or not path.stat().st_size):
            continue
        key = path.with_suffix("")
        if key not in selected or FORMATS.index(path.suffix) < FORMATS.index(selected[key].suffix):
            selected[key] = path
    return [selected[key] for key in sorted(selected)]


def run_viewer(command, seconds):
    """Return the exit status, or None after closing the dedicated viewer on timeout."""
    with subprocess.Popen(command, stdin=subprocess.DEVNULL, start_new_session=True) as child:
        try:
            return child.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            return None
        finally:
            if child.poll() is None:
                try:
                    os.killpg(child.pid, signal.SIGTERM)
                    child.wait(timeout=0.5)
                except subprocess.TimeoutExpired:
                    try:
                        os.killpg(child.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                except ProcessLookupError:
                    pass


TK_PREVIEW = """\
from math import ceil
import sys
import tkinter as tk

window = tk.Tk()
window.title(sys.argv[2])
image = tk.PhotoImage(file=sys.argv[1])
scale = max(1, ceil(image.width() / max(1, window.winfo_screenwidth() - 80)),
            ceil(image.height() / max(1, window.winfo_screenheight() - 100)))
image = image.subsample(scale)
tk.Label(window, image=image).pack()
window.update_idletasks()
window.after(int(sys.argv[3]) * 1000, window.destroy)
window.mainloop()
"""


def show_figure(path):
    if path.suffix == ".vpl":
        viewer = shutil.which("sfpen")
        if viewer is None:
            raise OSError("sfpen not found; open the exported figure instead")
        status = run_viewer([viewer, str(path)], SECONDS)
        if status not in (0, None):
            raise OSError(f"sfpen exited with status {status}")
        return

    # PDF/PNG-only figures (e.g. LaTeX plates) use a dedicated window, not the
    # user's shared PDF application. sips on macOS reads the first PDF page.
    with tempfile.TemporaryDirectory(prefix="mada-preview-") as temporary:
        image = path
        if path.suffix == ".pdf":
            sips = shutil.which("sips")
            if sips is None:
                raise OSError("PDF preview requires macOS sips; open the PDF directly")
            image = Path(temporary) / "page.png"
            subprocess.run([sips, "-s", "format", "png", "-Z", "1200", str(path),
                            "--out", str(image)], check=True, timeout=15,
                           stdout=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
        status = run_viewer([sys.executable, "-c", TK_PREVIEW, str(image), path.name,
                             str(SECONDS)], SECONDS + 10)
        if status != 0:
            raise OSError("image window failed to open or close; open the exported figure directly")


def preview(task, stage):
    task = task.resolve()
    figures = stage_figures(task, stage)
    if not figures:
        print(f"Preview: NO_FIGURES — {task / 'work' / stage / 'figures'}")
        return 0
    print(f"Viewing {stage}: {len(figures)} existing figure(s), {SECONDS}s each.", flush=True)
    shown = 0
    for i, path in enumerate(figures, 1):
        print(f"[{i}/{len(figures)}] {path.relative_to(task)}", flush=True)
        try:
            show_figure(path)
        except (OSError, subprocess.SubprocessError) as error:
            print(f"Preview unavailable: {error}", file=sys.stderr, flush=True)
        else:
            shown += 1
    complete = shown == len(figures)
    status = "COMPLETED" if complete else ("PARTIAL" if shown else "UNAVAILABLE")
    print(f"Preview: {status} ({shown}/{len(figures)})", flush=True)
    return int(not complete)


def register_scons_view():
    """Register the isolated alias before any Madagascar build graph is loaded."""
    from SCons.Script import ARGUMENTS, COMMAND_LINE_TARGETS, Action, Alias, AlwaysBuild, Dir, Exit

    stage = ARGUMENTS.get("stage")
    if COMMAND_LINE_TARGETS != ["view"] or stage not in STAGES:
        print(f"Use only: scons view stage=<{'|'.join(STAGES)}>", file=sys.stderr)
        Exit(2)
    task = Path(Dir("#").abspath)

    def action(target, source, env):
        return preview(task, stage)

    AlwaysBuild(Alias("view", [], Action(action, f"Preview existing {stage} figures")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", type=Path)
    parser.add_argument("stage", choices=STAGES)
    args = parser.parse_args()
    if not args.task.is_dir():
        parser.error(f"task directory does not exist: {args.task}")
    return preview(args.task, args.stage)


if __name__ == "__main__":
    sys.exit(main())
