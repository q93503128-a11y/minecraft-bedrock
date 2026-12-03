# GT RPG Sword Client Test 0.1.0

This is an independent one-item attachable test pack. It does not modify or replace the existing GT RPG v0.2.0 BP/RP. Its only item is `gt_rpg_visual_test:prototype_sword` (`연습용 한손검` / `Training Sword`). It has no recipes, damage component, Script API, monsters, skills, HUD, or other gameplay systems.

The test is for a custom item icon, player-slot binding, first/third-person hold poses, and the vanilla player arm swing. It is not an approved GT RPG weapon until a player checks it in Minecraft.

## Files

- `assets/prototype_sword.bbmodel`: editable model produced and edited through Blockbench Headless MCP.
- `assets/tool_test_sword-original.bbmodel`: preserved source model used as the starting point; its original attack keyframes remain in the final editable model.
- `assets/prototype_sword_texture.png`: original model texture.
- `behavior_packs/gt_rpg_visual_test/`: one custom item and its manifest.
- `resource_packs/gt_rpg_visual_test/`: item atlas, localized names, attachable, model, animations, and render controller.
- `tools/make-icon.mjs`: deterministic original pixel icon and pack icons; it only writes a file when its bytes differ.
- `tools/normalize-exports.mjs`: post-processes actual Blockbench exports to add the documented item-slot binding and current animation/render-controller format versions.
- `tools/validate.mjs`: 98 targeted static checks. It fails on JSON errors, missing/case-mismatched references, invalid UUID/dependencies, PNG/alpha/UV issues, geometry/animation mismatches, or missing original attack keys.
- `tools/build.ps1`: static checks, MCT `main` and `addon` validation, two exports with SHA comparison, and `.mcaddon` contents inspection. All logs and outputs go to D:.
- `tools/run-bds-test.ps1`: copies only the known isolated baseline into a new named test world, applies only this test pack, runs the installed BDS, records stdout/stderr separately, restores `server.properties` byte-for-byte, and fails if expected engine evidence or the Content Log artifact is missing.

## Model and attachable structure

Blockbench Headless MCP 1.10.1 created/edited the model and exported both Bedrock geometry and animations. The final geometry has eight cubes, a 32x32 UV atlas, and a `hand_mount` pivot. The attachable binds that bone to the actual held item slot using `q.item_slot_to_bone_name(context.item_slot)`. First/third-person hold clips are selected with `context.is_first_person`; no deprecated `query.is_first_person` or `minecraft:render_offsets` is used. RP `pack_scope` is `world` and the BP/RP manifests depend on each other, following Microsoft's [Cooperative Add-On guidance](https://learn.microsoft.com/en-us/minecraft/creator/documents/practices/guidelinesforbuildingcooperativeaddons?view=minecraft-bedrock-stable).

The item icon uses `minecraft:icon.textures.default` and a separate 16x16 RGBA PNG referenced by `textures/item_texture.json`. The item definition uses `minecraft:hand_equipped: true`, `minecraft:max_stack_size: 1`, a Korean/English `minecraft:display_name`, and the stable object form `minecraft:swing_duration: { "value": 0.3 }`. That duration affects the visual swing; it does not add attack damage or trigger the custom clip. See Microsoft's references for [`minecraft:icon`](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/itemreference/examples/itemcomponents/minecraft_icon?view=minecraft-bedrock-stable), [`minecraft:hand_equipped`](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/itemreference/examples/itemcomponents/minecraft_hand_equipped?view=minecraft-bedrock-stable), and [`minecraft:swing_duration`](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/itemreference/examples/itemcomponents/minecraft_swing_duration?view=minecraft-bedrock-stable).

The original `animation.tool_test_sword.attack` clip is retained as a 0.7-second animation and exported. There is no supported stable attachable signal used here that reliably means “the player performed a melee swing.” `query.is_using_item` means item use and is not used as an attack proxy. Therefore the clip is **not automatically played**; default player-arm motion carries the item, and `swing_duration` only adjusts visual swing duration. The model-only hold/attack previews contain no player hand and do not establish in-game grip or camera size.

