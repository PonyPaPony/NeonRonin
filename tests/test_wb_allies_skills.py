"""Союзники Мирового босса, этап 3: умения (баннер Стража, лечение Поддержки, «Могучий удар» Бойца, стаки и обойма Охотника,
повтор умений Искателем по очереди) и особые пассивки по редкости."""
from conftest import js, run

PREP = ("runCmd('unlock3'); fixWb(); S.wb.force = true; for (let i = 0; i < 4; i++) wbDay().zt[i] = 999; G.speed = 0.0001;"
        " wbEnter(); window.B = G.wb.boss; hero.x = WB.CX - 250; hero.y = WB.CY; G.wb.frzT = 0;")
MK = "window.mk = (role, lvl, rar = 0, x = hero.x + 40, y = hero.y) => allySpawn(Object.assign(wbGuest(), {role, lvl, rar, g: [1, 1, 1]}), x, y);"


def test_skill_tables(page):
    r = js(page, "[ALLY_SK.guard(0), ALLY_SK.support(0), ALLY_SK.support(1), ALLY_SK.fighter(1), ALLY_SK.seeker(0), ALLY_SK.seeker(1), ADV_RAR.map(r => r.pas)]")
    assert r == [20, 8, 4, 12, 25, 12, [0.05, 0.08, 0.12, 0.16, 0.2, 0.25]]


def test_guard_banner_reduces_damage_in_circle(page):
    run(page, PREP + MK + "window.A = mk('guard', 50); allySkillTick(A); G.god = false; hero.iframe = 0; refreshStats();")
    r = js(page, "[G.allyBanner.red, G.allyBanner.r, Math.round((G.allyBanner.t - G.time) * 10) / 10, allyBannerRed(hero), allyBannerRed({x: hero.x + 1000, y: hero.y})]")
    assert abs(r[0] - 0.30) < 1e-9 and r[1] == 260 and r[2] == 12 and abs(r[3] - 0.30) < 1e-9 and r[4] == 0
    run(page, "window.T = mk('fighter', 10, 0, hero.x + 60, hero.y); T.hp = T.maxHp; const h = T.hp; allyHurt(T, 1000, B); window.lost = h - T.hp;")
    assert abs(js(page, "lost") - 1000 * (1 - js(page, "ALLY_AURA.guard(50).red")) * 0.7) < 1e-6
    run(page, "G.time += 13;")
    assert js(page, "allyBannerRed(hero)") == 0


def test_support_heals_most_wounded_and_crit(page):
    run(page, PREP + MK + "window.S1 = mk('support', 50, 5); S1.a.guest = false; window.F = mk('fighter', 10); F.hp = F.maxHp * 0.3; hero.hp = ST.maxHp * 0.9; Math.random = () => 0.99; allySkillTick(S1);")
    r = js(page, "[Math.round(F.hp / F.maxHp * 100), S1.a.st.heal > 0]")
    assert r[0] == 50 and r[1]                     # 30% + 20% (ур. 50) — самый раненый союзник
    run(page, "F.hp = F.maxHp; hero.hp = ST.maxHp * 0.5; Math.random = () => 0.01; allySkillTick(S1);")
    assert abs(js(page, "hero.hp / ST.maxHp") - min(1.0, 0.5 + 0.4 * js(page, "ST.healMul"))) < 0.01   # крит. лечение ×2
    run(page, "hero.hp = ST.maxHp; F.hp = F.maxHp;")
    assert js(page, "allySkillTick(S1)") == 0.5          # никто не ранен — короткая пауза


def test_fighter_mighty_breaks_defense_for_all(page):
    run(page, PREP + MK + "window.F = mk('fighter', 50); allySkillTick(F); allyAttack(F, B);")
    r = js(page, "[allyBreak(B), Math.round((B.aBrk.t - G.time) * 10) / 10]")
    assert abs(r[0] - 0.30) < 1e-9 and r[1] == 8
    d0 = js(page, "(() => { B.aBrk = null; const h = B.hp; Math.random = () => 0.5; dealDamage(B, 1e6, {noKb: true, noEva: true, noCrit: true}); return h - B.hp; })()")
    d1 = js(page, "(() => { B.aBrk = {v: 0.3, t: G.time + 5}; const h = B.hp; dealDamage(B, 1e6, {noKb: true, noEva: true, noCrit: true}); return h - B.hp; })()")
    assert d1 > d0                                     # героиня тоже бьёт сильнее


def test_fighter_extra_hit_passive(page):
    run(page, PREP + MK + "window.F = mk('fighter', 20, 5); F.a.guest = false; F.a.st = {f:0, dmg:0, heal:0}; Math.random = () => 0.01; window.n = 0; const o = allyDealDamage; allyDealDamage = (...a) => { n++; return o(...a); }; allyAttack(F, B); allyDealDamage = o;")
    assert js(page, "n") == 2


