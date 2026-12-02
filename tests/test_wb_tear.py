"""Мировой босс — шаг 6: «Слеза мастера» в кузнице — галочка, следующий бросок чары (вставка/замена/реролл) максимальный,
слеза тратится, без слёз галочки нет, в Башне не работает, реролл максимальной чары остаётся заблокированным."""
from conftest import js, run

PREP = "fixWb(); S.w.rank = 4; S.forge = 9; S.gold = 1e15; S.souls = 1e9; S.jade = 1e9; S.w.ench = [null, null, null, null]; refreshStats(); G.forgeTab = 'w'; openForge();"


def test_no_tears_no_checkbox(page):
    run(page, PREP)
    assert js(page, "!!document.querySelector('#forge .wb-tear')") is False


def test_tear_insert_is_max(page):
    run(page, PREP + "S.wb.tears = 2; renderForge();")
    page.click('#forge .wb-tear')
    assert js(page, "G.tearOn") is True
    run(page, "document.getElementById('sel-w-0').value = 'crit'; forgeAction('insert', 'w', 0);")
    r = js(page, "[S.w.ench[0].t, S.w.ench[0].v === enchMaxV('crit', S.w.ench[0].t), enchMaxed(S.w.ench[0]), S.wb.tears, G.tearOn]")
    assert r == [5, True, True, 1, False]
    run(page, "document.getElementById('sel-w-1').value = 'crit2' in ENCH ? 'crit2' : document.getElementById('sel-w-1').value; forgeAction('insert', 'w', 1);")
    assert js(page, "S.wb.tears") == 1                                            # без галочки слеза не тратится


def test_tear_replace_and_reroll(page):
    run(page, PREP + "S.wb.tears = 3; S.w.ench[0] = { id: 'crit', t: 1, v: 1 }; renderForge();")
    run(page, "G.tearOn = true; forgeAction('reroll', 'w', 0);")
    assert js(page, "[enchMaxed(S.w.ench[0]), S.wb.tears]") == [True, 2]
    run(page, "renderForge();")
    assert js(page, "document.querySelector('#forge [data-act=reroll]').disabled") is True   # блок реролла на максимуме
    run(page, "G.tearOn = true; const sel = document.getElementById('sel-w-0'); window.__id = sel.value; forgeAction('replace', 'w', 0);")
    assert js(page, "[S.w.ench[0].id === window.__id, enchMaxed(S.w.ench[0]), S.wb.tears]") == [True, True, 1]


def test_tear_not_in_tower(page):
    run(page, "runCmd('unlock3'); runCmd('tower'); fixWb(); S.wb.tears = 2; towerEnter(1, 1); G.tearOn = true;")
    assert js(page, "[wbTearCan(), wbTearRoll('crit'), S.wb.tears]") == [False, None, 2]
