"""Мировой босс — шаг 5: награды — мистические фрагменты за каждые 10%, за убийство +5, древние 1 (+30% второй),
«Слёзы мастера» (1 за зону, 4 за убийство), окно наград, обмен 70 фрагментов."""
from conftest import js, run

PREP = ("runCmd('unlock3'); fixWb(); S.wb.force = true; for (let i = 0; i < 4; i++) wbDay().zt[i] = 999; wbEnter(); G.speed = 0.0001; G.god = true;"
        " window.B = G.wb.boss; hero.x = WB.CX - 250; hero.y = WB.CY;")


def test_zone_gives_tear(page):
    run(page, "runCmd('unlock3'); fixWb(); S.wb.force = true; wbEnter(); G.god = true; hero.x = WB_ZONES[0].x; hero.y = WB_ZONES[0].y; update(0.016); wbDay().zt[0] = wbZoneNeed() - 0.01; update(0.05);")
    assert js(page, "[S.wb.tears, wbZoneDone(0)]") == [1, True]


def test_fragment_each_10_percent(page):
    run(page, PREP + "wbDay().ph = 15; B.hp = B.maxHp * 0.71; update(0.016);")
    assert js(page, "[wbDay().th, S.wb.frM]") == [2, 2]
    run(page, "update(0.016);")
    assert js(page, "S.wb.frM") == 2                                             # без повторной выдачи
    run(page, "save(); wbExit(false); wbEnter(); window.B = G.wb.boss; update(0.016);")
    assert js(page, "[S.wb.frM, Math.round(B.hp / B.maxHp * 100)]") == [2, 71]   # полоска дня сохранилась, фрагменты не задвоились


def test_kill_rewards_and_window(page):
    run(page, PREP + "wbDay().ph = 15; B.hp = B.maxHp * 0.05; update(0.016); Math.random = () => 0.1;")
    assert js(page, "S.wb.frM") == 9
    run(page, "dealDamage(B, B.maxHp, {noKb: true, noEva: true, noCrit: true});")
    r = js(page, "[B.dead, wbDay().killed, wbDay().th, S.wb.frM, S.wb.frA, S.wb.tears, G.wb.boss]")
    assert r == [True, True, 10, 15, 2, 4, None]                                 # 10 за пороги + 5 за убийство; 0,1 < 30% — второй древний
    page.wait_for_timeout(1800)
    assert 'Награды Мирового босса' in js(page, "document.querySelector('#vl-say').innerText")


def test_second_ancient_is_chance(page):
    run(page, PREP + "wbDay().ph = 15; B.hp = 10; Math.random = () => 0.9; dealDamage(B, 1e9, {noKb: true, noEva: true, noCrit: true});")
    assert js(page, "S.wb.frA") == 1


def test_killed_boss_not_respawned_today(page):
    run(page, PREP + "wbDay().ph = 15; B.hp = 10; dealDamage(B, 1e9, {noKb: true, noEva: true, noCrit: true}); wbExit(false); wbEnter();")
    assert js(page, "[G.wb.boss, G.enemies.some(e => e.wbBoss && !e.dead)]") == [None, False]


def test_exchange_needs_70(page):
    run(page, "runCmd('unlock3'); fixWb(); S.wb.force = true; S.wb.frM = 69; openTravel(); G.travelTab = 'wb'; renderTravel();")
    assert js(page, "document.querySelector('[data-act=wbswap]').disabled") is True
    assert js(page, "wbExchange()") is False
