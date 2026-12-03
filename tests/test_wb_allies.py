"""Союзники Мирового босса, этап 2: «Позвать на помощь» на порогах (свои/гости), рассеивание заморозки, не больше 2 союзников,
ауры (сильнейшая), свой урон союзников, уход в холл на 20 с, Искатель с начала боя, умения босса бьют и союзников."""
from conftest import js, run

PREP = ("runCmd('unlock3'); fixWb(); S.wb.force = true; for (let i = 0; i < 4; i++) wbDay().zt[i] = 999; G.speed = 0.0001;")
ENTER = " wbEnter(); window.B = G.wb.boss; hero.x = WB.CX - 250; hero.y = WB.CY;"
TH80 = "B.hp = B.maxHp * 0.81; dealDamage(B, B.maxHp * 0.5, {noKb: true, noEva: true, noCrit: true}); update(0.016);"


def test_panel_two_guests_at_start_plus_one_per_threshold(page):
    run(page, PREP + ENTER + "wbCallTick(1);")
    r = js(page, "[G.wb.pool.length, G.wb.pool.every(a => a.guest && a.id < 0 && a.role !== 'seeker'), document.querySelector('#wb-call').classList.contains('hidden'), document.querySelectorAll('#wb-call .wc-card').length]")
    assert r == [2, True, False, 2]
    run(page, TH80 + "wbCallTick(1);")
    assert js(page, "[G.wb.pool.length, G.wb.frzT > 2]") == [3, True]


def test_panel_hidden_while_boss_sleeps(page):
    run(page, "runCmd('unlock3'); fixWb(); S.wb.force = true; G.speed = 0.0001; wbEnter(); wbCallTick(1);")
    assert js(page, "[document.querySelector('#wb-call').classList.contains('hidden'), wbCallPick(0)]") == [True, False]


def test_call_prefers_own_adventurers(page):
    run(page, PREP + "runCmd('guild 5'); runCmd('adv fighter 2 20'); runCmd('adv seeker 5 50'); runCmd('adv guard 1 10');" + ENTER + "wbCallTick(1);")
    r = js(page, "G.wb.pool.map(a => [a.role, !!a.guest])")
    assert sorted(x[0] for x in r) == ['fighter', 'guard'] and not any(x[1] for x in r)     # свои первыми, Искателя нет


def test_pick_dispels_freeze_and_summons(page):
    run(page, PREP + "runCmd('guild 1'); runCmd('adv hunter 4 30');" + ENTER + TH80 + "wbCallTick(1);")
    k = js(page, "G.wb.pool.findIndex(a => !a.guest)")
    page.click(f'#wb-call .wc-card >> nth={k}')
    r = js(page, "[G.wb.frzT, G.wb.pool.length, G.wb.called, G.allies.length, G.allies[0].a.role, G.allies[0].a.st.f, G.allies[0].hp === G.allies[0].maxHp, G.allies[0].maxHp > B.dmg * 5]")
    assert r == [0, 2, 1, 1, 'hunter', 1, True, True]
    assert js(page, "(() => { const h0 = B.hp; dealDamage(B, 1e6, {noKb: true, noEva: true, noCrit: true}); return B.hp < h0; })()") is True   # заморозки больше нет


def test_pick_any_time_and_pool_runs_out(page):
    run(page, PREP + ENTER + "wbCallTick(1); window.o1 = wbCallPick(0); window.o2 = wbCallPick(0); window.o3 = wbCallPick(0); wbCallTick(1);")
    assert js(page, "[o1, o2, o3, G.wb.pool.length, G.allies.length]") == [True, True, False, 0, 2]
    assert 'следующем пороге' in js(page, "document.querySelector('#wb-call').textContent")


def test_no_pick_ice_melts_in_3s(page):
    run(page, PREP + ENTER + TH80 + "for (let i = 0; i < 35; i++) update(0.1);")
    assert js(page, "[G.wb.frzT, G.allies.length]") == [0, 0]


