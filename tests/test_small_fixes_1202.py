"""02.12, отложенные мелочи: фонари онмёдзи не считаются убийствами в killall/twclear; заряды Панциря и круг Ратуши
сбрасываются при смене локации, Панцирь — и при гибели; «Точно?» у рун гаснет само через 3 с."""
from conftest import js, run

R = "{id:'%s', r:%d, f:[0,0,0,0,0,0]}"


def test_debug_kills_skip_lanterns(page):
    run(page, "runCmd('unlock3'); travelTo(3); runCmd('tower'); towerEnter(41, 1); runCmd('twfloor 41'); G.god = true;"
              "const l = makeEnemyRaw('bruiser', hero.x + 50, hero.y, 1, false); l.lantern = true; l.lx = l.x; l.ly = l.y; G.enemies.push(l); window.__l = l; window.__k = S.kills;")
    run(page, "runCmd('killall');")
    assert js(page, "!!__l.dead") is False
    run(page, "runCmd('twclear');")
    assert js(page, "!!__l.dead") is False


def test_shell_and_circle_reset(page):
    run(page, "G.shellN = 4; G.inVillageCircle = true; travelTo(1);")
    assert js(page, "[G.shellN, G.inVillageCircle]") == [0, False]
    run(page, "G.shellN = 3; ST.shellR = 0.05; G.god = false; heroDie();")
    assert js(page, "G.shellN") == 0


def test_rune_confirm_fades(page):
    run(page, "runCmd('unlock3'); S.tower.unlocked = true; travelTo(3); refreshStats();"
              f"S.runes.w[0] = {R % ('spirit', 2)}; S.runes.frag[2] = 100; S.gold = 1e15; G.runeSel = {{item:'w', slot:0}}; openForge(); G.forgeTab = 'r'; renderForge();")
    page.click("#forge [data-act='rrr']")
    assert 'Точно' in page.inner_text("#forge [data-act='rrr']")
    page.wait_for_timeout(3300)
    assert 'Точно' not in page.inner_text("#forge [data-act='rrr']")
