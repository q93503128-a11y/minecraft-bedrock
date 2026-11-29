from __future__ import annotations

import json
import math
import shutil
import struct
import zlib
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
SOURCE_TEXTURES = ROOT / "assets" / "source" / "textures" / "prototypes"
SOURCE_ITEM_TEXTURES = SOURCE_TEXTURES / "items"
SOURCE_MODEL_TEXTURES = SOURCE_TEXTURES / "model_atlases"
SOURCE_ENTITY_TEXTURES = SOURCE_TEXTURES / "entities"
SOURCE_MODELS = ROOT / "assets" / "source" / "blockbench"
RP_TEXTURES = ROOT / "RP" / "textures"
RP_MODELS = ROOT / "RP" / "models" / "entity"
RP_ENTITY_TEXTURES = RP_TEXTURES / "entity"


class Image:
    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.pixels = bytearray(width * height * 4)

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.width and 0 <= y < self.height:
            offset = (y * self.width + x) * 4
            self.pixels[offset : offset + 4] = bytes(color)

    def rect(self, x: int, y: int, width: int, height: int, color: tuple[int, int, int, int]) -> None:
        for py in range(y, y + height):
            for px in range(x, x + width):
                self.set(px, py, color)

    def line(self, start: tuple[int, int], end: tuple[int, int], color: tuple[int, int, int, int], thickness: int = 1) -> None:
        x0, y0 = start
        x1, y1 = end
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        error = dx + dy
        while True:
            radius = thickness // 2
            self.rect(x0 - radius, y0 - radius, thickness, thickness, color)
            if x0 == x1 and y0 == y1:
                break
            doubled = 2 * error
            if doubled >= dy:
                error += dy
                x0 += sx
            if doubled <= dx:
                error += dx
                y0 += sy

    def polygon(self, points: list[tuple[int, int]], color: tuple[int, int, int, int]) -> None:
        minimum_y = min(point[1] for point in points)
        maximum_y = max(point[1] for point in points)
        for y in range(minimum_y, maximum_y + 1):
            intersections: list[float] = []
            for index, (x1, y1) in enumerate(points):
                x2, y2 = points[(index + 1) % len(points)]
                if y1 == y2 or y < min(y1, y2) or y >= max(y1, y2):
                    continue
                intersections.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            intersections.sort()
            for index in range(0, len(intersections), 2):
                if index + 1 >= len(intersections):
                    break
                left = math.ceil(intersections[index])
                right = math.floor(intersections[index + 1])
                for x in range(left, right + 1):
                    self.set(x, y, color)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        rows = bytearray()
        stride = self.width * 4
        for y in range(self.height):
            rows.append(0)
            rows.extend(self.pixels[y * stride : (y + 1) * stride])

        def chunk(kind: bytes, data: bytes) -> bytes:
            body = kind + data
            return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

        png = bytearray(b"\x89PNG\r\n\x1a\n")
        png.extend(chunk(b"IHDR", struct.pack(">2I5B", self.width, self.height, 8, 6, 0, 0, 0)))
        png.extend(chunk(b"IDAT", zlib.compress(bytes(rows), level=9)))
        png.extend(chunk(b"IEND", b""))
        path.write_bytes(png)


def icon_sword(great: bool = False) -> Image:
    image = Image(32, 32)
    if great:
        blade = [(15, 2), (20, 7), (19, 21), (16, 25), (12, 21), (11, 7)]
        image.polygon(blade, (59, 78, 91, 255))
        image.polygon([(15, 4), (18, 8), (17, 20), (16, 22), (14, 20), (13, 8)], (214, 228, 231, 255))
        image.line((15, 8), (15, 20), (81, 207, 203, 255), 2)
        image.line((9, 22), (22, 22), (212, 169, 84, 255), 3)
        image.line((16, 23), (16, 28), (99, 65, 47, 255), 3)
        image.rect(13, 28, 7, 2, (212, 169, 84, 255))
    else:
        image.polygon([(15, 3), (19, 7), (18, 21), (16, 24), (13, 21), (12, 7)], (59, 78, 91, 255))
        image.polygon([(15, 5), (17, 8), (17, 20), (16, 22), (14, 20), (14, 8)], (214, 228, 231, 255))
        image.line((15, 8), (15, 20), (81, 207, 203, 255), 1)
        image.line((10, 21), (21, 21), (212, 169, 84, 255), 2)
        image.line((16, 22), (16, 28), (99, 65, 47, 255), 2)
        image.rect(14, 28, 5, 2, (212, 169, 84, 255))
    return image


