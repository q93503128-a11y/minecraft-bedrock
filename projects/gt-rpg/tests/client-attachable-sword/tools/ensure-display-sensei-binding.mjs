import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const file = path.join(root, "assets", "prototype_sword_display_sensei.bbmodel");
const binding = "q.item_slot_to_bone_name(context.item_slot)";
const model = JSON.parse(await readFile(file, "utf8"));
const roots = (model.groups ?? []).filter((group) => group.name === "hand_mount");

if (roots.length !== 1) throw new Error(`Expected one hand_mount root group, found ${roots.length}`);
if (roots[0].parent) throw new Error("hand_mount must remain a root group for the attachable binding");
if (roots[0].bedrock_binding && roots[0].bedrock_binding !== binding) {
  throw new Error(`Refusing to replace existing binding: ${roots[0].bedrock_binding}`);
}

const changed = roots[0].bedrock_binding !== binding;
roots[0].bedrock_binding = binding;
if (changed) await writeFile(file, `${JSON.stringify(model, null, "\t")}\n`, "utf8");
console.log(JSON.stringify({ file, group: roots[0].name, binding, changed }, null, 2));
