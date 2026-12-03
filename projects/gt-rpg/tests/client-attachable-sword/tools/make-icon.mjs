import { mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { deflateSync } from "node:zlib";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const rp = path.join(root, "resource_packs", "gt_rpg_visual_test");
const textureDir = path.join(rp, "textures", "gt_rpg", "visual_test");
const palette = {
  L: [214, 231, 240, 255],
  M: [105, 143, 166, 255],
  D: [39, 63, 80, 255],
  G: [190, 132, 48, 255],
  Y: [244, 203, 105, 255],
  B: [112, 72, 48, 255],
  W: [191, 151, 103, 255],
  ".": [0, 0, 0, 0],
};

const grid = Array.from({ length: 16 }, () => Array(16).fill("."));
function put(x, y, color) {
  if (x >= 0 && x < 16 && y >= 0 && y < 16) grid[y][x] = color;
}

// A small, original diagonal sword glyph: steel blade, brass guard, wrapped grip and pommel.
put(15, 0, "L");
put(14, 0, "D");
for (let i = 0; i < 8; i++) {
  const x = 14 - i;
  const y = 1 + i;
  put(x, y, "L");
  put(x - 1, y, "M");
  put(x - 2, y, "D");
}
for (let x = 4; x <= 12; x++) {
  put(x, 8, x === 7 || x === 8 ? "Y" : "G");
  if (x >= 5 && x <= 11) put(x, 7, "G");
}
for (let i = 0; i < 6; i++) {
  const x = 7 - i;
  const y = 9 + i;
  put(x, y, "B");
  put(x - 1, y, i % 2 === 0 ? "W" : "D");
}
put(0, 14, "G");
put(1, 14, "Y");
put(2, 14, "G");
put(1, 15, "G");
put(2, 15, "D");

const pixels = grid.map((row) => row.join(""));

const crcTable = new Uint32Array(256);
for (let n = 0; n < 256; n++) {
  let c = n;
  for (let k = 0; k < 8; k++) c = (c & 1) ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
  crcTable[n] = c >>> 0;
}

function crc32(buffer) {
  let c = 0xffffffff;
  for (const byte of buffer) c = crcTable[(c ^ byte) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

function makeChunk(type, data) {
  const name = Buffer.from(type, "ascii");
  const body = Buffer.concat([name, data]);
  const size = Buffer.alloc(4);
  size.writeUInt32BE(data.length);
  const check = Buffer.alloc(4);
  check.writeUInt32BE(crc32(body));
  return Buffer.concat([size, body, check]);
}

function png(width, height, scale = 1) {
  const scaledWidth = width * scale;
  const scaledHeight = height * scale;
  const stride = scaledWidth * 4;
  const raw = Buffer.alloc((stride + 1) * scaledHeight);
  for (let y = 0; y < scaledHeight; y++) {
    const rowOffset = y * (stride + 1);
    raw[rowOffset] = 0; // PNG filter None; pixel-art output remains lossless.
    for (let x = 0; x < scaledWidth; x++) {
      const colorKey = pixels[Math.floor(y / scale)][Math.floor(x / scale)];
      const color = palette[colorKey];
      const offset = rowOffset + 1 + x * 4;
      raw.set(color, offset);
    }
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(scaledWidth, 0);
  ihdr.writeUInt32BE(scaledHeight, 4);
  ihdr[8] = 8; // 8-bit channels
  ihdr[9] = 6; // RGBA
  ihdr[10] = 0;
  ihdr[11] = 0;
  ihdr[12] = 0;
  return Buffer.concat([
    Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]),
    makeChunk("IHDR", ihdr),
    makeChunk("IDAT", deflateSync(raw, { level: 9 })),
    makeChunk("IEND", Buffer.alloc(0)),
  ]);
}

await mkdir(textureDir, { recursive: true });
async function writeIfChanged(file, contents) {
  const existing = await readFile(file).catch(() => null);
  if (existing && existing.equals(contents)) return false;
  await writeFile(file, contents);
  return true;
}

await writeIfChanged(path.join(textureDir, "prototype_sword.png"), await readFile(path.join(root, "assets", "prototype_sword_texture.png")));
await writeIfChanged(path.join(textureDir, "prototype_sword_icon.png"), png(16, 16));
await writeIfChanged(path.join(rp, "pack_icon.png"), png(16, 16, 4));
await writeIfChanged(path.join(root, "behavior_packs", "gt_rpg_visual_test", "pack_icon.png"), png(16, 16, 4));
console.log(JSON.stringify({
  modelTexture: "resource_packs/gt_rpg_visual_test/textures/gt_rpg/visual_test/prototype_sword.png",
  itemIcon: "resource_packs/gt_rpg_visual_test/textures/gt_rpg/visual_test/prototype_sword_icon.png",
  packIcons: ["behavior_packs/gt_rpg_visual_test/pack_icon.png", "resource_packs/gt_rpg_visual_test/pack_icon.png"],
  iconSize: "16x16 RGBA",
  packIconSize: "64x64 RGBA",
}, null, 2));
