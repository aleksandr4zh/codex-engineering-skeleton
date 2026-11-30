#!/usr/bin/env python3
"""Project-scoped replacement installer. Python 3.11+, no third-party dependencies."""
import argparse, json, os, shutil, shlex, subprocess, sys, uuid
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / 'skeleton'
REPLACE = ('AGENTS.md', 'AGENTS.override.md', '.codex', '.agents/skills')
# Preserve independent application folders and existing CES local memory on reinstall.

def fail(message):
    raise SystemExit(message)

def checked(root, rel):
    p = root / rel
    if not p.is_relative_to(root) or p == root:
        fail(f'Unsafe path: {p}')
    for q in (p, *p.parents):
        if q == root: break
        if q.is_symlink(): fail(f'Refusing symlink: {q}')
    return p

def remove(p):
    if p.is_dir(): shutil.rmtree(p)
    elif p.exists(): p.unlink()

def discover(root):
    paths = set(REPLACE)
    for directory, dirs, files in os.walk(root, followlinks=False):
        d = Path(directory)
        if d != root and (d / '.git').exists():
            dirs[:] = []; continue
        dirs[:] = [x for x in dirs if x not in {'.git','.ces','.codex','.agents','node_modules','.venv','venv'} and not (d/x).is_symlink()]
        if d != root:
            for name in ('AGENTS.md','AGENTS.override.md'):
                if name in files: paths.add(str((d/name).relative_to(root)))
    return sorted(paths)

def ensure_local(root, rel, content):
    p = checked(root, rel)
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding='utf-8')

