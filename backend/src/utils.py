from pathlib import Path


def safe_path_join(base: Path, name: str) -> Path:
    resolved = (base / name).resolve()
    if not str(resolved).startswith(str(base.resolve())):
        raise ValueError("Path traversal attempt detected")
    return resolved
