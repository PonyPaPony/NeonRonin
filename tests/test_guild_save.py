"""Гильдия авантюристов, этап 1: данные (S.guild), авантюристы, редкость, слава, скамья, постройка «Гильдия» (5 шагов), миграция."""
from conftest import js, run, load_save, travel

PREP = "runCmd('unlock3'); godVillage(); S.village.steps.guild = 2; fixGuild();"


def test_new_save_has_guild(page):
    r = js(page, "[typeof S.guild, S.guild.adv.length, S.guild.bench.length, S.guild.fame, S.guild.nid, S.guild.seeker, guildSlots()]")
    assert r == ['object', 0, 0, 0, 1, None, 0]


def test_make_adventurer_fields(page):
    run(page, PREP)
    r = js(page, "(() => { const a = advMake({ role: 'hunter', rar: 3, lvl: 12 }); return [a.role, a.rar, a.lvl, a.xp, a.g.join(), typeof a.name, typeof a.nick, a.id, S.guild.nid]; })()")
    assert r[:5] == ['hunter', 3, 12, 0, '1,1,1'] and r[5] == r[6] == 'string' and r[8] == r[7] + 1
    # мико — всегда девушка, уровень не выше предела редкости
    r = js(page, "(() => { const out = []; for (let i = 0; i < 30; i++) { const a = advMake({ role: 'support', rar: 0, lvl: 99 }); out.push(a.fem && ADV_NAMES_F.includes(a.name) && a.lvl === 20); } return out.every(Boolean); })()")
    assert r is True


def test_level_caps_by_rarity(page):
    assert js(page, "ADV_RAR.map(r => r.cap)") == [20, 25, 30, 35, 40, 50]
    assert js(page, "ADV_RAR.map(r => r.clip)") == [10, 15, 22, 30, 40, 50]
    run(page, PREP)
    r = js(page, "(() => { const a = advMake({ role: 'guard', rar: 0 }); const up = advGainXp(a, 1e12); return [up, a.lvl, a.xp, advGainXp(a, 500)]; })()")
    assert r == [19, 20, 0, 0]
    r = js(page, "(() => { const a = advMake({ role: 'guard', rar: 5 }); advGainXp(a, advXpNeed(1) + 5); return [a.lvl, a.xp]; })()")
    assert r == [2, 5]


def test_slots_and_bench(page):
    run(page, PREP)
    r = js(page, "(() => { const w = []; for (let i = 0; i < 6; i++) w.push(guildAdd(advMake({ role: 'fighter', rar: 0 }))); return [w.join(), S.guild.adv.length, S.guild.bench.length]; })()")
    assert r == ['adv,adv,bench,bench,bench,bench', 2, 3]     # мест 2 (шаг Гильдии), скамья — не больше 3
    # со скамьи — вместо одного из основных
    r = js(page, "(() => { const b = S.guild.bench[0].id, o = S.guild.adv[0].id; const ok = guildPromote(b, o); return [ok, S.guild.adv.some(a => a.id === b), S.guild.adv.some(a => a.id === o), S.guild.bench.length, S.guild.adv.every(a => a.until === undefined)]; })()")
    assert r == [True, True, False, 2, True]
    r = js(page, "(() => { const id = S.guild.adv[0].id; return [guildRelease(id), guildRelease(id), S.guild.adv.length]; })()")
    assert r == [True, False, 1]


def test_bench_expires_after_7_days(page):
    run(page, PREP + "S.village.steps.guild = 1; for (let i = 0; i < 2; i++) guildAdd(advMake({ role: 'hunter' })); save();")
    assert js(page, "S.guild.bench.length") == 1
    travel(page, 6 * 864e5); page.reload(); page.wait_for_function("typeof S==='object' && S.guild")
    assert js(page, "S.guild.bench.length") == 1
    travel(page, 1.1 * 864e5); page.reload(); page.wait_for_function("typeof S==='object' && S.guild")
    assert js(page, "[S.guild.bench.length, S.guild.adv.length]") == [0, 1]


def test_save_roundtrip(page):
    run(page, PREP + "const a = advMake({ role: 'hunter', rar: 4, lvl: 30 }); a.g = [5, 7, 10]; a.st.dmg = 1e9; guildAdd(a); S.guild.fame = 42; save();")
    page.reload(); page.wait_for_function("typeof S==='object' && S.guild")
    r = js(page, "(() => { const a = S.guild.adv[0]; return [a.role, a.rar, a.lvl, a.g.join(), a.st.dmg, S.guild.fame, guildFameStars()]; })()")
    assert r == ['hunter', 4, 30, '5,7,10', 1e9, 42, 2]


