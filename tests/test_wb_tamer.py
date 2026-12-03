"""Петовод (03.12): шестая роль — только из экспедиций, не больше одного на арене, топорики издалека, снежные волки
(40% Бойца, «Стая» +20%, здоровье 40%, вне лимита, «Вой стаи»), аура — навыки древа питомца до +20%, пассивка — «Узы» на арене."""
from conftest import js, run

PREP = ("runCmd('unlock3'); fixWb(); S.wb.force = true; for (let i = 0; i < 4; i++) wbDay().zt[i] = 999; G.speed = 0.0001;"
        " wbEnter(); window.B = G.wb.boss; hero.x = WB.CX - 250; hero.y = WB.CY; G.wb.frzT = 0;")
MK = "window.mk = (role, lvl, rar = 0) => allySpawn(Object.assign(wbGuest(), {role, lvl, rar, g: [1, 1, 1]}), hero.x + 40, hero.y);"
PET = "S.pets.owned.cat = {lvl: 50, xp: 0, picks: [0, 0, 0, 0, 0, null], x2: []}; S.pets.active = 'cat'; refreshPetFx(); refreshStats();"


def test_role_tables(page):
    r = js(page, "[ADV_ROLES.tamer.name, ALLY.RANGE.tamer, ALLY.DMG.wolf / ALLY.DMG.fighter, ALLY.HP.wolf / ALLY.HP.tamer, ALLY_AURA.tamer(50).pet, ALLY_SK.tamer(0)]")
    assert r[0] == 'Петовод' and r[1] == 300 and abs(r[2] - 0.4) < 1e-9 and abs(r[3] - 0.4) < 1e-9 and abs(r[4] - 0.2) < 1e-9 and r[5] == 25


def test_not_from_hire_or_guests(page):
    run(page, "runCmd('unlock3'); runCmd('guild 5');")
    r = js(page, "(() => { const c = {}; for (let i = 0; i < 3000; i++) { c[advRollRole()] = 1; c[wbGuest().role] = 1; } return Object.keys(c); })()")
    assert 'tamer' not in r and 'seeker' not in r


def test_wolves_summoned_outside_limit(page):
    run(page, PREP + MK + "window.T = mk('tamer', 50, 5); allySkillTick(T); mk('fighter', 10);")
    r = js(page, "[G.allies.filter(a => a.wolf).length, G.allies.filter(a => !a.wolf).length, G.allies.filter(a => a.wolf).every(w => Math.abs(w.maxHp - 0.4 * T.maxHp) < 1)]")
    assert r == [2, 2, True]
    f = js(page, "advDps(G.allies.find(a => a.wolf).a) / advDps({role: 'fighter', lvl: 50, g: [1, 1, 1]})")
    assert abs(f - 0.4) < 1e-9


def test_pack_bonus_and_howl(page):
    run(page, PREP + MK + "window.T = mk('tamer', 30, 2); allySkillTick(T); window.W = G.allies.filter(a => a.wolf); Math.random = () => 0.5;")
    d1 = js(page, "(() => { W[1].tg = null; const h = B.hp; allyAttack(W[0], B); return h - B.hp; })()")
    d2 = js(page, "(() => { W[1].tg = B; const h = B.hp; allyAttack(W[0], B); return h - B.hp; })()")
    assert abs(d2 / d1 - 1.2) < 0.01
    run(page, "W.forEach(w => w.hp = w.maxHp * 0.5); allySkillTick(T);")
    assert js(page, "[G.allies.filter(a => a.wolf).length, W.every(w => Math.abs(w.hp / w.maxHp - 0.8) < 1e-6 && w.howlT > G.time)]") == [2, True]
    d3 = js(page, "(() => { const h = B.hp; allyAttack(W[0], B); return h - B.hp; })()")
    assert abs(d3 / d2 - 1.15) < 0.01


def test_wolf_death_vanishes_and_resummoned(page):
    run(page, PREP + MK + "window.T = mk('tamer', 30, 2); allySkillTick(T); const w = G.allies.find(a => a.wolf); allyHurt(w, w.maxHp * 10, B);")
    assert js(page, "[G.allies.filter(a => a.wolf).length, G.allies.every(a => !(a.out > 0))]") == [1, True]
    run(page, "allySkillTick(T);")
    assert js(page, "G.allies.filter(a => a.wolf).length") == 2


def test_wolf_damage_credited_to_tamer(page):
    run(page, PREP + MK + "window.T = mk('tamer', 30, 2); T.a.guest = false; T.a.st = {f: 0, dmg: 0, heal: 0}; allySkillTick(T); const w = G.allies.find(a => a.wolf); allyAttack(w, B);")
    assert js(page, "[T.dmg > 0, T.a.st.dmg === T.dmg, G.wb.st.ally === T.dmg]") == [True, True, True]


def test_replacing_tamer_removes_wolves(page):
    run(page, PREP + MK + "window.T = mk('tamer', 30, 2); allySkillTick(T); mk('guard', 10); mk('hunter', 10);")
    assert js(page, "[G.allies.some(a => a.a.role === 'tamer'), G.allies.filter(a => a.wolf).length]") == [False, 0]