def test_panel_shows_ally_damage(page):
    run(page, PREP + ENTER + "wbCallTick(1); wbCallPick(0); const al = G.allies[0]; allyDealDamage(B, 1e8, al); G.wb.callT = 0; wbCallTick(0.1);")
    r = js(page, "[G.allies[0].dmg > 0, G.wb.st.ally === G.allies[0].dmg, document.querySelector('#wb-call').textContent.includes('урон за заход')]")
    assert r == [True, True, True]


def test_max_two_allies_new_replaces_old_not_seeker(page):
    run(page, PREP + "runCmd('guild 5'); runCmd('adv seeker 3 20'); S.guild.seeker = S.guild.adv[0].id;" + ENTER + "update(0.016);")
    page.wait_for_timeout(120)
    assert js(page, "G.allies.map(al => al.a.role)") == ['seeker']
    run(page, "allySpawn(wbGuest(), hero.x, hero.y); allySpawn(Object.assign(wbGuest(), {role: 'fighter'}), hero.x, hero.y);")
    r = js(page, "G.allies.map(al => al.a.role)")
    assert len(r) == 2 and 'seeker' in r and 'fighter' in r


def test_auras_strongest_only_and_cleared_on_leave(page):
    run(page, PREP + ENTER + "G.god = false; refreshStats(); window.h0 = ST.maxHp; window.r0 = ST.reduce; window.c0 = ST.critChance;")
    run(page, "const g1 = wbGuest(); g1.role = 'guard'; g1.lvl = 10; const g2 = wbGuest(); g2.role = 'guard'; g2.lvl = 40; allySpawn(g1, hero.x, hero.y); allySpawn(g2, hero.x, hero.y);")
    a = js(page, "ALLY_AURA.guard(40)")
    r = js(page, "[ST.maxHp / h0, 1 - (1 - ST.reduce) / (1 - r0)]")
    assert abs(r[0] - (1 + a['hp'])) < 1e-6 and abs(r[1] - a['red']) < 1e-6
    run(page, "const f = wbGuest(); f.role = 'fighter'; f.lvl = 50; allySpawn(f, hero.x, hero.y);")
    assert abs(js(page, "ST.critChance - c0") - 0.08) < 1e-9
    run(page, "travelTo(1);")
    assert js(page, "[G.allies.length, G.allyAura, Math.abs(ST.critChance - c0) < 1e-9, ST.allyHunt || 0]") == [0, None, True, 0]


def test_aura_values_by_level(page):
    r = js(page, "[ALLY_AURA.guard(1), ALLY_AURA.guard(50), ALLY_AURA.hunter(50), ALLY_AURA.seeker(50), ALLY_AURA.support(50), ALLY_AURA.fighter(1)]")
    assert abs(r[0]['hp'] - 0.03) < 1e-9 and abs(r[1]['hp'] - 0.15) < 1e-9 and abs(r[1]['red'] - 0.10) < 1e-9
    assert abs(r[2]['boss'] - 0.20) < 1e-9 and abs(r[3]['zone'] - 0.25) < 1e-9 and abs(r[3]['tear'] - 0.5) < 1e-9
    assert abs(r[4]['res'] - 0.4) < 1e-9 and abs(r[4]['regen'] - 0.005) < 1e-9 and abs(r[5]['cc'] - 0.02) < 1e-9


def test_hunter_aura_boosts_hero_vs_boss_only(page):
    run(page, PREP + ENTER + "const h = wbGuest(); h.role = 'hunter'; h.lvl = 50; allySpawn(h, hero.x, hero.y);")
    r = js(page, "[allyHuntMul(B, 'katana'), allyHuntMul({}, 'katana'), allyHuntMul({elite: true}, 'katana'), allyHuntMul(B, 'pet')]")
    assert r == [1.2, 1, 1.2, 1]


