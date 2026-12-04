"""Мировая угроза (этап 4 МБ, 04.12): +1 за каждого уникального босса карт; карты открываются победами над Мировым боссом;
угроза фиксируется на всю субботу; пробуждение Они учёт не сбрасывает; босс +10% HP / +5% атаки / +10% защиты за уровень;
зона +1 мин за 10 уровней; награды и опыт авантюристов растут; «Мировое влияние» −50% раз в 2 недели."""
from conftest import js, run, travel

PREP = "runCmd('unlock3'); fixWb(); S.wb.force = true; G.speed = 0.0001;"


def test_uniq_from_boss_kills_and_survives_oni_reset(page):
    run(page, PREP + "S.bossKills3 = [1, 0, 2, 0]; S.wb.uniq = [0, 0, 0]; fixWb();")
    assert js(page, "[wbUniqN(0), wbUniqN(1), wbUniqN(2), wbThrBosses()]") == [4, 4, 2, 10]
    run(page, "S.bossKills = [0,0,0,0]; S.bossKills2 = [0,0,0,0]; S.bossKills3 = [0,0,0,0]; save(); fixWb();")   # как при пробуждении Они
    assert js(page, "wbThrBosses()") == 10


def test_maps_open_by_wins(page):
    run(page, PREP + "S.bossKills3 = [1, 1, 1, 1]; fixWb(); S.wb.wins = 0;")
    assert js(page, "wbThreatNow()") == 0
    run(page, "S.wb.wins = 1;"); assert js(page, "wbThreatNow()") == 4
    run(page, "S.wb.wins = 2;"); assert js(page, "wbThreatNow()") == 8
    run(page, "S.wb.wins = 3;"); assert js(page, "wbThreatNow()") == 12
    run(page, "S.wb.wins = 7;"); assert js(page, "wbThreatNow()") == 12


def test_threat_fixed_for_the_day(page):
    run(page, PREP + "S.bossKills3 = [1, 0, 0, 0]; S.wb.uniq = [0,0,0]; fixWb(); S.wb.wins = 3; S.wb.d = null;")
    assert js(page, "[wbDay().thr, WB_THREAT()]") == [9, 9]
    run(page, "S.bossKills3 = [1, 1, 1, 1]; wbUniqSync();")
    assert js(page, "[wbThreatNow(), WB_THREAT()]") == [12, 9]          # новые боссы — со следующей субботы


def test_boss_scaled_by_threat(page):
    run(page, PREP + "for (let i = 0; i < 4; i++) wbDay().zt[i] = 999; runCmd('wbthreat 12'); wbEnter(); window.B = G.wb.boss;")
    r = js(page, "[B.maxHp, B.thr, B.dmg / B.dmg0, B.def0, B.def, wbZoneNeed()]")
    assert abs(r[0] - 200e9 * 2.2) < 1 and r[1] == 12 and abs(r[2] - 1.6) < 1e-9
    assert abs(r[4] - min(0.7, r[3] * 2.2)) < 1e-9 and r[5] == 150 + 60
    run(page, "runCmd('wbthreat 3');")
    r = js(page, "[B.maxHp, B.dmg / B.dmg0, B.def / B.def0]")
    assert abs(r[0] - 200e9 * 1.3) < 1 and abs(r[1] - 1.15) < 1e-9 and abs(r[2] - 1.3) < 1e-9


def test_lost_hp_kept_when_threat_changes(page):
    run(page, PREP + "for (let i = 0; i < 4; i++) wbDay().zt[i] = 999; runCmd('wbthreat 0'); wbEnter(); window.B = G.wb.boss; B.hp = B.maxHp - 1e9; wbSaveHp(); runCmd('wbthreat 10');")
    assert js(page, "[B.maxHp - B.hp, B.maxHp]") == [1e9, 400e9]


def test_kill_rewards_grow_and_wins_count(page):
    run(page, PREP + "for (let i = 0; i < 4; i++) wbDay().zt[i] = 999; S.wb.wins = 0; runCmd('wbthreat 12'); wbEnter(); window.B = G.wb.boss;"
              "Object.assign(S.wb, {frM: 0, tears: 0, infl: 0}); S.guild.finds = 0; Math.random = () => 0.5; wbBossKilled(B);")
    r = js(page, "[S.wb.wins, S.wb.frM, S.wb.frA, S.wb.tears, S.wb.infl, S.guild.finds]")
    assert r == [1, 10 + 5 + 3, js(page, "S.wb.frA"), 4 + 2, 1 + 2, 1 + 3]
    assert js(page, "S.wb.frA >= 2") is True                            # 30% + 36% = 66% > 0,5


def test_rewards_base_at_zero(page):
    assert js(page, "(() => { const r = wbThrRew(0); return [r.fr, r.anc2, r.tears, r.infl, r.finds, r.xp]; })()") == [5, 0.3, 4, 1, 1, 1]


def test_tab_and_hud_show_threat(page):
    run(page, PREP + "S.bossKills3 = [1, 1, 1, 1]; fixWb(); S.wb.wins = 1; S.wb.d = null;")
    html = js(page, "wbTabHtml()")
    assert 'Мировая угроза' in html and 'открыто карт' in html
    run(page, "for (let i = 0; i < 4; i++) wbDay().zt[i] = 999; wbEnter(); G.speed = 1;"); page.wait_for_timeout(400)
    assert page.errors == []


