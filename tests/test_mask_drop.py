"""02.12: куски маски Они — каждый горный босс роняет только свой кусок, шанс ~1% (пони «Чутьё на маски» ×1,25).
Жалоба «3-й и 4-й не падают» (13 ч фарма 3-го босса): в коде дроп работает — проверка, чтобы так и осталось."""
from conftest import js, run

KILL = """(z, N) => { let n = 0, other = 0; for (let k = 0; k < N; k++) { S.masks = [false, false, false, false]; const e = makeBoss(z); G.enemies.push(e); killEnemy(e);
  if (S.masks[z - 1]) n++; if (S.masks.some((m, i) => m && i !== z - 1)) other++; G.enemies.length = 0; G.loot.length = 0; } return [n / N, other]; }"""


def test_each_mountain_boss_drops_own_piece(page):
    run(page, "runCmd('unlock3'); travelTo(3); G.speed = 0.0001;")
    for z in (1, 2, 3, 4):
        rate, other = page.evaluate(f"({KILL})({z}, 3000)")
        assert other == 0
        assert 0.005 < rate < 0.016, (z, rate)


def test_mask_piece_not_twice_and_not_outside_mountains(page):
    run(page, "runCmd('unlock3'); travelTo(3); G.speed = 0.0001; G.maskRate = 1;")
    assert js(page, "(() => { S.masks = [false, false, true, false]; const e = makeBoss(3); G.enemies.push(e); killEnemy(e); return S.masks.join(); })()") == 'false,false,true,false'
    assert js(page, "(() => { S.masks = [false, false, false, false]; const e = makeBoss(4); G.enemies.push(e); killEnemy(e); return S.masks.join(); })()") == 'false,false,false,true'
    run(page, "travelTo(2);")
    assert js(page, "(() => { S.masks = [false, false, false, false]; const e = makeBoss(3); G.enemies.push(e); killEnemy(e); return S.masks.join(); })()") == 'false,false,false,false'
