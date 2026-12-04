"""Мировой босс — шаг 3: фаза 1 — четыре зоны с таймером, волны мобов (лимит на экране), выход 10 с → откат на половину,
модификаторы зон из пула (4 в неделю), слои защиты — босс неуязвим, пока не пройдены все зоны; FPS толпы на арене."""
import pytest
from conftest import js, run, _open

FIXMODS = "G.wbModsKey = wbDay().day; G.wbModsArr = ['noregen', 'noshield', 'fast', 'elite'];"   # обычные модификаторы (без хаоса и призрака)
PREP = "runCmd('unlock3'); fixWb(); S.wb.force = true; " + FIXMODS + " wbEnter(); G.god = true;"


def to_zone(page, i):
    run(page, f"hero.x = WB_ZONES[{i}].x; hero.y = WB_ZONES[{i}].y;")


def test_zone_enter_and_timer(page):
    run(page, PREP); to_zone(page, 0)
    run(page, "update(0.016); update(1.0);")
    r = js(page, "[G.wb.zi, wbDay().zt[0] > 0.9, wbZonesLeft()]")
    assert r == [0, True, 4]


def test_zone_complete_removes_layer_and_clears_mobs(page):
    run(page, PREP); to_zone(page, 1)
    run(page, "update(0.016); wbDay().zt[1] = wbZoneNeed() - 0.5; for (let i = 0; i < 20; i++) update(0.05);")
    r = js(page, "[wbZoneDone(1), G.wb.zi, wbZonesLeft(), G.enemies.filter(e => e.wb && !e.dead).length, G.wb.boss.state]")
    assert r == [True, -1, 3, 0, 'sleep']


def test_leave_zone_halves_timer_after_10s(page):
    run(page, PREP); to_zone(page, 2)
    run(page, "update(0.016); wbDay().zt[2] = 100; hero.x = WB.CX; hero.y = WB.CY + 600;")
    run(page, "for (let i = 0; i < 9; i++) update(1);")
    assert js(page, "[G.wb.zi, Math.round(wbDay().zt[2])]") == [2, 100]     # 9 с — ещё можно вернуться
    run(page, "update(1.1);")
    assert js(page, "[G.wb.zi, wbDay().zt[2]]") == [-1, 50]


def test_return_within_10s_keeps_timer(page):
    run(page, PREP); to_zone(page, 3)
    run(page, "update(0.016); wbDay().zt[3] = 80; hero.x = WB.CX; for (let i = 0; i < 6; i++) update(1);")
    to_zone(page, 3)
    run(page, "update(0.1);")
    assert js(page, "[G.wb.zi, G.wb.outT, wbDay().zt[3] >= 80]") == [3, 0, True]


def test_boss_invulnerable_until_all_zones(page):
    run(page, PREP)
    r = js(page, "(() => { const b = G.wb.boss, h0 = b.hp; dealDamage(b, 1e9, {noKb: true, noEva: true}); elemDmg(b, 'fire', 1e9, 'fire'); return [b.hp === h0, b.state]; })()")
    assert r == [True, 'sleep']
    run(page, "for (let i = 0; i < 4; i++) wbDay().zt[i] = wbZoneNeed() - (i ? 0 : 0.01);")
    to_zone(page, 0)
    run(page, "update(0.016); update(0.1);")
    r = js(page, "(() => { const b = G.wb.boss, h0 = b.hp; dealDamage(b, 1e9, {noKb: true, noEva: true, noCrit: true}); return [wbZonesLeft(), b.state !== 'sleep', b.hp < h0]; })()")
    assert r == [0, True, True]


def test_mob_waves_grow_and_capped(page):
    run(page, PREP); to_zone(page, 0)
    run(page, "update(0.016); G.speed = 0.0001;")
    run(page, "for (let i = 0; i < 60; i++) wbSpawns(0.35);")
    n0 = js(page, "G.enemies.filter(e => e.wb && !e.dead).length")
    assert n0 == 8
    run(page, "wbDay().zt[0] = 140; for (let i = 0; i < 200; i++) wbSpawns(0.35);")
    assert js(page, "G.enemies.filter(e => e.wb && !e.dead).length") == 24      # 140 с: 8 + 4 × 4
    run(page, "WB.ZONE_T = 600; wbDay().zt[0] = 400; for (let i = 0; i < 200; i++) wbSpawns(0.35);")   # длинная зона (угроза 40+)
    assert js(page, "G.enemies.filter(e => e.wb && !e.dead).length") == js(page, "WB.MOB_CAP")   # предел на экране


