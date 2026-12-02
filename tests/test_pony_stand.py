"""Этап 4: замер боевого пони на стенде 2в (Сютэн-додзи, только босс): без питомца / пони A «Стихии» / пони B «Клинок».
Запуск: pytest tests/test_pony_stand.py -m slow -s"""
import pytest
from conftest import run
from test_stand_2v import setup, fight

PETS = {"без питомца": None, "пони A": [0, 0, 0, 0, 0, 0], "пони B": [1, 1, 1, 1, 1, 1]}


@pytest.mark.slow
@pytest.mark.parametrize("build", ["физ. Ронин", "Аватар"])
def test_pony_stand(page, build):
    res = {}
    for name, picks in PETS.items():
        setup(page, build)
        if picks:
            run(page, f"S.pets.owned.pony = {{lvl: 50, xp: 0, picks: {picks}, x2: []}}; S.pets.active = 'pony'; spawnPetEntity(); refreshPetFx(); refreshStats();")
        r = fight(page, 'boss')
        res[name] = r and r['bossDps']
        print(build, name, f"{(r['bossDps'] or 0) / 1e6:.0f} M/с" if r else r, "· источники:", r and {k: round(v / 1e6) for k, v in sorted((r['src'] or {}).items(), key=lambda kv: -kv[1])[:5]})
    base = res["без питомца"]
    for name in ("пони A", "пони B"):
        print(build, name, f"{res[name] / base * 100 - 100:+.0f}% к базе")
    assert all(res.values())
