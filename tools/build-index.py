#!/usr/bin/env python3
import hashlib
import json
import pathlib
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PKGS = ROOT / "packages"
INDEX = ROOT / "index.toml"


def toml_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def toml_array(items):
    return "[" + ", ".join(toml_str(x) for x in items) + "]"


def req_str(data, key, manifest):
    v = data.get(key)
    if not isinstance(v, str) or not v.strip():
        sys.exit(f"error: {manifest}: missing/invalid {key}")
    return v


def req_list(data, key, manifest, allow_empty=True):
    v = data.get(key, [])
    if not isinstance(v, list) or not all(isinstance(x, str) and x for x in v):
        sys.exit(f"error: {manifest}: invalid {key}")
    if not allow_empty and len(v) == 0:
        sys.exit(f"error: {manifest}: {key} is empty")
    return v


def load_packages():
    out = []
    for manifest in sorted(PKGS.glob("*/package.toml")):
        data = tomllib.loads(manifest.read_text(encoding="utf-8"))
        name = req_str(data, "name", manifest)
        version = req_str(data, "version", manifest)
        folder = manifest.parent
        if folder.name != name:
            print(f"warning: {manifest}: folder {folder.name} != name {name}", file=sys.stderr)
        archives = sorted(folder.glob("*.dpm"))
        if not archives:
            sys.exit(f"error: {folder} has package.toml but no .dpm archive")
        expected = f"{name}-{version}.dpm"
        archive = folder / expected
        if not archive.exists():
            archive = archives[0]
            print(f"warning: {folder}: expected {expected}, using {archive.name}",
                  file=sys.stderr)
        blob = archive.read_bytes()
        out.append({
            "name": name,
            "version": version,
            "description": req_str(data, "description", manifest),
            "license": req_str(data, "license", manifest),
            "maintainer": req_str(data, "maintainer", manifest),
            "homepage": req_str(data, "homepage", manifest),
            "depends": req_list(data, "depends", manifest, allow_empty=True),
            "provides": req_list(data, "provides", manifest, allow_empty=True),
            "arch": req_list(data, "arch", manifest, allow_empty=False),
            "path": archive.relative_to(ROOT).as_posix(),
            "size": len(blob),
            "sha256": hashlib.sha256(blob).hexdigest(),
        })
    out.sort(key=lambda p: (p["name"], p["version"]))
    return out


def main():
    pkgs = load_packages()
    lines = [
        "version = 1",
        'name = "darwinite"',
        'description = "Darwinite package repository"',
        "",
    ]
    for p in pkgs:
        lines += [
            "[[package]]",
            f'name = {toml_str(p["name"])}',
            f'version = {toml_str(p["version"])}',
            f'description = {toml_str(p["description"])}',
            f'license = {toml_str(p["license"])}',
            f'maintainer = {toml_str(p["maintainer"])}',
            f'homepage = {toml_str(p["homepage"])}',
            f'path = {toml_str(p["path"])}',
            f'sha256 = {toml_str(p["sha256"])}',
            f'size = {p["size"]}',
            f'depends = {toml_array(p["depends"])}',
            f'provides = {toml_array(p["provides"])}',
            f'arch = {toml_array(p["arch"])}',
            "",
        ]
    INDEX.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {INDEX} with {len(pkgs)} package(s)")


if __name__ == "__main__":
    main()
