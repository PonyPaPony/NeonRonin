"""Мировой босс — шаг 7: древние зачарования — 10 древних фрагментов → случайная чара без повторов (6 видов),
обычные слоты, эффекты: урон по боссам/мобам (только героиня), двойной удар, снижение урона с общим потолком,
второй шанс (раз в 10 мин, не в Башне), восстановление HP с откатом."""
from conftest import js, run

PREP = "fixWb(); S.w.rank = 4; S.a.rank = 4; S.forge = 10; S.gold = 1e15; S.w.ench = [null, null, null, null]; S.a.ench = [null, null, null, null]; refreshStats();"


def test_unlock_without_repeats(page):
    run(page, PREP + "S.wb.frA = 70;")
    ids = js(page, "(() => { const r = []; for (let i = 0; i < 7; i++) r.push(wbAncUnlock()); return r; })()")
    assert len(set(ids[:6])) == 6 and ids[6] is None
    assert js(page, "[S.wb.frA, S.wb.anc.length]") == [10, 6]


def test_unlock_needs_10(page):
    run(page, PREP + "S.wb.frA = 9;")
    assert js(page, "[wbAncUnlock(), S.wb.anc.length]") == [None, 0]


def test_forge_button_confirm(page):
    run(page, PREP + "S.wb.frA = 10; G.forgeTab = 'w'; openForge();")
    page.click('#forge [data-act="ancopen"]')
    assert js(page, "S.wb.anc.length") == 0
    page.wait_for_timeout(400)
    page.click('#forge [data-act="ancopen"]')
    assert js(page, "[S.wb.anc.length, S.wb.frA]") == [1, 0]


def test_only_unlocked_in_select_and_not_in_tower(page):
    run(page, PREP + "S.wb.anc = ['ancBoss']; G.forgeTab = 'w'; openForge();")
    opts = js(page, "[...document.querySelectorAll('#sel-w-0 option')].map(o => o.value)")
    assert 'ancBoss' in opts and 'ancMob' not in opts and 'ancDouble' not in opts
    run(page, "closeForge(); runCmd('unlock3'); runCmd('tower'); towerEnter(1, 1); G.forgeTab = 'w'; openForge();")
    opts = js(page, "[...document.querySelectorAll('#sel-w-0 option')].map(o => o.value)")
    assert 'ancBoss' not in opts


def test_boss_mob_damage_hero_only(page):
    run(page, PREP + "S.w.ench[0] = { id: 'ancBoss', t: 5, v: 20 }; S.w.ench[1] = { id: 'ancMob', t: 5, v: 30 }; refreshStats();")
    r = js(page, "[ancMul({ boss: true }, 'katana'), ancMul({}, 'katana'), ancMul({ mini: true }, 'fire'), ancMul({ boss: true }, 'pet'), ancMul({}, 'petult')]")
    assert r == [1.2, 1.3, 1.2, 1, 1]


def test_double_strike(page):
    run(page, PREP + "S.w.ench[0] = { id: 'ancDouble', t: 5, v: 100 }; refreshStats(); G.speed = 0.0001;")
    r = js(page, "(() => { const e = makeEnemy('bruiser', hero.x + 900, hero.y, 1, false); e.hp = e.maxHp = 1e12; e.eva = 0; e.def = 0; G.enemies.push(e); let n = 0; const f = dpsHit; dpsHit = (...a) => { n++; return f(...a); }; dealDamage(e, 100, { noKb: true, noCrit: true }); dpsHit = f; return n; })()")
    assert r == 2
    r = js(page, "(() => { const e = makeEnemy('bruiser', hero.x + 900, hero.y, 1, false); e.hp = e.maxHp = 1e12; e.eva = 0; G.enemies.push(e); let n = 0; const f = dpsHit; dpsHit = (...a) => { n++; return f(...a); }; dealDamage(e, 100, { noKb: true, noCrit: true, src: 'wave' }); dpsHit = f; return n; })()")
    assert r == 1                                                                   # только удар катаны


def test_reduce_capped_with_armor(page):
    run(page, PREP + "S.a.ench[0] = { id: 'ancReduce', t: 5, v: 30 }; refreshStats();")
    r = js(page, "[ST.ancRed, (1 - ST.reduce) * (1 - ST.ancRed) >= 0.2 - 1e-9]")
    assert r == [0.25, True]                                                        # своя часть ≤ 25%, вместе с бронёй ≤ 80%
    run(page, "S.a.rank = 12; S.soul.def = 20; refreshStats();")
    assert js(page, "(1 - ST.reduce) * (1 - ST.ancRed) >= 0.2 - 1e-9") is True


def test_revive_once_per_10_min_not_in_tower(page):
    run(page, PREP + "S.a.ench[0] = { id: 'ancRevive', t: 5, v: 100 }; refreshStats(); S.inv.scroll = 0; G.god = false; hero.iframe = 0; hero.dashT = 0;")
    assert js(page, "(() => { hero.hp = 1; damageHero(1e9); return [hero.dead, hero.hp === ST.maxHp * 0.5]; })()") == [False, True]
    run(page, "hero.iframe = 0; hero.hp = 1; damageHero(1e9);")
    assert js(page, "hero.dead") is True                                            # откат 10 минут


def test_heal_on_hit_with_cooldown(page):
    run(page, PREP + "S.a.ench[0] = { id: 'ancHeal', t: 5, v: 100 }; refreshStats(); G.god = false; ST.reduce = 0; hero.hp = ST.maxHp = 1000; hero.shield = 0;")
    r = js(page, "(() => { hero.iframe = 0; damageHero(100); const a = hero.hp; hero.iframe = 0; damageHero(100); const b = hero.hp; return [a, b, ST.ancHealCd]; })()")
    assert r[0] > 900 and r[1] < r[0] and r[2] == 3                                  # первый удар — +8%, второй сразу — откат