def test_ally_damage_own_stats_and_thresholds(page):
    run(page, PREP + ENTER + "window.A = allySpawn(Object.assign(wbGuest(), {role: 'fighter', lvl: 20, g: [1, 1, 1]}), hero.x, hero.y); A.a.guest = false; A.a.st = {f: 0, dmg: 0, heal: 0};")
    assert js(page, "advDps(A.a)") == 85e6 * 1.2
    r = js(page, "(() => { const h0 = B.hp; const d = allyDealDamage(B, 1e8, A); return [d > 0, Math.abs(h0 - B.hp - d) < 1, A.a.st.dmg === d]; })()")
    assert r == [True, True, True]
    run(page, "B.hp = B.maxHp * 0.805; allyDealDamage(B, B.maxHp * 0.3, A);")
    assert js(page, "[Math.round(B.hp / B.maxHp * 1000) / 1000, wbDay().ph & 1, G.wb.thPending === 1 || G.wb.frzT > 0]") == [0.8, 1, True]     # порог держит и урон союзников


def test_peak_numbers(page):
    r = js(page, "[advDps({lvl: 20, g: [1, 1, 1], role: 'hunter'}) / ALLY.PEAK, advDps({lvl: 50, g: [10, 1, 1], role: 'hunter'}) / ALLY.PEAK]")
    assert 0.05 <= r[0] <= 0.06 and 0.15 <= r[1] <= 0.17


def test_lethal_goes_to_hall_and_returns(page):
    run(page, PREP + ENTER + "window.A = allySpawn(Object.assign(wbGuest(), {role: 'guard', lvl: 30}), hero.x, hero.y); window.h1 = ST.maxHp;")
    run(page, "allyHurt(A, A.maxHp * 10, B);")
    r = js(page, "[A.out > 19.9, G.allyAura, ST.maxHp < h1]")
    assert r == [True, None, True]
    run(page, "for (let i = 0; i < 205; i++) allyTick(0.1);")
    assert js(page, "[A.out, A.hp === A.maxHp, !!G.allyAura, ST.maxHp === h1]") == [0, True, True, True]


def test_seeker_from_start_and_zone_speed(page):
    run(page, "runCmd('unlock3'); fixWb(); S.wb.force = true; G.speed = 0.0001; runCmd('guild 1'); runCmd('adv seeker 5 50'); S.guild.seeker = S.guild.adv[0].id; save(); fixGuild(); wbEnter();")
    page.wait_for_timeout(150)
    r = js(page, "[G.allies.length, G.allies[0] && G.allies[0].a.role, ST.allyZone, ST.allyTear]")
    assert r[0] == 1 and r[1] == 'seeker' and abs(r[2] - 0.25) < 1e-9 and abs(r[3] - 0.5) < 1e-9
    run(page, "hero.x = WB_ZONES[0].x; hero.y = WB_ZONES[0].y; G.wb.zi = -1; update(0.016); const z0 = wbDay().zt[0]; wbZoneTick(1); window.dz = wbDay().zt[0] - z0;")
    assert abs(js(page, "dz") - 1.25 * (1 + js(page, "PFX.zoneSpd || 0") / 1.25 * 0)) < 0.3


def test_seeker_tear_bonus_on_kill(page):
    run(page, PREP + ENTER + "const s = wbGuest(); s.role = 'seeker'; s.lvl = 50; allySpawn(s, hero.x, hero.y); ST.allyTear = 1; const t0 = S.wb.tears; wbBossKilled(B); window.dt = S.wb.tears - t0;")
    assert js(page, "dt") == js(page, "WB.TEARS_KILL") + 1


def test_boss_pull_far_freeze_move_allies(page):
    run(page, PREP + ENTER + "window.A = allySpawn(Object.assign(wbGuest(), {role: 'hunter', lvl: 30}), B.x + 300, B.y); allyPull(B);")
    assert js(page, "[Math.round(dist(A.x, A.y, B.x, B.y)), A.pulled]") == [130, True]
    run(page, "allyKnock(B, WB.FAR_R + 40, WB.FAR_R + 170);")
    assert js(page, "dist(A.x, A.y, B.x, B.y) > WB.FAR_R + 100") is True
    run(page, "A.hp = A.maxHp; allyAoe({type: 'ring', x: B.x, y: B.y, r0: WB.FAR_R, r1: 2400}, 100, B, al => { al.frail = {n: 3, t: G.time + 20}; }); const h = A.hp; allyHurt(A, 100, B); window.lost = h - A.hp;")
    assert abs(js(page, "lost") - 145) < 1e-6
    run(page, "B.hp = B.maxHp * 0.81; dealDamage(B, B.maxHp * 0.5, {noKb: true, noEva: true, noCrit: true}); update(0.016);")
    assert js(page, "A.x < CFG.BASE_X") is True                    # заморозка — союзники тоже к холлу


