"""Run a one-shot cycle in a separate native Codex CLI session."""
import argparse,subprocess,sys
from pathlib import Path
sys.dont_write_bytecode=True
from windows_native import native_exe
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--mode',choices=['demo','live'],default='demo');a=p.parse_args()
root=Path(__file__).resolve().parents[2]
prompt=f'You are CES Operator. Delegate exactly one {a.mode} cycle to orchestrator using loop-engineering skill. Use the independent app Git repository from .ces/project.json; keep CES state at root. Wait for maker and checker through orchestrator, then delegate memory persistence and, after terminal completion and original Act cleanup, delegate Artifact Manager to clean the exact task-owned temporary directory only when all writers have stopped and required output is preserved. Report only concise status. Do not implement or validate yourself.'
codex=native_exe('codex')
if not codex: sys.exit('Native codex.exe not found on PATH; see README.')
sys.exit(subprocess.run([codex,'exec','--cd',str(root),'--sandbox','workspace-write',prompt],cwd=root).returncode)
