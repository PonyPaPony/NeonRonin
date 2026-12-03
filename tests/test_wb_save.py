"""Мировой босс — шаг 2: сохранение S.wb (день, отнятое HP, зоны, пороги, фрагменты, «Слёзы мастера»), миграция."""
from conftest import js, run, load_save, travel


def test_new_save_has_wb(page):
    r = page.evaluate("[typeof S.wb, S.wb.frM, S.wb.frA, S.wb.tears, S.wb.force, S.wb.d === undefined || S.wb.d === null]")
    assert r == ['object', 0, 0, 0, False, True]


def test_day_progress_resets_next_saturday(page):
    page.evaluate("fixWb(); const D = wbDay(); D.lost = 5e9; D.zt = [999, 10, 0, 0]; D.th = 2; D.ph = 1; S.wb.frM = 7; S.wb.tears = 3; save();")
    page.reload(); page.wait_for_function("typeof S==='object' && typeof hero==='object'")
    r = page.evaluate("[wbDay().lost, wbDay().zt[0], wbDay().th, wbDay().ph, S.wb.frM, S.wb.tears]")
    assert r == [5e9, 999, 2, 1, 7, 3]
    travel(page, 7 * 864e5)
    r = page.evaluate("[wbDay().lost, wbDay().zt.join(), wbDay().th, wbDay().ph, wbDay().killed, S.wb.frM, S.wb.tears]")
    assert r == [0, '0,0,0,0', 0, 0, False, 7, 3]   # прогресс дня — заново, фрагменты и слёзы — навсегда


def test_garbage_is_sanitized(page):
    page.evaluate("""S.wb = { force: 'x', fromLoc: 99, frM: -5, frA: 'abc', tears: 2.7, pool: 5,
        d: { day: '2026-01-01', lost: -1e20, zt: [1, 'a'], th: 77, ph: 255, killed: 1 } }; fixWb();""")
    r = page.evaluate("[S.wb.force, S.wb.fromLoc, S.wb.frM, S.wb.frA, S.wb.tears, typeof S.wb.pool, S.wb.d.lost, S.wb.d.zt.join(), S.wb.d.th, S.wb.d.ph, S.wb.d.killed]")
    assert r == [True, 1, 0, 0, 2, 'object', 0, '0,0,0,0', 10, 15, True]
    page.evaluate("S.wb.d = 'oops'; fixWb();")
    assert page.evaluate("S.wb.d") is None
    page.evaluate("S.wb = null; fixWb();")
    assert page.evaluate("typeof S.wb") == 'object'


def test_v6_save_loads_with_wb(page, V6):
    load_save(page, V6)
    r = js(page, "[typeof S.wb, S.wb.frM, S.wb.tears, S.loc]")
    assert r[0] == 'object' and r[1] == 0 and r[2] == 0 and r[3] in (1, 2, 3)


def test_lost_hp_capped_by_max(page):
    page.evaluate("fixWb(); wbDay().lost = 1e15; fixWb();")
    assert page.evaluate("wbDay().lost") == page.evaluate("wbMaxHp()")


def test_console_wbreset(page):
    page.evaluate("runCmd('unlock3'); fixWb(); S.wb.force = true; const D = wbDay(); D.killed = true; D.lost = wbMaxHp(); D.zt = [999, 999, 999, 999]; D.th = 10; D.ph = 15; S.wb.frM = 20; S.wb.tears = 5; wbEnter();")
    assert page.evaluate("G.wb.boss") is None
    page.evaluate("runCmd('wbreset');")
    r = page.evaluate("[wbDay().killed, wbDay().lost, wbDay().zt.join(), wbDay().th, wbDay().ph, S.wb.frM, S.wb.tears, !!G.wb.boss, G.wb.boss && G.wb.boss.state, G.wb.boss && G.wb.boss.hp === G.wb.boss.maxHp]")
    assert r == [False, 0, '0,0,0,0', 0, 0, 20, 5, True, 'sleep', True]
    page.evaluate("S.wb.pool = { byakko: 1 }; S.wb.anc = ['ancBoss']; runCmd('wbreset all');")
    r = page.evaluate("[S.wb.frM, S.wb.frA, S.wb.tears, Object.keys(S.wb.pool).length, S.wb.anc.length, G.enemies.filter(e => e.wbBoss && !e.dead).length]")
    assert r == [0, 0, 0, 0, 0, 1]
