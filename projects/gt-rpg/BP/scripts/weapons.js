import { EntityDamageCause, system } from "@minecraft/server";

const labels = new Map([
  ["gt_rpg:training_sword", "한손검"],
  ["gt_rpg:training_greatsword", "대검"],
  ["gt_rpg:training_bow", "활"],
  ["gt_rpg:training_staff", "지팡이"],
  ["gt_rpg:practice_skill_rune", "액션 인장"],
  ["minecraft:bow", "바닐라 활"],
  ["minecraft:crossbow", "바닐라 쇠뇌"],
]);
const nextSkillTick = new Map();

export function getItemId(itemStack) {
  return itemStack?.typeId;
}

export function getWeaponLabel(itemId) {
  return labels.get(itemId) ?? (itemId?.startsWith("minecraft:") ? `바닐라 ${itemId.slice("minecraft:".length)}` : itemId ?? "빈손");
}

export function isPrototypeWeapon(itemId) {
  return itemId?.startsWith("gt_rpg:training_") === true;
}

export function getInputMode(player) {
  try {
    return String(player.inputInfo.lastInputModeUsed);
  } catch {
    return "입력 모드 미확인";
  }
}

export function displayFeedback(player, message) {
  if (!player) return;
  try {
    player.onScreenDisplay.setActionBar(`§b[G1]§r ${message}`);
  } catch {
    // A player can leave or change dimensions between an after-event and its feedback.
  }
}

function distanceFrom(start, end) {
  const dx = end.x - start.x;
  const dy = end.y - start.y;
  const dz = end.z - start.z;
  return Math.sqrt(dx * dx + dy * dy + dz * dz);
}

function getAimedTarget(player, maxDistance) {
  const hits = player.getEntitiesFromViewDirection({ maxDistance });
  const entityHit = hits.find((hit) => hit.entity.typeId !== "minecraft:player" && hit.entity.typeId !== "gt_rpg:arcane_bolt");
  if (!entityHit) return undefined;

  const blockHit = player.getBlockFromViewDirection({ maxDistance, includeLiquidBlocks: true, includePassableBlocks: false });
  if (blockHit?.faceLocation) {
    const blockPoint = {
      x: blockHit.block.location.x + blockHit.faceLocation.x,
      y: blockHit.block.location.y + blockHit.faceLocation.y,
      z: blockHit.block.location.z + blockHit.faceLocation.z,
    };
    if (distanceFrom(player.getHeadLocation(), blockPoint) < entityHit.distance) return undefined;
  }
  return entityHit.entity;
}

function canUseSkill(player, skillId, cooldownTicks) {
  const key = `${player.id}:${skillId}`;
  const now = system.currentTick;
  const readyAt = nextSkillTick.get(key) ?? 0;
  if (now < readyAt) {
    displayFeedback(player, `쿨타임 ${Math.ceil((readyAt - now) / 20)}초`);
    return false;
  }
  nextSkillTick.set(key, now + cooldownTicks);
  return true;
}

export function activeSkill(player, skillId, { range, damage, cooldown, label }) {
  if (!canUseSkill(player, skillId, cooldown)) return;
  const target = getAimedTarget(player, range);
  if (!target) {
    displayFeedback(player, `${label} 스킬 발동 · 대상 없음`);
    return;
  }
  if (damage > 0) {
    try {
      target.applyDamage(damage, { cause: EntityDamageCause.magic, damagingEntity: player });
      displayFeedback(player, `${label} 스킬 명중 · ${target.typeId}`);
    } catch {
      displayFeedback(player, `${label} 스킬 대상 · 피해 적용 불가`);
    }
  } else {
    try {
      target.addEffect("glowing", 40, { amplifier: 0, showParticles: false });
      displayFeedback(player, `${label} 스킬 표식 · ${target.typeId}`);
    } catch {
      displayFeedback(player, `${label} 스킬 발동 · 표식 적용 불가`);
    }
  }
}

export function launchStaffProjectile(player) {
  if (!canUseSkill(player, "gt_rpg:training_staff", 120)) return;
  try {
    const direction = player.getViewDirection();
    const head = player.getHeadLocation();
    const location = {
      x: head.x + direction.x * 0.65,
      y: head.y + direction.y * 0.65,
      z: head.z + direction.z * 0.65,
    };
    const projectile = player.dimension.spawnEntity("gt_rpg:arcane_bolt", location);
    const component = projectile.getComponent("minecraft:projectile");
    if (!component) throw new Error("Projectile component is missing");
    component.owner = player;
    component.shoot({ x: direction.x * 1.8, y: direction.y * 1.8, z: direction.z * 1.8 });
    displayFeedback(player, "지팡이 스킬 발사");
  } catch (error) {
    displayFeedback(player, "지팡이 스킬 발사 실패 · 콘텐츠 로그 확인");
    console.warn(`[GT RPG] Staff projectile error: ${String(error)}`);
  }
}
