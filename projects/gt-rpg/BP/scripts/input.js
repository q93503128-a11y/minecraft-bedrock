import { EntityDamageCause, EntitySwingSource, world, system } from "@minecraft/server";
import {
  activeSkill,
  displayFeedback,
  getInputMode,
  getItemId,
  getWeaponLabel,
  isPrototypeWeapon,
  launchStaffProjectile,
} from "./weapons.js";

const attackAttempts = new Map();
let attemptNonce = 0;

function playerSource(entity) {
  return entity?.typeId === "minecraft:player" ? entity : undefined;
}

function markContact(player, result) {
  const attempt = attackAttempts.get(player.id);
  if (attempt) attempt.contact = result;
}

function isBowSkillInput(event) {
  return event.swingSource === EntitySwingSource.Attack && getItemId(event.heldItemStack) === "gt_rpg:training_bow";
}

function feedbackForItemUse(source, itemId) {
  if (itemId === "gt_rpg:training_staff") {
    launchStaffProjectile(source);
    return;
  }
  if (itemId === "gt_rpg:training_sword") {
    activeSkill(source, itemId, { range: 3.4, damage: 5, cooldown: 80, label: "한손검" });
    return;
  }
  if (itemId === "gt_rpg:training_greatsword") {
    activeSkill(source, itemId, { range: 4.2, damage: 8, cooldown: 100, label: "대검" });
    return;
  }
  if (itemId === "gt_rpg:practice_skill_rune") {
    const mainHand = source.getComponent("minecraft:equippable")?.getEquipment("Mainhand");
    const heldItemId = getItemId(mainHand);
    displayFeedback(source, `액션 인장 입력 · 주무기 ${heldItemId ?? "빈손"}`);
    activeSkill(source, itemId, { range: 3.4, damage: 3, cooldown: 80, label: "바닐라 호환 시험" });
  }
}

