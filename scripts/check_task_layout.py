#!/usr/bin/env python3
"""Check the README layout of one task without reading or moving its data."""

import argparse
from pathlib import Path


STAGES = ('geometry', 'prestack', 'velocity', 'poststack', 'report')
TASK_DIRS = {'inputs', 'trials', 'work', 'scratch', '__pycache__'}
TASK_FILES = {'SConstruct', 'README.md', 'REPLAY.md', '.rsfproj', '.sconsign',
              '.sconsign.dblite', '.sconsign.dblite.bak', '.sconsign.dblite.dat',
              '.sconsign.dblite.dir', '.sconsign.dblite.pag'}
STAGE_DIRS = {'trial', 'build', 'figures'}
FIGURE_SUFFIXES = {'.vpl', '.eps', '.pdf', '.png'}


def entries(directory):
    return sorted(p for p in directory.iterdir() if p.name != '.DS_Store')


def check_layout(task):
    """Return (relative path, reason) pairs; never traverse symlinks or scratch."""
    if task.is_symlink() or not task.is_dir():
        raise ValueError('The task directory must be a real directory (no symlinks).')
    issues = []

    def flag(path, reason):
        issues.append((str(path.relative_to(task)), reason))

    def kind(path, directory):
        if path.is_symlink() or not (path.is_dir() if directory else path.is_file()):
            flag(path, 'Expected a real directory.' if directory else 'Expected a regular file.')
            return False
        return True

    def check_figures(directory, stage):
        allowed = FIGURE_SUFFIXES | ({'.tex'} if stage == 'report' else set())
        for child in entries(directory):
            if not child.is_symlink() and child.is_dir():
                check_figures(child, stage)
            elif child.suffix.lower() not in allowed:
                flag(child, 'Use figures/ only for accepted figures or report plates. Keep logs, data, and caches elsewhere.')
            else:
                kind(child, directory=False)

    def check_work(directory):
        for stage in entries(directory):
            if stage.name not in STAGES:
                flag(stage, 'Use only the five stage names listed in the README under work/.')
                continue
            if not kind(stage, directory=True):
                continue
            for child in entries(stage):
                if child.name in STAGE_DIRS:
                    if kind(child, directory=True) and child.name == 'figures':
                        check_figures(child, stage.name)
                elif (child.suffix.lower() in {'.rsf', '.json'}
                      or (stage.name == 'velocity' and child.name == 'rms_vel.txt')
                      or (stage.name == 'report' and child.name in {'report.md', 'report.pdf'})):
                    kind(child, directory=False)
                else:
                    flag(child, 'Keep only formal handoff files at the stage root. Use trial/ for logs and QC, and build/ for required intermediates.')

    for path in entries(task):
        if path.name in TASK_FILES:
            kind(path, directory=False)
        elif path.name in TASK_DIRS:
            if not kind(path, directory=True):
                continue
            if path.name == 'work':
                check_work(path)
            elif path.name == 'trials':
                for script in entries(path):
                    if script.name in {f'SConstruct.{stage}' for stage in STAGES}:
                        kind(script, directory=False)
                    elif script.name in {'support', '__pycache__'}:
                        kind(script, directory=True)
                    else:
                        flag(script, 'Only the five stage trial graphs belong here. Place trial helpers in trials/support/.')
        else:
            flag(path, 'Outside the README task-root layout. Use inputs/, trials/, or work/<stage>/ as appropriate.')
    return issues


def main():
    parser = argparse.ArgumentParser(description='Check the layout of one task directory without reading RSF headers, moving files, or deleting files.')
    parser.add_argument('task', type=Path, help='Task root directory, for example runs/demo')
    args = parser.parse_args()
    try:
        issues = check_layout(args.task)
    except (OSError, ValueError) as exc:
        parser.exit(2, f'Layout check error: {exc}\n')
    for path, reason in issues:
        print(f'  {path}: {reason}')
    if issues:
        print(f'Layout check failed with {len(issues)} issues. No files were changed.')
        return 1
    print('Layout check passed (structure only; output acceptance is separate).')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
