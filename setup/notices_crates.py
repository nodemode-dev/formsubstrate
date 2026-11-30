"""The Rust side of THIRD-PARTY-NOTICES.txt: the crates Cargo.lock compiles into the desktop shell (registry crates
reachable from the shell's own crate, every platform), and each crate's licence files. A crate is read from cargo
metadata when cargo answers, else from the cargo registry's unpacked sources, else from its downloaded .crate file in
the registry cache or in a folder given with --crates. A .crate file is read as a tar archive only; nothing is run."""

import glob
import json
import os
import subprocess
import tarfile
import tomllib

ROOT_CRATE = "formsubstrate"
LICENCE_PREFIXES = ("LICENSE", "LICENCE", "COPYING", "NOTICE", "COPYRIGHT", "UNLICENSE", "AUTHORS")
FILE_MAX = 1024 * 1024
Crate = tuple[str, str]


def locked_crates(tauri_dir: str) -> list[Crate]:
    with open(os.path.join(tauri_dir, "Cargo.lock"), "rb") as handle:
        packages = tomllib.load(handle)["package"]
    versions: dict[str, list[str]] = {}
    for package in packages:
        versions.setdefault(package["name"], []).append(package["version"])
    by_key = {(p["name"], p["version"]): p for p in packages}
    root = next(p for p in packages if p["name"] == ROOT_CRATE)
    seen: set[Crate] = set()
    queue = [(root["name"], root["version"])]
    while queue:
        key = queue.pop()
        for spec in by_key[key].get("dependencies", []):
            parts = spec.split(" ")
            dep = (parts[0], parts[1]) if len(parts) >= 2 else (parts[0], versions[parts[0]][0])
            if dep not in seen:
                seen.add(dep)
                queue.append(dep)
    return sorted(crate for crate in seen if "source" in by_key[crate])


def cargo_metadata(tauri_dir: str, offline: bool) -> dict[Crate, dict]:
    cargo = os.environ.get("CARGO", "cargo")
    command = [cargo, "metadata", "--format-version", "1", "--locked"] + (["--offline"] if offline else [])
    try:
        done = subprocess.run(command, cwd=tauri_dir, capture_output=True, text=True, check=True, timeout=900)
        return {(p["name"], p["version"]): p for p in json.loads(done.stdout)["packages"]}
    except (OSError, subprocess.SubprocessError, ValueError, KeyError):
        return {}


def _registry() -> str:
    return os.environ.get("CARGO_HOME") or os.path.join(os.path.expanduser("~"), ".cargo")


def _licence_name(name: str, named: str | None) -> bool:
    return name.upper().startswith(LICENCE_PREFIXES) or (bool(named) and name == named)


def _from_folder(folder: str, meta: dict) -> dict:
    named = meta.get("license_file")
    names = sorted(n for n in os.listdir(folder) if _licence_name(n, named) and os.path.isfile(os.path.join(folder, n)))
    files = []
    for name in names:
        with open(os.path.join(folder, name), "r", encoding="utf-8", errors="replace") as handle:
            files.append((name, handle.read(FILE_MAX)))
    return {**meta, "files": files, "read": True}


def _package(text: str) -> dict:
    package = tomllib.loads(text).get("package", {})
    return {"license": package.get("license"), "license_file": package.get("license-file"), "repository": package.get("repository")}


def _from_archive(path: str, crate: Crate) -> dict:
    top = f"{crate[0]}-{crate[1]}/"
    with tarfile.open(path, "r:gz") as archive:
        members = {m.name[len(top):]: m for m in archive.getmembers() if m.isfile() and m.name.startswith(top) and "/" not in m.name[len(top):]}
        read = lambda m: archive.extractfile(m).read(FILE_MAX).decode("utf-8", "replace")
        meta = _package(read(members["Cargo.toml"])) if "Cargo.toml" in members else {}
        files = [(name, read(members[name])) for name in sorted(members) if _licence_name(name, meta.get("license_file"))]
    return {**meta, "files": files, "read": True}


def _local(crate: Crate, crate_dirs: list[str]) -> dict:
    name = f"{crate[0]}-{crate[1]}"
    unpacked = glob.glob(os.path.join(_registry(), "registry", "src", "*", name, "Cargo.toml"))
    if unpacked:
        with open(unpacked[0], "r", encoding="utf-8") as handle:
            return _from_folder(os.path.dirname(unpacked[0]), _package(handle.read()))
    archives = glob.glob(os.path.join(_registry(), "registry", "cache", "*", f"{name}.crate"))
    archives += [p for folder in crate_dirs for p in glob.glob(os.path.join(folder, f"{name}.crate"))]
    return _from_archive(archives[0], crate) if archives else {"files": [], "read": False}


def describe(crate: Crate, metadata: dict[Crate, dict], crate_dirs: list[str]) -> dict:
    """The crate's SPDX licence, repository, licence files and state: files, no-files (read, none shipped) or missing."""
    meta = metadata.get(crate)
    if meta and meta.get("manifest_path") and os.path.isdir(os.path.dirname(meta["manifest_path"])):
        info = _from_folder(os.path.dirname(meta["manifest_path"]), {"license": meta.get("license"), "license_file": meta.get("license_file"), "repository": meta.get("repository")})
    else:
        info = _local(crate, crate_dirs)
        if meta:
            info = {**info, "license": info.get("license") or meta.get("license"), "repository": info.get("repository") or meta.get("repository")}
    return {
        "licence": info.get("license") or ("see the licence file" if info.get("license_file") else "unknown here"),
        "source": info.get("repository") or f"https://crates.io/crates/{crate[0]}/{crate[1]}",
        "files": info["files"],
        "state": "files" if info["files"] else ("no-files" if info["read"] else "missing"),
    }
