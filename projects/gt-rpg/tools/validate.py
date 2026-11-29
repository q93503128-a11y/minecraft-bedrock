from __future__ import annotations

import json
import re
import subprocess
import sys
import uuid
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
SCRIPT_API_VERSION = "2.11.0"
MIN_ENGINE_VERSION = [1, 26, 63]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Invalid JSON in {path.relative_to(ROOT)}: {exc}") from exc


def validate_uuid(value: Any, label: str, seen: set[str]) -> None:
    require(isinstance(value, str), f"{label} UUID must be a string")
    try:
        canonical = str(uuid.UUID(value))
    except (ValueError, AttributeError) as exc:
        raise ValueError(f"{label} has an invalid UUID: {value!r}") from exc
    require(canonical == value.lower(), f"{label} UUID is not canonical: {value}")
    require(canonical not in seen, f"UUID is reused: {canonical}")
    seen.add(canonical)


def validate_pack(pack_code: str, package_version: str, seen_uuids: set[str]) -> dict[str, Any]:
    pack_root = ROOT / pack_code
    manifest_path = pack_root / "manifest.json"
    manifest = load_json(manifest_path)
    version_parts = [int(part) for part in package_version.split(".")]

    require(manifest.get("format_version") == 2, f"{pack_code}: expected manifest format_version 2")
    header = manifest.get("header")
    require(isinstance(header, dict), f"{pack_code}: manifest header is missing")
    require(header.get("name") == f"GT RPG v{package_version} [{pack_code}]", f"{pack_code}: display name/version mismatch")
    require(header.get("version") == version_parts, f"{pack_code}: header version does not match package.json")
    require(header.get("min_engine_version") == MIN_ENGINE_VERSION, f"{pack_code}: min_engine_version mismatch")
    validate_uuid(header.get("uuid"), f"{pack_code} header", seen_uuids)

    modules = manifest.get("modules")
    expected_types = ["data", "script"] if pack_code == "BP" else ["resources"]
    require(isinstance(modules, list), f"{pack_code}: modules must be an array")
    require([module.get("type") for module in modules if isinstance(module, dict)] == expected_types,
            f"{pack_code}: expected modules {expected_types}")
    for index, module in enumerate(modules):
        require(module.get("version") == version_parts, f"{pack_code}: module {index} version mismatch")
        validate_uuid(module.get("uuid"), f"{pack_code} module {index}", seen_uuids)

    if pack_code == "BP":
        script_module = modules[1]
        require(script_module.get("language") == "javascript", "BP: script language must be javascript")
        entry = script_module.get("entry")
        require(entry == "scripts/main.js", "BP: unexpected script entry point")
        require((pack_root / entry).is_file(), f"BP: script entry point does not exist: {entry}")

    for path in pack_root.rglob("*.json"):
        load_json(path)

    return manifest


def validate() -> None:
    package = load_json(ROOT / "package.json")
    package_version = package.get("version")
    require(isinstance(package_version, str) and re.fullmatch(r"\d+\.\d+\.\d+", package_version) is not None,
            "package.json must have a numeric semantic version")

    seen_uuids: set[str] = set()
    bp = validate_pack("BP", package_version, seen_uuids)
    rp = validate_pack("RP", package_version, seen_uuids)

    dependencies = bp.get("dependencies")
    require(isinstance(dependencies, list), "BP: dependencies must be an array")
    api_dependencies = [item for item in dependencies if item.get("module_name") == "@minecraft/server"]
    rp_dependencies = [item for item in dependencies if "uuid" in item]
    require(len(api_dependencies) == 1, "BP: expected exactly one @minecraft/server dependency")
    require(api_dependencies[0].get("version") == SCRIPT_API_VERSION, "BP: Script API version mismatch")
    require("-beta" not in SCRIPT_API_VERSION and "-preview" not in SCRIPT_API_VERSION,
            "BP: preview or beta Script API is not allowed")
    require(len(rp_dependencies) == 1, "BP: expected exactly one Resource Pack dependency")
    require(rp_dependencies[0].get("uuid") == rp["header"]["uuid"], "BP: Resource Pack UUID reference mismatch")
    require(rp_dependencies[0].get("version") == rp["header"]["version"], "BP: Resource Pack version reference mismatch")
    require(len(dependencies) == 2, "BP: unexpected manifest dependencies")

    script = ROOT / "BP" / "scripts" / "main.js"
    try:
        result = subprocess.run(["node", "--check", str(script)], cwd=ROOT, check=False, capture_output=True, text=True)
    except FileNotFoundError as exc:
        raise ValueError("Node.js is required for JavaScript syntax validation") from exc
    require(result.returncode == 0, f"JavaScript syntax error:\n{result.stderr or result.stdout}")


def main() -> int:
    try:
        validate()
    except (ValueError, KeyError, TypeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print("PASS: pack JSON, manifests, UUIDs, BP-to-RP dependency, stable API dependency, and JavaScript syntax")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
