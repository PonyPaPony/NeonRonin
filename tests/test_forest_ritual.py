"""Лес, этап 2 (05.12): ритуал у святилища, мирные зоны со зверушками, Миазмы (стихии −90…−30%, крит. урон +90%)."""
from conftest import js, run, frames


def enter(page):
    run(page, "runCmd('forest'); G.god = true;")
    frames(page, 3)


def at_shrine(page, z=1):
    run(page, f"const s = WORLD.shrines[{z} - 1]; hero.x = s.x - 40; hero.y = s.y + 40; G.cam.x = hero.x; G.cam.y = hero.y;")


def finish(page):
    run(page, "G.ritFast = true;")
    for _ in range(40):
        frames(page, 10)
        if not js(page, "!!G.rit"):
            break


def test_ritual_needs_kills_and_boss(page):
    enter(page)
    assert js(page, "forestShrineReady(1)") is False
    run(page, "S.forest.k[1] = FOREST.RIT_K;")
    assert js(page, "forestShrineReady(1)") is False   # хранитель зоны не очищен
    run(page, "S.bossKills4[0] = 1;")
    assert js(page, "forestShrineReady(1)") is True
    assert js(page, "forestRitStart(2)") is False


def test_ritual_scene_opens_next_zone(page):
    enter(page)
    run(page, "S.forest.k[1] = FOREST.RIT_K; S.bossKills4[0] = 1; G.speed = 1;")
    at_shrine(page)
    run(page, "G.enemies = G.enemies.filter(e => e.dummy); for (let i = 0; i < 5; i++) { const e = makeEnemy('bruiser', 2400 + i * 300, 1700, 1, false); G.enemies.push(e); } G.flashMax = 0;")
    assert js(page, "forestRitStart(1)") is True
    x0 = js(page, "hero.x")
    page.keyboard.down('d'); frames(page, 30); page.keyboard.up('d')
    assert abs(js(page, "hero.x") - x0) < 1          # героиня неподвижна
    finish(page)
    assert js(page, "S.forest.rit[1]") is True
    assert js(page, "S.maxZone4") >= 2
    assert js(page, "WORLD.obstacles.filter(o => o.kind === 'mgate').length") == 2
    assert js(page, "G.enemies.filter(e => !e.dummy && e.z === 1 && !e.dead).length") == 0
    assert js(page, "G.flash") <= 0.15


def test_hold_at_shrine_starts_ritual(page):
    enter(page)
    run(page, "S.forest.k[1] = FOREST.RIT_K; S.bossKills4[0] = 1; G.speed = 1;")
    at_shrine(page)
    frames(page, 90)
    assert js(page, "!!G.rit || S.forest.rit[1]") is True


def test_calm_zone_no_enemies_and_pets(page):
    enter(page)
    run(page, "runCmd('ritual 1'); S.forest.k[1] = FOREST.RIT_K; forestRitDone(1);")
    run(page, "hero.x = 2600; hero.y = 1700; G.cam.x = hero.x; G.cam.y = hero.y; G.enemies = G.enemies.filter(e => e.dummy);")
    frames(page, 120)
    assert js(page, "G.enemies.filter(e => !e.dummy && e.z === 1).length") == 0
    pets = js(page, "G.fPets.map(p => p.kind)")
    assert 'boss' in pets and len(pets) >= 5
    run(page, "hero.x = WORLD.arenas[0].x - 100; hero.y = WORLD.arenas[0].y; G.bossTimers = [0,0,0,0,0];")
    frames(page, 20)
    assert js(page, "G.enemies.filter(e => e.boss).length") == 0


def test_autohunt_stops_in_calm_zone(page):
    enter(page)
    run(page, "forestRitDone(1); hero.x = 2600; hero.y = 1700; toggleAuto(true);")
    frames(page, 10)
    assert js(page, "G.autoHunt") is False


def test_miazma_steps(page):
    run(page, "refreshStats(); G.cd0 = ST.critDmg;")
    assert js(page, "ST.forestEl") == 1
    enter(page)
    assert js(page, "ST.forestEl") == 0.1
    assert abs(js(page, "ST.critDmg - G.cd0") - 0.9) < 1e-6
    for z, v in ((1, 0.25), (2, 0.4), (3, 0.55), (4, 0.7)):
        run(page, f"forestRitDone({z});")
        assert abs(js(page, "ST.forestEl") - v) < 1e-9
    run(page, "travelTo(1);")
    assert js(page, "ST.forestEl") == 1
    assert abs(js(page, "ST.critDmg - G.cd0")) < 1e-6


def test_elemental_damage_cut_pets_not(page):
    enter(page)
    run(page, "G.e1 = makeEnemy('bruiser', hero.x + 200, hero.y, 1, false); G.e1.def = 0; G.e1.eva = 0; G.e1.hp = G.e1.maxHp = 1e15; G.enemies.push(G.e1);")
    a = js(page, "elemDmg(G.e1, 'fire', 1000, 'fire')")
    p = js(page, "elemDmg(G.e1, 'fire', 1000, 'petfire')")
    run(page, "ST.forestEl = 1;")
    b = js(page, "elemDmg(G.e1, 'fire', 1000, 'fire')")
    assert b > 0 and abs(a / b - 0.1) < 0.02
    assert abs(p - b) / b < 0.02


def test_zebra_easter_egg(page):
    enter(page)
    run(page, "forestRitDone(1); hero.x = 2600; hero.y = 1700; runCmd('zebra');")
    assert 'zebra' in js(page, "G.fPets.map(p => p.kind)")
    run(page, "const z = G.fPets.find(p => p.kind === 'zebra'); hero.x = z.x - 20; hero.y = z.y;")
    frames(page, 5)
    assert js(page, "S.forest.zebra") == 1


def test_reload_after_ritual(page):
    enter(page)
    run(page, "forestRitDone(1); save(); G.noSaveOnUnload = true;")
    page.reload()
    page.wait_for_function("typeof S==='object' && typeof hero==='object'", polling=100, timeout=15000)
    assert js(page, "S.forest.rit[1]") is True
    assert js(page, "ST.forestEl") == 0.25
    assert js(page, "G.fPets.some(p => p.kind === 'boss' && p.z === 1)") is True


def test_draw_ritual_and_pets_no_errors(page):
    enter(page)
    run(page, "S.forest.k[2] = FOREST.RIT_K; S.bossKills4[1] = 1; forestRitDone(1); GFX.level = 2;")
    at_shrine(page, 2)
    run(page, "forestRitStart(2);")
    frames(page, 30)
    run(page, "hero.x = 2600; G.cam.x = hero.x;")
    frames(page, 10)
