import { readFile, readdir } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { inflateSync } from "node:zlib";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const bpRoot = path.join(root, "behavior_packs", "gt_rpg_visual_test");
const rpRoot = path.join(root, "resource_packs", "gt_rpg_visual_test");
const errors = [];
const passed = [];
const itemId = "gt_rpg_visual_test:prototype_sword";
const animationFile = path.join(rpRoot, "animations", "prototype_sword.animation.json");
const modelFile = path.join(root, "assets", "prototype_sword_display_sensei.bbmodel");
const originalModelFile = path.join(root, "assets", "tool_test_sword-original.bbmodel");

function check(condition, message) {
  if (condition) passed.push(message);
  else errors.push(message);
}

async function json(file) {
  try {
    return JSON.parse(await readFile(file, "utf8"));
  } catch (error) {
    errors.push(`JSON parse failed: ${path.relative(root, file)} (${error.message})`);
    return null;
  }
}

async function walk(directory) {
  const result = [];
  for (const entry of await readdir(directory, { withFileTypes: true })) {
    const full = path.join(directory, entry.name);
    if (entry.isDirectory()) result.push(...await walk(full));
    else if (entry.isFile()) result.push(full);
  }
  return result;
}

async function resolveCaseSensitive(base, relative) {
  let current = base;
  for (const segment of relative.replaceAll("\\", "/").split("/").filter(Boolean)) {
    const entries = await readdir(current).catch(() => []);
    if (!entries.includes(segment)) return null;
    current = path.join(current, segment);
  }
  return current;
}

function readPng(buffer) {
  const signature = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
  if (buffer.length < 33 || !buffer.subarray(0, 8).equals(signature)) throw new Error("invalid PNG signature");
  let offset = 8;
  let header;
  let palette;
  let transparency;
  const compressed = [];
  while (offset + 12 <= buffer.length) {
    const length = buffer.readUInt32BE(offset);
    const type = buffer.toString("ascii", offset + 4, offset + 8);
    const start = offset + 8;
    const data = buffer.subarray(start, start + length);
    if (type === "IHDR") header = data;
    if (type === "PLTE") palette = data;
    if (type === "tRNS") transparency = data;
    if (type === "IDAT") compressed.push(data);
    offset = start + length + 4;
    if (type === "IEND") break;
  }
  if (!header || compressed.length === 0) throw new Error("missing PNG header or image data");
  const width = header.readUInt32BE(0);
  const height = header.readUInt32BE(4);
  const bitDepth = header[8];
  const colorType = header[9];
  if (bitDepth !== 8) throw new Error(`unsupported PNG bit depth ${bitDepth}`);
  const channels = ({ 2: 3, 3: 1, 6: 4 })[colorType];
  if (!channels) throw new Error(`unsupported PNG color type ${colorType}`);
  const rowBytes = width * channels;
  const raw = inflateSync(Buffer.concat(compressed));
  if (raw.length !== (rowBytes + 1) * height) throw new Error("PNG pixel stream length mismatch");
  const decoded = Buffer.alloc(rowBytes * height);
  const paeth = (a, b, c) => {
    const p = a + b - c;
    const pa = Math.abs(p - a);
    const pb = Math.abs(p - b);
    const pc = Math.abs(p - c);
    return pa <= pb && pa <= pc ? a : pb <= pc ? b : c;
  };
  for (let y = 0; y < height; y++) {
    const sourceRow = y * (rowBytes + 1);
    const filter = raw[sourceRow];
    const row = y * rowBytes;
    const previous = row - rowBytes;
    for (let i = 0; i < rowBytes; i++) {
      const value = raw[sourceRow + 1 + i];
      const left = i >= channels ? decoded[row + i - channels] : 0;
      const up = y > 0 ? decoded[previous + i] : 0;
      const upperLeft = y > 0 && i >= channels ? decoded[previous + i - channels] : 0;
      let predictor = 0;
      if (filter === 1) predictor = left;
      else if (filter === 2) predictor = up;
      else if (filter === 3) predictor = Math.floor((left + up) / 2);
      else if (filter === 4) predictor = paeth(left, up, upperLeft);
      else if (filter !== 0) throw new Error(`unsupported PNG filter ${filter}`);
      decoded[row + i] = (value + predictor) & 0xff;
    }
  }
  let visiblePixels = 0;
  let transparentPixels = 0;
  let minX = width;
  let minY = height;
  let maxX = -1;
  let maxY = -1;
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const pixel = y * rowBytes + x * channels;
      let alpha = 255;
      if (colorType === 6) alpha = decoded[pixel + 3];
      else if (colorType === 3 && transparency && decoded[pixel] < transparency.length) alpha = transparency[decoded[pixel]];
      if (alpha > 0) {
        visiblePixels++;
        minX = Math.min(minX, x);
        minY = Math.min(minY, y);
        maxX = Math.max(maxX, x);
        maxY = Math.max(maxY, y);
      } else transparentPixels++;
    }
  }
  return {
    width, height, bitDepth, colorType,
    hasAlpha: colorType === 6 || colorType === 3,
    visiblePixels, transparentPixels,
    bounds: visiblePixels ? { minX, minY, maxX, maxY, width: maxX - minX + 1, height: maxY - minY + 1 } : null,
    paletteBytes: palette?.length ?? 0,
  };
}

