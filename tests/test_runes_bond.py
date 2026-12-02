"""Руны 2а, задача 6: «Узы» — второй навык питомца на уровнях ветки, место руны решает какие, ранг — силу."""
from conftest import js, run

BASE = ("runCmd('unlock3'); S.tower.unlocked = true; travelTo(3); fixSlots(); refreshStats(); G.speed = 0.0001;"
        "S.pets.owned.cat = {lvl: 43, xp: 0, picks: [0, 0, null, null, null, null]}; S.pets.active = 'cat'; fixPets(); refreshPetFx(); refreshStats();")
R = "{id:'%s', r:%d, f:[0,0,0,0,0,0]}"


def test_bond_unlocks_second_pick(page):
    run(page, BASE + "S.pets.owned.cat.x2 = [null, 1];")
    assert js(page, "PFX.atkDmg || 0") == 0                          # без руны второй выбор хранится, но не действует
    run(page, f"S.runes.w[0] = {R % ('bond', 0)}; refreshPetFx(); refreshStats();")
    assert abs(js(page, "PFX.atkDmg") - 0.6 * 0.4) < 1e-9 and js(page, "PFX.atkN") == 1
    assert abs(js(page, "PFX.gold") - 0.10) < 1e-9                    # основной выбор — в полную силу (02.12: золото +4% и +6%)
    run(page, "S.runes.w[0].r = 5; refreshPetFx();")
    assert abs(js(page, "PFX.atkDmg") - 0.6) < 1e-9


def test_bond_place_tiers(page):
    run(page, BASE)
    run(page, f"S.runes.a[0] = {R % ('bond', 5)}; refreshPetFx();")
    assert js(page, "Object.keys(bondTiers()).map(Number)") == [2, 3]
    run(page, f"S.runes.a[0] = null; S.ring.lvl = 1; S.runes.j[0] = {R % ('bond', 5)}; refreshPetFx();")
    assert js(page, "Object.keys(bondTiers()).map(Number)") == [4]
    run(page, f"S.runes.w[0] = {R % ('bond', 2)}; refreshPetFx();")
    assert js(page, "bondTiers()") == {'0': 2, '1': 2, '4': 5}         # ульта (индекс 5) — никогда


def test_bond_int_round(page):
    run(page, BASE + "S.pets.owned.imp = {lvl: 43, xp: 0, picks: [0, 0, 0, 0, 0, null], x2: [null, null, null, null, 1]}; S.pets.active = 'imp'; S.ring.lvl = 1;" + f"S.runes.j[0] = {R % ('bond', 0)}; refreshPetFx();")
    assert js(page, "PFX.atkN") == 1                                   # «Пекло» бесёнка: когти +2 цели × 0,4 → не меньше 1 (целое)
