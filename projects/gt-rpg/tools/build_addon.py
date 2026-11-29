from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile
from io import BytesIO
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ZIP_DATE = (1980, 1, 1, 0, 0, 0)


def write_deterministic_zip(source_root: Path, output_path: Path) -> None:
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(source_root.rglob("*")):
            if path.is_symlink():
                raise ValueError(f"Symlinks are not allowed in packs: {path}")
            if not path.is_file():
                continue
            relative = path.relative_to(source_root).as_posix()
            info = zipfile.ZipInfo(relative, date_time=ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.flag_bits = 0
            archive.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def verify_package(path: Path, version: str) -> None:
    expected_names = [f"GT-RPG-BP-{version}.mcpack", f"GT-RPG-RP-{version}.mcpack"]
    with zipfile.ZipFile(path, "r") as addon:
        names = sorted(addon.namelist())
        if names != sorted(expected_names):
            raise ValueError(f"Unexpected .mcaddon members: {names}")
        for name in expected_names:
            with zipfile.ZipFile(BytesIO(addon.read(name)), "r") as pack:
                pack_names = pack.namelist()
                if "manifest.json" not in pack_names:
                    raise ValueError(f"{name} is missing its root manifest.json")
                if any(name.startswith("/") or ".." in Path(name).parts for name in pack_names):
                    raise ValueError(f"Unsafe archive path in {name}")
                if any(info.file_size == 0 for info in pack.infolist()):
                    raise ValueError(f"Empty file found in {name}")


def build(output_path: Path) -> str:
    result = subprocess.run([sys.executable, str(ROOT / "tools" / "validate.py")], cwd=ROOT, check=False)
    if result.returncode != 0:
        raise ValueError("Project validation failed; package was not built")

    for pack_root in (ROOT / "BP", ROOT / "RP"):
        if output_path == pack_root or pack_root in output_path.parents:
            raise ValueError("Output must not be written into a BP or RP source directory")

    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    version = package["version"]
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="gt-rpg-build-") as temporary_directory:
        temporary_root = Path(temporary_directory)
        bp_name = f"GT-RPG-BP-{version}.mcpack"
        rp_name = f"GT-RPG-RP-{version}.mcpack"
        bp_path = temporary_root / bp_name
        rp_path = temporary_root / rp_name
        write_deterministic_zip(ROOT / "BP", bp_path)
        write_deterministic_zip(ROOT / "RP", rp_path)

        with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as addon:
            for name, pack_path in sorted(((bp_name, bp_path), (rp_name, rp_path))):
                info = zipfile.ZipInfo(name, date_time=ZIP_DATE)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                info.flag_bits = 0
                addon.writestr(info, pack_path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)

    verify_package(output_path, version)
    return hashlib.sha256(output_path.read_bytes()).hexdigest()


def main() -> int:
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    default_name = f"GT-RPG_{package['version']}.mcaddon"
    parser = argparse.ArgumentParser(description="Build a reproducible GT RPG .mcaddon from BP/ and RP/.")
    parser.add_argument("--output", type=Path, default=ROOT / "build" / default_name)
    arguments = parser.parse_args()
    output_path = arguments.output if arguments.output.is_absolute() else ROOT / arguments.output
    output_path = output_path.resolve()

    try:
        digest = build(output_path)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    try:
        display_path = output_path.relative_to(ROOT)
    except ValueError:
        display_path = output_path
    print(f"PACKAGE: {display_path}")
    print(f"SHA256: {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