def icon_bow() -> Image:
    image = Image(32, 32)
    image.line((22, 4), (26, 8), (184, 137, 70, 255), 3)
    image.line((26, 8), (25, 14), (111, 68, 39, 255), 3)
    image.line((25, 14), (22, 19), (184, 137, 70, 255), 3)
    image.line((22, 19), (17, 26), (111, 68, 39, 255), 3)
    image.line((17, 26), (12, 27), (184, 137, 70, 255), 3)
    image.line((22, 4), (12, 27), (230, 227, 206, 255), 1)
    image.line((7, 24), (22, 8), (213, 225, 229, 255), 2)
    image.polygon([(5, 23), (8, 21), (9, 24), (7, 27)], (94, 193, 190, 255))
    image.line((18, 12), (24, 6), (241, 201, 102, 255), 1)
    return image


def icon_staff() -> Image:
    image = Image(32, 32)
    image.line((7, 28), (23, 6), (79, 54, 46, 255), 4)
    image.line((9, 27), (24, 7), (156, 112, 73, 255), 2)
    image.line((10, 24), (13, 26), (211, 167, 77, 255), 2)
    image.line((18, 14), (21, 16), (211, 167, 77, 255), 2)
    image.polygon([(20, 6), (23, 1), (27, 5), (25, 11)], (91, 47, 145, 255))
    image.polygon([(22, 5), (24, 3), (25, 5), (24, 8)], (91, 221, 220, 255))
    image.rect(25, 4, 3, 2, (175, 112, 214, 255))
    return image


def icon_rune() -> Image:
    image = Image(32, 32)
    image.polygon([(16, 2), (25, 8), (23, 22), (16, 29), (8, 22), (6, 8)], (36, 52, 77, 255))
    image.polygon([(16, 4), (22, 9), (20, 20), (16, 25), (11, 20), (10, 9)], (83, 185, 194, 255))
    image.line((16, 7), (16, 22), (225, 250, 237, 255), 2)
    image.line((11, 14), (21, 14), (168, 121, 229, 255), 2)
    image.rect(14, 12, 5, 5, (220, 246, 231, 255))
    return image


PALETTE: dict[str, tuple[int, int, int, int]] = {
    "steel": (183, 202, 211, 255),
    "dark_steel": (70, 91, 107, 255),
    "teal": (78, 195, 193, 255),
    "gold": (207, 164, 80, 255),
    "dark_gold": (115, 80, 42, 255),
    "wood": (135, 88, 54, 255),
    "light_wood": (183, 130, 76, 255),
    "leather": (73, 48, 43, 255),
    "string": (231, 225, 200, 255),
    "amethyst": (121, 76, 176, 255),
    "light_amethyst": (181, 129, 225, 255),
    "crystal": (80, 206, 213, 255),
}


class Atlas:
    def __init__(self, size: int = 256) -> None:
        self.image = Image(size, size)
        self.cursor_x = 1
        self.cursor_y = 1
        self.row_height = 0
        self.size = size

    def allocate(self, width: int, height: int, material: str) -> dict[str, Any]:
        width = max(1, width)
        height = max(1, height)
        padded_width = width + 2
        padded_height = height + 2
        if self.cursor_x + padded_width >= self.size:
            self.cursor_x = 1
            self.cursor_y += self.row_height + 1
            self.row_height = 0
        if self.cursor_y + padded_height >= self.size:
            raise ValueError(f"Prototype model texture atlas exceeded {self.size}x{self.size} pixels")
        x = self.cursor_x + 1
        y = self.cursor_y + 1
        self.cursor_x += padded_width + 1
        self.row_height = max(self.row_height, padded_height)
        self._paint(x, y, width, height, material)
        return {"uv": [x, y], "uv_size": [width, height]}

    def _paint(self, x: int, y: int, width: int, height: int, material: str) -> None:
        base = PALETTE[material]
        for py in range(height):
            for px in range(width):
                shade = 1.0
                if px == 0 or py == 0:
                    shade = 0.72
                elif px == width - 1 or py == height - 1:
                    shade = 0.82
                elif material in {"steel", "light_wood", "light_amethyst", "crystal"} and width >= 3 and px == width // 2:
                    shade = 1.12
                elif material in {"wood", "leather"} and height >= 5 and py % 5 == 2:
                    shade = 1.12
                color = tuple(max(0, min(255, int(channel * shade))) for channel in base[:3]) + (base[3],)
                self.image.set(x + px, y + py, color)


