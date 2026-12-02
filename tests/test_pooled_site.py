"""Pooled sites: several core units' records published together with a unit filter.

The member sites stay the authored source; `scripts.assemble_pooled_site` copies
their records into the pooled site and generates `facility.site_units`, which
`render_site` turns into a unit tag per instrument. These tests pin that the unit
comes only from that list and that anything that cannot be merged faithfully
stops the assembly instead of being guessed.
"""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from scripts.assemble_pooled_site import PoolAssemblyError, assemble
from scripts.dashboard.loaders import SiteUnitsConfigError, site_units

REPO_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_ROOT = Path(__file__).resolve().parent / "fixtures" / "example_facility"


def _units(*entries):
    return {"site_units": [dict(zip(("id", "label", "instrument_ids"), entry)) for entry in entries]}


def test_site_units_absent_means_single_unit_site():
    assert site_units({}, {"scope-a"}) == []


def test_site_units_assigns_every_instrument_once():
    units = site_units(_units(("a", "Unit A", ["scope-1"]), ("b", "Unit B", ["scope-2"])), {"scope-1", "scope-2"})
    assert [(unit["id"], unit["instrument_ids"]) for unit in units] == [("a", ["scope-1"]), ("b", ["scope-2"])]


@pytest.mark.parametrize(
    ("facility", "known", "message"),
    [
        (_units(("a", "A", ["scope-1"])), {"scope-1", "scope-2"}, "does not assign a unit to: scope-2"),
        (_units(("a", "A", ["scope-1", "scope-9"])), {"scope-1"}, "unknown instrument IDs: scope-9"),
        (_units(("a", "A", ["scope-1"]), ("b", "B", ["scope-1"])), {"scope-1"}, "listed under both"),
        (_units(("a", "A", ["scope-1"]), ("a", "B", [])), {"scope-1"}, "repeats unit id"),
        (_units(("a", "", ["scope-1"])), {"scope-1"}, "label must be non-empty"),
        ({"site_units": []}, {"scope-1"}, "non-empty list"),
    ],
)
def test_site_units_rejects_what_it_cannot_apply_faithfully(facility, known, message):
    with pytest.raises(SiteUnitsConfigError, match=message):
        site_units(facility, known)


def _write_pool(pool_root: Path, members: list[tuple[str, Path]]) -> None:
    pool_root.mkdir(parents=True, exist_ok=True)
    config = {
        "members": [{"id": member_id, "label": member_id.upper(), "root": str(root)} for member_id, root in members],
        "facility": {"short_name": "Pool", "acknowledgements": {"standard": ""}},
    }
    (pool_root / "pool.yaml").write_text(yaml.safe_dump(config), encoding="utf-8")


def test_assemble_pools_member_records_and_binds_acknowledgements(tmp_path):
    lmu, biu = REPO_ROOT / "sites" / "lmu", REPO_ROOT / "sites" / "biu"
    pool_root = tmp_path / "pool"
    _write_pool(pool_root, [("lmu", lmu), ("biu", biu)])

    ids_by_member = assemble(pool_root)

    facility = yaml.safe_load((pool_root / "facility.yaml").read_text(encoding="utf-8"))["facility"]
    assert [unit["id"] for unit in facility["site_units"]] == ["lmu", "biu"]
    assert facility["site_units"][0]["instrument_ids"] == ids_by_member["lmu"]
    assert len(list((pool_root / "instruments").glob("*.yaml"))) == len(list(lmu.glob("instruments/*.yaml"))) + len(
        list(biu.glob("instruments/*.yaml"))
    )
    lmu_standard = yaml.safe_load((lmu / "facility.yaml").read_text(encoding="utf-8"))["facility"]["acknowledgements"][
        "standard"
    ]
    assert {"text": lmu_standard, "instrument_ids": ids_by_member["lmu"]} in facility["acknowledgements"]["additional"]
    # Member files are copied, never edited.
    for path in (pool_root / "instruments").glob("*.yaml"):
        source = lmu / "instruments" / path.name
        if not source.exists():
            source = biu / "instruments" / path.name
        assert path.read_bytes() == source.read_bytes()


def test_assemble_refuses_a_shared_instrument_id(tmp_path):
    first, second = tmp_path / "one", tmp_path / "two"
    for member in (first, second):
        shutil.copytree(FIXTURE_ROOT, member)
    _write_pool(tmp_path / "pool", [("one", first), ("two", second)])
    with pytest.raises(PoolAssemblyError, match="exists in both|is used by both"):
        assemble(tmp_path / "pool")


def test_assemble_needs_a_pool_file_and_leaves_other_sites_alone(tmp_path):
    site = tmp_path / "site"
    shutil.copytree(FIXTURE_ROOT, site)
    before = sorted(path.relative_to(site) for path in site.rglob("*"))
    with pytest.raises(PoolAssemblyError):
        assemble(site)
    assert sorted(path.relative_to(site) for path in site.rglob("*")) == before


def test_pooled_site_builds_with_unit_filter(tmp_path):
    pool_root = tmp_path / "pool"
    _write_pool(pool_root, [("lmu", REPO_ROOT / "sites" / "lmu"), ("biu", REPO_ROOT / "sites" / "biu")])
    assemble(pool_root)
    result = subprocess.run(
        [sys.executable, "-m", "scripts.dashboard_builder", "--strict", "--root", str(pool_root)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout[-2000:] + result.stderr[-2000:]
    index = (pool_root / "dashboard_docs" / "index.md").read_text(encoding="utf-8")
    assert '<select id="aicUnit"' in index
    assert index.count('data-unit="lmu"') == len(list((REPO_ROOT / "sites" / "lmu").glob("instruments/*.yaml")))
    assert index.count('data-unit="biu"') == len(list((REPO_ROOT / "sites" / "biu").glob("instruments/*.yaml")))
