#!/usr/bin/env python3
"""Preview or remove generated outputs for one MadaAgent task under runs/."""

import argparse
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess


PROJECT = Path(__file__).resolve().parents[1]
OUTPUT_DIRS = ('work', 'scratch', 'Fig', 'report', '.qc', '__pycache__')
BUILD_STATE = ('.sconsign', '.sconsign.dblite', '.sconsign.dblite.bak',
               '.sconsign.dblite.dat', '.sconsign.dblite.dir', '.sconsign.dblite.pag', '.rsfproj')
TASK_FILES = ('SConstruct', 'qc.py')
INPUT_SUFFIXES = ('.sgy', '.segy', '.su', '.sgy.gz', '.segy.gz', '.su.gz')
# Stage names and their receipt/checkpoint namespaces. Older graphs used shot_*.
STAGES = ('geometry', 'prestack', 'velocity', 'poststack', 'report')
CHECKPOINT_ROOTS = (('geometry',), ('prestack', 'shot'), ('velocity',), ('poststack',), ('report',))
RECEIPT_NAME = re.compile(r'([a-z][a-z0-9_-]*)\.(gate|built|verified)\.(json|tmp)')


def resolve_task(value):
    runs = PROJECT / 'runs'
    requested = Path(value).expanduser()
    if '..' in requested.parts:
        raise ValueError('Task paths cannot contain "..". Use runs/<task> from the project root or provide an absolute path.')
    task = requested.absolute()
    if (task.parent != runs or runs.is_symlink() or task.is_symlink()
            or not task.is_dir() or task.resolve() != task):
        raise ValueError('Use a real task subdirectory of this project\'s runs/ (no symlinks).')
    return task


def inspect_directory(path, device):
    """Never recurse through symlinks or remove an input or another volume."""
    def fail(error):
        raise error

    for folder, dirs, files in os.walk(path, followlinks=False, onerror=fail):
        for name in dirs + files:
            item = Path(folder) / name
            info = item.lstat()
            if name.lower().endswith(INPUT_SUFFIXES):
                raise ValueError(f'Cleanup stopped because a possible seismic input was found in the output directory: {item}')
            if not stat.S_ISLNK(info.st_mode) and (info.st_dev != device or item.is_mount()):
                raise ValueError(f'Cleanup stopped because the output directory contains a mount point: {item}')


def plan(task, reset_task):
    targets = []
    device = task.stat().st_dev
    for name in (*OUTPUT_DIRS, *BUILD_STATE, *(TASK_FILES if reset_task else ())):
        path = task / name
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        directory = name in OUTPUT_DIRS
        expected = stat.S_ISDIR if directory else stat.S_ISREG
        if not expected(info.st_mode) or info.st_dev != device or path.is_mount():
            raise ValueError(f'Cleanup refused because the target is neither an expected regular file nor a directory: {path}')
        if directory:
            inspect_directory(path, device)
        targets.append((path, directory))
    return targets


def checked_target(task, relative, directory):
    """Resolve a stage target lexically, rejecting unsafe intermediate paths too."""
    device = task.stat().st_dev
    path = task
    for i, part in enumerate(relative.parts):
        path = path / part
        try:
            info = path.lstat()
        except FileNotFoundError:
            return None
        is_dir = directory or i < len(relative.parts) - 1
        expected = stat.S_ISDIR if is_dir else stat.S_ISREG
        if not expected(info.st_mode) or info.st_dev != device or path.is_mount():
            raise ValueError(f'Cleanup refused because the stage path is neither an expected regular file nor a directory: {path}')
    return path


def receipt_stage(name):
    match = RECEIPT_NAME.fullmatch(name)
    if match:
        checkpoint = match.group(1).replace('-', '_')
        for index, roots in enumerate(CHECKPOINT_ROOTS, 1):
            if any(checkpoint == root or checkpoint.startswith(root + '_') for root in roots):
                return index
    return None