function checkUvRectangle(x, y, width, height, label, textureWidth, textureHeight) {
  const left = Math.min(x, x + width);
  const right = Math.max(x, x + width);
  const top = Math.min(y, y + height);
  const bottom = Math.max(y, y + height);
  check(
    [left, right, top, bottom].every(Number.isFinite) && left >= -1e-5 && top >= -1e-5 && right <= textureWidth + 1e-5 && bottom <= textureHeight + 1e-5,
    `UV rectangle inside ${textureWidth}x${textureHeight}: ${label} [${left},${top}]..[${right},${bottom}]`,
  );
}

const allFiles = await walk(root);
const jsonFiles = allFiles.filter((file) => file.toLowerCase().endsWith(".json"));
for (const file of jsonFiles) await json(file);
check(jsonFiles.length >= 8, `parsed ${jsonFiles.length} JSON files`);

const bpManifest = await json(path.join(bpRoot, "manifest.json"));
const rpManifest = await json(path.join(rpRoot, "manifest.json"));
const item = await json(path.join(bpRoot, "items", "prototype_sword.json"));
const attachable = await json(path.join(rpRoot, "attachables", "prototype_sword.json"));
const geometryDoc = await json(path.join(rpRoot, "models", "entity", "prototype_sword.geo.json"));
const animationDoc = await json(animationFile);
const renderControllerDoc = await json(path.join(rpRoot, "render_controllers", "prototype_sword.render_controllers.json"));
const itemTexture = await json(path.join(rpRoot, "textures", "item_texture.json"));

check(bpManifest?.format_version === 2 && rpManifest?.format_version === 2, "BP/RP use manifest format 2");
check(rpManifest?.header?.pack_scope === "world", "RP is scoped to worlds, not global packs");
check(bpManifest?.header?.name === "GT RPG Sword Client Test v0.1.1 [BP]", "BP display name includes v0.1.1");
check(rpManifest?.header?.name === "GT RPG Sword Client Test v0.1.1 [RP]", "RP display name includes v0.1.1");
check(JSON.stringify(bpManifest?.header?.version) === "[0,1,1]" && JSON.stringify(rpManifest?.header?.version) === "[0,1,1]", "BP/RP header versions match 0.1.1");
check(JSON.stringify(bpManifest?.modules?.[0]?.version) === "[0,1,1]" && JSON.stringify(rpManifest?.modules?.[0]?.version) === "[0,1,1]", "BP/RP module versions match 0.1.1");
check(JSON.stringify(bpManifest?.header?.min_engine_version) === "[1,26,60]" && JSON.stringify(rpManifest?.header?.min_engine_version) === "[1,26,60]", "minimum engine version is 1.26.60; test target is BDS 1.26.66.1");

const packUuids = [bpManifest?.header?.uuid, bpManifest?.modules?.[0]?.uuid, rpManifest?.header?.uuid, rpManifest?.modules?.[0]?.uuid].filter(Boolean).map((x) => x.toLowerCase());
check(packUuids.length === 4 && new Set(packUuids).size === 4, "four unique BP/RP header/module UUIDs");
const dependency = bpManifest?.dependencies?.find((entry) => entry.uuid?.toLowerCase() === rpManifest?.header?.uuid?.toLowerCase());
check(Boolean(dependency) && JSON.stringify(dependency?.version) === "[0,1,1]", "BP dependency points to the matching RP header UUID/version");
const reverseDependency = rpManifest?.dependencies?.filter((entry) => entry.uuid?.toLowerCase() === bpManifest?.header?.uuid?.toLowerCase());
check(reverseDependency?.length === 1 && JSON.stringify(reverseDependency[0]?.version) === "[0,1,1]", "RP dependency points back to the matching BP header UUID/version");

