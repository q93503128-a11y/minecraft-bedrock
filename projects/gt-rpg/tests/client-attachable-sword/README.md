# GT RPG Sword Client Test 0.1.1

This is an independent one-item attachable test pack. It does not modify or replace the existing GT RPG v0.2.0 BP/RP. Its only item is `gt_rpg_visual_test:prototype_sword` (`연습용 한손검` / `Training Sword`). It has no recipes, damage component, Script API, monsters, skills, HUD, or other gameplay systems. Version 0.1.1 keeps the existing pack UUIDs and is intended to update the earlier 0.1.0 test pack.

The test is for a custom item icon, player-slot binding, first/third-person hold poses, and the vanilla player arm swing. It is not an approved GT RPG weapon until a player checks it in Minecraft.

## Files

- `assets/prototype_sword.bbmodel`: preserved 0.1.0 editable model.
- `assets/prototype_sword_display_sensei.bbmodel`: 0.1.1 working copy edited and exported through Blockbench Headless MCP; carries the root hand-slot binding and two distinct hold poses.
- `assets/tool_test_sword-original.bbmodel`: preserved source model used as the starting point; its original attack keyframes remain in the final editable model.
- `assets/prototype_sword_texture.png`: original model texture.
- `behavior_packs/gt_rpg_visual_test/`: one custom item and its manifest.
- `resource_packs/gt_rpg_visual_test/`: item atlas, localized names, attachable, model, animations, and render controller.
- `tools/make-icon.mjs`: deterministic original pixel icon and pack icons; it only writes a file when its bytes differ.
- `tools/ensure-display-sensei-binding.mjs`: adds only the Display Sensei root `bedrock_binding` property, which the Headless MCP edit schema does not expose.
- `tools/normalize-exports.mjs`: post-processes actual Headless MCP geometry/animation exports and adds the documented item-slot binding.
- `tools/validate.mjs`: 103 targeted static checks, including root binding and Display Sensei hold-pose data.
- `tools/build.ps1`: calls the pinned Headless MCP through its official `headless/call.ts` MCP stdio client, validates and exports the `.bbmodel`, runs static checks and MCT `main`/`addon` validation, makes two exports with SHA comparison, and inspects `.mcaddon` contents. All logs and outputs go to D:.
- `tools/run-bds-test.ps1`: copies only the known isolated baseline into a new named test world, applies only this test pack, runs the installed BDS, records stdout/stderr separately, restores `server.properties` byte-for-byte, and fails if expected engine evidence or the Content Log artifact is missing.

## Model and attachable structure

Blockbench Headless MCP 1.10.1 edited the working copy and exported both Bedrock geometry and animations. The final geometry has eight cubes, a 32x32 UV atlas, and a `hand_mount` pivot. The attachable binds that bone to the actual held item slot using `q.item_slot_to_bone_name(context.item_slot)`. First/third-person hold clips are selected with `context.is_first_person`; no deprecated `query.is_first_person` or `minecraft:render_offsets` is used. RP `pack_scope` is `world` and the BP/RP manifests depend on each other, following Microsoft's [Cooperative Add-On guidance](https://learn.microsoft.com/en-us/minecraft/creator/documents/practices/guidelinesforbuildingcooperativeaddons?view=minecraft-bedrock-stable).

The item icon uses `minecraft:icon.textures.default` and a separate 16x16 RGBA PNG referenced by `textures/item_texture.json`. The item definition uses `minecraft:hand_equipped: true`, `minecraft:max_stack_size: 1`, a Korean/English `minecraft:display_name`, and the stable object form `minecraft:swing_duration: { "value": 0.3 }`. That duration affects the visual swing; it does not add attack damage or trigger the custom clip. See Microsoft's references for [`minecraft:icon`](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/itemreference/examples/itemcomponents/minecraft_icon?view=minecraft-bedrock-stable), [`minecraft:hand_equipped`](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/itemreference/examples/itemcomponents/minecraft_hand_equipped?view=minecraft-bedrock-stable), and [`minecraft:swing_duration`](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/itemreference/examples/itemcomponents/minecraft_swing_duration?view=minecraft-bedrock-stable).

