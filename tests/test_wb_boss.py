"""Мировой босс — шаг 4: умения 4.1–4.3, пороги 80/60/40/20% (заморозка 3 с + откидывание в безопасную зону),
ярость с 50%: 6.1 (3 стака «Хрупкости»), 6.2 (опускает меч 5 с, возвращает полученный урон), 6.3 (щит каждые 15 с, ≤ 5 слоёв)."""
from conftest import js, run

PREP = ("runCmd('unlock3'); fixWb(); S.wb.force = true; for (let i = 0; i < 4; i++) wbDay().zt[i] = 999; wbEnter(); G.speed = 0.0001;"
        " window.B = G.wb.boss; hero.x = WB.CX - 250; hero.y = WB.CY;")


def test_boss_awake_and_takes_damage(page):
    run(page, PREP)
    r = js(page, "(() => { const h0 = B.hp; dealDamage(B, 1e6, {noKb: true, noEva: true, noCrit: true}); return [B.state, B.hp < h0]; })()")
    assert r == ['move', True]


def test_threshold_clamps_and_freezes(page):
    run(page, PREP)
    run(page, "B.hp = B.maxHp * 0.81; dealDamage(B, B.maxHp * 0.5, {noKb: true, noEva: true, noCrit: true}); update(0.016);")
    r = js(page, "[Math.round(B.hp / B.maxHp * 1000) / 1000, wbDay().ph, G.wb.frzT > 2.5, hero.x === WB.SAFE_X, hero.x < CFG.BASE_X]")
    assert r == [0.8, 1, True, True, True]
    assert js(page, "(() => { const h0 = B.hp; dealDamage(B, 1e9, {noKb: true, noEva: true}); return B.hp === h0; })()") is True   # во время заморозки — неуязвим
    run(page, "for (let i = 0; i < 40; i++) update(0.1);")
    assert js(page, "G.wb.frzT") == 0
    run(page, "dealDamage(B, B.maxHp, {noKb: true, noEva: true, noCrit: true}); update(0.016);")
    assert js(page, "[Math.round(B.hp / B.maxHp * 100), wbDay().ph]") == [60, 3]     # следующий порог


def test_threshold_saved_once(page):
    run(page, PREP + "wbDay().ph = 1; B.hp = B.maxHp * 0.8;")
    run(page, "dealDamage(B, B.maxHp * 0.05, {noKb: true, noEva: true, noCrit: true}); update(0.016);")
    assert js(page, "[wbDay().ph, G.wb.frzT || 0]") == [1, 0]                             # 80% уже пройден — заморозки нет


def test_pull_and_bolt(page):
    run(page, PREP + "G.god = false; ST.reduce = 0; hero.hp = ST.maxHp = 1e12; B.dmg = 1000; hero.iframe = 0;")
    run(page, "hero.x = B.x + 300; hero.y = B.y; wbPull(B); const o = G.telegraphs[G.telegraphs.length - 1]; o.t = o.dur; updateTelegraphs(0.001);")
    r = js(page, "[Math.round(dist(hero.x, hero.y, B.x, B.y)), Math.round(ST.maxHp - hero.hp), G.telegraphs.length, B.cast]")
    assert r == [130, 0, 1, 'pull']                                                   # притянута; молния 4.2 — после круга-предупреждения
    run(page, "const o = G.telegraphs[G.telegraphs.length - 1]; o.t = o.dur; updateTelegraphs(0.001);")
    r = js(page, "[Math.round(ST.maxHp - hero.hp), G.bolts.length >= 8, B.cast]")
    assert 2000 < r[0] < 3200 and r[1] and r[2] is None                              # полный удар, молнии видны
    run(page, "hero.hp = ST.maxHp; hero.iframe = 0; hero.x = B.x + 40; hero.y = B.y; wbPull(B); for (let k = 0; k < 2; k++) { const o2 = G.telegraphs[G.telegraphs.length - 1]; o2.t = o2.dur; updateTelegraphs(0.001); }")
    r = js(page, "[Math.round(dist(hero.x, hero.y, B.x, B.y)), Math.round(ST.maxHp - hero.hp)]")
    assert r[0] < 100 and 500 < r[1] < 800                                           # на островке: не притянута, урон вчетверо ниже


