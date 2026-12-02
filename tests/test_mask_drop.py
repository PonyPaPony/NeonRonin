"""Куски маски Они: каждый горный босс роняет только свой кусок (один раз).
02.12 (решение PonyPaPony): первые 10 побед над боссом — 1%, дальше шанс растёт (в среднем ~40-я победа), 100-я — наверняка.
Жалоба «3-й и 4-й не падают» (13 ч фарма 3-го босса): бага в коде не было — был слишком низкий плоский шанс."""
from conftest import js, run, load_save

KILL = """(z, N) => { let n = 0, other = 0; for (let k = 0; k < N; k++) { S.masks = [false, false, false, false]; S.maskTry = [0, 0, 0, 0]; const e = makeBoss(z); G.enemies.push(e); killEnemy(e);
  if (S.masks[z - 1]) n++; if (S.masks.some((m, i) => m && i !== z - 1)) other++; G.enemies.length = 0; G.loot.length = 0; } return [n / N, other]; }"""
RUNS = """(z, R) => { let sum = 0, mx = 0; for (let r = 0; r < R; r++) { S.masks = [false, false, false, false]; S.maskTry = [0, 0, 0, 0]; let k = 0;
  while (!S.masks[z - 1] && k < 200) { k++; const e = makeBoss(z); G.enemies.push(e); killEnemy(e); G.enemies.length = 0; G.loot.length = 0; } sum += k; mx = Math.max(mx, k); } return [sum / R, mx]; }"""
SETUP = "runCmd('unlock3'); travelTo(3); G.speed = 0.0001; save = () => {};"


def test_first_ten_wins_one_percent_own_piece(page):
    run(page, SETUP)
    for z in (1, 2, 3, 4):
        rate, other = page.evaluate(f"({KILL})({z}, 3000)")
        assert other == 0
        assert 0.005 < rate < 0.016, (z, rate)
    assert js(page, "[MASK_P(1), MASK_P(10), +MASK_P(11).toFixed(4), +MASK_P(99).toFixed(4), MASK_P(100)]") == [0.01, 0.01, 0.0108, 0.0812, 1]


def test_average_about_40_and_guaranteed_by_100(page):
    run(page, SETUP)
    mean, mx = page.evaluate(f"({RUNS})(3, 1500)")
    assert 37 < mean < 43, mean
    assert mx <= 100


def test_counter_grows_and_resets_on_drop(page):
    run(page, SETUP + "S.masks = [false, false, false, false]; S.maskTry = [0, 0, 0, 0]; Math.random = () => 0.99;")
    r = js(page, "(() => { for (let k = 0; k < 5; k++) { const e = makeBoss(3); G.enemies.push(e); killEnemy(e); } return S.maskTry.join(); })()")
    assert r == '0,0,5,0'
    r = js(page, "(() => { S.maskTry[2] = 99; const e = makeBoss(3); G.enemies.push(e); killEnemy(e); return [S.masks[2], S.maskTry[2]]; })()")
    assert r == [True, 0]                                                                              # 100-я победа — наверняка
    r = js(page, "(() => { const e = makeBoss(3); G.enemies.push(e); killEnemy(e); return S.maskTry[2]; })()")
    assert r == 0                                                                                       # кусок уже есть — счётчик не растёт


def test_not_twice_and_not_outside_mountains(page):
    run(page, SETUP + "G.maskRate = 1;")
    assert js(page, "(() => { S.masks = [false, false, true, false]; const e = makeBoss(3); G.enemies.push(e); killEnemy(e); return S.masks.join(); })()") == 'false,false,true,false'
    run(page, "travelTo(2); save = () => {};")
    assert js(page, "(() => { S.masks = [false, false, false, false]; const e = makeBoss(3); G.enemies.push(e); killEnemy(e); return S.masks.join(); })()") == 'false,false,false,false'


def test_old_save_counts_past_wins(page, V6):
    d = dict(V6); d['masks'] = [True, False, False, False]; d['bossKills3'] = [50, 200, 30, 0]; d['unlock3'] = True; d.pop('maskTry', None)
    load_save(page, d)
    assert js(page, "S.maskTry.join()") == '0,99,30,0'


def test_forge_shows_wins_counter(page):
    run(page, SETUP + "S.masks = [true, false, false, false]; S.maskTry = [0, 4, 37, 0];")
    h = js(page, "aforgeHtml()")
    assert 'побед: 37' in h and 'побед: 4' in h and 'на 100-й' in h