## Display Sensei source analysis and headless use

The local Display Sensei 1.0.0 source bundle (`C:\Users\skanya\Downloads\display_sensei.js`, SHA-256 `E15E08AA3BDFF83863381396F9E8989ECBD59BBC28C0F0B8BD3D4B4C193B1A35`) contains the attachable hold presets, coordinate conversion, pivot adaptation, hold clip parser, and Output writer. Its pack-writing Output route is desktop-only. This headless task did not call or automate the GUI plugin; it reused the source's `item_wizard_tool` preset and `adaptHoldPose`/coordinate conversion logic, then used Blockbench Headless MCP to author the keyframes, validate, render, and export.

The working model's `hand_mount` pivot is `[0,2,0]`. Applying Display Sensei's sword/tool preset with source pivot `[0,0,0]` gives first-person position `[3,21,4]`, rotation `[66,60,-60]`, and third-person position `[0.5,20.5,-0.5]`. The six-view preview showed that the source preset's third-person X rotation of 90 degrees turns this model's already-vertical blade edge-on. The final third-person X rotation is therefore 0 degrees, a visual correction authored through Headless MCP. The `.bbmodel` stores Blockbench-mirrored coordinates; the Bedrock animation exporter converts them back.

Display Sensei's attachable hold route has two views: first person and third person. Its “front” and “back” are preview camera angles of the same third-person transform, not independent game slots. Its World/Inventory display route is for block display transforms; it does not set attachable drop transforms. The inventory icon comes from the item icon atlas. Dropped-item rendering remains a Minecraft client check.

The original `animation.tool_test_sword.attack` clip is retained as a 0.7-second animation and exported. There is no supported stable attachable signal used here that reliably means “the player performed a melee swing.” `query.is_using_item` means item use and is not used as an attack proxy. Therefore the clip is **not automatically played**; default player-arm motion carries the item, and `swing_duration` only adjusts visual swing duration. The model-only hold/attack previews contain no player hand and do not establish in-game grip or camera size.

Headless MCP generated six-angle renders for both hold poses and five attack times (0.00, 0.16, 0.30, 0.48, 0.70 seconds). AI image review found the sword silhouette, brass guard, grip, and pommel distinct, with no obvious UV bleeding. The initial third-person pose put the blade into the preview camera axis; the final render keeps it upright and visible. These are sword-only renders. They do not show a vanilla player hand or establish real first-person framing, exact grip, or third-person clipping. Saved D: renders are in `D:\BedrockDevTools\gt-rpg-sword-display-sensei-2026-12-04\renders\`.

## Rebuild and validation

From the repository root in PowerShell:

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File .\projects\gt-rpg\tests\client-attachable-sword\tools\build.ps1
```

The script requires the already installed Node.js 24, Minecraft Creator Tools CLI 0.21.0, and Blockbench Headless MCP 1.10.1 checkout at commit `97a8a80d3a37bf95c5e136d93d2c7da399fff753`; it does not install or update tools. It writes the package to:

```text
D:\BedrockDevTools\gt-rpg-sword-display-sensei-2026-12-04\reproducible-build\GT-RPG-Sword-Client-Test-0.1.1.mcaddon
```

