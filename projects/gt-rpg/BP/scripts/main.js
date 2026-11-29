import { system } from "@minecraft/server";
import { installInputProbes } from "./input.js";

installInputProbes();

// Content Log signal only; actual loading still needs in-game confirmation.
system.run(() => console.warn("[GT RPG] M0-G1 script module loaded."));
