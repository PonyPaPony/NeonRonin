"""Мировой босс, этап 1 — шаг 1: константы локаций, арена 99, вход/выход через портал, вкладка портала."""

PREP = "runCmd('unlock3'); fixWb(); S.wb.force = true; refreshStats();"


def test_loc_constants(page):
    r = page.evaluate("[LOC_TOWER, LOC_WB, WB_UNLOCK_LOC, !!LOCS[LOC_WB], LOCS[LOC_TOWER].theme]")
    assert r == [4, 99, 3, True, 'tower']


def test_enter_exit_arena(page):
    page.evaluate(PREP + "travelTo(2); wbEnter();")
    r = page.evaluate("[S.loc, wbIn(), offMap(), WORLD.theme, !!G.wb, document.body.classList.contains('in-wb'), S.wb.fromLoc, zoneAt(hero.x)]")
    assert r == [99, True, True, 'wb', True, True, 2, 0]
    page.wait_for_timeout(400)
    page.evaluate("wbExit(false)")
    r = page.evaluate("[S.loc, wbIn(), WORLD.theme, G.wb, document.body.classList.contains('in-wb')]")
    assert r == [2, False, 'temple', None, False]


def test_arena_locked_and_not_saturday(page):
    page.evaluate("fixWb(); S.unlock3 = false; S.wb.force = true; wbEnter();")
    assert page.evaluate("S.loc") == 1
    page.evaluate("runCmd('unlock3'); S.wb.force = false; window.__sat = wbSaturday();")
    if not page.evaluate("window.__sat"):
        page.evaluate("wbEnter()")
        assert page.evaluate("S.loc") == 1


def test_portal_tab(page):
    page.evaluate(PREP + "openTravel(); G.travelTab = 'wb'; renderTravel();")
    html = page.evaluate("document.querySelector('#tv-cards').innerHTML")
    assert 'Мировой босс' in html and 'data-act="wbenter"' in html
    page.click('[data-act="wbenter"]')
    assert page.evaluate("S.loc") == 99
    page.evaluate("openTravel()")
    html = page.evaluate("document.querySelector('#tv-cards').innerHTML")
    assert 'data-act="wbexit"' in html and 'Башня демонов' not in html
    page.click('[data-act="wbexit"]')
    assert page.evaluate("S.loc") == 1


def test_reload_on_arena_goes_home(page):
    page.evaluate(PREP + "travelTo(3); wbEnter(); save();")
    assert page.evaluate("S.loc") == 99
    page.reload()
    page.wait_for_function("typeof S==='object' && typeof hero==='object'")
    r = page.evaluate("[S.loc, WORLD.theme, hero.x < CFG.BASE_X, !!S.wb.d]")
    assert r == [3, 'mountain', True, True]


def test_arena_world_runs_without_errors(page):
    page.evaluate(PREP + "wbEnter(); G.wbFloorCv = null;")
    page.wait_for_timeout(600)
    page.evaluate("hero.x = WB.CX - 300; hero.y = WB.CY;")
    page.wait_for_timeout(600)
    r = page.evaluate("[G.curZone, typeof G.wbFloorCv, G.enemies.filter(e => e.dummy).length, G.vWallOn]")
    assert r[0] == 1 and r[1] == 'object' and r[2] == 0 and not r[3]


def test_recall_and_stone_blocked(page):
    page.evaluate(PREP + "wbEnter(); hero.x = WB.CX; startRecall();")
    assert page.evaluate("G.recall") is None


def test_console_wboss_toggle(page):
    page.evaluate("fixWb(); runCmd('wboss'); window.__a = S.wb.force; runCmd('wboss'); window.__b = S.wb.force;")
    assert page.evaluate("[window.__a, window.__b]") == [True, False]
