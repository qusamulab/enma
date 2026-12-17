"""File output shared by offline reports."""

from __future__ import annotations

from pathlib import Path
from tempfile import NamedTemporaryFile


def write_private_text(path: Path, text: str) -> None:
    """Publish complete UTF-8 files with owner-only permissions on POSIX."""
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise OSError(f"Expected a regular output file: {path}")

    # Keep the temporary file on the same filesystem for atomic replacement.
    # Closing before replace also works on Windows. The context cleans up on failure.
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete_on_close=False
    ) as tmp:
        tmp.write(text)
        tmp.close()
        Path(tmp.name).replace(path)
