"""Скины питомцев, этап 1 (03.12): облик + вторая ульта (★50 другой ветки, откат ×1,5), Зебре — +6 меток реакций,
смена только в безопасной зоне, награда пула Мирового босса на выбор, сохранение."""
from conftest import js, run

OWN = ("window.own = (sp, lvl, picks) => { S.pets.owned[sp] = {lvl, xp: 0, picks: picks || [], x2: []}; S.pets.active = sp; spawnPetEntity(); refreshPetFx(); refreshStats(); };"
       "G.speed = 0.0001;")


def test_skin_data_and_pool(page):
    r = js(page, "[Object.keys(PET_SKINS).length, PET_SKINS.pony.name, PET_SKINS.pony.marks, Object.keys(WB_POOL).join()]")
    assert r == [6, 'Зебра', 6, 'byakko,skin_pony,skin_panda,skin_cat,skin_kitsune,skin_tanuki,skin_imp']


def test_exchange_by_choice(page):
    run(page, "runCmd('unlock3'); fixWb(); S.wb.frM = 150;")
    assert js(page, "[wbExchange('skin_pony'), S.wb.frM, petSkinHas('pony'), S.pets.eggs.some(e => e.sp === 'byakko')]") == [True, 80, True, False]
    assert js(page, "[wbExchange('skin_pony'), S.wb.frM]") == [False, 80]        # без повторов
    assert js(page, "[wbExchange('nope'), S.wb.frM]") == [False, 80]
    run(page, "openTravel(); G.travelTab = 'wb'; renderTravel();")
    page.click('[data-act="wbswap"][data-id="skin_panda"]')
    assert js(page, "petSkinHas('panda')") is False                               # первое нажатие — «Точно?»
    page.wait_for_timeout(400)
    page.click('[data-act="wbswap"][data-id="skin_panda"]')
    assert js(page, "[petSkinHas('panda'), S.wb.frM]") == [True, 10]


def test_second_ult_and_zebra_marks(page):
    run(page, OWN + "S.pets.skins.pony = 1; own('pony', 50, [0, 0, 0, 0, 0, 0]);")
    assert js(page, "[PFX.ult, PFX.ult2 || null, PFX.rmarkUp]") == ['stars', None, 2]
    run(page, "petSkinToggle('pony');")
    assert js(page, "[petSkinOn('pony'), PFX.ult, PFX.ult2, PFX.rmarkUp]") == [True, 'stars', 'rush', 8]
    run(page, "S.pets.owned.pony.lvl = 49; refreshPetFx();")
    assert js(page, "[PFX.ult2 || null, PFX.rmarkUp]") == [None, 8]              # вторая ульта — с 50 ур., метки — сразу


def test_second_ult_fires_with_own_cooldown(page):
    run(page, OWN + "S.pets.skins.pony = 1; own('pony', 50, [0, 0, 0, 0, 0, 0]); S.pets.owned.pony.skin = true; refreshPetFx();"
              "const e = makeEnemy('bruiser', hero.x + 300, hero.y, 1, false); e.hp = e.maxHp = 1e12; G.enemies.push(e);"
              "G.pet.ultT = 1e9; updatePetUlt2(0.016, G.pet, PFX); G.pet.s2.ultT = 0; updatePetUlt2(0.016, G.pet, PFX);")
    r = js(page, "[(G.ponyRushT || 0) > G.time, Math.round(G.pet.s2.ultT), Math.round(runePetCd('rush') * 1.5), G.pet.ultT]")
    assert r[0] is True and r[1] == r[2] and r[3] > 1e8                           # первая ульта не тронута


def test_second_ult_does_not_cut_first(page):
    run(page, OWN + "S.pets.skins.cat = 1; own('cat', 50, [0, 0, 0, 0, 0, 0]); S.pets.owned.cat.skin = true; refreshPetFx();"
              "const e = makeEnemy('bruiser', hero.x + 300, hero.y, 1, false); e.hp = e.maxHp = 1e12; G.enemies.push(e);"
              "G.pet.ultT = 0; updatePetUlt(0.016, G.pet, PFX); updatePetUlt2(0.016, G.pet, PFX); G.pet.s2.ultT = 0; updatePetUlt2(0.016, G.pet, PFX);")
    assert js(page, "[PFX.ult, PFX.ult2, G.goldRush > 0, G.pet.s2.ultOn > 0]") == ['goldrush', 'frenzy', True, True]
    run(page, "G.pet.s2.ultOn = 0.01; updatePetUlt2(0.05, G.pet, PFX);")         # «Кошачий азарт» закончился
    assert js(page, "G.goldRush > 0") is True                                       # «Золотая лихорадка» продолжается


def test_toggle_only_in_safe_zone(page):
    run(page, OWN + "S.pets.skins.panda = 1; own('panda', 10, []); hero.x = CFG.BASE_X + 400;")
    assert js(page, "[petSkinToggle('panda'), petSkinOn('panda')]") == [False, False]
    run(page, "hero.x = 600;")
    assert js(page, "[petSkinToggle('panda'), petSkinOn('panda')]") == [True, True]
    assert js(page, "petSkinToggle('cat')") is False                               # нет питомца/скина


def test_no_second_ult_in_tower(page):
    run(page, OWN + "S.pets.skins.pony = 1; own('pony', 50, [0, 0, 0, 0, 0, 0]); S.pets.owned.pony.skin = true; refreshPetFx(); runCmd('unlock3'); runCmd('tower'); towerEnter(1, 1);")
    assert js(page, "[PFX.ult, PFX.ult2 || null]") == ['stars', None]


def test_skins_saved_and_sanitized(page):
    run(page, OWN + "S.pets.skins.pony = 1; own('pony', 20, []); S.pets.owned.pony.skin = true; save();")
    page.reload(); page.wait_for_function("typeof S==='object' && typeof hero==='object'")
    assert js(page, "[petSkinHas('pony'), petSkinOn('pony')]") == [True, True]
    run(page, "S.pets.skins = { pony: 1, bogus: 1 }; S.pets.owned.cat = {lvl: 5, xp: 0, picks: [], x2: [], skin: true}; fixPets();")
    assert js(page, "[Object.keys(S.pets.skins).join(), S.pets.owned.cat.skin]") == ['pony', False]
    run(page, "S.pets.skins = 'x'; fixPets();")
    assert js(page, "typeof S.pets.skins") == 'object'


def test_skin_drawings_and_nursery(page):
    run(page, OWN + "S.pets.skins = {pony: 1, panda: 1}; own('panda', 40, []); own('pony', 50, [1, 1, 1, 1, 1, 1]); S.pets.owned.pony.skin = S.pets.owned.panda.skin = true;")
    run(page, "for (const sp of Object.keys(PET_SKINS)) { S.pets.skins[sp] = 1; S.pets.owned[sp] = S.pets.owned[sp] || {lvl: 1, xp: 0, picks: [], x2: []}; S.pets.owned[sp].skin = true; }"
              "const c = document.createElement('canvas').getContext('2d'); window.__n = 0; for (const sp of Object.keys(PET_SKINS)) for (let f = 0; f < 3; f++) for (const sl of [false, true]) { drawPetBody(c, sp, f, 1, {moving: true, hop: 1, happy: false, sleep: sl, blink: false}); window.__n++; }")
    assert js(page, "window.__n") == 36
    run(page, "openPets(); G.petSel = 'pony'; renderPets();")
    html = js(page, "document.querySelector('#pt-mid').innerHTML")
    assert 'Скин «Зебра»' in html and 'Звездопад' in html and 'data-act="pskin"' in html
