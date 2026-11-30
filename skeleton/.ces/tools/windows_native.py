"""Windows-native CES launch and path helpers (stdlib only)."""
import base64
import os
import re
import shutil
import stat
import subprocess
from pathlib import Path


def is_link(path):
    """Detect symlinks, NTFS junctions and other reparse points, even if dangling."""
    try:
        info = Path(path).lstat()
    except FileNotFoundError:
        return False
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def check_tree(path):
    """Reject reparse points before a recursive delete or copy. No concurrent writers."""
    if is_link(path):
        raise ValueError(f'Reparse point/symlink refused: {path}')
    if Path(path).is_dir():
        for directory, dirs, files in os.walk(path, followlinks=False):
            for name in dirs + files:
                p = Path(directory) / name
                if is_link(p):
                    raise ValueError(f'Reparse point/symlink refused: {p}')


def native_exe(name):
    # Prefer the real native executable, not an npm .cmd or PowerShell shim.
    if os.name != 'nt':
        return shutil.which(name)  # portable test helpers only; installer CLI refuses non-Windows apply
    for directory in os.get_exec_path():
        base=Path(directory.strip(chr(34)))
        if not base.is_absolute():
            continue
        candidate=base/(name+'.exe')
        if candidate.is_file():
            return str(candidate)
    return None


def mnemosyne_exe(root):
    local = Path(root) / '.ces/runtime/venv/Scripts/mnemosyne.exe'
    return str(local) if local.is_file() else native_exe('mnemosyne')


def safe_component(name):
    # Windows device names are reserved even when a file has an extension.
    return bool(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,127}', name)) and not re.fullmatch(
        r'(?i:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])', name)


def ps_literal(value):
    return "'" + str(value).replace("'", "''") + "'"


def hook_command(python, script, root):
    """Quote-free outer command usable from PowerShell or cmd.exe.

    Forward hook JSON through stdin with UTF-8 rather than interpolating it
    into shell code. Encode only the fixed launcher and trusted paths.
    """
    args = subprocess.list2cmdline(['-X', 'utf8', str(script), str(root)])
    source = f'''$ErrorActionPreference = 'Stop'
$utf8 = New-Object System.Text.UTF8Encoding($false)
[Console]::InputEncoding = $utf8
[Console]::OutputEncoding = $utf8
$info = New-Object System.Diagnostics.ProcessStartInfo
$info.FileName = {ps_literal(python)}
$info.Arguments = {ps_literal(args)}
$info.UseShellExecute = $false
$info.CreateNoWindow = $true
$info.RedirectStandardInput = $true
$info.RedirectStandardOutput = $true
$info.RedirectStandardError = $true
$info.StandardOutputEncoding = $utf8
$info.StandardErrorEncoding = $utf8
$info.EnvironmentVariables['PYTHONUTF8'] = '1'
$info.EnvironmentVariables['PYTHONIOENCODING'] = 'utf-8'
$p = [System.Diagnostics.Process]::Start($info)
$out = $p.StandardOutput.ReadToEndAsync()
$err = $p.StandardError.ReadToEndAsync()
[Console]::OpenStandardInput().CopyTo($p.StandardInput.BaseStream)
$p.StandardInput.Close()
$p.WaitForExit()
[Console]::Out.Write($out.GetAwaiter().GetResult())
[Console]::Error.Write($err.GetAwaiter().GetResult())
exit $p.ExitCode
'''
    payload = base64.b64encode(source.encode('utf-16-le')).decode('ascii')
    return 'powershell.exe -NoProfile -NonInteractive -EncodedCommand ' + payload
