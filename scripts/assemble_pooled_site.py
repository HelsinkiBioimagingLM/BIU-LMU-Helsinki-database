"""Assemble a pooled site from the records of several member sites.

A pooled site publishes the instruments of several core units on one dashboard,
with a unit filter. It holds no instrument records of its own: the member sites
(`sites/<unit>/`) stay the authored source of truth, and this script copies their
records into the pooled site directory before the normal build runs on it::

    python -m scripts.assemble_pooled_site --root sites/biu_lmu_both
    python -m scripts.dashboard_builder --strict --root sites/biu_lmu_both

The pooled site directory contains one authored file, `pool.yaml`::

    members:                       # in the order the unit filter lists them
      - id: lmu
        label: "LMU (Viikki)"
        root: ../lmu               # relative to the pooled site directory
    facility: {...}                # identity of the pooled site itself
    branding: {...}

Everything else in the directory is generated and overwritten on each run:

- `instruments/` (and `instruments/retired/`), `qc/sessions/`,
  `maintenance/events/`: copied unchanged from each member;
- `assets/images/` and `assets/image_rights.json`: members' photos and rights rows;
- `inventory/objective_pool.yaml`: copied when no member has spare objectives;
- `facility.yaml`: `pool.yaml`'s facility and branding, plus
  - `site_units`: one entry per member, listing the instrument IDs of its records;
  - `non_public_instrument_ids`: the union of the members' lists;
  - `acknowledgements.additional`: each member's standard acknowledgement, bound
    to that member's instrument IDs, and the members' own additional entries, so a
    methods draft credits only the units whose instruments it uses.

Anything that cannot be merged faithfully stops the assembly with a message: two
members with the same instrument ID or photo name, differing image-rights
policies, or spare-objective pools (merging those would lose which unit owns an
objective).
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

import yaml

GENERATED_PATHS: tuple[str, ...] = (
    "facility.yaml",
    "instruments",
    "qc",
    "maintenance",
    "inventory",
    "assets",
)

# Copied file-by-file from each member, keeping the member's relative layout.
RECORD_TREES: tuple[str, ...] = ("instruments", "qc/sessions", "maintenance/events")


class _NoAliasDumper(yaml.SafeDumper):
    """Write repeated ID lists out in full; anchors make the generated file hard to read."""

    def ignore_aliases(self, data: Any) -> bool:
        return True


class PoolAssemblyError(RuntimeError):
    """The member sites cannot be pooled without losing or inventing data."""


def _load_yaml(path: Path) -> Any:
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as error:
        raise PoolAssemblyError(f"{path}: {error}") from error


def _load_members(pool_root: Path, config: dict[str, Any]) -> list[dict[str, Any]]:
    members = config.get("members")
    if not isinstance(members, list) or len(members) < 2:
        raise PoolAssemblyError("pool.yaml: members must list at least two member sites")
    loaded: list[dict[str, Any]] = []
    seen: set[str] = set()
    for entry in members:
        if not isinstance(entry, dict):
            raise PoolAssemblyError("pool.yaml: members[] entries must be mappings with id, label and root")
        member_id, label, root = entry.get("id"), entry.get("label"), entry.get("root")
        for key, value in (("id", member_id), ("label", label), ("root", root)):
            if not isinstance(value, str) or not value.strip():
                raise PoolAssemblyError(f"pool.yaml: members[].{key} must be non-empty text")
        if member_id in seen:
            raise PoolAssemblyError(f"pool.yaml: member id {member_id!r} is repeated")
        seen.add(member_id)
        member_root = (pool_root / root).resolve()
        if member_root == pool_root.resolve():
            raise PoolAssemblyError(f"pool.yaml: member {member_id!r} points at the pooled site itself")
        if not (member_root / "instruments").is_dir() or not (member_root / "facility.yaml").is_file():
            raise PoolAssemblyError(f"pool.yaml: member {member_id!r} root {root} is not a site directory")
        facility_cfg = _load_yaml(member_root / "facility.yaml") or {}
        loaded.append(
            {
                "id": member_id.strip(),
                "label": label.strip(),
                "root": member_root,
                "facility": facility_cfg.get("facility") or {},
            }
        )
    return loaded


def _instrument_id(path: Path) -> str:
    data = _load_yaml(path)
    instrument = data.get("instrument") if isinstance(data, dict) else None
    value = instrument.get("instrument_id") if isinstance(instrument, dict) else None
    if not isinstance(value, str) or not value.strip():
        # The normal validator would reject this record too; stop here with the path.
        raise PoolAssemblyError(f"{path}: no instrument.instrument_id")
    return value.strip()


def _copy_records(members: list[dict[str, Any]], pool_root: Path) -> dict[str, list[str]]:
    """Copy each member's record trees; return instrument IDs per member."""
    ids_by_member: dict[str, list[str]] = {}
    owner_of_id: dict[str, str] = {}
    owner_of_file: dict[str, str] = {}
    for member in members:
        ids: list[str] = []
        for tree in RECORD_TREES:
            source_tree = member["root"] / tree
            if not source_tree.is_dir():
                continue
            for source in sorted(source_tree.rglob("*")):
                if not source.is_file():
                    continue
                relative = source.relative_to(member["root"]).as_posix()
                if relative in owner_of_file:
                    raise PoolAssemblyError(
                        f"{relative} exists in both {owner_of_file[relative]!r} and {member['id']!r}"
                    )
                owner_of_file[relative] = member["id"]
                if tree == "instruments" and source.suffix.lower() in {".yaml", ".yml"}:
                    instrument_id = _instrument_id(source)
                    if instrument_id in owner_of_id:
                        raise PoolAssemblyError(
                            f"instrument ID {instrument_id!r} is used by both "
                            f"{owner_of_id[instrument_id]!r} and {member['id']!r}"
                        )
                    owner_of_id[instrument_id] = member["id"]
                    ids.append(instrument_id)
                target = pool_root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
        ids_by_member[member["id"]] = sorted(ids)
    return ids_by_member


