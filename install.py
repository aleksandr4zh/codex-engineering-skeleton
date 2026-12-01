"""Project-scoped replacement installer. Python 3.11+, no third-party dependencies."""
import argparse, json, os, shutil, subprocess, sys, uuid
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / 'skeleton'
sys.dont_write_bytecode=True
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
sys.path.insert(0, str(SOURCE / '.ces/tools'))
from windows_native import is_link, check_tree, native_exe, mnemosyne_exe, hook_command
from layout import LAYOUT, plan, relocate, verify_repo, git_run
from binary_policy import plan_binary_policy, apply_binary_policy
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
        if is_link(q): fail(f'Refusing reparse point/symlink: {q}')
    return p

def remove(p):
    if p.is_dir(): shutil.rmtree(p)
    elif p.exists(): p.unlink()

def discover(root, split=False):
    paths = set(REPLACE)
    for directory, dirs, files in os.walk(root, followlinks=False):
        d = Path(directory)
        if d != root and (d / '.git').exists():
            dirs[:] = []; continue
        dirs[:] = [x for x in dirs if x not in {'.git','.ces','.codex','.agents','node_modules','.venv','venv'} and not (split and d == root and x.lower() == 'app') and not is_link(d/x)]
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
    for ancestor in root.parents:
        if (ancestor/'.ces/project.json').is_file():
            fail('Target is inside another CES workspace; install only at its canonical root.')
    # Reject a target inside an unrelated repository or a linked worktree.
    checked(root,'.git')
    git_env={k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
    git = native_exe('git')
    if not git: fail('Git for Windows (git.exe) is required on PATH.')
    result=subprocess.run([git,'-C',str(root),'rev-parse','--show-toplevel'],capture_output=True,encoding='utf-8',errors='replace',env=git_env)
    if result.returncode==0 and Path(result.stdout.strip()).resolve()!=root: fail('Target is inside a repository; select its root.')
    if (root/'.git').is_file(): fail('Install into primary checkout, not a linked worktree/submodule.')
    if (root/'.git').exists() and result.returncode!=0: fail('Existing Git repository could not be inspected; refusing replacement.')
    for rel in ('.ces','.ces/tools','.ces/templates','.ces/project.json','.ces/memory','.ces/state','.ces/fixtures','.ces/runtime','.ces/memory/CURRENT.md','.ces/memory/wiki','.ces/memory/wiki/index.md','.ces/memory/wiki/log.md','.ces/memory/sources','.ces/state/loop-state.md','.ces/state/validation.json','.ces/fixtures/demo-issues.json','.ces/.gitignore','.ces/version','.ces/memory/sources/.gitkeep','.ces/runtime/venv','.ces/runtime/venv/Scripts','.ces/runtime/venv/Scripts/python.exe','.ces/runtime/venv/Scripts/mnemosyne.exe','.ces/runtime/mnemosyne','.ces/project.json.layout-tmp','.ces/artifacts','.ces/artifacts/temporary','.ces/artifacts/evidence','.ces/artifacts/deliverables'):
        checked(root,rel)
    if (root/'.ces').exists() and not (root/'.ces/project.json').is_file(): fail('Existing .ces is not recognized. No changes made.')
    if (root/'.ces/project.json').exists():
        meta=json.loads((root/'.ces/project.json').read_text(encoding='utf-8'))
        if meta.get('format')!='ces-project-v1': fail('Unknown CES project metadata.')
        if Path(meta['root']).resolve()!=root: fail('Project moved/copied; resolve project identity before reinstalling.')
    else: meta={'format':'ces-project-v1','id':str(uuid.uuid4()),'root':str(root)}
    paths=list(REPLACE) if meta.get('layout') == LAYOUT else discover(root)
    for rel in paths: checked(root,rel)
    try:
        moves, replacements, splitting=plan(root,meta,git,paths)
        binary_plan=plan_binary_policy(root if splitting else root/'app',git)
        if splitting and (root/'.ces/state/validation.json').exists():
            if not isinstance(json.loads((root/'.ces/state/validation.json').read_text(encoding='utf-8')),dict): fail('Invalid legacy validation configuration')
        for rel in (*paths, '.ces/tools', '.ces/templates'):
            check_tree(checked(root,rel))
        if not (SOURCE/'.ces/tools').is_dir(): fail('Incomplete CES distribution: .ces/tools')
        check_tree(SOURCE/'.ces/tools')
        for item in ('AGENTS.md','.codex','.agents/skills','.ces/templates'):
            if not (SOURCE/item).exists(): fail(f'Incomplete CES distribution: {item}')
            check_tree(SOURCE/item)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc: fail(str(exc))
    print('Target:', root)
    print('Application root:', root/'app')
    print('Move into app (including Git metadata):', ', '.join(p.name for p in moves) or 'none')
    print('Replace without backups:', ', '.join(replacements))
    print('Application binaries: ensure app/bin/; preserve app/.gitignore and append /bin/ if needed.')
    print('Preserve application, Git history, other projects, global configuration and existing CES memory.')
    if not apply: print('Dry run only. Add --apply to install.'); return
    # Fail before moving or deleting existing configuration if a dependency is unusable.
    if os.name=='nt' and not native_exe('powershell'): fail('Windows PowerShell (powershell.exe) is required on PATH.')
    py=str(Path(sys.executable).resolve())
    local_env=root/'.ces/runtime/venv'
    if install_memory and not mnemosyne_exe(root):
        ensure_local(root,'.ces/project.json',json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
        ensure_local(root,'.ces/.gitignore','/runtime/\n/worktrees/\n/project.json\n/state/\n/memory/\n/artifacts/\n__pycache__/\n*.pyc\n')
        subprocess.run([py,'-m','venv',str(local_env)],check=True)
        subprocess.run([str(local_env/'Scripts/python.exe'),'-m','pip','install','mnemosyne-memory[mcp]'],check=True)
    mn=mnemosyne_exe(root)
    if install_memory:
        if not mn: fail('Mnemosyne executable missing after installation; old project configuration preserved.')
        subprocess.run([mn,'--help'],check=True,stdout=subprocess.DEVNULL,timeout=60)
    # An explicitly deferred memory installation keeps an executable placeholder.
    mn=mn or 'mnemosyne.exe'
    if splitting:
        # Recheck plan after dependency setup; stop if another process changed the tree.
        current, current_replacements, _ = plan(root, meta, git, paths)
        if current != moves or current_replacements != replacements or plan_binary_policy(root,git) != binary_plan:
            fail('Project changed during preflight; rerun dry-run.')
        meta=relocate(root,moves,meta)
    app=root/'app'
    if not (app/'.git').exists(): subprocess.run([git,'init',str(app)],check=True,env=git_env)
    verify_repo(git,app)
    try:
        apply_binary_policy(app,git,binary_plan)
    except (ValueError, OSError) as exc: fail(str(exc))
    if not (root/'.git').exists(): subprocess.run([git,'init',str(root)],check=True,env=git_env)
    verify_repo(git,root)
    root_ignore=checked(root,'.gitignore')
    if not root_ignore.exists(): root_ignore.write_text('/app/\n',encoding='utf-8')
    if not git_run(git,root,'check-ignore','app/'):
        fail('CES root Git does not exclude app/.')
    for rel in replacements:
        remove(checked(root,rel))
    # Replace only managed infrastructure; never merge previous agent instructions.
    for name in ('AGENTS.md','.codex','.agents/skills','.ces/tools','.ces/templates'):
        dest=checked(root,name)
        if name in ('.ces/tools','.ces/templates'): remove(dest)
        dest.parent.mkdir(parents=True,exist_ok=True)
        src=SOURCE/name
        if src.is_dir(): shutil.copytree(src,dest,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        else: shutil.copy2(src,dest)
    ensure_local(root,'.ces/project.json',json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
    ensure_local(root,'.ces/.gitignore','/runtime/\n/worktrees/\n/project.json\n/state/\n/memory/\n/artifacts/\n__pycache__/\n*.pyc\n')
    ignore=checked(root,'.ces/.gitignore')
    current=ignore.read_text(encoding='utf-8')
    missing=[line for line in ('/runtime/','/worktrees/','/project.json','/state/','/memory/','/artifacts/','__pycache__/','*.pyc') if line not in current.splitlines()]
    if missing:
        with ignore.open('a',encoding='utf-8') as f: f.write(('' if not current or current.endswith('\n') else '\n')+'\n'.join(missing)+'\n')
    for kind in ('temporary','evidence','deliverables'):
        checked(root,f'.ces/artifacts/{kind}').mkdir(parents=True,exist_ok=True)
    current_path=checked(root,'.ces/memory/CURRENT.md')
    if splitting and current_path.exists():
        previous=current_path.read_text(encoding='utf-8')
        prefix='# Current project\n\nBootstrap pending: app/ layout migration; revalidate paths and build commands. Prior snapshot follows.\n\n'
        current_path.write_text(prefix+previous,encoding='utf-8')
    ensure_local(root,'.ces/memory/CURRENT.md','# Current project\n\nBootstrap pending. No project facts confirmed. Application root: app/.\n')
    ensure_local(root,'.ces/memory/wiki/index.md','---\nokf_version: "0.2"\n---\n\n# Project knowledge\n\nNo concepts yet.\n')
    ensure_local(root,'.ces/memory/wiki/log.md','# Log\n')
    ensure_local(root,'.ces/memory/sources/.gitkeep','')
    ensure_local(root,'.ces/state/loop-state.md','# Loop State\n\n## Completed\n\n## Failures\n\n## In Progress\n')
    validation=checked(root,'.ces/state/validation.json')
    if splitting and validation.exists():
        previous_validation=json.loads(validation.read_text(encoding='utf-8'))
        previous_validation['layout_pending']=True
        validation.write_text(json.dumps(previous_validation,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    ensure_local(root,'.ces/state/validation.json','{"cwd":".","maker_checks":[],"validator":[] }\n')
    ensure_local(root,'.ces/fixtures/demo-issues.json','[]\n')
    (root/'.ces/runtime').mkdir(exist_ok=True)
    (root/'.ces/version').write_text((SOURCE.parent/'VERSION').read_text(encoding='utf-8'),encoding='utf-8')
    # Hooks and MCP intentionally share the primary checkout data path, not worktree-relative paths.
    cfg=(root/'.codex/config.toml')
    cfg.write_text('[features]\nhooks = true\n\n[agents]\nmax_depth = 3\n\n[mcp_servers.mnemosyne]\ncommand = '+json.dumps(mn,ensure_ascii=False)+'\nargs = ["mcp"]\nstartup_timeout_sec = 30\n\n[mcp_servers.mnemosyne.env]\nMNEMOSYNE_DATA_DIR = '+json.dumps(str(root/'.ces/runtime/mnemosyne'),ensure_ascii=False)+'\nPYTHONUTF8 = "1"\nPYTHONIOENCODING = "utf-8"\n'+ ('\n[mcp_servers.github]\nurl = "https://api.githubcopilot.com/mcp/"\nbearer_token_env_var = "GITHUB_PERSONAL_ACCESS_TOKEN"\n' if github else ''),encoding='utf-8')
    hooks={}
    for event in ('SessionStart','UserPromptSubmit','SubagentStart','SubagentStop','Stop','PreCompact'):
        command=hook_command(py,root/'.codex/hooks/lifecycle.py',root)
        handler={'type':'command','command':command,'commandWindows':command,'timeout':30}
        if event in ('SessionStart','UserPromptSubmit','SubagentStart'): handler['additionalContextLimit']=2400
        hooks[event]=[{'hooks':[handler]}]
    (root/'.codex/hooks.json').write_text(json.dumps({'hooks':hooks},indent=2)+'\n')
    print('Installed. Install Mnemosyne if missing, then open Codex in target and trust project/hooks. No global config changed.')

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--target',required=True);p.add_argument('--apply',action='store_true');p.add_argument('--github',action='store_true');p.add_argument('--install-memory',action='store_true',help='Install Mnemosyne in project-local venv if absent'); a=p.parse_args()
    raw=Path(a.target).expanduser().absolute()
    if raw.resolve()!=raw or is_link(raw): fail('Use canonical target path; symlink targets are refused.')
    if os.name != 'nt' and a.apply: fail('CES v0.5 targets native Windows. Run the installer in Windows PowerShell, not a Linux environment.')
    install(raw.resolve(),a.apply,a.github,a.install_memory)
if __name__=='__main__': main()