def install(root, apply, github, install_memory=False):
    if root == Path(root.anchor) or root == Path.home().resolve(): fail('Choose an explicit project directory, not a filesystem root or HOME.')
    if root.is_relative_to(SOURCE.parent) or SOURCE.parent.is_relative_to(root): fail('Target must be separate from the distribution repository.')
    global_paths=(Path.home()/'.codex',Path.home()/'.agents',Path(os.environ.get('CODEX_HOME',Path.home()/'.codex')).expanduser().resolve())
    if any(root.is_relative_to(x) or x.is_relative_to(root) for x in global_paths): fail('Global config is not a project.')
    if not root.is_dir(): fail('Create the target directory first.')
    # Reject a target inside an unrelated repository or a linked worktree.
    result=subprocess.run(['git','-C',str(root),'rev-parse','--show-toplevel'],capture_output=True,text=True)
    if result.returncode==0 and Path(result.stdout.strip()).resolve()!=root: fail('Target is inside a repository; select its root.')
    if (root/'.git').is_file(): fail('Install into primary checkout, not a linked worktree/submodule.')
    paths=discover(root)
    for rel in paths: checked(root,rel)
    for rel in ('.ces','.ces/tools','.ces/templates','.ces/project.json','.ces/memory','.ces/state','.ces/fixtures','.ces/runtime','.ces/memory/CURRENT.md','.ces/memory/wiki','.ces/memory/wiki/index.md','.ces/memory/wiki/log.md','.ces/memory/sources','.ces/state/loop-state.md','.ces/state/validation.json','.ces/fixtures/demo-issues.json','.ces/.gitignore','.ces/version','.ces/memory/sources/.gitkeep','.ces/runtime/venv','.ces/runtime/mnemosyne','.ces/artifacts','.ces/artifacts/temporary','.ces/artifacts/evidence','.ces/artifacts/deliverables'):
        checked(root,rel)
    if (root/'.ces').exists() and not (root/'.ces/project.json').is_file(): fail('Existing .ces is not recognized. No changes made.')
    if (root/'.ces/project.json').exists():
        meta=json.loads((root/'.ces/project.json').read_text())
        if meta.get('format')!='ces-project-v1': fail('Unknown CES project metadata.')
        if Path(meta['root']).resolve()!=root: fail('Project moved/copied; resolve project identity before reinstalling.')
    else: meta={'format':'ces-project-v1','id':str(uuid.uuid4()),'root':str(root)}
    print('Target:', root)
    print('Replace without backups:', ', '.join(paths))
    print('Preserve application, Git history, other projects, global configuration and existing CES memory.')
    if not apply: print('Dry run only. Add --apply to install.'); return
    if result.returncode!=0: subprocess.run(['git','init',str(root)],check=True)
    for rel in paths: remove(checked(root,rel))
    # Replace only managed infrastructure; never merge previous agent instructions.
    for name in ('AGENTS.md','.codex','.agents/skills','.ces/tools','.ces/templates'):
        dest=checked(root,name)
        if name in ('.ces/tools','.ces/templates'): remove(dest)
        dest.parent.mkdir(parents=True,exist_ok=True)
        src=SOURCE/name
        if src.is_dir(): shutil.copytree(src,dest)
        else: shutil.copy2(src,dest)
    ensure_local(root,'.ces/project.json',json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
    ensure_local(root,'.ces/.gitignore','/runtime/\n/worktrees/\n/project.json\n/state/\n/memory/\n/artifacts/\n')
    ignore=checked(root,'.ces/.gitignore')
    current=ignore.read_text(encoding='utf-8')
    if '/artifacts/' not in current.splitlines():
        with ignore.open('a',encoding='utf-8') as f: f.write(('' if not current or current.endswith('\n') else '\n')+'/artifacts/\n')
    for kind in ('temporary','evidence','deliverables'):
        checked(root,f'.ces/artifacts/{kind}').mkdir(parents=True,exist_ok=True)
    ensure_local(root,'.ces/memory/CURRENT.md','# Current project\n\nBootstrap pending. No project facts confirmed.\n')
    ensure_local(root,'.ces/memory/wiki/index.md','---\nokf_version: "0.2"\n---\n\n# Project knowledge\n\nNo concepts yet.\n')
    ensure_local(root,'.ces/memory/wiki/log.md','# Log\n')
    ensure_local(root,'.ces/memory/sources/.gitkeep','')
    ensure_local(root,'.ces/state/loop-state.md','# Loop State\n\n## Completed\n\n## Failures\n\n## In Progress\n')
    ensure_local(root,'.ces/state/validation.json','{"cwd":".","maker_checks":[],"validator":[] }\n')
    ensure_local(root,'.ces/fixtures/demo-issues.json','[]\n')
    (root/'.ces/runtime').mkdir(exist_ok=True)
    (root/'.ces/version').write_text((SOURCE.parent/'VERSION').read_text(encoding='utf-8'),encoding='utf-8')
    py=str(Path(sys.executable).resolve()); local_env=root/'.ces/runtime/venv'; local_mn=local_env/'bin/mnemosyne'
    if install_memory and not local_mn.is_file() and not shutil.which('mnemosyne'):
        subprocess.run([py,'-m','venv',str(local_env)],check=True)
        subprocess.run([str(local_env/'bin/python'),'-m','pip','install','mnemosyne-memory[mcp]'],check=True)
    mn=str(local_mn) if local_mn.is_file() else shutil.which('mnemosyne') or 'mnemosyne'
    # Hooks and MCP intentionally share the primary checkout data path, not worktree-relative paths.
    cfg=(root/'.codex/config.toml')
    cfg.write_text('[features]\nhooks = true\n\n[agents]\nmax_depth = 3\n\n[mcp_servers.mnemosyne]\ncommand = '+json.dumps(mn)+'\nargs = ["mcp"]\nstartup_timeout_sec = 30\n\n[mcp_servers.mnemosyne.env]\nMNEMOSYNE_DATA_DIR = '+json.dumps(str(root/'.ces/runtime/mnemosyne'))+'\n'+ ('\n[mcp_servers.github]\nurl = "https://api.githubcopilot.com/mcp/"\nbearer_token_env_var = "GITHUB_PERSONAL_ACCESS_TOKEN"\n' if github else ''),encoding='utf-8')
    hooks={}
    for event in ('SessionStart','UserPromptSubmit','SubagentStart','SubagentStop','Stop','PreCompact'):
        handler={'type':'command','command':shlex.join([py,str(root/'.codex/hooks/lifecycle.py'),str(root)]),'timeout':30}
        if event in ('SessionStart','UserPromptSubmit','SubagentStart'): handler['additionalContextLimit']=2400
        hooks[event]=[{'hooks':[handler]}]
    (root/'.codex/hooks.json').write_text(json.dumps({'hooks':hooks},indent=2)+'\n')
    print('Installed. Install Mnemosyne if missing, then open Codex in target and trust project/hooks. No global config changed.')

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--target',required=True);p.add_argument('--apply',action='store_true');p.add_argument('--github',action='store_true');p.add_argument('--install-memory',action='store_true',help='Install Mnemosyne in project-local venv if absent'); a=p.parse_args()
    raw=Path(a.target).expanduser().absolute()
    if raw.resolve()!=raw or raw.is_symlink(): fail('Use canonical target path; symlink targets are refused.')
    install(raw.resolve(),a.apply,a.github,a.install_memory)
if __name__=='__main__': main()