Current result: `STATIC_PASS` (103 checks), `PACKAGE_PASS`, and byte-identical MCT exports (SHA-256 `A93A6E72B20EAE723B5C0D9BA5729159DAF3C913E61C67338F1BB19D64A01221`). The builder normalizes staged JSON/language files to UTF-8 without BOM and LF, then fixes ZIP entry timestamps so checkouts with different Windows line-ending settings produce the same archive. Headless geometry and animation checks each returned zero errors/warnings. MCT CLI `addon` validation returned zero errors/warnings/recommendations. MCT CLI `main` and MCT MCP ZIP validation each returned zero errors and one warning on `textures/item_texture.json`: MCT JSON192 expects `texture_data.<key>.textures` to be an array. The single-string form is also shown in Mojang's current [Bedrock Samples item atlas](https://github.com/Mojang/bedrock-samples/blob/main/resource_pack/textures/item_texture.json) and Microsoft's [official troubleshooting example](https://learn.microsoft.com/en-us/minecraft/creator/documents/troubleshootingaddons?view=minecraft-bedrock-stable). The validator disagreement remains visible as `PASS_WITH_KNOWN_WARNING`. MCT MCP found one BP manifest, one RP manifest, one item type, zero JSON parse errors, and zero pack-reference errors. The path-based MCT `validateFile` call did not return; the successful MCP validation used the package bytes through `validateContent`.

The current MCT build-result and full reports are on D: under `reproducible-build\build-result.json` and its `build-runs/` directory.

## BDS server-side test

The isolated BDS 1.26.66.1 command is:

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File .\projects\gt-rpg\tests\client-attachable-sword\tools\run-bds-test.ps1
```

It uses `D:\BedrockDevTools\blockbench-ai-verification-2026-12-03\bds-test-server-1.26.66.1`, clones the prior isolated baseline into `ai-tool-qa-10_gt-rpg-sword-client`, and keeps stdout, stderr, results, and any collected Content Log under the D: output directory. It does not alter firewall rules or port forwarding. BDS confirmed the test BP UUID in `Pack Stack`, accepted its configured game listener at `127.0.0.1:19132`, started, and stopped normally with exit code 0. It also logged a successful Nethernet signaling-service sign-in and an auxiliary UDP endpoint on `::` port 7551; the game listener was loopback, the allow-list was enabled and empty, and no client joined.

BDS reported Content Log disk output enabled but did not create the named Content Log file for that v0.1.0 run. The command records `ENGINE_INCOMPLETE_CONTENTLOG_MISSING` and exits nonzero rather than masking this gap. D: retains the console output and the missing-log note. The dedicated server loaded the v0.1.0 behavior pack; it does not verify the resource pack's client-side attachable rendering. BDS was not rerun for the v0.1.1 client-side pose update.

## User Minecraft test

1. Import `D:\BedrockDevTools\gt-rpg-sword-display-sensei-2026-12-04\reproducible-build\GT-RPG-Sword-Client-Test-0.1.1.mcaddon` in Minecraft.
2. Create a **new temporary Creative world**. Do not use an existing world.
3. Turn cheats on and leave experiments off. Activate both `GT RPG Sword Client Test v0.1.1 [BP]` and `[RP]`.
4. Run:

   ```text
   /give @s gt_rpg_visual_test:prototype_sword 1
   ```

5. Check these separately on PC and mobile:
   - inventory and hotbar icons are visible;
   - the item name is `연습용 한손검` in Korean;
   - drop the item and check that its world sprite remains visible and appropriately sized;
   - the first-person grip looks natural and the blade does not block too much of the screen;
   - the third-person sword is attached to the hand, faces the right way, and does not clip through the hand;
   - moving, jumping, and sprinting preserve the grip;
   - the default player-arm swing carries the sword naturally.

The preserved custom attack clip is not wired to a melee input and should not be expected to play in-game. The item has no added damage behavior.

## Current state

- `SOURCE_ONLY`: independent test source and working copy are preserved; original `.bbmodel` remains unchanged.
- `STATIC_PASS`: 103 checks confirmed.
- `PACKAGE_PASS`: MCT exports are byte-identical; package is on D:.
- `ENGINE_PASS`: applies only to the earlier v0.1.0 BDS behavior-pack run; v0.1.1 was not rerun on BDS.
- `CLIENT_NOT_RUN`: Minecraft item rendering and hand pose have not been tested.
- `USER_APPROVAL_PENDING`: awaiting the user's PC/mobile checks before approving this as a GT RPG weapon.
