"""Новые модификаторы зон Мирового босса (идеи PonyPaPony 04.12): «Без уклонения», «Без критов», «Тяжёлый клинок» (−30% скорости атаки),
«Хаотическая зона» (новый случайный модификатор раз в 30 с, закрывает и ещё одну зону), «Зона-призрак» (закрывает две зоны, действует и
модификатор второй, время ×2); 4 разведданных — модификатор одной обычной зоны снят заранее."""
from conftest import js, run


def setup(page, mods):
    run(page, "runCmd('unlock3'); fixWb(); S.wb.force = true; G.god = true; runCmd('wbthreat 0'); runCmd('intel 0');"
              f"G.wbModsKey = wbDay().day; G.wbModsArr = {mods!r}; wbEnter(); G.speed = 0.0001;")


def enter(page, i):
    run(page, f"hero.x = WB_ZONES[{i}].x; hero.y = WB_ZONES[{i}].y; G.wb.zi = -1; wbZoneTick(0.016);")


def test_week_has_at_most_one_special(page):
    run(page, "runCmd('unlock3'); fixWb();")
    r = js(page, """(() => { const out = []; for (let d = 1; d <= 60; d++) { G.wbModsKey = null; S.wb.d = wbNewDay('2027-01-' + String(d).padStart(2, '0')); const m = wbMods(); out.push([m.length, new Set(m).size, m.filter(x => WB_MODS[x].special).length]); } return out; })()""")
    assert all(a == 4 and b == 4 and c <= 1 for a, b, c in r)
    assert any(c == 1 for _, _, c in r)                                # особые иногда выпадают


def test_noeva_nocrit_slowatk_stats(page):
    setup(page, ['noeva', 'nocrit', 'slowatk', 'fast'])
    run(page, "window.cd0 = ST.atkCd; window.raw0 = ST.atkRaw; ST.dodge = 0.3;")
    enter(page, 0)
    assert js(page, "[ST.dodge, runeDodge()]") == [0, 0]
    enter(page, 1)
    run(page, "window.e = makeWbMob('bruiser', hero.x + 30, hero.y, false); G.enemies.push(e); window.c = 0; for (let k = 0; k < 40; k++) { const t = G.texts.length; dealDamage(e, 10, {noKb: true, noEva: true, crit: true}); } ")
    assert js(page, "ST.critChance") == 0
    assert js(page, "G.texts.some(t => /КРИТ/i.test(t.text || ''))") is False
    enter(page, 2)
    r = js(page, "[ST.atkCd / cd0, ST.atkRaw / raw0]")
    assert abs(r[1] - 1 / 0.7) < 1e-6
    run(page, "G.wb.zi = -1; hero.x = WB.CX; hero.y = WB.CY + 700; G.wb.outT = 0; wbActSync();")
    assert abs(js(page, "ST.atkRaw / raw0") - 1) < 1e-6                # вне зоны — как было


def test_ghost_links_second_zone_double_time_and_closes_two(page):
    setup(page, ['ghost', 'noregen', 'fast', 'elite'])
    enter(page, 0)
    r = js(page, "[wbLink(0), wbNeedAt(0) / wbZoneNeed(), wbModOn('noregen'), wbModOn('fast'), wbDay().link[0]]")
    assert r == [1, 2, True, False, 1]
    run(page, "const t0 = S.wb.tears; wbDay().zt[0] = wbNeedAt(0) - 0.01; G.wb.outT = 0; wbZoneTick(0.05); window.dt = S.wb.tears - t0;")
    assert js(page, "[wbZoneDone(0), wbZoneDone(1), wbZonesLeft(), dt, G.wbAct && Object.keys(G.wbAct).length]") == [True, True, 2, 2, 0]


def test_chaos_rotates_and_closes_another(page):
    setup(page, ['noshield', 'chaos', 'fast', 'elite'])
    enter(page, 1)
    run(page, "G.wb.outT = 0; wbZoneTick(0.016);")
    a = js(page, "G.wb.chaosId")
    assert a in js(page, "WB_CHAOS") and js(page, f"wbModOn('{a}')") is True
    assert js(page, "wbNeedAt(1) === wbZoneNeed()") is True              # время обычное
    run(page, "G.wb.chaosT = 0.001; wbZoneTick(0.016);")
    assert js(page, "G.wb.chaosId") != a
    run(page, "wbDay().zt[1] = wbNeedAt(1) - 0.01; wbZoneTick(0.05);")
    assert js(page, "[wbZoneDone(1), wbZoneDone(0), wbZonesLeft()]") == [True, True, 2]


def test_seeker_cannot_remove_special(page):
    setup(page, ['chaos', 'noregen', 'fast', 'elite'])
    run(page, "const a = advMake({role: 'seeker', rar: 5, lvl: 50, guest: true}); allySpawn(a, hero.x, hero.y); Math.random = () => 0.001;")
    assert js(page, "allySeekerOff(0)") is None


def test_intel4_removes_first_normal_zone_mod(page):
    setup(page, ['ghost', 'noregen', 'fast', 'elite'])
    run(page, "runCmd('intel 3');")
    assert js(page, "[wbIntelOff(), wbModAt(1)]") == [-1, 'noregen']
    run(page, "runCmd('intel 4');")
    assert js(page, "[wbIntelOff(), wbModAt(1), wbModName(1)]") == [1, None, '♡ Без регенерации (снят 🔍)']
    enter(page, 0)                                                      # призрак связан с зоной 2, но её модификатор снят разведкой
    assert js(page, "[wbLink(0), wbModOn('noregen'), Object.keys(G.wbAct || {}).length]") == [1, False, 0]


def test_hud_draws_with_new_mods(page):
    setup(page, ['ghost', 'nocrit', 'slowatk', 'noeva'])
    enter(page, 0)
    run(page, "G.speed = 1;"); page.wait_for_timeout(400)
    assert page.errors == []
