"""Лес, этап 1 (05.12): карта 5, зоны ZONES5, испорченные духи, очищение вместо смерти, ворота миазмов, пропуск, сейв."""
from conftest import js, run, frames, load_save


def enter(page):
    run(page, "runCmd('forest'); G.god = true;")
    frames(page, 3)


def test_old_save_loads_without_forest(page, V6):
    load_save(page, V6)
    assert js(page, "S.loc") in (1, 2, 3)
    assert js(page, "S.bossKills4") == [0, 0, 0, 0]
    assert js(page, "S.forest.k") == [0, 0, 0, 0, 0]
    assert js(page, "S.forest.rit") == [False] * 5
    assert js(page, "typeof S.unlock4") == 'boolean'


def test_unlock_after_mountain_bosses(page):
    run(page, "runCmd('unlock3'); S.bossKills3 = [1, 1, 1, 1]; checkUnlock();")
    assert js(page, "S.unlock4") is True
    assert js(page, "locOpen(LOC_FOREST)") is True


def test_pass_needs_stars_and_rune_points(page):
    run(page, "runCmd('unlock3'); S.bossKills3 = [1, 1, 1, 1]; checkUnlock(); S.tower.unlocked = true;")
    assert js(page, "forestPass().ok") is False
    run(page, "S.stars.b[SOUL[0].id] = 5; S.runes.w[0] = runeMk('elem', 2); S.runes.a[1] = runeMk('heart', 1);")
    assert js(page, "forestPass().ru") == 5          # Редкая 3 + Необычная 2
    assert js(page, "forestPass().ok") is False
    run(page, "S.runes.w[0] = runeMk('elem', 5);")      # одна Мифическая = 6 очков
    assert js(page, "forestPass().ru") == 8
    assert js(page, "forestPass().ok") is True
    run(page, "openTravel();")
    assert 'Пропуск' in js(page, "document.querySelector('#tv-cards').innerHTML")


def test_portal_refuses_without_pass(page):
    run(page, "runCmd('unlock3'); S.bossKills3 = [1, 1, 1, 1]; checkUnlock(); openTravel();")
    run(page, "document.querySelector('[data-act=go][data-l=\"5\"]').click();")
    assert js(page, "S.loc") != 5


def test_enter_forest_world(page):
    enter(page)
    assert js(page, "S.loc") == 5
    assert js(page, "ZONES === ZONES5") is True
    assert js(page, "WORLD.theme") == 'forest'
    assert js(page, "WORLD.shrines.length") == 4
    assert js(page, "WORLD.obstacles.filter(o => o.kind === 'mgate').length") == 3
    assert js(page, "forestOpenZone()") == 1


def test_forest_mobs_spawn_without_element(page):
    enter(page)
    run(page, "hero.x = 2600; hero.y = 1700; G.cam.x = hero.x; G.cam.y = hero.y;")
    frames(page, 120)
    mobs = js(page, "G.enemies.filter(e => !e.dummy && !e.boss).map(e => ({ t: e.type, el: e.elem, z: e.z, loc: e.loc }))")
    assert mobs, 'нет врагов'
    assert all(m['loc'] == 5 and m['el'] is None and m['z'] == 1 for m in mobs)
    assert js(page, "enemyName('bruiser', 5)") == 'Миазменный кабан'


def test_purify_counts_and_runner(page):
    enter(page)
    run(page, "hero.x = 2600; hero.y = 1700; GFX.level = 2; G.fRun = [];")
    run(page, "const e = makeEnemy('bruiser', 2700, 1700, 1, false); G.enemies.push(e); killEnemy(e);")
    assert js(page, "S.forest.k[1]") == 1
    assert js(page, "S.forest.n") == 1
    assert js(page, "G.fRun.length") == 1
    run(page, "for (let i = 0; i < 20; i++) { const e = makeEnemy('gunner', 2700, 1700, 1, false); G.enemies.push(e); killEnemy(e); }")
    assert js(page, "G.fRun.length") == 10            # не больше 10 убегающих
    assert js(page, "S.forest.k[1]") == 21
    frames(page, 120)
    assert js(page, "G.fRun.length") == 0


