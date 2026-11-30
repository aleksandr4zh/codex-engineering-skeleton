#!/usr/bin/env python3
"""Run a one-shot cycle in a separate native Codex CLI session."""
import argparse,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--mode',choices=['demo','live'],default='demo');a=p.parse_args()
root=Path(__file__).resolve().parents[2]
prompt=f'You are CES Operator. Delegate exactly one {a.mode} cycle to orchestrator using loop-engineering skill. Wait for maker and checker through orchestrator, then delegate memory persistence and report only concise status. Do not implement or validate yourself.'
sys.exit(subprocess.run(['codex','exec','--cd',str(root),'--sandbox','workspace-write',prompt],cwd=root).returncode)
