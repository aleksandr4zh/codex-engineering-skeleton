#!/usr/bin/env python3
"""Ownership-aware global skill / stdio MCP management (POSIX, explicit actions)."""
import argparse, hashlib, json, os, re, shutil, subprocess, tempfile, tomllib
from pathlib import Path
from contextlib import contextmanager
import fcntl
root=Path(__file__).resolve().parents[2]
pid=json.loads((root/'.ces/project.json').read_text())['id']
home=Path.home().resolve(); codex_home=Path(os.environ.get('CODEX_HOME',home/'.codex')).expanduser().resolve()
registry=home/'.local/share/ces/managed-resources.json'

def die(x): raise SystemExit(x)
def namecheck(n):
    if not re.fullmatch(r'[A-Za-z0-9_-]+',n): die('Unsafe name')
def safe_path(p):
    for x in (p,*p.parents):
        if x.is_symlink(): die(f'Symlink refused: {x}')
    return p

def hash_skill(p):
    safe_path(p)
    if not p.is_dir(): die('Skill not found')
    h=hashlib.sha256()
    for f in sorted(p.rglob('*')):
        if f.is_symlink(): die('Symlink inside skill refused')
        if f.is_file(): h.update(str(f.relative_to(p)).encode()+b'\0'+hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()
def mcp_entry(name):
    f=safe_path(codex_home/'config.toml')
    if not f.exists(): return None
    with f.open('rb') as fd: return tomllib.load(fd).get('mcp_servers',{}).get(name)
def digest(entry): return hashlib.sha256(json.dumps(entry,sort_keys=True,default=str).encode()).hexdigest()
def fingerprint(kind,name):
    if kind=='skill': return hash_skill(home/'.agents/skills'/name)
    entry=mcp_entry(name)
    if entry is None: die('MCP missing')
    return digest(entry)
@contextmanager
def locked():
    safe_path(registry); registry.parent.mkdir(parents=True,exist_ok=True)
    lock=safe_path(registry.with_suffix('.lock'))
    with lock.open('a') as fd:
        fcntl.flock(fd,fcntl.LOCK_EX)
        data=json.loads(registry.read_text()) if registry.exists() else {}
        yield data
        with tempfile.NamedTemporaryFile('w',dir=registry.parent,delete=False) as out:
            json.dump(data,out,indent=2); tmp=out.name
        os.replace(tmp,registry)
def cli(*args):
    # Neutral temporary directory prevents repository-local config selection.
    with tempfile.TemporaryDirectory() as d: subprocess.run(['codex','mcp',*args],cwd=d,check=True)

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='action',required=True)
    sub.add_parser('list'); a=sub.add_parser('add-skill'); a.add_argument('name');a.add_argument('source'); a=sub.add_parser('add-mcp');a.add_argument('name');a.add_argument('command',nargs=argparse.REMAINDER)
    for x in ('remove','claim','release'):
        a=sub.add_parser(x);a.add_argument('kind',choices=['skill','mcp']);a.add_argument('name')
    a=p.parse_args()
    if a.action!='list': namecheck(a.name)
    with locked() as r:
        if a.action=='list': print(json.dumps(r,indent=2)); return
        kind='skill' if a.action=='add-skill' else 'mcp' if a.action=='add-mcp' else a.kind
        key=f'{kind}:{a.name}' if kind=='skill' else f'{kind}:{codex_home}:{a.name}'
        dest=safe_path(home/'.agents/skills'/a.name)
        if a.action.startswith('add-'):
            if key in r: die('Already managed; claim existing resource instead')
            if kind=='skill':
                if dest.exists(): die('External global skill exists; refusing replacement')
                src=Path(a.source).expanduser().resolve(); hash_skill(src)
                if not (src/'SKILL.md').is_file(): die('SKILL.md missing')
                dest.parent.mkdir(parents=True,exist_ok=True); shutil.copytree(src,dest)
            else:
                if mcp_entry(a.name) is not None: die('External global MCP exists; refusing replacement')
                cmd=a.command; cmd=cmd[1:] if cmd and cmd[0]=='--' else cmd
                if not cmd: die('Command required')
                cli('add',a.name,'--',*cmd)
            r[key]={'kind':kind,'name':a.name,'created_by':pid,'users':[pid],'fingerprint':fingerprint(kind,a.name)}
        else:
            if key not in r: die('Not CES-managed; refusing')
            item=r[key]
            if fingerprint(kind,a.name)!=item['fingerprint']: die('Resource changed outside CES; refusing')
            if a.action=='claim':
                if pid not in item['users']: item['users'].append(pid)
            elif a.action=='release':
                if pid in item['users']: item['users'].remove(pid)
            else:
                if item['created_by']!=pid: die('Only creating project can remove this resource')
                if set(item['users'])-{pid}: die('Other CES projects still use it')
                if kind=='skill': shutil.rmtree(dest)
                else: cli('remove',a.name)
                del r[key]
if __name__=='__main__': main()
