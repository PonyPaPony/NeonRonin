"""Этап 4: боевой пони. A «Стихии» — стихийный урон героини, доп. стак, откат реакций, метки до 14; B «Клинок» — крит. урон и скорость атаки.
Своей атаки нет; ульты «Звездопад» (громом) и «Радужный рывок»; в Башне — только ульта; старые сейвы — бесплатный сброс выбора."""
from conftest import js, run, load_save

BASE = ("runCmd('открыть всё'); runCmd('soul 100'); travelTo(3); fixSlots(); refreshStats(); G.speed = 0.0001;"
        "window.own = (lvl, picks) => { S.pets.owned.pony = {lvl, xp: 0, picks: picks || [], x2: []}; S.pets.active = 'pony'; spawnPetEntity(); refreshPetFx(); refreshStats(); };"
        "hero.x = 3000; hero.y = 1700; G.enemies.length = 0; Math.random = () => 0.5;"
        "window.mk = () => { const e = makeEnemy('bruiser', hero.x + 80, hero.y, 1, false); e.hp = e.maxHp = 1e15; e.eva = 0; e.def = 0; e.elem = null; G.enemies.push(e); return e; };"
        "window.hit = (e, f) => { const h = e.hp; f(e); return h - e.hp; };")
NONE = "S.pets.active = null; spawnPetEntity(); refreshPetFx(); refreshStats();"


def test_pony_data(page):
    r = js(page, "[PET_TREE.pony.length, PET_TREE.pony.every(t => t.length === 2), PET_TREE.pony[5].map(o => o.fx.ult), PET_TREE.pony.some(t => t.some(o => o.fx.atkDmg || o.fx.mask || o.fx.eggChance)), PET_ULT_CD.rush, PET_TREE_V.pony]")
    assert r == [6, True, ['stars', 'rush'], False, 45, 2]


def test_branch_a_elements(page):
    run(page, BASE + "own(50, [0, 0, 0, 0, 0]);")
    k = js(page, "(() => { const a = hit(mk(), e => elemDmg(e, 'fire', 1000, 'fire'));" + NONE + "const b = hit(mk(), e => elemDmg(e, 'fire', 1000, 'fire')); return a / b; })()")
    assert abs(k - 1.21) < 1e-6                                                                       # +5% +6% +10%
    run(page, "own(50, [0, 0, 0, 0, 0]); Math.random = () => 0;")
    assert js(page, "(() => { const e = mk(), e2 = mk(); applyElem(e, 'fire', 100, 'fire'); applyElem(e2, 'ice', 0, 'ice'); return [e.st.fire.n, e2.st.ice.n]; })()") == [2, 2]   # «Стихийный галоп»
    assert js(page, "(() => { const e = mk(); applyElem(e, 'fire', 100, 'pet', {pet: true, dps: 1}); return e.st.fire.n; })()") == 1                                   # огонь питомца — без доп. стака
    r = js(page, "(() => { const e = makeBoss(1); e.hp = e.maxHp = 1e15; G.enemies.push(e); for (let i = 0; i < 20; i++) rmarkAdd(e, 1); return e.st.rm.n; })()")
    assert r == 14
    r = js(page, "(() => { const e = mk(); applyElem(e, 'fire', 100, 'fire'); applyElem(e, 'poison', 100, 'poison'); return +(e.st.rcd.smoke - G.time).toFixed(3); })()")
    assert r == 1.5                                                                                    # откат реакции 2 с × 0,75


def test_branch_b_blade(page):
    run(page, BASE + NONE)
    cd0, cdm0 = js(page, "[ST.atkCd, ST.critDmg]")
    run(page, "own(50, [1, 1, 1, 1, 1]);")
    cd1, cdm1 = js(page, "[ST.atkCd, ST.critDmg]")
    assert abs(cd0 / cd1 - 1.10) < 1e-6 or cd1 == 0.16                                              # +4% +6%
    assert abs(cdm1 - cdm0 - 0.40) < 1e-6
    r = js(page, "(() => { const a = runeAtkCd(); ST.critChance = 1; dealDamage(mk(), 100, {noKb: true, noProc: true}); return a / runeAtkCd(); })()")
    assert abs(r - 1.06) < 1e-6                                                                        # «Вихрь гривы»: после крита +6% скорости атаки


