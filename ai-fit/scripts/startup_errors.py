"""Explain a failed startup without changing Windows security policy."""
from pathlib import Path


def gpu_startup_error(log_path, offset=0):
    path=Path(log_path)
    try:
        size=path.stat().st_size
        # Use only this attempt, not an unrelated traceback in the append-only log.
        start=offset if size>=offset else 0
        with path.open('rb') as stream:
            stream.seek(max(start,size-65536))
            recent=stream.read().decode('utf-8',errors='replace')
    except OSError:
        recent=''
    if 'application control policy has blocked this file' in recent.lower():
        return (
            'GPU startup blocked by Windows Application Control.\n'
            'Windows refused to load a PyTorch native library; activating another venv '
            'does not resolve this signing-policy block.\n'
            'Ask the PC owner/security administrator to review the blocked file in '
            'Windows Security / Code Integrity logs and use an approved runtime.\n'
            'The launcher has not changed or disabled Windows protection.\n'
            f'Details: {path.resolve()}'
        )
    return f'GPU startup failed. See {path.resolve()}'