def cube(
    atlas: Atlas,
    name: str,
    origin: list[int],
    size: list[int],
    material: str,
    rotation: list[int] | None = None,
    pivot: list[int] | None = None,
) -> dict[str, Any]:
    x_size, y_size, z_size = size
    face_sizes = {
        "north": (x_size, y_size),
        "south": (x_size, y_size),
        "east": (z_size, y_size),
        "west": (z_size, y_size),
        "up": (x_size, z_size),
        "down": (x_size, z_size),
    }
    uv = {face: atlas.allocate(width, height, material) for face, (width, height) in face_sizes.items()}
    entry: dict[str, Any] = {"origin": origin, "size": size, "uv": uv, "name": name}
    if rotation is not None:
        entry["rotation"] = rotation
        entry["pivot"] = pivot if pivot is not None else [origin[0] + x_size // 2, origin[1] + y_size // 2, origin[2] + z_size // 2]
    return entry


def weapon_models() -> tuple[list[dict[str, Any]], dict[str, Atlas]]:
    all_geometry: list[dict[str, Any]] = []
    atlases: dict[str, Atlas] = {}

    specs: dict[str, list[tuple[str, list[int], list[int], str, list[int] | None, list[int] | None]]] = {
        "training_sword": [
            ("grip", [-1, -8, -1], [2, 7, 2], "leather", None, None),
            ("grip_wrap", [-2, -6, -2], [4, 1, 4], "gold", None, None),
            ("pommel", [-2, -10, -2], [4, 2, 4], "gold", None, None),
            ("crossguard", [-5, -1, -1], [10, 2, 2], "dark_gold", None, None),
            ("crossguard_gem", [-1, -1, -2], [2, 2, 1], "teal", None, None),
            ("blade_base", [-2, 1, -1], [4, 5, 2], "steel", None, None),
            ("blade", [-2, 6, -1], [4, 15, 2], "steel", None, None),
            ("fuller", [-1, 8, -2], [2, 11, 1], "teal", None, None),
            ("blade_shoulder", [-1, 21, -1], [2, 4, 2], "dark_steel", None, None),
            ("point", [0, 25, -1], [1, 4, 2], "steel", None, None),
        ],
        "training_greatsword": [
            ("grip", [-1, -9, -1], [2, 8, 2], "leather", None, None),
            ("grip_wrap_a", [-2, -7, -2], [4, 1, 4], "gold", None, None),
            ("grip_wrap_b", [-2, -3, -2], [4, 1, 4], "gold", None, None),
            ("pommel", [-3, -11, -2], [6, 2, 4], "dark_gold", None, None),
            ("guard_left", [-7, -1, -1], [6, 2, 2], "gold", None, None),
            ("guard_right", [1, -1, -1], [6, 2, 2], "gold", None, None),
            ("guard_center", [-1, -1, -2], [2, 2, 3], "dark_gold", None, None),
            ("blade_base", [-3, 1, -1], [6, 5, 2], "dark_steel", None, None),
            ("blade", [-3, 6, -1], [6, 18, 2], "steel", None, None),
            ("blade_fuller", [-1, 7, -2], [2, 15, 1], "teal", None, None),
            ("blade_shoulder", [-2, 24, -1], [4, 4, 2], "dark_steel", None, None),
            ("point", [-1, 28, -1], [2, 4, 2], "steel", None, None),
        ],
        "training_staff": [
            ("shaft", [-1, -13, -1], [2, 27, 2], "wood", None, None),
            ("lower_ferrule", [-2, -12, -2], [4, 2, 4], "gold", None, None),
            ("grip_wrap_a", [-2, -7, -2], [4, 1, 4], "leather", None, None),
            ("grip_wrap_b", [-2, -3, -2], [4, 1, 4], "leather", None, None),
            ("mid_ferrule", [-2, 6, -2], [4, 2, 4], "gold", None, None),
            ("upper_ferrule", [-3, 13, -2], [6, 2, 4], "gold", None, None),
            ("crystal_mount", [-3, 15, -3], [6, 3, 6], "dark_gold", None, None),
            ("crystal_core", [-2, 18, -2], [4, 6, 4], "amethyst", None, None),
            ("crystal_face", [-1, 19, -3], [2, 4, 1], "crystal", None, None),
            ("crystal_crown", [-1, 24, -1], [2, 3, 2], "light_amethyst", None, None),
            ("side_shard_left", [-4, 20, -1], [2, 4, 2], "light_amethyst", [0, 0, -18], [-3, 21, 0]),
            ("side_shard_right", [2, 20, -1], [2, 4, 2], "crystal", [0, 0, 18], [3, 21, 0]),
        ],
        "training_bow": [
            ("handle", [-2, -1, -1], [4, 6, 2], "leather", None, None),
            ("upper_limb_inner", [-1, 5, -1], [2, 6, 2], "wood", [0, 0, -14], [0, 5, 0]),
            ("upper_limb_outer", [0, 10, -1], [2, 7, 2], "light_wood", [0, 0, -23], [1, 10, 0]),
            ("upper_tip", [3, 15, -1], [2, 3, 2], "gold", [0, 0, -24], [4, 16, 0]),
            ("lower_limb_inner", [-1, -7, -1], [2, 6, 2], "wood", [0, 0, 14], [0, -2, 0]),
            ("lower_limb_outer", [0, -13, -1], [2, 7, 2], "light_wood", [0, 0, 23], [1, -9, 0]),
            ("lower_tip", [3, -16, -1], [2, 3, 2], "gold", [0, 0, 24], [4, -15, 0]),
            ("upper_nock", [3, 18, -1], [3, 2, 2], "dark_gold", None, None),
            ("lower_nock", [3, -18, -1], [3, 2, 2], "dark_gold", None, None),
            ("rest_string", [4, -16, 1], [1, 34, 1], "string", None, None),
            ("draw_string", [4, -16, -2], [1, 34, 1], "string", None, None),
            ("nocked_arrow", [4, -5, -3], [1, 23, 1], "light_wood", None, None),
            ("arrow_tip", [4, 18, -3], [1, 3, 1], "steel", None, None),
            ("arrow_fletching", [4, -8, -3], [1, 3, 1], "teal", None, None),
        ],
    }

    for weapon_name, parts in specs.items():
        atlas = Atlas()
        atlases[weapon_name] = atlas
        built: dict[str, dict[str, Any]] = {}
        for name, origin, size, material, rotation, pivot in parts:
            built[name] = cube(atlas, name, origin, size, material, rotation, pivot)

        if weapon_name != "training_bow":
            all_geometry.append(geometry_entry(f"geometry.gt_rpg.{weapon_name}", list(built.values())))
            continue

        static_names = [name for name in built if name not in {"rest_string", "draw_string", "nocked_arrow", "arrow_tip", "arrow_fletching"}]
        for frame, charge in enumerate((0, 1, 2, 3)):
            cubes = [dict(built[name]) for name in static_names]
            if charge == 0:
                cubes.append(dict(built["rest_string"]))
            else:
                drawn_string = dict(built["draw_string"])
                drawn_string["origin"] = [4, -16, -2 - charge]
                cubes.append(drawn_string)
                arrow = dict(built["nocked_arrow"])
                arrow["origin"] = [4 + charge, -5, -3 - charge]
                cubes.append(arrow)
                arrow_tip = dict(built["arrow_tip"])
                arrow_tip["origin"] = [4 + charge, 18, -3 - charge]
                cubes.append(arrow_tip)
                fletching = dict(built["arrow_fletching"])
                fletching["origin"] = [4 + charge, -8, -3 - charge]
                cubes.append(fletching)
            all_geometry.append(geometry_entry(f"geometry.gt_rpg.bow_frame_{frame}", cubes))
    return all_geometry, atlases


def geometry_entry(identifier: str, cubes: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "description": {
            "identifier": identifier,
            "texture_width": 256,
            "texture_height": 256,
            "visible_bounds_width": 3,
            "visible_bounds_height": 4,
            "visible_bounds_offset": [0, 1, 0],
        },
        "bones": [
            {
                "name": "bb_main",
                "pivot": [0, 0, 0],
                "binding": "q.item_slot_to_bone_name(context.item_slot)",
                "cubes": cubes,
            }
        ],
    }


def icon_bolt(image: Image) -> None:
    image.polygon([(16, 3), (22, 12), (19, 14), (23, 14), (11, 29), (13, 18), (9, 18)], (74, 196, 208, 255))
    image.polygon([(16, 6), (19, 12), (15, 18), (16, 15), (12, 17)], (201, 246, 229, 255))


def bolt_entity_texture() -> Image:
    image = Image(32, 32)
    image.rect(0, 0, 32, 32, (74, 196, 208, 255))
    image.rect(0, 0, 4, 32, (45, 126, 151, 255))
    image.rect(4, 0, 4, 32, (96, 221, 219, 255))
    image.rect(8, 0, 4, 32, (137, 236, 226, 255))
    image.rect(12, 0, 4, 32, (201, 246, 229, 255))
    image.rect(16, 0, 4, 32, (137, 236, 226, 255))
    image.rect(20, 0, 4, 32, (96, 221, 219, 255))
    image.rect(24, 0, 4, 32, (45, 126, 151, 255))
    return image


def write_icons() -> None:
    SOURCE_ITEM_TEXTURES.mkdir(parents=True, exist_ok=True)
    SOURCE_ENTITY_TEXTURES.mkdir(parents=True, exist_ok=True)
    (RP_TEXTURES / "items").mkdir(parents=True, exist_ok=True)
    icons = {
        "training_sword": icon_sword(),
        "training_greatsword": icon_sword(great=True),
        "training_bow": icon_bow(),
        "training_staff": icon_staff(),
        "practice_skill_rune": icon_rune(),
        "arcane_bolt": Image(32, 32),
    }
    icon_bolt(icons["arcane_bolt"])
    for name, image in icons.items():
        image.save(SOURCE_ITEM_TEXTURES / f"{name}.png")
        shutil.copy2(SOURCE_ITEM_TEXTURES / f"{name}.png", RP_TEXTURES / "items" / f"{name}.png")
    bolt_texture = bolt_entity_texture()
    bolt_texture.save(SOURCE_ENTITY_TEXTURES / "arcane_bolt.png")
    bolt_texture.save(RP_ENTITY_TEXTURES / "arcane_bolt.png")


def write_model_textures(atlases: dict[str, Atlas]) -> None:
    SOURCE_MODEL_TEXTURES.mkdir(parents=True, exist_ok=True)
    (RP_TEXTURES / "models" / "weapons").mkdir(parents=True, exist_ok=True)
    for name, atlas in atlases.items():
        filename = f"{name}.png"
        atlas.image.save(SOURCE_MODEL_TEXTURES / filename)
        shutil.copy2(SOURCE_MODEL_TEXTURES / filename, RP_TEXTURES / "models" / "weapons" / filename)


def write_item_texture_index() -> None:
    entries = {
        f"gt_rpg:{name}": {"textures": f"textures/items/{name}"}
        for name in ("training_sword", "training_greatsword", "training_bow", "training_staff", "practice_skill_rune", "arcane_bolt")
    }
    payload = {"resource_pack_name": "GT RPG", "texture_name": "atlas.items", "texture_data": entries}
    (RP_TEXTURES / "item_texture.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_geometry(geometries: list[dict[str, Any]]) -> None:
    payload = {"format_version": "1.16.0", "minecraft:geometry": geometries}
    source_path = SOURCE_MODELS / "weapon_prototypes.geo.json"
    source_path.parent.mkdir(parents=True, exist_ok=True)
    source_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    RP_MODELS.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source_path, RP_MODELS / source_path.name)

    projectile = {
        "format_version": "1.12.0",
        "minecraft:geometry": [
            {
                "description": {
                    "identifier": "geometry.gt_rpg.arcane_bolt",
                    "texture_width": 32,
                    "texture_height": 32,
                    "visible_bounds_width": 1,
                    "visible_bounds_height": 1,
                    "visible_bounds_offset": [0, 0, 0],
                },
                "bones": [
                    {
                        "name": "body",
                        "pivot": [0, 0, 0],
                        "cubes": [
                            {"origin": [-2, -2, -6], "size": [4, 4, 12], "uv": [0, 0]},
                            {"origin": [-3, -3, 4], "size": [6, 6, 3], "uv": [8, 0]},
                            {"origin": [-1, -1, -8], "size": [2, 2, 2], "uv": [16, 0]},
                        ],
                    }
                ],
            }
        ],
    }
    projectile_source = SOURCE_MODELS / "arcane_bolt.geo.json"
    projectile_source.write_text(json.dumps(projectile, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    shutil.copy2(projectile_source, RP_MODELS / projectile_source.name)


def main() -> int:
    SOURCE_TEXTURES.mkdir(parents=True, exist_ok=True)
    RP_TEXTURES.mkdir(parents=True, exist_ok=True)
    RP_ENTITY_TEXTURES.mkdir(parents=True, exist_ok=True)
    geometries, atlases = weapon_models()
    write_icons()
    write_model_textures(atlases)
    write_item_texture_index()
    write_geometry(geometries)
    print("PASS: generated original pixel textures and Bedrock weapon geometry")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
