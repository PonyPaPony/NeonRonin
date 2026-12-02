"""02.12, мелочи А1–А8 и Б (аудит)."""
from conftest import js, run, load_save

MOB = ("G.speed = 0.0001; G.enemies = G.enemies.filter(e => e.dummy); Math.random = () => 0.5;"
       "window.mk = (dx = 80, dy = 0) => { const e = makeEnemy('bruiser', hero.x + dx, hero.y + dy, 1, false); e.hp = e.maxHp = 1e15; e.eva = 0; e.def = 0; e.elem = null; G.enemies.push(e); return e; };")


def test_a1_burn_not_to_dummy(page):
    run(page, MOB + "ensureDummy(); const d = G.enemies.find(e => e.dummy); hero.x = d.x - 60; hero.y = d.y; const e = mk(0, 0); e.x = d.x + 40; e.y = d.y; window.__d = d; window.__e = e;")
    r = js(page, "(() => { applyElem(__e, 'fire', 100, 'fire', {dps: 100}); elemSpread(__e); return !!(__d.st && __d.st.fire && __d.st.fire.t > 0); })()")
    assert r is False


def test_a2_toxic_chain_cooldown_and_text(page):
    run(page, MOB + "G.texts.length = 0;")
    r = js(page, "(() => { const a = mk(80), b = mk(120); applyElem(a, 'poison', 100, 'poison', {dps: 100}); vToxicChain([a, b]); const n1 = G.texts.filter(t => t.txt.startsWith('Токсичный')).length; const pb1 = !!a.st.pb;"
                 " a.st.pb = null; applyElem(a, 'poison', 100, 'poison', {dps: 100}); vToxicChain([a, b]); return [n1, pb1, !!a.st.pb]; })()")
    assert r == [1, True, False]                                                                      # одна надпись; повтор в откате — без разряда


def test_a3_a4_shell_hud_and_glow(page):
    run(page, "G.shellN = 5; ST.shellR = 0.05; G.speed = 0.0001;")
    page.wait_for_timeout(300)
    assert page.errors == []


def test_a5_rune_shield_not_cut_at_base(page):
    run(page, "G.speed = 1; hero.x = 300; hero.y = 1700; hero.shield = ST.shieldMax + 5000; window.__s = hero.shield;")
    page.wait_for_timeout(300)
    assert js(page, "hero.shield >= __s - 1") is True


def test_a6_shade_and_breath_reset_on_travel(page):
    run(page, "G.shadeCrit = G.time + 99; G.breathT = G.time + 99; travelTo(1);")
    assert js(page, "[G.shadeCrit, G.breathT <= G.time]") == [0, True]


def test_a7_split_parts_one_hit(page):
    run(page, "G.speed = 0.0001; zamerStart(60); const e = makeEnemy('bruiser', hero.x + 3000, hero.y, 1, false); e.hp = e.maxHp = 1e15; G.enemies.push(e); zamerHit(e, 'wave', 100, false); zamerHit(e, 'wave_el', 50, false); zamerHit(e, 'chain', 30, false);")
    assert js(page, "G.zm.hits") == 2


def test_a8_back91_survives_reload(page):
    run(page, "runCmd('unlock3'); travelTo(3); runCmd('tower'); runCmd('twcp 91'); towerEnter(91, 1); runCmd('twfloor 100'); G.god = true; G.speed = 0.0001;"
              "for (const e of G.enemies) e.dead = true; G.enemies.length = 0; G.tw.boss = null; G.tw.bossPending = false; towerUpdate(0.016); G.tw.clearT = 0; towerUpdate(0.016); save();")
    assert js(page, "[G.tw.state, S.tower.run.top]") == ['top', 1]
    page.reload(); page.wait_for_function("typeof S==='object' && typeof G==='object' && typeof hero==='object'", timeout=15000)
    run(page, "G.speed = 0.0001; towerEnter(91, 1);")                                                # закрыла игру внутри — заход продолжается через портал
    assert js(page, "[G.tw.state, G.tw.floor]") == ['top', 100]
    run(page, "hero.x = TW_BACK.x; hero.y = TW_BACK.y; towerUpdate(0.016);")
    assert js(page, "[G.tw.floor, S.tower.run.top]") == [91, 0]


def test_b_limits_and_cleanup(page):
    assert js(page, "[typeof T5, 'drum' in PET_ULT_CD, 'rainbow' in PET_ULT_CD, 'refund' in PET_ULT_CD]") == ['undefined', False, False, False]
    assert js(page, "(() => { SOULFX.length = 0; for (let i = 0; i < 20; i++) soulBurst('255,255,255', 100); return SOULFX.length; })()") == 300
