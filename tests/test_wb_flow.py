"""Мировой босс — шаг 9: сквозной путь — 4 зоны → босс просыпается → бой авто-охотой с порогами → победа → награды;
перезагрузка посреди боя сохраняет отнятое HP и пройденные зоны."""
from conftest import js, run


def test_full_flow(page):
    run(page, "runCmd('unlock3'); runCmd('god_weapon'); runCmd('god_armor'); runCmd('god'); fixWb(); S.wb.force = true; WB.ZONE_T = 2; runCmd('wbhp 3000000'); wbEnter();")
    for i in range(4):
        run(page, f"hero.x = WB_ZONES[{i}].x; hero.y = WB_ZONES[{i}].y;")
        page.wait_for_function(f"wbZoneDone({i})", timeout=8000)
    assert js(page, "[wbZonesLeft(), G.wb.boss.state !== 'sleep', S.wb.tears]") == [0, True, 4]
    run(page, "hero.x = WB.CX - 250; hero.y = WB.CY; SET.autoBoss = true; toggleAuto(true); G.speed = 3;")
    page.wait_for_function("wbDay().killed", timeout=60000, polling=200)
    r = js(page, "[wbDay().th, wbDay().ph, S.wb.frM, S.wb.frA >= 1, S.wb.tears, G.wb.boss]")
    assert r[0] == 10 and r[1] == 15 and r[2] == 15 and r[3] and r[4] == 8 and r[5] is None


def test_reload_mid_fight_keeps_progress(page):
    run(page, "runCmd('unlock3'); fixWb(); S.wb.force = true; for (let i = 0; i < 4; i++) wbDay().zt[i] = 999; wbEnter(); const B = G.wb.boss; wbDay().ph = 1; B.hp = B.maxHp * 0.7; update(0.016); wbSaveHp(); save();")
    page.reload(); page.wait_for_function("typeof S==='object' && typeof hero==='object'")
    assert js(page, "S.loc") == 1
    run(page, "wbEnter();")
    r = js(page, "[Math.round(G.wb.boss.hp / G.wb.boss.maxHp * 100), G.wb.boss.state !== 'sleep', wbZonesLeft(), S.wb.frM]")
    assert r == [70, True, 0, 3]