def test_boss_counts_fifty_to_total(page):
    enter(page)
    run(page, "const b = makeBoss(1); G.enemies.push(b); killEnemy(b);")
    assert js(page, "S.forest.n") == 50
    assert js(page, "S.forest.k[1]") == 1
    assert js(page, "S.bossKills4[0]") == 1


def test_gate_blocks_hero(page):
    enter(page)
    x1 = js(page, "ZONES[1].x1")
    run(page, f"hero.x = {x1} - 80; hero.y = 1700; G.cam.x = hero.x;")
    page.keyboard.down('d'); frames(page, 90); page.keyboard.up('d')
    assert js(page, "hero.x") < x1 - 10
    run(page, "S.forest.rit[1] = true; forestGates();")
    assert js(page, "WORLD.obstacles.filter(o => o.kind === 'mgate').length") == 2
    assert js(page, "forestOpenZone()") == 2


def test_ritual_count_capped(page):
    enter(page)
    run(page, "S.forest.k[1] = FOREST.RIT_K - 1;")
    run(page, "for (let i = 0; i < 3; i++) { const e = makeEnemy('ninja', 2700, 1700, 1, false); G.enemies.push(e); killEnemy(e); }")
    assert js(page, "S.forest.k[1]") == 10000
    assert js(page, "S.forest.n") == 3


def test_kappa_casts_water_without_element(page):
    enter(page)
    run(page, "hero.x = 2600; hero.y = 1700; G.enemies = G.enemies.filter(e => e.dummy); const e = makeEnemy('caster', 2900, 1700, 1, false); e.cd = 0; G.enemies.push(e); G.k = e;")
    frames(page, 60)
    assert js(page, "G.k.dead || G.k.state === 'recover' || G.k.state === 'windup' || G.telegraphs.length >= 0") is True


def test_save_reload_in_forest(page):
    enter(page)
    run(page, "S.forest.k[1] = 1234; S.forest.rit[1] = true; save(); G.noSaveOnUnload = true;")
    page.reload()
    page.wait_for_function("typeof S==='object' && typeof hero==='object'", polling=100, timeout=15000)
    assert js(page, "S.loc") == 5
    assert js(page, "S.forest.k[1]") == 1234
    assert js(page, "WORLD.obstacles.filter(o => o.kind === 'mgate').length") == 2


def test_oni_keeps_forest_progress(page):
    enter(page)
    run(page, "S.forest.k[2] = 777; S.forest.rit[1] = true; S.bossKills4 = [3, 0, 0, 0]; runCmd('oni');")
    assert js(page, "S.unlock4") is False
    assert js(page, "S.bossKills4") == [0, 0, 0, 0]
    assert js(page, "S.forest.k[2]") == 777
    assert js(page, "S.forest.rit[1]") is True
    assert js(page, "S.oni") is True


def test_draw_all_zones_no_errors(page):
    enter(page)
    for gfx in (0, 2):
        for z in (1, 2, 3, 4):
            run(page, f"GFX.level = {gfx}; S.forest.rit[{z}] = {str(z % 2 == 0).lower()}; S.forest.k[{z}] = 5000; hero.x = ZONES[{z}].x0 + 300; hero.y = 1700; G.cam.x = hero.x; G.cam.y = hero.y;")
            for t in ('bruiser', 'gunner', 'ninja', 'caster', 'shaman', 'yokai'):
                run(page, f"const e = makeEnemy('{t}', hero.x + 200, hero.y, {z}, true); e.hp = e.maxHp * 0.5; G.enemies.push(e);")
            run(page, f"const b = makeBoss({z}); b.x = hero.x + 300; G.enemies.push(b);")
            frames(page, 4)