def test_old_day_without_thr_stays_zero(page):
    run(page, PREP + "S.bossKills3 = [1,1,1,1]; fixWb(); S.wb.wins = 3; S.wb.d = wbNewDay(kyivDay()); delete S.wb.d.thr; fixWb();")
    assert js(page, "[S.wb.d.thr, WB_THREAT()]") == [0, 0]


def test_influence_halves_every_two_weeks(page):
    run(page, PREP + "S.wb.infl = 9; S.wb.inflP = null; fixWb();")
    assert js(page, "S.wb.infl") == 9                                   # первый раз — только запомнить период
    d = js(page, "wbInflDaysLeft()")
    assert 1 <= d <= 14
    travel(page, d * 864e5 + 3600e3)
    run(page, "wbInflTick();")
    assert js(page, "S.wb.infl") == 5
    travel(page, 28 * 864e5)
    run(page, "wbInflTick();")
    assert js(page, "S.wb.infl") == 2                                   # 5 → 3 → 2
    run(page, "S.wb.infl = 1;"); travel(page, 14 * 864e5); run(page, "wbInflTick();")
    assert js(page, "S.wb.infl") == 1                                   # 1 остаётся 1


def test_influence_period_starts_monday(page):
    r = js(page, "(() => { const out = []; const d0 = Math.floor(Date.UTC(2026, 11, 1) / 864e5); for (let d = d0; d < d0 + 60; d++) if (wbInflPer(d) !== wbInflPer(d - 1)) out.push([d, new Date(d * 864e5).getUTCDay()]); return out; })()")
    assert len(r) >= 4 and all(w == 1 for _, w in r) and all(b[0] - a[0] == 14 for a, b in zip(r, r[1:]))


# ---------- Разведданные (04.12): экспедиции → до 4 к субботе; 1 — защита растёт вдвое медленнее, 2 — не растёт, 3 — урон +25% ----------
BOSS = PREP + "for (let i = 0; i < 4; i++) wbDay().zt[i] = 999; runCmd('wbthreat 10'); wbEnter(); window.B = G.wb.boss;"


def test_intel_slows_then_stops_defense_growth(page):
    run(page, BOSS + "runCmd('intel 0');")
    d0, dfull = js(page, "[B.def0, B.def]")
    assert abs(dfull - min(0.7, d0 * 2.0)) < 1e-9
    run(page, "runCmd('intel 1');")
    assert abs(js(page, "B.def") - min(0.7, d0 * 1.5)) < 1e-9
    run(page, "runCmd('intel 2');")
    assert abs(js(page, "B.def") - d0) < 1e-9
    assert js(page, "B.maxHp") == 200e9 * 2.0                            # здоровье и атака от разведки не меняются


def test_intel3_boosts_hero_and_allies_vs_boss_only(page):
    run(page, BOSS + "runCmd('intel 2');")
    r2 = js(page, "[wbIntelMul(B, 'katana'), wbIntelMul(B, 'ally'), wbIntelMul(B, 'pet'), wbIntelMul({wb: true}, 'katana')]")
    assert r2 == [1, 1, 1, 1]
    run(page, "runCmd('intel 3');")
    r3 = js(page, "[wbIntelMul(B, 'katana'), wbIntelMul(B, 'ally'), wbIntelMul(B, 'petUlt'), wbIntelMul({wb: true}, 'katana')]")
    assert r3 == [1.25, 1.25, 1, 1]
    run(page, "B.state = 'move'; Math.random = () => 0.5; window.h0 = B.hp; dealDamage(B, 1e6, {noKb: true, noEva: true, noCrit: true}); window.d3 = h0 - B.hp;"
              "runCmd('intel 2'); window.h1 = B.hp; dealDamage(B, 1e6, {noKb: true, noEva: true, noCrit: true}); window.d2 = h1 - B.hp;")
    assert abs(js(page, "d3 / d2") - 1.25) < 0.01


def test_intel_from_expeditions_capped_and_per_week(page):
    run(page, "runCmd('unlock3'); runCmd('guild 3'); runCmd('adv hunter 2 10'); fixWb(); window.A = S.guild.adv[0]; Math.random = () => 0.5;")
    for k in range(6):
        run(page, "expSend(A.id, 'n', 3); A.exp.endTs = Date.now() - 1; guildExpTick();")      # 8 ч — 75%
    assert js(page, "wbIntel()") == 4
    run(page, "expSend(A.id, 'n', 0); A.exp.endTs = Date.now() - 1; guildExpTick();")             # 1 ч — 15% < 0,5 — нет
    assert js(page, "wbIntel()") == 4
    run(page, "S.wb.intel.sat = '2000-01-01';")                                                     # прошлая неделя — не считается
    assert js(page, "wbIntel()") == 0


def test_intel_saturday_key(page):
    r = js(page, "[wbIntelSat(Date.UTC(2026, 11, 4, 12)), wbIntelSat(Date.UTC(2026, 11, 5, 12)), wbIntelSat(Date.UTC(2026, 11, 6, 12))]")
    assert r == ['2026-12-05', '2026-12-05', '2026-12-12']


def test_intel_shown_in_tabs(page):
    run(page, PREP + "runCmd('guild 1'); runCmd('intel 3');")
    assert '3/4' in js(page, "wbThrHtml()") and 'Разведданные' in js(page, "expHtml()")