def test_garbage_is_sanitized(page):
    run(page, PREP + """S.guild = { adv: [null, { id: 5, role: 'wizard' }, { id: 7, role: 'guard', rar: 99, lvl: 500, xp: -3, g: [0, 99], st: 5, until: 123 },
        { id: 7, role: 'hunter' }, { id: 9, role: 'support', fem: false, name: '', rar: 1 }], bench: [{ id: 11, role: 'fighter' }, 'x'], fame: -4, nid: 2, seeker: 7 }; fixGuild();""")
    r = js(page, "[S.guild.adv.map(a => [a.id, a.role, a.rar, a.lvl, a.xp, a.g.join(), a.until === undefined]), S.guild.bench.length, S.guild.fame, S.guild.nid, S.guild.seeker, S.guild.adv[1].fem]")
    assert r == [[[7, 'guard', 5, 50, 0, '1,10,1', True], [9, 'support', 1, 1, 0, '1,1,1', True]], 0, 0, 12, None, True]
    run(page, "S.guild = 'oops'; fixGuild();")
    assert js(page, "Array.isArray(S.guild.adv)") is True


def test_extra_adventurers_go_to_bench(page):
    run(page, PREP + "S.village.steps.guild = 5; for (let i = 0; i < 5; i++) guildAdd(advMake({ role: 'guard' })); S.village.steps.guild = 3; fixGuild();")
    assert js(page, "[S.guild.adv.length, S.guild.bench.length]") == [3, 2]


def test_fame_shifts_rarity(page):
    w0 = js(page, "advRarWeights(0)"); w5 = js(page, "advRarWeights(5)")
    assert abs(w0[5] / sum(w0) - 0.005) < 1e-3 and 0.025 < w5[5] / sum(w5) < 0.035
    assert w5[0] / sum(w5) < w0[0] / sum(w0)
    assert js(page, "[0, 9, 10, 59, 60, 150, 999].map(f => guildFameStars(f))") == [0, 0, 1, 2, 3, 5, 5]


def test_role_roll_prefers_missing(page):
    run(page, PREP + "for (let i = 0; i < 2; i++) guildAdd(advMake({ role: 'guard' }));")
    r = js(page, "(() => { const c = {}; for (let i = 0; i < 4000; i++) { const r = advRollRole(); c[r] = (c[r] || 0) + 1; } return c; })()")
    assert 'seeker' not in r and r['guard'] < r['hunter'] * 0.6


def test_guild_building_5_steps(page):
    r = js(page, "[VB.guild.max, vMax('guild'), vMax('forge'), vLevelMax(), V_TXT.guild.length]")
    assert r == [5, 5, 3, 50, 5]
    run(page, "runCmd('unlock3'); godVillage(); S.village.steps.guild = 0; S.unlock3 = false; S.gold = 1e15; S.souls = S.jade = 1e9;")
    assert js(page, "vCanBuild('guild').why") == 'Откроется вместе с Мировым боссом'
    run(page, "S.unlock3 = true; S.village.steps.ratusha = 2;")
    assert js(page, "vCanBuild('guild').why") == 'Сначала Ратуша: шаг 3'
    run(page, "S.village.steps.ratusha = 3; S.village.steps.guild = 4;")
    assert js(page, "[vCanBuild('guild').ok, vCost('guild', 5).souls > vCost('guild', 4).souls, vTime('guild', 5) > vTime('guild', 4)]") == [True, True, True]
    run(page, "vStartBuild('guild'); travel_ms = 0;")
    page.evaluate("localStorage.setItem('__off', String((+localStorage.getItem('__off') || 0) + 20 * 3600e3))"); run(page, "vTick();")
    assert js(page, "[vStep('guild'), guildSlots(), vCanBuild('guild').why]") == [5, 5, 'Уже на максимуме']


def test_console_commands(page):
    run(page, "runCmd('unlock3'); runCmd('guild 3'); runCmd('adv hunter 5 40'); runCmd('adv'); runCmd('fame 60');")
    r = js(page, "[guildSlots(), S.guild.adv.length, S.guild.adv[0].role, S.guild.adv[0].rar, S.guild.adv[0].lvl, S.guild.fame, guildFameStars()]")
    assert r == [3, 2, 'hunter', 5, 40, 60, 3]


def test_v6_save_loads_with_guild(page, V6):
    load_save(page, V6)
    assert js(page, "[typeof S.guild, S.guild.adv.length, vStep('guild')]") == ['object', 0, 0]
