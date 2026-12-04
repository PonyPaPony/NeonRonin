"""Реплики авантюристов в бою (04.12): пузырь над союзником, одна реплика на экране, не чаще раза в 8–12 с на союзника;
гости Аки не знают, свои — по опыту (новички / средние / матёрые); поводы: призыв, порог, ярость, 6.2, возвращение из холла, победа."""
from conftest import js, run, frames

PREP = ("runCmd('unlock3'); fixWb(); S.wb.force = true; for (let i = 0; i < 4; i++) wbDay().zt[i] = 999; G.speed = 0.0001;")
ENTER = " wbEnter(); window.B = G.wb.boss; hero.x = WB.CX - 250; hero.y = WB.CY; B.state = 'move';"


def test_tiers(page):
    run(page, PREP + "runCmd('guild 3');")
    r = js(page, """[
      allyTier(wbGuest()),
      allyTier(Object.assign(advMake({role: 'guard', rar: 1, lvl: 5}), {st: {f: 1, dmg: 0, heal: 0}})),
      allyTier(Object.assign(advMake({role: 'guard', rar: 3, lvl: 25}), {st: {f: 3, dmg: 0, heal: 0}})),
      allyTier(Object.assign(advMake({role: 'guard', rar: 5, lvl: 40}), {st: {f: 6, dmg: 0, heal: 0}})),
      allyTier(Object.assign(advMake({role: 'guard', rar: 1, lvl: 10}), {st: {f: 25, dmg: 0, heal: 0}}))]""")
    assert r == ['guest', 'rookie', 'mid', 'vet', 'vet']


def test_gender_endings(page):
    assert js(page, "[advG('Я проходил{|а}', {fem: false}), advG('Я проходил{|а}', {fem: true}), advG('вернул{ся|ась}', {fem: true})]") == ['Я проходил', 'Я проходила', 'вернулась']


def test_guest_call_line_on_pick(page):
    run(page, PREP + ENTER + "wbCallTick(1); wbCallPick(0);")
    b = js(page, "[G.allyTalk.kind, G.allyTalk.text, G.allyTalk.al === G.allies[0], G.allies[0].a.role]")
    assert b[0] == 'call' and b[2] is True
    pool = js(page, f"ALLY_LINES.guest.call.concat(ALLY_LINES.role['{b[3]}'].call || []).map(t => advG(t, G.allies[0].a))")
    assert b[1] in pool
    assert 'Аки' not in b[1]                                               # гости Аки не знают


def test_one_bubble_and_cooldown(page):
    run(page, PREP + ENTER + "wbCallTick(1); wbCallPick(0); wbCallPick(0);")
    assert js(page, "G.allyTalk.al === G.allies[0]") is True                # вторая реплика призыва не перебила первую
    run(page, "G.allyTalk = null; G.allyTalkGap = 0;")
    assert js(page, "allyTalk('th', G.allies[0])") is False                 # у первого — откат 8–12 с
    assert js(page, "[allyTalk('th'), G.allyTalk.al === G.allies[1]]") == [True, True]
    assert js(page, "allyTalk('rage')") is False                            # на экране уже есть реплика той же важности
    assert js(page, "[allyTalk('lower'), G.allyTalk.kind]") == [False, 'th']   # 6.2 важнее, но у обоих откат


def test_lower_overrides_and_win_always(page):
    run(page, PREP + ENTER + "wbCallTick(1); wbCallPick(0); G.allyTalk = null; G.allyTalkGap = 0; G.allies[0].sayT = 0; allyTalk('fight');")
    assert js(page, "G.allyTalk.kind") == 'fight'
    run(page, "G.allies[0].sayT = 0;")
    assert js(page, "[allyTalk('lower'), G.allyTalk.kind]") == [True, 'lower']   # важная реплика перебивает болтовню
    assert js(page, "[allyTalk('win'), G.allyTalk.kind]") == [True, 'win']       # победа — несмотря на откат


def test_vet_member_calls_aki_by_name(page):
    run(page, PREP + "runCmd('guild 1'); runCmd('adv fighter 5 50'); const A = S.guild.adv[0]; A.st.f = 30;" + ENTER + "wbCallTick(1);")
    k = js(page, "G.wb.pool.findIndex(a => !a.guest)")
    run(page, f"wbCallPick({k});")
    txt = js(page, "G.allyTalk.text")
    pool = js(page, "ALLY_LINES.vet.call.concat(ALLY_LINES.role.fighter.call).map(t => advG(t, S.guild.adv[0]))")
    assert txt in pool


def test_bubble_expires_and_idle_chatter_rare(page):
    run(page, PREP + ENTER + "wbCallTick(1); wbCallPick(0); G.speed = 1;")
    run(page, "for (let i = 0; i < 4; i++) allyTalkTick(1);")
    assert js(page, "G.allyTalk") is None
    run(page, "G.allyTalkGap = 0; G.allyIdleT = 0.001; G.allies[0].sayT = 0; allyTalkTick(0.01);")
    assert js(page, "G.allyTalk && G.allyTalk.kind") == 'fight'
    assert js(page, "G.allyIdleT >= ALLY_TALK.IDLE0 - 0.1") is True


def test_threshold_and_back_and_win_hooks(page):
    run(page, PREP + ENTER + "wbCallTick(1); wbCallPick(0); G.allyTalk = null; G.allyTalkGap = 0; G.allies[0].sayT = 0;"
              "B.hp = B.maxHp * 0.81; dealDamage(B, B.maxHp * 0.5, {noKb: true, noEva: true, noCrit: true}); update(0.016);")
    assert js(page, "G.allyTalk && G.allyTalk.kind") == 'th'
    run(page, "G.allyTalk = null; const al = G.allies[0]; al.sayT = 0; al.out = 0.01; allyTick(0.05);")
    assert js(page, "G.allyTalk && G.allyTalk.kind") == 'back'
    run(page, "G.allyTalk = null; G.wb.frzT = 0; wbBossKilled(B);")
    assert js(page, "G.allyTalk && G.allyTalk.kind") == 'win'


def test_draw_no_errors_and_cleared_on_leave(page):
    run(page, PREP + ENTER + "wbCallTick(1); wbCallPick(0); G.speed = 1;")
    frames(page, 5)
    run(page, "wbExit();")
    frames(page, 5)
    assert js(page, "G.allyTalk") is None