const itemDefinition = item?.["minecraft:item"];
const components = itemDefinition?.components ?? {};
check(itemDefinition?.description?.identifier === itemId, `item identifier is ${itemId}`);
check(itemDefinition?.description?.menu_category?.category === "equipment", "item appears in the Equipment creative category");
check(item?.format_version === "1.26.60", "item format follows the current N-1 stable platform version for Bedrock 1.26.66.1");
check(components["minecraft:max_stack_size"] === 1, "max stack size is one");
check(components["minecraft:hand_equipped"] === true, "hand_equipped is true for tool-style item rendering");
check(components["minecraft:swing_duration"] && typeof components["minecraft:swing_duration"] === "object" && components["minecraft:swing_duration"].value === 0.3, "swing_duration uses the required {value: number} object");
const iconKey = components["minecraft:icon"]?.textures?.default;
check(typeof iconKey === "string" && iconKey === "gt_rpg_visual_test:prototype_sword", "minecraft:icon uses textures.default with the atlas key");
check(!("texture" in (components["minecraft:icon"] ?? {})), "deprecated minecraft:icon.texture is not used");
check(components["minecraft:display_name"]?.value === "item.gt_rpg_visual_test:prototype_sword.name", "display_name uses the localizable item key");
const expectedComponents = ["minecraft:display_name", "minecraft:hand_equipped", "minecraft:icon", "minecraft:max_stack_size", "minecraft:swing_duration"].sort();
check(JSON.stringify(Object.keys(components).sort()) === JSON.stringify(expectedComponents), "item contains only the requested visual/stack/swing components; no damage, recipes or gameplay behavior");
check(!bpManifest?.modules?.some((module) => module.type === "script"), "BP has no Script API module");

const textureEntry = itemTexture?.texture_data?.[iconKey];
const iconTexturePath = typeof textureEntry?.textures === "string" ? textureEntry.textures : textureEntry?.textures?.default;
check(Boolean(iconTexturePath), "item_texture.json texture_data resolves the same icon key");
const iconRelative = `${iconTexturePath}.png`;
const modelTextureRelative = `${attachable?.["minecraft:attachable"]?.description?.textures?.default}.png`;
const iconPath = iconTexturePath ? await resolveCaseSensitive(rpRoot, iconRelative) : null;
const modelTexturePath = modelTextureRelative.startsWith("undefined") ? null : await resolveCaseSensitive(rpRoot, modelTextureRelative);
check(Boolean(iconPath), `icon PNG exists with exact path/case: ${iconRelative}`);
check(Boolean(modelTexturePath), `attachable texture PNG exists with exact path/case: ${modelTextureRelative}`);

const description = attachable?.["minecraft:attachable"]?.description;
check(description?.identifier === itemId, "attachable identifier matches the item identifier");
check(description?.item?.[itemId] === "query.is_owner_identifier_any('minecraft:player')", "attachable is scoped to a player holding the item");
check(description?.materials?.default === "entity_alphatest", "attachable has a built-in alpha-tested material");
const geometryId = description?.geometry?.default;
const geometry = geometryDoc?.["minecraft:geometry"]?.find((entry) => entry.description?.identifier === geometryId);
check(Boolean(geometry), `attachable geometry resolves: ${geometryId}`);
const textureWidth = geometry?.description?.texture_width;
const textureHeight = geometry?.description?.texture_height;
check(textureWidth === 32 && textureHeight === 32, "geometry and source texture use the same 32x32 atlas");

const bones = geometry?.bones ?? [];
const boneNames = new Set(bones.map((bone) => bone.name));
const mountBone = bones.find((bone) => bone.name === "hand_mount");
check(bones.length === 1 && mountBone && boneNames.has("hand_mount"), "geometry has the expected single hand_mount root bone");
check(mountBone?.binding === "q.item_slot_to_bone_name(context.item_slot)", "geometry model-binds to the actual held item slot");
check((mountBone?.cubes ?? []).length === 8, "Blockbench-exported geometry contains all eight sword cubes");
for (const [cubeIndex, cube] of (mountBone?.cubes ?? []).entries()) {
  const [sx, sy, sz] = cube.size ?? [];
  if (Array.isArray(cube.uv)) {
    const [u, v] = cube.uv;
    checkUvRectangle(u, v, 2 * (sx + sz), sy + 2 * sz, `cube ${cubeIndex} box UV`, textureWidth, textureHeight);
  } else if (cube.uv && typeof cube.uv === "object") {
    for (const [face, uv] of Object.entries(cube.uv)) {
      if (!uv?.uv || !uv?.uv_size) errors.push(`missing UV rectangle for cube ${cubeIndex} face ${face}`);
      else checkUvRectangle(uv.uv[0], uv.uv[1], uv.uv_size[0], uv.uv_size[1], `cube ${cubeIndex} ${face}`, textureWidth, textureHeight);
    }
  } else errors.push(`missing UV data for cube ${cubeIndex}`);
}

