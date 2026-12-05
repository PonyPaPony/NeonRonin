"""Лес, этап 4 (05.12): Содзёбо (веер перьев, порыв и пике, удар посоха, «Урок учителя», «Ветряной урок», перо) и Ямата-но-Ороти (12 голов засыпают по одной, «Колыбельная»)."""
from conftest import js, run, frames


def enter(page):
    run(page, "runCmd('forest'); G.god = true; G.helpT = 0;")
    frames(page, 3)


def spawn(page, z):
    run(page, f"G.enemies = G.enemies.filter(e => e.dummy); G.bosses = [null,null,null,null,null]; G.bossTimers = [0,0,0,0,0]; const A = WORLD.arenas[{z} - 1]; hero.x = A.x - 380; hero.y = A.y + 60; G.cam.x = hero.x; G.cam.y = hero.y;")
    frames(page, 4)
    run(page, f"G.B = G.bosses[{z}]; G.B.cd = 99;")


def test_sojobo_fan(page):
    enter(page); spawn(page, 3)
    assert js(page, "G.B.sojo && G.B.speed === 130") is True
    run(page, "G.telegraphs.length = 0; bossAttack(G.B, 'sfan', hero.x - G.B.x, hero.y - G.B.y, 300);")
    assert js(page, "G.telegraphs.filter(o => o.type === 'line').length") == 7
    frames(page, 60)
    assert js(page, "G.eprojectiles.length") >= 1
    run(page, "G.telegraphs.length = 0; G.B.hp = G.B.maxHp * 0.6; G.B.state = 'move'; G.B.hp = G.B.maxHp * 0.49; G.B.lesson = 9; bossAttack(G.B, 'sfan', 1, 0, 300);")
    assert js(page, "G.telegraphs.filter(o => o.type === 'line').length") == 9


def test_sojobo_gust_then_dive(page):
    enter(page); spawn(page, 3)
    run(page, "const e = G.B; e.x = hero.x + 150; e.y = hero.y; G.hx = hero.x; bossAttack(e, 'sgust', hero.x - e.x, hero.y - e.y, 150);")
    frames(page, 60)
    assert js(page, "G.hx - hero.x") > 120
    frames(page, 30)
    assert js(page, "!!G.B.dive") is True
    frames(page, 200)
    assert js(page, "!G.B.dive && !G.B.noChase") is True


def test_sojobo_lesson_and_gale(page):
    enter(page); spawn(page, 3)
    run(page, "G.B.hp = G.B.maxHp * 0.45;")
    frames(page, 3)
    assert js(page, "G.B.lesson") == 1
    assert js(page, "G.enemies.filter(e => e.student && !e.dead).length") == 2
    run(page, "for (const m of G.B.studs) killEnemy(m);")
    frames(page, 3)
    assert js(page, "G.B.lesson") == 2
    assert js(page, "!!G.fGale") is True
    assert js(page, "G.fRocks.length") == 2
    # ветер толкает от Содзёбо, если не за камнем
    run(page, "G.fRocks.forEach(o => o.t = 0); G.B.x = hero.x + 200; G.B.y = hero.y; G.B.cd = 99; G.hx = hero.x;")
    frames(page, 40)
    assert js(page, "G.hx - hero.x") > 10


def test_sojobo_feather(page):
    enter(page); spawn(page, 3)
    run(page, "killEnemy(G.B);")
    assert js(page, "S.forest.feather") is True
    assert js(page, "S.bossKills4[2]") == 1


def test_orochi_heads_sleep(page):
    enter(page); spawn(page, 4)
    assert js(page, "G.B.orochi && G.B.noChase") is True
    assert js(page, "orochiAsleep(G.B)") == 0
    run(page, "G.B.hp = G.B.maxHp * 0.5;")
    assert js(page, "orochiAsleep(G.B)") == 6
    run(page, "G.B.hp = G.B.maxHp * 0.001;")
    assert js(page, "orochiAsleep(G.B)") == 11
    run(page, "G.B.x += 300;")
    frames(page, 3)
    assert js(page, "G.B.x") == js(page, "WORLD.arenas[3].x")


def test_orochi_attack_uses_awake_heads(page):
    enter(page); spawn(page, 4)
    assert js(page, "(() => { G.fTimers = []; bossAttack(G.B, 'oro', 1, 0, 300); return G.fTimers.length; })()") == 2
    assert js(page, "(() => { G.B.hp = G.B.maxHp * 0.45; G.fTimers = []; G.B.hAct = {}; G.B.state = 'move'; bossAttack(G.B, 'oro', 1, 0, 300); return G.fTimers.length; })()") == 3
    frames(page, 60)
    assert js(page, "Object.keys(G.B.hAct).length") == 3
    assert js(page, "Object.keys(G.B.hAct).every(i => +i >= orochiAsleep(G.B))") is True


def test_orochi_all_head_attacks(page):
    enter(page); spawn(page, 4)
    run(page, "for (let i = 0; i < 12; i++) orochiHeadAtk(G.B, i);")
    frames(page, 120)


def test_orochi_lullaby(page):
    enter(page); spawn(page, 4)
    run(page, "G.B.hp = G.B.maxHp * 0.48;")
    frames(page, 3)
    assert js(page, "G.fBells && G.fBells.b.length") == 3
    run(page, "G.fBells.b.forEach(b => b.on = true);")
    frames(page, 3)
    assert js(page, "G.B.dozeT") > 0
    assert abs(js(page, "G.B.tArm / G.B.tArm0") - 1.3) < 1e-9
    assert js(page, "S.forest.lull") == 1
    run(page, "G.B.dozeT = 0.01;")
    frames(page, 3)
    assert js(page, "G.B.tArm") == js(page, "G.B.tArm0")


def test_no_screen_flash(page):
    enter(page)
    for z in (3, 4):
        spawn(page, z)
        run(page, "G.fmax = 0; G.B.cd = 0;")
        for _ in range(12):
            frames(page, 20); run(page, "G.fmax = Math.max(G.fmax, G.flash || 0);")
        assert js(page, "G.fmax") == 0


def test_draw_no_errors(page):
    enter(page)
    for z in (3, 4):
        spawn(page, z)
        run(page, "G.B.cd = 0; G.B.hp = G.B.maxHp * 0.45;")
        frames(page, 40)
    run(page, "for (let z = 1; z <= 4; z++) forestRitDone(z); hero.x = WORLD.arenas[2].x; G.cam.x = hero.x;")
    frames(page, 8)
    run(page, "hero.x = WORLD.arenas[3].x; G.cam.x = hero.x;")
    frames(page, 8)
