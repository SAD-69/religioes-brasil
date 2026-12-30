"""Teste de aceitação opcional. Execute após gerar.py."""

import os
from pathlib import Path

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.getenv("BROWSER_BIN") or None)
    t = b.new_page(viewport={"width": 1350, "height": 920})
    errors = []
    t.on("pageerror", lambda e: errors.append(str(e)))
    t.set_default_timeout(4000)
    t.goto((root / "saidas/Mapa_religioes_RS.html").as_uri())

    def capture(n):
        if os.getenv("CAPTURAS"):
            t.screenshot(path=os.getenv("CAPTURAS") + "/" + n + ".png", full_page=True)

    def active():
        return t.locator("#tabs [aria-pressed=true]").get_attribute("data-view")

    def find(s):
        t.fill("#search", s)
        t.press("#search", "Enter")

    assert active() == "groups" and "Porto Alegre" in t.inner_text("#heading")
    capture("grupos")
    t.click("[data-view=time]")
    capture("tempo")
    assert "819.298" in t.locator("td[title]").nth(1).get_attribute("title")
    t.click("#state")
    assert "81,13" in t.inner_text("#info") and active() == "time"
    t.click('[data-period="2010"]')
    t.click("[data-unit=count]")
    assert "5.824.141" in t.inner_text("#info")
    find("Chuí")
    assert (
        active() == "time"
        and "Chuí" in t.inner_text("#heading")
        and "Sem dado municipal" in t.inner_text("#info")
    )
    t.click("[data-view=sub]")
    t.click("#state")
    assert "422.152" in t.inner_text("#info") and active() == "sub"
    t.click("[data-unit=share]")
    capture("ramo")
    t.click("#local")
    assert "Chuí" in t.inner_text("#heading") and active() == "sub"
    find("4314548")
    assert (
        "Pinto Bandeira" in t.inner_text("#heading")
        and "só tem" in t.inner_text("#info")
        and active() == "sub"
    )
    t.select_option("#theme", "eva")
    assert active() == "sub"
    t.click(".rank:first-child")
    assert "Arroio do Padre" in t.inner_text("#heading") and active() == "sub"
    t.click("#reset")
    t.locator("#m4300406").click(force=True)
    assert active() == "sub" and "Alegrete" in t.inner_text("#heading")
    t.click("#state")
    t.click("[data-view=groups]")
    assert "5.824.141" in t.inner_text("#info")
    for w in (390, 320, 850, 1080):
        t.set_viewport_size({"width": w, "height": 840})
        for x in ("groups", "time", "sub"):
            t.click("[data-view=" + x + "]")
            assert t.evaluate("document.documentElement.scrollWidth") <= w
            if w == 390:
                capture("mobile" + x)
    assert not errors, errors
    print(
        "OK • busca, mapa, ranking, escopo estadual, município, painel, unidade e telas estreitas"
    )
    b.close()
