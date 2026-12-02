"""02.12: танец теней кладёт стихии оружия (огонь, яд, лёд) на задетых врагов; сам удар — физический."""
from conftest import js, run


def test_shadow_dance_applies_weapon_elements(page):
    run(page, "G.speed = 0.0001; G.enemies = G.enemies.filter(e => e.dummy); S.w.rank = Math.max(4, S.w.rank); fixSlots();"
              "S.w.ench[0] = { id: 'burn', t: 5, v: 50 }; S.w.ench[1] = { id: 'poison', t: 5, v: 40 }; refreshStats(); hero.shadowCd = 0;"
              "window.mk = dx => { const e = makeEnemy('bruiser', hero.x + dx, hero.y, 1, false); e.hp = e.maxHp = 1e15; e.eva = 0; e.def = 0; e.elem = null; G.enemies.push(e); return e; };")
    r = js(page, "(() => { const src = mk(60), a = mk(150), b = mk(200); shadowDance(src); return [a, b].map(x => [!!(x.st && x.st.fire && x.st.fire.n > 0), !!(x.st && x.st.poison && x.st.poison.n > 0)]); })()")
    assert r == [[True, True], [True, True]]