def test_slam_rocks_block_and_vanish(page):
    run(page, PREP + "G.god = true; hero.x = B.x + 300; hero.y = B.y;")
    run(page, "wbSlam(B, hero.x - B.x, hero.y - B.y, 300); const o = G.telegraphs[G.telegraphs.length - 1]; o.t = o.dur; updateTelegraphs(0.001);")
    r = js(page, "[WORLD.obstacles.filter(o => o.kind === 'wbrock').length, Math.abs(hero.y - B.y) > 100, pointBlocked(B.x + 320, B.y, 0)]")
    assert r == [3, True, True]
    run(page, "G.time += 16; wbRocksTick();")
    assert js(page, "WORLD.obstacles.filter(o => o.kind === 'wbrock').length") == 0


def test_rage_rotation_and_far_frail(page):
    run(page, PREP + "wbDay().ph = 15; B.hp = B.maxHp * 0.45; G.god = false; hero.hp = ST.maxHp = 1e12; B.dmg = 1; hero.iframe = 0; S.curses.frail = 0; refreshStats();")
    run(page, "G.speed = 1; update(0.016); G.speed = 0.0001;")
    assert js(page, "B.rage") is True
    run(page, "hero.x = B.x + 700; hero.y = B.y; wbFar(B); const o = G.telegraphs[G.telegraphs.length - 1]; o.t = o.dur; updateTelegraphs(0.001);")
    assert js(page, "[S.curses.frail, ST.frail > 1.4]") == [3, True]


def test_lower_returns_damage(page):
    run(page, PREP + "wbDay().ph = 15; B.hp = B.maxHp * 0.45; G.god = false; hero.hp = ST.maxHp = 1e9; ST.reduce = 0; hero.iframe = 0;")
    run(page, "wbLower(B); dealDamage(B, 5e5, {noKb: true, noEva: true, noCrit: true, src: 'katana'}); window.__got = G.wb.lowDmg; hero.x = B.x + 100; hero.y = B.y; B.lowT = 0.01; wbLowerTick(B, 0.02);")
    r = js(page, "[window.__got > 2e5, ST.maxHp - hero.hp > 2e5, B.state]")
    assert r == [True, True, 'move']
    run(page, "hero.hp = ST.maxHp; hero.iframe = 0; wbLower(B); dealDamage(B, 5e5, {noKb: true, noEva: true, noCrit: true}); hero.x = B.x + 600; B.lowT = 0.01; wbLowerTick(B, 0.02);")
    assert js(page, "hero.hp === ST.maxHp") is True                                  # отбежала — ответный удар мимо


def test_rage_shield_capped(page):
    run(page, PREP + "wbDay().ph = 15; B.hp = B.maxHp * 0.45;")
    run(page, "for (let i = 0; i < 8; i++) wbRageShield(B);")
    r = js(page, "[B.shN, B.wbSh / B.maxHp, wbDmgK(B)]")
    assert r[0] == 5 and abs(r[1] - 0.05) < 1e-9 and abs(r[2] - 1.25) < 1e-9
    r = js(page, "(() => { const h0 = B.hp; dealDamage(B, B.maxHp * 0.03, {noKb: true, noEva: true, noCrit: true}); return [B.hp === h0, B.wbSh > 0]; })()")
    assert r == [True, True]                                                         # щит поглощает урон


def test_flash_capped(page):
    run(page, PREP + "G.god = true; wbPull(B); const o = G.telegraphs[G.telegraphs.length - 1]; o.t = o.dur; updateTelegraphs(0.001); B.hp = B.maxHp * 0.81; dealDamage(B, B.maxHp * 0.2, {noKb: true, noEva: true, noCrit: true}); update(0.016);")
    assert js(page, "(G.flash || 0) <= 0.15") is True


