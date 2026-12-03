"""Гильдия, этап 5: опыт (за призыв, победу, экспедиции), снаряжение за золото (+ редкие находки с 7-го уровня),
экспедиции (обычные 1–8 ч, особые за «Мировое влияние» → находки и шанс Искателя), влияние +1 за победу."""
from conftest import js, run, travel

PREP = "runCmd('unlock3'); runCmd('guild 3'); runCmd('adv hunter 2 10'); window.A = S.guild.adv[0];"


def test_normal_expedition_gives_xp_after_time(page):
    run(page, PREP + "window.need = advXpNeed(10); window.ok = expSend(A.id, 'n', 3); save();")
    assert js(page, "[ok, A.exp.kind, Math.round((A.exp.endTs - Date.now()) / 36e5), A.exp.xp === Math.round(9.2 * 0.12 * need)]") == [True, 'n', 8, True]
    assert js(page, "expSend(A.id, 'n', 0)") is False               # уже в экспедиции
    travel(page, 8.1 * 3600e3); page.reload(); page.wait_for_function("typeof S==='object' && S.guild"); page.wait_for_timeout(1300)
    r = js(page, "[S.guild.adv[0].exp, S.guild.adv[0].lvl > 10 || S.guild.adv[0].xp > 0]")
    assert r == [None, True]


def test_expedition_excluded_from_call_and_take(page):
    run(page, PREP + "runCmd('adv seeker 3 10'); const K = S.guild.adv[1]; S.guild.seeker = K.id; expSend(K.id, 'n', 0); expSend(A.id, 'n', 0); fixWb();")
    assert js(page, "[S.guild.seeker, wbCallCards().every(a => a.guest)]") == [None, True]


def test_special_expedition_costs_influence_gives_finds(page):
    run(page, PREP + "fixWb(); S.wb.infl = 2;")
    assert js(page, "expSend(A.id, 's', 1)") is False               # нужно 3 влияния
    run(page, "S.wb.infl = 5; Math.random = () => 0.01; expSend(A.id, 's', 2); A.exp.endTs = Date.now() - 1; const f0 = S.guild.finds; guildExpTick(); window.df = S.guild.finds - f0;")
    assert js(page, "[S.wb.infl, df, A.exp]") == [0, 5, None]
    page.wait_for_timeout(1700)
    assert js(page, "S.guild.adv.some(a => a.role === 'seeker' && a.rar >= 1)") is True     # шанс Искателя


def test_gear_costs_and_finds(page):
    run(page, PREP + "S.gold = 1e15; S.guild.finds = 0;")
    r = js(page, "[gearCost(A, 0).finds, (A.g[0] = 6, gearCost(A, 0).finds), (A.g[0] = 9, gearCost(A, 0).finds), gearCost(A, 0).gold > (A.g[0] = 1, gearCost(A, 0).gold) * 40]")
    assert r == [0, 1, 4, True]
    run(page, "A.g = [6, 1, 1];")
    assert js(page, "[gearCan(A, 0), gearUp(A.id, 0)]") == ['нужны находки', False]
    run(page, "S.guild.finds = 1; const g0 = S.gold; window.ok = gearUp(A.id, 0); window.paid = g0 - S.gold;")
    assert js(page, "[ok, A.g[0], S.guild.finds, paid > 0]") == [True, 7, 0, True]
    run(page, "A.g[1] = 10;")
    assert js(page, "gearCan(A, 1)") == 'максимум'


def test_gear_raises_damage_and_hp(page):
    r = js(page, "[advDps({lvl: 30, g: [10, 1, 1], role: 'hunter'}) / advDps({lvl: 30, g: [1, 1, 1], role: 'hunter'}), advHpK({lvl: 30, g: [1, 10, 1], role: 'hunter'}) / advHpK({lvl: 30, g: [1, 1, 1], role: 'hunter'}), advTal({g: [1, 1, 10]})]")
    assert abs(r[0] - 1.5) < 1e-9 and abs(r[1] - 1.72) < 1e-9 and abs(r[2] - 1.36) < 1e-9


def test_gear_button_needs_second_press(page):
    run(page, PREP + "S.gold = 1e15; openGuild();")
    page.click('#vl-guild [data-act=ggear] >> nth=0')
    assert js(page, "A.g[0]") == 1
    page.wait_for_timeout(350); page.click('#vl-guild [data-act=ggear] >> nth=0')
    assert js(page, "A.g[0]") == 2


def test_xp_for_call_and_kill(page):
    run(page, "runCmd('unlock3'); fixWb(); S.wb.force = true; for (let i = 0; i < 4; i++) wbDay().zt[i] = 999; G.speed = 0.0001; runCmd('guild 1'); runCmd('adv fighter 3 5'); window.A = S.guild.adv[0];"
        " wbEnter(); window.B = G.wb.boss; B.hp = B.maxHp * 0.81; dealDamage(B, B.maxHp * 0.5, {noKb: true, noEva: true, noCrit: true}); update(0.016);")
    k = js(page, "G.wb.call.cards.findIndex(a => a === A)")
    run(page, f"wbCallPick({k});")
    assert js(page, "A.xp === Math.round(0.5 * advXpNeed(5))") is True
    run(page, "const l0 = A.lvl, i0 = S.wb.infl, f0 = S.guild.finds; wbBossKilled(B); window.r = [A.lvl > l0 || A.xp > 0, S.wb.infl - i0, S.guild.finds - f0];")
    assert js(page, "r") == [True, 1, 1]


def test_board_tab_expeditions(page):
    run(page, PREP + "openBoard(); G.boardTab = 'exp'; renderBoard();")
    assert js(page, "document.querySelectorAll('#b-offers [data-act=expn]').length") == 4
    page.click('#b-offers [data-act=expn] >> nth=1')
    assert js(page, "[A.exp && A.exp.kind, Math.round((A.exp.endTs - Date.now()) / 36e5)]") == ['n', 2]
    assert 'вернётся через' in js(page, "document.querySelector('#b-offers').textContent")


def test_board_tab_hidden_without_guild(page):
    run(page, "openBoard();")
    assert 'data-tab="exp"' not in js(page, "document.querySelector('#b-tabs').innerHTML")


def test_expedition_saved_and_sanitized(page):
    run(page, PREP + "expSend(A.id, 'n', 1); save();")
    page.reload(); page.wait_for_function("typeof S==='object' && S.guild")
    assert js(page, "S.guild.adv[0].exp.kind") == 'n'
    run(page, "S.guild.adv[0].exp = {kind: 'x', endTs: 5}; fixGuild();")
    assert js(page, "S.guild.adv[0].exp") is None
    run(page, "S.guild.adv[0].exp = {kind: 'n', t: 9, endTs: Date.now() + 1e12, xp: -4}; fixGuild();")
    assert js(page, "[S.guild.adv[0].exp.t, S.guild.adv[0].exp.endTs - Date.now() <= 8 * 3600e3 + 100, S.guild.adv[0].exp.xp]") == [3, True, 0]
