#!/usr/bin/env python3
"""Project-bound Mnemosyne CLI; no custom memory engine."""
import os,shutil,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]; env=os.environ.copy(); env['MNEMOSYNE_DATA_DIR']=str(root/'.ces/runtime/mnemosyne')
local=root/'.ces/runtime/venv/bin/mnemosyne'
exe=str(local) if local.is_file() else shutil.which('mnemosyne')
if not exe: sys.exit('Mnemosyne not installed; follow mnemosyne skill.')
if len(sys.argv)<2: sys.exit('Use stats, store, recall, sleep or documented maintenance commands.')
sys.exit(subprocess.run([exe,*sys.argv[1:]],env=env).returncode)