def plan_from_stage(task, from_stage):
    targets = []
    # Stage roots only. Never follow RSF `in=` pointers (a result may share an
    # upstream payload) or remove flat/unknown payloads in scratch or DATAPATH.
    work = Path('work')
    project = task.parent.parent
    scratch_roots = (Path('scratch'), Path('scratch') / task.relative_to(project),
                     Path('scratch') / project.name / task.relative_to(project),
                     Path('scratch').joinpath(*task.parts[1:]))
    stage_roots = (work, Path('Fig') / work, *(root / work for root in scratch_roots))

    # Invalidate receipts first so even a partial deletion won't authorize a
    # downstream rebuild using a stale verify receipt. Unknown layouts fail closed.
    for relative in (work / '.qc', Path('.qc')):
        receipt_dir = checked_target(task, relative, True)
        if receipt_dir is None:
            continue
        for receipt in sorted(receipt_dir.iterdir()):
            if receipt.suffix not in {'.json', '.tmp'}:
                continue
            number = receipt_stage(receipt.name)
            if number is None:
                raise ValueError(f'Cannot determine which stage owns the acceptance receipt. Partial cleanup refused: {receipt}')
            path = checked_target(task, receipt.relative_to(task), False)
            if path is not None and number >= from_stage:
                targets.append((path, False))

    for stage in STAGES[from_stage - 1:]:
        for root in dict.fromkeys(stage_roots):
            path = checked_target(task, root / stage, True)
            if path is not None:
                inspect_directory(path, task.stat().st_dev)
                targets.append((path, True))
    return targets


def format_stages(stages):
    return ', '.join(f'{number} {stage}' for number, stage in stages) or 'none'


def ensure_idle(task):
    lsof = shutil.which('lsof')
    if not lsof:
        raise ValueError('Deleting outputs requires lsof to check open files. Preview is available before installing it.')
    result = subprocess.run([lsof, '-nP', '-Fpc', '+D', str(task)],
                            capture_output=True, text=True, timeout=30)
    if result.stderr.strip() or result.returncode not in (0, 1):
        raise ValueError(f'Could not verify that the task directory is idle: {result.stderr.strip() or result.returncode}')
    if result.stdout.strip():
        raise ValueError('The task directory is still in use by a process. Stop builds and exit sessions in the directory before cleanup.\n'
                         + result.stdout.strip())


def main():
    parser = argparse.ArgumentParser(description='Clean up generated outputs for one MadaAgent task. Preview only by default.')
    parser.add_argument('task', help='Task directory, for example runs/npr3')
    parser.add_argument('--apply', action='store_true', help='Permanently delete the listed outputs')
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument('--reset-task', action='store_true', help='Also remove the task\'s SConstruct and qc.py')
    scope.add_argument('--from-stage', type=int, choices=range(1, len(STAGES) + 1), metavar='N',
                       help='Clean up stage N and later stages (1–5). Preserve upstream outputs and the build graph.')
    args = parser.parse_args()

    def selected_plan(task):
        return (plan(task, args.reset_task) if args.from_stage is None
                else plan_from_stage(task, args.from_stage))

    try:
        task = resolve_task(args.task)
        targets = selected_plan(task)
        print(f'Task directory: {task}')
        print('Cleanup is limited to known outputs of this task. Original inputs, project settings, and external DATAPATH are preserved.')
        if args.from_stage is not None:
            indexed_stages = tuple(enumerate(STAGES, 1))
            reset = format_stages(indexed_stages[args.from_stage - 1:])
            keep = format_stages(indexed_stages[:args.from_stage - 1])
            print(f'Stages to clean: {reset}')
            print(f'Stages to keep: {keep}. Preserving SConstruct, qc.py, and build caches.')
        if not targets:
            print('No outputs to clean up.')
            return 0
        for path, directory in targets:
            print(f'  {path.relative_to(task)}' + ('/' if directory else ''))
        if not args.apply:
            print('This is a preview. Add --apply to delete.')
            return 0
        ensure_idle(task)
        # Re-check the allowlist and path types after inspecting the process list.
        if selected_plan(resolve_task(args.task)) != targets:
            raise ValueError('Cleanup targets changed during checks. Run the preview again.')
        for path, directory in targets:
            if directory:
                shutil.rmtree(path)
            else:
                path.unlink()
            print(f'Deleted: {path.relative_to(task)}')
        return 0
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f'Cleanup stopped: {exc}\n')


if __name__ == '__main__':
    raise SystemExit(main())
