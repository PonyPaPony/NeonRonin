"""Этап 4: панда. A «Защита» (здоровье +15%, сопротивление стихиям, урон −5%, блок, сопр. проклятиям, Каменная стойка),
B «Удержание» (лечение, щит, «Тёплые объятия» — враги рядом отвлекаются, очищение, Бамбуковая роща)."""
from conftest import js, run, load_save

BASE = ("runCmd('открыть всё'); runCmd('soul 100'); travelTo(3); fixSlots(); refreshStats(); G.speed = 0.0001;"
        "window.own = (lvl, picks) => { S.pets.owned.panda = {lvl, xp: 0, picks: picks || [], x2: []}; S.pets.active = 'panda'; spawnPetEntity(); refreshPetFx(); refreshStats(); };"
        "hero.x = 3000; hero.y = 1700; G.enemies.length = 0;")
NONE = "S.pets.active = null; spawnPetEntity(); refreshPetFx(); refreshStats();"


def test_panda_data(page):
    assert js(page, "[PET_TREE.panda[5].map(o => o.fx.ult), PET_TREE_V.panda]") == [['stance', 'grove'], 2]


def test_branch_a_defense(page):
    run(page, BASE + NONE)
    h0, b0, c0 = js(page, "[ST.maxHp, ST.block, ST.curseRes]")
    run(page, "own(50, [0, 0, 0, 0, 0, 0]);")
    h1, b1, c1, red = js(page, "[ST.maxHp, ST.block, ST.curseRes, ST.petRed]")
    assert abs(h1 / h0 - 1.15) < 1e-9 and abs(b1 - min(0.6, b0 + 0.06)) < 1e-9 and abs(c1 - min(0.9, c0 + 0.15)) < 1e-9 and red == 0.05
    r = js(page, "(() => { Math.random = () => 0.99; G.god = false; hero.iframe = 0; ST.dodge = 0; ST.block = 0; hero.shield = 0; hero.hp = ST.maxHp; damageHero(ST.maxHp * 0.1, null); const a = ST.maxHp - hero.hp; ST.petRed = 0; hero.iframe = 0; hero.shield = 0; hero.hp = ST.maxHp; damageHero(ST.maxHp * 0.1, null); return a / (ST.maxHp - hero.hp); })()")
    assert abs(r - 0.95) < 0.01                                                                       # «Плотный мех»


def test_branch_b_hold(page):
    run(page, BASE + "own(50, [1, 1, 1, 1, 1, 1]);")
    assert js(page, "[+PFX.healPct.toFixed(3), +PFX.shieldPct.toFixed(3), PFX.cleanse, PFX.taunt]") == [0.05, 0.14, 1, 1]
    r = js(page, """(() => { for (let i = 0; i < 60; i++) updatePet(0.016); const mk = (dx, boss) => { const e = boss ? makeBoss(1) : makeEnemy('bruiser', G.pet.x + dx, G.pet.y, 1, false); e.x = G.pet.x + dx; e.y = G.pet.y; G.enemies.push(e); return e; };
      const a = mk(100), far = mk(600), b = mk(120, true); G.pet.tauntT = 0; updatePet(0.016);
      return [(a.calmT || 0) > G.time, (far.calmT || 0) > G.time, (b.calmT || 0) > G.time, Math.round(G.pet.tauntT)]; })()""")
    assert r == [True, False, False, 15]                                                               # рядом — отвлеклись, дальние и боссы — нет


def test_old_save_free_reset(page, V6):
    d = dict(V6); pets = dict(d.get('pets') or {}); owned = dict(pets.get('owned') or {})
    owned['panda'] = {'lvl': 33, 'xp': 0, 'picks': [1, 1, 0, 1], 'x2': []}
    pets['owned'] = owned; pets['treeV'] = {'pony': 2, 'cat': 2, 'kitsune': 2, 'tanuki': 2}; d['pets'] = pets
    load_save(page, d)
    assert js(page, "[S.pets.owned.panda.lvl, S.pets.owned.panda.picks.length, S.pets.treeV.panda]") == [33, 0, 2]
