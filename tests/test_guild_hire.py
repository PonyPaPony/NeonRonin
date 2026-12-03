"""Гильдия, этап 4: найм на порогах (5% × k, не больше одного за босса) и за победу (100% − 5% × занятые места), слава (+1 порог, +3 победа),
окно Гильдии (список, скамья, отпустить со вторым нажатием, взять со скамьи вместо, Искатель с собой)."""
from conftest import js, run

PREP = ("runCmd('unlock3'); fixWb(); S.wb.force = true; for (let i = 0; i < 4; i++) wbDay().zt[i] = 999; G.speed = 0.0001;")
ENTER = " wbEnter(); window.B = G.wb.boss; hero.x = WB.CX - 250; hero.y = WB.CY;"


def test_threshold_gives_fame(page):
    run(page, PREP + ENTER + "B.hp = B.maxHp * 0.81; dealDamage(B, B.maxHp * 0.5, {noKb: true, noEva: true, noCrit: true}); update(0.016);")
    assert js(page, "S.guild.fame") == 1


def test_hire_roll_guest_joins(page):
    run(page, PREP + "runCmd('guild 2');" + ENTER + "window.a = wbGuest(); allySpawn(a, hero.x, hero.y); Math.random = () => 0.01; window.ok = wbHireRoll(2, a);")
    r = js(page, "[ok, a.guest, a.id > 0, S.guild.adv.includes(a), wbDay().hire, S.guild.st.hired]")
    assert r == [True, None, True, True, True, 1]
    run(page, "window.b = wbGuest(); window.ok2 = wbHireRoll(4, b);")
    assert js(page, "[ok2, S.guild.adv.length]") == [False, 1]      # не больше одного за босса


def test_hire_chance_by_threshold(page):
    run(page, PREP + "runCmd('guild 2');" + ENTER + "Math.random = () => 0.12; window.hr1 = wbHireRoll(2, wbGuest()); window.hr2 = wbHireRoll(3, wbGuest());")
    assert js(page, "[hr1, hr2]") == [False, True]                    # 10% < 0,12 < 15%


def test_no_hire_without_guild(page):
    run(page, PREP + ENTER + "Math.random = () => 0; window.r = wbHireRoll(4, wbGuest()); wbBossKilled(B);")
    assert js(page, "[r, S.guild.adv.length + S.guild.bench.length, S.guild.fame]") == [False, 0, 3]


def test_hire_on_kill_chance_by_slots(page):
    run(page, PREP + "runCmd('guild 5'); for (let i = 0; i < 5; i++) runCmd('adv guard');" + ENTER + "Math.random = () => 0.76; wbBossKilled(B);")
    assert js(page, "[S.guild.bench.length, wbDay().hire]") == [0, False]    # 5 занято → 75%
    run(page, "wbDay().killed = false; G.wb.boss = B; B.dead = false; Math.random = () => 0.74; wbBossKilled(B);")
    assert js(page, "[S.guild.bench.length, wbDay().hire, S.guild.fame]") == [1, True, 6]     # места нет — на скамью


def test_hire_flag_saved_per_day(page):
    run(page, PREP + "fixWb(); wbDay().hire = true; save();")
    page.reload(); page.wait_for_function("typeof S==='object' && S.guild")
    assert js(page, "wbDay().hire") is True


def test_guild_window_open_and_release_confirm(page):
    run(page, "runCmd('unlock3'); runCmd('guild 2'); runCmd('adv hunter 3 20'); runCmd('adv seeker 5 30'); openGuild();")
    assert js(page, "[G.villageOpen, G.vGuild, document.querySelector('#vl-guild').classList.contains('hidden'), document.querySelectorAll('#vl-guild .gl-c').length]") == [True, True, False, 2]
    page.click('#vl-guild [data-act=grel] >> nth=0')
    assert js(page, "S.guild.adv.length") == 2                       # первое нажатие — «Точно отпустить?»
    page.wait_for_timeout(350); page.click('#vl-guild [data-act=grel] >> nth=0')
    assert js(page, "S.guild.adv.map(a => a.role)") == ['seeker']
    page.click('#vl-guild [data-act=gtake]')
    assert js(page, "S.guild.seeker === S.guild.adv[0].id") is True
    page.click('#vl-guild [data-act=gback]')
    assert js(page, "[G.vGuild, document.querySelector('.vl-body').classList.contains('hidden')]") == [False, False]


def test_bench_promote_when_free_and_swap(page):
    run(page, "runCmd('unlock3'); runCmd('guild 1'); runCmd('adv guard'); runCmd('adv fighter 5 40'); openGuild();")
    assert js(page, "[S.guild.adv[0].role, S.guild.bench[0].role]") == ['guard', 'fighter']
    page.click('#vl-guild [data-act=grepl]'); page.click('#vl-guild [data-act=gswap]')
    assert js(page, "[S.guild.adv.map(a => a.role), S.guild.bench.length]") == [['fighter'], 0]
    run(page, "runCmd('guild 2'); runCmd('adv guard'); S.village.steps.guild = 2; S.guild.bench.push(S.guild.adv.pop()); S.guild.bench[0].until = Date.now() + 864e5; renderVillage();")
    page.click('#vl-guild [data-act=gin]')
    assert js(page, "[S.guild.adv.length, S.guild.bench.length]") == [2, 0]


def test_guild_circle_opens_window(page):
    run(page, "runCmd('unlock3'); runCmd('guild 1'); G.speed = 1; hero.x = GUILD_C.x; hero.y = GUILD_C.y;")
    page.wait_for_timeout(300)
    assert js(page, "[G.inGuildCircle, G.vGuild, G.villageOpen]") == [True, True, True]
    run(page, "hero.x = GUILD_C.x; hero.y = GUILD_C.y - 300;"); page.wait_for_timeout(300)
    assert js(page, "[G.inGuildCircle, G.villageOpen]") == [False, False]
    assert 'wbguild' not in js(page, "(fixWb(), S.wb.force = true, wbTabHtml())")


def test_guild_card_texts(page):
    run(page, "runCmd('unlock3'); runCmd('guild 1'); runCmd('adv hunter 5 50');")
    h = js(page, "advCardHtml(S.guild.adv[0], false)")
    assert 'обойма 50 выстрелов' in h and 'урон по боссу и элите +20%' in h and 'Легенда' in h
