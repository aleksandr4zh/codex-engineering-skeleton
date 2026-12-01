"""Reserve app/bin for generated binaries without hiding existing source files."""
import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path

from windows_native import is_link, check_tree, native_exe

RULE = b'/bin/'


def git_call(git, root, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    return subprocess.run([git, '-C', str(root), *args], env=env, capture_output=True)


def require_ok(result):
    if result.returncode:
        raise ValueError(result.stderr.decode('utf-8', errors='replace') or 'Git check failed')
    return result.stdout


def repo_root(git, root):
    actual = require_ok(git_call(git, root, 'rev-parse', '--show-toplevel'))
    if Path(actual.decode('utf-8').strip()).resolve() != root.resolve():
        raise ValueError('Binary policy must operate on the application Git root')


def ignored(git, root):
    result = git_call(git, root, 'check-ignore', '--no-index', '--', 'bin/', 'bin/ces-output-probe.exe')
    if result.returncode not in (0, 1):
        require_ok(result)
    return set(result.stdout.splitlines()) == {b'bin/', b'bin/ces-output-probe.exe'}


def plan_binary_policy(root, git):
    """Inspect before mutation, including existing Git index and HEAD; preserve raw ignore bytes."""
    root = Path(root)
    bin_dir, ignore = root / 'bin', root / '.gitignore'
    for path in (root, bin_dir, ignore, root / '.git'):
        if is_link(path):
            raise ValueError(f'Binary policy refuses reparse point/symlink: {path}')
    if bin_dir.exists() and not bin_dir.is_dir():
        raise ValueError(f'Existing bin is not a directory: {bin_dir}')
    if ignore.exists() and not ignore.is_file():
        raise ValueError(f'Existing .gitignore is not a regular file: {ignore}')
    old = ignore.read_bytes() if ignore.exists() else None
    if old is not None and b'\x00' in old:
        raise ValueError('Unsupported .gitignore encoding; convert to Git-compatible UTF-8 before installation')
    existing = (old or b'').removeprefix(b'\xef\xbb\xbf')
    has_final_rule = bool(existing.splitlines() and existing.splitlines()[-1] == RULE)
    has_git = (root / '.git').exists()
    if has_git:
        if not (root / '.git').is_dir():
            raise ValueError('Expected standalone application Git directory')
        repo_root(git, root)
        tracked = require_ok(git_call(git, root, 'ls-files', '-z', '--', ':(top,icase)bin'))
        head = git_call(git, root, 'rev-parse', '--verify', 'HEAD')
        if head.returncode == 0:
            entries = require_ok(git_call(git, root, 'ls-tree', '-z', '--name-only', 'HEAD'))
            if any(name.lower() == b'bin' for name in entries.split(b'\0')):
                raise ValueError('Application HEAD already contains bin/; resolve tracked source/output conflict before installing')
        elif head.returncode != 128:
            require_ok(head)
        if tracked:
            raise ValueError('Application index already tracks bin/; resolve conflict before installing')
    if bin_dir.exists():
        check_tree(bin_dir)
        if any(bin_dir.iterdir()) and not (has_final_rule and has_git and ignored(git, root)):
            raise ValueError('Existing nonempty bin/ is not an established ignored output directory; classify its contents before installing')
    new = old
    if not has_final_rule:
        data = old or b''
        nl = b'\r\n' if b'\r\n' in data else b'\n'
        new = data + (nl if data and not data.endswith(b'\n') else b'') + b'# CES generated application binaries' + nl + RULE + nl
    return old, new


def apply_binary_policy(root, git, expected=None):
    root = Path(root)
    repo_root(git, root)
    old, new = plan_binary_policy(root, git)
    if expected is not None and (old, new) != expected:
        raise ValueError('Application binary policy changed after preflight; stop and inspect')
    ignore = root / '.gitignore'
    if new != old:
        # Atomic replacement preserves existing contents and does not modify a hardlink target.
        with tempfile.NamedTemporaryFile(dir=root, prefix='.ces-ignore-', delete=False) as f:
            temp = Path(f.name)
            f.write(new)
        try:
            temp.replace(ignore)
        finally:
            temp.unlink(missing_ok=True)
    (root / 'bin').mkdir(exist_ok=True)
    if not ignored(git, root):
        raise ValueError('Git does not ignore bin/; resolve conflicting ignore rules')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--apply', action='store_true')
    a = p.parse_args()
    root = Path(__file__).resolve().parents[2]
    try:
        meta = json.loads((root / '.ces/project.json').read_text(encoding='utf-8'))
        app = root / 'app'
        if meta.get('layout') != 'split-app-v1' or Path(meta['application_root']).resolve() != app or Path(meta['root']).resolve() != root:
            raise ValueError('Invalid CES application root')
        git = native_exe('git')
        if not git:
            raise ValueError('Git executable missing')
        repo_root(git, app)
        old, new = plan_binary_policy(app, git)
        if a.apply:
            apply_binary_policy(app, git, (old, new))
        print('Application bin/ policy:', 'verified/applied' if a.apply else ('would append /bin/ to .gitignore' if old != new else 'ignore rule already present'))
    except (ValueError, OSError, KeyError) as exc:
        p.exit(1, str(exc) + '\n')


if __name__ == '__main__':
    main()
