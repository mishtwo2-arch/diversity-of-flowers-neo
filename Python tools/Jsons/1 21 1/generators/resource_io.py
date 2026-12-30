"""Shared, safe resource paths and JSON writes for the 1.21.1 generator."""
import json
import os
import re
import shutil
import tempfile
from datetime import datetime
from pathlib import Path

TOOL_DIR = Path(__file__).resolve().parent.parent
_root = None
_overwrite = False
_dry_run = False
_pending = {}


def configure(resources_dir=None, overwrite=False, dry_run=False):
    global _root, _overwrite, _dry_run, _pending
    if resources_dir is None:
        for folder in (TOOL_DIR, *TOOL_DIR.parents):
            if (folder / 'build.gradle').is_file() or (folder / 'build.gradle.kts').is_file():
                resources_dir = folder / 'src/main/resources'
                break
        else:
            raise ValueError('Project not found. Set RESOURCES_DIR in run.py to the full path of src/main/resources.')
    path = Path(resources_dir).expanduser()
    if not path.is_absolute():
        path = TOOL_DIR / path
    _root = path.resolve()
    if _root.exists() and not _root.is_dir():
        raise ValueError(f'Not a directory: {_root}')
    _overwrite = overwrite
    _dry_run = dry_run
    _pending = {}
    print(f'[RESOURCES] {_root}')


def validate_id(value, label='ID'):
    if not isinstance(value, str) or not re.fullmatch(r'[a-z0-9_][a-z0-9_-]*', value):
        raise ValueError(f'Invalid {label}: {value!r} (use lowercase letters, digits, _ or -)')
    return value


def validate_resource_location(value):
    if not isinstance(value, str) or not re.fullmatch(r'[a-z0-9_.-]+:[a-z0-9_./-]+', value):
        raise ValueError(f'Invalid resource location: {value!r}')
    return value


def resource_path(relative):
    if _root is None:
        raise RuntimeError('Call configure() before generating resources.')
    path = (_root / relative).resolve()
    if not path.is_relative_to(_root):
        raise ValueError(f'Path outside resources: {path}')
    return path


def read_json(path, default=None):
    if path in _pending:
        # Return a separate object so changes cannot mutate the pending snapshot.
        return json.loads(_pending[path])
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding='utf-8-sig'))
    except (OSError, ValueError) as exc:
        raise ValueError(f'Cannot read JSON {path}: {exc}') from exc


def queue_json(path, data, merge=False):
    existing = read_json(path)
    if existing == data and (path.exists() or path in _pending):
        return
    if path in _pending and not merge:
        raise ValueError(f'Conflicting generators target the same file: {path}')
    if path.exists() and not merge and not _overwrite:
        print(f'[SKIP existing] {path.relative_to(_root)}')
        return
    _pending[path] = json.dumps(data, ensure_ascii=False, indent=2) + '\n'


def finish():
    """All JSON has been validated/staged before any resource is written."""
    if not _pending:
        print('[DONE] No changes.')
        return
    for path in _pending:
        print(f'[{"UPDATE" if path.exists() else "CREATE"}] {path.relative_to(_root)}')
    if _dry_run:
        print(f'[DRY RUN] {len(_pending)} file(s); nothing written.')
        _pending.clear()
        return
    existing = [path for path in _pending if path.exists()]
    if existing:
        backup = TOOL_DIR / 'backups' / datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        for path in existing:
            dst = backup / path.relative_to(_root)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dst)
        print(f'[BACKUP] {backup}')
    for path, content in _pending.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        # Atomic replacement per file prevents truncated JSON on interrupted writes.
        fd, tmp = tempfile.mkstemp(prefix='.flower_', suffix='.tmp', dir=path.parent)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as file:
                file.write(content)
            os.replace(tmp, path)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
    print(f'[DONE] {len(_pending)} file(s).')
    _pending.clear()
