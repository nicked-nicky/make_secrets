"""Tiny hook: make sure the generated secrets dir is ignored by git."""

from __future__ import annotations

from pathlib import Path


def gitignore_pattern(out_dir: Path, cwd: Path | None = None) -> str | None:
    """Return the `.gitignore` pattern for `out_dir`, relative to `cwd`."""
    base = (cwd or Path.cwd()).resolve()
    try:
        rel = out_dir.resolve().relative_to(base)
    except ValueError:
        return None  # outside cwd: no safe relative pattern
    if not rel.parts:
        return None  # cwd itself
    return rel.as_posix().rstrip("/") + "/"


def ensure_gitignored(pattern: str, gitignore: Path = Path(".gitignore")) -> str:
    """Make sure `pattern` is listed in `gitignore`.

    Returns "created", "added", or "present".
    """
    exists = gitignore.exists()
    lines = gitignore.read_text(encoding="utf-8").splitlines() if exists else []
    known = {line.strip() for line in lines}
    if known & {pattern, pattern.rstrip("/"), "/" + pattern}:
        return "present"

    if not exists:
        gitignore.write_text(pattern + "\n", encoding="utf-8")
        return "created"

    needs_newline = gitignore.stat().st_size > 0 and not gitignore.read_bytes().endswith(
        (b"\n", b"\r")
    )
    with gitignore.open("a", encoding="utf-8", newline="") as fh:
        fh.write(("\n" if needs_newline else "") + pattern + "\n")
    return "added"
