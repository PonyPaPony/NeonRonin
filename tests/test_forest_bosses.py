"""Лес, этап 3 (05.12): боссы Камаитати (три сестры-ласки, Лечилка, «Кама-кадзэ») и Дайдаработчи (следы-лужи, валуны, «Горный выдох», «Сон горы")."""
from conftest import js, run, frames


def enter(page):
    run(page, "runCmd('forest'); G.god = true; G.helpT = 0;")
    frames(page, 3)


def spawn(page, z):
    run(page, f"G.enemies = G.enemies.filter(e => e.dummy); G.bosses = [null,null,null,null,null]; G.bossTimers = [0,0,0,0,0]; const A = WORLD.arenas[{z} - 1]; hero.x = A.x - 420; hero.y = A.y; G.cam.x = hero.x; G.cam.y = hero.y;")
    frames(page, 4)
    run(page, f"G.B = G.bosses[{z}]; for (const e of G.enemies) if (e.boss) e.cd = 99;")


def test_trio_spawns_with_roles(page):
    enter(page); spawn(page, 1)
    assert js(page, "G.B.grp.length") == 3
    assert js(page, "G.B.grp.map(o => o.role)") == ['push', 'cut', 'heal']
    assert js(page, "G.enemies.filter(e => e.boss && !e.dead).length") == 3
    tot = js(page, "1000 * ZONES[1].hpM * ZONES[1].boss.hpX")
    assert abs(js(page, "G.B.grp.reduce((s, o) => s + o.maxHp, 0)") - tot) / tot < 0.02
    assert js(page, "G.B.grp[2].noChase") is True


def test_trio_reward_on_last_sister(page):
    enter(page); spawn(page, 1)
    run(page, "killEnemy(G.B);")
    assert js(page, "S.bossKills4[0]") == 0
    assert js(page, "G.B.grp[1].worry && G.B.grp[2].worry") is True
    frames(page, 10)
    assert js(page, "G.enemies.filter(e => e.boss && !e.dead).length") == 2   # не появилась новая тройка
    run(page, "killEnemy(G.B.grp[2]);")
    assert js(page, "S.forest.healFirst") is not True                         # Лечилка не первая
    run(page, "killEnemy(G.B.grp[1]);")
    assert js(page, "S.bossKills4[0]") == 1
    assert js(page, "G.bossTimers[1]") > 0


def test_heal_first_flag(page):
    enter(page); spawn(page, 1)
    run(page, "killEnemy(G.B.grp[2]);")
    assert js(page, "S.forest.healFirst") is True


def test_lechilka_heals_near_sister_only(page):
    enter(page); spawn(page, 1)
    run(page, "const [a, , h] = G.B.grp; a.hp = a.maxHp * 0.5; a.x = h.x + 100; a.y = h.y; h.healCd2 = 0; G.hp0 = a.hp;")
    frames(page, 3)
    assert js(page, "G.B.hp") > js(page, "G.hp0")
    run(page, "const [a, c, h] = G.B.grp; a.hp = a.maxHp * 0.5; c.hp = c.maxHp * 0.5; a.healLock = 0; c.healLock = 0; const A = WORLD.arenas[0]; a.x = c.x = A.x - 300; a.y = c.y = A.y; h.x = A.x + 300; h.y = A.y; h.healCd2 = 0; h.noChase = true; G.hp0 = a.hp;")
    frames(page, 3)
    assert js(page, "G.B.hp") == js(page, "G.hp0")


def test_kama_kaze_triggers_and_gap(page):
    enter(page); spawn(page, 1)
    run(page, "for (const o of G.B.grp) o.hp = o.maxHp * 0.45;")
    frames(page, 3)
    assert js(page, "!!G.fWind") is True
    # щель — без урона
    run(page, "G.god = false; hero.hp = ST.maxHp = 1e15; refreshStats; G.fWind.t = 0; G.fWind.hit = false; const W = G.fWind; hero.x = W.x + Math.cos(W.gap) * 200; hero.y = W.y + Math.sin(W.gap) * 200; G.h0 = hero.hp;")
    frames(page, 200)
    assert js(page, "G.fWind === null") is True


def test_wind_hits_outside_gap(page):
    enter(page); spawn(page, 1)
    run(page, "G.fWind = { x: hero.x, y: hero.y, t: 0, dur: 2.5, r0: 320, r1: 100, gap: 0, gw: 0.75, hit: false, grp: G.B.grp, dmg: 10 }; hero.y += 200;")
    frames(page, 200)
    run(page, "G.fWind = { x: hero.x, y: hero.y - 200, t: 0, dur: 2.5, r0: 320, r1: 100, gap: Math.PI / 2, gw: 0.75, hit: false, grp: G.B.grp, dmg: 10 }; G.W2 = G.fWind;")
    frames(page, 200)
    # героиня стояла в щели (угол π/2 — вниз) — удара нет
    assert js(page, "G.W2.hit") is False
    run(page, "G.fWind = { x: hero.x, y: hero.y - 200, t: 0, dur: 2.5, r0: 320, r1: 100, gap: -Math.PI / 2, gw: 0.75, hit: false, grp: G.B.grp, dmg: 10 }; G.W3 = G.fWind;")
    frames(page, 200)
    assert js(page, "G.W3.hit") is True


