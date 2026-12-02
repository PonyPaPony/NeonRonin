"""Этап 4: лисёнок. A «Души» (опыт ✦ +20%, опыт питомцев +20%, ✦ за доску/испытания +25%, ульта «Лисья тропа» ✦ ×2),
B «Способности» (откат навыков −7%, огоньки от Вихря и рывка, урон способностей +16%, поджог, ульта «Огненный вихрь»)."""
from conftest import js, run, load_save

BASE = ("runCmd('открыть всё'); runCmd('soul 100'); travelTo(3); fixSlots(); refreshStats(); G.speed = 0.0001;"
        "window.own = (lvl, picks) => { S.pets.owned.kitsune = {lvl, xp: 0, picks: picks || [], x2: []}; S.pets.active = 'kitsune'; spawnPetEntity(); refreshPetFx(); refreshStats(); };"
        "hero.x = 3000; hero.y = 1700; G.enemies.length = 0;"
        "window.mk = (dx = 80) => { const e = makeEnemy('bruiser', hero.x + dx, hero.y, 1, false); e.hp = e.maxHp = 1e15; e.eva = 0; e.def = 0; e.elem = null; G.enemies.push(e); return e; };")
NONE = "S.pets.active = null; spawnPetEntity(); refreshPetFx(); refreshStats();"


def test_kitsune_data(page):
    r = js(page, "[PET_TREE.kitsune.length, PET_TREE.kitsune[5].map(o => o.fx.ult), PET_ULT_CD.foxpath, PET_TREE_V.kitsune, PET_TREE.kitsune.some(t => t.some(o => o.fx.dodge))]")
    assert r == [6, ['foxpath', 'firestorm'], 60, 2, False]


def test_branch_a_souls(page):
    run(page, BASE + NONE)
    x0 = js(page, "ST.xpMul")
    run(page, "own(50, [0, 0, 0, 0, 0]);")
    assert abs(js(page, "ST.xpMul") / x0 - 1.20) < 1e-9
    r = js(page, "(() => { const a = S.xp; gainXp(1000); const b = S.xp - a; G.xpRushT = G.time + 10; gainXp(1000); const c = S.xp - a - b; G.xpRushT = 0; return c / b; })()")
    assert abs(r - 2) < 0.01                                                                          # «Лисья тропа»
    r = js(page, "(() => { const p = S.pets.owned.kitsune; p.lvl = 30; p.xp = 0; petGainXp(10); return p.xp; })()")
    v = js(page, "10 * (1 + vBonus('petXp')) * 1.2")
    assert abs(r - v) < 1e-9
    run(page, "own(50, [0, 0, 0, 0, 0, 0]); mk(); G.pet.ultT = 0; updatePetUlt(0.016, G.pet, PFX);")
    assert js(page, "G.xpRushT > G.time") is True


def test_branch_b_abilities(page):
    run(page, BASE + NONE)
    s0, c0 = js(page, "[ST.skillMul, ST.cdr]")
    run(page, "own(50, [1, 1, 1, 1, 1]);")
    s1, c1 = js(page, "[ST.skillMul, ST.cdr]")
    assert abs(s1 / s0 - 1.16) < 1e-9 and abs(c1 - min(0.6, c0 + 0.07)) < 1e-9
    r = js(page, "(() => { for (let i = 0; i < 60; i++) updatePet(0.016); G.petShots.length = 0; G.foxFireT = 0; mk(); hero.dashCd = 0; tryDash({x: -1, y: 0, mag: 1}); const a = G.petShots.length; hero.dashCd = 0; tryDash({x: -1, y: 0, mag: 1}); return [a, G.petShots.length, G.petShots[0] && G.petShots[0].mul]; })()")
    assert r == [1, 1, 0.5]                                                                           # рывок — огонёк, но не чаще раза в секунду
    r = js(page, "(() => { G.petShots.length = 0; G.foxFireT = 0; S.w.rank = Math.max(2, S.w.rank); hero.swingCount = 3; heroAttack(G.enemies[0]); return G.petShots.length; })()")
    assert r == 1                                                                                     # Вихрь — огонёк
    r = js(page, "(() => { for (let i = 0; i < 400; i++) updatePet(0.016); return G.petShots.length; })()")
    assert r <= 1                                                                                     # своей атаки раз в 6 с больше нет


def test_old_save_free_reset(page, V6):
    d = dict(V6); pets = dict(d.get('pets') or {}); owned = dict(pets.get('owned') or {})
    owned['kitsune'] = {'lvl': 35, 'xp': 0, 'picks': [1, 0, 1, 0], 'x2': []}
    pets['owned'] = owned; pets['treeV'] = {'pony': 2, 'cat': 2}; d['pets'] = pets
    load_save(page, d)
    assert js(page, "[S.pets.owned.kitsune.lvl, S.pets.owned.kitsune.picks.length, S.pets.treeV.kitsune]") == [35, 0, 2]
