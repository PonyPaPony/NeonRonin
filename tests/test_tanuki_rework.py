"""Этап 4: тануки. A «Лутовик» (✧/◆ +11%, Чутьё на маски, элита +✧, души ◆ +10%, Котелок удачи),
B «Воришка» (доп. монеты, зелья/талисманы/камни, монетки с ударов, Большой мешок, ульта «Набитый мешок»)."""
from conftest import js, run, load_save

BASE = ("runCmd('открыть всё'); runCmd('soul 100'); travelTo(3); fixSlots(); refreshStats(); G.speed = 0.0001;"
        "window.own = (lvl, picks) => { S.pets.owned.tanuki = {lvl, xp: 0, picks: picks || [], x2: []}; S.pets.active = 'tanuki'; spawnPetEntity(); refreshPetFx(); refreshStats(); };"
        "hero.x = 3000; hero.y = 1700; G.enemies.length = 0; G.loot.length = 0;"
        "window.mk = (elite) => { const e = makeEnemy('bruiser', hero.x + 80, hero.y, 1, !!elite); e.hp = e.maxHp = 1e15; e.eva = 0; e.def = 0; G.enemies.push(e); return e; };")
NONE = "S.pets.active = null; spawnPetEntity(); refreshPetFx(); refreshStats();"


def test_tanuki_data(page):
    r = js(page, "[PET_TREE.tanuki[5].map(o => o.fx.ult), PET_ULT_CD.sack, PET_TREE_V.tanuki, PET_TREE.tanuki[1][0].fx.mask]")
    assert r == [['cauldron', 'sack'], 45, 2, 0.25]


def test_branch_a_rare_loot(page):
    run(page, BASE + NONE)
    l0 = js(page, "ST.luck")
    run(page, "own(50, [0, 0, 0, 0, 0, 0]);")
    assert abs(js(page, "ST.luck") / l0 - 1.11) < 1e-9 and js(page, "[PFX.mask, ST.soulMul]") == [0.25, 1.1]
    r = js(page, "(() => { Math.random = () => 0.99; let n0 = 0; G.loot.length = 0; const e = mk(true); e.hp = 1; killEnemy(e); n0 = G.loot.filter(l => l.type === 'jade').length; Math.random = () => 0.1; G.loot.length = 0; const e2 = mk(true); killEnemy(e2); return [n0, G.loot.filter(l => l.type === 'jade').length]; })()")
    assert r[1] >= r[0] + 1                                                                           # «Нос на элиту»


def test_branch_b_thief(page):
    run(page, BASE + "own(50, [1, 1, 1, 1, 1, 1]);")
    r = js(page, "(() => { Math.random = () => 0.01; G.hitCoinT = 0; G.loot.length = 0; const e = mk(); dealDamage(e, 10, {noKb: true, noProc: true}); dealDamage(e, 10, {noKb: true, noProc: true}); const a = G.loot.filter(l => l.type === 'gold').length; dealDamage(e, 10, {small: true, noKb: true, noProc: true, src: 'pet'}); return [a, G.loot.filter(l => l.type === 'gold').length]; })()")
    assert r == [1, 1]                                                                                # монетка с удара — не чаще раза в 0,5 с, от питомца — нет
    assert js(page, "[PFX.itemPotion, PFX.itemTalisman, PFX.itemStone, PFX.itemMul, PFX.extraLoot]") == [0.015, 0.01, 0.008, 1, 0.06]
    run(page, "mk(); G.pet.ultT = 0; updatePetUlt(0.016, G.pet, PFX);")
    assert js(page, "G.sackT > G.time") is True
    r = js(page, "(() => { Math.random = () => 0.99; G.loot.length = 0; const e = mk(); killEnemy(e); const a = G.loot.filter(l => l.type === 'gold').length; G.sackT = 0; G.loot.length = 0; const e2 = mk(); killEnemy(e2); return a - G.loot.filter(l => l.type === 'gold').length; })()")
    assert r == 2                                                                                     # «Набитый мешок»: ещё 2 горсти монет


def test_old_save_free_reset(page, V6):
    d = dict(V6); pets = dict(d.get('pets') or {}); owned = dict(pets.get('owned') or {})
    owned['tanuki'] = {'lvl': 41, 'xp': 0, 'picks': [0, 1, 1, 0, 1], 'x2': []}
    pets['owned'] = owned; pets['treeV'] = {'pony': 2, 'cat': 2, 'kitsune': 2}; d['pets'] = pets
    load_save(page, d)
    assert js(page, "[S.pets.owned.tanuki.lvl, S.pets.owned.tanuki.picks.length, S.pets.treeV.tanuki]") == [41, 0, 2]