def test_no_flashes_during_fight(page):
    run(page, PREP + "G.god = true; G.speed = 1; SET.autoBoss = true; toggleAuto(true); B.cd = 0;"
              "window.__fl = 0; setInterval(() => { if (G.flash > 0) window.__fl++; if (B.flash > 0) window.__fl++; }, 16);")
    for th in (0.81, 0.61, 0.45):
        run(page, f"B.hp = B.maxHp * {th};")
        page.wait_for_timeout(2500)
    run(page, "wbPull(B); wbLower(B);")
    page.wait_for_timeout(2500)
    assert js(page, "[window.__fl, wbDay().ph >= 1]") == [0, True]


def test_hall_is_safe_from_abilities(page):
    run(page, PREP + "wbDay().ph = 15; B.hp = B.maxHp * 0.4; B.x = WB.AX0 + 80; G.god = false; hero.hp = ST.maxHp = 1e12; B.dmg = 1000; S.curses.frail = 0; refreshStats();")
    run(page, "hero.x = 900; hero.y = B.y; hero.iframe = 0; wbFar(B); let o = G.telegraphs[G.telegraphs.length - 1]; o.t = o.dur; updateTelegraphs(0.001);"
              "hero.iframe = 0; wbPull(B); o = G.telegraphs[G.telegraphs.length - 1]; o.t = o.dur; updateTelegraphs(0.001);")
    assert js(page, "[hero.x, hero.hp === ST.maxHp, S.curses.frail || 0]") == [900, True, 0]


def test_far_knocks_hero_into_zone(page):
    run(page, PREP + "wbDay().ph = 15; B.hp = B.maxHp * 0.45; G.god = false; hero.hp = ST.maxHp = 1e12; B.dmg = 1; hero.iframe = 0; S.curses.frail = 0; refreshStats();"
              "hero.x = B.x + 120; hero.y = B.y; wbFar(B);")
    r = js(page, "[Math.round(dist(hero.x, hero.y, B.x, B.y)) > WB.FAR_R, heroInTele(G.telegraphs[G.telegraphs.length - 1])]")
    assert r == [True, True]                                                          # отброшена в фиолетовую зону
    run(page, "const o = G.telegraphs[G.telegraphs.length - 1]; o.t = o.dur; updateTelegraphs(0.001);")
    assert js(page, "S.curses.frail") == 3                                            # не вернулась — 3 стака
    run(page, "S.curses.frail = 0; refreshStats(); hero.x = B.x + 100; hero.y = B.y; wbFar(B); hero.x = B.x + 100; hero.y = B.y; const o2 = G.telegraphs[G.telegraphs.length - 1]; o2.t = o2.dur; updateTelegraphs(0.001);")
    assert js(page, "S.curses.frail || 0") == 0                                       # вернулась к боссу — мимо


def test_lower_true_damage_ignores_block_dodge_armor(page):
    run(page, PREP + "wbDay().ph = 15; B.hp = B.maxHp * 0.45; G.god = false; hero.hp = ST.maxHp = 1e6; hero.shield = 0; ST.block = 1; ST.reduce = 0.75; ST.eva = 0.99; ST.dodge = 0.99; hero.iframe = 5;")
    run(page, "wbLower(B); G.wb.lowDmg = 5e5; hero.x = B.x + 100; hero.y = B.y; B.lowT = 0.01; wbLowerTick(B, 0.02);")
    assert js(page, "ST.maxHp - hero.hp") == 5e5                                      # ровно полученный урон, без блока/уклона/защиты
    run(page, "hero.hp = ST.maxHp; wbLower(B); G.wb.lowDmg = 5e5; hero.dashT = 0.2; B.lowT = 0.01; wbLowerTick(B, 0.02);")
    assert js(page, "hero.hp === ST.maxHp") is True                                   # рывок сквозь удар спасает
