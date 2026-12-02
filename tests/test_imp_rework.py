"""Этап 4: бесёнок. A «Ярость Они» (+ запасной эффект у не-Они), B «Азарт» (урон растёт в непрерывном бою до +20%, когти, ульта «Неудержимый»)."""
from conftest import js, run, load_save

BASE = ("runCmd('открыть всё'); runCmd('soul 100'); travelTo(3); fixSlots(); refreshStats(); G.speed = 0.0001;"
        "window.own = (lvl, picks) => { S.pets.owned.imp = {lvl, xp: 0, picks: picks || [], x2: []}; S.pets.active = 'imp'; spawnPetEntity(); refreshPetFx(); refreshStats(); };"
        "hero.x = 3000; hero.y = 1700; G.enemies.length = 0; Math.random = () => 0.5;"
        "window.mk = () => { const e = makeEnemy('bruiser', hero.x + 80, hero.y, 1, false); e.hp = e.maxHp = 1e15; e.eva = 0; e.def = 0; e.elem = null; G.enemies.push(e); return e; };"
        "window.hit = (e, f) => { const h = e.hp; f(e); return h - e.hp; };")
NONE = "S.pets.active = null; spawnPetEntity(); refreshPetFx(); refreshStats();"


def test_imp_data(page):
    assert js(page, "[PET_TREE.imp[5].map(o => o.fx.ult), PET_ULT_CD.unstop, PET_TREE_V.imp]") == [['hellfire', 'unstop'], 60, 2]


def test_branch_a_rage_and_fallback(page):
    run(page, BASE + "own(50, [0, 0, 0, 0, 0, 0]);")
    assert js(page, "[+PFX.oniE.toFixed(2), PFX.superCd, PFX.superDur, PFX.rageAlt]") == [0.38, 30, 2, 5]
    run(page, NONE)
    c0 = js(page, "ST.cdr")
    run(page, "own(50, [0, 0, 0, 0, 0, 0]);")
    assert abs(js(page, "ST.cdr") - min(0.6, c0 + 0.10)) < 1e-9                                      # не Они: откат навыков −2% за ярус
    assert abs(js(page, "runePetCd('hellfire') + runePetCd('stars') / PET_ULT_CD.stars") - 0.7) < 1e-9  # откат ульты −30%
    run(page, "S.oni = true; refreshStats();")
    assert js(page, "runePetCd('stars') / PET_ULT_CD.stars") == 1


def test_branch_b_fury(page):
    run(page, BASE + "own(50, [1, 1, 1, 1, 1, 1]); ST.critChance = 0; for (let i = 0; i < 60; i++) updatePet(0.016);")
    assert abs(js(page, "PFX.fury") - 0.20) < 1e-9
    a = js(page, "(() => { G.pet.ultT = 1e9; G.unstopT = 0; G.furyTime = 0; return hit(mk(), e => dealDamage(e, 1000, {noKb: true, noProc: true})); })()")
    r = js(page, "(() => { const e = mk(); for (let i = 0; i < 300; i++) { dealDamage(e, 1, {noKb: true, noProc: true}); G.time += 0.05; updatePet(0.05); } return [Math.round(G.furyTime), hit(mk(), e => dealDamage(e, 1000, {noKb: true, noProc: true}))]; })()")
    assert r[0] == 15 and abs(r[1] / a - 1.07) < 1e-6                                                 # 15 с боя → +7%
    r = js(page, "(() => { G.time += 1.5 + 3; updatePet(0.016); const keep = Math.round(G.furyTime); G.time += 2; updatePet(0.016); return [keep, G.furyTime]; })()")
    assert r == [15, 0]                                                                               # «Не остывает»: держится 4 с вне боя
    run(page, "mk(); G.pet.ultT = 0; updatePetUlt(0.016, G.pet, PFX);")
    b = js(page, "hit(mk(), e => dealDamage(e, 1000, {noKb: true, noProc: true}))")
    assert abs(b / a - 1.20) < 1e-6                                                                   # «Неудержимый»: сразу максимум
    assert abs(js(page, "hit(mk(), e => dealDamage(e, 1000, {small: true, noKb: true, noProc: true, src: 'pet'}))") / js(page, "(G.unstopT = 0, hit(mk(), e => dealDamage(e, 1000, {small: true, noKb: true, noProc: true, src: 'pet'})))") - 1) < 1e-9


def test_old_save_free_reset(page, V6):
    d = dict(V6); pets = dict(d.get('pets') or {}); owned = dict(pets.get('owned') or {})
    owned['imp'] = {'lvl': 30, 'xp': 0, 'picks': [1, 1, 1], 'x2': []}
    pets['owned'] = owned; pets['treeV'] = {'pony': 2, 'cat': 2, 'kitsune': 2, 'tanuki': 2, 'panda': 2}; d['pets'] = pets
    load_save(page, d)
    assert js(page, "[S.pets.owned.imp.lvl, S.pets.owned.imp.picks.length, S.pets.treeV.imp]") == [30, 0, 2]
