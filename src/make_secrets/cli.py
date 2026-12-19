"""Interactive CLI: pick secrets, get `secrets/<name>.txt` files."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import questionary

from .catalog import CATALOG, SecretSpec
from .generate import generate
from .gitignore import ensure_gitignored, gitignore_pattern

STYLE = questionary.Style(
    [
        ("qmark", "fg:#00afff bold"),
        ("question", "bold"),
        ("pointer", "fg:#00afff bold"),
        ("highlighted", "fg:#00afff bold"),
        ("selected", "fg:#5faf5f"),
        ("instruction", "fg:#808080"),
    ]
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="make-secrets",
        description="Pick the secrets a flow needs and get them as plain .txt files.",
    )
    parser.add_argument(
        "-d",
        "--dir",
        default="secrets",
        help="output directory (default: secrets)",
    )
    parser.add_argument(
        "-f",
        "--force",
        action="store_true",
        help="overwrite files that already exist",
    )
    parser.add_argument(
        "--no-gitignore",
        action="store_true",
        help="don't add the output directory to .gitignore",
    )
    return parser.parse_args(argv)


def _validate(selected: list[str]) -> bool | str:
    if not selected:
        return "Pick at least one secret (space toggles, enter confirms)."
    return True


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)

    if not sys.stdin.isatty():
        print("make-secrets needs an interactive terminal.", file=sys.stderr)
        raise SystemExit(1)

    specs_by_key = {spec.key: spec for spec in CATALOG}
    choices = [
        questionary.Choice(
            title=f"{spec.key}.txt  ({spec.kind})",
            value=spec.key,
            description=f"{spec.subject} - {spec.hint}",
        )
        for spec in CATALOG
    ]

    try:
        selected = questionary.checkbox(
            "Which secrets does your flow need?",
            choices=choices,
            validate=_validate,
            style=STYLE,
            instruction="(space to toggle, enter to confirm)",
        ).ask()
    except KeyboardInterrupt:
        selected = None

    if not selected:
        print("Cancelled.")
        raise SystemExit(130)

    out_dir = Path(args.dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    created: list[SecretSpec] = []
    skipped: list[SecretSpec] = []

    for key in selected:
        spec = specs_by_key[key]
        path = out_dir / f"{spec.key}.txt"
        if path.exists() and not args.force:
            skipped.append(spec)
            continue
        path.write_text(generate(spec.kind), encoding="utf-8")
        try:
            os.chmod(path, 0o600)
        except OSError:
            pass
        created.append(spec)

    print(f"\nSecrets in {out_dir}:")
    for spec in created:
        print(f"  + {spec.key}.txt  ({spec.kind})")
    for spec in skipped:
        print(f"  = {spec.key}.txt  (kept, already exists)")

    if not args.no_gitignore:
        pattern = gitignore_pattern(out_dir)
        if pattern is not None:
            status = ensure_gitignored(pattern)
            if status == "present":
                print(f"  = .gitignore  ({pattern} already ignored)")
            else:
                print(f"  + .gitignore  ({status} with {pattern})")

    if skipped:
        print(f"\n{len(skipped)} file(s) already existed. Re-run with --force to overwrite.")
    if created:
        print("Keep these files out of version control.")
