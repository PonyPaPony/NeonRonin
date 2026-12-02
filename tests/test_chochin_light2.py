"""02.12: свет Тётина усиливает весь урон героини по цели в свете — катана, стихии (тики), реакции, цепь; питомцев — нет.
«Ясный свет» (+крит. урон в свете) — везде, где есть крит, в том числе тики горения."""
from conftest import js, run
from test_chochin import BASE

# правая ветка «Ночной огонёк»: Ночное зрение, Ночная охота (+10% в свете), Тепло фонаря, Ясный свет (+25% крит. урона), Духи, Счётчик душ
RIGHT = "own(50, [1, 1, 1, 1, 1, 1]); for (let i = 0; i < 60; i++) updatePet(0.016);"
TGT = ("G.enemies.length = 0; window.mk = far => { const e = makeEnemy('bruiser', G.pet.x + (far ? 600 : 60), G.pet.y, 1, false); e.hp = e.maxHp = 1e15; e.eva = 0; e.def = 0; e.elem = null; G.enemies.push(e); return e; };"
       "window.hit = (e, f) => { const h = e.hp; f(e); return h - e.hp; }; Math.random = () => 0.5;")


def ratio(page, body):
    """урон по цели в свете / урон по такой же цели вне света"""
    return js(page, f"(() => {{ const f = {body}; const a = hit(mk(false), f), b = hit(mk(true), f); return a / b; }})()")


def test_light_reaches_dummy(page):
    run(page, BASE + RIGHT + "travelTo(1); hero.x = 790 - 90; hero.y = 1740; spawnPetEntity(); for (let i = 0; i < 90; i++) updatePet(0.016);")
    assert js(page, "(() => { const d = G.enemies.find(e => e.dummy); return !!d && inLight(d.x, d.y); })()") is True


def test_light_boosts_katana_and_elements(page):
    run(page, BASE + RIGHT + TGT + "ST.critChance = 0;")
    assert abs(ratio(page, "e => dealDamage(e, 1000, {noKb: true, noProc: true})") - 1.1) < 1e-6                    # катана
    assert abs(ratio(page, "e => elemDmg(e, 'fire', 1000, 'fire')") - 1.1) < 1e-6                                 # тик горения/яда, урон льда
    assert abs(ratio(page, "e => dealDamage(e, 1000, {el: 'thunder', src: 'chain', noProc: true, noKb: true, noCrit: true})") - 1.1) < 1e-6   # цепь
    assert abs(ratio(page, "e => dealDamage(e, 1000, {src: 'react', noProc: true, noKb: true, noCrit: true})") - 1.1) < 1e-6                # реакция (Пар)
    assert abs(ratio(page, "e => { applyElem(e, 'fire', 0, 'fire', {dps: 1000}); e.st.fire.tick = 0; elemTick(e, 0.001); }") - 1.1) < 1e-6   # тик горения через elemTick


def test_light_skips_pets(page):
    run(page, BASE + RIGHT + TGT + "ST.critChance = 0;")
    assert abs(ratio(page, "e => dealDamage(e, 1000, {small: true, noProc: true, noKb: true, src: 'pet'})") - 1) < 1e-6
    assert abs(ratio(page, "e => dealDamage(e, 1000, {small: true, noProc: true, noKb: true, src: 'petult'})") - 1) < 1e-6


def test_light_crit_on_burn_tick(page):
    run(page, BASE + RIGHT + TGT + "ST.critChance = 1;")
    cd = js(page, "ST.critDmg")
    r = ratio(page, "e => { applyElem(e, 'fire', 0, 'fire', {dps: 1000}); e.st.fire.tick = 0; elemTick(e, 0.001); }")
    assert abs(r - 1.1 * (cd + 0.25) / cd) < 1e-6
    r2 = ratio(page, "e => dealDamage(e, 1000, {noKb: true, noProc: true})")                                        # крит катаны — как и было
    assert abs(r2 - 1.1 * (cd + 0.25) / cd) < 1e-6


def test_no_light_without_chochin(page):
    run(page, BASE + RIGHT + TGT + "ST.critChance = 0; S.pets.owned.cat = {lvl: 20, xp: 0, picks: [], x2: []}; S.pets.active = 'cat'; spawnPetEntity(); refreshPetFx();")
    assert js(page, "(() => { const e = mk(false); return hit(e, e => elemDmg(e, 'fire', 1000, 'fire')); })()") == 1000