def test_rush_ult(page):
    run(page, BASE + "own(50, [1, 1, 1, 1, 1, 1]); ST.critChance = 1;")
    cd = js(page, "ST.critDmg")
    a = js(page, "hit(mk(), e => dealDamage(e, 1000, {noKb: true, noProc: true}))")
    run(page, "mk(); G.pet.ultT = 0; updatePetUlt(0.016, G.pet, PFX);")
    assert js(page, "G.ponyRushT > G.time") is True
    b = js(page, "hit(mk(), e => dealDamage(e, 1000, {noKb: true, noProc: true}))")
    assert abs(b / a - (cd + 0.6) / cd) < 1e-6
    p = js(page, "[hit(mk(), e => dealDamage(e, 1000, {small: true, noKb: true, noProc: true, src: 'pet'})), (G.ponyRushT = 0, hit(mk(), e => dealDamage(e, 1000, {small: true, noKb: true, noProc: true, src: 'pet'})))]")
    assert abs(p[0] - p[1]) < 1e-6                                                                     # урон питомцев рывок не трогает


def test_tower_only_ult(page):
    run(page, BASE + "own(50, [0, 1, 0, 1, 0, 1]); runCmd('tower'); towerEnter(1, 1); refreshPetFx();")
    assert js(page, "[towerIn(), JSON.stringify(PFX)]") == [True, '{"ult":"rush"}']


def test_old_save_free_reset(page, V6):
    d = dict(V6); pets = dict(d.get('pets') or {}); owned = dict(pets.get('owned') or {})
    owned['pony'] = {'lvl': 42, 'xp': 3, 'picks': [0, 1, 0, 1, 0, 1], 'x2': [1]}
    owned['cat'] = {'lvl': 30, 'xp': 0, 'picks': [1, 0, 1], 'x2': []}
    pets['owned'] = owned; pets.pop('treeV', None); d['pets'] = pets
    load_save(page, d)
    r = js(page, "[S.pets.owned.pony.lvl, S.pets.owned.pony.picks.length, S.pets.owned.pony.x2.length, S.pets.treeV.pony, S.pets.owned.cat.picks.join()]")
    assert r == [42, 0, 0, 2, '1,0,1']                                                                 # у пони сброс, кот не тронут
    run(page, "S.pets.owned.pony.picks = [1]; fixSlots();")
    assert js(page, "S.pets.owned.pony.picks.join()") == '1'                                           # повторно не сбрасывается


def test_aspd_over_cap_turns_into_crit_damage(page):
    run(page, BASE + "own(50, [1, 1, 1, 1, 1]);")
    mk_st = "a => ({atkCd: a, critDmg: 2, critChance: 0.5, goldMul: 1, xpMul: 1, luck: 1, cdr: 0, skillMul: 1, dodge: 0, block: 0, speed: 1, magnet: 1, curseRes: 0, res: {}})"
    r = js(page, f"(() => {{ const M = {mk_st}; const a = M(0.16), b = M(0.168), c = M(0.4); applyPetStats(a); applyPetStats(b); applyPetStats(c); return [a.atkCd, +a.critDmg.toFixed(4), +b.atkCd.toFixed(4), +b.critDmg.toFixed(4), +c.critDmg.toFixed(4)]; }})()")
    assert r == [0.16, 2.7, 0.16, 2.55, 2.4]                                # на пределе 10% скорости → +30% крит. урона; частично — остаток
    r = js(page, "(() => { ST.atkCd = 0.16; G.ponyRushT = 0; G.ponyHasteT = G.time + 2; const a = ponyCD('katana'), p = ponyCD('pet'); G.ponyRushT = G.time + 6; return [+a.toFixed(4), p, +ponyCD('katana').toFixed(4)]; })()")
    assert r == [0.18, 0, round(0.6 + 3 * 0.21, 4)]                                                    # «Вихрь гривы» 6% → +18%; рывок: +60% и (15%+6%)×3
