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


def load_packages():
    out = []
    for manifest in sorted(PKGS.glob("*/package.toml")):
        data = tomllib.loads(manifest.read_text(encoding="utf-8"))
        name = data["name"]
        version = data["version"]
        folder = manifest.parent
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
            "description": data.get("description", ""),
            "license": data.get("license", ""),
            "maintainer": data.get("maintainer", ""),
            "homepage": data.get("homepage", ""),
            "depends": data.get("depends", []),
            "provides": data.get("provides", []),
            "arch": data.get("arch", []),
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
