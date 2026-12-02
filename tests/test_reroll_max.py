"""02.12: «Реролл» чары блокируется, когда бросок уже максимальный для её тира (лучший множитель × бонус горна)
и тир не ниже предельного тира горна. Полная замена чары работает как раньше. То же в Демонической кузнице Башни."""
from conftest import js, run

SETUP = ("S.forge = 9; S.w.rank = 4; fixSlots(); S.gold = 1e15; S.souls = 1e9; G.speed = 0.0001;"
         "S.w.ench[0] = { id: 'crit', t: 5, v: enchMaxV('crit', 5), v2: 100 }; refreshStats(); openForge(); G.forgeTab = 'w'; renderForge();")
BTN = "document.querySelector('#forge [data-act=\"reroll\"][data-item=\"w\"][data-slot=\"0\"]') || document.querySelector('#forge button[data-act=\"reroll\"][disabled]')"


def test_max_roll_blocks_reroll(page):
    run(page, SETUP)
    r = js(page, f"(() => {{ const b = {BTN}; return [!!b, b && b.disabled, b && b.textContent.includes('Уже максимальное значение'), enchMaxed(S.w.ench[0])]; }})()")
    assert r == [True, True, True, True]
    g0 = js(page, "S.gold")
    r = js(page, "(() => { const e0 = JSON.stringify(S.w.ench[0]); forgeAction('reroll', 'w', 0); forgeAction('reroll', 'w', 0); return [JSON.stringify(S.w.ench[0]) === e0, S.gold]; })()")
    assert r == [True, g0]                                                                          # двойное нажатие на подлаге — ни ресурсов, ни потери чары


def test_not_max_allows_reroll(page):
    run(page, SETUP + "S.w.ench[0].v = round1(enchMaxV('crit', 5) - 0.3); renderForge();")
    assert js(page, "enchMaxed(S.w.ench[0])") is False
    g0 = js(page, "S.gold")
    run(page, "forgeAction('reroll', 'w', 0);")
    assert js(page, "S.gold") < g0
    run(page, SETUP + "S.w.ench[0] = { id: 'crit', t: 4, v: enchMaxV('crit', 4), v2: 70 }; renderForge();")
    assert js(page, "enchMaxed(S.w.ench[0])") is False                                              # тир ниже предельного горна — реролл может поднять тир


def test_replace_still_works_on_max(page):
    run(page, SETUP)
    r = js(page, "(() => { const sel = document.getElementById('sel-w-0'); sel.value = sel.options[0].value; const id = sel.value; forgeAction('replace', 'w', 0); return [S.w.ench[0].id === id, id !== 'crit']; })()")
    assert r == [True, True]


def test_forge_upgrade_unblocks(page):
    run(page, SETUP + "S.forge = 10;")
    assert js(page, "enchMaxed(S.w.ench[0])") is False                                              # горн вырос — лучший бросок выше


def test_tower_forge_blocks_too(page):
    run(page, "runCmd('unlock3'); travelTo(3); runCmd('tower'); towerEnter(1, 1); G.god = true;" + SETUP)
    assert js(page, "[towerIn(), enchMaxed(S.w.ench[0])]") == [True, True]
    g0 = js(page, "S.gold")
    run(page, "forgeAction('reroll', 'w', 0);")
    assert js(page, "S.gold") == g0