def test_tornado_and_gust(page):
    enter(page); spawn(page, 1)
    run(page, "const e = G.B; e.x = hero.x + 120; e.y = hero.y; e.cd = 0; bossAttack(e, 'ktorn', hero.x - e.x, hero.y - e.y, 120);")
    assert js(page, "G.fTorn.length") == 3
    run(page, "const e = G.B; e.state = 'move'; e.x = hero.x + 120; e.y = hero.y; G.hx = hero.x; bossAttack(e, 'kgust', hero.x - e.x, hero.y - e.y, 120);")
    frames(page, 70)
    assert js(page, "G.hx - hero.x") > 100


def test_giant_steps_leave_puddles_and_slow(page):
    enter(page); spawn(page, 2)
    assert js(page, "G.B.giant && G.B.r === 50") is True
    run(page, "const e = G.B; e.x = hero.x + 200; e.y = hero.y; bossAttack(e, 'dstep', hero.x - e.x, hero.y - e.y, 200);")
    frames(page, 150)
    assert js(page, "G.fPud.length") >= 3
    run(page, "const p = G.fPud[0]; hero.x = p.x; hero.y = p.y; hero.slowT = 0;")
    frames(page, 3)
    assert js(page, "hero.slowT") > 0


def test_boulders_cover_breath(page):
    enter(page); spawn(page, 2)
    run(page, "G.god = false; hero.hp = 1e15; ST.maxHp = 1e15; hero.iframe = 0; const e = G.B; e.x = hero.x + 300; e.y = hero.y; forestRockAdd(hero.x + 120, hero.y); G.h0 = hero.hp; bossAttack(e, 'dbreath', hero.x - e.x, hero.y - e.y, 300);")
    assert js(page, "WORLD.obstacles.filter(o => o.kind === 'boulder').length") == 1
    frames(page, 110)
    assert js(page, "hero.hp") == js(page, "G.h0")
    run(page, "G.fRocks.forEach(o => o.t = 0);")
    frames(page, 3)
    assert js(page, "WORLD.obstacles.filter(o => o.kind === 'boulder').length") == 0
    run(page, "const e = G.B; e.state = 'move'; hero.iframe = 0; e.x = hero.x + 300; e.y = hero.y; G.h0 = hero.hp; bossAttack(e, 'dbreath', hero.x - e.x, hero.y - e.y, 300);")
    frames(page, 110)
    assert js(page, "hero.hp") < js(page, "G.h0")


def test_giant_sleep_phase(page):
    enter(page); spawn(page, 2)
    run(page, "G.B.hp = G.B.maxHp * 0.45;")
    frames(page, 3)
    assert js(page, "G.B.sleepT") > 0
    assert abs(js(page, "G.B.tArm / G.B.tArm0") - 0.4) < 1e-9
    assert js(page, "G.B.peb.length") == 4
    run(page, "for (const m of G.B.peb) killEnemy(m);")
    frames(page, 3)
    assert abs(js(page, "G.B.tArm / G.B.tArm0") - 1.3) < 1e-9
    run(page, "G.B.wakeT = 0.01;")
    frames(page, 3)
    assert js(page, "G.B.tArm / G.B.tArm0") == 1


def test_no_screen_flash_in_fights(page):
    enter(page); spawn(page, 1)
    run(page, "G.fmax = 0; for (const e of G.enemies) if (e.boss) e.cd = 0;")
    for _ in range(12):
        frames(page, 20); run(page, "G.fmax = Math.max(G.fmax, G.flash || 0);")
    spawn(page, 2)
    run(page, "for (const e of G.enemies) if (e.boss) e.cd = 0;")
    for _ in range(12):
        frames(page, 20); run(page, "G.fmax = Math.max(G.fmax, G.flash || 0);")
    assert js(page, "G.fmax") == 0


def test_draw_bosses_and_calm_no_errors(page):
    enter(page); spawn(page, 1)
    run(page, "for (const e of G.enemies) if (e.boss) e.cd = 0;")
    frames(page, 30)
    spawn(page, 2)
    run(page, "G.B.hp = G.B.maxHp * 0.4;")
    frames(page, 30)
    run(page, "forestRitDone(1); forestRitDone(2); hero.x = WORLD.arenas[0].x; G.cam.x = hero.x;")
    frames(page, 10)
    run(page, "hero.x = WORLD.arenas[1].x; G.cam.x = hero.x;")
    frames(page, 10)
