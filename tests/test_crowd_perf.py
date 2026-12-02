"""02.12: производительность в толпе — меньше частиц при 30+/60+ врагах, слияние лута при 100+ предметах (сумма сохраняется),
служебные надписи только пока на экране < 40 надписей."""
import pytest
from conftest import js, run, _open


def test_crowd_particle_factor(page):
    run(page, "G.speed = 0.0001; G.enemies = G.enemies.filter(e => e.dummy); update(0.001);")
    assert js(page, "G.crowdK") == 1
    run(page, "runCmd('unlock3'); travelTo(3); runCmd('tp 2'); runCmd('crowd 70'); update(0.001);")
    assert js(page, "G.crowdK") == 0.4
    r = js(page, "(() => { GFX.level = 2; G.particles.length = 0; Math.random = () => 0.5; for (let i = 0; i < 2000; i++) P('glow', 0, 0, 0, 0, 5, 3, '1,1,1'); return G.particles.length; })()")
    assert r == 0                                                                                    # плотность: случайность 0,5 > 0,4 — частица не появляется
    r = js(page, "(() => { G.particles.length = 0; Math.random = () => 0.1; for (let i = 0; i < 2000; i++) P('glow', 0, 0, 0, 0, 5, 3, '1,1,1'); return G.particles.length; })()")
    assert r == 401                                                                                  # предел 1000 × 0,4


def test_loot_merge_keeps_sum(page):
    run(page, "G.loot.length = 0; for (let i = 0; i < 101; i++) dropLoot('vshard', 5000 + i * 200, 100, 1);")
    r = js(page, "(() => { const n0 = G.loot.length; dropLoot('gold', 3000, 1700, 10); dropLoot('gold', 3010, 1705, 7); dropLoot('jade', 3005, 1700, 1); dropLoot('jade', 3000, 1710, 2); dropLoot('gold', 3500, 1700, 5);"
                 " const g = G.loot.filter(l => l.type === 'gold'), j = G.loot.filter(l => l.type === 'jade'); return [G.loot.length - n0, g.reduce((a, l) => a + l.val, 0), j.reduce((a, l) => a + l.val, 0)]; })()")
    assert r == [3, 22, 3]                                                                           # 2 монеты рядом слились, дальняя — отдельно; ✧ слились
    run(page, "G.loot.length = 0;")
    assert js(page, "(() => { dropLoot('gold', 0, 0, 1); dropLoot('gold', 1, 1, 1); return G.loot.length; })()") == 2   # мало лута — без слияния


def test_service_texts_limited(page):
    run(page, "G.texts.length = 0; for (let i = 0; i < 45; i++) spawnText(0, 0, '1', '#fff');")
    r = js(page, "(() => { const e = makeEnemy('bruiser', hero.x + 80, hero.y, 1, false); e.hp = e.maxHp = 1e9; e.eva = 1; ST.acc = 0; G.enemies.push(e); const n = G.texts.length; dealDamage(e, 1, {noKb: true}); return G.texts.length - n; })()")
    assert r == 0
    run(page, "G.texts.length = 0;")
    r = js(page, "(() => { const e = makeEnemy('bruiser', hero.x + 80, hero.y, 1, false); e.hp = e.maxHp = 1e9; e.eva = 1; ST.acc = 0; G.enemies.push(e); dealDamage(e, 1, {noKb: true}); return G.texts.map(t => t.txt); })()")
    assert r == ['Промах']


def _fps(browser, url):
    ctx, p = _open(browser, url); cdp = ctx.new_cdp_session(p); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
    p.evaluate("() => { runCmd('unlock3'); travelTo(3); runCmd('tp 2'); runCmd('god'); runCmd('rank_weapon 12'); GFX.mode = 'high'; GFX.level = 2; toggleAuto(true);"
               " for (let i = 0; i < 80; i++) { const z = 2, Z = ZONES[z], a = Math.random() * 6.28, r = 160 + Math.random() * 260; G.enemies.push(makeEnemy(Z.mobs[i % Z.mobs.length], hero.x + Math.cos(a) * r, hero.y + Math.sin(a) * r * 0.7, z, false)); }"
               " for (let i = 0; i < 400; i++) dropLoot(i % 5 ? 'gold' : 'soul', hero.x + Math.random() * 600 - 300, hero.y + Math.random() * 400 - 200, 1); }")
    p.wait_for_timeout(1500)
    f = p.evaluate("() => new Promise(r => { let n = 0; const t0 = performance.now(); const k = () => { n++; if (performance.now() - t0 < 5000) requestAnimationFrame(k); else r(n / ((performance.now() - t0) / 1000)); }; requestAnimationFrame(k); })")
    ctx.close(); return f


@pytest.mark.slow
def test_crowd_fps_not_worse(browser, srv, srv_orig):
    a = sorted(_fps(browser, srv_orig) for _ in range(3))[1]; b = sorted(_fps(browser, srv) for _ in range(3))[1]
    print('crowd fps orig', a, 'new', b)
    assert b >= a * 0.95
