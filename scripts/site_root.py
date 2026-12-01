"""Site root: where one deployment's records live, separate from the shared code.

A repository can host several deployments (for example one per core unit), each
in its own directory laid out like a single-facility repository::

    sites/<unit>/facility.yaml
    sites/<unit>/instruments/            (and instruments/retired/)
    sites/<unit>/inventory/objective_pool.yaml
    sites/<unit>/qc/sessions/, sites/<unit>/maintenance/events/
    sites/<unit>/assets/images/          (instrument photos, image_rights.json)
    sites/<unit>/site_static/            (optional)

The build tools resolve a site's records relative to the current working
directory, so `--root <dir>` simply makes that directory the working directory.
Generated output (`dashboard_docs/`, `mkdocs.yml`, `docs/ledger_gaps.md`,
`audit_reports/`) is written there too.

Shared resources — the schema policies, controlled vocabularies, MkDocs theme
overrides, and the generic runtime assets — are not copied into each site. They
resolve from the site root when the site carries its own copy, and from the
repository otherwise. Without `--root`, the site root is the repository itself
and nothing changes.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

CODE_ROOT = Path(__file__).resolve().parents[1]

# Generic assets every site's pages need. Production instrument photos are
# deliberately not shared: an instrument ID in one site must never pick up
# another site's photo.
SHARED_ASSET_DIRS: tuple[str, ...] = ("javascripts", "stylesheets", "data")
SHARED_ASSET_IMAGES: tuple[str, ...] = ("logo.svg", "favicon.svg", "placeholder.svg")


def shared_path(relative: str | Path) -> Path:
    """Resolve a shared resource: the site's own copy if present, else the repository's."""
    local = Path(relative)
    if local.exists():
        return local
    return CODE_ROOT / relative


def is_repository_root(root: Path | None = None) -> bool:
    """True when the site root is the repository itself (single-site layout)."""
    return Path(root or Path.cwd()).resolve() == CODE_ROOT


def add_root_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help=(
            "Site directory holding facility.yaml, instruments/, inventory/, qc/ and "
            "maintenance/ (default: current directory). Generated output is written there."
        ),
    )


def enter_site_root(root: Path | None) -> Path:
    """Make `root` the working directory and return it resolved.

    Fails early with a readable message when the directory is not a site, rather
    than letting every loader report a missing file.
    """
    if root is None:
        return Path.cwd().resolve()
    resolved = Path(root).resolve()
    if not resolved.is_dir():
        raise SystemExit(f"--root {root}: not a directory.")
    if not (resolved / "instruments").is_dir():
        raise SystemExit(f"--root {root}: no instruments/ directory; not a site root.")
    os.chdir(resolved)
    return resolved
