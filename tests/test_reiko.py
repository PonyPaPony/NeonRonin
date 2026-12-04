"""Мастер гильдии Рэйко (04.12): житель деревни у Гильдии, реплики про Гильдию, славу, новичков, экспедиции и Мирового босса."""
from conftest import js, run, frames


def setup(page, guild=1):
    run(page, f"S.village.crystal = true; S.village.steps.guild = {guild}; refreshStats(); G.vBubble = null;")


def near(page):
    r = js(page, "vResidents().find(r => r.id === 'reiko')")
    run(page, f"hero.x = {r['x']} + 40; hero.y = {r['y']} + 20; G.vBubble = null; G.vNearCd = {{}};"); frames(page, 6)
    return js(page, "G.vBubble")


def test_reiko_appears_with_guild(page):
    setup(page, 0)
    assert 'reiko' not in js(page, "vResidents().map(r => r.id)")
    setup(page, 1)
    assert 'reiko' in js(page, "vResidents().map(r => r.id)")
    assert js(page, "VRES.reiko.name") == 'Мастер гильдии Рэйко'


def test_reiko_lines_by_context(page):
    setup(page, 3)
    run(page, "fixWb(); S.wb.force = false; S.guild.adv = [];")
    assert js(page, "reikoKind()") == 'empty'
    run(page, "runCmd('unlock3'); runCmd('adv hunter 2 10'); S.guild.fame = 0;")
    assert js(page, "reikoKind()") == 'fame0'
    run(page, "S.guild.fame = 200;")
    assert js(page, "reikoKind()") == 'fame2'
    run(page, "S.wb.force = true;")
    assert js(page, "reikoKind()") == 'wb'
    run(page, "wbDay().killed = true;")
    assert js(page, "reikoKind()") != 'wb'


def test_reiko_near_bubble_from_pools(page):
    setup(page, 2)
    b = near(page)
    assert b and b['id'] == 'reiko'
    all_lines = js(page, "Object.values(VLINES.reiko).flat()")
    assert b['text'] in all_lines


def test_reiko_pending_wbwin_said_on_base(page):
    setup(page, 2)
    run(page, "hero.x = 3000; G.vBubble = null; reikoSay('wbwin');")
    assert js(page, "G.vPendR") == 'wbwin'
    run(page, "hero.x = 400; hero.y = 1700;"); page.wait_for_timeout(2200)
    b = js(page, "G.vBubble")
    assert b and b['id'] == 'reiko' and b['text'] in js(page, "VLINES.reiko.wbwin")
    assert js(page, "G.vPendR") is None


def test_reiko_newbie_on_recruit(page):
    setup(page, 3)
    run(page, "runCmd('unlock3'); hero.x = 400; hero.y = 1700; G.vBubble = null; guildRecruit(advMake({role: 'guard', rar: 1}), 'тест');")
    b = js(page, "G.vBubble")
    assert b and b['id'] == 'reiko' and b['text'] in js(page, "VLINES.reiko.newbie")


def test_reiko_no_lines_without_guild(page):
    setup(page, 0)
    run(page, "reikoSay('newbie');")
    assert js(page, "[G.vBubble, G.vPendR || null]") == [None, None]