def test_mobs_stronger_each_minute(page):
    run(page, PREP); to_zone(page, 0)
    run(page, "update(0.016);")
    r = js(page, "(() => { wbDay().zt[0] = 10; const a = makeWbMob('bruiser', 0, 0, false); wbDay().zt[0] = 130; const b = makeWbMob('bruiser', 0, 0, false); return [b.maxHp / a.maxHp, b.dmg / a.dmg]; })()")
    assert abs(r[0] / 1.5 - 1) < 0.25 and abs(r[1] / 1.5 - 1) < 0.01   # здоровье с разбросом элиты нет — ×1,5 за 2 минуты


def test_week_mods_pool(page):
    run(page, "fixWb();")
    r = js(page, "(() => { const a = wbMods().slice(); G.wbModsKey = null; const b = wbMods().slice(); return [a.length, new Set(a).size, a.join() === b.join(), a.every(id => WB_MODS[id])]; })()")
    assert r == [4, 4, True, True]


def test_mod_noregen_and_noshield(page):
    run(page, PREP)
    run(page, "G.wbModsKey = wbDay().day; G.wbModsArr = ['noregen', 'noshield', 'fast', 'elite'];")
    to_zone(page, 1)
    run(page, "update(0.016); hero.shield = 50; update(0.016);")
    assert js(page, "hero.shield") == 0
    run(page, "G.wb.zi = -1; hero.x = WB_ZONES[0].x; hero.y = WB_ZONES[0].y;")   # одним вызовом: иначе цикл игры снова войдёт в зону 1
    run(page, "update(0.016); wbClearMobs(); G.wb.spawnT = 99; ST.vamp = 0; G.god = false; hero.hp = ST.maxHp * 0.5; hero.lastHurt = 99; const h0 = hero.hp; update(0.016); update(1); window.__d = hero.hp - h0;")
    assert js(page, "window.__d") <= 0.001


def test_mod_fast_and_elite(page):
    run(page, PREP)
    run(page, "G.wbModsKey = wbDay().day; G.wbModsArr = ['fast', 'elite', 'noregen', 'noshield'];")
    to_zone(page, 0)
    run(page, "update(0.016);")
    r = js(page, "(() => { const a = makeWbMob('bruiser', 0, 0, false); G.wb.zi = 2; wbActSync(); const b = makeWbMob('bruiser', 0, 0, false); G.wb.zi = 0; wbActSync(); return a.speed / b.speed; })()")
    assert abs(r - 1.3) < 0.01
    run(page, "G.wb.zi = 1; wbActSync(); G.wb.eliteT = 0.01; G.speed = 0.0001; wbSpawns(0.05);")
    assert js(page, "G.enemies.some(e => e.wb && e.elite && e.bigS === 1.2)") is True


def test_sleeping_boss_not_auto_target(page):
    run(page, PREP + "SET.autoBoss = true; hero.x = WB.CX - 200; hero.y = WB.CY; toggleAuto(true); for (let i = 0; i < 10; i++) update(0.05);")
    assert js(page, "G.autoTarget === G.wb.boss") is False


def _fps(browser, url):
    ctx, p = _open(browser, url); cdp = ctx.new_cdp_session(p); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
    p.evaluate("() => { runCmd('unlock3'); runCmd('god'); runCmd('rank_weapon 12'); fixWb(); S.wb.force = true; wbEnter(); GFX.mode = 'high'; GFX.level = 2;"
               " hero.x = WB_ZONES[0].x; hero.y = WB_ZONES[0].y; update(0.016); wbDay().zt[0] = 140; G.wbTestHold = 1; }")
    p.wait_for_timeout(4000)
    r = p.evaluate("() => new Promise(r => { let n = 0; const t0 = performance.now(); const k = () => { n++; if (performance.now() - t0 < 4000) requestAnimationFrame(k); else r([n / ((performance.now() - t0) / 1000), G.enemies.filter(e => e.wb && !e.dead).length]); }; requestAnimationFrame(k); })")
    ctx.close(); return r


def test_arena_crowd_fps(browser, srv):
    fps, n = _fps(browser, srv)
    print('arena crowd fps', fps, 'mobs', n)
    assert n <= 40 and fps > 8
