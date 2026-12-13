# darwinite-repo

This repo is the DPM package index for Darwinite (PureDarwin/XNU, **not** Linux/macOS userspace assumptions).

## Layout

- `index.toml` — single package index consumed by `DPM update`.
- `packages/<name>/package.toml` — package manifest.
- `packages/<name>/<name>-<version>.dpm` — the archive.
- `tools/build-index.py` — regenerates `index.toml` from `packages/*/package.toml` + the `.dpm` file.

## Making a package (on Linux, target is XNU)

Packages install onto a Darwin/XNU system. Binaries must be **Mach-O** (Darwin ABI), not ELF.

### 1) Build or obtain a Mach-O binary

- Prefer an upstream Darwin release asset (universal/fat is best: `x86_64` + `arm64`).
- To combine single-arch Darwin binaries into a universal one on Linux:
  - `llvm-lipo -create -output <out> <arm64-bin> <x86_64-bin>` (e.g. `/usr/lib/llvm-21/bin/llvm-lipo`)
- Verify: `file <bin>` should report `Mach-O ... executable` / `Mach-O universal binary`.
- Cross-compiling from source: use an osxcross/zig/clang Darwin SDK toolchain that targets `x86_64-apple-darwin` / `arm64-apple-darwin` and links against Darwin/XNU-compatible libs. Do **not** ship Linux ELF or glibc-linked binaries.

### 2) Lay out the payload

Create `packages/<name>/` with files placed as they should land under `[install].prefix` (default `/usr`):

```
packages/<name>/
  package.toml
  bin/<program>
  share/...
```

`prefix = "/usr"` means `bin/foo` installs to `/usr/bin/foo`.

### 3) Write `package.toml`

```toml
name = "foo"
version = "1.2.3"
description = "..."
license = "..."
maintainer = "ireallylovexnu"
homepage = "https://..."
arch = ["x86_64", "arm64"]
depends = []
provides = ["foo"]

[install]
prefix = "/usr"
```

- `name`, `version`, `path`/sha/size are required in the index; `build-index.py` fills path/sha256/size from the `.dpm`.
- `depends` lists package names. `provides` lists provided names.
- Use real versions; bump version when payload changes.

### 4) Pack with `dpac`

Build `dpac` from `https://github.com/ireallylovexnu/darwinite` (`cmake -S dpac -B dpac/build && cmake --build dpac/build`).

```sh
DPAC_LEVEL=12 /path/to/dpac pack packages/<name> packages/<name>/<name>-<version>.dpm
```

- `DPAC_LEVEL` 1-22 (default 22, max). Use a lower level (e.g. 12) for very large binaries so packing finishes quickly; default 22 for small packages.
- Pack the package directory (it contains `package.toml` + payload). `dpac` uses a deterministic built-in ustar writer (sorted, mtime=0, uid/gid 0) — no system `tar` needed.

### 5) Regenerate the index

```sh
python3 tools/build-index.py
```

Commit `index.toml`, the package dir, and the `.dpm`.

## Rules

- No comments in code (C/C++/OCaml/shell/python). READMEs/docs/this file are fine.
- No secrets in packages or manifests.
- Keep archives reproducible: same payload => identical `.dpm`.
- Target is XNU/Darwinite; verify binaries are Mach-O before packaging.