const animationMap = animationDoc?.animations ?? {};
check(animationDoc?.format_version === "1.10.0", "animation format uses stable 1.10.0 schema");
const animationNames = new Set(Object.keys(animationMap));
for (const [alias, animationName] of Object.entries(description?.animations ?? {})) {
  check(animationNames.has(animationName), `attachable animation ${alias} resolves to ${animationName}`);
}
for (const [name, animation] of Object.entries(animationMap)) {
  check(Number(animation.animation_length) > 0, `${name} has a positive duration`);
  for (const boneName of Object.keys(animation.bones ?? {})) check(boneNames.has(boneName), `${name} targets existing geometry bone ${boneName}`);
}
const firstHold = animationMap[description?.animations?.hold_first_person];
const thirdHold = animationMap[description?.animations?.hold_third_person];
check(Boolean(firstHold?.loop) && Boolean(thirdHold?.loop), "first-person and third-person hold poses loop");
check(JSON.stringify(description?.scripts?.animate ?? []).includes("context.is_first_person == 1.0") && JSON.stringify(description?.scripts?.animate ?? []).includes("context.is_first_person == 0.0"), "hold animations split on context.is_first_person");
check(!JSON.stringify(description?.scripts?.animate ?? []).includes("attack"), "custom attack animation is not assigned an unsupported automatic trigger");
check(!JSON.stringify(description ?? {}).includes("query.is_first_person"), "deprecated query.is_first_person is not used");

const controllerIds = Object.keys(renderControllerDoc?.render_controllers ?? {});
check(renderControllerDoc?.format_version === "1.10.0", "render controller format uses stable 1.10.0 schema");
check((description?.render_controllers ?? []).every((id) => controllerIds.includes(id)), "attachable render controller reference resolves");
const modelRaw = await json(modelFile);
const originalModel = await json(originalModelFile);
const editableRoot = modelRaw?.groups?.find((group) => group.name === "hand_mount");
check(editableRoot?.bedrock_binding === "q.item_slot_to_bone_name(context.item_slot)", "editable Blockbench root carries the documented item-slot binding");
function checkDisplaySenseiHold(clipName, expectedPosition, expectedRotation) {
  const clip = modelRaw?.animations?.find((entry) => entry.name === clipName);
  const animator = clip?.animators?.[editableRoot?.uuid];
  const keyframes = animator?.keyframes ?? [];
  for (const [channel, expected] of [["position", expectedPosition], ["rotation", expectedRotation]]) {
    const keys = keyframes.filter((keyframe) => keyframe.channel === channel);
    const key = keys[0];
    const values = key?.data_points?.[0] ? ["x", "y", "z"].map((axis) => Number(key.data_points[0][axis])) : [];
    check(keys.length === 1 && Number(key?.time) === 0 && values.length === 3 && expected.every((value, axis) => Math.abs(value - values[axis]) < 1e-6), `${clipName} ${channel} matches the reviewed Display Sensei pose`);
  }
}
checkDisplaySenseiHold("animation.gt_rpg_visual_test.prototype_sword.hold_first_person", [-3, 21, 4], [-66, -60, -60]);
checkDisplaySenseiHold("animation.gt_rpg_visual_test.prototype_sword.hold_third_person", [-0.5, 20.5, -0.5], [0, 0, 0]);
const originalAttack = originalModel?.animations?.find((entry) => entry.name === "animation.tool_test_sword.attack");
const savedAttack = modelRaw?.animations?.find((entry) => entry.name === "animation.tool_test_sword.attack");
check(Boolean(originalAttack) && Boolean(savedAttack) && JSON.stringify(originalAttack.animators) === JSON.stringify(savedAttack.animators), "original Blockbench attack keyframes are byte-semantically preserved");
check((savedAttack?.animators?.[Object.keys(savedAttack?.animators ?? {})[0]]?.keyframes ?? []).length >= 12, "preserved attack clip includes its existing rotation, position and scale keys");
check(modelRaw?.resolution?.width === textureWidth && modelRaw?.resolution?.height === textureHeight, "editable Blockbench source resolution matches exported geometry");
const sourceTexture = modelRaw?.textures?.[0]?.source;
const embeddedBase64 = typeof sourceTexture === "string" ? sourceTexture.slice(sourceTexture.indexOf(",") + 1) : "";
if (embeddedBase64) {
  const embedded = Buffer.from(embeddedBase64, "base64");
  const external = await readFile(path.join(root, "assets", "prototype_sword_texture.png"));
  check(embedded.equals(external), "editable .bbmodel embeds the same source texture PNG");
} else check(false, "editable .bbmodel embeds a source texture PNG");