def test_only_one_tamer_in_pool(page):
    run(page, PREP + "runCmd('guild 5'); runCmd('adv tamer 3 20'); runCmd('adv tamer 4 20'); wbCallTick(1);")
    assert js(page, "G.wb.pool.filter(a => a.role === 'tamer').length") == 1
    run(page, "wbCallPick(G.wb.pool.findIndex(a => a.role === 'tamer')); G.wb.called = -5; wbCallTick(1); G.wb.callT = 0; wbCallTick(1);")
    assert js(page, "G.wb.pool.filter(a => a.role === 'tamer').length") == 0


def test_aura_boosts_pet_tree_only_on_arena(page):
    run(page, PREP + MK + PET + "window.f0 = Object.assign({}, PFX); window.T = mk('tamer', 50, 0);")
    r = js(page, "(() => { const k = Object.keys(f0).find(k => typeof f0[k] === 'number' && !Number.isInteger(f0[k])); return [k, PFX[k] / f0[k]]; })()")
    assert r[0] and abs(r[1] - 1.2) < 1e-6
    run(page, "travelTo(1);")
    assert js(page, "(() => { const k = Object.keys(f0).find(k => typeof f0[k] === 'number' && !Number.isInteger(f0[k])); return Math.abs(PFX[k] - f0[k]) < 1e-12; })()") is True


def test_bond_passive_by_rarity(page):
    run(page, PREP + MK + PET)
    assert js(page, "JSON.stringify(tamerBond())") == '{}'
    run(page, "window.T = mk('tamer', 1, 0);")
    assert js(page, "tamerBond()") == {'0': 0.4}
    run(page, "G.allies.length = 0; window.T = mk('tamer', 50, 5);")
    assert js(page, "tamerBond()") == {'0': 1, '1': 1, '2': 1, '3': 1, '4': 1}
    run(page, "G.allies.length = 0; window.T = mk('tamer', 40, 4);")
    r = js(page, "tamerBond()")
    assert len(r) == 5 and abs(r['0'] - (0.4 + 0.6 * 39 / 49)) < 1e-9


def test_bond_adds_second_skill(page):
    run(page, PREP + MK + PET + "G.allies.length = 0; G.allyAura = null; refreshPetFx(); window.f0 = JSON.stringify(PFX); const t = allySpawn(Object.assign(wbGuest(), {role: 'tamer', lvl: 50, rar: 5, g: [1, 1, 1]}), hero.x, hero.y); G.allyAura.tamer = {pet: 0}; refreshPetFx(); window.f1 = JSON.stringify(PFX);")
    f0, f1 = js(page, "JSON.parse(f0)"), js(page, "JSON.parse(f1)")
    assert f1 != f0 and len(f1) >= len(f0)          # второй навык каждой точки добавился


def test_expedition_chance(page):
    run(page, "runCmd('unlock3'); runCmd('guild 3'); runCmd('adv seeker 3 10'); runCmd('adv guard 1 10'); fixWb(); S.wb.infl = 10;")
    run(page, "const K = S.guild.adv[0]; expSend(K.id, 's', 1); K.exp.endTs = 0; Math.random = () => 0.04; guildExpTick();")
    page.wait_for_timeout(2900)
    assert js(page, "S.guild.adv.some(a => a.role === 'tamer') || S.guild.bench.some(a => a.role === 'tamer')") is True
    run(page, "S.guild.adv = S.guild.adv.filter(a => a.role !== 'tamer'); S.guild.bench = []; const Gd = S.guild.adv.find(a => a.role === 'guard'); expSend(Gd.id, 's', 1); Gd.exp.endTs = 0; Math.random = () => 0.04; guildExpTick();")
    page.wait_for_timeout(2900)
    assert js(page, "S.guild.adv.some(a => a.role === 'tamer')") is False     # без Искателя — 0,5%
    run(page, "const K = S.guild.adv[0]; expSend(K.id, 'n', 2); K.exp.endTs = 0; Math.random = () => 0; guildExpTick();")
    page.wait_for_timeout(2900)
    assert js(page, "S.guild.adv.some(a => a.role === 'tamer')") is False     # обычная 4 ч — нет шанса


def test_figures_draw(page):
    run(page, "const c = document.createElement('canvas').getContext('2d'); drawAdvFig(c, {role: 'tamer', fem: true, id: 1}, 1, {moving: true, anim: 0.2, swing: 0.5}); drawAdvFig(c, {role: 'wolf', id: 2}, 1, {moving: true, anim: 0.3});")
    assert page.errors == []


def test_uzy_console_and_panel(page):
    run(page, PREP + MK + PET + "window.T = mk('tamer', 50, 5); runCmd('uzy'); G.wb.callT = 0; wbCallTick(1);")
    b = js(page, "bondInfo()")
    assert b['pet'] == 'cat' and len(b['rows']) == 5 and all(r['name'] and r['k'] == 1 and r['src'] == 'Петовод' for r in b['rows'])
    assert 'Узы 5/5' in js(page, "document.querySelector('#wb-call').textContent")
    assert '40 ур.: «' in js(page, "document.querySelector('#c-log') ? document.querySelector('#c-log').textContent : cLog.textContent")
