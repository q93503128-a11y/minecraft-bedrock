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


def validate_scripts() -> int:
    scripts = sorted((ROOT / "BP" / "scripts").rglob("*.js"))
    require(scripts, "BP: no JavaScript modules were found")
    checked = 0
    for script in scripts:
        try:
            result = subprocess.run(["node", "--check", str(script)], cwd=ROOT, check=False, capture_output=True, text=True)
        except FileNotFoundError as exc:
            raise ValueError("Node.js is required for JavaScript syntax validation") from exc
        require(result.returncode == 0, f"JavaScript syntax error in {script.relative_to(ROOT)}:\n{result.stderr or result.stdout}")
        checked += 1

        for specifier in re.findall(r"\bfrom\s*[\"']([^\"']+)[\"']", script.read_text(encoding="utf-8")):
            if not specifier.startswith("."):
                continue
            imported = (script.parent / specifier).resolve()
            require(imported.is_file() and imported.is_relative_to(ROOT.resolve()),
                    f"Broken local JavaScript import in {script.relative_to(ROOT)}: {specifier}")
    return checked


def validate_local_content_references() -> tuple[int, int, int]:
    bp_root = ROOT / "BP"
    rp_root = ROOT / "RP"
    item_paths = sorted((bp_root / "items").rglob("*.json"))
    item_ids: dict[str, dict[str, Any]] = {}
    for path in item_paths:
        item = load_json(path).get("minecraft:item", {})
        identifier = item.get("description", {}).get("identifier")
        require(isinstance(identifier, str) and identifier.startswith("gt_rpg:"),
                f"Custom item must use gt_rpg namespace: {path.relative_to(ROOT)}")
        require(identifier not in item_ids, f"Duplicate item identifier: {identifier}")
        item_ids[identifier] = item

    texture_index = load_json(rp_root / "textures" / "item_texture.json").get("texture_data", {})
    for identifier, item in item_ids.items():
        icon = item.get("components", {}).get("minecraft:icon")
        if isinstance(icon, str):
            require(icon in texture_index, f"Missing item texture atlas entry: {identifier} -> {icon}")
            texture = texture_index[icon].get("textures")
            require(isinstance(texture, str), f"Invalid item texture entry: {icon}")
            pack_texture = rp_root / f"{texture}.png"
            source_texture = ROOT / "assets" / "source" / "textures" / "prototypes" / "items" / pack_texture.name
            require(pack_texture.is_file(), f"Missing item texture file: {texture}.png")
            require(source_texture.is_file() and source_texture.read_bytes() == pack_texture.read_bytes(),
                    f"Source/pack item texture mismatch: {identifier}")

    geometry_ids: set[str] = set()
    geometry_bindings: dict[str, set[str]] = {}
    for path in sorted((rp_root / "models" / "entity").rglob("*.json")):
        model = load_json(path)
        for geometry in model.get("minecraft:geometry", []):
            description = geometry.get("description", {})
            identifier = description.get("identifier")
            require(isinstance(identifier, str), f"Geometry identifier missing: {path.relative_to(ROOT)}")
            require(identifier not in geometry_ids, f"Duplicate geometry identifier: {identifier}")
            geometry_ids.add(identifier)
            geometry_bindings[identifier] = {
                bone.get("binding") for bone in geometry.get("bones", []) if isinstance(bone, dict)
            }
            texture_width = description.get("texture_width")
            texture_height = description.get("texture_height")
            if isinstance(texture_width, (int, float)) and isinstance(texture_height, (int, float)):
                for bone in geometry.get("bones", []):
                    if not isinstance(bone, dict):
                        continue
                    for cube in bone.get("cubes", []):
                        uv_faces = cube.get("uv") if isinstance(cube, dict) else None
                        if not isinstance(uv_faces, dict):
                            continue
                        for face, mapping in uv_faces.items():
                            uv = mapping.get("uv") if isinstance(mapping, dict) else None
                            uv_size = mapping.get("uv_size") if isinstance(mapping, dict) else None
                            require(isinstance(uv, list) and len(uv) == 2 and
                                    isinstance(uv_size, list) and len(uv_size) == 2,
                                    f"Invalid face UV mapping: {identifier} -> {face}")
                            require(0 <= uv[0] and 0 <= uv[1] and
                                    uv[0] + uv_size[0] <= texture_width and
                                    uv[1] + uv_size[1] <= texture_height,
                                    f"Face UV exceeds atlas bounds: {identifier} -> {face}")

    render_controller_ids: set[str] = set()
    for path in sorted((rp_root / "render_controllers").rglob("*.json")):
        render_controller_ids.update(load_json(path).get("render_controllers", {}).keys())

    attachable_ids: set[str] = set()
    for path in sorted((rp_root / "attachables").rglob("*.json")):
        description = load_json(path).get("minecraft:attachable", {}).get("description", {})
        identifier = description.get("identifier")
        require(identifier in item_ids, f"Attachable does not match a BP item: {identifier}")
        require(identifier not in attachable_ids, f"Duplicate attachable identifier: {identifier}")
        attachable_ids.add(identifier)
        for texture in description.get("textures", {}).values():
            pack_texture = rp_root / f"{texture}.png"
            require(pack_texture.is_file(), f"Missing attachable texture: {texture}.png")
            if texture.startswith("textures/models/weapons/"):
                source_texture = ROOT / "assets" / "source" / "textures" / "prototypes" / "model_atlases" / pack_texture.name
                require(source_texture.is_file() and source_texture.read_bytes() == pack_texture.read_bytes(),
                        f"Source/pack model texture mismatch: {identifier}")
        for geometry in description.get("geometry", {}).values():
            require(geometry in geometry_ids, f"Missing attachable geometry: {identifier} -> {geometry}")
            require("q.item_slot_to_bone_name(context.item_slot)" in geometry_bindings.get(geometry, set()),
                    f"Attachable geometry is not bound to the held item slot: {identifier} -> {geometry}")
        for controller in description.get("render_controllers", []):
            require(controller in render_controller_ids, f"Missing attachable render controller: {identifier} -> {controller}")

    expected_weapons = {
        "gt_rpg:training_sword",
        "gt_rpg:training_greatsword",
        "gt_rpg:training_bow",
        "gt_rpg:training_staff",
    }
    require(expected_weapons <= item_ids.keys(), "One or more of the four approved weapon prototypes are missing")
    require(expected_weapons <= attachable_ids, "One or more weapon prototypes have no attachable")
    require("gt_rpg:practice_skill_rune" in item_ids, "Vanilla-weapon input probe item is missing")

    entity_ids: set[str] = set()
    for path in sorted((bp_root / "entities").rglob("*.json")):
        entity = load_json(path).get("minecraft:entity", {})
        identifier = entity.get("description", {}).get("identifier")
        require(isinstance(identifier, str) and identifier.startswith("gt_rpg:"),
                f"Custom entity must use gt_rpg namespace: {path.relative_to(ROOT)}")
        entity_ids.add(identifier)
        projectile = entity.get("components", {}).get("minecraft:projectile")
        if projectile:
            require("isolated_physics" not in projectile, f"Experimental isolated projectile physics is not allowed: {identifier}")

    client_entity_ids: set[str] = set()
    for path in sorted((rp_root / "entity").rglob("*.json")):
        description = load_json(path).get("minecraft:client_entity", {}).get("description", {})
        identifier = description.get("identifier")
        require(identifier in entity_ids, f"RP client entity has no BP entity: {identifier}")
        client_entity_ids.add(identifier)
        for texture in description.get("textures", {}).values():
            pack_texture = rp_root / f"{texture}.png"
            require(pack_texture.is_file(), f"Missing client entity texture: {texture}.png")
            if texture.startswith("textures/entity/"):
                source_texture = ROOT / "assets" / "source" / "textures" / "prototypes" / "entities" / pack_texture.name
                require(source_texture.is_file() and source_texture.read_bytes() == pack_texture.read_bytes(),
                        f"Source/pack entity texture mismatch: {identifier}")
        for geometry in description.get("geometry", {}).values():
            require(geometry in geometry_ids, f"Missing client entity geometry: {identifier} -> {geometry}")
        for controller in description.get("render_controllers", []):
            require(controller in render_controller_ids, f"Missing client entity render controller: {identifier} -> {controller}")
    require(entity_ids <= client_entity_ids, f"Missing RP client entity definition: {sorted(entity_ids - client_entity_ids)}")

    for model_name in ("weapon_prototypes.geo.json", "arcane_bolt.geo.json"):
        source_model = ROOT / "assets" / "source" / "blockbench" / model_name
        pack_model = rp_root / "models" / "entity" / model_name
        require(source_model.is_file() and pack_model.is_file() and source_model.read_bytes() == pack_model.read_bytes(),
                f"Source/pack geometry mismatch: {model_name}")

    pngs = list((rp_root).rglob("*.png")) + list((ROOT / "assets" / "source" / "textures").rglob("*.png"))
    signature = b"\x89PNG\r\n\x1a\n"
    for path in pngs:
        require(path.read_bytes().startswith(signature), f"Invalid PNG signature: {path.relative_to(ROOT)}")
    return len(item_ids), len(attachable_ids), len(geometry_ids)


def validate() -> tuple[int, tuple[int, int, int]]:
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

    checked_scripts = validate_scripts()
    content_counts = validate_local_content_references()
    return checked_scripts, content_counts


def main() -> int:
    try:
        checked_scripts, (item_count, attachable_count, geometry_count) = validate()
    except (ValueError, KeyError, TypeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(
        "PASS: pack JSON, manifests, UUIDs, BP-to-RP dependency, stable API dependency, "
        f"{checked_scripts} JavaScript modules, {item_count} items, {attachable_count} attachables, "
        f"{geometry_count} geometries, local textures, and prototype references"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