def _copy_images(members: list[dict[str, Any]], pool_root: Path) -> None:
    target_dir = pool_root / "assets" / "images"
    target_dir.mkdir(parents=True, exist_ok=True)
    owner: dict[str, str] = {}
    policy: dict[str, Any] | None = None
    policy_owner = ""
    rows: list[dict[str, Any]] = []
    for member in members:
        images = member["root"] / "assets" / "images"
        if images.is_dir():
            for source in sorted(images.rglob("*")):
                if not source.is_file():
                    continue
                relative = source.relative_to(images).as_posix()
                if relative in owner:
                    raise PoolAssemblyError(
                        f"image {relative} exists in both {owner[relative]!r} and {member['id']!r}"
                    )
                owner[relative] = member["id"]
                target = target_dir / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
        rights_path = member["root"] / "assets" / "image_rights.json"
        if not rights_path.is_file():
            continue
        rights = json.loads(rights_path.read_text(encoding="utf-8"))
        if policy is None:
            policy, policy_owner = rights.get("policy"), member["id"]
        elif rights.get("policy") != policy:
            raise PoolAssemblyError(
                f"image_rights.json policies of {policy_owner!r} and {member['id']!r} differ; "
                "a pooled site can publish only one policy"
            )
        rows.extend(rights.get("images") or [])
    if policy is not None:
        payload = {"schema_version": 1, "policy": policy, "images": rows}
        (pool_root / "assets" / "image_rights.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )


def _copy_objective_pool(members: list[dict[str, Any]], pool_root: Path) -> None:
    stocked = []
    for member in members:
        path = member["root"] / "inventory" / "objective_pool.yaml"
        data = _load_yaml(path) if path.is_file() else None
        if not isinstance(data, dict):
            raise PoolAssemblyError(f"{path}: missing or not a mapping")
        if data.get("items"):
            stocked.append(member["id"])
    if stocked:
        raise PoolAssemblyError(
            "spare-objective pools are recorded for " + ", ".join(stocked) + "; pooling them is not "
            "supported yet because the pooled list would not say which unit owns each objective"
        )
    target = pool_root / "inventory" / "objective_pool.yaml"
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(members[0]["root"] / "inventory" / "objective_pool.yaml", target)


def _facility_config(
    config: dict[str, Any],
    members: list[dict[str, Any]],
    ids_by_member: dict[str, list[str]],
) -> dict[str, Any]:
    facility = dict(config.get("facility") or {})
    for key in ("site_units", "non_public_instrument_ids"):
        if key in facility:
            raise PoolAssemblyError(f"pool.yaml: facility.{key} is generated from the members; remove it")
    acknowledgements = dict(facility.get("acknowledgements") or {})
    additional = list(acknowledgements.get("additional") or [])
    withheld: list[str] = []
    for member in members:
        member_facility = member["facility"]
        member_ack = member_facility.get("acknowledgements") or {}
        standard = str(member_ack.get("standard") or "").strip()
        if standard and ids_by_member[member["id"]]:
            additional.append({"text": standard, "instrument_ids": ids_by_member[member["id"]]})
        additional.extend(member_ack.get("additional") or [])
        withheld.extend(member_facility.get("non_public_instrument_ids") or [])
    acknowledgements["standard"] = str(acknowledgements.get("standard") or "")
    acknowledgements["additional"] = additional
    facility["acknowledgements"] = acknowledgements
    facility["non_public_instrument_ids"] = withheld
    facility["site_units"] = [
        {"id": member["id"], "label": member["label"], "instrument_ids": ids_by_member[member["id"]]}
        for member in members
    ]
    result: dict[str, Any] = {"facility": facility}
    if config.get("branding") is not None:
        result["branding"] = config["branding"]
    return result


def assemble(pool_root: Path) -> dict[str, list[str]]:
    pool_root = pool_root.resolve()
    config = _load_yaml(pool_root / "pool.yaml")
    if not isinstance(config, dict):
        raise PoolAssemblyError(f"{pool_root / 'pool.yaml'}: missing or not a mapping")
    members = _load_members(pool_root, config)

    for name in GENERATED_PATHS:
        path = pool_root / name
        if path.is_dir():
            shutil.rmtree(path)
        elif path.exists():
            path.unlink()

    ids_by_member = _copy_records(members, pool_root)
    _copy_images(members, pool_root)
    _copy_objective_pool(members, pool_root)
    header = (
        "# GENERATED by `python -m scripts.assemble_pooled_site` from pool.yaml and the\n"
        "# member sites' facility.yaml. Do not edit; edit pool.yaml or the member sites.\n"
    )
    body = yaml.dump(
        _facility_config(config, members, ids_by_member),
        Dumper=_NoAliasDumper,
        sort_keys=False,
        allow_unicode=True,
        width=100,
    )
    (pool_root / "facility.yaml").write_text(header + body, encoding="utf-8")
    return ids_by_member


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, required=True, help="Pooled site directory holding pool.yaml.")
    args = parser.parse_args(argv)
    try:
        ids_by_member = assemble(args.root)
    except PoolAssemblyError as error:
        print(f"Pooled site assembly failed: {error}", file=sys.stderr)
        return 1
    summary = ", ".join(f"{member}: {len(ids)}" for member, ids in ids_by_member.items())
    print(f"Assembled {args.root} ({summary} instrument records).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
