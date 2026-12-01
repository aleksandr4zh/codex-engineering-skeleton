"""Project adapter: run the configured validator without interpreting acceptance criteria."""
import argparse,json,os,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--root',required=True);p.add_argument('--worktree',required=True);p.add_argument('--issue',required=True);p.add_argument('--criterion',required=True);a=p.parse_args()
try:
    root=Path(a.root).resolve(); wt=Path(a.worktree).resolve(); cfg=json.loads((root/'.ces/state/validation.json').read_text(encoding='utf-8'))
    if cfg.get('layout_pending'): raise ValueError('bootstrap must revalidate commands for app layout')
    if not wt.is_relative_to(root/'.ces/worktrees'): raise ValueError('unexpected worktree path')
    cwd=(wt/cfg.get('cwd','.')).resolve()
    if not cwd.is_relative_to(wt): raise ValueError('invalid cwd')
    cmd=cfg['validator']
    if not isinstance(cmd,list) or not cmd or not all(isinstance(x,str) for x in cmd): raise ValueError('validator not configured')
    env=os.environ.copy(); env.update(CES_ISSUE=a.issue,CES_CRITERION=a.criterion,CES_WORKTREE=str(wt))
    rc=subprocess.run(cmd,cwd=cwd,env=env).returncode
    print('VALIDATION_RESULT: '+('PASS' if rc==0 else 'FAIL'));sys.exit(0 if rc==0 else 1)
except Exception as exc:
    print('VALIDATION_RESULT: FAIL\n'+str(exc));sys.exit(1)
