import { system } from "@minecraft/server";

// M0-G0 loader smoke signal only. This does not add player-facing behavior.
system.run(() => {
  console.warn("[GT RPG] M0-G0 script module loaded.");
});