def test_lowered_sword_zone_is_circle(page):
    run(page, PREP + ENTER + "G.god = false; hero.hp = ST.maxHp = 1e12; hero.iframe = 0; hero.x = B.x; hero.y = B.y + WB.LOW_R * 0.8; B.state = 'lower'; B.lowT = 0; G.wb.lowDmg = 5000; window.h0 = hero.hp; wbLowerTick(B, 0.016);")
    assert js(page, "hero.hp < h0") is True
    run(page, "hero.x = B.x; hero.y = B.y + WB.LOW_R + 30; B.state = 'lower'; B.lowT = 0; G.wb.lowDmg = 5000; window.h1 = hero.hp; wbLowerTick(B, 0.016);")
    assert js(page, "hero.hp === h1") is True


def test_boss_slam_hits_allies(page):
    run(page, PREP + ENTER + "window.A = allySpawn(Object.assign(wbGuest(), {role: 'guard', lvl: 30}), B.x + 200, B.y); A.hp = A.maxHp;"
        " allyAoe({type: 'rect', x: B.x, y: B.y, ang: 0, len: 540, w: 170}, 1000, B); allyAoe({type: 'rect', x: B.x, y: B.y, ang: Math.PI, len: 540, w: 170}, 1e9, B);")
    r = js(page, "[A.maxHp - A.hp, A.out]")
    assert 800 < r[0] < 1000 and r[1] == 0       # аура Стража снижает урон, удар в другую сторону мимо


def test_allies_flee_lowered_sword(page):
    run(page, PREP + ENTER + "window.A = allySpawn(Object.assign(wbGuest(), {role: 'fighter', lvl: 30}), B.x + 100, B.y); B.state = 'lower'; B.lowT = 5; G.wb.frzT = 0;"
        " for (let i = 0; i < 60; i++) allyTick(0.05);")
    assert js(page, "dist(A.x, A.y, B.x, B.y) > WB.LOW_R + 60") is True


def test_ally_kills_zone_mob(page):
    run(page, "runCmd('unlock3'); fixWb(); S.wb.force = true; G.speed = 0.0001; wbEnter(); hero.x = WB_ZONES[0].x; hero.y = WB_ZONES[0].y;"
        " window.A = allySpawn(Object.assign(wbGuest(), {role: 'hunter', lvl: 30}), hero.x + 40, hero.y); G.wb.zi = 0;"
        " window.M = makeWbMob(ZONESWB[1].mobs[0], hero.x + 150, hero.y); M.hp = M.maxHp = 1; G.enemies.push(M); for (let i = 0; i < 20; i++) allyTick(0.05);")
    assert js(page, "M.dead") is True


def test_guests_not_saved(page):
    run(page, PREP + "runCmd('guild 3');" + ENTER + "allySpawn(wbGuest(), hero.x, hero.y); save();")
    assert js(page, "JSON.parse(localStorage.getItem(CFG.SAVE_KEY)).guild.adv.length") == 0


def test_figures_draw_and_sprite_cache(page):
    run(page, "const c = document.createElement('canvas').getContext('2d'); for (const r of ADV_ROLE_IDS) for (const fem of [false, true]) for (const lk of [1, 2]) { if (ADV_LOOK[r]) ADV_LOOK[r] = lk; drawAdvFig(c, {role: r, fem, id: 3}, 1, {moving: true, anim: 0.3, swing: 0.5}); } ADV_LOOK.guard = ADV_LOOK.seeker = 1; ADV_SPR.clear();")
    r = js(page, "(() => { const a = {role: 'hunter', fem: true, id: 2}; const c1 = advSprite(a), c2 = advSprite(a); return [c1 === c2, ADV_SPR.size, c1.width > 0]; })()")
    assert r == [True, 1, True]
    assert page.errors == []
