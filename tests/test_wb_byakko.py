"""Мировой босс — шаг 8: Тигрёнок Бякко — особый питомец (своё место), ветка A — урон по Мировому боссу на арене,
ветка B — общая; бонусы только к урону героини; ульты «Рёв Бякко» (только в бою с МБ) и «Тигриный прыжок»; яйцо — обмен 70 фрагментов."""
from conftest import js, run

OWN = ("window.own = (lvl, picks) => { S.pets.owned.byakko = {lvl, xp: 0, picks: picks || [], x2: []}; S.pets.active = 'byakko'; spawnPetEntity(); refreshPetFx(); refreshStats(); };"
       "G.speed = 0.0001;")
ARENA = "runCmd('unlock3'); fixWb(); S.wb.force = true; for (let i = 0; i < 4; i++) wbDay().zt[i] = 999; wbEnter(); G.speed = 0.0001; G.god = true; window.B = G.wb.boss;"


def test_byakko_data(page):
    r = js(page, "[!!PET_SP.byakko, PET_SP.byakko.forms.length, PET_TREE.byakko.length, PET_TREE.byakko.every(t => t.length === 2), PET_TREE.byakko[5].map(o => o.fx.ult),"
               " !!SPECIAL_PETS.byakko, PET_ORDER.includes('byakko'), !!TOWER_PETS.byakko, PET_ULT_CD.roar, PET_ULT_CD.pounce]")
    assert r == [True, 3, 6, True, ['roar', 'pounce'], True, True, False, 45, 45]


def test_exchange_gives_egg_and_special_slot(page):
    run(page, "runCmd('unlock3'); fixWb(); S.wb.frM = 75; S.pets.slots = 6; S.pets.owned = {}; for (const id of ['cat', 'kitsune', 'tanuki', 'panda', 'imp', 'pony']) S.pets.owned[id] = {lvl: 50, xp: 0, picks: [], x2: []};")
    assert js(page, "[wbExchange(), S.wb.frM, S.wb.pool.byakko, S.pets.eggs.some(e => e.sp === 'byakko')]") == [True, 5, 1, True]
    run(page, "S.pets.eggs.forEach(e => e.k = 9999); tryHatch();")
    assert js(page, "[!!S.pets.owned.byakko, freeSlots()]") == [True, 0]          # не занимает обычный слот
    run(page, "S.wb.frM = 80;")
    assert js(page, "wbExchange()") is False                                         # пул собран — фрагменты копятся
    run(page, "openPets(); renderPets();")
    assert js(page, "document.querySelectorAll('#pt-left .pslot[data-id=\"byakko\"]').length") == 1


def test_branch_b_hero_damage_only(page):
    run(page, OWN + "own(50, [1, 1, 1, 1, 1, 1]);")
    r = js(page, "[byakkoMul({}, 'katana'), byakkoMul({ boss: true }, 'fire'), byakkoMul({ boss: true }, 'pet'), byakkoMul({}, 'petult')]")
    assert abs(r[0] - 1.13) < 1e-9 and abs(r[1] - 1.21) < 1e-9 and r[2] == 1 and r[3] == 1


def test_branch_a_only_on_arena_vs_world_boss(page):
    run(page, OWN + "own(50, [0, 0, 0, 0, 0, 0]);")
    assert js(page, "byakkoMul({ boss: true, wbBoss: true }, 'katana')") == 1         # не на арене — ничего
    run(page, ARENA + OWN + "own(50, [0, 0, 0, 0, 0, 0]);")
    r = js(page, "[byakkoMul(B, 'katana'), byakkoMul({ boss: true }, 'katana'), byakkoMul(B, 'pet')]")
    assert abs(r[0] - 1.2) < 1e-9 and r[1] == 1 and r[2] == 1


def test_zone_speed_and_world_boss_resist(page):
    run(page, ARENA + OWN + "own(50, [0, 0, 0, 0, 0, 0]); wbDay().zt[0] = 0; hero.x = WB_ZONES[0].x; hero.y = WB_ZONES[0].y; G.wb.zi = 0;")
    r = js(page, "(() => { wbDay().zt[0] = 0; wbZoneTick(1); return wbDay().zt[0]; })()")
    assert abs(r - 1.15) < 1e-9
    r = js(page, "(() => { G.god = false; ST.reduce = 0; hero.hp = ST.maxHp = 1e9; hero.shield = 0; hero.iframe = 0; damageHero(1000, B); return ST.maxHp - hero.hp; })()")
    assert 800 < r < 900                                                             # −15% от Мирового босса


def test_roar_only_in_world_boss_fight(page):
    run(page, OWN + "own(50, [0, 0, 0, 0, 0, 0]); const e = makeEnemy('bruiser', hero.x + 900, hero.y, 1, false); e.hp = e.maxHp = 1e12; G.enemies.push(e); G.pet.ultT = 0; updatePetUlt(0.016, G.pet, PFX);")
    assert js(page, "!((G.roarT || 0) > G.time)") is True
    run(page, ARENA + OWN + "own(50, [0, 0, 0, 0, 0, 0]); hero.x = B.x - 200; hero.y = B.y; G.pet.ultT = 0; updatePetUlt(0.016, G.pet, PFX);")
    r = js(page, "[(G.roarT || 0) > G.time, Math.round((byakkoMul(B, 'katana') - 1) * 100)]")
    assert r == [True, 55]                                                           # 20% ветки + 35% рёва


def test_pounce_ult(page):
    run(page, OWN + "own(50, [1, 1, 1, 1, 1, 1]); const e = makeEnemy('bruiser', hero.x + 300, hero.y, 1, false); e.hp = e.maxHp = 1e12; G.enemies.push(e); G.pet.ultT = 0; updatePetUlt(0.016, G.pet, PFX);")
    assert js(page, "[(G.pounceT || 0) > G.time, Math.round((byakkoMul({}, 'katana') - 1) * 100)]") == [True, 33]


def test_claws_attack(page):
    run(page, OWN + "own(20, [1, 1, 1]); const e = makeEnemy('bruiser', G.pet.x + 100, G.pet.y, 1, false); e.hp = e.maxHp = 1e12; e.spawnT = 1; G.enemies.push(e); G.pet.atkT = 0; updatePet(0.016);")
    assert js(page, "G.petShots.length") == 1
