"""02.12: отладка — «Замер FPS» (fps N) и толпа врагов (crowd N), по образцу «Замера билда»."""
import json
from conftest import js, run


def test_crowd_spawns(page):
    run(page, "runCmd('unlock3'); travelTo(3); runCmd('tp 2'); G.enemies = G.enemies.filter(e => e.dummy);")
    run(page, "runCmd('crowd 25');")
    assert js(page, "G.enemies.filter(e => !e.dummy && !e.boss).length") >= 25


def test_fps_measure_file(page):
    run(page, "runCmd('god'); runCmd('crowd 20'); runCmd('fps 3');")
    assert js(page, "!!G.fz") is True
    page.wait_for_timeout(3600)
    body = js(page, "G.fzLast || ''")
    assert js(page, "!!G.fz") is False
    lines = body.split('\n')
    assert lines[0].startswith('Замер FPS') and 'FPS: средний' in lines[1] and 'логика' in lines[2] and 'надписи' in lines[3]
    d = json.loads(body.split('---JSON---\n')[1])
    R = d['res']
    assert R['n'] > 20 and R['fps'] > 0 and R['low1'] <= R['fps'] + 1e-6 and R['min'] <= R['low1'] + 1e-6
    assert R['ms']['frame'] >= R['ms']['upd'] and len(R['worst']) == 5


def test_fps_stop_and_panel(page):
    run(page, "runCmd('fps 60');")
    page.wait_for_timeout(500)
    run(page, "runCmd('fps');")
    assert js(page, "[!!G.fz, (G.fzLast || '').includes('прерван: остановлен вручную')]") == [False, True]
    run(page, "renderConsolePanel();")
    assert js(page, "!!document.querySelector('[data-cmd=\"fps\"]') && !!document.querySelector('[data-cmd=\"crowd 40\"]')") is True
