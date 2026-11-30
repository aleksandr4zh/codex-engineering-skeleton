"""Project-bound Mnemosyne CLI; no custom memory engine."""
import os,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]; env=os.environ.copy(); env['MNEMOSYNE_DATA_DIR']=str(root/'.ces/runtime/mnemosyne')
sys.dont_write_bytecode=True
from windows_native import mnemosyne_exe
exe=mnemosyne_exe(root)
env['PYTHONUTF8']='1'
if not exe: sys.exit('Mnemosyne not installed; follow mnemosyne skill.')
if len(sys.argv)<2: sys.exit('Use stats, store, recall, sleep or documented maintenance commands.')
sys.exit(subprocess.run([exe,*sys.argv[1:]],env=env).returncode)
