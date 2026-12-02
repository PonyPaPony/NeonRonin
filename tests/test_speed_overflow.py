"""02.12 (решение PonyPaPony, вариант 2): скорость атаки сверх предела отката 0,16 с переходит в урон героини — 1% → +0,5%.
Для всех источников скорости (Стремительность, душа, Ярость Они, Панцирь, пони); временные ускорения (Венец стихий, пони) — тоже."""
from conftest import js, run
from test_stand_2v import setup

PONY = "S.pets.owned.pony = {lvl: 50, xp: 0, picks: [1, 1, 1, 1, 1], x2: []}; S.pets.active = 'pony'; spawnPetEntity(); refreshPetFx(); refreshStats();"


def test_no_overflow_early(page):
    run(page, "refreshStats();")
    assert js(page, "[ST.atkCd > 0.16, ST.spdOver]") == [True, 0]


def test_endgame_overflow_gives_damage(page):
    setup(page, "физ. Ронин")
    run(page, "S.oni = false; refreshStats();")
    r = js(page, "(() => { const a = [ST.atkCd, ST.atkRaw, ST.spdOver, ST.dmg]; const old = SPD_OVER_K; return a; })()")
    cd, raw, over, dmg = r
    assert cd == 0.16 and raw < 0.16
    assert abs(over - (0.16 / raw - 1)) < 1e-9 and 0.3 < over < 0.45                                  # ~38% лишней скорости без Они
    run(page, "for (const k of JKEYS) S[k].ench = S[k].ench.filter(e => e.id !== 'haste'); refreshStats();")
    assert js(page, "ST.dmg") < dmg                                                                   # сняли Стремительность — урон упал


def test_pony_speed_goes_to_damage(page):
    setup(page, "физ. Ронин")
    run(page, "S.oni = false; refreshStats();")
    o0, d0, cd0 = js(page, "[ST.spdOver, ST.dmg, ST.critDmg]")
    run(page, PONY)
    o1, d1, cd1 = js(page, "[ST.spdOver, ST.dmg, ST.critDmg]")
    assert abs((1 + o1) / (1 + o0) - 1.10) < 1e-9                                                     # +4% +6% скорости
    assert abs(d1 / d0 - (1 + 0.5 * o1) / (1 + 0.5 * o0)) < 1e-9
    assert abs(cd1 - cd0 - 0.40) < 1e-9                                                               # крит. урон пони — без перелива


def test_dynamic_haste_overflow(page):
    setup(page, "физ. Ронин")
    run(page, "S.oni = false; refreshStats(); " + PONY + " G.enemies.length = 0; Math.random = () => 0.5; ST.critChance = 0;"
              "window.mk = () => { const e = makeEnemy('bruiser', hero.x + 80, hero.y, 1, false); e.hp = e.maxHp = 1e15; e.eva = 0; e.def = 0; G.enemies.push(e); return e; };"
              "window.hit = (e, f) => { const h = e.hp; f(e); return h - e.hp; };")
    r = js(page, "(() => { G.ponyHasteT = 0; const a = hit(mk(), e => dealDamage(e, 1000, {noKb: true, noProc: true})); G.ponyHasteT = G.time + 2;"
                 " const b = hit(mk(), e => dealDamage(e, 1000, {noKb: true, noProc: true})), p = hit(mk(), e => dealDamage(e, 1000, {small: true, noKb: true, noProc: true, src: 'pet'}));"
                 " G.ponyHasteT = 0; const p0 = hit(mk(), e => dealDamage(e, 1000, {small: true, noKb: true, noProc: true, src: 'pet'})); const o = ST.spdOver, raw = ST.atkRaw;"
                 " return [b / a, (1 + 0.5 * (0.16 * 1.06 / raw - 1)) / (1 + 0.5 * o), p / p0]; })()")
    assert abs(r[0] - r[1]) < 1e-3 and r[0] > 1.02                                                    # «Вихрь гривы» сверх предела → урон
    assert abs(r[2] - 1) < 1e-9                                                                       # питомцы — без


def test_forge_shows_overflow_row(page):
    setup(page, "физ. Ронин")
    run(page, "S.oni = false; refreshStats(); openForge(); renderForge();")
    assert 'Скорость сверх предела' in js(page, "document.getElementById('f-stats').textContent")