def test_hunter_stacks_clip_and_reload(page):
    run(page, PREP + MK + "window.H = mk('hunter', 30, 0);")
    assert js(page, "H.clip") == 10
    run(page, "for (let i = 0; i < 10; i++) allyAttack(H, B);")
    assert js(page, "[H.stk.n, H.rel > 1.99, H.clip]") == [5, True, 0]       # 10 выстрелов → перезарядка, стаки теряют половину
    run(page, "H.rel = 0.01; H.cd = 0; G.speed = 1; allyTick(0.02); G.speed = 0.0001;")
    assert js(page, "H.clip") >= 9                                    # перезарядилась (игровой цикл мог успеть выстрелить)
    run(page, "const m = makeWbMob(ZONESWB[1].mobs[0], hero.x + 100, hero.y); m.hp = m.maxHp = 1e15; G.enemies.push(m); allyAttack(H, m);")
    assert js(page, "H.stk.n") == 1                                   # смена цели — сброс
    run(page, "const L = mk('hunter', 50, 5), m2 = makeWbMob(ZONESWB[1].mobs[0], hero.x + 100, hero.y); m2.hp = m2.maxHp = 1e18; G.enemies.push(m2); window.mx = 0; for (let i = 0; i < 2000; i++) { allyAttack(L, m2); mx = Math.max(mx, L.stk.n); if (L.rel > 0) { L.rel = 0; L.clip = 50; } }")
    assert js(page, "mx") == 99                                   # обойма 50 доходит до 99 перед перезарядкой


def test_hunter_stack_bonus_damage(page):
    run(page, PREP + MK + "window.H = mk('hunter', 30, 3); H.a.guest = false; H.a.st = {f:0, dmg:0, heal:0}; Math.random = () => 0.5;")
    d0 = js(page, "(() => { const h = B.hp; allyAttack(H, B); return h - B.hp; })()")
    run(page, "H.stk.n = 20;")
    d1 = js(page, "(() => { const h = B.hp; allyAttack(H, B); return h - B.hp; })()")
    assert abs(d1 / d0 - 1.20) < 0.01


def test_seeker_repeats_missing_roles_in_order(page):
    run(page, PREP + MK + "window.K = mk('seeker', 50, 0); window.G2 = mk('guard', 10); K.tg = B; hero.hp = ST.maxHp * 0.5; const out = []; for (let i = 0; i < 3; i++) { allySkillTick(K); out.push(K.ic); } window.out = out;")
    assert js(page, "out") == ['🌸', '🔨', '🏹']                   # Стража на арене нет в списке, по очереди: Поддержка → Боец → Охотник
    assert js(page, "[!!B.aMark, Math.round(B.aMark.v * 100), allyBreak(B) > 0]") == [True, 12, True]   # сила 80% → метка +12%
    assert js(page, "allyHuntMul(B, 'katana') > 1.11 && allyHuntMul(B, 'pet') === 1") is True


def test_seeker_disables_zone_modifier(page):
    run(page, "runCmd('unlock3'); fixWb(); S.wb.force = true; G.speed = 0.0001; G.wbModsKey = wbDay().day; G.wbModsArr = ['noregen', 'noshield', 'fast', 'elite']; wbEnter();" + MK + "window.K = mk('seeker', 20, 5); Math.random = () => 0.01;"
        " hero.x = WB_ZONES[1].x; hero.y = WB_ZONES[1].y; G.wb.zi = -1; wbZoneTick(0.016);")
    r = js(page, "[G.wb.zi, wbModAt(1), wbMods()[1] !== null, G.wb.modOff[1]]")
    assert r[0] == 1 and r[1] is None and r[2] and r[3] == 1
    run(page, "G.wb.zi = -1; hero.x = WB_ZONES[0].x; hero.y = WB_ZONES[0].y; Math.random = () => 0.99; wbZoneTick(0.016);")
    assert js(page, "[G.wb.zi, wbModAt(0) === wbMods()[0]]") == [0, True]


def test_guard_passive_survives_lethal(page):
    run(page, PREP + MK + "window.A = mk('guard', 20, 5); Math.random = () => 0.01; allyHurt(A, A.maxHp * 5, B);")
    assert js(page, "[A.out, Math.round(A.hp / A.maxHp * 100)]") == [0, 50]
    run(page, "Math.random = () => 0.99; allyHurt(A, A.maxHp * 5, B);")
    assert js(page, "A.out > 19") is True


def test_live_fight_no_errors(page):
    run(page, PREP + MK + "mk('seeker', 40, 4); mk('support', 30, 2); G.speed = 1; G.god = true; hero.x = B.x - 200; hero.y = B.y;")
    page.wait_for_timeout(5000)
    assert page.errors == []
    assert js(page, "G.allies.every(al => isFinite(al.hp) && isFinite(al.x))") is True
