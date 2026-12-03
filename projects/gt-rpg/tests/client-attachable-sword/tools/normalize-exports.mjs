import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const files = {
  geometry: path.join(root, "resource_packs", "gt_rpg_visual_test", "models", "entity", "prototype_sword.geo.json"),
  animations: path.join(root, "resource_packs", "gt_rpg_visual_test", "animations", "prototype_sword.animation.json"),
  renderControllers: path.join(root, "resource_packs", "gt_rpg_visual_test", "render_controllers", "prototype_sword.render_controllers.json"),
};

async function loadJson(file) {
  return JSON.parse(await readFile(file, "utf8"));
}

async function saveIfChanged(file, value) {
  const output = `${JSON.stringify(value, null, 2)}\n`;
  const current = await readFile(file, "utf8");
  if (current === output) return false;
  await writeFile(file, output, "utf8");
  return true;
}

const geometry = await loadJson(files.geometry);
const mount = geometry?.["minecraft:geometry"]?.flatMap((entry) => entry.bones ?? []).find((bone) => bone.name === "hand_mount");
if (!mount) throw new Error("Blockbench geometry export is missing the hand_mount bone");
mount.binding = "q.item_slot_to_bone_name(context.item_slot)";

const animations = await loadJson(files.animations);
if (!animations.animations?.["animation.gt_rpg_visual_test.prototype_sword.hold_first_person"] || !animations.animations?.["animation.gt_rpg_visual_test.prototype_sword.hold_third_person"]) {
  throw new Error("Blockbench export is missing one or both hold animations");
}
if (!animations.animations?.["animation.tool_test_sword.attack"]) throw new Error("Preserved Blockbench attack animation is missing");
animations.format_version = "1.10.0";

const controllers = await loadJson(files.renderControllers);
if (!controllers.render_controllers?.["controller.render.gt_rpg_visual_test.prototype_sword"]) {
  throw new Error("Render controller export is missing the sword controller");
}
controllers.format_version = "1.10.0";

const changed = [];
for (const [key, value] of Object.entries({geometry, animations, renderControllers: controllers})) {
  if (await saveIfChanged(files[key], value)) changed.push(key);
}
console.log(JSON.stringify({changed, binding: mount.binding, animationFormat: animations.format_version, renderControllerFormat: controllers.format_version}, null, 2));