export function installInputProbes() {
  world.afterEvents.playerSwingStart.subscribe((event) => {
    const player = event.player;
    const itemId = getItemId(event.heldItemStack);
    if (event.swingSource === EntitySwingSource.Attack) {
      const mode = getInputMode(player);
      if (isBowSkillInput(event)) {
        displayFeedback(player, `활 액티브 입력 · ${mode}`);
        activeSkill(player, itemId, { range: 14, damage: 0, cooldown: 100, label: "활 표식" });
        return;
      }

      const weapon = getWeaponLabel(itemId);
      displayFeedback(player, `${weapon} 기본 공격 입력 · ${mode}`);
      const nonce = ++attemptNonce;
      attackAttempts.set(player.id, { nonce, contact: false, label: weapon });
      system.runTimeout(() => {
        const attempt = attackAttempts.get(player.id);
        if (!attempt || attempt.nonce !== nonce) return;
        if (!attempt.contact) displayFeedback(player, `${weapon} 기본 공격 빗나감`);
        attackAttempts.delete(player.id);
      }, 5);
      return;
    }

    if (itemId && isPrototypeWeapon(itemId)) {
      displayFeedback(player, `${getWeaponLabel(itemId)} 입력 ${event.swingSource} · ${getInputMode(player)}`);
    }
  });

  world.afterEvents.entityHitEntity.subscribe((event) => {
    const player = playerSource(event.damagingEntity);
    if (!player) return;
    markContact(player, true);
    const itemId = getItemId(player.getComponent("minecraft:equippable")?.getEquipment("Mainhand"));
    const label = getWeaponLabel(itemId);
    displayFeedback(player, itemId === "gt_rpg:training_bow"
      ? `활 근접 접촉 · 기본 피해 억제 · ${event.hitEntity.typeId}`
      : `${label} 공격 접촉 · ${event.hitEntity.typeId}`);
  });

  world.afterEvents.entityHurt.subscribe((event) => {
    const attacker = playerSource(event.damageSource.damagingEntity);
    if (!attacker) return;
    displayFeedback(attacker, `실제 피해 확인 · ${event.hurtEntity.typeId} ${event.damage.toFixed(1)}`);
  });

  world.afterEvents.entityHitBlock.subscribe((event) => {
    const player = playerSource(event.damagingEntity);
    if (!player) return;
    markContact(player, true);
    displayFeedback(player, `블록 공격 입력 · ${event.hitBlock.typeId}`);
  });

  world.afterEvents.playerInteractWithBlock.subscribe((event) => {
    const itemId = getItemId(event.itemStack);
    displayFeedback(event.player, `블록 사용 입력 · ${getWeaponLabel(itemId)}`);
  });

  world.afterEvents.playerInteractWithEntity.subscribe((event) => {
    const itemId = getItemId(event.itemStack);
    displayFeedback(event.player, `엔티티 상호작용 입력 · ${getWeaponLabel(itemId)}`);
  });

  world.beforeEvents.itemUse.subscribe((event) => {
    const itemId = getItemId(event.itemStack);
    if (!itemId || !["gt_rpg:training_sword", "gt_rpg:training_greatsword", "gt_rpg:training_staff", "gt_rpg:practice_skill_rune"].includes(itemId)) return;

    // The food component supplies a portable Use Item input; cancellation prevents eating/consumption.
    event.cancel = true;
    const player = event.source;
    system.run(() => feedbackForItemUse(player, itemId));
  });

  world.beforeEvents.entityHurt.subscribe((event) => {
    if (event.damageSource.cause !== EntityDamageCause.entityAttack) return;
    const attacker = playerSource(event.damageSource.damagingEntity);
    if (!attacker) return;
    const itemId = getItemId(attacker.getComponent("minecraft:equippable")?.getEquipment("Mainhand"));
    if (itemId === "gt_rpg:training_bow") event.cancel = true;
  });

  world.afterEvents.itemStartUse.subscribe((event) => {
    const itemId = getItemId(event.itemStack);
    if (["gt_rpg:training_bow", "minecraft:bow", "minecraft:crossbow"].includes(itemId)) {
      displayFeedback(event.source, `${getWeaponLabel(itemId)} 장전 시작`);
    }
  });

  world.afterEvents.itemReleaseUse.subscribe((event) => {
    const itemId = getItemId(event.itemStack);
    if (["gt_rpg:training_bow", "minecraft:bow", "minecraft:crossbow"].includes(itemId)) {
      displayFeedback(event.source, `${getWeaponLabel(itemId)} 발사/놓기 입력 · ${event.useDuration}틱 잔여`);
    }
  });

  world.afterEvents.itemCompleteUse.subscribe((event) => {
    const itemId = getItemId(event.itemStack);
    if (["gt_rpg:training_bow", "minecraft:bow", "minecraft:crossbow"].includes(itemId)) {
      displayFeedback(event.source, `${getWeaponLabel(itemId)} 완전 장전`);
    }
  });

  world.afterEvents.itemStopUse.subscribe((event) => {
    const itemId = getItemId(event.itemStack);
    if (["gt_rpg:training_bow", "minecraft:bow", "minecraft:crossbow"].includes(itemId)) {
      displayFeedback(event.source, `${getWeaponLabel(itemId)} 사용 중단`);
    }
  });

  world.afterEvents.projectileHitEntity.subscribe((event) => {
    const projectileId = event.projectile.typeId;
    if (projectileId !== "gt_rpg:arcane_bolt" && projectileId !== "minecraft:arrow") return;
    displayFeedback(playerSource(event.source), `${projectileId === "gt_rpg:arcane_bolt" ? "지팡이 투사" : "화살"} 명중 · ${event.getEntityHit().entity.typeId}`);
  });

  world.afterEvents.projectileHitBlock.subscribe((event) => {
    const projectileId = event.projectile.typeId;
    if (projectileId !== "gt_rpg:arcane_bolt" && projectileId !== "minecraft:arrow") return;
    displayFeedback(playerSource(event.source), `${projectileId === "gt_rpg:arcane_bolt" ? "지팡이 투사" : "화살"} 블록 명중`);
  });

  world.afterEvents.playerHotbarSelectedSlotChange.subscribe((event) => {
    const item = event.player.getComponent("minecraft:equippable")?.getEquipment("Mainhand");
    displayFeedback(event.player, `무기 교체 · ${getWeaponLabel(getItemId(item))} · 쿨타임 유지`);
  });

  world.afterEvents.playerInputModeChange.subscribe((event) => {
    displayFeedback(event.player, `입력 모드 변경 · ${String(event.newInputModeUsed)}`);
  });
}
