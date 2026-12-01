"""One-time split of an existing checkout into app/; no history rewrite or copies."""
import json
import os
import subprocess
from pathlib import Path

from windows_native import is_link, check_tree

LAYOUT = 'split-app-v1'
ROOT_AI = {'agents.md', 'agents.override.md', '.codex'}


def git_run(git, root, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    return subprocess.run([git, '-C', str(root), *args], env=env,
                          capture_output=True, encoding='utf-8', errors='strict', check=True).stdout


def verify_repo(git, root):
    if is_link(root / '.git') or not (root / '.git').is_dir():
        raise ValueError(f'Expected standalone Git directory: {root}')
    if Path(git_run(git, root, 'rev-parse', '--show-toplevel').strip()).resolve() != root:
        raise ValueError(f'Unexpected Git root: {root}')


def check_movable_repo(git, root):
    verify_repo(git, root)
    if sum(line.startswith('worktree ') for line in git_run(git, root, 'worktree', 'list', '--porcelain').splitlines()) != 1:
        raise ValueError('Existing linked Git worktrees: remove/resolve them before migration')
    if (root / '.git/worktrees').exists() and any((root / '.git/worktrees').iterdir()):
        raise ValueError('Existing linked Git worktree metadata: resolve before migration')
    for rel in ('.git/modules', '.git/objects/info/alternates', '.git/commondir', '.git/index.lock', '.git/config.lock', '.git/MERGE_HEAD', '.git/rebase-merge', '.git/rebase-apply', '.git/CHERRY_PICK_HEAD', '.git/REVERT_HEAD', '.git/sequencer'):
        if (root / rel).exists():
            raise ValueError(f'Unsupported Git relocation state: {rel}')
    if (root / '.gitmodules').exists() or any(line.startswith('160000 ') for line in git_run(git, root, 'ls-files', '--stage').splitlines()):
        raise ValueError('Git submodules require a separate relocation plan')
    config = git_run(git, root, 'config', '--local', '--list').lower().splitlines()
    if any(line.startswith(('core.worktree=', 'core.hookspath=', 'include.path=', 'includeif.')) for line in config):
        raise ValueError('Git path-dependent configuration requires separate relocation review')


def plan(root, meta, git, paths):
    """Return top-level moves and mapped replacement paths; no writes."""
    app = root / 'app'
    if meta.get('layout') == LAYOUT:
        if is_link(app) or not app.is_dir() or Path(meta.get('application_root', '')).resolve() != app:
            raise ValueError('Existing application root is missing or does not match metadata')
        # Preserve app contents on CES updates; installer checks reserved bin and ignore separately.
        verify_repo(git, app)
        if (root / '.git').exists():
            verify_repo(git, root)
            if git_run(git, root, 'ls-files', '--', 'app'):
                raise ValueError('CES Git already tracks app/: resolve index before update')
        if is_link(root / '.gitignore') or not (root / '.gitignore').is_file():
            raise ValueError('CES root .gitignore missing; resolve before update')
        if (root / '.git').exists():
            git_run(git, root, 'check-ignore', 'app/')
        return [], [p for p in paths if Path(p).parts[0].lower() != 'app'], False
    if meta.get('layout'):
        raise ValueError('Unknown project layout')
    if (root / '.ces/project.json.layout-tmp').exists():
        raise ValueError('Interrupted relocation metadata: resolve before retry')
    if app.exists() or is_link(app):
        raise ValueError('Existing app/ without split-layout marker: refuse ambiguous relocation; inspect separately')
    if (root / '.ces/worktrees').exists() and any((root / '.ces/worktrees').iterdir()):
        raise ValueError('Active or stale CES worktrees: resolve before migration')
    entries = [p for p in sorted(root.iterdir(), key=lambda p: p.name.casefold())
               if p.name.lower() not in ROOT_AI and p.name.lower() != '.ces']
    for p in entries:
        check_tree(p)
        if p.name.lower() != '.git' and p.is_dir():
            for directory, dirs, files in os.walk(p, followlinks=False):
                if any(n.lower() == '.git' for n in dirs + files):
                    raise ValueError(f'Nested Git repository requires separate relocation: {directory}')
    if (root / '.git').exists():
        check_movable_repo(git, root)
    # Old AI configuration is deleted, not retained as app files. Preserve
    # unrelated .agents content by moving it with the original project.
    mapped = [p if Path(p).parts[0].lower() in ROOT_AI else str(Path('app') / p) for p in paths]
    return entries, mapped, True


def relocate(root, moves, meta):
    """Move entries on the same volume; rollback completed moves on ordinary failure."""
    app = root / 'app'
    app.mkdir()  # exclusive; never adopt an unknown directory
    done = []
    try:
        for p in moves:
            dest = app / p.name
            if dest.exists() or is_link(dest):
                raise ValueError(f'Move collision: {dest}')
            p.rename(dest)
            done.append((p, dest))
        # Record layout before destructive Full Replace. Use an atomic metadata write.
        new = {**meta, 'layout': LAYOUT, 'application_root': str(app), 'project_root': str(root)}
        marker = root / '.ces/project.json'
        marker.parent.mkdir(parents=True, exist_ok=True)
        temp = marker.with_name('project.json.layout-tmp')
        with temp.open('x', encoding='utf-8') as f:
            json.dump(new, f, ensure_ascii=False, indent=2)
            f.write('\n')
        try:
            temp.replace(marker)
        except BaseException:
            temp.unlink(missing_ok=True)
            raise
        return new
    except BaseException:
        # No deletion of application data. A failed rollback is a manual recovery
        # blocker; the installer must not continue with a partially moved tree.
        for original, dest in reversed(done):
            if original.exists() or is_link(original):
                raise RuntimeError(f'Relocation interrupted; recover {dest} manually; collision at {original}')
            dest.rename(original)
        app.rmdir()
        raise
