"""Render approved native blocks only; symbol provenance is not circuit approval."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import tempfile
from pathlib import Path

import ezdxf
from ezdxf.addons import Importer

MAIN = {"user-eplan", "mengge"}
PRIMITIVES = {"LINE", "CIRCLE", "ARC", "LWPOLYLINE", "POLYLINE", "ELLIPSE",
              "SPLINE", "SOLID", "TEXT", "MTEXT", "POINT"}


def no_duplicate_keys(pairs):
    data = {}
    for key, value in pairs:
        if key in data:
            raise ValueError(f"Duplicate JSON key: {key}")
        data[key] = value
    return data


def read_object(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"),
                      object_pairs_hook=no_duplicate_keys)
    if not isinstance(data, dict) or type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        raise ValueError(f"{path.name}: expected schema_version 1")
    return data


def text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: nonempty text required")
    return value


def asset(root, entry, path_key, hash_key):
    rel = Path(text(entry.get(path_key), path_key))
    if rel.is_absolute() or ".." in rel.parts:
        raise ValueError(f"{path_key}: use a path below the manifest directory")
    path = (root / rel).resolve(strict=True)
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"{path_key}: not a file below the manifest directory")
    sha = text(entry.get(hash_key), hash_key)
    if not re.fullmatch(r"[a-fA-F0-9]{64}", sha):
        raise ValueError(f"{hash_key}: expected SHA-256")
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha.lower():
        raise ValueError(f"{path_key}: SHA-256 mismatch for {rel}")
    return path, sha.lower()


def number(value, field):
    if isinstance(value, bool) or not isinstance(value, (float, int)) or not math.isfinite(value):
        raise ValueError(f"{field}: finite number required")
    return float(value)


def forbidden(name):
    upper = name.upper()
    return (upper.startswith(("CCSYM", "*")) or
            upper in {"DYDQ0201", "DYDQ0801", "COIL01", "EARTH01", "FUSE01H",
                      "LHB1", "NEWCOMMONTERMIN", "RECTANG"})


def collect(manifest_path, plan_path):
    root = manifest_path.resolve().parent
    manifest = read_object(manifest_path)
    plan = read_object(plan_path)
    sources, symbols, placements = (manifest.get("sources"), manifest.get("symbols"),
                                    plan.get("placements"))
    if not isinstance(sources, dict) or not isinstance(symbols, dict):
        raise ValueError("sources and symbols must be JSON objects")
    if not isinstance(placements, list) or not placements:
        raise ValueError("placements must be a nonempty list")
    source_cache, selected, refs, names, missing = {}, {}, set(), {}, []
    rows = []
    for row in placements:
        if not isinstance(row, dict):
            raise ValueError("placement must be an object")
        ref = text(row.get("ref"), "ref")
        if ref in refs:
            raise ValueError(f"Duplicate placement ref: {ref}")
        refs.add(ref)
        entry_id = text(row.get("symbol"), "symbol")
        entry = symbols.get(entry_id)
        if not isinstance(entry, dict) or entry.get("status") != "approved":
            missing.append(f"{ref}: {entry_id}")
            continue
        if entry_id not in selected:
            source_id = text(entry.get("source"), "source")
            src = sources.get(source_id)
            if not isinstance(src, dict) or src.get("library") not in MAIN:
                raise ValueError(f"{entry_id}: source is not a specified main library")
            if source_id not in source_cache:
                dxf, sha = asset(root, src, "dxf", "dxf_sha256")
                original, original_sha = asset(root, src, "original", "original_sha256")
                if dxf == original or dxf.suffix.lower() != ".dxf":
                    raise ValueError("Keep the original archive and DXF export as separate files")
                doc = ezdxf.readfile(dxf)
                if hashlib.sha256(dxf.read_bytes()).hexdigest() != sha:
                    raise ValueError("DXF changed during reading")
                source_audit = doc.audit()
                if source_audit.has_errors or source_audit.has_fixes or int(doc.units) != 4:
                    raise ValueError(f"{source_id}: export a clean, audited millimetre DXF source copy")
                source_cache[source_id] = doc, sha, original_sha
            doc, sha, original_sha = source_cache[source_id]
            block_name = text(entry.get("block"), "block")
            if forbidden(block_name):
                raise ValueError(f"{entry_id}: legacy, anonymous, or unsupported block")
            if block_name not in doc.blocks:
                raise ValueError(f"{entry_id}: approved block missing from DXF")
            block = doc.blocks[block_name]
            if block.name != block_name:
                raise ValueError(f"{entry_id}: manifest must contain the exact block name")
            if block.block.dxf.get("flags", 0) & 127 or not len(block):
                raise ValueError(f"{entry_id}: empty, external, anonymous, or attribute-dependent block")
            kinds = [entity.dxftype() for entity in block]
            if any(kind not in PRIMITIVES for kind in kinds):
                raise ValueError(f"{entry_id}: nested or unsupported entity in block; no flattening")
            prior = names.setdefault(block_name.casefold(), entry_id)
            if prior != entry_id:
                raise ValueError(f"{block_name}: conflicting approved entries {prior} / {entry_id}")
            pins = entry.get("pins")
            if not isinstance(pins, dict):
                raise ValueError(f"{entry_id}: pins must be an explicit map (can be empty)")
            for name, coords in pins.items():
                text(name, "pin")
                if not isinstance(coords, list) or len(coords) != 2:
                    raise ValueError(f"{entry_id}: pin {name} requires two block coordinates")
                for value in coords:
                    number(value, f"pin {name}")
            record = {
                "symbol": entry_id, "source": source_id, "library": src["library"],
                "original": src["original"], "original_sha256": original_sha,
                "dxf": src["dxf"], "dxf_sha256": sha, "block": block_name,
                "native_id": text(entry.get("native_id"), "native_id"),
                "variant": text(entry.get("variant"), "variant"), "pins": pins,
                "approval_reference": text(entry.get("approval_reference"), "approval_reference"),
            }
            selected[entry_id] = (doc, record, kinds)
        rows.append((ref, entry_id, [number(row.get(k), k) for k in ("x", "y")],
                     number(row.get("rotation", 0), "rotation")))
    if missing:
        raise ValueError("Missing/unapproved symbols; no output: " + "; ".join(missing))
    return selected, rows


def render(manifest, plan, out):
    out = out.resolve()
    if out.suffix.lower() != ".dxf":
        raise ValueError("Output must be .dxf")
    report = out.with_suffix(".symbols.json")
    if out.exists() or report.exists():
        raise ValueError("Refusing to overwrite a drawing or provenance report")
    selected, rows = collect(manifest, plan)
    target = ezdxf.new("R2007", units=4)
    for doc, record, kinds in selected.values():
        name = record["block"]
        importer = Importer(doc, target)
        importer.import_blocks([name], rename=False)
        importer.finalize()
        if name not in target.blocks or [e.dxftype() for e in target.blocks[name]] != kinds:
            raise ValueError(f"Native import changed entity inventory: {name}")
        if target.blocks[name].block.dxf.base_point != doc.blocks[name].block.dxf.base_point:
            raise ValueError(f"Native import changed base point: {name}")
    target.appids.add("SYMBOL_SOURCE")
    placements = []
    for ref, entry_id, xy, rot in rows:
        record = selected[entry_id][1]
        ins = target.modelspace().add_blockref(record["block"], xy, dxfattribs={"rotation": rot})
        ins.set_xdata("SYMBOL_SOURCE", [(1000, ref), (1000, entry_id)])
        placements.append(dict(record, ref=ref, handle=ins.dxf.handle, xy=xy, rotation=rot))
    evidence = {"schema_version": 1, "review_only": True, "scope": "approved-symbol placement only",
                "electrical_verification": "not performed", "drawing": out.name,
                "placements": placements}
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".symbols-", dir=out.parent) as temp:
        dx, js = Path(temp) / "drawing.dxf", Path(temp) / "source.json"
        target.saveas(dx)
        reload = ezdxf.readfile(dx)
        if reload.dxfversion != "AC1021" or reload.audit().has_errors:
            raise ValueError("Final DXF readback failed")
        final = list(reload.modelspace())
        if len(final) != len(placements):
            raise ValueError("Final DXF placement count differs")
        for entity, item in zip(final, placements, strict=True):
            if (entity.dxftype() != "INSERT" or entity.dxf.name != item["block"] or
                    entity.dxf.handle != item["handle"] or
                    [tag.value for tag in entity.get_xdata("SYMBOL_SOURCE")] != [item["ref"], item["symbol"]]):
                raise ValueError("Final DXF placement provenance differs")
        evidence["drawing_sha256"] = hashlib.sha256(dx.read_bytes()).hexdigest()
        js.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        # Exclusive links avoid clobbering unrelated files if names race.
        os.link(dx, out)
        try:
            os.link(js, report)
        except OSError:
            out.unlink()
            raise
    return {"dxf": str(out), "symbol_report": str(report),
            "placements": len(placements), "review_only": True}


def configure(parser: argparse.ArgumentParser):
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--placements", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.set_defaults(func=run)


def run(args):
    try:
        result = render(args.manifest, args.placements, args.out)
    except (OSError, ValueError, ezdxf.DXFError) as exc:
        raise SystemExit(str(exc)) from exc
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    configure(p)
    run(p.parse_args())
