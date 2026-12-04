import { world, system, InputPermissionCategory, EntityDamageCause } from '@minecraft/server';
const NS='lab_td', PRESET=NS+':topdown', STATE=NS+':previous_inputs', OFF=NS+':disabled';
const cats=[InputPermissionCategory.Jump,InputPermissionCategory.Sneak];
const guns={pistol:{damage:7,delay:7,range:26,angles:[0]},burst:{damage:3,delay:3,range:22,angles:[0]},scatter:{damage:3,delay:15,range:12,angles:[-12,-6,0,6,12]}};
const last=new Map();
function warn(e){console.warn('[Lab] '+String(e));}
function enable(p){
  if(p.getDynamicProperty(OFF))return;
  if(typeof p.getDynamicProperty(STATE)!=='string')p.setDynamicProperty(STATE,JSON.stringify(cats.map(c=>p.inputPermissions.isPermissionCategoryEnabled(c))));
  p.camera.setCamera(PRESET);
  for(const c of cats)p.inputPermissions.setPermissionCategory(c,false);
}
function disable(p){
  p.setDynamicProperty(OFF,true); p.camera.clear();
  const saved=p.getDynamicProperty(STATE);
  if(typeof saved==='string') {const values=JSON.parse(saved);cats.forEach((c,i)=>p.inputPermissions.setPermissionCategory(c,values[i]));p.setDynamicProperty(STATE,undefined);}
}
function shoot(e){
  const p=e.source, item=e.itemStack; if(!p||p.typeId!=='minecraft:player'||!item||p.getDynamicProperty(OFF))return;
  const g=guns[item.typeId.replace(NS+':','')];if(!g||!item.typeId.startsWith(NS+':'))return;
  const tick=system.currentTick;if(tick<(last.get(p.id)??0))return;last.set(p.id,tick+g.delay);
  const pos=p.location, yaw=p.getRotation().y*Math.PI/180, dim=p.dimension;
  const origin={x:pos.x,y:pos.y+1.05,z:pos.z};
  try{dim.playSound('random.bow',origin,{pitch:g.angles.length>1?0.65:1.1,volume:0.8});}catch(e){warn(e);}
  const damage=new Map();
  for(const angle of g.angles){
    const a=yaw+angle*Math.PI/180, dir={x:-Math.sin(a),y:0,z:Math.cos(a)};
    try{
      const hits=dim.getEntitiesFromRay(origin,dir,{maxDistance:g.range,ignoreBlockCollision:false}).filter(h=>h.entity.id!==p.id).sort((a,b)=>a.distance-b.distance);
      const hit=hits[0]; const block=dim.getBlockFromRay(origin,dir,{maxDistance:g.range});
      const wall=block?Math.hypot(block.block.location.x+block.faceLocation.x-origin.x,block.block.location.y+block.faceLocation.y-origin.y,block.block.location.z+block.faceLocation.z-origin.z):g.range;
      const reach=Math.min(g.range,wall,hit?.distance??g.range);
      if(hit&&hit.distance<=wall&&hit.entity.typeId!=='minecraft:player'&&hit.entity.getComponent('minecraft:health')){const old=damage.get(hit.entity.id);damage.set(hit.entity.id,{entity:hit.entity,amount:(old?.amount??0)+g.damage});}
      for(let d=0.7;d<reach;d+=1.7)try{dim.spawnParticle('minecraft:basic_flame_particle',{x:origin.x+dir.x*d,y:origin.y,z:origin.z+dir.z*d});}catch{}
    }catch(e){warn(e);}
  }
  for(const {entity,amount} of damage.values())try{entity.applyDamage(amount,{cause:EntityDamageCause.projectile,damagingEntity:p});}catch(e){warn(e);}
}
system.beforeEvents.startup.subscribe(e=>e.itemComponentRegistry.registerCustomComponent(NS+':fire',{onUse:shoot,onUseOn:shoot}));
world.afterEvents.playerSpawn.subscribe(e=>system.run(()=>{try{enable(e.player);}catch(e){warn(e);}}));
world.afterEvents.playerLeave.subscribe(e=>last.delete(e.playerId));
system.run(()=>{for(const p of world.getAllPlayers())try{enable(p);}catch(e){warn(e);}});
system.afterEvents.scriptEventReceive.subscribe(e=>{if(e.id!==NS+':mode'||e.sourceEntity?.typeId!=='minecraft:player')return;const p=e.sourceEntity;try{if(e.message==='off')disable(p);else if(e.message==='on'){p.setDynamicProperty(OFF,undefined);enable(p);}}catch(e){warn(e);}});