The Blockbench MCP preview calls used the final `.bbmodel` with `bbmodel_contact_sheet` and `bbmodel_render` for the two hold clips at 0.25 seconds and the attack clip at 0.30 seconds, using a three-quarter studio view. In direct AI image review the blade, brass guard, grip, and pommel were distinguishable; the pixel texture had no obvious UV bleeding. The sword silhouette and icon remained recognizable. The preview was the sword alone, so it cannot show the real player's hand, HUD coverage, or actual first-person scale. Saved D: renders are in `D:\BedrockDevTools\gt-rpg-sword-client-test-2026-12-03\renders\`.

## Rebuild and validation

From the repository root in PowerShell:

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File .\projects\gt-rpg\tests\client-attachable-sword\tools\build.ps1
```

The script requires the already installed Node.js 24 and Minecraft Creator Tools CLI 0.21.0; it does not install or update tools. It writes the package to:

```text
D:\BedrockDevTools\gt-rpg-sword-client-test-2026-12-03\GT-RPG-Sword-Client-Test-0.1.0.mcaddon
```

Current result: `STATIC_PASS` (98 checks), `PACKAGE_PASS`, and two identical MCT exports. MCT `addon` validation returned zero errors/warnings/recommendations. MCT `main` returned zero errors and one generic `JSON Structure issue` warning on `textures/item_texture.json`. The file uses the same single-string `texture_data.<key>.textures` form shown in Microsoft's [official troubleshooting example](https://learn.microsoft.com/en-us/minecraft/creator/documents/troubleshootingaddons?view=minecraft-bedrock-stable); the warning is kept visible as `PASS_WITH_KNOWN_WARNING`, not suppressed. The MCT MCP ZIP validation returned one BP manifest, one RP manifest, one item type, and zero JSON parse, manifest, UUID, dependency, internal processing, or world-load errors.

The current MCT build-result and full reports are on D: in `build-result.json` and the per-run `build-runs/` directory.

## BDS server-side test

The isolated BDS 1.26.66.1 command is:

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File .\projects\gt-rpg\tests\client-attachable-sword\tools\run-bds-test.ps1
```

It uses `D:\BedrockDevTools\blockbench-ai-verification-2026-12-03\bds-test-server-1.26.66.1`, clones the prior isolated baseline into `ai-tool-qa-10_gt-rpg-sword-client`, and keeps stdout, stderr, results, and any collected Content Log under the D: output directory. It does not alter firewall rules or port forwarding. BDS confirmed the test BP UUID in `Pack Stack`, accepted its configured game listener at `127.0.0.1:19132`, started, and stopped normally with exit code 0. It also logged a successful Nethernet signaling-service sign-in and an auxiliary UDP endpoint on `::` port 7551; the game listener was loopback, the allow-list was enabled and empty, and no client joined.

BDS reported Content Log disk output enabled but did not create the named Content Log file for this run. The command records `ENGINE_INCOMPLETE_CONTENTLOG_MISSING` and exits nonzero rather than masking this gap. D: retains the console output and the missing-log note. The dedicated server loaded the behavior pack; it does not verify the resource pack's client-side attachable rendering.

## User Minecraft test

1. Import the D: `.mcaddon` in Minecraft.
2. Create a **new temporary Creative world**. Do not use an existing world.
3. Turn cheats on and leave experiments off. Activate both `GT RPG Sword Client Test v0.1.0 [BP]` and `[RP]`.
4. Run:

   ```text
   /give @s gt_rpg_visual_test:prototype_sword 1
   ```

5. Check these separately on PC and mobile:
   - inventory and hotbar icons are visible;
   - the item name is `연습용 한손검` in Korean;
   - the first-person grip looks natural and the blade does not block too much of the screen;
   - the third-person sword is attached to the hand, faces the right way, and does not clip through the hand;
   - moving, jumping, and sprinting preserve the grip;
   - the default player-arm swing carries the sword naturally.

The preserved custom attack clip is not wired to a melee input and should not be expected to play in-game. The item has no added damage behavior.

## Current state

- `SOURCE_ONLY`: source is preserved in this independent test directory.
- `STATIC_PASS`: confirmed.
- `PACKAGE_PASS`: confirmed; package is on D: and is not committed.
- `ENGINE_PASS`: BDS server-side behavior-pack load/start/normal-stop confirmed; Content Log file collection is separately incomplete.
- `CLIENT_NOT_RUN`: Minecraft item rendering and hand pose have not been tested.
- `USER_APPROVAL_PENDING`: awaiting the user's PC/mobile checks before approving this as a GT RPG weapon.
