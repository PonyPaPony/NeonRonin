"""02.12: Меню → Графика → «Цифры урона: вкл/выкл» (быстрый фикс FPS в толпе)."""
import pytest
from conftest import js, run, _open

MOB = ("G.enemies.length = 0; G.texts.length = 0; window.mk = () => { const e = makeEnemy('bruiser', hero.x + 80, hero.y, 1, false); e.hp = e.maxHp = 1e15; e.eva = 0; e.def = 0; G.enemies.push(e); return e; };"
       "G.speed = 0.0001;")


def test_default_on_and_menu_toggle(page):
    assert js(page, "dmgNumOn()") is True
    run(page, "renderMenu();")
    btn = page.locator('#mn-gfx button[data-act="dmgnum"]')
    assert '✓' in btn.inner_text()
    run(page, "document.querySelector('#mn-gfx button[data-act=\"dmgnum\"]').click();")
    assert js(page, "[dmgNumOn(), JSON.parse(localStorage.getItem('neonRonin_settings')).dmgNum]") == [False, False]
    assert '✗' in page.locator('#mn-gfx button[data-act="dmgnum"]').inner_text()
    page.reload(); page.wait_for_function("typeof S==='object' && typeof SET==='object'")
    assert js(page, "dmgNumOn()") is False                                                          # настройка устройства переживает перезагрузку


def test_off_hides_only_damage_numbers(page):
    run(page, MOB + "SET.dmgNum = false;")
    n = js(page, "(() => { const e = mk(); dealDamage(e, 1000, {noKb: true}); elemDmg(e, 'fire', 1000, 'fire', true); dealDamage(e, 1000, {src: 'wave', noKb: true}); return G.texts.filter(t => /^[0-9]/.test(t.txt)).length; })()")
    assert n == 0
    m = js(page, "(() => { G.texts.length = 0; const e = mk(); e.eva = 1; ST.acc = 0; dealDamage(e, 1000, {noKb: true}); return G.texts.map(t => t.txt); })()")
    assert m == ['Промах']                                                                          # служебные надписи остаются
    run(page, "SET.dmgNum = true; G.texts.length = 0;")
    assert js(page, "(() => { const e = mk(); dealDamage(e, 1000, {noKb: true}); return G.texts.length; })()") == 1


def _fps(browser, url, on):
    ctx, p = _open(browser, url); cdp = ctx.new_cdp_session(p); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
    p.evaluate(f"() => {{ SET.dmgNum = {str(on).lower()}; runCmd('unlock3'); travelTo(3); runCmd('tower'); runCmd('twcp 61'); towerEnter(61, 1); runCmd('twfloor 67'); G.god = true; GFX.mode = 'mid'; GFX.level = 1; hero.x = 2000; hero.y = 1700; }}")
    p.wait_for_timeout(4000)
    p.evaluate("() => { window.__iv = setInterval(() => { for (const e of G.enemies) { if (e.dead || e.x === undefined) continue; e.hp = e.maxHp; dealDamage(e, 10, {noKb: true, noProc: true}); applyElem(e, 'fire', 10, 'fire'); } }, 100); }")
    p.wait_for_timeout(1000)
    f = p.evaluate("() => new Promise(r => { let n = 0; const t0 = performance.now(); const k = () => { n++; if (performance.now() - t0 < 4000) requestAnimationFrame(k); else r(n / ((performance.now() - t0) / 1000)); }; requestAnimationFrame(k); })")
    ne = p.evaluate("() => [G.enemies.filter(e => !e.dead).length, G.texts.length]")
    ctx.close(); return f, ne


@pytest.mark.slow
def test_fps_crowd_numbers_off(browser, srv):
    med = lambda l: sorted(l)[1]
    a = [_fps(browser, srv, True) for _ in range(3)]; b = [_fps(browser, srv, False) for _ in range(3)]
    f0, f1 = med([x[0] for x in a]), med([x[0] for x in b])
    print('fps numbers on', f0, a[0][1], 'off', f1, b[0][1])
    assert f1 >= f0 * 0.9   # шум замера ±15%
