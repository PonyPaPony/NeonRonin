"""02.12: после зачистки 100-го этажа — портал «↩ 91-й этаж» (12 с). Вошла — заход продолжается с 91-го без смерти;
таймер, модификаторы и стаки «Счётчика душ» Тётина сохраняются. Не вошла — 100-й повторяется."""
from conftest import js, run, frames

ENTER = ("runCmd('unlock3'); travelTo(3); runCmd('tower'); runCmd('twcp 91'); towerEnter(91, 1); runCmd('twfloor 100'); G.god = true; G.speed = 0.0001;"
         "for (const e of G.enemies) e.dead = true; G.enemies.length = 0; G.tw.boss = null; G.tw.bossPending = false;"
         "hero.x = TW.AX0 + 200; hero.y = TW.CY;")
CLEAR = "towerUpdate(0.016); G.tw.clearT = 0; towerUpdate(0.016);"


def test_portal_opens_after_100(page):
    run(page, ENTER)
    assert js(page, "G.tw.floor") == 100
    run(page, CLEAR)
    assert js(page, "[G.tw.state, G.tw.floor, Math.round(G.tw.topT)]") == ['top', 100, 12]
    frames(page, 3)                                                                                   # портал рисуется без ошибок


def test_enter_portal_returns_to_91_keeping_run(page):
    run(page, ENTER + "G.chSouls = 17; window.__end = S.tower.run.endTs; window.__mods = S.tower.run.mods.length;")
    run(page, CLEAR + "hero.x = TW_BACK.x; hero.y = TW_BACK.y; towerUpdate(0.016);")
    r = js(page, "[G.tw.floor, G.tw.state, S.tower.run.endTs === __end, S.tower.run.mods.length - __mods, G.chSouls, hero.dead, towerIn()]")
    assert r == [91, 'fight', True, 1, 17, False, True]                                                # модификатор за 100-й — как и при повторе


def test_no_portal_repeats_100(page):
    run(page, ENTER)
    run(page, CLEAR + "G.tw.topT = 0.01; towerUpdate(0.05);")
    assert js(page, "[G.tw.floor, G.tw.state]") == [100, 'fight']


def test_floor_90_not_affected(page):
    run(page, ENTER + "runCmd('twfloor 90'); for (const e of G.enemies) e.dead = true; G.enemies.length = 0; G.tw.boss = null; G.tw.bossPending = false;")
    run(page, CLEAR)
    assert js(page, "[G.tw.floor, G.tw.state]") == [91, 'fight']
