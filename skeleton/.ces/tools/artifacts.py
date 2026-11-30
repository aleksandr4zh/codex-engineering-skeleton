"""Allocate task-local artifact folders; remove only owned disposable data."""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
from windows_native import is_link, safe_component, native_exe

ROOT = Path(__file__).resolve().parents[2]
KINDS = ('temporary', 'evidence', 'deliverables')
MARKER = '.ces-artifact-owner.json'


def checked(rel):
    p = ROOT / rel
    if not p.is_relative_to(ROOT) or p == ROOT or '..' in p.parts:
        raise ValueError(f'Unsafe path: {p}')
    for q in (p, *p.parents):
        if q == ROOT:
            break
        if is_link(q):
            raise ValueError(f'Symlink refused: {q}')
        if q.exists() and os.path.ismount(q):
            raise ValueError(f'Mount point refused: {q}')
    return p


def git(*args):
    # Do not let inherited repository overrides point the safety check elsewhere.
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    return subprocess.check_output([native_exe('git') or 'git.exe', '--literal-pathspecs', '-C', str(ROOT), *args], env=env)


def identity(task):
    if not safe_component(task):
        raise ValueError('Unsafe task ID')
    meta = json.loads(checked('.ces/project.json').read_text(encoding='utf-8'))
    if (meta.get('format') != 'ces-project-v1' or not isinstance(meta.get('id'), str)
            or Path(meta['root']).resolve() != ROOT):
        raise ValueError('Not the canonical CES project')
    if Path(git('rev-parse', '--show-toplevel').decode('utf-8').strip()).resolve() != ROOT:
        raise ValueError('Not the canonical Git root')
    return {'format': 'ces-artifact-v1', 'project_id': meta['id'], 'task_id': task}


def paths(task):
    return {k: checked(f'.ces/artifacts/{k}/{task}') for k in KINDS}


def assert_owned(path, owner):
    marker = checked(str((path / MARKER).relative_to(ROOT)))
    if not path.is_dir() or not marker.is_file():
        raise ValueError('Unowned temporary directory; refusing')
    if json.loads(marker.read_text(encoding='utf-8')) != owner:
        raise ValueError('Artifact ownership mismatch')


def prepare(task, owner):
    dirs = paths(task)
    temp = dirs['temporary']
    for p in dirs.values():
        if p.exists() and not p.is_dir():
            raise ValueError(f'Not a directory: {p}')
    if temp.exists():
        assert_owned(temp, owner)
    else:
        temp.parent.mkdir(parents=True, exist_ok=True)
        temp.mkdir()  # exclusive; never adopt an existing unmarked path
        with (temp / MARKER).open('x', encoding='utf-8') as f:
            json.dump(owner, f, sort_keys=True)
    for k in ('evidence', 'deliverables'):
        dirs[k].mkdir(parents=True, exist_ok=True)
    return {'task_id': task, 'paths': {k: str(p) for k, p in dirs.items()}}


def cleanup(task, owner, finished):
    if not finished:
        raise ValueError('Confirm terminal task and stopped writers with --finished')
    wt = checked(f'.ces/worktrees/{task}')
    if wt.exists():
        raise ValueError('Task worktree still exists; original LE Act owns removal')
    temp = checked(f'.ces/artifacts/temporary/{task}')
    if not temp.exists():
        return {'task_id': task, 'status': 'ABSENT'}
    assert_owned(temp, owner)
    # Refuse any staged/tracked file, even one force-added under ignored paths.
    if git('ls-files', '-z', '--', temp.relative_to(ROOT).as_posix()):
        raise ValueError('Tracked files in temporary directory; refusing')
    # Refuse nested repos, symlinks, mounts and special files. No directory sweep outside task.
    for directory, dirs, files in os.walk(temp, followlinks=False):
        for name in dirs + files:
            p = checked(str((Path(directory) / name).relative_to(ROOT)))
            if name == '.git' or not (p.is_dir() or p.is_file()):
                raise ValueError(f'Unexpected nested repository or special file: {p}')
    # Python 3.11+ on Windows does not traverse directory junctions in rmtree.
    # All descendants were checked above. This is cooperative cleanup, not
    # protection from concurrent hostile path replacement. Writers must be stopped.
    shutil.rmtree(temp)
    return {'task_id': task, 'status': 'REMOVED', 'path': str(temp)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='action', required=True)
    sub.add_parser('prepare').add_argument('task')
    c = sub.add_parser('cleanup')
    c.add_argument('task')
    c.add_argument('--finished', action='store_true')
    a = p.parse_args()
    try:
        owner = identity(a.task)
        result = prepare(a.task, owner) if a.action == 'prepare' else cleanup(a.task, owner, a.finished)
        print(json.dumps(result, ensure_ascii=False))
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as exc:
        print(f'Artifact operation refused: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