const allPackJson = await Promise.all(jsonFiles.map((file) => readFile(file, "utf8")));
const packText = allPackJson.join("\n");
check(!packText.includes("minecraft:render_offsets"), "deprecated minecraft:render_offsets is absent");
check(!packText.includes("item_display_transforms"), "geometry item_display_transforms is absent");
check(!/(required_experiments|experiments\s*:\s*\[)/i.test(packText), "no experimental feature toggle is declared");
check(!/(query\.is_swinging|query\.is_attacking|query\.is_using_item)/i.test(packText), "no guessed or misused attack query is present");

const uuidPattern = /^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
check(packUuids.every((uuid) => uuidPattern.test(uuid)), "BP/RP header and module UUIDs use valid UUID syntax");

const localeFiles = await Promise.all([
  readFile(path.join(rpRoot, "texts", "languages.json"), "utf8"),
  readFile(path.join(rpRoot, "texts", "en_US.lang"), "utf8"),
  readFile(path.join(rpRoot, "texts", "ko_KR.lang"), "utf8"),
]).catch((error) => { errors.push(`localization files missing: ${error.message}`); return ["[]", "", ""]; });
const languages = JSON.parse(localeFiles[0]);
const nameKey = components["minecraft:display_name"]?.value;
check(languages.includes("en_US") && languages.includes("ko_KR"), "English and Korean are enabled locales");
check(localeFiles[1].split(/\r?\n/).some((line) => line.startsWith(`${nameKey}=`)), "English item name exists");
check(localeFiles[2].split(/\r?\n/).some((line) => line.startsWith(`${nameKey}=`)), "Korean item name exists");

const pngRecords = {};
for (const [label, file, expectedSize, requireTransparent] of [
  ["item icon", iconPath, 16, true],
  ["model texture", modelTexturePath, 32, false],
  ["BP pack icon", path.join(bpRoot, "pack_icon.png"), 64, true],
  ["RP pack icon", path.join(rpRoot, "pack_icon.png"), 64, true],
]) {
  try {
    const record = readPng(await readFile(file));
    pngRecords[label] = record;
    check(record.width === expectedSize && record.height === expectedSize, `${label} is ${expectedSize}x${expectedSize}`);
    check(record.visiblePixels > 8 && record.bounds !== null, `${label} has visible pixels (${record.visiblePixels}) and non-empty bounds`);
    if (requireTransparent) {
      check(record.colorType === 6 && record.hasAlpha && record.transparentPixels > 0, `${label} preserves an RGBA transparent background`);
      check(record.bounds.width >= Math.floor(expectedSize * 0.65) && record.bounds.height >= Math.floor(expectedSize * 0.65), `${label} visible bounds use at least 65% of the canvas`);
    }
  } catch (error) {
    errors.push(`${label} validation failed: ${error.message}`);
  }
}

const summary = {
  status: errors.length === 0 ? "STATIC_PASS" : "STATIC_FAIL",
  project: path.relative(process.cwd(), root),
  itemId,
  jsonFiles: jsonFiles.length,
  checksPassed: passed.length,
  errors,
  png: pngRecords,
  attackAnimation: {
    id: "animation.tool_test_sword.attack",
    preservedFromOriginal: JSON.stringify(originalAttack?.animators) === JSON.stringify(savedAttack?.animators),
    trigger: "not auto-triggered; Bedrock player default arm swing is used",
  },
};
console.log(JSON.stringify(summary, null, 2));
if (errors.length > 0) process.exitCode = 1;
