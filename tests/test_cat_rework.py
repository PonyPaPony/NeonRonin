"""Этап 4: кот. A «Золото» (золото +18%, двойная монетка, элита), B «Криты» (шанс крита +10%, лапка, «Хищный прыжок»);
ульты «Золотая лихорадка» / «Кошачий азарт» (6 с все удары героини критуют); старые сейвы — бесплатный сброс выбора."""
from conftest import js, run, load_save

BASE = ("runCmd('открыть всё'); runCmd('soul 100'); travelTo(3); fixSlots(); refreshStats(); G.speed = 0.0001;"
        "window.own = (lvl, picks) => { S.pets.owned.cat = {lvl, xp: 0, picks: picks || [], x2: []}; S.pets.active = 'cat'; spawnPetEntity(); refreshPetFx(); refreshStats(); };"
        "hero.x = 3000; hero.y = 1700; G.enemies.length = 0;"
        "window.mk = () => { const e = makeEnemy('bruiser', hero.x + 80, hero.y, 1, false); e.hp = e.maxHp = 1e15; e.eva = 0; e.def = 0; e.elem = null; G.enemies.push(e); return e; };")
NONE = "S.pets.active = null; spawnPetEntity(); refreshPetFx(); refreshStats();"


def test_cat_data(page):
    r = js(page, "[PET_TREE.cat.length, PET_TREE.cat.every(t => t.length === 2), PET_TREE.cat[5].map(o => o.fx.ult), PET_ULT_CD.frenzy, PET_TREE_V.cat, !!PET_TREE.cat[1][1].fx.atkDmg]")
    assert r == [6, True, ['goldrush', 'frenzy'], 60, 2, True]


def test_branch_a_gold(page):
    run(page, BASE + NONE)
    g0 = js(page, "ST.goldMul")
    run(page, "own(50, [0, 0, 0, 0, 0]);")
    assert abs(js(page, "ST.goldMul") / g0 - 1.18) < 1e-9
    assert js(page, "[PFX.doubleCoin, PFX.eliteGold]") == [0.06, 0.5]


def test_branch_b_crit(page):
    run(page, BASE + NONE)
    c0 = js(page, "ST.critChance")
    run(page, "own(50, [1, 1, 1, 1, 1]);")
    assert abs(js(page, "ST.critChance") - min(1, c0 + 0.10)) < 1e-9
    r = js(page, "(() => { G.catPounceT = 0; const a = catCrit('katana'); ST.critChance = 0; Math.random = () => 0; dealDamage(mk(), 100, {noKb: true, noProc: true}); return [a, G.catPounceT > G.time, catCrit('katana'), catCrit('pet')]; })()")
    assert r == [0, False, 0, 0]                                                                       # без крита прыжка нет
    r = js(page, "(() => { ST.critChance = 1; dealDamage(mk(), 100, {noKb: true, noProc: true}); return [G.catPounceT > G.time, catCrit('katana'), catCrit('pet')]; })()")
    assert r == [True, 0.04, 0]                                                                        # после крита +4% шанса на 3 с


def test_frenzy_ult(page):
    run(page, BASE + "own(50, [1, 1, 1, 1, 1, 1]); ST.critChance = 0; Math.random = () => 0.99;")
    run(page, "mk(); G.pet.ultT = 0; updatePetUlt(0.016, G.pet, PFX);")
    assert js(page, "G.catFrenzyT > G.time") is True
    r = js(page, "(() => { let n = 0; for (let i = 0; i < 10; i++) { dealDamage(mk(), 100, {noKb: true, noProc: true}); n += G.lastCrit ? 1 : 0; } dealDamage(mk(), 100, {small: true, noKb: true, noProc: true, src: 'pet'}); return [n, G.lastCrit]; })()")
    assert r == [10, False]                                                                            # все удары героини — криты, питомец — нет
    cd = js(page, "ST.critDmg")
    r = js(page, "(() => { const e = mk(); applyElem(e, 'fire', 0, 'fire', {dps: 1000}); e.st.fire.tick = 0; const h = e.hp; elemTick(e, 0.001); return h - e.hp; })()")
    run(page, "G.catFrenzyT = 0;")
    r0 = js(page, "(() => { const e = mk(); applyElem(e, 'fire', 0, 'fire', {dps: 1000}); e.st.fire.tick = 0; const h = e.hp; elemTick(e, 0.001); return h - e.hp; })()")
    assert abs(r / r0 - cd) < 1e-6                                                                     # тик горения тоже критует


def test_old_save_free_reset(page, V6):
    d = dict(V6); pets = dict(d.get('pets') or {}); owned = dict(pets.get('owned') or {})
    owned['cat'] = {'lvl': 44, 'xp': 1, 'picks': [0, 1, 1, 0, 1, 1], 'x2': [None, 0]}
    owned['pony'] = {'lvl': 20, 'xp': 0, 'picks': [1, 1], 'x2': []}
    pets['owned'] = owned; pets['treeV'] = {'pony': 2}; d['pets'] = pets
    load_save(page, d)
    assert js(page, "[S.pets.owned.cat.lvl, S.pets.owned.cat.picks.length, S.pets.owned.cat.x2.length, S.pets.treeV.cat, S.pets.owned.pony.picks.join()]") == [44, 0, 0, 2, '1,1']
