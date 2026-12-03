"""Мировой босс (03.12, по замеру PonyPaPony): мобы зоны появляются у края зоны, авто-охота не уводит из зоны,
статистика урона и времени боя за заход и за день, реальное время зон."""
from conftest import js, run

PREP = "runCmd('unlock3'); fixWb(); S.wb.force = true; wbEnter(); G.god = true; G.speed = 0.0001;"
FIGHT = ("runCmd('unlock3'); fixWb(); S.wb.force = true; for (let i = 0; i < 4; i++) wbDay().zt[i] = 999; wbEnter(); G.speed = 0.0001; G.god = true;"
         " window.B = G.wb.boss; hero.x = WB.CX - 250; hero.y = WB.CY;")


def test_mobs_spawn_at_zone_edge(page):
    run(page, PREP + "hero.x = WB_ZONES[0].x + 150; hero.y = WB_ZONES[0].y; update(0.016);")
    d = js(page, "(() => { const r = []; for (let i = 0; i < 40; i++) { const p = wbSpawnPoint(); r.push(dist(p.x, p.y, WB_ZONES[0].x, WB_ZONES[0].y)); } return [Math.min(...r), Math.max(...r)]; })()")
    assert d[0] >= 200 * 0.8 + 50 and d[1] <= 200 + 260 + 1


def test_auto_hunt_leash_keeps_in_zone(page):
    run(page, PREP + "hero.x = WB_ZONES[1].x; hero.y = WB_ZONES[1].y; update(0.016);")
    r = js(page, "(() => { const Z = WB_ZONES[1]; hero.x = Z.x + 190; hero.y = Z.y; const c = wbZoneLeash(hero, { x: 1, y: 0, mag: 1 }); const c2 = wbZoneLeash(hero, null); hero.x = Z.x; const c3 = wbZoneLeash(hero, { x: 1, y: 0, mag: 1 }); return [c.x <= 0.01, c2.x < 0, c3.x]; })()")
    assert r == [True, True, 1]                                                      # у края — не наружу; в центре — как было


def test_auto_hunt_stays_in_zone_live(page):
    run(page, PREP + "G.speed = 1; G.god = true; hero.x = WB_ZONES[2].x; hero.y = WB_ZONES[2].y; update(0.016); toggleAuto(true);")
    page.wait_for_timeout(6000)
    r = js(page, "[G.wb.zi, G.enemies.filter(e => e.wb && !e.dead).length > 0, Math.round(dist(hero.x, hero.y, WB_ZONES[2].x, WB_ZONES[2].y))]")
    assert r[0] == 2 and r[1] and r[2] < 215


def test_damage_and_fight_time_stats(page):
    run(page, FIGHT)
    run(page, "dealDamage(B, 1e6, {noKb: true, noEva: true, noCrit: true}); for (let i = 0; i < 10; i++) wbStatTick(0.5);")
    r = js(page, "[G.wb.st.dmg > 0, G.wb.st.dmg === wbDay().dmg, Math.round(G.wb.st.ft * 10) / 10, Math.round(wbDay().ft * 10) / 10]")
    assert r[0] and r[1] and r[2] == 5 and r[3] == 5
    run(page, "hero.x = 600; wbStatTick(1);")
    assert js(page, "Math.round(G.wb.st.ft * 10) / 10") == 5                                               # в холле время боя не идёт
    run(page, "const d0 = wbDay().dmg; wbDay().ph = 0; B.hp = B.maxHp * 0.81; dealDamage(B, B.maxHp, {noKb: true, noEva: true, noCrit: true}); window.__dd = wbDay().dmg - d0;")
    assert abs(js(page, "window.__dd / B.maxHp") - 0.01) < 1e-6                     # засчитан только кусок до порога


def test_zone_wall_time(page):
    run(page, PREP + "hero.x = WB_ZONES[3].x; hero.y = WB_ZONES[3].y; update(0.016); hero.x = WB.CX; for (let i = 0; i < 4; i++) wbStatTick(1);")
    assert js(page, "Math.round(wbDay().zw[3] * 10) / 10") == 4                                            # реальное время зоны — и вне круга тоже


def test_stats_saved_and_old_day_fixed(page):
    run(page, "fixWb(); S.wb.d = { day: kyivDay(), lost: 0, zt: [0, 0, 0, 0], th: 0, ph: 0, killed: false }; fixWb();")
    assert js(page, "[wbDay().dmg, wbDay().ft, wbDay().zw.join()]") == [0, 0, '0,0,0,0']
    run(page, "wbDay().dmg = 5e9; wbDay().ft = 120; wbDay().zw = [200, 1, 'x', -5]; fixWb();")
    assert js(page, "[wbDay().dmg, wbDay().ft, wbDay().zw.join()]") == [5e9, 120, '200,1,0,0']


def test_ancient_icon_safe(page):
    assert js(page, "Object.keys(ENCH).filter(k => ENCH[k].anc).every(k => ENCH[k].icon === '🏺')") is True
